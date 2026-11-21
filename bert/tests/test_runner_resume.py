"""Real runner checkpoint continuation must match uninterrupted BERT training."""
import json
import sys

import numpy as np
import pytest
import torch

from core import data
from scripts import run_fl


@pytest.mark.parametrize("method", ["fedavg", "v2x_htfl"])
@pytest.mark.parametrize("seed", [41, 42, 43])
def test_resume_matches_continuous(tmp_path, monkeypatch, method, seed):
    torch.set_num_threads(2)
    rng = np.random.default_rng(9)
    cache = tmp_path / "cache"
    cache.mkdir()
    for split, n in (("train", 8), ("test", 4)):
        arrays = dict(X=rng.normal(size=(2*n, 77)).astype(np.float16),
                      Y=(np.arange(2*n) % 4).astype(np.int8),
                      off=np.array([0, n, 2*n]), ids=np.array([0, 1]),
                      F=np.zeros(2*n, dtype=np.int8))
        for key, value in arrays.items():
            np.save(cache / f"{split}_{key}.npy", value)
    (cache / "done").write_text(json.dumps({"splits": ["train", "test"], "dataset_sha256": data.CONTRACT_SHA256}))
    monkeypatch.setenv("V4_NPY", str(cache))
    monkeypatch.setattr(data, "N_CLIENTS", 2)
    monkeypatch.setattr(data, "find_root", lambda: str(tmp_path))
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

    def launch(out, stop=0):
        monkeypatch.setattr(sys, "argv", ["run_fl", "--method", method, "--out", str(out),
                            "--rounds", "2", "--stop-after", str(stop), "--set", f"seed={seed}",
                            "batch=4", "group_rows=8", "amp=false", "server_epochs=1"])
        run_fl.main()

    direct, resumed = tmp_path / "direct", tmp_path / "resumed"
    launch(direct)
    launch(resumed, 1)
    launch(resumed)

    def same(a, b):
        if torch.is_tensor(a):
            assert torch.equal(a, b)
        elif isinstance(a, dict):
            assert a.keys() == b.keys()
            for k in a:
                same(a[k], b[k])
        elif isinstance(a, (list, tuple)):
            assert len(a) == len(b)
            for x, y in zip(a, b):
                same(x, y)
        else:
            assert a == b

    same(torch.load(direct / "state.pt", weights_only=True),
         torch.load(resumed / "state.pt", weights_only=True))
    for name in ("cms_r001.npz", "cms_r002.npz"):
        with np.load(direct / name) as a, np.load(resumed / name) as b:
            for key in a.files:
                np.testing.assert_array_equal(a[key], b[key])
    history = [json.loads(line) for line in (resumed / "rounds.jsonl").read_text().splitlines()]
    assert [row["round"] for row in history] == [1, 2]
    assert all(row["skipped_frac"] == 0 for row in history)
