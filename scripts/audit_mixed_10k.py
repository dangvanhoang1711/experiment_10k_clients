"""Verify mixed Kaggle artifacts and derive per-run cost and metrics."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core import data, metrics
from core.model_assignment import load_assignment
from scripts.mixed_10k_communication import communication

ASSIGNMENTS = ROOT / "experiments/mixed-model-10k-v1"
COMM = ("comm_uplink_B", "comm_downlink_B", "comm_bootstrap_uplink_B", "comm_bootstrap_downlink_B")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def dataset_counts(path):
    if digest(path) != data.CONTRACT["sidecar_sha256"]["clients.parquet"]:
        raise ValueError("Dataset sidecar digest differs from the locked contract")
    table = pq.read_table(path, columns=["client_id", "train", "val", "test"]).sort_by("client_id")
    assert np.array_equal(table["client_id"].to_numpy(), np.arange(data.N_CLIENTS))
    return table["train"].to_numpy() + table["val"].to_numpy(), table["test"].to_numpy()


def config_identity(config, manifest):
    assert config["dataset"] == manifest["dataset"] == data.CONTRACT["dataset"]
    assert config["dataset_sha256"] == data.CONTRACT_SHA256
    assert config["case"] == manifest["case"] and config["method"] == manifest["method"]
    assert config["hp"]["seed"] == manifest["seed"] and config["hp"]["rounds"] == 50
    assert config["assignment_sha256"] == manifest["assignment_sha256"] == digest(
        ASSIGNMENTS/f"{config['case']}.csv")
    assert config["backend"] == "compiled"
    assert config["source_sha256"] == manifest["source_sha256"]
    if config["method"] == "mobihet":                    # MobiHet = L4 without logit adjustment, as ../experiment
        from scripts.run_mixed_fl import MOBIHET_HP
        for item in MOBIHET_HP:
            key, value = item.split("=", 1)
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                pass
            assert config["hp"][key] == value, key
        assert config["hp"]["la_mode"] == "off"
    if "cnn_loss_scale" in manifest:
        cnn = config["groups"]["cnn-bigru-attention"]
        assert cnn["train_amp"] and cnn["loss_scale"] == manifest["cnn_loss_scale"]


def audit_rounds(out, config, assignment, test_sizes, last):
    ids = np.array(config["clients"])
    groups = {m: np.array([assignment[int(cid)] == m for cid in ids]) for m in config["groups"]}
    assert set(groups) == {assignment[int(cid)] for cid in ids}
    rows = [json.loads(line) for line in (out/"rounds.jsonl").read_text().splitlines()]
    rows = [row for row in rows if row["round"] <= last]
    assert [row["round"] for row in rows] == list(range(1, last + 1))
    views = {"client"} if config["method"] in ("mobihet", "pfedes") else {"client", "client_proto"}
    for row in rows:
        r = row["round"]
        assert row["applied_steps"] > 0 and 0 <= row["skipped_frac"] < .01 and np.isfinite(row["train_loss"])
        for model in groups:
            assert row[f"health/{model}/applied_steps"] > 0 and 0 <= row[f"health/{model}/skipped_frac"] < .01
            if config["method"] == "mobihet":
                assert row[f"health/{model}/finite"]
        for key, value in communication(config, row, r).items():
            assert row[key] == value >= 0
        with np.load(out/f"cms_r{r:03d}.npz", allow_pickle=False) as archive:
            assert np.array_equal(archive["ids"], ids)
            assert set(archive.files) == views | {"ids"}
            for view in views:
                cms = archive[view]
                assert cms.shape == (len(ids), 16, 16) and cms.dtype.kind in "iu" and cms.min() >= 0
                if test_sizes is not None:
                    assert np.array_equal(cms.sum(axis=(1, 2)), test_sizes[ids])
                else:
                    assert (cms.sum(axis=(1, 2)) > 0).all()
                for label, matrices in [(view, cms), *((f"model/{m}/{view}", cms[mask]) for m, mask in groups.items())]:
                    for name, value in metrics.summary(matrices).items():
                        assert np.allclose(row[f"{label}/{name}"], value, rtol=0, atol=1e-12), (r, label, name)
    return rows


def audit_count(dest, manifest, assignment, train_sizes):
    config, trace = read(dest/"flops_config.json"), read(dest/"flops.json")
    config_identity(config, manifest)
    ids = config["clients"]
    assert len(ids) == len(set(ids)) == trace["panel"] == 200
    assert set(ids) <= assignment.keys() and set(config["groups"]) == {assignment[c] for c in ids}
    assert trace["status"] == "done" and trace["mode"] == "count" and trace["method"] == config["method"]
    assert trace["rows"]["real_rows"] == int(train_sizes[ids].sum())
    assert trace["detail"] and all(row["operations"] >= 0 for row in trace["detail"])
    phases = {}
    for row in trace["detail"]:
        key = row["phase"], row["device"]
        counter = phases.setdefault(key, [0, 0])
        counter[row["convention"] != "formula"] += row["operations"]
    assert phases == {(row["phase"], row["device"]): [row["mm_flops"], row["other_ops"]] for row in trace["ops"]}
    values = {}
    panel_train_rows = int(train_sizes[ids].sum())
    total_train_rows = int(train_sizes.sum())
    for phase in ("bootstrap", "r1.train", "r1.round_other", "r2.train", "r2.round_other", "r1.eval", "r2.eval"):
        for convention in ("formula", "arithmetic_estimate", "element_work"):
            values[f"{phase}/{convention}"] = sum(
                row["operations"] for row in trace["detail"]
                if row["phase"] == phase and row["convention"] == convention
            )
    for convention in ("formula", "arithmetic_estimate", "element_work"):
        bootstrap, r1_train, r1_other, r2_train, r2_other, _, _ = [
            values[f"{phase}/{convention}"] for phase in
            ("bootstrap", "r1.train", "r1.round_other", "r2.train", "r2.round_other", "r1.eval", "r2.eval")
        ]
        panel_total = bootstrap + r1_train + r1_other + 49 * (r2_train + r2_other)
        values[f"panel_r50_{convention}"] = panel_total
        # First-order scale estimate. Fixed server work and batch padding are not linear in client count.
        values[f"estimated_10k_r50_{convention}"] = round(Fraction(panel_total * total_train_rows, panel_train_rows))
    return {**values, "panel_clients": len(ids), "panel_train_rows": panel_train_rows,
            "panel_ids_sha256": hashlib.sha256(np.asarray(ids, dtype="<i8").tobytes()).hexdigest(),
            "trace_sha256": digest(dest/"flops.json")}


def audit(dest, job):
    manifest = read(dest/"experiment_manifest.json")
    for key in ("case", "method", "seed", "role", "session", "source_hashes", "source_sha256", "assignment_sha256"):
        assert manifest[key] == job[key], key
    assert manifest.get("cnn_loss_scale") == job.get("cnn_loss_scale")
    assert read(dest/"source_manifest.json") == manifest["source_hashes"]
    assert manifest["clients"] == data.N_CLIENTS
    assignment = load_assignment(ASSIGNMENTS, manifest["case"])
    train_sizes, test_sizes = dataset_counts(dest/"clients.parquet")
    if manifest["role"] == "flops":
        return {"status": "PASS", "compute": audit_count(dest, manifest, assignment, train_sizes)}
    out = dest/("smoke" if manifest["role"] == "probe" else "training")
    config, cp = read(out/"config.json"), read(out/"checkpoint.json")
    config_identity(config, manifest)
    assert config["world"] == 2
    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    assert config_hash == cp["config_sha256"]
    assert set(cp["rank_sha256"]) == {"state_rank0.pt", "state_rank1.pt"}
    assert all(re.fullmatch("[a-f0-9]{64}", h) for h in cp["rank_sha256"].values())
    last = cp["round"]
    assert 1 <= last <= 50
    if manifest["role"] == "probe":
        assert last == 2 and (dest/"SMOKE_PASS.json").is_file()
        assert len(config["clients"]) == (200 if manifest["method"] == "mobihet" else 30)
        if config["smoke_rows"]:
            test_sizes = test_sizes.clip(max=config["smoke_rows"])
    else:
        assert config["clients"] == list(range(data.N_CLIENTS)) and config["smoke_rows"] == 0
    rows = audit_rounds(out, config, assignment, test_sizes, last)
    if (out/"RUN_STATUS.json").exists():
        status = read(out/"RUN_STATUS.json")
        assert status["last_round"] == last and status["config_sha256"] == config_hash
    summary = {key: sum(r[key] for r in rows) for key in COMM}
    summary["comm_total_B"] = sum(summary.values())
    target = 2 if manifest["role"] == "probe" else 50
    result = dict(status="PASS" if last == target else "NEEDS_CONTINUATION",
                  last_round=last, cost=summary, metrics={k: v for k, v in rows[-1].items() if "/f1_macro" in k})
    if last < 50 and manifest["role"] == "training":
        names = ["config.json", "checkpoint.json", "rounds.jsonl", *[f"cms_r{r:03d}.npz" for r in range(1, last + 1)]]
        if len((out/"rounds.jsonl").read_text().splitlines()) > last:
            # Preserve the published bytes; the runner trims uncommitted rows after loading.
            assert all(json.loads(s)["round"] > last for s in (out/"rounds.jsonl").read_text().splitlines()[last:])
        result["parent"] = {
            "ref": job["ref"], "version": job["version"], "source_hashes": manifest["source_hashes"],
            "checkpoint": cp,
            "files": {**{name: digest(out/name) for name in names},
                      **{f"checkpoint-r{last:03d}/{name}": h for name, h in cp["rank_sha256"].items()}},
        }
    return result
