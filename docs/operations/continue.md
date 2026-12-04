# Bàn giao VeReMi 10k — 03/12/2026 (+07)

## DT 10k bổ sung — 03/12/2026 (+07)

- Owner yêu cầu dùng slot dư sau 5k. Kế hoạch thêm 15 ô DT, gồm DAGSNet, CNN-BiGRU-Attention,
  FeatureBERT, mixed case1/case3, seed 41/42/43. Giữ ma trận cũ 12/12 PASS.
- CNN-BiGRU s42 `chuchimnon/starling-barometer/1` và DAGSNet s42 `thuyanh316/sandpiper-outlook/1` đã audit PASS R50.
  Mixed case1 s42 `khunglongtrex/teasel-causeway/1` và mixed case3 s42 `huygia1611/honeysuckle-promenade/1` đang theo dõi.
  Job `experiment10k-dt-remaining-dec03-retry-reboot` tiếp tục theo slot và quota,
  pull/audit exact ref, nối phiên từ checkpoint đủ điều kiện. Log và ledger `remaining-dec03-*` dưới
  `runs/mobihet-dt-single-10k-20261202/`. Job `experiment10k-dt-report-dec03-reboot` xuất bảng 27 ô khi toàn bộ đã audit PASS.
- Dọn tám shard SSD trùng Release, gồm một cặp FedTGP case1 s41 và ba cặp DT case2.
  [Biên nhận SHA-256](../../../experiment/runs/github-release-migration-20261129/ssd-cleanup-dec03.jsonl).

## MobiHet DT 10k — đợt model nhỏ 02/12/2026 (+07)

- Scope owner cập nhật: TabM, SAE, MLP và mixed case2, seed 41/42/43, tổng 12 ô DT. Notebook private 2×T4,
  data khóa 10.003 client, preflight 200 client tới R2 trước full R50.
- **12/12 PASS R50**. Collector nối sau reboot đã audit TabM s43 và mixed Case 2 s43. [CSV 10 metric](../../reports/10k-mobihet-dt-results.csv).
- [Payload theo exact ref](../../reports/10k-mobihet-dt-communication.csv) lấy bootstrap + uplink/downlink đủ 50 round. Trung bình ba seed
  là 329,86–332,05 kB/subclient. [FLOP DT](../research/single-10k-cost.md#mobihet-dt) đã audit đủ bốn kịch bản.
- [Release DT 10k](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/tag/checkpoints-10k-mobihet-dt-v1)
  đã publish 12/12 endpoint, 50 asset khớp SHA-256 và kích thước. Đã tải lại kiểm cặp checkpoint mẫu và ZIP kết quả/chi phí.
  Bản đối chiếu checkpoint chính thức ở mục thu hồi bên dưới.
- Job `experiment10k-dt-local-flop-resume-20261202` đã chốt bốn probe FLOP trên RTX 3050. Log, ledger, audit và receipt nằm dưới
  `runs/mobihet-dt-single-10k-20261202/`. State job ở `~/.codex/long-jobs/jobs/<job>/state.json`.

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

- 03/12 owner chốt bản chính thức theo checkpoint đủ hai rank ở round đích. **317/318 endpoint** đã xác minh, gồm 250 từ teammate.
  Tám ref BERT thay thế dùng lại Release sẵn có. V2X-HtFL s41 có metric đã audit. Bảy ref khác chờ output từ đúng phiên vì Kaggle trả 403.
  Owner sẽ bổ sung checkpoint BERT pFedES s43 `onphct/bert-10k-fl-pfedes-s43-resume1/1`.
  [Biên nhận endpoint](../../../experiment/runs/kaggle-checkpoint-recovery-dec03/remote-audit/10k-official-coverage-live-dec03.json) ·
  [Ref BERT thay thế](../../reports/10k-bert-official-checkpoint-overrides.csv).
- Mixed 54/54 đã chốt. Lượt mở chỗ dọn 24 shard, tổng 74,95 GB. Lượt chốt dọn thêm 13 file đã đối chiếu Release.
- Đã dọn DVC theo bảy pointer đã archive và đối chiếu trên Release. [Sổ backup](backup.md#github-release-và-dvc--02122026-07).
- Ba ô single-model tìm được cặp checkpoint R50 theo phiên thay thế trên Release. Còn thiếu CM để tái tính metric
  và bốn cấu hình DAGSNet chưa có receipt xác minh exact version. [Sổ backup](backup.md#github-release-và-dvc--02122026-07).

## Single-model 10k

- **244/252** cấu hình có metric chính thức. [Bảng baseline](../../reports/10k-single-model-results.md) · [CSV BERT](../../experiments/bert/results.csv).
- [Archive MobiHet L4](../../experiments/archive/mobihet-pre-dt/README.md) giữ 18 single và 9 mixed R50.
- [Chi phí](../research/single-10k-cost.md) giữ 90 probe FLOP và 263 run byte theo phạm vi đo.
- [Lịch sử bàn giao đến 29/11](../archive/continue-10k-20261129.md).
