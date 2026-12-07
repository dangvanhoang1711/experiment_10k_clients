# Bàn giao VeReMi 10k — 08/12/2026 (+07): HOÀN TẤT 100%

Trạng thái chung 5k + 10k: **[bàn giao chung](../../../experiment/docs/operations/continue.md)**. 10k không còn kernel, collector hay việc chờ.
Lịch sử đến 05/12: [snapshot trước khi rút gọn](../../archive/docs/continue-10k-20261205-before-cleanup.md) · [đến 29/11](../../archive/docs/continue-10k-20261129.md).

## Đã chốt

- Mixed **45/45** baseline R50 (+ 9 MobiHet L4 trong archive), đủ hai rank trên Release. [Bảng theo kịch bản](../../results/README.md) · [Sổ backup](backup.md).
- Single-model baseline **252/252** (BERT 42/42 chấm lại từ checkpoint R50 chính thức). [Bảng](../../results/10k-single-model-results.md) ·
  [Ref BERT chính thức](../../results/10k-bert-official-checkpoint-overrides.csv).
- MobiHet (phiên bản DT) **27/27 PASS R50**, checkpoint 27/27 VERIFIED. [CSV](../../results/mobihet/results.csv) · [Payload](../../results/mobihet/communication.csv).
- Checkpoint **333/333** ô chính thức VERIFIED; trung gian 23/24 (`teasel-causeway` LOST, chuỗi đã chạy lại).
- FLOP g1: **84/84** đơn model ([bảng](../../compute/results/10k-single-model-compute.csv)), **15/15** mixed ([bảng](../../compute/results/10k-mixed-10k-compute.csv)),
  **9/9** MobiHet DT đủ tỷ số `× FedAvg` ([bảng](../../compute/results/10k-mobihet-dt-compute.csv), `cnn-bigru-attention = 1.162034`).
- Payload 270/270 lượt / 90/90 dòng ([results/communication/](../../results/communication/)). Lịch sử 50 round 9/9 kịch bản: 323/324 khớp bảng tuyệt đối + 1 BERT V2X-HTFL s42 `PROXY_SAME_SEED_HISTORY` (08/12 sửa 4 ô gắn nhầm nguồn, `scripts/fix_rounds_zips_dec08.py`).
- Hồ sơ run 324/324, mỗi run đúng 5 file (`rounds.jsonl` trong Git, bỏ `log/`, owner 08/12). Release `results-10k-final` 13/13 asset verified; chỉ mục `docs/operations/releases.csv`.
- Cấu trúc thư mục đợt 3 xong (07/12, `7ca3520`). 08/12: link tài liệu BERT archive trỏ sang repo 5k (`../experiment/archive/docs/bert/`).

## Quyết định chờ owner

- Repo 10k vẫn **private**; public cần quét credential toàn bộ lịch sử trước.

## Dọn kernel local — 05/12 19:55

- `notebooks/` và `bert/notebooks/` (gitignored) chỉ giữ thư mục build của **15 kernel đang QUEUED/RUNNING** theo kernel registry
  (12 DT bổ sung, 3 BERT metric). 237 bản build đã xong hoặc đã bị thay (gồm `teasel-causeway`, bị `yarrow-causey` thay) chuyển vào
  `notebooks/_archive-20261205/` và `bert/notebooks/_archive-20261205/`, mỗi nơi có README liệt kê thư mục → exact kernel.
  Nối phiên mixed DT cần notebook cha: builder đọc thư mục cha, nên thư mục của kernel đang chạy phải ở nguyên chỗ.
- Kernel trên Kaggle **không bị xóa**: output/checkpoint của chúng vẫn là nguồn collect theo exact ref.
- `docs/research/results.md` (bảng 5k DAGSNet 04/11, chép nhầm sang repo này) → [archive](../../archive/docs/research/results-5k-dagsnet-20261104.md).

