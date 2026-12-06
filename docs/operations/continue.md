# Bàn giao VeReMi 10k — 06/12/2026 16:30 (+07)

Trạng thái sống của cả 5k và 10k nằm ở **[bàn giao chung](../../../experiment/docs/operations/continue.md)**: DT bổ sung 15 ô,
tám ô BERT metric, job nền, quy tắc push và kernel registry. File này chỉ giữ phần riêng của 10k còn hiệu lực.
Lịch sử đến 05/12: [snapshot trước khi rút gọn](../archive/continue-10k-20261205-before-cleanup.md) · [đến 29/11](../archive/continue-10k-20261129.md).

## Đã chốt

- Mixed 54/54 endpoint R50 (45 baseline + 9 MobiHet L4), đủ hai rank trên Release. [Bảng theo kịch bản](../../experiments/README.md) · [Sổ backup](backup.md).
- MobiHet (phiên bản DT) **27/27 PASS R50** (9 kịch bản × 3 seed, 06/12; checkpoint 27/27 VERIFIED). [CSV](../../reports/10k-mobihet-dt-results.csv) ·
  [Payload](../../reports/10k-mobihet-dt-communication.csv) · [FLOP](../research/single-10k-cost.md#mobihet-dt).
- Single-model baseline **252/252** có metric (cộng mixed 297/297); tám ô BERT đã chấm lại từ checkpoint R50 chính thức (BERT 42/42, 06/12).
  [Bảng](../../reports/10k-single-model-results.md) · [Ref BERT chính thức](../../reports/10k-bert-official-checkpoint-overrides.csv).

## Còn mở (chi tiết ở bàn giao chung)

- DT bổ sung: **15/15 PASS R50**, đã backup; bảng sinh bằng `report-final.py --remaining` (06/12 18:40).
- BERT metric xong (42/42): `runs/bert-10k-metrics-dec05/{prepare,build_push_collect,publish}.py`.
- FLOP mixed g1 (1 client/bước): 13/15 baseline đã thay trong `reports/10k-mixed-10k-compute.csv` (06/12, `publish.py`); V2X-HtFL case1/3
  đếm lại từ source a4 (`hiulhuy/…case1…g1a4-flops/1`, `datninhz/…case3…g1a4-flops/1`), collector `build_push_collect.py`.
  **Chưa làm:** FLOP DT mixed-case2 10k vẫn ở packing cũ (cần override `group_rows` 64); FLOP DT cho các ô DT bổ sung
  (DAGSNet, BERT, CNN-BiGRU, mixed1, mixed3) chưa đo — `reports/10k-mobihet-dt-compute.csv` chỉ có MLP, SAE, TabM, mixed-case2.

## Dọn kernel local — 05/12 19:55

- `notebooks/` và `bert/notebooks/` (gitignored) chỉ giữ thư mục build của **15 kernel đang QUEUED/RUNNING** theo kernel registry
  (12 DT bổ sung, 3 BERT metric). 237 bản build đã xong hoặc đã bị thay (gồm `teasel-causeway`, bị `yarrow-causey` thay) chuyển vào
  `notebooks/_archive-20261205/` và `bert/notebooks/_archive-20261205/`, mỗi nơi có README liệt kê thư mục → exact kernel.
  Nối phiên mixed DT cần notebook cha: builder đọc thư mục cha, nên thư mục của kernel đang chạy phải ở nguyên chỗ.
- Kernel trên Kaggle **không bị xóa**: output/checkpoint của chúng vẫn là nguồn collect theo exact ref.
- `docs/research/results.md` (bảng 5k DAGSNet 04/11, chép nhầm sang repo này) → [archive](../archive/research/results-5k-dagsnet-20261104.md).

