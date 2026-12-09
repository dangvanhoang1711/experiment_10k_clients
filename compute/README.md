# Compute — FLOP mọi kịch bản (10k — 10.003 subclient)

Đo FLOP theo quy ước **g1** (`group_rows = 64`, 1 client/nhóm, không đệm) trên panel 200 subclient, ngoại suy 50 round:
`bootstrap + (r1.train + r1.round_other) + 49 × (r2.train + r2.round_other)` (`eval` tách riêng).

## Cấu trúc thư mục

- `compute/raw/`: file profiler gốc (`*.count.json`, `mixed-baselines/*/flops.json`), `experiment_manifest.json`, và `server-fullscale-measured.json` (đo trực tiếp full-scale `_server(P, y)` của `FedTGP` & `V2X-HtFL` tại `N_p = 106.975`).
- [compute/results/per-round-compute.csv](results/per-round-compute.csv): bảng per-round (`bootstrap`, `R1`, `R2..R50`, tổng 50R) tách **Client** vs **Server**, scale lên **full 10.003 client (`37.361.273` dòng)** — single-backbone nhân theo số dòng, mixed case dùng hệ số trọng số backbone, server tuyến tính nhân `10003/200`, riêng `FedTGP`/`V2X-HtFL` dùng số đo trực tiếp full-scale. Sinh lại: `python compute/src/build_per_round_costs.py --repo . --is-10k`.
- `compute/results/<kịch bản>/compute.csv`: bảng FLOP theo pha (`bootstrap`, `r1.train`, `r1.round_other`, `r2.train`, `r2.round_other`, `eval`) và tổng 50 round.
- `compute/results/10k-single-model-compute.csv`, `10k-mixed-10k-compute.csv`, `10k-mobihet-dt-compute.csv`, `10k-mobihet-ablation-compute.csv`: bảng tổng hợp.
- `compute/src/`: harness đếm op (`op_counter.py`, `total_compute.py`, `single_10k_count.py`, `report_single_10k_count.py`, `build_per_round_costs.py`, `measure_server_fullscale.py`).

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
