# experiment_10k_clients

Private working repository for the **10,000-client** VeReMi experiment matrix.

Planned scope:

- centralized;
- 14 FL baselines × 6 single models × seeds 41/42/43;
- models: DAGSNet, BERT, CNN-BiGRU-Attention, MLP, TabM, SAE; CNN-LSTM removed;
- 3 fixed mixed-model cases × 6 heterogeneous FL methods (including MobiHet L4) × seeds 41/42/43;
- shared training hyperparameters and evaluation contract with the 5,343-client experiment. See the mixed protocol for the run-level comparison limits.

BERT standalone FL from old main is under [bert/](bert/README.md).
Configuration checks and retained architecture-specific adapters: [alignment audit](docs/research/bert-import-alignment.md).

## Current scope

The locked dataset contains **10,003 clients**. See the [dataset audit](knowledge/dataset-10k.md) and
the [three-case mixed protocol](docs/research/mixed-10k.md).
The [live handoff](docs/operations/continue.md) links to each table and the collection ledger.
Run local tools from the `nckh` conda environment.

```
core/      DAGSNet tham chiếu + bản grouped (nhiều client/bước), dữ liệu thường trú GPU, AdamW theo client, eval, metric
methods/   một file mỗi phương pháp (chỉ cơ chế)
scripts/   run_fl.py (chạy FL), centralized, benchmark, notebook Kaggle
tests/     test tương đương / đơn vị
knowledge/ dữ kiện bất biến (máy, dataset, DAGSNet)
docs/      protocol, danh mục phương pháp, kết quả, vận hành
```
