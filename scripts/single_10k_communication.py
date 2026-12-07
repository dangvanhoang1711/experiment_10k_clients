"""Communication budget of the 10k single-model FL runs, by the experiment repo's 5k convention.

    python scripts/single_10k_communication.py ARTIFACTS_DIR [DIR ...] --dataset-zip ZIP [--expect 245]

ARTIFACTS_DIR holds the extracted results/artifacts/10k-final-artifacts/*.zip and results/artifacts/10k-final-artifacts-245-supplement.zip;
further DIRs add the audited R50 MobiHet versions (runs/mobihet-single-10k/kaggle/<owner>/<slug>/v<n>, final session only).
MobiHet is measured, not calculated: K * sum_r bytes_up_r | K * sum_r bytes_down_r | K * bootstrap (5k convention).
Each run is computed from its own config.json (clients K, payload_bytes, model size) and rounds.jsonl (R, PerFed-SKD
selected_frac). Formulas follow ../experiment/artifacts/communication-budget/compute/src_budget.py: simulated payload,
not network traffic; a download is counted once per receiving client; evaluation, checkpoints and logging are excluded.
Prototype uplinks count only present (client, class) pairs N_p on train+val, read from the locked dataset archive.
"""
import argparse
import csv
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core import data  # noqa: E402
from core.flat import Layout  # noqa: E402
from scripts.communication_budget_10k import class_support  # noqa: E402
from scripts.mobihet_single_10k import verify_dataset  # noqa: E402

C = data.N_CLS
BACKBONES = ("dagsnet", "bert", "cnn-bigru-attention", "mlp", "tabm", "sae")
METHODS = ("fedavg", "fedprox", "afpha", "fd_ids", "apfed", "lwfednids", "nilm", "perfedskd", "canperfl", "pfedes",
           "fedproto", "fedtgp", "tinyproto", "v2x_htfl", "mobihet")
RUNNER = {"mobihet_l4": "mobihet", "mobihet_budget": "mobihet"}
DENSE = ("fedavg", "fedprox", "afpha", "fd_ids", "apfed", "nilm")
PROTO = ("fedproto", "fedtgp", "tinyproto", "v2x_htfl")
SLUG = re.compile(r"(?:^|/)(" + "|".join(BACKBONES) + r")-10k-fl-")


def layout_size(backbone, cfg):
    """(P, B) by instantiating the run's model config on CPU (BERT from the bert/ package)."""
    if backbone != "bert":
        lay = Layout(cfg)
        return lay.P, lay.B
    code = ("import json,sys; sys.path.insert(0, '.'); from core.flat import Layout; "
            "l = Layout(json.loads(sys.argv[1])); print(l.P, l.B)")
    out = subprocess.run([sys.executable, "-c", code, json.dumps(cfg)], cwd=ROOT/"bert", capture_output=True,
                         text=True, check=True).stdout.split()
    return int(out[0]), int(out[1])


def runs(folders):
    for folder in folders:
        for config in sorted(folder.rglob("config.json")):
            rel = config.relative_to(folder).as_posix()
            match = SLUG.search(rel)
            if not match:
                continue
            cfg = json.loads(config.read_text())
            rounds = [json.loads(x) for x in (config.parent/"rounds.jsonl").read_text().splitlines() if x.strip()]
            source = rel.rsplit("/", 1)[0]
            if cfg["method"] in RUNNER:
                source = config.parent.resolve().relative_to(ROOT).as_posix()
            yield match.group(1), cfg, rounds, source, config.parent.parent


