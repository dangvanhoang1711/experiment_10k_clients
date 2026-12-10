# Ablation MobiHet — 10.003 clients (hoàn tất 10/12/2026)

Ablation độc lập của **MobiHet (phiên bản DT)** có ba arm `G0`, `NB`, `NC`, chạy trên 9 kịch bản × 3 seed (81 run), cấu hình như ablation 5k
(định nghĩa arm: [`../experiment/ablation/README.md`](../../experiment/ablation/README.md); G0 bỏ sinh data, NB bỏ ngân sách dòng, NC bỏ nén).
Owner mở đợt này ngày 08/12. **81/81 PASS R50** (audit `effective_hp(arm)`), checkpoint trên Release `checkpoints-10k-mobihet-ablation-{g0,nb,nc}-v1`
(biên nhận `runs/mobihet-dtabl-10k-20261208/release-receipts/`). Code và ledger: `runs/mobihet-dtabl-10k-20261208/` (gitignored).

- [results.csv](results.csv): 10 metric R50 (single-model: view `private`; mixed: `client` + từng backbone).
- [communication.csv](communication.csv): byte mỗi client (bootstrap + 50 round), 81/81 seed đo.
- [cost-estimate.csv](cost-estimate.csv): 27 ô, compute và byte **đều đo** (27/27 trace g1, 81/81 seed).
- FLOP g1: [compute/results/10k-mobihet-ablation-compute.csv](../compute/results/10k-mobihet-ablation-compute.csv).
- Theo round: dòng `mobihet_{g0,nb,nc}` trong [per-round-compute.csv](../compute/results/per-round-compute.csv) (trace `compute/raw/<kịch bản>-<arm>-g1.count.json`),
  [per-round-communication-summary.csv](../results/per-round-communication-summary.csv), [per-round-communication-seeds.csv](../results/per-round-communication-seeds.csv).
  Hồ sơ run: `results/<kịch bản>/runs/mobihet_<arm>-s<seed>/` (phiên nối ghép `rounds.jsonl` cha + con, đủ R1–R50).
- Dựng lại số: `report.py` → `scripts/build_run_dossiers.py` → `compute/src/build_per_round_costs.py --repo . --is-10k` → `estimate_costs.py`.

## F1-macro R50 (%), trung bình ± độ lệch chuẩn 3 seed

DT = MobiHet chính thức ([results/mobihet/results.csv](../results/mobihet/results.csv)). Single-model view `private`, mixed view `client`.

| kịch bản | DT | G0 | NB | NC |
|---|---|---|---|---|
| dagsnet | 93.20 ± 0.03 | 92.04 ± 0.03 | 93.50 ± 0.07 | 93.25 ± 0.06 |
| bert | 94.97 ± 0.02 | 92.44 ± 0.11 | 95.08 ± 0.01 | 94.98 ± 0.02 |
| cnn-bigru-attention | 88.88 ± 0.06 | 85.35 ± 0.05 | 89.41 ± 0.08 | 88.90 ± 0.02 |
| mlp | 93.00 ± 0.06 | 90.83 ± 0.07 | 93.15 ± 0.05 | 93.01 ± 0.06 |
| tabm | 91.43 ± 0.25 | 89.33 ± 0.04 | 91.48 ± 0.27 | 91.42 ± 0.24 |
| sae | 79.21 ± 0.36 | 75.64 ± 0.25 | 78.97 ± 0.33 | 79.19 ± 0.36 |
| mixed-case1 | 92.44 ± 0.04 | 89.70 ± 0.02 | 92.75 ± 0.05 | 92.45 ± 0.02 |
| mixed-case2 | 91.99 ± 0.05 | 89.72 ± 0.02 | 92.14 ± 0.06 | 91.98 ± 0.05 |
| mixed-case3 | 92.24 ± 0.03 | 89.75 ± 0.03 | 92.46 ± 0.03 | 92.24 ± 0.04 |

Đọc: bỏ sinh data (G0) giảm 1,2–3,6 điểm ở mọi kịch bản. Bỏ ngân sách dòng (NB) nhích +0,05…+0,53 điểm (trừ SAE −0,24) nhưng compute ×1,63–1,75 DT.
Bỏ nén (NC) trùng DT trong ±0,05 điểm, byte gấp ~6,8× NB.

## Chi phí R50 (đo)

| kịch bản | G0 TFLOP | NB TFLOP | NC TFLOP | G0 MB/client | NB MB/client | NC MB/client |
|---|---:|---:|---:|---:|---:|---:|
| dagsnet | 26,084 | 52,844 | 30,291 | 0.012 | 0.323 | 2.185 |
| bert | 78,993 | 160,659 | 91,801 | 0.017 | 0.327 | 2.185 |
| cnn-bigru | 47,524 | 96,597 | 55,225 | 0.019 | 0.330 | 2.185 |
| tabm | 193 | 405 | 232 | 0.020 | 0.331 | 2.185 |
| sae | 47 | 108 | 63 | 0.020 | 0.332 | 2.185 |
| mlp | 71 | 158 | 91 | 0.019 | 0.329 | 2.185 |
| mixed-case1 | 50,137 | 102,015 | 61,212 | 0.016 | 0.327 | 2.185 |
| mixed-case2 | 254 | 524 | 316 | 0.019 | 0.330 | 2.185 |
| mixed-case3 | 30,593 | 62,298 | 38,304 | 0.018 | 0.329 | 2.185 |

So DT: G0 ×0,75–0,86, NB ×1,63–1,75, NC ×1,00 compute. Khung thư mục giống `../experiment/ablation/README.md`.
