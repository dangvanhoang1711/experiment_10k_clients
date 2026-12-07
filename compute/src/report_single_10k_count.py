"""Audit the 10k single-model FLOP traces and write compute/results/10k-single-model-compute.csv.

    python compute/src/report_single_10k_count.py PULL_DIR [PULL_DIR ...] [--expect 84] [--out CSV]

Each PULL_DIR is one pulled notebook version (experiment_manifest.json, clients.parquet, compute/<job>.count.json).
Checks per trace (as scripts/audit_mixed_10k.py audit_count): status done, count mode, 200-client panel equal to the
manifest's (ids SHA-256), real rows = the panel's train+val rows, detailed rows sum to the coarse table, argv carries the
locked count settings. Totals (../experiment docs/research/compute.md): panel R50 = bootstrap + R1 + 49 x R2 (train +
round_other), evaluation and preprocessing in their own columns; CANPerFL = FedAvg panel R50 + its own stage
(bootstrap + R1 + 9 x R2 of the 10 fine-tune epochs). The 10k estimate scales the panel total by all train+val rows over
the panel's rows (first order: padding and fixed server work are not linear in clients).
"""
import argparse
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
PHASES = ("preprocessing", "bootstrap", "r1.train", "r1.round_other", "r2.train", "r2.round_other", "r1.eval", "r2.eval")
CONV = ("formula", "arithmetic_estimate", "element_work")
GROUP_ROWS = 4096
BACKBONES = ("dagsnet", "bert", "cnn-bigru-attention", "mlp", "tabm", "sae")


def sizes(parquet):
    t = pq.read_table(parquet).sort_by("client_id")
    assert np.array_equal(t["client_id"].to_numpy(), np.arange(len(t)))
    return t["train"].to_numpy().astype(np.int64) + t["val"].to_numpy().astype(np.int64)


