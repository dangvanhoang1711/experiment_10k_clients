# Bàn giao VeReMi 10k — 10/12/2026: mọi run HOÀN TẤT (baseline + MobiHet DT + ablation G0/NB/NC 81/81)

Trạng thái chung 5k + 10k: **[bàn giao chung](../../../experiment/docs/operations/continue.md)**.
Lịch sử: [ablation đang chạy, 10/12 07:30](../../archive/docs/continue-10k-20261210-ablation-running.md) ·
[trước khi rút gọn, 05/12](../../archive/docs/continue-10k-20261205-before-cleanup.md) · [đến 29/11](../../archive/docs/continue-10k-20261129.md).

## 24/12/2026 — mất account Kaggle

Không có kernel nào cần chạy lại. 31 kernel 10k trong registry thuộc account đã mất đều đã có biên nhận/kết quả, hoặc là bản đã hủy có chủ ý.
Output gốc trên Kaggle của các account đó không còn, nên dùng bản Release và ORICO.
Dataset 10k cũ trên Kaggle trả 404. Bản upload lại 30/12: `trietbackup/veremi-nextgen-v4-scaled-10k-clients` (cùng byte, 4 sidecar khớp SHA trong contract). Builder đã mount owner này qua `DATASET_SOURCE` (30/12); `DATASET`/contract giữ danh tính cũ. Bản local: ORICO `/run/media/odixe/ORICO/mobihet-features-data/{v4-scaled,v4-scaled-10k}`, truy cập qua symlink trong `mobihet-features/data/` (phải mount ORICO). Chạy local/test đặt `V4_ROOT=/home/odixe/project/mobihet-features/data/v4-scaled-10k` vì `find_root` của repo này chỉ tự dò `/kaggle/input`. **Không sửa trường `dataset` trong `dataset_contract.json`**: nó nằm trong `CONTRACT_SHA256`, đổi là cache/checkpoint cũ bị từ chối.
Danh sách account và phần 5k: [bàn giao chung](../../../experiment/docs/operations/continue.md).

## Đã chốt

- Mixed **45/45** baseline R50, single-model **252/252** (BERT 42/42 chấm lại từ checkpoint R50 chính thức), MobiHet DT **27/27** R50.
  [Bảng theo kịch bản](../../results/README.md) · [Single-model](../../archive/results-legacy/10k-single-model-results.md) ·
  [Ref BERT chính thức](../../archive/results-legacy/10k-bert-official-checkpoint-overrides.csv) · [MobiHet](../../results/mobihet/results.csv).
- **Ablation MobiHet DT G0/NB/NC 81/81 PASS R50** (9 kịch bản × 3 arm × seed 41/42/43, owner 08/12). Số, chi phí và cách đọc: [ablation/README.md](../../ablation/README.md).
  Số push lên GitHub `54b5504` (10/12, trước backup theo yêu cầu owner).
- FLOP g1: **84/84** đơn model, **15/15** mixed, **9/9** MobiHet DT, **27/27** ablation; trace ở `compute/raw/`. Per-round full-client 10.003: [per-round-compute.csv](../../compute/results/per-round-compute.csv) · [compute/README.md](../../compute/README.md).
- Payload 270/270 lượt baseline + 27/27 MobiHet + 81/81 ablation seed. [Per-round comm](../../results/per-round-communication-summary.csv).
- Hồ sơ run **405** (324 baseline + 81 ablation), `results/<kịch bản>/runs/<method>-s<seed>/`, 5 file mỗi run, `rounds.jsonl` trong Git.
- Checkpoint: 333/333 ô chính thức VERIFIED; ablation trên Release `checkpoints-10k-mobihet-ablation-{g0,nb,nc}-v1` (96 phiên + 27 smoke R2, đủ state; manifest/index/zip như Release DT), biên nhận `runs/mobihet-dtabl-10k-20261208/release-receipts/` (+ `smoke/`),
  chỉ mục [checkpoint-inventory.csv](checkpoint-inventory.csv) + [releases.csv](releases.csv). [Sổ backup](backup.md).

## Ablation — code, ledger, dựng lại

`runs/mobihet-dtabl-10k-20261208/` (gitignored, máy local): `driver.py` (push/collect/audit `effective_hp(arm)`/backup/nối phiên),
`build_abl.py`, `collect_count.py`, `report.py`, `estimate_costs.py`, `finalize_index.py` (ghi inventory + releases.csv), `release_manifests.py` (manifest/index/zip lên Release), ledger `submissions.json`/`collection.json`, `driver.log`.
Pull đầy đủ nằm trên ORICO `experiment-data/experiment_10k_clients/dtabl-pulls/` (mọi `.pt` đã xóa sau khi Release xác minh SHA; còn metric, log, config).
Tiêu đề/header Release chuẩn hóa bằng `../experiment/scripts/release_relabel.py` (chung 5k + 10k; chạy lại sau mỗi lần đổi `releases.csv`).

- Dựng lại số: `report.py` → `scripts/build_run_dossiers.py` → `compute/src/build_per_round_costs.py --repo . --is-10k` → `estimate_costs.py`.
- Chạy driver (chỉ khi cần backup lại): `setsid nohup $PY runs/mobihet-dtabl-10k-20261208/driver.py loop >> .../driver.log 2>&1 &`
  (`PY=~/Tools/miniconda3/envs/nckh/bin/python`; `DTABL_DEFER_BACKUP=1` = pull/audit không upload). Driver tự thoát khi mọi ô PASS + có biên nhận.

## Việc còn lại

1. (Tùy) Kiểm tải về Release dagsnet NB s41/s42/s43 bằng SHA + `zipfile.testzip()` (file pull trước unmount bẩn 09/12; 276/278 `.pt` cùng đợt đã CRC OK).
2. Git: skill/AGENTS/lessons sửa trong phiên 08–10/12 đã commit cùng tài liệu cuối. Repo vẫn **private**; public cần quét credential toàn lịch sử (quyết định chờ owner).

## Mạng (10/12)

Pull/upload phụ thuộc đường mạng, không phải code: xem [lessons](lessons.md) mục 10/12. Kiểm nhanh `ping -c5 1.1.1.1` và tốc độ một stream GCS trước khi
đổ lỗi cho script. FPT `FPT Lang Box 2` cần WARP (GCS đi thẳng ~0,1 MiB/s); `FPT Lang 2` không cần WARP (GCS 12,8 MB/s, upload 3,9 MB/s một stream).

## Dọn kernel local — 05/12

`notebooks/` và `bert/notebooks/` (gitignored): bản build đã xong nằm ở `notebooks/_archive-20261205/`, `bert/notebooks/_archive-20261205/` (README liệt kê thư mục → exact kernel).
Kernel trên Kaggle **không bị xóa**; output của chúng vẫn là nguồn collect theo exact ref.
