"""Submit the 10k mixed matrix and collect immutable Kaggle versions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import timezone
import fcntl
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import requests
from kaggle.api.kaggle_api_extended import KaggleApi

from audit_mixed_10k import audit, read, COMM
from build_mixed_fl import DATASET_SOURCE, build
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


def parent_downloads(parent):
    owner = parent["ref"].split("/")[0]
    ref = f"{parent['ref']}/{parent['version']}"
    files = json.loads(call(owner, "output-urls", ref))
    urls = {f: files[f"training/{f}"] for f in parent["files"]}
    for name, url in urls.items():
        if name == "checkpoint.json" or name.endswith(".pt"):
            headers = {"Range": "bytes=0-0"} if name.endswith(".pt") else {}
            with requests.get(url, stream=True, timeout=(10, 30), headers=headers) as reply:
                if reply.status_code not in (200, 206):
                    raise RuntimeError(f"Checkpoint object unavailable: {name}")
                if name == "checkpoint.json" and reply.json() != parent["checkpoint"]:
                    raise RuntimeError("Checkpoint receipt changed")
    return urls


def push_deadline(signum, frame):
    raise TimeoutError("Kaggle push worker exceeded its deadline")


def child(args):
    api = identity(args.owner)
    if args.op == "status":
        ref = args.value
        print(dispatcher.read_call(lambda: api.kernels_status(ref)).status.name)
    elif args.op == "output-urls":
        assert args.value.startswith(args.owner + "/") and args.value.count("/") == 2
        sys.path.insert(0, str(SKILL))
        from pull_kernel_output import listing
        print(json.dumps(dispatcher.read_call(lambda: listing(args.value))[1]))
    elif args.op == "dataset-access":
        files = dispatcher.read_call(lambda: api.dataset_list_files(DATASET_SOURCE, page_size=100))
        assert files.files, "Dataset listing is empty"
        print("OK")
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
            try:
                # Start the worker deadline after waiting for the shared slot.
                with dispatcher.push_slot(args.owner):
                    signal.signal(signal.SIGALRM, push_deadline)
                    signal.alarm(int(os.environ.get("KAGGLE_PUSH_WORKER_DEADLINE", "180")))
                    reply = api.kernels_push(str(folder), timeout=str(round(args.hours*3600)))
            except requests.HTTPError as error:
                body = error.response.text.lower()
                tags = [tag for tag in ("quota", "phone", "verification", "internet", "session count",
                                        "timeout", "duration", "minimum", "maximum", "available", "session")
                        if tag in body]
                print(json.dumps({"state": "review", "reason": f"push_http_{error.response.status_code}",
                                  "diagnostics": tags}))
                return
            if not dispatcher.accepted(reply, ref):
                invalid_inputs = any(getattr(reply, f"invalid_{kind}_sources")
                                     for kind in ("kernel", "dataset", "competition", "model"))
                print(json.dumps({"state": "review" if invalid_inputs else "rejected",
                                  "reason": "invalid_inputs" if invalid_inputs else "kaggle_rejected"}))
                return
        try:
            version = dispatcher.confirm_submission(api, ref, folder)
        except requests.HTTPError as error:
            print(json.dumps({"state": "review", "reason": f"confirm_http_{error.response.status_code}"}))
            return
        status = dispatcher.read_call(lambda: api.kernels_status(f"{ref}/{version}")).status.name
        print(json.dumps({"state": "submitted", "version": version, "remote_status": status}))


def call(owner, op, value="", hours=0, timeout=120):
    env = {**os.environ, "KAGGLE_PUSH_WORKER_DEADLINE": str(timeout)}
    out = subprocess.run([*AS, owner, "--", sys.executable, str(Path(__file__).resolve()),
                          "child", owner, op, value, str(hours)], text=True, capture_output=True,
                         cwd=ROOT, env=env, timeout=None if op == "push" else timeout, check=True)
    return out.stdout.strip().splitlines()[-1]


def run_directory(job):
    return (RUN/job["case"]/job["method"]/f"seed-{job['seed']}"/job["role"]
            /job["ref"]/f"v{job['version']}")


def pull_directory(job):
    dest = run_directory(job)
    legacy = RUN/"pulls"/job["ref"]/f"v{job['version']}"
    if legacy.is_symlink():
        if legacy.resolve() != dest.resolve():
            raise RuntimeError(f"Unexpected run link: {legacy}")
    elif legacy.exists():
        if dest.exists():
            raise RuntimeError(f"Two output directories for {exact(job)}")
        return legacy
    else:
        legacy.parent.mkdir(parents=True, exist_ok=True)
        legacy.symlink_to(os.path.relpath(dest, legacy.parent), target_is_directory=True)
    return dest


def collect(job):
    ref = f"{job['ref']}/{job['version']}"
    status = call(job["owner"], "status", ref)
    if status not in {"COMPLETE", "ERROR"}:
        return {"status": status}
    dest = pull_directory(job)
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
        j["seed"] != 42, j["role"] != "training", j["method"] != "mobihet",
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


def launch(goal, owner, hours, ledger, path, parent=None, session=1, parent_urls=None):
    notebook = build(goal["case"], goal["method"], goal["seed"], owner, session_hours=hours,
                     count=goal["role"] == "flops", parent=parent, session=session, parent_urls=parent_urls)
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
    refs = set(args.collect_refs or ())
    while True:
        for job in ledger:
            if job["owner"] not in owners or job["state"] not in {"reserved", "review"}:
                continue
            result = response(job["owner"], "confirm", job["directory"], job["hours"])
            if result["state"] == "submitted":
                job.update(result)
                write(ledger_file, ledger)
        pending = [job for job in ledger if job["owner"] in owners and job.get("version")
                   and (not refs or exact(job) in refs)
                   and collection.get(exact(job), {}).get("status")
                   not in {"PASS", "NEEDS_CONTINUATION", "AUDIT_FAILED", "CANCEL_ACKNOWLEDGED"}]
        with ThreadPoolExecutor(max_workers=2) as pool:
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
                    seen_file = RUN/"continue-seen.json"           # owner rule: continue >= 15 min after COMPLETE
                    seen = read(seen_file) if seen_file.exists() else {}
                    first = seen.setdefault(exact(job), time.time())
                    write(seen_file, seen)
                    if time.time() - first >= 900:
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
    child_parser.add_argument("op", choices=("status", "capacity", "push", "confirm", "output-urls", "dataset-access"))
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
    run_parser.add_argument("--collect-refs", nargs="+", help="Limit collection to these exact kernel versions")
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
