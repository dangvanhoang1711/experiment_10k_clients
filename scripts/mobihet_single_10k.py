"""Launch, collect, audit and continue the 10k single-model MobiHet runs (6 backbones x seeds 41/42/43; owner 29/11/2026).

    python scripts/mobihet_single_10k.py launch dagsnet:42:OWNER [bert:41:OWNER ...] [--retry-failed]
    python scripts/mobihet_single_10k.py collect [--loop 1200]
    python scripts/mobihet_single_10k.py report      # reports/archive/mobihet-pre-dt/10k-single-model-mobihet.{csv,md} from audited PASS (also after collect)

Ledger runs/mobihet-single-10k/submissions.json (exact refs), collection.json (audit per exact version).
collect: for every version not final, read status; on COMPLETE/ERROR pull the run's small artifacts (never the state
files) and audit them. R50 -> PASS: manifest/source/config identity (method, MOBIHET_HP incl. la_mode=off, dataset contract,
10,003 clients), contiguous rounds 1..50, per-client test counts = clients.parquet, the 10 metrics of every view recomputed
from cms_r050.npz equal rounds.jsonl. Below R50 after COMPLETE -> NEEDS_CONTINUATION: pushed on the same owner (same
source, next session) once COMPLETE was first seen >= 15 minutes ago and the owner has a free slot and quota
(owner rule for this repo's loops). ERROR below R50 -> FAILED for review (no automatic retry); launch --retry-failed
starts the next attempt from round 1 when every earlier attempt of that backbone/seed is FAILED.
"""
import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"scripts"))
RUN = ROOT/"runs/mobihet-single-10k"
LEDGER, COLLECTION, SEEN = RUN/"submissions.json", RUN/"collection.json", RUN/"continue-seen.json"
SKILL = ROOT/".agents/skills/kaggle-training-notebook/scripts"
AS = [sys.executable, str(SKILL/"kaggle_as.py")]
CLIENTS = ROOT/"runs/mixed-10k/dataset/clients.parquet"


def read(p, d):
    return json.loads(p.read_text()) if p.exists() else d


