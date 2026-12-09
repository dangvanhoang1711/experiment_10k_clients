# Compute — FLOP mọi kịch bản (10k — 10.003 subclient)

Đo FLOP theo quy ước **g1** (`group_rows = 64`, 1 client/nhóm, không đệm) trên panel 200 subclient, ngoại suy 50 round:
`bootstrap + (r1.train + r1.round_other) + 49 × (r2.train + r2.round_other)` (`eval` tách riêng).

## Cấu trúc thư mục

- `compute/raw/`: file profiler gốc (`*.count.json`, `mixed-baselines/*/flops.json`) + `experiment_manifest.json`.
- `compute/results/<kịch bản>/compute.csv`: bảng FLOP theo pha (`bootstrap`, `r1.train`, `r1.round_other`, `r2.train`, `r2.round_other`, `eval`) và tổng 50 round.
- `compute/results/10k-single-model-compute.csv`, `10k-mixed-10k-compute.csv`, `10k-mobihet-dt-compute.csv`, `10k-mobihet-ablation-compute.csv`: bảng tổng hợp.
- `compute/src/`: harness đếm op (`op_counter.py`, `total_compute.py`, `single_10k_count.py`, `report_single_10k_count.py`).

## Bảng theo kịch bản

| Kịch bản | Bảng compute |
|---|---|
| DAGSNet | [compute.csv](results/dagsnet/compute.csv) |
| FeatureBERT | [compute.csv](results/bert/compute.csv) |
| TabM | [compute.csv](results/tabm/compute.csv) |
| SAE | [compute.csv](results/sae/compute.csv) |
| MLP | [compute.csv](results/mlp/compute.csv) |
| CNN-BiGRU | [compute.csv](results/cnn-bigru/compute.csv) |
| Mixed case 1 | [compute.csv](results/mixed-case1/compute.csv) |
| Mixed case 2 | [compute.csv](results/mixed-case2/compute.csv) |
| Mixed case 3 | [compute.csv](results/mixed-case3/compute.csv) |
