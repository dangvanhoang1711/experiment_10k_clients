"""Private 2xT4 notebook that runs FLOP-count jobs of compute/src/single_10k_count.py (owner 29/11/2026).

Port of ../experiment compute/src/build_kaggle_count.py to this repo's embedded-source notebooks: the runtime source
(core, methods, knowledge, scripts/run_fl.py, compute/src, and the bert/ package) is embedded with SHA-256 per file,
npy data is built only for the 200 panel clients, and the jobs are split over the two GPUs (one queue worker per GPU).
Output: /kaggle/working/compute/<job>.count.{json,log} and panel.json.

    python compute/src/build_single_10k_count.py --owner ACCOUNT --backbone mlp [--hours 8]
"""
import argparse
import base64
import gzip
import hashlib
import json
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.build_mixed_fl import IMAGE  # noqa: E402
from scripts.compute.single_10k_count import BACKBONES, jobs, panel  # noqa: E402

DATASET = "odixe0502/veremi-nextgen-v4-scaled-10k-clients"
DATASET_SOURCE = "trietbackup/veremi-nextgen-v4-scaled-10k-clients"  # Kaggle mount; DATASET stays the locked contract identity
CLIENTS = ROOT/"runs/mixed-10k/dataset/clients.parquet"
# heavier jobs first so the two GPU queues finish close together
WEIGHT = {"nilm": 6, "apfed": 6, "pfedes": 8, "perfedskd": 5, "v2x_htfl": 5, "fd_ids": 4, "fedtgp": 4, "tinyproto": 4,
          "canperfl": 4, "mobihet": 8, "fedavg": 3, "fedprox": 3, "afpha": 3, "fedproto": 3, "lwfednids": 1}


def source_files():
    paths = {*ROOT.glob("core/*.py"), *ROOT.glob("methods/*.py"), *ROOT.glob("knowledge/*.json"),
             ROOT/"scripts/run_fl.py", ROOT/"scripts/run_p21_recovery.py", ROOT/"scripts/run_mixed_fl.py",
             *ROOT.glob("compute/src/*.py"),
             *ROOT.glob("bert/core/*.py"), *ROOT.glob("bert/methods/*.py"), *ROOT.glob("bert/knowledge/*.json"),
             ROOT/"bert/scripts/run_fl.py", ROOT/"bert/scripts/run_p21_recovery.py",
             ROOT/"bert/scripts/run_t3.py"}       # bert-mobihet runner (c1 lacked it: rc 1 in 8 s, 29/11)
    return {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in sorted(paths)}


def method_of(name):
    return name[len(next(b for b in sorted(BACKBONES, key=len, reverse=True) if name.startswith(b + "-"))) + 1:]


def split(names):
    gpu, load = [[], []], [0, 0]
    for n in sorted(names, key=lambda n: -WEIGHT[method_of(n)]):
        i = load.index(min(load))
        gpu[i].append(n)
        load[i] += WEIGHT[method_of(n)]
    return gpu


