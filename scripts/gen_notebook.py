"""Generate one private Kaggle notebook (2xT4) that runs scripts/run_fl.py (or another repo script) at a pinned commit.

    python scripts/gen_notebook.py --owner odixe0502 --slug fl2-fedavg --method fedavg --max-hours 11.5
    python .claude/skills/kaggle-training-notebook/scripts/embed_wandb_key.py notebooks/fl2-fedavg/fl2-fedavg.ipynb \
        --metadata notebooks/fl2-fedavg/kernel-metadata.json
    python .claude/skills/kaggle-training-notebook/scripts/kaggle_as.py odixe0502 -- kaggle kernels push -p notebooks/fl2-fedavg

The notebook embeds local source (hash-verified; --sha is a provenance label) from github.com/dangvanhoang1711/fl_dagsnet_veremi_10000clients at --sha (default: local HEAD, must be pushed), reads the v4
dataset mount, resumes from a previous session's output when --resume-kernel is given, and writes everything under
/kaggle/working/<run>. notebooks/ is gitignored: embedded notebooks hold a credential.
"""
import argparse
import hashlib
from pathlib import Path
import json
import os
import shlex
import subprocess

import nbformat

ROOT = str(Path(__file__).resolve().parents[1])
RUNTIME = json.load(open(os.path.join(ROOT, "knowledge", "runtime.json")))
DATASET = "odixe0502/veremi-nextgen-v4-scaled-10k-clients"
REPO = "https://github.com/dangvanhoang1711/fl_dagsnet_veremi_10000clients.git"
WANDB_PROJECT = "fl-dagsnet-veremi-v2"


