"""Build one private 2xT4 notebook: MobiHet (L4 without logit adjustment) on one 10k single-model backbone (owner 29/11/2026).

Port of ../experiment scripts/build_l4_fl.py (DAGSNet, CNN-BiGRU-Attention, MLP, TabM, SAE: scripts/run_fl.py
--method mobihet_l4) and scripts/build_bert_l4_ablation.py --ablation none (FeatureBERT: bert/scripts/run_t3.py
--method mobihet_budget, with ../mobihet's mobihet_budget.py pinned by SHA-256) to the 10,003-client dataset.
hp = MOBIHET_HP (scripts/run_mixed_fl.py, = ../experiment) + seed. All clients, 50 rounds, cosine 1e-3 -> 1e-5.
A run longer than one session continues from the previous session of the same owner (--parent <owner>/<slug>/<version>):
the run directory is copied to /kaggle/working before the runner resumes it; the source must equal the parent's.
DAGSNet saves its resume state only at a budget stop or R50 (--save-every 0, as the 23/11 APFed/V2X retries): two ranks x 8 GB
of private models plus an atomic .tmp copy exceed the ~20 GB /kaggle/working (attempt 1 failed ENOSPC at the R10 save).
A retry after a FAILED attempt uses --attempt N (slug <run>-aN[-h<session>]); the run directory name is unchanged.

    python scripts/build_mobihet_single_10k.py --owner OWNER --backbone mlp --seed 42 [--session 2 --parent REF]
"""
import argparse
import base64
import gzip
import hashlib
import json
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.build_mixed_fl import IMAGE  # noqa: E402
from scripts.run_mixed_fl import MOBIHET_HP  # noqa: E402

DATASET = "odixe0502/veremi-nextgen-v4-scaled-10k-clients"
DATASET_SOURCE = "trietbackup/veremi-nextgen-v4-scaled-10k-clients"  # Kaggle mount; DATASET stays the locked contract identity
BUDGET_SHA256 = "3c18cc34694472d5e1b46a701a2522efb5343c7db11885910e8ad51add08c795"   # ../mobihet + la_mode (as 5k BERT)
BACKBONES = ("dagsnet", "bert", "cnn-bigru-attention", "mlp", "tabm", "sae")


def source_files(backbone):
    if backbone == "bert":
        budget = ROOT/"bert/methods/mobihet_budget.py"
        assert hashlib.sha256(budget.read_bytes()).hexdigest() == BUDGET_SHA256, "bert mobihet_budget.py changed"
        paths = {*ROOT.glob("bert/core/*.py"), *ROOT.glob("bert/methods/*.py"), *ROOT.glob("bert/knowledge/*.json"),
                 ROOT/"bert/scripts/run_t3.py", ROOT/"bert/scripts/run_p21_recovery.py"}
        return {p.relative_to(ROOT/"bert").as_posix(): p.read_text(encoding="utf-8") for p in sorted(paths)}
    paths = {*ROOT.glob("core/*.py"), *ROOT.glob("methods/*.py"), *ROOT.glob("knowledge/*.json"),
             ROOT/"scripts/run_fl.py", ROOT/"scripts/run_p21_recovery.py"}
    return {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in sorted(paths)}


