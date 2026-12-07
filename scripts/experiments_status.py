"""Render 10k scenario tables from the selected endpoints and audited cost reports."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
COMPUTE = ROOT / "compute/results"
SINGLE = "10k-single-model"
METRICS = (
    "accuracy", "precision_macro", "precision_micro", "precision_weighted",
    "recall_macro", "recall_micro", "recall_weighted", "f1_macro", "f1_micro", "f1_weighted",
)
RESULT_FIELDS = ("method", "seed", "view", "round", *METRICS, "status", "source")
SUPPLEMENT_REFS = {
    "10k-bert-fedtgp-s42-r50-20261128": "hoangdang1711/bert-10k-fl-fedtgp-s42-xresume-r47-mount/1",
    "10k-dagsnet-nilm-s43-r50-20261128": "hoanghien269/dagsnet-10k-fl-nilm-s43-xresume-r48-n25/1",
}


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, fields, rows):
    staging = path.with_suffix(".csv.tmp")
    with staging.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    staging.replace(path)


def history_results(directory, method, seed, ref, expected_round):
    history = [json.loads(line) for line in (directory / "rounds.jsonl").read_text().splitlines() if line.strip()]
    assert [row["round"] for row in history] == list(range(1, expected_round + 1)), ref
    final = history[-1]
    views = sorted(key.removesuffix("/accuracy") for key in final if key.endswith("/accuracy"))
    assert views, ref
    cm = directory / f"cms_r{expected_round:03}.npz"
    for view in views:
        metric_values = {key: final[f"{view}/{key}"] for key in METRICS}
        assert all(0 <= value <= 1 for value in metric_values.values()), (ref, view)
        yield dict(method=method, seed=seed, view=view, round=expected_round, source=ref,
                   status="CM_PRESENT" if cm.is_file() else "HISTORY_ONLY", **metric_values)


def mixed_results():
    from sync_mixed_10k_reports import run_cm

    for row in read_csv(RESULTS / "10k-mixed-10k-results.csv"):
        if row["method"] == "mobihet":
            continue
        for result in history_results(run_cm(row).parent, row["method"], row["seed"], row["ref"], 50):
            if result["view"] in ("client", "client_proto"):
                assert float(row[f"{result['view']}/f1_macro"]) == result["f1_macro"], row["ref"]
            yield f"mixed-{row['case']}", result


def single_results():
    base = ROOT / "runs/single-10k-cost/artifacts"
    supplements = read_csv(RESULTS / f"{SINGLE}-supplement-results.csv")
    replaced = {(row["backbone"], row["method"], row["seed"]) for row in supplements}
    for row in read_csv(RESULTS / f"communication/{SINGLE}-communication-per-run.csv"):
        key = row["backbone"], row["method"], row["seed"]
        if row["method"] == "mobihet" or key in replaced:
            continue
        path = Path(row["source"])
        if len(path.parts) == 4:
            owner, slug, version, _ = path.parts
            ref = f"{owner}/{slug}/{version.removeprefix('v')}"
        else:
            ref = SUPPLEMENT_REFS[path.parts[0]]
        for result in history_results(base / path, row["method"], row["seed"], ref, int(row["rounds"])):
            yield row["backbone"], result
    for row in supplements:
        yield row.pop("backbone"), row


def render(scenarios, kind):
    plan = json.loads((RESULTS / "10k-experiment-plan.json").read_text())["runs"]
    planned = defaultdict(dict)
    for run in plan:
        if run["kind"] != kind or run["method"] == "mobihet":
            continue
        name = f"mixed-{run['case']}" if kind == "mixed" else run["model"]
        planned[name][run["method"], str(run["seed"])] = run["rounds"]
    prefix, scope = ("10k-mixed-10k", "case") if kind == "mixed" else (SINGLE, "backbone")
    cost = defaultdict(list)
    cost_fields = dict.fromkeys(("method", "seed", "source"))
    for table, column in (("10k-mixed-10k", "case"), (SINGLE, "backbone")):
        for row in read_csv(COMPUTE / f"{table}-compute.csv"):
            if row["method"] == "mobihet":
                continue
            scenario = row.pop(column)
            if column == "case":
                row["source"] = row.pop("ref")
                scenario = f"mixed-{scenario}"
            cost_fields.update(dict.fromkeys(row))
            if column == scope:
                cost[scenario].append(row)

    assert scenarios.keys() <= planned.keys()
    for name, runs in sorted(planned.items()):
        rows = scenarios.get(name, [])
        observed = {(row["method"], row["seed"]): str(row["round"]) for row in rows}
        scored = {(row["method"], row["seed"]) for row in rows if row.get("accuracy") not in (None, "")}
        pending = any(row["status"] in {"METRICS_PENDING", "CHECKPOINT_PENDING"} for row in rows)
        progress = (f"{len(scored)}/{len(runs)} run có metric chính thức" if pending
                    else f"{len(scored)}/{len(runs)} run đủ round")
        pending_note = ("`METRICS_PENDING` đã chốt checkpoint chính thức, chờ metric từ đúng version. "
                        "`CHECKPOINT_PENDING` chờ đủ hai rank checkpoint.\n") if pending else ""
        assert len({(row["method"], row["seed"], row["view"]) for row in rows}) == len(rows), name
        assert all(str(runs[key]) == rnd for key, rnd in observed.items()), name
        missing = runs.keys() - observed.keys()
        for method, seed in missing:
            rows.append(dict(method=method, seed=seed, round=runs[method, seed], status="MISSING"))
        directory = RESULTS / ("cnn-bigru" if name == "cnn-bigru-attention" else name)
        directory.mkdir(exist_ok=True)
        cost_dir = COMPUTE / directory.name
        cost_dir.mkdir(exist_ok=True)
        write_csv(directory / "results.csv", RESULT_FIELDS,
                  sorted(rows, key=lambda row: (row["method"], row["seed"], row.get("view", ""))))
        write_csv(cost_dir / "compute.csv", cost_fields, cost[name])
        (directory / "README.md").write_text(
            f"# {name} · 10k\n\n"
            "<!-- Sinh bằng scripts/experiments_status.py -->\n\n"
            f"- [Kết quả và exact version](results.csv) · {progress}.\n"
            f"- [FLOP và nguồn probe](../../compute/results/{directory.name}/compute.csv) · {len(cost[name])} phép đo.\n"
            f"- [Byte](../communication/{prefix}-communication.csv) · "
            "[Protocol chung](../../docs/research/protocol.md).\n\n"
            "`MISSING` là ô thiếu kết quả. `HISTORY_ONLY` có đủ lịch sử round. "
            "`CM_PRESENT` có thêm CM cuối. `CM_AUDITED` lấy trực tiếp số đã đối chiếu CM.\n"
            f"{pending_note}"
            "[Bàn giao và trạng thái checkpoint](../../docs/operations/continue.md) · "
            "[MobiHet trước DT](../../archive/results/mobihet-pre-dt/README.md).\n"
        )
        print(f"{name}: {len(scored)}/{len(runs)} results, {len(cost[name])} FLOP")


def render_mixed():
    groups = defaultdict(list)
    for name, result in mixed_results():
        groups[name].append(result)
    render(groups, "mixed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mixed-only", action="store_true")
    args = parser.parse_args()
    render_mixed()
    if not args.mixed_only:
        groups = defaultdict(list)
        for name, result in single_results():
            groups[name].append(result)
        render(groups, "single")


if __name__ == "__main__":
    main()
