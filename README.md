# fl_dagsnet_veremi_10000clients

Private working repository for the **10,000-client** VeReMi experiment matrix.

Planned scope:

- centralized;
- 14 FL baselines × 6 single models × seeds 41/42/43;
- models: DAGSNet, BERT, CNN-BiGRU-Attention, MLP, TabM, SAE; CNN-LSTM removed;
- 3 fixed mixed-model cases × seeds 41/42/43;
- same protocol, model code and evaluation contracts as the audited 5,343-client repository;
- intended scientific change: client population/partition only.

BERT standalone FL from old main is under [bert/](bert/README.md).
Configuration checks and retained architecture-specific adapters: [alignment audit](docs/research/bert-import-alignment.md).

## Current gate

Initial commit is a clean source/documentation snapshot from the 5,343-client repository.
Dataset configured: actual **10,003 clients** (not 10,000 independent vehicles).
See [dataset audit and fixed assignments](knowledge/dataset-10k.md). Source, loader,
cache/checkpoint identity and active builders updated. No training launched; GPU gates remain.

## Baseline inherited from previous repository

Federated IDS cho V2X trên VeReMi NextGen v4: **5.343 client = 5.343 xe nhận**, 16 lớp, DAGSNet. Dựng lại 15 phương pháp FL
(FedAvg, FedProx, SCAFFOLD, AFPHA, FD-IDS, APFed, LwFedNIDS, V2X-HtFL, CANPerFL, TinyProto, pFedES, NILM-FL, FedTGP, PerFed-SKD,
FedProto), phương pháp đề xuất MobiHet và centralized, **cùng một protocol** ([docs/research/protocol.md](docs/research/protocol.md)).

- Dataset: Kaggle [`odixe0502/veremi-nextgen-v4-scaled-per-vehicle`](https://www.kaggle.com/datasets/odixe0502/veremi-nextgen-v4-scaled-per-vehicle) — [mô tả](knowledge/dataset.md).
- Model: [DAGSNet cho 77 đầu vào](knowledge/dagsnet.md).
- Bắt đầu: [CONTEXT.md](CONTEXT.md). Env: conda `nckh` ([environment.yml](environment.yml)).

```
core/      DAGSNet tham chiếu + bản grouped (nhiều client/bước), dữ liệu thường trú GPU, AdamW theo client, eval, metric
methods/   một file mỗi phương pháp (chỉ cơ chế)
scripts/   run_fl.py (chạy FL), centralized, benchmark, notebook Kaggle
tests/     test tương đương / đơn vị
knowledge/ dữ kiện bất biến (máy, dataset, DAGSNet)
docs/      protocol, danh mục phương pháp, kết quả, vận hành
```