def audit(trace, job, manifest, train):
    ids = manifest["panel"]
    assert trace["status"] == "done" and trace["mode"] == "count", (job, trace["status"])
    assert trace["panel"] == len(ids) == len(set(ids)) == 200, job
    assert trace["rows"]["panel_ids_sha256"] == hashlib.sha256(np.asarray(sorted(ids), dtype="<i8").tobytes()).hexdigest()
    assert trace["rows"]["real_rows"] == int(train[ids].sum()), (job, trace["rows"]["real_rows"])
    argv = trace["argv"]
    method = job[len(next(b for b in BACKBONES if job.startswith(b + "-"))) + 1:]
    runner = {"mobihet": "mobihet_budget" if job.startswith("bert-") else "mobihet_l4"}.get(method, method)
    assert trace["method"] == runner and argv[argv.index("--method") + 1] == runner, job
    stop = "--until" if "--until" in argv else "--stop-after"
    assert argv[argv.index(stop) + 1] == "2" and argv[argv.index("--rounds") + 1] == (
        "10" if method == "canperfl" else "50"), job
    sets = argv[argv.index("--set") + 1:]
    assert f"group_rows={GROUP_ROWS}" in sets and "seed=42" in sets, job
    if method == "mobihet":
        assert "la_mode=off" in sets, job
    assert trace["detail"] and all(r["operations"] >= 0 for r in trace["detail"])
    phases = {}
    for r in trace["detail"]:
        c = phases.setdefault((r["phase"], r["device"]), [0, 0])
        c[r["convention"] != "formula"] += r["operations"]
    assert phases == {(r["phase"], r["device"]): [r["mm_flops"], r["other_ops"]] for r in trace["ops"]}, job
    assert {p for p, _ in phases} <= set(PHASES), (job, {p for p, _ in phases})
    return {f"{p}/{c}": sum(r["operations"] for r in trace["detail"] if r["phase"] == p and r["convention"] == c)
            for p in PHASES for c in CONV}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pulls", nargs="+", type=Path)
    ap.add_argument("--expect", type=int, default=90)
    ap.add_argument("--out", type=Path, default=ROOT/"compute/results/10k-single-model-compute.csv")
    ap.add_argument("--group-rows", type=int, default=4096, help="64 = g1 recount (06/12)")
    a = ap.parse_args()
    global GROUP_ROWS
    GROUP_ROWS = a.group_rows
    found = {}
    for pull in a.pulls:
        manifest = json.loads((pull/"experiment_manifest.json").read_text())
        train = sizes(pull/"clients.parquet")
        for job in manifest["jobs"]:
            path = pull/"compute"/f"{job}.count.json"
            if not path.exists():
                continue
            trace = json.loads(path.read_text())
            if trace.get("status") != "done":
                continue
            assert job not in found, f"{job} in two pulls"
            found[job] = dict(values=audit(trace, job, manifest, train), source=str(pull.resolve().relative_to(ROOT)),
                              panel_rows=int(train[manifest["panel"]].sum()), total_rows=int(train.sum()),
                              source_sha256=manifest["source_sha256"],
                              trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    rows = []
    for job, f in sorted(found.items()):
        backbone = next(b for b in BACKBONES if job.startswith(b + "-"))
        method = job[len(backbone) + 1:]
        v = f["values"]
        row = dict(backbone=backbone, method=method, seed=42, source=f["source"], **v)
        for c in CONV:
            r2 = v[f"r2.train/{c}"] + v[f"r2.round_other/{c}"]
            stage = v[f"bootstrap/{c}"] + v[f"r1.train/{c}"] + v[f"r1.round_other/{c}"]
            row[f"panel_r50_{c}"] = stage + (9 if method == "canperfl" else 49) * r2
        rows.append(row)
    by = {(r["backbone"], r["method"]): r for r in rows}
    rows = [r for r in rows if r["method"] != "canperfl" or (r["backbone"], "fedavg") in by]
    for r in rows:
        f = found[f"{r['backbone']}-{r['method']}"]
        if r["method"] == "canperfl":
            fed = by[(r["backbone"], "fedavg")]
            for c in CONV:
                r[f"canperfl_stage_{c}"] = r[f"panel_r50_{c}"]
                r[f"panel_r50_{c}"] += fed[f"panel_r50_{c}"]
        for c in CONV:
            r[f"estimated_10k_r50_{c}"] = round(Fraction(r[f"panel_r50_{c}"] * f["total_rows"], f["panel_rows"]))
        fed = by.get((r["backbone"], "fedavg"))
        r["x_fedavg_formula_plus_arithmetic"] = (
            (r["panel_r50_formula"] + r["panel_r50_arithmetic_estimate"]) /
            (fed["panel_r50_formula"] + fed["panel_r50_arithmetic_estimate"]) if fed else "")
        r.update(panel_clients=200, panel_train_rows=f["panel_rows"], all_train_rows=f["total_rows"],
                 source_sha256=f["source_sha256"], trace_sha256=f["trace_sha256"])
    cols = ["backbone", "method", "seed", "source", *[f"{p}/{c}" for p in PHASES for c in CONV],
            *[f"panel_r50_{c}" for c in CONV], *[f"estimated_10k_r50_{c}" for c in CONV],
            *[f"canperfl_stage_{c}" for c in CONV], "x_fedavg_formula_plus_arithmetic",
            "panel_clients", "panel_train_rows", "all_train_rows", "source_sha256", "trace_sha256"]
    order = {b: i for i, b in enumerate(BACKBONES)}
    rows.sort(key=lambda r: (order[r["backbone"]], r["method"]))
    tmp = a.out.with_suffix(".tmp")
    with tmp.open("w", newline="") as h:
        w = csv.DictWriter(h, cols, restval="")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(a.out)
    print(f"{a.out.name}: {len(rows)}/{a.expect} audited traces")
    if len(rows) != a.expect:
        raise SystemExit(f"{a.expect - len(rows)} traces missing")


if __name__ == "__main__":
    main()