def build(owner, backbone, hours, names=None, revision="c1", group_rows=4096, job_timeout=5400):
    known = [j[0] for j in jobs()]
    names = names or [n for n in known if n.startswith(backbone + "-") and method_of(n) != "mobihet"]
    assert names and set(names) <= set(known), sorted(set(names) - set(known))
    slug = f"single10k-count-{backbone}-{revision}"
    source = source_files()
    hashes = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in source.items()}
    total = hashlib.sha256()
    for k in sorted(source):
        total.update(k.encode())
        total.update(source[k].encode())
    ids = panel(CLIENTS)
    queues = split(names)
    manifest = dict(role="single-10k-flops", backbone=backbone, jobs=names, gpu_queues=queues, dataset=DATASET,
                    panel=ids, panel_sha256=hashlib.sha256(json.dumps(ids).encode()).hexdigest(),
                    sets=[f"group_rows={group_rows}", "seed=42"], rounds=2, job_timeout=job_timeout, source_hashes=hashes, source_sha256=total.hexdigest())
    payload = base64.b64encode(gzip.compress(json.dumps(source, ensure_ascii=False).encode(), mtime=0)).decode("ascii")
    setup = '''import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
T0 = time.monotonic()
os.environ.update(OMP_NUM_THREADS="2", PYTHONUNBUFFERED="1", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
                  WANDB_MODE="disabled")
import torch
assert torch.cuda.device_count() == 2, torch.cuda.device_count()
assert all(torch.cuda.get_device_capability(i) == (7, 5) and "T4" in torch.cuda.get_device_name(i) for i in range(2))
print(torch.__version__, [torch.cuda.get_device_name(i) for i in range(2)], flush=True)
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
sys.path.insert(0, str(root))
'''
    data = '''from core import data as D
from scripts.compute.single_10k_count import panel
dataset = Path(D.find_root())
shutil.copyfile(dataset/"clients.parquet", work/"clients.parquet")
assert panel(dataset/"clients.parquet") == manifest["panel"], "panel differs from the build"
D.build_npy(dataset, "/kaggle/temp/panel-npy", clients=manifest["panel"], splits=("train", "test"))
print("panel npy built", round(time.monotonic() - T0), "s", flush=True)
'''
    run = '''out = work/"compute"
out.mkdir(exist_ok=True)
procs = []
for gpu, names in enumerate(manifest["gpu_queues"]):
    if not names:
        continue
    env = {**os.environ, "CUDA_VISIBLE_DEVICES": str(gpu), "V4_NPY": "/kaggle/temp/panel-npy", "PYTHONPATH": str(root),
           "COUNT_GROUP_ROWS": manifest["sets"][0].split("=")[1], "COUNT_TIMEOUT": str(manifest["job_timeout"]),
           "MOBIHET_RECOVERY_DIR": f"/kaggle/temp/mh-recovery-gpu{gpu}"}
    log = open(work/f"queue-gpu{gpu}.log", "w")
    procs.append(subprocess.Popen([sys.executable, "compute/src/single_10k_count.py", "--out", str(out),
                                   "--clients-parquet", str(work/"clients.parquet"), "--only", ",".join(names)],
                                  cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT))
codes = [p.wait() for p in procs]
for gpu in range(2):
    p = work/f"queue-gpu{gpu}.log"
    if p.exists():
        print(p.read_text(), flush=True)
status = {n: json.loads((out/f"{n}.count.json").read_text()).get("status") if (out/f"{n}.count.json").exists() else "missing"
          for n in manifest["jobs"]}
(work/"COUNT_STATUS.json").write_text(json.dumps(status, indent=2))
print(status, codes, round((time.monotonic() - T0)/3600, 2), "h", flush=True)
for name in out.iterdir():
    if name.is_dir():
        shutil.rmtree(name)
assert all(v == "done" for v in status.values()), status
'''
    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell(f"# {slug}"),
                                         *map(nbformat.v4.new_code_cell, (setup, embed, data, run))])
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
                docker_image=IMAGE, dataset_sources=[DATASET_SOURCE], kernel_sources=[], competition_sources=[])
    (folder/"kernel-metadata.json").write_text(json.dumps(meta, indent=2))
    return {"owner": owner, "slug": slug, "ref": f"{owner}/{slug}", "backbone": backbone, "jobs": names,
            "gpu_queues": queues, "hours": hours, "directory": str(folder), "source_sha256": total.hexdigest(),
            "panel_sha256": manifest["panel_sha256"], "notebook_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--owner", required=True)
    ap.add_argument("--backbone", required=True, help="a backbone (its 14 baseline jobs) or a slug label with --jobs")
    ap.add_argument("--hours", type=float, default=8)
    ap.add_argument("--jobs", default="")
    ap.add_argument("--revision", default="c1")
    ap.add_argument("--group-rows", type=int, default=4096, help="64 = one client per grouped step (g1 recount 06/12)")
    ap.add_argument("--job-timeout", type=int, default=5400)
    a = ap.parse_args()
    print(json.dumps(build(a.owner, a.backbone, a.hours, [j for j in a.jobs.split(",") if j], a.revision, a.group_rows,
                           a.job_timeout), indent=2))