def compute(method, K, R, rounds, cfg, np_all, fedavg_dense):
    pb = cfg["payload_bytes"]
    o = dict(boot_up=0, boot_down=0, rec_up=0, rec_down=0, meta_up=0, meta_down=0, down_unique=0, dense_upper_up="")
    if method == "mobihet":
        up, dn = [float(x["bytes_up"]) for x in rounds], [float(x["bytes_down"]) for x in rounds]
        o["rec_up"], o["rec_down"] = K * sum(up), K * sum(dn)
        o["boot_up"], o["boot_down"] = K * float(pb["bootstrap"]["up"]), K * float(pb["bootstrap"]["down"])
        o["down_unique"] = ""
        o["formula"] = "K*sum_r bytes_up_r | K*sum_r bytes_down_r | K*bootstrap(up,down) (measured)"
    elif method in DENSE or method == "lwfednids":
        m = pb["down"]
        o["rec_up"] = o["rec_down"] = K * R * m
        o["down_unique"] = R * m
        o["formula"] = "K*R*4(P'+B')" if method == "lwfednids" else "K*R*4(P+B)"
        if method == "afpha":
            o["meta_down"] = 4 * K * (R - 1)            # personal mu_i (fp32) after rounds 1..R-1
            o["formula"] += " + 4*K*(R-1) mu_i"
    elif method == "perfedskd":
        nsel = [round(float(x["selected_frac"]) * K) for x in rounds]
        o["rec_up"] = o["rec_down"] = pb["down"] * sum(nsel)
        o["down_unique"] = R * pb["down"]
        o["meta_up"] = 4 * K * (R - 1)                  # a_m from every device, used for selection in rounds 2..R
        o["formula"] = "4(P+B)*sum_r n_sel_r + 4*K*(R-1) a_m"
        o["participants_mean"] = sum(nsel) / len(nsel)
    elif method == "canperfl":
        o["boot_down"] = K * fedavg_dense               # one download of theta^50; fine-tuning sends nothing
        o["down_unique"] = fedavg_dense
        o["formula"] = "K*4(P+B) once (theta^50); phase-1 FedAvg attributed separately"
    elif method == "pfedes":
        o["rec_up"] = o["rec_down"] = K * R * pb["down"]
        o["down_unique"] = R * pb["down"]
        o["formula"] = "K*R*4*P_G"
    elif method in PROTO:
        if method == "tinyproto":
            s = pb["down"] // (4 * C)
            per_class, down = 4 * s, 4 * C * s
        else:
            d = pb["down"] // (4 * C)
            per_class, down = 4 * d + (4 if method == "fedproto" else 0), 4 * C * d
        # V2X-HtFL's payload_bytes adds a 4 B count per class, but its server takes prototypes only
        # (fedtgp.Method._gather): counted as 4d like FedTGP, the 5k audit's convention.
        logged = C * (per_class + 4) if method == "v2x_htfl" else C * per_class
        assert down == pb["down"] and pb["up"] == logged, (method, pb)
        o["rec_up"] = R * np_all * per_class
        o["dense_upper_up"] = R * K * C * per_class
        o["rec_down"] = K * R * down
        o["down_unique"] = R * down
        o["formula"] = f"R*N_p*{per_class} up | K*R*{down} down (N_p={np_all})"
        if method == "v2x_htfl":
            o["formula"] += "; config up +4 B/class count not sent (server uses prototypes only)"
    else:
        raise ValueError(method)
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("artifacts", type=Path, nargs="+")
    ap.add_argument("--dataset-zip", type=Path, required=True)
    ap.add_argument("--expect", type=int, default=245)
    ap.add_argument("--out", type=Path, default=ROOT/"results/communication/10k-single-model-communication.csv")
    ap.add_argument("--per-run", type=Path, default=ROOT/"results/communication/10k-single-model-communication-per-run.csv")
    a = ap.parse_args()

    support = class_support(a.dataset_zip)
    assert len(support) == data.N_CLIENTS
    np_all = int(support.sum())
    found, sizes = {}, {}
    for backbone, cfg, rounds, source, version_dir in runs(a.artifacts):
        method, seed, K, R = RUNNER.get(cfg["method"], cfg["method"]), int(cfg["hp"]["seed"]), int(cfg["clients"]), int(cfg["hp"]["rounds"])
        key = (backbone, method, seed)
        assert key not in found, f"duplicate run {key}: {found.get(key, ('',))[-1]} / {source}"
        assert method in METHODS, method
        verify_dataset(cfg, backbone, version_dir)
        assert R == (10 if method == "canperfl" else 50), (source, R)
        assert [x["round"] for x in rounds] == list(range(1, R+1)), f"{source}: rounds not contiguous 1..{R}"
        if (backbone, json.dumps(cfg["cfg"], sort_keys=True)) not in sizes:
            sizes[backbone, json.dumps(cfg["cfg"], sort_keys=True)] = layout_size(backbone, cfg["cfg"])
        P, B = sizes[backbone, json.dumps(cfg["cfg"], sort_keys=True)]
        if method == "mobihet":
            assert cfg["hp"]["la_mode"] == "off", source
        if method == "v2x_htfl":                        # + weight-normalised projection v (d x d), g, b (methods/v2x_htfl.py)
            d = cfg["cfg"]["head_hidden"] if "head_hidden" in cfg["cfg"] else cfg["payload_bytes"]["down"] // (4 * C)
            P += d * d + 2 * d
        assert (P, B) == (cfg["n_params"], cfg["n_buffers"]), (source, P, B, cfg["n_params"], cfg["n_buffers"])
        if method in DENSE or method in ("lwfednids", "perfedskd"):
            assert cfg["payload_bytes"]["down"] == cfg["payload_bytes"]["up"] == 4 * (P + B), source
        found[key] = (cfg, rounds, source)
    assert len(found) == a.expect, f"{len(found)} runs, expected {a.expect}"

    dense = {bb: 4 * (cfg["n_params"] + cfg["n_buffers"]) for (bb, m, _), (cfg, _, _) in found.items() if m == "fedavg"}
    rows = []
    for (backbone, method, seed), (cfg, rounds, source) in sorted(found.items()):
        K, R = cfg["clients"], cfg["hp"]["rounds"]
        o = compute(method, K, R, rounds, cfg, np_all, dense.get(backbone))
        up = o["boot_up"] + o["rec_up"] + o["meta_up"]
        down = o["boot_down"] + o["rec_down"] + o["meta_down"]
        attributed = ""
        if method == "canperfl":
            parent = found.get((backbone, "fedavg", seed))
            assert parent, (backbone, seed)
            pc = parent[0]
            attributed = 2 * pc["clients"] * pc["hp"]["rounds"] * pc["payload_bytes"]["down"]
        rows.append(dict(
            backbone=backbone, method=method, seed=seed, n_clients=K, rounds=R, source=source,
            bootstrap_up_B=o["boot_up"], bootstrap_down_B=o["boot_down"], recurring_up_B=o["rec_up"],
            recurring_down_B=o["rec_down"], metadata_up_B=o["meta_up"], metadata_down_B=o["meta_down"],
            total_up_B=up, total_down_B=down, total_B=up + down, total_per_client_B=(up + down) / K,
            total_GB=(up + down) / 1e9, recurring_per_client_per_round_B=(o["rec_up"] + o["rec_down"]) / (K * R),
            dense_upper_bound_up_B=o["dense_upper_up"], server_down_unique_B=o["down_unique"],
            canperfl_phase1_attributed_B=attributed,
            total_incl_attributed_B=up + down + (attributed or 0),
            participants_mean=o.get("participants_mean", ""), payload_bytes=json.dumps(cfg["payload_bytes"]),
            n_params=cfg["n_params"], n_buffers=cfg["n_buffers"], formula=o["formula"]))

    # hand recomputation (5k audit): DAGSNet FedAvg and FedProto, when present
    for r in rows:
        if (r["backbone"], r["method"]) == ("dagsnet", "fedavg"):
            assert r["total_B"] == 2 * data.N_CLIENTS * 50 * 1_594_688
        if (r["backbone"], r["method"]) == ("dagsnet", "fedproto"):
            assert r["total_up_B"] == 50 * np_all * 1028 and r["total_down_B"] == data.N_CLIENTS * 50 * 16384

    write(a.per_run, rows)
    summary = []
    for backbone in BACKBONES:
        for method in METHODS:
            sel = [r for r in rows if (r["backbone"], r["method"]) == (backbone, method)]
            if not sel:
                continue
            tot = [r["total_B"] for r in sel]
            inc = [r["total_incl_attributed_B"] for r in sel]
            summary.append(dict(
                backbone=backbone, method=method, seeds=",".join(str(r["seed"]) for r in sel), n_runs=len(sel),
                n_clients=sel[0]["n_clients"], rounds=sel[0]["rounds"],
                total_up_B_mean=statistics.fmean(r["total_up_B"] for r in sel),
                total_down_B_mean=statistics.fmean(r["total_down_B"] for r in sel),
                total_B_mean=statistics.fmean(tot), total_B_sd=statistics.stdev(tot) if len(tot) > 1 else 0.0,
                total_GB_mean=statistics.fmean(tot) / 1e9,
                per_client_per_round_B=statistics.fmean(r["recurring_per_client_per_round_B"] for r in sel),
                total_incl_attributed_GB_mean=statistics.fmean(inc) / 1e9, formula=sel[0]["formula"]))
    write(a.out, summary)
    print(f"N_p={np_all}  runs={len(rows)}  {a.per_run.name}: {len(rows)} rows  {a.out.name}: {len(summary)} rows")


def write(path, rows):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="") as handle:
        w = csv.DictWriter(handle, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


if __name__ == "__main__":
    main()
