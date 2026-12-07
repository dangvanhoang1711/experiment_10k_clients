"""Publish audited mixed 10k endpoints into results/ (28/11/2026).

runs/mixed-10k/{results,compute}.csv are written by kaggle_mixed_10k.py from PASS audits only; this copies them to
results/mixed-10k-{results,compute}.csv and copies each R50 confusion matrix to
results/artifacts/mixed-10k-confusion/<case>/seed-<seed>/<method>/cms_r050.npz with sources.csv (exact ref per file).
An existing published matrix that differs from the audited run stops the script.

    python scripts/sync_mixed_10k_reports.py [--write]
"""
import argparse
import csv
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/mixed-10k"
REPORTS = ROOT / "results"
CONFUSION = REPORTS / "artifacts/mixed-10k-confusion"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_cm(row):
    owner, slug, version = row["ref"].split("/")
    path = (RUN / row["case"] / row["method"] / f"seed-{row['seed']}" / "training" / owner / slug / f"v{version}"
            / "training" / "cms_r050.npz")
    assert path.is_file(), path
    return path


def communication(rows):
    """MobiHet bytes are measured per round on every vehicle (results comm_* columns), not per backbone: write one
    `backbone=all` row per case = mean over its audited seeds; total_B_R50 includes the one-time bootstrap."""
    path = REPORTS / "communication/10k-mixed-10k-communication.csv"
    table = [r for r in csv.DictReader(path.open()) if r["method"] != "mobihet"]
    fields = list(csv.DictReader(path.open()).fieldnames)
    for case in sorted({r["case"] for r in rows if r["method"] == "mobihet"}):
        seeds = [r for r in rows if r["method"] == "mobihet" and r["case"] == case]
        mean = lambda k: round(sum(int(r[k]) for r in seeds) / len(seeds))
        up, down = mean("comm_uplink_B"), mean("comm_downlink_B")
        table.append(dict(case=case, method="mobihet", backbone="all", clients="10003", client_class_pairs="",
                          uplink_B_per_round=round(up / 50), downlink_B_per_round=round(down / 50),
                          uplink_B_R50=up + mean("comm_bootstrap_uplink_B"),
                          downlink_B_R50=down + mean("comm_bootstrap_downlink_B"), total_B_R50=mean("comm_total_B")))
        print(f"communication: {case} mobihet mean of {len(seeds)} seed(s)")
    order = {m: i for i, m in enumerate(["fedproto", "fedtgp", "tinyproto", "v2x_htfl", "pfedes", "mobihet"])}
    table.sort(key=lambda r: (r["case"], order.get(r["method"], 99)))
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    rows = list(csv.DictReader((RUN / "results.csv").open()))
    assert all(r["last_round"] == "50" for r in rows)
    plan = []
    for r in rows:
        src = run_cm(r)
        dest = CONFUSION / r["case"] / f"seed-{r['seed']}" / r["method"] / "cms_r050.npz"
        if dest.exists():
            assert sha(dest) == sha(src), f"published matrix differs: {dest}"
        else:
            plan.append((src, dest))
        r["_file"] = dest.relative_to(CONFUSION).as_posix()
    for name in ("results", "compute"):
        new, old = RUN / f"{name}.csv", REPORTS / f"mixed-10k-{name}.csv"
        print(f"{old.relative_to(ROOT)}: {sum(1 for _ in old.open()) - 1} -> {sum(1 for _ in new.open()) - 1} rows")
    for src, dest in plan:
        print("add", dest.relative_to(ROOT))
    if a.write:
        for name in ("results", "compute"):
            shutil.copyfile(RUN / f"{name}.csv", REPORTS / f"mixed-10k-{name}.csv")
        for src, dest in plan:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        communication(rows)
        with (CONFUSION / "sources.csv").open("w", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["file", "kaggle_ref"])
            writer.writerows(sorted((r["_file"], r["ref"]) for r in rows))
    print("written" if a.write else "dry run")


if __name__ == "__main__":
    main()
