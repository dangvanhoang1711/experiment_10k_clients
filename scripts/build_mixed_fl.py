"""Build a private Kaggle notebook for one mixed training session or FLOP probe."""
import argparse
import ast
import base64
import gzip
import hashlib
import json
from pathlib import Path
import sys

import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.model_assignment import CASES, DATASET, load_assignment
from scripts.build_10k_plan import MIXED_METHODS as METHODS

DATASET_SOURCE = "trietbackup/veremi-nextgen-v4-scaled-10k-clients"  # Kaggle mount; DATASET stays the locked contract identity
ASSIGNMENTS = ROOT / "results/mixed-model-10k-v1"
IMAGE = "gcr.io/kaggle-private-byod/python@sha256:37c64f7dd9c54116ecd1bcc88817c5469b88387388fade02bfa8bf3fc647d461"


def build(case, method, seed, owner, pilot=False, session_hours=10.5, revision="a3", *,
          count=False, parent=None, session=1, parent_urls=None, frozen_source=None,
          cnn_loss_scale=None, stop_after=50, count_group_rows=4096):
    mapping = load_assignment(ASSIGNMENTS, case)
    if pilot and count or (parent is None) != (session == 1) or parent and (pilot or count):
        raise ValueError("Choose one notebook role and pass a parent only for a training continuation")
    if parent_urls is not None and (not parent or parent_urls.keys() != parent["files"].keys()):
        raise ValueError("Checkpoint download must cover every audited parent file")
    if parent and parent["ref"].split("/")[0] != owner and parent_urls is None:
        raise ValueError("Cross-account continuation requires exact-version checkpoint downloads")
    if cnn_loss_scale is not None and (method != "v2x_htfl" or case == "case2"):
        raise ValueError("CNN loss scaling requires V2X-HtFL Case1 or Case3")
    stem = f"mix128-10k-{case}-{method.replace('_', '-')}-s{seed}"
    slug = f"{stem}-{revision}" + ("-probe" if pilot else "-flops" if count else f"-h{session}" if session > 1 else "")
    paths = {
        *ROOT.glob("core/*.py"), *ROOT.glob("methods/*.py"), *ROOT.glob("knowledge/*.json"),
        *ASSIGNMENTS.glob("*.csv"), ASSIGNMENTS/"manifest.json",
        *(ROOT/"scripts"/name for name in ("run_mixed_fl.py", "run_p21_recovery.py", "build_10k_plan.py",
                                           "mixed_10k_communication.py")),
        *ROOT.glob("compute/src/*.py"),
    }
    source = (frozen_source if frozen_source is not None else
              {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in sorted(paths)})
    hashes = {name: hashlib.sha256(body.encode()).hexdigest() for name, body in source.items()}
    runner_hash = hashlib.sha256()
    for name, body in source.items():
        if name.startswith(("core/", "methods/")) or name in {
            "scripts/run_mixed_fl.py", "scripts/run_p21_recovery.py",
            "scripts/build_10k_plan.py", "scripts/mixed_10k_communication.py",
        }:
            runner_hash.update(name.encode())
            runner_hash.update(body.encode())
    manifest = dict(case=case, method=method, seed=seed, dataset=DATASET, clients=len(mapping), rounds=50,
                    role="probe" if pilot else "flops" if count else "training", session=session,
                    assignment_sha256=hashes[f"results/mixed-model-10k-v1/{case}.csv"],
                    source_hashes=hashes, source_sha256=runner_hash.hexdigest(), parent=parent)
    if cnn_loss_scale is not None:
        manifest["cnn_loss_scale"] = cnn_loss_scale
    if parent and parent["source_hashes"] != hashes:
        raise ValueError("Continuation requires the exact parent source")

    setup = '''import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
T0 = time.monotonic()
os.environ.update(OMP_NUM_THREADS="2", TORCHINDUCTOR_COMPILE_THREADS="1",
                  PYTHONUNBUFFERED="1", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", WANDB_MODE="disabled")
import torch
assert torch.cuda.device_count() == 2, torch.cuda.device_count()
assert all(torch.cuda.get_device_capability(i) == (7, 5) and "T4" in torch.cuda.get_device_name(i) for i in range(2))
print(torch.__version__, [torch.cuda.get_device_name(i) for i in range(2)], flush=True)
root = Path("/kaggle/temp/src")
work = Path("/kaggle/working")
'''
    payload = base64.b64encode(gzip.compress(json.dumps(source, ensure_ascii=False).encode("utf-8"), mtime=0)).decode("ascii")
    embed = f'''import base64, gzip
source = json.loads(gzip.decompress(base64.b64decode({payload!r})))
manifest = {manifest!r}
for name, body in source.items():
    assert hashlib.sha256(body.encode()).hexdigest() == manifest["source_hashes"][name]
    path = root/name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8", newline="\\n")
(work/"source_manifest.json").write_text(json.dumps(manifest["source_hashes"], indent=2))
(work/"experiment_manifest.json").write_text(json.dumps(manifest, indent=2))
os.environ["PYTHONPATH"] = str(root)
sys.path.insert(0, str(root))
'''
    mount = '''from core import data as D
dataset = Path(D.find_root())
shutil.copyfile(dataset/"clients.parquet", work/"clients.parquet")
D.build_npy(dataset, "/kaggle/temp/10k-npy", splits=("train", "test"))
os.environ["V4_NPY"] = "/kaggle/temp/10k-npy"
'''
    cli = ["scripts/run_mixed_fl.py", "--case", case, "--method", method, "--seed", str(seed), "--compile"]
    if cnn_loss_scale is not None:
        cli += ["--cnn-loss-scale", str(cnn_loss_scale)]
    base = ["torchrun", "--standalone", "--nproc_per_node=2", *cli]
    cells = [setup, embed]
    if parent:
        if parent_urls is not None:
            helper = ROOT/".agents/skills/kaggle-training-notebook/scripts/pull_kernel_output.py"
            helper_text = helper.read_text(encoding="utf-8")
            fetch = next(node for node in ast.parse(helper_text).body
                         if isinstance(node, ast.FunctionDef) and node.name == "fetch")
            cells.append(f'''import re
from concurrent.futures import ThreadPoolExecutor
import requests
{ast.get_source_segment(helper_text, fetch)}
urls = {parent_urls!r}

def restore(name):
    for attempt in range(4):
        try:
            with requests.Session() as session:
                fetch(session, urls[name], out/name, 120)
            return
        except (requests.RequestException, OSError) as error:
            print("Checkpoint transfer retry", name, type(error).__name__, flush=True)
            if attempt == 3:
                raise RuntimeError(f"Checkpoint transfer failed: {{name}}") from None
            time.sleep(2**attempt)

out = work/"training"
with ThreadPoolExecutor(max_workers=8) as pool:
    list(pool.map(restore, urls))
''')
        else:
            cells.append('''parent = manifest["parent"]
matches = []
for p in Path("/kaggle/input").rglob("config.json"):
    receipt = p.with_name("checkpoint.json")
    if receipt.exists() and json.loads(receipt.read_text()) == parent["checkpoint"]:
        matches.append(p.parent)
assert len(matches) == 1, f"Expected one matching audited parent checkpoint, got {len(matches)}"
out = work/"training"
out.mkdir()
for name in parent["files"]:
    src = matches[0]/name
    dst = out/name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
''')
        cells.append('''parent = manifest["parent"]
assert json.loads((out/"checkpoint.json").read_text()) == parent["checkpoint"]
for name, expected in parent["files"].items():
    dst = out/name
    with dst.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, name
print("Verified parent round", parent["checkpoint"]["round"], flush=True)
''')
    cells.append(mount)
    if count:
        cells.append(f'''import numpy as np
from core.model_assignment import load_assignment
assignment = load_assignment(root/"results/mixed-model-10k-v1", manifest["case"])
ids = np.load(Path(os.environ["V4_NPY"])/"train_ids.npy")
sizes = np.diff(np.load(Path(os.environ["V4_NPY"])/"train_off.npy"))
rng = np.random.default_rng(7)
panel = []
for model in sorted(set(assignment.values())):
    group = np.array([i for i, cid in enumerate(ids) if assignment[int(cid)] == model])
    order = group[np.argsort(sizes[group], kind="stable")]
    for bucket in np.array_split(order, 10):
        panel.extend(ids[rng.choice(bucket, round(len(group)/len(ids)*20), replace=False)].tolist())
assert len(panel) == 200 and len(set(panel)) == 200
out = Path("/kaggle/temp/count-run")
cmd = [sys.executable, "compute/src/total_compute.py", "count", str(work/"flops.json"),
       "--repo", str(root), "--", *{cli!r}, "--out", str(out), "--stop-after", "2", "--max-hours", "0",
       "--clients", ",".join(str(c) for c in sorted(panel))]
if manifest["method"] != "mobihet":
    cmd += ["--group-rows", "{count_group_rows}"]
subprocess.run(cmd, cwd=root, check=True)
status = json.loads((out/"RUN_STATUS.json").read_text())
assert status["last_round"] == 2
shutil.copyfile(out/"config.json", work/"flops_config.json")
''')
    elif not parent:
        cells.append(f'''base = {base!r}
out = work/"smoke"
panel = ["--smoke-clients", "200"] if manifest["method"] == "mobihet" else [
    "--smoke-clients", "30", "--smoke-rows", "128"]
for stop in (1, 2):
    subprocess.run(base + ["--out", str(out), *panel, "--stop-after", str(stop), "--max-hours", "0"],
                   cwd=root, check=True)
rows = [json.loads(line) for line in (out/"rounds.jsonl").read_text().splitlines()]
assert [row["round"] for row in rows] == [1, 2]
assert all(row["applied_steps"] > 0 and row["skipped_frac"] < .01 for row in rows)
(work/"SMOKE_PASS.json").write_text(json.dumps({{"rounds": 2, "resume": True,
    "assignment_sha256": manifest["assignment_sha256"]}}, indent=2))
print("MIXED GPU SMOKE PASS", flush=True)
''')
    if not pilot and not count:
        cells.append(f'''remaining = {session_hours!r} - (time.monotonic()-T0)/3600 - .5
assert remaining > .5, "Insufficient session budget after setup"
out = work/"training"
cmd = {base!r} + ["--out", str(out), "--max-hours", str(remaining)] + {["--require-resume"] if parent else []!r} + {["--stop-after", str(stop_after)] if stop_after != 50 else []!r}
subprocess.run(cmd, cwd=root, check=True)
print((out/"RUN_STATUS.json").read_text(), flush=True)
''')

    for cell in cells:
        ast.parse(cell)
    notebook = nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell(f"# {slug}"),
                                               *map(nbformat.v4.new_code_cell, cells)])
    notebook.metadata.update(
        kernelspec=dict(name="python3", display_name="Python 3", language="python"),
        language_info=dict(name="python", version="3.12"),
        kaggle=dict(accelerator="nvidiaTeslaT4", isGpuEnabled=True, isInternetEnabled=parent_urls is not None,
                    language="python", sourceType="notebook"),
    )
    folder = ROOT/"notebooks"/slug
    folder.mkdir(parents=True, exist_ok=True)
    nbformat.validate(notebook)
    path = folder/f"{slug}.ipynb"
    if parent_urls is not None:
        path.touch(mode=0o600, exist_ok=True)
        path.chmod(0o600)
    nbformat.write(notebook, path)
    metadata = dict(id=f"{owner}/{slug}", title=slug, code_file=path.name, language="python",
                    kernel_type="notebook", is_private=True, enable_gpu=True, enable_internet=parent_urls is not None,
                    machine_shape="NvidiaTeslaT4", docker_image=IMAGE, dataset_sources=[DATASET_SOURCE],
                    kernel_sources=[parent["ref"]] if parent and parent_urls is None else [], competition_sources=[])
    (folder/"kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return {**manifest, "owner": owner, "slug": slug, "directory": str(folder),
            "notebook_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, required=True)
    parser.add_argument("--method", choices=METHODS, required=True)
    parser.add_argument("--seed", type=int, choices=(41, 42, 43), required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--count", action="store_true")
    parser.add_argument("--session-hours", type=float, default=10.5)
    parser.add_argument("--revision", default="a3")
    args = parser.parse_args()
    print(json.dumps(build(args.case, args.method, args.seed, args.owner, args.pilot,
                           args.session_hours, args.revision, count=args.count), indent=2))