def build(owner, backbone, seed, session=1, parent=None, max_hours=11.5, parent_source=None, attempt=1):
    if (session > 1) != bool(parent):
        raise ValueError("--parent is required exactly when session > 1")
    run = f"{backbone}-10k-fl-mobihet-s{seed}"
    stem = run if attempt == 1 else f"{run}-a{attempt}"
    slug = stem if session == 1 else f"{stem}-h{session}"
    save_every = "0" if backbone == "dagsnet" else "5"
    source = source_files(backbone)
    hashes = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in source.items()}
    if parent_source is not None and parent_source != hashes:
        raise ValueError("continuation requires the parent's exact source")
    total = hashlib.sha256()
    for k in sorted(source):
        total.update(k.encode())
        total.update(source[k].encode())
    hp = [*MOBIHET_HP, f"seed={seed}"]
    run_dir = f"/kaggle/working/{run}"
    if backbone == "bert":
        cmd = ["torchrun", "--standalone", "--nproc_per_node=2", "scripts/run_t3.py", "--method", "mobihet_budget",
               "--out", run_dir, "--width", "1", "--rounds", "50", "--until", "50", "--save-every", "5", "--compile",
               "--cache", "", "--set", *hp]
        method = "mobihet_budget"
    else:
        cmd = ["torchrun", "--standalone", "--nproc_per_node=2", "scripts/run_fl.py", "--method", "mobihet_l4",
               "--backbone", backbone, "--out", run_dir, "--compile", "--cache", "", "--rounds", "50",
               "--save-every", save_every, "--set", *hp]
        method = "mobihet_l4"
    manifest = dict(experiment=f"single-10k-{backbone}-mobihet", method=method, la_mode="off", backbone=backbone,
                    seed=seed, rounds=50, session=session, parent=parent, run=run, hp=hp, dataset=DATASET,
                    attempt=attempt, save_every=int(save_every) if backbone != "bert" else 5,
                    clients=10003, source_hashes=hashes, source_sha256=total.hexdigest())
    payload = base64.b64encode(gzip.compress(json.dumps(source, ensure_ascii=False).encode(), mtime=0)).decode("ascii")
    setup = '''import glob, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
T0 = time.monotonic()
import torch
assert torch.cuda.device_count() == 2, torch.cuda.device_count()
assert all(torch.cuda.get_device_capability(i) == (7, 5) and "T4" in torch.cuda.get_device_name(i) for i in range(2))
print(torch.__version__, sys.version, [torch.cuda.get_device_name(i) for i in range(2)], flush=True)
root = Path("/kaggle/temp/src")
work = Path("/kaggle/working")
'''
    embed = f'''import base64, gzip
source = json.loads(gzip.decompress(base64.b64decode({payload!r})))
manifest = {manifest!r}
assert source.keys() == manifest["source_hashes"].keys()
for name, body in source.items():
    assert hashlib.sha256(body.encode()).hexdigest() == manifest["source_hashes"][name], name
    path = root/name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8", newline="\\n")
(work/"source_manifest.json").write_text(json.dumps(manifest["source_hashes"], indent=2))
(work/"experiment_manifest.json").write_text(json.dumps(manifest, indent=2))
'''
    resume = f'''run = Path({run_dir!r})
if manifest["parent"]:
    found = [Path(p).parent for p in glob.glob("/kaggle/input/**/{run}/state.pt", recursive=True)]
    assert len(found) == 1, ("parent run directory", found)
    assert json.loads((found[0].parent/"source_manifest.json").read_text()) == manifest["source_hashes"], "parent source changed"
    shutil.copytree(found[0], run, copy_function=shutil.copyfile)
    st = torch.load(run/"state.pt", map_location="cpu", weights_only=True, mmap=True)
    rows = [json.loads(x) for x in (run/"rounds.jsonl").read_text().splitlines()]
    assert [x["round"] for x in rows] == list(range(1, st["round"] + 1)), "parent rows"
    assert (run/"state_rank1.pt").exists()
    print("resume from", found[0], "at round", st["round"], flush=True)
    del st
else:
    assert not run.exists()
'''
    data = '''sys.path.insert(0, str(root))
from core import data as D
t = time.monotonic()
D.build_npy(D.find_root(), "/kaggle/temp/v4npy", splits=("train", "test"))
print(f"NPY cache {time.monotonic()-t:.1f}s", flush=True)
os.environ.update(V4_NPY="/kaggle/temp/v4npy", PYTHONUNBUFFERED="1", OMP_NUM_THREADS="2", TORCHINDUCTOR_COMPILE_THREADS="2",
                  PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", WANDB_MODE="disabled",
                  MOBIHET_RECOVERY_DIR="/kaggle/working/recovery", PYTHONPATH=str(root))
'''
    train = f'''cmd = {cmd!r}
at = cmd.index("--compile") + 1
cmd[at:at] = ["--max-hours", f"{{{max_hours}-(time.monotonic()-T0)/3600-0.4:.3f}}"]
print(cmd, flush=True)
subprocess.run(cmd, cwd=root, check=True)
rows = [json.loads(x) for x in (run/"rounds.jsonl").read_text().splitlines()]
assert [x["round"] for x in rows] == list(range(1, rows[-1]["round"] + 1))
status = {{"method": manifest["method"], "backbone": manifest["backbone"], "seed": manifest["seed"],
          "session": manifest["session"], "last_round": rows[-1]["round"], "target_round": 50,
          "complete": rows[-1]["round"] == 50, "final": rows[-1]}}
(work/"RUN_STATUS.json").write_text(json.dumps(status, indent=2))
print(json.dumps(status), flush=True)
'''
    nb = nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell(f"# {slug}\n\n{backbone} single-model FL · MobiHet (la_mode=off) · seed {seed} · "
                                      f"session {session} · all 10,003 clients."),
        *map(nbformat.v4.new_code_cell, (setup, embed, resume, data, train))])
    nb.metadata.update(kernelspec=dict(name="python3", display_name="Python 3", language="python"),
                       language_info=dict(name="python", version="3.12"),
                       kaggle=dict(accelerator="nvidiaTeslaT4", isGpuEnabled=True, isInternetEnabled=False,
                                   language="python", sourceType="notebook"))
    nbformat.validate(nb)
    folder = ROOT/"notebooks"/slug
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/f"{slug}.ipynb"
    nbformat.write(nb, path)
    meta = dict(id=f"{owner}/{slug}", title=slug, code_file=path.name, language="python", kernel_type="notebook",
                is_private=True, enable_gpu=True, enable_internet=False, machine_shape="NvidiaTeslaT4",
                docker_image=IMAGE, dataset_sources=[DATASET_SOURCE],
                kernel_sources=[parent.rsplit("/", 1)[0]] if parent else [], competition_sources=[])
    (folder/"kernel-metadata.json").write_text(json.dumps(meta, indent=2))
    return dict(owner=owner, slug=slug, ref=f"{owner}/{slug}", backbone=backbone, seed=seed, session=session, attempt=attempt,
                parent=parent, run=run, hours=max_hours, directory=str(folder), source_sha256=total.hexdigest(),
                source_hashes=hashes, notebook_sha256=hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--owner", required=True)
    ap.add_argument("--backbone", choices=BACKBONES, required=True)
    ap.add_argument("--seed", type=int, choices=(41, 42, 43), required=True)
    ap.add_argument("--session", type=int, default=1)
    ap.add_argument("--parent", default=None)
    ap.add_argument("--max-hours", type=float, default=11.5)
    ap.add_argument("--attempt", type=int, default=1)
    a = ap.parse_args()
    job = build(a.owner, a.backbone, a.seed, a.session, a.parent, a.max_hours, attempt=a.attempt)
    print(json.dumps({k: v for k, v in job.items() if k != "source_hashes"}, indent=2))
