# Ablation MobiHet — 10.003 clients (đang chạy từ 08/12/2026)

Ablation độc lập của **MobiHet (phiên bản DT)** có ba arm `G0`, `NB`, `NC`, chạy trên 9 kịch bản × 3 seed (81 run), cấu hình như ablation 5k.
Owner mở đợt này ngày 08/12. Trạng thái và lệnh nằm trong [bàn giao](../docs/operations/continue.md); code nằm ở [`runs/mobihet-dtabl-10k-20261208/`](../runs/mobihet-dtabl-10k-20261208/).

- [results.csv](results.csv): 10 metric, chỉ lấy run đã PASS R50 (cập nhật bằng `report.py`).
- [communication.csv](communication.csv): byte cho mỗi client (bootstrap + 50 round).
- FLOP g1: [compute/results/10k-mobihet-ablation-compute.csv](../compute/results/10k-mobihet-ablation-compute.csv).
- **Theo round (cùng cấu trúc 5k):** dòng `mobihet_{g0,nb,nc}` trong [per-round-compute.csv](../compute/results/per-round-compute.csv) (trace `compute/raw/<kịch bản>-<arm>-g1.count.json`), [per-round-communication-summary.csv](../results/per-round-communication-summary.csv) và [per-round-communication-seeds.csv](../results/per-round-communication-seeds.csv) (từ `results/<kịch bản>/runs/mobihet_<arm>-s<seed>/rounds.jsonl`). Chỉ ghi số đo được.
- **Ước tính đủ 27 ô:** [cost-estimate.csv](cost-estimate.csv) (`runs/mobihet-dtabl-10k-20261208/estimate_costs.py`). Ô đã đo thì dùng số đo; ô chưa đo thì ước tính, cột `*_basis` ghi cách ước tính (compute: DT × tỷ số arm/DT đã đo; byte: bootstrap theo arm + payload mỗi round của DT cùng kịch bản).
  Cập nhật lại theo thứ tự: `report.py` → `scripts/build_run_dossiers.py` → `compute/src/build_per_round_costs.py --repo . --is-10k` → `estimate_costs.py`.

Phương pháp chính thức ở 10k: [results/mobihet/results.csv](../results/mobihet/results.csv). Khung thư mục giống `../experiment/ablation/README.md`.
