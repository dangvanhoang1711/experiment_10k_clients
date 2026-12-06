# Bàn giao VeReMi 10k — 06/12/2026 12:00 (+07)

Trạng thái sống của cả 5k và 10k nằm ở **[bàn giao chung](../../../experiment/docs/operations/continue.md)**: DT bổ sung 15 ô,
tám ô BERT metric, job nền, quy tắc push và kernel registry. File này chỉ giữ phần riêng của 10k còn hiệu lực.
Lịch sử đến 05/12: [snapshot trước khi rút gọn](../archive/continue-10k-20261205-before-cleanup.md) · [đến 29/11](../archive/continue-10k-20261129.md).

## Đã chốt

- Mixed 54/54 endpoint R50 (45 baseline + 9 MobiHet L4), đủ hai rank trên Release. [Bảng theo kịch bản](../../experiments/README.md) · [Sổ backup](backup.md).
- MobiHet DT model nhỏ (TabM, SAE, MLP, mixed case2 × 3 seed) **12/12 PASS R50**. [CSV](../../reports/10k-mobihet-dt-results.csv) ·
  [Payload](../../reports/10k-mobihet-dt-communication.csv) · [FLOP](../research/single-10k-cost.md#mobihet-dt).
- Single-model baseline **252/252** có metric (cộng mixed 297/297); tám ô BERT đã chấm lại từ checkpoint R50 chính thức (BERT 42/42, 06/12).
  [Bảng](../../reports/10k-single-model-results.md) · [Ref BERT chính thức](../../reports/10k-bert-official-checkpoint-overrides.csv).

## Còn mở (chi tiết ở bàn giao chung)

- DT bổ sung: 15/15 đã push, **11 PASS R50** (06/12 14:10, tắt máy); mixed1 s41 phiên 2 `sunny070306/savanna-moorland1/1` RUNNING, mixed1 s43 dừng R42 (state trên
  Release, driver tự nối khi chạy lại), còn, BERT s43 (RUNNING),
  BERT s41 phiên 2 qua relay `minhtriethihi/bittern-quayside/1` (RUNNING; bản heykewtiie đã hủy). Driver `runs/mobihet-dt-single-10k-20261202/remaining-dec05.py`
  pull state + `models/` về ORICO `experiment-data/experiment_10k_clients/dt-remaining-pulls/`, backup Release `checkpoints-10k-mobihet-dt-v1`.
- BERT metric xong (42/42): `runs/bert-10k-metrics-dec05/{prepare,build_push_collect,publish}.py`.
- FLOP mixed g1 (1 client/bước): `runs/mixed-10k-compute-g1-dec05/build_push_collect.py`; DT mixed cần override `group_rows` (chưa làm).
- Đổi tên `reports/10k-mixed-10k-*.csv` và 5 release đã xác minh; chưa commit.

## Dọn kernel local — 05/12 19:55

- `notebooks/` và `bert/notebooks/` (gitignored) chỉ giữ thư mục build của **15 kernel đang QUEUED/RUNNING** theo kernel registry
  (12 DT bổ sung, 3 BERT metric). 237 bản build đã xong hoặc đã bị thay (gồm `teasel-causeway`, bị `yarrow-causey` thay) chuyển vào
  `notebooks/_archive-20261205/` và `bert/notebooks/_archive-20261205/`, mỗi nơi có README liệt kê thư mục → exact kernel.
  Nối phiên mixed DT cần notebook cha: builder đọc thư mục cha, nên thư mục của kernel đang chạy phải ở nguyên chỗ.
- Kernel trên Kaggle **không bị xóa**: output/checkpoint của chúng vẫn là nguồn collect theo exact ref.
- `docs/research/results.md` (bảng 5k DAGSNet 04/11, chép nhầm sang repo này) → [archive](../archive/research/results-5k-dagsnet-20261104.md).

