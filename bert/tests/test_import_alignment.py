"""Cross-repository contracts: protocol, defaults, model identity and source packaging."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
from types import SimpleNamespace

import pytest
import torch
from torch import nn

from core.bert import FeatureBERT
from methods.v2x_htfl import project
from scripts.gen_notebook import cells

BERT = Path(__file__).resolve().parents[1]
ROOT = BERT.parent
COMMON = ["core/" + n + ".py" for n in ("data", "fl", "local", "optim", "metrics", "evaluate", "tabm")]
COMMON += ["methods/" + n + ".py" for n in
           ("fedavg", "fedprox", "afpha", "canperfl", "fd_ids", "fedproto", "fedtgp", "nilm", "perfedskd", "tinyproto")]


@pytest.mark.parametrize("name", COMMON)
def test_common_engine_and_methods_match(name):
    assert (ROOT / name).read_text(encoding="utf-8") == (BERT / name).read_text(encoding="utf-8")


def test_protocol_and_data_contract():
    def protocol(path):
        return next(ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
                    if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PROTOCOL" for t in n.targets))
    assert protocol(ROOT / "scripts/run_fl.py") == protocol(BERT / "scripts/run_fl.py")
    for name in ("input_order.json", "label_mapping.json", "dataset_contract.json"):
        assert json.loads((ROOT / "knowledge" / name).read_text()) == json.loads((BERT / "knowledge" / name).read_text())


@pytest.mark.parametrize("method", [Path(p).stem for p in COMMON if p.startswith("methods/")]
                         + ["apfed", "lwfednids", "pfedes", "v2x_htfl"])
def test_method_hp_defaults(method):
    def defaults(path):
        result = {}
        for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get"):
                continue
            target = n.func.value
            is_hp = (isinstance(target, ast.Name) and target.id == "hp") or (isinstance(target, ast.Attribute) and target.attr == "hp")
            if is_hp and len(n.args) == 2 and isinstance(n.args[0], ast.Constant):
                result[n.args[0].value] = ast.dump(n.args[1])
        return result
    assert defaults(ROOT / f"methods/{method}.py") == defaults(BERT / f"methods/{method}.py")


@pytest.mark.parametrize("seed", [41, 42, 43])
def test_bert_identical_to_centralized(seed):
    # Load only the reference class; importing root core would shadow this suite's BERT engine.
    tree = ast.parse((ROOT / "core/central_backbones.py").read_text(encoding="utf-8"))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "FeatureBERT")
    namespace = dict(torch=torch, nn=nn)
    exec(compile(ast.Module(body=[cls], type_ignores=[]), "central-reference", "exec"), namespace)
    torch.manual_seed(seed)
    ref = namespace["FeatureBERT"]().eval()
    torch.manual_seed(seed)
    model = FeatureBERT().eval()
    assert sum(p.numel() for p in model.parameters()) == 77904
    for key, value in ref.state_dict().items():
        assert torch.equal(value, model.state_dict()[key])
    x = torch.randn(3, 77)
    torch.testing.assert_close(ref(x), model(x), rtol=0, atol=0)


def test_v2x_projection_stays_fp32_under_autocast():
    h = torch.randn(2, 4, 64, requires_grad=True)
    params = {"proj_v": torch.randn(2, 64, 64, requires_grad=True),
              "proj_g": torch.ones(2, 64, requires_grad=True),
              "proj_b": torch.zeros(2, 64, requires_grad=True)}
    with torch.autocast("cpu", dtype=torch.bfloat16):
        out = project(params, h)
    assert out.dtype == torch.float32
    out.square().mean().backward()
    assert all(p.grad is not None and p.grad.isfinite().all() for p in [h, *params.values()])


def test_notebook_contains_runnable_snapshot(tmp_path):
    args = SimpleNamespace(run="", slug="snapshot", method="fedavg", rounds=50,
                           args="", set=["seed=41"], overlay=[], resume_kernel="", resume_dataset="",
                           max_hours=5, dataset="owner/audited-data", wandb=False)
    all_cells = list(cells(args, "test-base"))
    source = next(s for kind, s in all_cells if kind == "code" and "overlay = " in s)
    assert '"git", "clone"' not in source
    work = tmp_path / "working"
    work.mkdir()
    exec(source.replace('"/kaggle', '"' + tmp_path.as_posix()), dict(shutil=shutil))
    target = tmp_path / "temp/src"
    manifest = json.loads((work / "provenance/source_manifest.json").read_text())
    for name, digest in manifest["files"].items():
        assert hashlib.sha256((target / name).read_bytes()).hexdigest() == digest
    assert (target / "core/bert.py").is_file()
    assert (target / "core/tabm.py").is_file()
    for kind, source in all_cells:
        if kind == "code":
            ast.parse(source)
    assert not any("W&B credential not embedded" in s for _, s in all_cells)
