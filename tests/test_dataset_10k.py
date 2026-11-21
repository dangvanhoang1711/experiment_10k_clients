"""Dataset identity, high client IDs and stale-cache/checkpoint rejection."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import torch

from core import data
from core.model_assignment import N_CLIENTS, counts

ROOT = Path(__file__).resolve().parents[1]


def test_root_bert_and_assignment_share_contract():
    contract = json.loads((ROOT / "knowledge/dataset_contract.json").read_text())
    assert contract == json.loads((ROOT / "bert/knowledge/dataset_contract.json").read_text())
    assert data.N_CLIENTS == N_CLIENTS == contract["client_count"] == 10003
    assert list(counts("case1").values()) == [3001, 3001, 4001]
    assert list(counts("case3").values()) == [2001, 2001, 2001, 2000, 2000]
    assert (ROOT / "core/data.py").read_text() == (ROOT / "bert/core/data.py").read_text()


def test_wrong_mount_rejected_before_parquet_read(tmp_path, monkeypatch):
    (tmp_path / "split.json").write_bytes(b"expected")
    contract = {"sidecar_sha256": {"split.json": hashlib.sha256(b"expected").hexdigest()}}
    monkeypatch.setattr(data, "CONTRACT", contract)
    assert data.validate_root(str(tmp_path)) == str(tmp_path)
    (tmp_path / "split.json").write_bytes(b"old 5343")
    with pytest.raises(ValueError, match="identity mismatch"):
        data.validate_root(str(tmp_path))


def test_full_id_range_parquet_and_npy(tmp_path, monkeypatch):
    monkeypatch.delenv("V4_NPY", raising=False)
    monkeypatch.setattr(data, "validate_root", lambda root: root)
    ids = np.array([10002, 0, 5343, 5342, 10002, 0], dtype=np.int64)
    expected = np.array([0, 5342, 5343, 10002])
    for split in ("train", "test"):
        folder = tmp_path / split
        folder.mkdir()
        columns = {name: np.arange(6, dtype=np.float32)/10 for name in data.ORDER}
        columns.update(client_id=ids, fold=["train", "val", "train", "train", "val", "train"]
                       if split == "train" else ["test"]*6, label=np.arange(6, dtype=np.int8))
        pq.write_table(pa.table(columns), folder / "part.parquet")
    cache = tmp_path / "npy"
    data.build_npy(str(tmp_path), str(cache), clients=expected.tolist())
    for split in ("train", "test"):
        direct = data.load(str(tmp_path), split)
        cached = data.load_npy(str(cache), split)
        np.testing.assert_array_equal(cached.ids, expected)
        for key in ("X", "Y", "ids", "off"):
            np.testing.assert_array_equal(getattr(direct, key), getattr(cached, key))
    subset = data.load_npy(str(cache), "train", clients=[10002])
    assert subset.ids.tolist() == [10002] and len(subset.Y) == 2
    (cache / "done").write_text('["train", "test"]')
    with pytest.raises(ValueError, match="different/unverified dataset"):
        data.load_npy(str(cache), "train")


def test_canperfl_rejects_old_fedavg_parent(tmp_path):
    from methods.canperfl import Method
    path = tmp_path / "state.pt"
    torch.save(dict(method="fedavg", cfg={}, round=50), path)
    env = SimpleNamespace(hp={"init": str(path), "seed": 42}, cfg={},
                          dataset_sha256=data.CONTRACT_SHA256)
    with pytest.raises(AssertionError, match="dataset changed"):
        Method(env)


def test_active_builders_do_not_mount_old_data():
    for filename in ("scripts/gen_notebook.py", "scripts/build_tabm_fl.py",
                     "scripts/build_central_backbones.py", "scripts/build_mixed_fl.py",
                     "scripts/build_aligned_resume.py", "bert/scripts/gen_notebook.py"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "veremi-nextgen-v4-scaled-per-vehicle" not in text, filename
