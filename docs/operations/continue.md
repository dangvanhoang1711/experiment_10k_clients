# Bàn giao VeReMi 10k — 02/12/2026 16:04 (+07)

## MobiHet DT 10k — đợt model nhỏ 02/12/2026 (+07)

- Scope owner cập nhật: TabM, SAE, MLP và mixed case2, seed 41/42/43, tổng 12 ô DT. Notebook private 2×T4,
  data khóa 10.003 client, preflight 200 client tới R2 trước full R50.
- Ledger ghi **12/12** exact ref, đủ seed 41/42/43 cho cả bốn kịch bản.
  [Kết quả audit](../../reports/10k-mobihet-dt-results.csv) giữ **5/12** R50 PASS, đủ 10 metric theo exact version.
- Collector cũ đọc `config.world` cho single-model, trong khi metadata 2 GPU nằm ở `recovery/rank0.jsonl` và
  `rank1.jsonl`. Audit lại giữ gate 2 rank compiled, round liền mạch, AMP skip dưới 1% và kiểm đủ 10 metric từ CM.
- Job `experiment10k-dt-small-matrix-launch-20261202` đã submit đủ 12 ô.
  Job `experiment10k-dt-small-collect-repaired-20261202` tiếp tục pull/audit. Job
  `experiment10k-dt-small-release-20261202` đưa các R50 PASS lên draft `checkpoints-10k-mobihet-dt-v1`.
- Log local trong `runs/mobihet-dt-single-10k-20261202/` gồm `launch-matrix.log`, `collect-repaired.log`,
  `release.log`. Cùng thư mục có ledger `submissions.json`, audit `collection.json` và `release-receipts/`.
  State job ở `~/.codex/long-jobs/jobs/<job>/state.json`.

## MobiHet — test CUDA local, 02/12/2026 (+07)

- **PASS 15/15** trên RTX 3050 4 GB. Panel 200 client từ hợp đồng dữ liệu 10k, mixed case1–3 × MobiHet/DT/G0/NB/NC,
  đủ R1/R2. CM mỗi round đủ 170.503 dòng test, AMP skip lớn nhất 0,0434%, VRAM PyTorch peak 1,24 GiB.
  Ba test đối chiếu code/HP MobiHet cũng PASS.
- [Biên nhận](../../runs/mobihet-dt-cuda-smoke-20261202/results-verified.json) · [Log](../../runs/mobihet-dt-cuda-smoke-20261202/smoke-verified.log).
  Hai lượt probe trước giữ log và biên nhận để đối chiếu. Scope PASS là smoke local một GPU, panel 200.

## Mixed 10k — replay 21 endpoint, 02/12/2026 (+07)

- Cả 21 replay đã audit kết quả R50. Sáu pFedES nối phiên đã kiểm lịch sử R1–R50, health từng backbone, 10 metric từ
  confusion matrix và prefix từ phiên cha. Config và toàn bộ CM đến round cha khớp SHA-256.
  Đã tải và kiểm đủ 12 shard R50 trên ORICO, khớp SHA-256, round và hash config từng shard.
- Exact ref và kết quả nằm trong `runs/mixed-10k/checkpoint-replay-20261130/{submissions,collection}.json`.
  Biên và exact ref cha nằm trong `continuation-prefix-audit-dec02.json` cùng thư mục.
- Đã chốt bảng mixed chính thức gồm 21 replay và 33 ref gốc. GitHub Release có chỉ mục 54 endpoint, đủ hai rank mỗi endpoint,
  ZIP config/history/CM và bảng chi phí. Đã xác minh toàn bộ manifest, SHA-256, kích thước và ZIP. FLOP dùng 18 probe đã audit.
- Job mixed10k-finalize-after-fedtgp-dec02 thành công. Bước dọn cuối gỡ thêm 13 file local.
  [Bảng theo kịch bản](../../experiments/README.md) · [Sổ backup](backup.md).

## Thu hồi checkpoint Kaggle — 02/12/2026 (+07)

- Owner mở rộng phạm vi sang mọi checkpoint 10k Kaggle còn đọc được, gồm smoke và các phiên trung gian.
  Job kaggle-all-10k-checkpoint-inventory-dec02 kiểm kê từng version theo credential hiện có.
  Job kaggle-all-10k-parallel-backup-dec02 bổ sung inventory lỗi rồi chạy tối đa sáu phiên đồng thời và
  chia bốn luồng tải cho file lớn có HTTP Range. Job kaggle-10k-parallel-smoke-transfer-dec02 kéo hai phiên smoke trước.
  Pilot gặp timeout và lỗi symlink exFAT. Job kaggle-10k-parallel-smoke-retry-dec02 dùng file stage thường và retry đọc giới hạn.
  Logs và ledger trong runs/github-release-10k/kaggle-all-dec02/.
  Job mixed10k-r49-six-upload-dec02 đo push hai rank song song, tối đa ba part mỗi rank. Ethernet enp47s0
  thương lượng 100 Mbit/s và đạt 92,5 Mbit/s TX trong mẫu 4 giây của tải hiện hành.
- Mixed 54/54 đã chốt. Lượt mở chỗ dọn 24 shard, tổng 74,95 GB. Lượt chốt dọn thêm 13 file đã đối chiếu Release.
- Đã dọn DVC theo bảy pointer đã archive và đối chiếu trên Release. [Sổ backup](backup.md#github-release-và-dvc--02122026-07).
- Ba ô single-model tìm được cặp checkpoint R50 theo phiên thay thế trên Release. Còn thiếu CM để tái tính metric
  và bốn cấu hình DAGSNet chưa có receipt xác minh exact version. [Sổ backup](backup.md#github-release-và-dvc--02122026-07).

## Single-model 10k

- [Baseline đã công bố](../../reports/10k-single-model-results.md) đủ **252/252** cấu hình.
- [Archive MobiHet L4](../../experiments/archive/mobihet-pre-dt/README.md) giữ 18 single và 9 mixed R50.
- [Chi phí](../research/single-10k-cost.md) giữ 90 probe FLOP và 263 run byte theo phạm vi đo.
- [Lịch sử bàn giao đến 29/11](../archive/continue-10k-20261129.md).