def write(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_suffix(".tmp")
    t.write_text(json.dumps(v, indent=2) + "\n")
    t.replace(p)


def kaggle(owner, *args, timeout=180):
    rc, out = 124, []
    for _ in range(3):
        try:
            r = subprocess.run([*AS, owner, "--", "kaggle", *args], capture_output=True, text=True, timeout=timeout, cwd=ROOT)
            rc, out = r.returncode, (r.stdout + r.stderr).strip().splitlines()
        except subprocess.TimeoutExpired:
            rc, out = 124, []
        if rc == 0 or any("denied" in x or "404" in x for x in out[-1:]):
            break
        time.sleep(10)
    return rc, out


def status(owner, ref):
    rc, out = kaggle(owner, "kernels", "status", ref)
    line = out[-1] if out else ""
    return line.rsplit(".", 1)[-1].strip('"') if "has status" in line else "UNKNOWN"


def exists(owner, ref):
    for _ in range(5):
        rc, out = kaggle(owner, "kernels", "status", ref)
        t = out[-1] if out else ""
        if "has status" in t:
            return True
        if "denied" in t or "404" in t:
            return False
        time.sleep(10)
    raise RuntimeError(f"existence of {ref} unknown")


def push(job, ledger):
    import kaggle_mixed_10k as k
    job["state"] = "reserved"
    ledger.append(job)
    write(LEDGER, ledger)
    op = "confirm" if exists(job["owner"], job["ref"]) else "push"
    job.update(k.response(job["owner"], op, job["directory"], job["hours"]))
    write(LEDGER, ledger)
    print(time.strftime("%F %T"), job["state"], job["ref"], job.get("version", ""), job.get("remote_status", ""),
          job.get("reason", ""), flush=True)
    return job


def launch(specs, hours, retry_failed=False):
    from scripts.build_mobihet_single_10k import build
    ledger, collection = read(LEDGER, []), read(COLLECTION, {})
    for spec in specs:
        backbone, seed, owner = spec.split(":")
        prior = [j for j in ledger if j["backbone"] == backbone and j["seed"] == int(seed) and j.get("version")]
        failed = all(collection.get(f"{j['ref']}/{j['version']}", {}).get("status") == "FAILED" for j in prior)
        if prior and not (retry_failed and failed):
            print("SKIP already launched", spec, flush=True)
            continue
        attempt = 1 + max((j.get("attempt", 1) for j in prior), default=0)
        push(build(owner, backbone, int(seed), max_hours=hours, attempt=attempt), ledger)


def verify_dataset(cfg, backbone, dest):
    from core import data

    assert cfg["clients"] == data.N_CLIENTS == 10003
    if "dataset_sha256" in cfg:
        assert cfg["dataset_sha256"] == data.CONTRACT_SHA256
        return

    # The original BERT runner checked the cache and mount but did not serialize the hash.
    assert (backbone, cfg["method"]) == ("bert", "mobihet_budget")
    manifest = read(dest/"experiment_manifest.json", {})
    assert manifest["dataset"] == "odixe0502/veremi-nextgen-v4-scaled-10k-clients"
    assert manifest["clients"] == data.N_CLIENTS
    hashes = read(dest/"source_manifest.json", {})
    assert hashes == manifest["source_hashes"]
    for name in ("core/data.py", "knowledge/dataset_contract.json"):
        assert hashes[name] == hashlib.sha256((ROOT/name).read_bytes()).hexdigest(), name


def audit(dest, job):
    from core import data, fl, metrics
    from scripts.run_mixed_fl import MOBIHET_HP
    import pyarrow.parquet as pq
    manifest = read(dest/"experiment_manifest.json", None)
    assert manifest and manifest["source_hashes"] == job["source_hashes"], "source manifest"
    assert read(dest/"source_manifest.json", None) == job["source_hashes"]
    for key in ("run", "backbone", "seed", "session"):
        assert manifest[key] == job[key], key
    assert manifest["la_mode"] == "off"
    run = dest/job["run"]
    cfg = read(run/"config.json", None)
    assert cfg["method"] == manifest["method"]
    verify_dataset(cfg, job["backbone"], dest)
    hp = cfg["hp"]
    assert hp["la_mode"] == "off" and int(hp["seed"]) == job["seed"] and int(hp["rounds"]) == 50
    for item in MOBIHET_HP:
        k, v = item.split("=", 1)
        try:
            v = json.loads(v)
        except json.JSONDecodeError:
            pass
        assert hp[k] == v, (k, hp[k], v)
    rows = [json.loads(x) for x in (run/"rounds.jsonl").read_text().splitlines() if x.strip()]
    last = rows[-1]["round"]
    assert [r["round"] for r in rows] == list(range(1, last + 1)), "rounds not contiguous"
    for row in rows:
        assert math.isfinite(row["train_loss"])
        assert 0 <= row["skipped_frac"] < 1
        lr = fl.cosine_lr(row["round"], hp["rounds"], hp["lr_max"], hp["lr_min"])
        assert math.isclose(row["lr"], lr, rel_tol=1e-12)
    out = {"last_round": last, "skipped_frac_max": max(r["skipped_frac"] for r in rows)}
    if last < 50:
        return out
    marker = read(dest/"RUN_STATUS.json", {})
    for key in ("method", "backbone", "seed", "session"):
        assert marker[key] == manifest[key], key
    assert marker["complete"] is True and marker["last_round"] == marker["target_round"] == last == 50
    assert marker["final"] == rows[-1]
    with CLIENTS.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == data.CONTRACT["sidecar_sha256"]["clients.parquet"]
    z = np.load(run/"cms_r050.npz")
    ids = z["ids"]
    t = pq.read_table(CLIENTS).sort_by("client_id")
    test = t["test"].to_numpy()
    assert np.issubdtype(ids.dtype, np.integer) and np.array_equal(np.sort(ids), np.arange(data.N_CLIENTS))
    views = [v for v in z.files if v != "ids"]
    assert "private" in views
    for v in views:
        cms = z[v]
        assert cms.shape == (10003, 16, 16)
        assert np.issubdtype(cms.dtype, np.integer) and (cms >= 0).all()
        assert np.array_equal(cms.sum((1, 2)), test[ids]), f"{v}: per-client test counts"
        s = metrics.summary(cms)
        for key in metrics.TEN:
            assert all(0 <= row[f"{v}/{key}"] <= 1 for row in rows), (v, key)
            assert abs(s[key] - rows[-1][f"{v}/{key}"]) < 1e-9, (v, key)
        out[v] = {key: float(s[key]) for key in metrics.TEN}
    for key in ("bytes_up", "bytes_down"):
        assert all(math.isfinite(r[key]) and r[key] >= 0 for r in rows), key
        out[f"{key}_mean"] = float(np.mean([r[key] for r in rows]))
    out["bootstrap"] = cfg["payload_bytes"]["bootstrap"]
    return out


METRICS = ("accuracy", "precision_macro", "precision_micro", "precision_weighted", "recall_macro", "recall_micro",
           "recall_weighted", "f1_macro", "f1_micro", "f1_weighted")
BACKBONES = ("dagsnet", "bert", "cnn-bigru-attention", "mlp", "tabm", "sae")


def report():
    """One row per audited PASS (private view, R50, recomputed from cms_r050.npz by audit) + a macro-F1 table."""
    import csv
    ledger, collection = read(LEDGER, []), read(COLLECTION, {})
    rows = []
    for job in ledger:
        ref = f"{job['ref']}/{job.get('version')}"
        e = collection.get(ref, {})
        if e.get("status") == "PASS":
            rows.append({"backbone": job["backbone"], "seed": job["seed"], "ref": ref, "round": e["last_round"],
                         **{m: e["private"][m] for m in METRICS}})
    rows.sort(key=lambda r: (BACKBONES.index(r["backbone"]), r["seed"]))
    out = ROOT / "reports/archive/mobihet-pre-dt/10k-single-model-mobihet.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["backbone", "seed", "ref", "round", *METRICS])
        w.writeheader()
        w.writerows(rows)
    lines = ["# MobiHet (L4, la_mode=off) — single-model 10k", "",
             f"Sinh bởi `scripts/mobihet_single_10k.py report`: {len(rows)}/18 run PASS. View private (mô hình riêng mỗi client),",
             "R50, 10 metric tính lại từ `cms_r050.npz` (10.003 client, số mẫu test mỗi client khớp `clients.parquet`).",
             "Đủ 10 metric từng run: [10k-single-model-mobihet.csv](10k-single-model-mobihet.csv).", "",
             "| Backbone | Seed 41 | Seed 42 | Seed 43 | Mean ± SD (macro F1) | Accuracy mean |", "|---|---:|---:|---:|---:|---:|"]
    for b in BACKBONES:
        mine = {r["seed"]: r for r in rows if r["backbone"] == b}
        f1 = [mine[s]["f1_macro"] for s in (41, 42, 43) if s in mine]
        acc = [mine[s]["accuracy"] for s in (41, 42, 43) if s in mine]
        cell = lambda s: f"{mine[s]['f1_macro']:.5f}" if s in mine else ""
        mean = (f"{np.mean(f1):.5f} ± {np.std(f1, ddof=1):.5f}" if len(f1) == 3 else "")
        lines.append(f"| {b} | {cell(41)} | {cell(42)} | {cell(43)} | {mean} | {f'{np.mean(acc):.5f}' if len(acc) == 3 else ''} |")
    lines.extend(("", "[Hướng dẫn tái lập](reproduction.md)."))
    out.with_suffix(".md").write_text("\n".join(lines) + "\n")
    return len(rows)


def capacity(owner):
    import kaggle_mixed_10k as k
    return k.refresh_capacity(owner)


def collect_once(pull_only=False):
    from scripts.build_mobihet_single_10k import build
    ledger, collection, seen = read(LEDGER, []), read(COLLECTION, {}), read(SEEN, {})
    for job in list(ledger):
        if not job.get("version"):
            continue
        ref = f"{job['ref']}/{job['version']}"
        prev = collection.get(ref, {})
        if prev.get("status") in ("PASS", "FAILED", "CONTINUED"):
            continue
        if prev.get("status") != "NEEDS_CONTINUATION":
            st = status(job["owner"], ref)
            entry = {"remote_status": st, "status": st}
            if st in ("COMPLETE", "ERROR"):
                dest = RUN/"kaggle"/job["ref"]/f"v{job['version']}"
                pattern = (r"^(RUN_STATUS\.json|experiment_manifest\.json|source_manifest\.json|"
                           rf"{job['run']}/(config\.json|rounds\.jsonl|cms_r050\.npz))$")
                try:
                    rc = subprocess.run([*AS, job["owner"], "--", sys.executable, str(SKILL/"pull_kernel_output.py"), ref,
                                         "-p", str(dest), "-j", "64", "--pattern", pattern, "--passes", "2"], cwd=ROOT,
                                        capture_output=True, text=True, timeout=1800).returncode
                except subprocess.TimeoutExpired:
                    rc = 124
                if rc:
                    entry = {"remote_status": st, "status": "UNKNOWN", "reason": f"pull rc {rc}"}
                else:
                    try:
                        res = audit(dest, job)
                        entry.update(res, path=str(dest))
                        entry["status"] = ("PASS" if res["last_round"] == 50 else
                                           "NEEDS_CONTINUATION" if st == "COMPLETE" else "FAILED")
                    except Exception as e:                            # noqa: BLE001 - recorded for review
                        entry.update(status="FAILED", reason=f"{type(e).__name__}: {e}"[:300], path=str(dest))
            if entry != prev:
                print(time.strftime("%F %T"), "COLLECT", ref, entry["status"], entry.get("last_round", ""),
                      entry.get("reason", ""), flush=True)
            collection[ref] = entry
            write(COLLECTION, collection)
            prev = entry
        if prev.get("status") == "NEEDS_CONTINUATION":
            first = seen.setdefault(ref, time.time())
            write(SEEN, seen)
            if pull_only or time.time() - first < 900:
                continue
            cap = capacity(job["owner"])
            if not cap or cap["active"] >= 2 or cap["hours"] < 4.5:
                print(time.strftime("%F %T"), "WAIT_SLOT", ref, cap, flush=True)
                continue
            child = build(job["owner"], job["backbone"], job["seed"], job["session"] + 1, ref,
                          min(11.5, math.floor((cap["hours"] - .25) * 10) / 10), job["source_hashes"],
                          attempt=job.get("attempt", 1))
            new = push(child, ledger)
            if new.get("version"):
                collection[ref]["status"] = "CONTINUED"
                collection[ref]["child"] = f"{new['ref']}/{new['version']}"
                write(COLLECTION, collection)
    final = {}
    for job in ledger:
        if job.get("version"):
            final[(job["backbone"], job["seed"])] = collection.get(f"{job['ref']}/{job['version']}", {}).get("status")
    done = sum(v == "PASS" for v in final.values())
    report()
    print(time.strftime("%F %T"), f"MOBIHET_SINGLE_PROGRESS {done}/18 PASS", flush=True)
    if pull_only and len(final) == 18 and done < 18 and all(
        s in {"PASS", "FAILED", "NEEDS_CONTINUATION"} for s in final.values()
    ):
        raise SystemExit("MobiHet collection complete with unresolved runs. See collection.json.")
    return done == 18


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("launch")
    l.add_argument("specs", nargs="+")
    l.add_argument("--hours", type=float, default=11.5)
    l.add_argument("--retry-failed", action="store_true")
    c = sub.add_parser("collect")
    c.add_argument("--loop", type=int, default=0)
    c.add_argument("--pull-only", action="store_true", help="Collect and audit without launching continuations")
    sub.add_parser("report")
    a = ap.parse_args()
    if a.cmd == "launch":
        launch(a.specs, a.hours, a.retry_failed)
    elif a.cmd == "report":
        print(report(), "PASS rows")
    else:
        while not collect_once(pull_only=a.pull_only) and a.loop:
            time.sleep(a.loop)


if __name__ == "__main__":
    main()
