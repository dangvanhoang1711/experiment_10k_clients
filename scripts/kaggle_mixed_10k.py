"""Submit the 10k mixed matrix and collect immutable Kaggle versions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import timezone
import fcntl
import json
import math
from pathlib import Path
import subprocess
import sys
import time

import requests
from kaggle.api.kaggle_api_extended import KaggleApi

from audit_mixed_10k import audit, read, COMM
from build_mixed_fl import build
from build_10k_plan import build_plan, CASES, MIXED_METHODS
from cloud_dispatch import dispatcher

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT/"runs/mixed-10k"
SKILL = ROOT/".agents/skills/kaggle-training-notebook/scripts"
AS = [sys.executable, str(SKILL/"kaggle_as.py")]
FILTER = (r"^(clients\.parquet|experiment_manifest\.json|source_manifest\.json|SMOKE_PASS\.json|"
          r"flops(?:_config)?\.json|(?:training|smoke)/(?:config\.json|checkpoint\.json|rounds\.jsonl|"
          r"RUN_STATUS\.json|cms_r\d+\.npz))$")
ACTIVE = dispatcher.ACTIVE
TERMINAL = dispatcher.TERMINAL


def write(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")
    tmp.replace(path)


def identity(owner):
    api = KaggleApi()
    api.authenticate()
    if api.config_values.get(api.CONFIG_NAME_USER) != owner:
        raise RuntimeError("Account identity mismatch")
    return api


def child(args):
    api = identity(args.owner)
    if args.op == "status":
        ref = args.value
        print(dispatcher.read_call(lambda: api.kernels_status(ref)).status.name)
    elif args.op == "capacity":
        listed = api.kernels_list_with_response(mine=True, page_size=100)
        recent = []
        for item in listed.kernels or []:
            if not item.ref:
                continue
            assert item.ref.startswith(args.owner+"/")
            last = item.last_run_time
            # A GPU version cannot remain in execution beyond the 12h session limit.
            if not last or time.time() - last.replace(tzinfo=timezone.utc).timestamp() < 86400:
                recent.append(item.ref)
        active = 0
        for ref in recent:
            try:
                status = dispatcher.read_call(lambda: api.kernels_status(ref)).status.name
            except requests.HTTPError as error:
                if error.response.status_code != 404 or dispatcher.kernel_metadata(api, ref).current_version_number:
                    raise
                status = "NO_BATCH"
            if status not in ACTIVE | TERMINAL:
                raise RuntimeError("Unrecognized Kaggle status")
            active += status in ACTIVE
        print(json.dumps({"hours": dispatcher.quota(api), "active": active}))
    else:
        folder = Path(args.value)
        metadata = read(folder/"kernel-metadata.json")
        ref = metadata["id"]
        assert ref.startswith(args.owner+"/") and metadata["is_private"]
        if args.op == "push":
            reply = api.kernels_push(str(folder), timeout=str(round(args.hours*3600)))
            if not dispatcher.accepted(reply, ref):
                print(json.dumps({"state": "rejected"}))
                return
        version = dispatcher.confirm_submission(api, ref, folder)
        status = dispatcher.read_call(lambda: api.kernels_status(f"{ref}/{version}")).status.name
        print(json.dumps({"state": "submitted", "version": version, "remote_status": status}))


def call(owner, op, value="", hours=0, timeout=120):
    out = subprocess.run([*AS, owner, "--", sys.executable, str(Path(__file__).resolve()),
                          "child", owner, op, value, str(hours)], text=True, capture_output=True,
                         cwd=ROOT, timeout=timeout, check=True)
    return out.stdout.strip().splitlines()[-1]


def collect(job):
    ref = f"{job['ref']}/{job['version']}"
    status = call(job["owner"], "status", ref)
    if status not in {"COMPLETE", "ERROR"}:
        return {"status": status}
    dest = RUN/"pulls"/job["ref"]/f"v{job['version']}"
    cmd = [*AS, job["owner"], "--", sys.executable, str(SKILL/"pull_kernel_output.py"), ref,
           "-p", str(dest), "-j", "64", "--pattern", FILTER, "--passes", "2"]
    with (RUN/"collect.log").open("a") as log:
        subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=900, check=True)
    try:
        return {**audit(dest, job), "remote_status": status}
    except Exception as error:
        return {"status": "AUDIT_FAILED", "remote_status": status, "reason": type(error).__name__,
                "path": str(dest)}


def attempt_collect(job):
    try:
        return collect(job)
    except (subprocess.SubprocessError, ValueError, IndexError) as error:
        return {"status": "UNKNOWN", "reason": type(error).__name__}


def key(job):
    return job["case"], job["method"], job["seed"], job["role"]


def exact(job):
    return f"{job['ref']}/{job['version']}"


def goals():
    training = [{"case": row["case"], "method": row["method"], "seed": row["seed"], "role": "training"}
                for row in build_plan() if row["kind"] == "mixed"]
    counts = [{"case": case, "method": method, "seed": 42, "role": "flops"}
              for case in CASES for method in MIXED_METHODS]
    return sorted(training + counts, key=lambda j: (
        j["seed"] != 42, j["role"] != "training", j["method"] != "mobihet_l4",
        j["method"], j["case"], j["seed"],
    ))


def report(ledger, collection):
    columns = ("case", "method", "seed", "ref", "last_round", "client/f1_macro", "client_proto/f1_macro",
               *COMM, "comm_total_B")
    training, compute = [], []
    for job in ledger:
        if job.get("version") and (result := collection.get(exact(job), {})).get("status") == "PASS":
            row = {k: job[k] for k in ("case", "method", "seed")}
            row["ref"] = exact(job)
            if job["role"] == "flops":
                compute.append({**row, **result["compute"]})
            elif job["role"] == "training":
                training.append({**row, "last_round": result["last_round"], **result["cost"],
                                 **{k: result["metrics"].get(k, "") for k in columns if "/f1_macro" in k}})
    for name, rows, fields in (("results", training, columns),
                                ("compute", compute, tuple(compute[0]) if compute else
                                 ("case", "method", "seed", "ref", "panel_clients"))):
        with (RUN/f"{name}.csv.tmp").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(sorted(rows, key=lambda row: (row["case"], row["method"], row["seed"])))
        (RUN/f"{name}.csv.tmp").replace(RUN/f"{name}.csv")


def response(owner, op, notebook, hours):
    try:
        return json.loads(call(owner, op, notebook, hours, timeout=180))
    except (subprocess.SubprocessError, ValueError, IndexError) as error:
        return {"state": "review", "reason": type(error).__name__}


def refresh_capacity(owner):
    try:
        return json.loads(call(owner, "capacity", timeout=120))
    except (subprocess.SubprocessError, ValueError, IndexError):
        return None


def launch(goal, owner, hours, ledger, path, parent=None, session=1):
    notebook = build(goal["case"], goal["method"], goal["seed"], owner, session_hours=hours,
                     count=goal["role"] == "flops", parent=parent, session=session)
    job = {**notebook, "ref": f"{owner}/{notebook['slug']}", "hours": hours, "state": "reserved"}
    ledger.append(job)
    write(path, ledger)
    job.update(response(owner, "push", notebook["directory"], hours))
    write(path, ledger)
    print(job["state"], job["ref"], job.get("version", ""), job.get("remote_status", ""), flush=True)
    return job


def worker(args):
    RUN.mkdir(parents=True, exist_ok=True)
    ledger_file, collect_file = RUN/"submissions.json", RUN/"collection.json"
    ledger = read(ledger_file) if ledger_file.exists() else []
    collection = read(collect_file) if collect_file.exists() else {}
    selected = goals()
    if args.case:
        selected = [goal for goal in selected if goal["case"] in args.case]
    if args.method:
        selected = [goal for goal in selected if goal["method"] in args.method]
    if args.seed:
        selected = [goal for goal in selected if goal["seed"] in args.seed]
    known = {key(job): job for job in ledger if job["state"] != "rejected"}
    owners = set(args.owners)
    while True:
        for job in ledger:
            if job["owner"] not in owners or job["state"] not in {"reserved", "review"}:
                continue
            result = response(job["owner"], "confirm", job["directory"], job["hours"])
            if result["state"] == "submitted":
                job.update(result)
                write(ledger_file, ledger)
        pending = [job for job in ledger if job["owner"] in owners and job.get("version")
                   and collection.get(exact(job), {}).get("status")
                   not in {"PASS", "NEEDS_CONTINUATION", "AUDIT_FAILED", "CANCEL_ACKNOWLEDGED"}]
        with ThreadPoolExecutor(max_workers=4) as pool:
            for job, result in zip(pending, pool.map(attempt_collect, pending)):
                ref = exact(job)
                if result != collection.get(ref):
                    print("COLLECT", ref, result["status"], result.get("last_round", ""), flush=True)
                collection[ref] = result
                write(collect_file, collection)
        report(ledger, collection)
        if args.collect_only:
            return

        waiting = [goal for goal in selected if key(goal) not in known]
        continuations = []
        for goal in selected:
            job = known.get(key(goal))
            if job and job.get("version"):
                result = collection.get(exact(job), {})
                if result.get("status") == "NEEDS_CONTINUATION" and result.get("remote_status") == "COMPLETE":
                    continuations.append((goal, job, result["parent"]))
        if waiting or continuations:
            with ThreadPoolExecutor(max_workers=6) as pool:
                capacity = dict(zip(args.owners, pool.map(refresh_capacity, args.owners)))
            write(RUN/"capacity.json", capacity)
            new_launches = 0
            for owner, cap in capacity.items():
                if not cap:
                    continue
                own = [(g, j, p) for g, j, p in continuations if j["owner"] == owner]
                if new_launches >= args.limit:
                    break
                while cap["active"] < 2 and new_launches < args.limit:
                    job_next = own.pop(0) if own else None
                    goal = job_next[0] if job_next else (waiting[0] if waiting else None)
                    if goal is None:
                        break
                    hours = min(5 if goal["role"] == "flops" else 11.5, math.floor((cap["hours"]-.25)*10)/10)
                    if hours < (2 if goal["role"] == "flops" else 4):
                        break
                    parent = job_next[2] if job_next else None
                    session = job_next[1]["session"] + 1 if job_next else 1
                    job = launch(goal, owner, hours, ledger, ledger_file, parent, session)
                    new_launches += 1
                    if job["state"] == "rejected":
                        break
                    known[key(job)] = job
                    if parent is None:
                        waiting.pop(0)
                    cap["active"] += 1
                    cap["hours"] -= hours + .25
                    if job["state"] == "review":
                        break
                if new_launches >= args.limit:
                    break
        done = sum(bool((job := known.get(key(goal))) and job.get("version")
                   and collection.get(exact(job), {}).get("status") == "PASS") for goal in selected)
        print(f"MIXED_PROGRESS {done}/{len(selected)} audited", flush=True)
        if done == len(selected):
            print("MIXED_ALL_AUDITED", flush=True)
            return
        if args.once:
            return
        if not waiting and not continuations:
            outcomes = [collection.get(exact(j), {}).get("status") for j in known.values() if j.get("version")]
            terminal = {"PASS", "AUDIT_FAILED", "CANCEL_ACKNOWLEDGED", "NEEDS_CONTINUATION"}
            if len(outcomes) == len(known) and all(outcome in terminal for outcome in outcomes):
                raise SystemExit("Mixed matrix needs review; see collection.json")
        time.sleep(args.interval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    child_parser = sub.add_parser("child")
    child_parser.add_argument("owner")
    child_parser.add_argument("op", choices=("status", "capacity", "push", "confirm"))
    child_parser.add_argument("value")
    child_parser.add_argument("hours", type=float)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--owners", nargs="+", required=True)
    run_parser.add_argument("--case", nargs="+", choices=CASES)
    run_parser.add_argument("--method", nargs="+", choices=MIXED_METHODS)
    run_parser.add_argument("--seed", nargs="+", type=int, choices=(41, 42, 43))
    run_parser.add_argument("--interval", type=int, default=1200)
    run_parser.add_argument("--limit", type=int, default=72, help="Maximum submissions per inventory pass")
    run_parser.add_argument("--once", action="store_true")
    run_parser.add_argument("--collect-only", action="store_true",
                            help="Collect one pass for the listed owners without checking capacity or submitting")
    args = parser.parse_args()
    if args.command == "child":
        try:
            child(args)
        except Exception as error:
            print(type(error).__name__, file=sys.stderr)
            raise SystemExit(1) from None
        return
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN/"worker.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        worker(args)


if __name__ == "__main__":
    main()
