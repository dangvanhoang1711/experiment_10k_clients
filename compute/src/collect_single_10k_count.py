"""Collector for the 10k single-model FLOP notebooks (read-only on Kaggle; never pushes).

    python compute/src/collect_single_10k_count.py [--loop 1200]

Ledger runs/single-10k-cost/submissions.json (exact refs written at push). For every COMPLETE/ERROR version not yet
pulled: pull compute/*.count.json + manifests with pull_kernel_output.py through kaggle_as.py, record per-job status in
runs/single-10k-cost/collection.json, then rebuild compute/results/10k-single-model-compute.csv from every audited pull.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"runs/single-10k-cost"
SKILL = ROOT/".agents/skills/kaggle-training-notebook/scripts"
AS = [sys.executable, str(SKILL/"kaggle_as.py")]
REPORT_ARGS = []
FILTER = r"^(clients\.parquet|experiment_manifest\.json|source_manifest\.json|COUNT_STATUS\.json|queue-gpu\d\.log|compute/.*\.count\.json)$"


def read(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def write(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    tmp.replace(path)


def status(owner, ref):
    for _ in range(3):
        r = subprocess.run([*AS, owner, "--", "kaggle", "kernels", "status", ref], capture_output=True, text=True,
                           timeout=180, cwd=ROOT)
        line = (r.stdout.strip().splitlines() or [""])[-1]
        if "has status" in line:
            return line.rsplit(".", 1)[-1].strip('"')
        time.sleep(10)
    return "UNKNOWN"


def once():
    ledger = read(RUN/"submissions.json", [])
    collection = read(RUN/"collection.json", {})
    for job in ledger:
        if not job.get("version"):
            continue
        ref = f"{job['ref']}/{job['version']}"
        if collection.get(ref, {}).get("pulled"):
            continue
        st = status(job["owner"], ref)
        entry = {"remote_status": st}
        if st in ("COMPLETE", "ERROR"):
            dest = RUN/"kaggle"/job["ref"]/f"v{job['version']}"
            p = subprocess.run([*AS, job["owner"], "--", sys.executable, str(SKILL/"pull_kernel_output.py"), ref, "-p",
                                str(dest), "-j", "64", "--pattern", FILTER, "--passes", "2"], cwd=ROOT,
                               capture_output=True, text=True, timeout=1800)
            if p.returncode == 0:
                jobs = {}
                for name in job["jobs"]:
                    f = dest/"compute"/f"{name}.count.json"
                    jobs[name] = json.loads(f.read_text()).get("status") if f.exists() else "missing"
                entry.update(pulled=True, path=str(dest), jobs=jobs)
            else:
                entry["pull_rc"] = p.returncode
        print(time.strftime("%F %T"), "COLLECT", ref, entry.get("remote_status"),
              {k: v for k, v in entry.get("jobs", {}).items() if v != "done"} if entry.get("pulled") else "", flush=True)
        collection[ref] = entry
        write(RUN/"collection.json", collection)
    pulls = [Path(e["path"]) for e in collection.values() if e.get("pulled")]
    if pulls:
        r = subprocess.run([sys.executable, str(ROOT/"compute/src/report_single_10k_count.py"), *map(str, pulls), *REPORT_ARGS],
                           cwd=ROOT, capture_output=True, text=True)
        print(time.strftime("%F %T"), "REPORT", (r.stdout + r.stderr).strip().splitlines()[-1:], flush=True)
        if r.returncode == 0:
            print("SINGLE_10K_FLOP_ALL_AUDITED", flush=True)
            return True
    return False


def main():
    global RUN, REPORT_ARGS
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--loop", type=int, default=0)
    ap.add_argument("--run", type=Path, default=ROOT/"runs/single-10k-cost", help="g1 recount: runs/single-10k-cost-g1")
    ap.add_argument("--report-args", default="", help="extra report args, e.g. '--group-rows 64 --expect 84 --out ...'")
    a = ap.parse_args()
    RUN, REPORT_ARGS = a.run, a.report_args.split()
    while not once() and a.loop:
        time.sleep(a.loop)


if __name__ == "__main__":
    main()
