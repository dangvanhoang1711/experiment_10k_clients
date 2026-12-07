"""Calculate the five mixed baselines' R50 payload directly from the locked dataset archive."""
import argparse
import csv
import hashlib
from io import BytesIO
import math
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile

import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core import data
from core.mixed_backbones import config as backbone_config
from core.model_assignment import CASES, load_assignment
from methods.pfedes import ProxyExtractor
from scripts.mixed_10k_communication import communication, PROTOTYPES


def class_support(archive):
    with ZipFile(archive) as source:
        for sidecar, expected in data.CONTRACT["sidecar_sha256"].items():
            assert hashlib.sha256(source.read(sidecar)).hexdigest() == expected, sidecar
        paths = [name for name in source.namelist()
                 if PurePosixPath(name).parts[0] == "train" and name.endswith(".parquet")]
        assert paths and len(paths) == len(set(paths))
        clients = pq.read_table(BytesIO(source.read("clients.parquet"))).sort_by("client_id")
        assert np.array_equal(clients["client_id"].to_numpy(), np.arange(data.N_CLIENTS))
        counts = np.zeros((data.N_CLIENTS, 2, data.N_CLS), np.int64)
        for name in paths:
            columns = pq.ParquetFile(BytesIO(source.read(name))).read(columns=["client_id", "label", "fold"])
            ids, labels, folds = (columns[col].to_numpy(zero_copy_only=False) for col in columns.column_names)
            assert ((ids >= 0) & (ids < data.N_CLIENTS)).all()
            assert ((labels >= 0) & (labels < data.N_CLS)).all()
            assert np.isin(folds, ("train", "val")).all()
            indices = (ids * 2 + (folds == "val")) * data.N_CLS + labels
            counts += np.bincount(indices, minlength=counts.size).reshape(counts.shape)
        assert np.array_equal(counts.sum(axis=2), np.stack([clients[f].to_numpy() for f in ("train", "val")], axis=1))
    return (counts.sum(axis=1) > 0).sum(axis=1)


def calculate(support):
    dimension = backbone_config("dagsnet")["head_hidden"]
    proxy = ProxyExtractor(dict(n_features=data.N_IN, patch_len=7))
    proxy_bytes = 4 * sum(param.numel() for param in proxy.parameters())
    for case, case_models in CASES.items():
        assignment = load_assignment(ROOT/"results/mixed-model-10k-v1", case)
        groups = {model: [cid for cid in assignment if assignment[cid] == model] for model, _ in case_models}
        for method in (*PROTOTYPES, "pfedes"):
            down = (proxy_bytes if method == "pfedes" else
                    4 * data.N_CLS * (math.ceil(dimension / 10) if method == "tinyproto" else dimension))
            for label, ids in {"all": list(assignment), **groups}.items():
                pairs = int(support[ids].sum())
                cfg = dict(method=method, clients=ids, class_support={label: pairs},
                           payload_bytes={"up": proxy_bytes, "down": down})
                payload = communication(cfg, {}, 1)
                uplink, downlink = payload["comm_uplink_B"], payload["comm_downlink_B"]
                yield dict(case=case, method=method, backbone=label, clients=len(ids), client_class_pairs=pairs,
                           uplink_B_per_round=uplink, downlink_B_per_round=downlink,
                           uplink_B_R50=50*uplink, downlink_B_R50=50*downlink, total_B_R50=50*(uplink+downlink))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_zip", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT/"results/communication/10k-mixed-10k-communication.csv")
    args = parser.parse_args()
    rows = list(calculate(class_support(args.dataset_zip)))
    tmp = args.out.with_suffix(".tmp")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tmp.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(args.out)
    print(f"{args.out}: {len(rows)} rows")


if __name__ == "__main__":
    main()
