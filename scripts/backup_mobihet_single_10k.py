"""Back up the checkpoints of the official 10k single-model MobiHet runs (la_mode=off) to local disks (owner 29/11/2026).

    python scripts/backup_mobihet_single_10k.py [--loop 1200]

Read-only on Kaggle. Sources: runs/mobihet-single-10k/submissions.json + collection.json (exact versions audited by
scripts/mobihet_single_10k.py). Every COMPLETE session of the ledger is kept, as many as the disks hold:
  1. final sessions (PASS, R50) first; 2. intermediate sessions (CONTINUED) only while the free space still covers the
     estimated size of every final session not yet backed up.
Destination: ORICO .../experiment_10k_clients/single-10k-mobihet-checkpoints/<backbone>/seed-<s>/<owner>/<slug>/v<n>/, or
runs/mobihet-single-10k/checkpoints/... when ORICO lacks room (local keeps >= 20 GiB free). Per version: the run directory
(state.pt, state_rank1.pt, config.json, rounds.jsonl, cms, models/) + manifests, SHA-256 of every file in receipt.json,
state.pt loaded with weights_only=True (round == last row of rounds.jsonl). State in runs/mobihet-single-10k/backup.json.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT/"runs/mobihet-single-10k"
STATE = RUN/"backup.json"
ORICO = Path("/run/media/odixe/ORICO/experiment-data/experiment_10k_clients/single-10k-mobihet-checkpoints")
LOCAL = RUN/"checkpoints"
SKILL = ROOT/".agents/skills/kaggle-training-notebook/scripts"
AS = [sys.executable, str(SKILL/"kaggle_as.py")]
GIB = 1 << 30
MARGIN, LOCAL_KEEP = 8 * GIB, 20 * GIB
PARAMS = {"dagsnet": 398672, "bert": 77904, "cnn-bigru-attention": 118416, "mlp": 7600, "tabm": 6548, "sae": 7613}
VERIFIED_BACKUPS = {"BACKED_UP", "RELEASE_ONLY"}


def read(p, d):
    return json.loads(p.read_text()) if p.exists() else d


def write(p, v):
    t = p.with_suffix(".tmp")
    t.write_text(json.dumps(v, indent=2) + "\n")
    t.replace(p)


def estimate(job):
    """Per-client private models fp32 (+ 10% for rounds, cms, global tensors)."""
    return int(10003 * PARAMS[job["backbone"]] * 4 * 1.1)


def free(path):
    path.mkdir(parents=True, exist_ok=True)
    return shutil.disk_usage(path).free


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def verify(dest, job):
    import torch
    run = dest/job["run"]
    rows = [json.loads(x) for x in (run/"rounds.jsonl").read_text().splitlines() if x.strip()]
    st = torch.load(run/"state.pt", map_location="cpu", weights_only=True, mmap=True)
    rank1 = torch.load(run/"state_rank1.pt", map_location="cpu", weights_only=True, mmap=True)
    assert st["round"] == rank1["round"] == rows[-1]["round"], (st["round"], rank1["round"], rows[-1]["round"])
    cfg = read(run/"config.json", {})
    for key in ("method", "cfg", "hp"):
        assert st[key] == cfg[key], key
    files = {p.relative_to(dest).as_posix(): {"bytes": p.stat().st_size, "sha256": sha(p)}
             for p in sorted(dest.rglob("*")) if p.is_file() and p.name != "receipt.json"}
    receipt = {"ref": f"{job['ref']}/{job['version']}", "run": job["run"], "round": st["round"], "files": files}
    (dest/"receipt.json").write_text(json.dumps(receipt, indent=2))
    return receipt


def once():
    ledger, collection, state = read(RUN/"submissions.json", []), read(RUN/"collection.json", {}), read(STATE, {})
    jobs = {f"{j['ref']}/{j['version']}": j for j in ledger if j.get("version")}
    final = [r for r, e in collection.items() if e.get("status") == "PASS" and r in jobs]
    middle = [r for r, e in collection.items() if e.get("status") == "CONTINUED" and r in jobs]
    pending_final = {(jobs[r]["backbone"], jobs[r]["seed"]) for r in jobs if (jobs[r]["backbone"], jobs[r]["seed"]) not in
                     {(jobs[f]["backbone"], jobs[f]["seed"]) for f in final
                      if state.get(f, {}).get("status") in VERIFIED_BACKUPS}}
    reserve = sum(int(10003 * PARAMS[b] * 4 * 1.1) for b, _ in pending_final)
    for ref in final + middle:
        if state.get(ref, {}).get("status") in VERIFIED_BACKUPS:
            continue
        job = jobs[ref]
        need = estimate(job) + MARGIN
        if ref in middle and free(ORICO.parent) + max(0, free(ROOT) - LOCAL_KEEP) - reserve < need:
            state[ref] = {"status": "WAIT_SPACE_INTERMEDIATE", "need_GiB": round(need / GIB, 1)}
            continue
        sub = Path(job["backbone"])/f"seed-{job['seed']}"/job["ref"]/f"v{job['version']}"
        if free(ORICO.parent) >= need:
            dest = ORICO/sub
        elif free(ROOT) - LOCAL_KEEP >= need:
            dest = LOCAL/sub
        else:
            state[ref] = {"status": "NO_SPACE", "need_GiB": round(need / GIB, 1)}
            write(STATE, state)
            print(time.strftime("%F %T"), "NO_SPACE", ref, flush=True)
            continue
        pattern = (r"^(experiment_manifest\.json|source_manifest\.json|RUN_STATUS\.json|"
                   rf"{job['run']}/(state\.pt|state_rank1\.pt|config\.json|rounds\.jsonl|.*\.jsonl|cms_r\d+\.npz|models/.*))$")
        p = subprocess.run([*AS, job["owner"], "--", sys.executable, str(SKILL/"pull_kernel_output.py"), ref, "-p",
                            str(dest), "-j", "64", "--pattern", pattern, "--passes", "3"], cwd=ROOT,
                           capture_output=True, text=True, timeout=6 * 3600)
        if p.returncode:
            state[ref] = {"status": "PULL_FAILED", "rc": p.returncode, "path": str(dest)}
        else:
            try:
                r = verify(dest, job)
                state[ref] = {"status": "BACKED_UP", "path": str(dest), "round": r["round"],
                              "bytes": sum(f["bytes"] for f in r["files"].values()),
                              "kind": "final" if ref in final else "intermediate"}
            except Exception as e:                                    # noqa: BLE001 - recorded for review
                state[ref] = {"status": "VERIFY_FAILED", "reason": f"{type(e).__name__}: {e}"[:300], "path": str(dest)}
        write(STATE, state)
        print(time.strftime("%F %T"), state[ref]["status"], ref, state[ref].get("round", ""),
              round(state[ref].get("bytes", 0) / GIB, 2), "GiB", flush=True)
    write(STATE, state)
    done = {(jobs[r]["backbone"], jobs[r]["seed"]) for r in final if state.get(r, {}).get("status") in VERIFIED_BACKUPS}
    print(time.strftime("%F %T"), f"BACKUP_FINAL {len(done)}/18", flush=True)
    return len(done) == 18 and all(state.get(r, {}).get("status") in VERIFIED_BACKUPS for r in middle)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--loop", type=int, default=0)
    a = ap.parse_args()
    while not once() and a.loop:
        time.sleep(a.loop)


if __name__ == "__main__":
    main()
