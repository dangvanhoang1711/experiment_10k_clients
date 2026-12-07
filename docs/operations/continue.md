# Bàn giao VeReMi 10k — 07/12/2026 11:35 (+07), tạm dừng trước khi tắt máy

Trạng thái sống của cả 5k và 10k nằm ở **[bàn giao chung](../../../experiment/docs/operations/continue.md)**: DT bổ sung 15 ô,
tám ô BERT metric, job nền, quy tắc push và kernel registry. File này chỉ giữ phần riêng của 10k còn hiệu lực.
Lịch sử đến 05/12: [snapshot trước khi rút gọn](../../archive/docs/continue-10k-20261205-before-cleanup.md) · [đến 29/11](../../archive/docs/continue-10k-20261129.md).

06/12 19:03: archive đã chuyển về [archive/](../../archive/README.md). 07/12 01:55: đợt 2 chuyển `results/mobihet/{results,communication}.csv` (giữ symlink ở `reports/`) và 34 script one-off sang `archive/scripts/`. Collector compute tiếp tục dùng đường dẫn hiện tại.

## Đã chốt

- Mixed 54/54 endpoint R50 (45 baseline + 9 MobiHet L4), đủ hai rank trên Release. [Bảng theo kịch bản](../../results/README.md) · [Sổ backup](backup.md).
- MobiHet (phiên bản DT) **27/27 PASS R50** (9 kịch bản × 3 seed, 06/12; checkpoint 27/27 VERIFIED). [CSV](../../results/mobihet/results.csv) ·
  [Payload](../../results/mobihet/communication.csv) · [FLOP](../research/single-10k-cost.md#mobihet-dt).
- Single-model baseline **252/252** có metric (cộng mixed 297/297); tám ô BERT đã chấm lại từ checkpoint R50 chính thức (BERT 42/42, 06/12).
  [Bảng](../../results/10k-single-model-results.md) · [Ref BERT chính thức](../../results/10k-bert-official-checkpoint-overrides.csv).

## Còn mở (chi tiết ở bàn giao chung)

- DT bổ sung: **15/15 PASS R50**, đã backup; bảng sinh bằng `report-final.py --remaining` (06/12 18:40).
- BERT metric xong (42/42): `runs/bert-10k-metrics-dec05/{prepare,build_push_collect,publish}.py`.
- FLOP mixed g1 đã audit đủ **15/15 baseline**, khớp bảng chính và bảng từng case. V2X-HtFL case3 a4 `datninhz/mix128-10k-case3-v2x-htfl-s42-g1a4-flops/1` đạt 807,45 TFLOP công thức và 824,16 TFLOP gồm ước tính số học trên panel R50. [Bảng FLOP](../../compute/results/10k-mixed-10k-compute.csv).
- FLOP đơn model g1: bảng tạm **76/84** dòng (`dagsnet`, `bert`, `tabm`, `sae`, `mlp` đủ 14/14; `cnn-bigru-attention` 6/14; còn 1 kernel `tamnp2807/single10k-count-cnn-bigru-attention-g1a/1`). Xem job trong [bàn giao chung](../../../experiment/docs/operations/continue.md).
- FLOP MobiHet (DT) g1: **9/9 kịch bản PASS & đã ghi** [10k-mobihet-dt-compute.csv](../../compute/results/10k-mobihet-dt-compute.csv) và [single-10k-cost.md](../research/single-10k-cost.md) (bản g4096 lưu tại `archive/compute-g4096/10k-mobihet-dt-compute-g4096.csv`). **8/9** đã có tỷ số `× đối chứng`, còn `cnn-bigru-attention` chờ 1 kernel trên.

## Dọn kernel local — 05/12 19:55

- `notebooks/` và `bert/notebooks/` (gitignored) chỉ giữ thư mục build của **15 kernel đang QUEUED/RUNNING** theo kernel registry
  (12 DT bổ sung, 3 BERT metric). 237 bản build đã xong hoặc đã bị thay (gồm `teasel-causeway`, bị `yarrow-causey` thay) chuyển vào
  `notebooks/_archive-20261205/` và `bert/notebooks/_archive-20261205/`, mỗi nơi có README liệt kê thư mục → exact kernel.
  Nối phiên mixed DT cần notebook cha: builder đọc thư mục cha, nên thư mục của kernel đang chạy phải ở nguyên chỗ.
- Kernel trên Kaggle **không bị xóa**: output/checkpoint của chúng vẫn là nguồn collect theo exact ref.
- `docs/research/results.md` (bảng 5k DAGSNet 04/11, chép nhầm sang repo này) → [archive](../../archive/docs/research/results-5k-dagsnet-20261104.md).

