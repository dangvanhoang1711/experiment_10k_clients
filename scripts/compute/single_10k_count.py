"""FLOP-count queue for the 10k single-model FL runs (owner 29/11/2026: measure as ../experiment did).

Port of ../experiment scripts/compute/run_queue.py: 6 backbones x 14 methods + MobiHet (6), count mode only, a 200-client panel,
2 rounds (round 2 = steady state, cosine horizon 50), group_rows 4096, seed 42. CANPerFL: FedAvg is counted by its own job;
the 10 fine-tune epochs start from a FedAvg round-1 state relabelled round 50 (FLOPs per epoch do not depend on weights).
Panel: the mixed FLOP probe's rule (scripts/build_mixed_fl.py) with one group = every client: sort by train+val rows, ten
equal-size buckets, 20 clients per bucket with numpy default_rng(7). Sequential and resumable (status done/oom is skipped).

    V4_NPY=... python scripts/compute/single_10k_count.py --out DIR --clients-parquet P [--only NAME[,NAME...]]
    python scripts/compute/single_10k_count.py --list
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
BASE = ["fedavg", "fedprox", "afpha", "fd_ids", "lwfednids", "pfedes", "fedproto", "fedtgp", "tinyproto", "nilm",
        "perfedskd", "apfed", "v2x_htfl", "canperfl"]
BACKBONES = ["dagsnet", "bert", "cnn-bigru-attention", "mlp", "tabm", "sae"]
SETS = [f"group_rows={os.environ.get('COUNT_GROUP_ROWS', '4096')}", "seed=42"]   # 06/12 g1 recount: COUNT_GROUP_ROWS=64


def panel(clients_parquet, n=200):
    import numpy as np
    import pyarrow.parquet as pq
    t = pq.read_table(clients_parquet).sort_by("client_id")
    ids = t["client_id"].to_numpy()
    sizes = t["train"].to_numpy() + t["val"].to_numpy()
    rng = np.random.default_rng(7)
    order = np.argsort(sizes, kind="stable")
    out = []
    for bucket in np.array_split(order, 10):
        out.extend(ids[rng.choice(bucket, n // 10, replace=False)].tolist())
    assert len(out) == n == len(set(out))
    return sorted(int(c) for c in out)


def mobihet_hp():
    """MOBIHET_HP of scripts/run_mixed_fl.py (= ../experiment), read by AST as tests/test_mobihet_official.py does."""
    import ast
    tree = ast.parse((ROOT/"scripts/run_mixed_fl.py").read_text())
    values = {n.targets[0].id: n.value for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}

    def items(name):
        out = []
        for e in values[name].elts:
            out += items(e.value.id) if isinstance(e, ast.Starred) else [ast.literal_eval(e)]
        return out
    hp = items("MOBIHET_HP")
    assert hp[-1] == "la_mode=off" and "group_rows=4096" in hp
    return hp


def jobs():
    """(name, repo, script args[, sets]). DAGSNet is run_fl.py's default backbone; FeatureBERT is its own package bert/.
    MobiHet as ../experiment run_queue.py: mobihet_l4 + MOBIHET_HP (--compile: count mode swaps in eager and passes the
    compile gate); FeatureBERT via run_t3.py mobihet_budget --until 2 with eval_rows=8192."""
    for bb in BACKBONES:
        repo = ROOT/"bert" if bb == "bert" else ROOT
        for m in BASE:
            args = ["scripts/run_fl.py", *([] if bb in ("bert", "dagsnet") else ["--backbone", bb]),
                    "--method", m, "--rounds", "50", "--stop-after", "2"]
            yield f"{bb}-{m}", repo, args
    for bb in BACKBONES:
        if bb == "bert":
            yield ("bert-mobihet", ROOT/"bert", ["scripts/run_t3.py", "--method", "mobihet_budget", "--rounds", "50",
                                                  "--until", "2", "--compile"], ["eval_rows=8192"])
        else:
            yield (f"{bb}-mobihet", ROOT, ["scripts/run_fl.py", *([] if bb == "dagsnet" else ["--backbone", bb]),
                                           "--method", "mobihet_l4", "--rounds", "50", "--stop-after", "2", "--compile"], [])


def cmd(base, out, sets):
    return [*base, "--out", str(out), "--cache", "", "--set", *sets]


def count(res, repo, clients, argv, log):
    with open(log, "w") as f:
        return subprocess.run(["timeout", os.environ.get("COUNT_TIMEOUT", "5400"), PY, str(ROOT/"scripts/compute/total_compute.py"), "count", str(res),
                               "--repo", str(repo), "--clients", ",".join(map(str, clients)), "--", *argv],
                              cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode


def run(name, repo, base, clients, out_dir, extra=None):
    res, log, out = out_dir/f"{name}.count.json", out_dir/f"{name}.count.log", out_dir/name
    if res.exists() and json.loads(res.read_text()).get("status") in ("done", "oom"):
        return "skip"
    sets = [*mobihet_hp(), "seed=42", *extra] if name.endswith("-mobihet") else list(SETS)
    if name.endswith("-canperfl"):
        init = out_dir/f"{name}-init"
        proxy = init/"fedavg-r50-proxy.pt"
        if not proxy.exists():
            fed = [("fedavg" if a == "canperfl" else "1" if i and base[i-1] == "--stop-after" else a)
                   for i, a in enumerate(base)]
            rc = count(out_dir/f"{name}-init.count.json", repo, clients, cmd(fed, init, sets), out_dir/f"{name}-init.log")
            if rc:
                return f"init rc {rc}"
            import torch
            s = torch.load(init/"state.pt", map_location="cpu", weights_only=True)
            s["round"] = 50
            torch.save(s, proxy)
        sets.append(f"init={json.dumps(str(proxy))}")
        base = [("10" if i and base[i-1] == "--rounds" else a) for i, a in enumerate(base)]
    t = time.time()
    rc = count(res, repo, clients, cmd(base, out, sets), log)
    if rc and "OutOfMemoryError" in log.read_text():
        d = json.loads(res.read_text()) if res.exists() else {}
        d["status"] = "oom"
        res.write_text(json.dumps(d, indent=1))
    for f in out.glob("state*.pt"):
        f.unlink()
    return f"rc {rc} {time.time() - t:.0f}s"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--clients-parquet", type=Path)
    ap.add_argument("--only", default="", help="comma-separated job names (exact)")
    ap.add_argument("--panel-size", type=int, default=200)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("\n".join(j[0] for j in jobs()))
        return
    only = set(filter(None, a.only.split(",")))
    known = {j[0] for j in jobs()}
    assert only <= known, sorted(only - known)
    clients = panel(a.clients_parquet, a.panel_size)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out/"panel.json").write_text(json.dumps(clients))
    for name, repo, base, *extra in jobs():
        if not only or name in only:
            print(time.strftime("%H:%M:%S"), name, run(name, repo, base, clients, a.out, *extra), flush=True)
    print("QUEUE_DONE", flush=True)


if __name__ == "__main__":
    main()