def cells(a, sha):
    run = a.run or a.slug
    args = a.args or (f"scripts/run_fl.py --method {a.method} --out /kaggle/working/{run} --width {a.width} "
                      f"--rounds {a.rounds} --compile --max-hours BUDGET --cache ''"
                      + ("" if a.no_wandb else f" --wandb {WANDB_PROJECT}")
                      + (" --set " + shlex.join(a.set) if a.set else ""))
    yield "markdown", f"# {a.slug}\n\nRepo `{REPO}` @ `{sha}` · dataset `{DATASET}` · `torchrun --nproc_per_node=2 {args}`"
    yield "code", """import time, os, subprocess, sys, glob, shutil
T0 = time.monotonic()
import torch
n = torch.cuda.device_count()
assert n == 2, f"expected 2 GPUs, got {n}"
assert all(torch.cuda.get_device_capability(i) == (7, 5) for i in range(n)), "expected Tesla T4"
print(torch.__version__, sys.version, [torch.cuda.get_device_name(i) for i in range(n)])"""
    paths = [p for folder in ("core", "methods", "scripts", "tests")
             for p in (Path(ROOT)/folder).glob("*.py")]
    paths += list((Path(ROOT)/"knowledge").glob("*.json"))
    source = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in paths}
    hashes = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in source.items()}
    yield "code", f"""import json, hashlib
from pathlib import Path
source = {source!r}
hashes = {hashes!r}
for name, body in source.items():
    assert hashlib.sha256(body.encode()).hexdigest() == hashes[name]
    target = Path("/kaggle/temp/src")/name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body, encoding="utf-8")
Path("/kaggle/working/source_snapshot.json").write_text(json.dumps(source))
Path("/kaggle/working/source_manifest.json").write_text(json.dumps(hashes, indent=2))
print("embedded source base", "{sha}")"""
    if a.no_wandb:
        yield "code", 'os.environ["WANDB_MODE"] = "disabled"'
    else:
        yield "code", """import wandb
# BEGIN INLINE WANDB CREDENTIAL — owner-authorized private notebook
raise SystemExit("W&B credential not embedded: run embed_wandb_key.py")
# END INLINE WANDB CREDENTIAL
print("W&B authenticated")"""
    resume = ""
    if a.resume_kernel:
        resume = f"""prev = [p for p in glob.glob("/kaggle/input/**/{run}/state.pt", recursive=True)]
assert len(prev) == 1, "resume requested but missing/ambiguous {run}/state.pt"
s = torch.load(prev[0], map_location="cpu", weights_only=True)
assert s.get("dataset_sha256") == D.CONTRACT_SHA256, "parent belongs to another dataset"
other = torch.load(Path(prev[0]).parent/"state_rank1.pt", map_location="cpu", weights_only=True)
assert other["round"] == s["round"] and len(s["gen"]) == 2
del s, other
os.makedirs("/kaggle/working/{run}", exist_ok=True)
for f in glob.glob(os.path.join(os.path.dirname(prev[0]), "*")):
    dest = Path("/kaggle/working/{run}")/Path(f).name
    shutil.copytree(f, dest, copy_function=shutil.copyfile) if Path(f).is_dir() else shutil.copyfile(f, dest)
print("resumed from", prev[0])
"""
    yield "code", """t = time.monotonic()
sys.path.insert(0, "/kaggle/temp/src")
from core import data as D
D.build_npy(D.find_root(), "/kaggle/temp/v4npy")    # one reader; every rank then memmaps (V4_NPY)
print(f"npy cache built in {time.monotonic() - t:.0f}s")"""
    yield "code", resume + f"""os.environ.update(TORCHINDUCTOR_COMPILE_THREADS="2", PYTHONUNBUFFERED="1", OMP_NUM_THREADS="2",
                  PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",   # GPU near-full: avoid allocator thrash (MobiHet 30/10)
                  V4_NPY="/kaggle/temp/v4npy")
budget = {a.max_hours} - (time.monotonic() - T0) / 3600
cmd = {('cd /kaggle/temp/src && torchrun --standalone --nproc_per_node=2 ' + args)!r}.replace("BUDGET", f"{{budget - 0.4:.2f}}")
print(cmd)
rc = subprocess.run(cmd, shell=True).returncode
assert rc == 0, f"training exited {{rc}}"
"""
    yield "code", f"""for f in glob.glob("/kaggle/working/{run}/*.jsonl"):
    print(f, open(f).read()[-3000:])"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--method", default="fedavg")
    ap.add_argument("--no-wandb", action="store_true", help="omit W&B login and logging")
    ap.add_argument("--run", default="", help="run dir name (default slug); keep it across resume sessions")
    ap.add_argument("--width", type=float, default=1.0)
    ap.add_argument("--rounds", type=int, default=50)
    ap.add_argument("--max-hours", type=float, default=11.5)
    ap.add_argument("--set", nargs="*", default=[])
    ap.add_argument("--args", default="", help="replace the run_fl.py command line (e.g. a centralized script)")
    ap.add_argument("--sha", default="")
    ap.add_argument("--resume-kernel", default="", help="<owner>/<slug> whose output holds <run>/state.pt")
    ap.add_argument("--input-kernel", default="", help="<owner>/<slug> mounted read-only under /kaggle/input (e.g. CANPerFL's FedAvg)")
    a = ap.parse_args()
    sha = a.sha or subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_markdown_cell(s) if k == "markdown" else nbformat.v4.new_code_cell(s) for k, s in cells(a, sha)]
    nb.metadata.update({
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python", "version": "3.12"},
        "kaggle": {"accelerator": "nvidiaTeslaT4", "isGpuEnabled": True, "isInternetEnabled": True, "language": "python",
                   "sourceType": "notebook"}})
    out = os.path.join(ROOT, "notebooks", a.slug)
    os.makedirs(out, exist_ok=True)
    nbformat.write(nb, os.path.join(out, f"{a.slug}.ipynb"))
    meta = {"id": f"{a.owner}/{a.slug}", "title": a.slug, "code_file": f"{a.slug}.ipynb", "language": "python",
            "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_internet": True,
            "machine_shape": "NvidiaTeslaT4", "docker_image": RUNTIME["docker_image"],
            "dataset_sources": [DATASET], "kernel_sources": [k for k in (a.resume_kernel, a.input_kernel) if k],
            "competition_sources": [], "model_sources": []}
    json.dump(meta, open(os.path.join(out, "kernel-metadata.json"), "w"), indent=1)
    print(out, sha)


if __name__ == "__main__":
    main()
