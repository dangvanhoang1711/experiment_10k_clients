"""Build and push the 10k single-model FLOP notebooks, one backbone per owner, recording exact refs.

    python scripts/compute/push_single_10k_count.py dagsnet=OWNER bert=OWNER ... [--hours 9]
    python scripts/compute/push_single_10k_count.py mobihet=OWNER --jobs bert-mobihet --revision c2   # rerun of named jobs

Pushes go through scripts/kaggle_mixed_10k.py's guarded child (shared 120 s push slot, confirm_submission). A push whose
reply is lost is not repeated blindly: the next run confirms the existing slug first.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"scripts"))
import kaggle_mixed_10k as k  # noqa: E402
from scripts.compute.build_single_10k_count import build  # noqa: E402

LEDGER = ROOT/"runs/single-10k-cost/submissions.json"


def exists(owner, ref):
    for _ in range(5):
        r = subprocess.run([*k.AS, owner, "--", "kaggle", "kernels", "status", ref], capture_output=True, text=True,
                           timeout=180, cwd=ROOT)
        t = ((r.stdout + r.stderr).strip().splitlines() or [""])[-1]
        if "has status" in t:
            return True
        if "kernels.get' was denied" in t or "404" in t:
            return False
        time.sleep(10)
    raise SystemExit(f"existence of {ref} unknown")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    global LEDGER
    ap.add_argument("assign", nargs="+", help="backbone=owner")
    ap.add_argument("--hours", type=float, default=9)
    ap.add_argument("--jobs", default="", help="comma-separated job names (default: the backbone's 14 baselines)")
    ap.add_argument("--revision", default="c1")
    ap.add_argument("--group-rows", type=int, default=4096, help="64 = g1 recount (06/12)")
    ap.add_argument("--job-timeout", type=int, default=5400)
    ap.add_argument("--ledger", type=Path, default=LEDGER)
    a = ap.parse_args()
    LEDGER = a.ledger
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else []
    for item in a.assign:
        backbone, owner = item.split("=")
        slug = f"single10k-count-{backbone}-{a.revision}"
        if any(j["slug"] == slug and j.get("version") for j in ledger):
            print("SKIP already submitted", slug, flush=True)
            continue
        job = build(owner, backbone, a.hours, [j for j in a.jobs.split(",") if j], a.revision, a.group_rows, a.job_timeout)
        job["state"] = "reserved"
        ledger.append(job)
        k.write(LEDGER, ledger)
        op = "confirm" if exists(owner, job["ref"]) else "push"
        job.update(k.response(owner, op, job["directory"], a.hours))
        k.write(LEDGER, ledger)
        print(job["state"], job["ref"], job.get("version", ""), job.get("remote_status", ""), job.get("reason", ""),
              flush=True)


if __name__ == "__main__":
    main()
