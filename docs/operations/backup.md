# Git và DVC — VeReMi 10k

Checkpoint training trên DVC dùng một thư mục cho mỗi chuỗi run, giữ riêng từng
exact version và round. [Cấu trúc và cách kiểm](run-layout.md#checkpoint-trên-dvc).

## Checkpoint R50 mixed 10k — 28/11/2026, 13:05 +07 (đang chờ 5k)

- Owner 28/11: ưu tiên OneDrive cho 5k; 10k lên OneDrive khi còn chỗ, không đủ thì kéo về local (ORICO), không giữ bản local
  của ref đã lên OneDrive. Kích thước R50 trên Kaggle (`endpoint-sizes-20261128.json`, Range request): 28 endpoint liệt kê được,
  138 GB thô (case1 8,5–9,1 GB/run, case3 5,6–6,3, case2 0,3–1,4); 21 endpoint không liệt kê được (account chết/hold/không credential).
- `runs/mixed-10k/checkpoint-backup/backup_endpoints_20261128.py REF…`: chỉ ref R50 endpoint (không stage phiên cha), dùng lại
  `backup.py` (pull Kaggle → SHA receipt → zstd → `dvc add` repo tạm → `rclone copy` thẳng lên cloud → `dvc status -c` → pointer
  theo gốc chuỗi). OneDrive phải còn ref + 8 GiB (+ `RESERVE_GIB` cho baseline). Không đủ: `LOCAL_CHECKPOINTS` → kéo + kiểm SHA về
  `/run/media/odixe/ORICO/experiment-data/experiment_10k_clients/mixed-10k-checkpoints/<case>/<method>/seed-<s>/<owner>/<slug>/v<n>/`
  (trạng thái `LOCAL_COPY` trong `backup.json`).
- **15:00 owner: lưu nhiều checkpoint nhất có thể, gồm phiên trung gian.** Runner chỉ giữ checkpoint commit cuối mỗi phiên, nên "giữa chừng"
  = checkpoint cuối của từng phiên cha (28 phiên trong chuỗi endpoint; 10 phiên training ngoài chuỗi). `backup_lineages_20261128.py`
  (thay `backup_endpoints_…`): theo từng chuỗi, kéo mọi phiên có cặp shard đủ (smoke + training cuối), đo kích thước thật rồi lên OneDrive
  (pointer gốc chuỗi, kéo pointer cũ trước) hoặc dời về ORICO (`LOCAL_COPY`). Chuỗi endpoint trước theo `endpoint-order-20261128.txt`
  (MobiHet case2 → case3 → case1 → baseline case2 → case3 → case1), rồi các chuỗi còn lại. `run-lineages-20261128.sh` chờ `5k-backup-done`.
  MobiHet case1 đang train: chạy lại wrapper sau khi phiên nối PASS (bỏ qua phiên đã `BACKED_UP`/`LOCAL_COPY`).
- Đã lên DVC: `gialut/mix128-10k-case2-mobihet-s41-a3/1` (pointer `artifacts/mixed-10k-checkpoints/case2/mobihet/seed-41/…`, 69/69 object).
- `run-endpoints-20261128.sh` (nền, log `endpoints-20261128.log`) chờ `experiment/runs/ablation-mh/checkpoint-backup-20261125/5k-backup-done`
  rồi chạy theo `endpoint-order-20261128.txt` (MobiHet → case2 → case3 → case1), `RESERVE_GIB=34` cho MobiHet còn train.
  Case3 s41/s43 đã thêm vào danh sách. MobiHet case1 s41/s42/s43 (đang train): khi PASS, đo kích thước, thêm vào
  `endpoint-sizes`/`endpoint-order` trước khi chuỗi bắt đầu, hoặc chạy wrapper riêng sau.
- Xóa local (owner): cặp R29 V2X case3 s42 `emtrangtri` (6,3 GB; SHA = receipt, đã trên DVC) và stage dở 25/11 `dvc-stage-t2p74ou4`
  (R48 `.part` của `accanniez` đã chết; endpoint `dinhan20t` R50 đủ). Log `local-purge-20261128.log`. `.dvc/cache` (6 object) đều có trên remote.

## Snapshot 28/11/2026, 08:05 +07

- Git: `mixedcase` push `72d5795..a0b5edc` (MobiHet chính thức thay `mobihet_l4`, reports 46 endpoint mixed). Bundle
  `experiment_10k_clients.bundle` (266 MB, `git bundle verify` đạt) đã làm lại cạnh `dvc-storage`.
- DVC: 5 pointer trong Git đều có object trên remote `onedrive`; 3 manifest checkpoint (69, 69, 39 mục) thiếu 0 object.
  Kiểm bằng sự tồn tại file trong `files/md5/` vì `dvc status -c` quá 900 s trên mount OneDrive. Không có pointer mới.
- Chưa backup: checkpoint R50 của ~40 endpoint mixed mới (27–28/11) chỉ nằm trên Kaggle/local pulls. OneDrive còn 153 GB;
  owner cần chốt phạm vi trước khi đẩy.

## Xóa checkpoint MobiHet L4 có LA — 27/11/2026

- `methods/mobihet_l4_base.py` luôn cộng `la_shift = log π_k − log π_g` (logit adjustment). MobiHet chính thức ở `experiment` là L4 bỏ LA (owner chốt 24/11), nên run 10k này không phải MobiHet.
- Owner yêu cầu xóa. Đã gỡ pointer `artifacts/mixed-10k-checkpoints/case2/mobihet_l4/seed-43/catbaochau--mix128-10k-case2-mobihet-l4-s43-a3--v1.dvc`.
  Đã xóa 67 object (~0,8 GB) chỉ thuộc pointer này khỏi remote `onedrive` (vào thùng rác OneDrive) và khỏi `.dvc/cache`. 3 object dùng chung với run khác được giữ.
- Hậu tố `-aN` trong tên run 10k là số lần chạy, không phải ablation.
- Quét lại sau khi xóa: 5 pointer, 178 object, thiếu 0 trên remote.
- Số liệu `mobihet_l4` trong `reports/` và `runs/mixed-10k/case2/mobihet_l4/` (không có checkpoint) giữ làm tham khảo.

## Checkpoint mixed 10k — 25/11/2026, 10:12 +07

- Kiểm kê hoàn tất 80 exact version training. Liệt kê được output của 35 phiên.
  Có 17 phiên gặp lỗi xác thực hoặc timeout và 28 phiên thuộc 15 tài khoản hold.
  Phạm vi backup gồm cả checkpoint smoke đủ hai shard. [Bàn giao](continue.md#phục-hồi-tài-khoản--2511)
- Job `mixed10k-checkpoint-backup-20261125` đang chạy. Đã xác minh **5 checkpoint
  của 3 phiên** trên DVC OneDrive. Case3 V2X-HtFL seed 42 R29 khớp cả hai SHA-256
  và đã đồng bộ. Case2 FedTGP seed 41 và 42 đã đồng bộ smoke R2 và training R50.
  Ghi nhận 5 phiên gặp lỗi khi tải hoặc xác minh trước thời điểm chốt.
- Xem `runs/mixed-10k/checkpoint-backup/inventory.json` cho kết quả kiểm kê,
  `backup.json` cho exact version đã backup và lỗi theo phiên, `backup.log` cho tiến độ.
  Khi job kết thúc, dùng các file này để chốt số lượng và xác định phiên cần thử lại.
- Pointer của từng chuỗi xuất hiện dưới `artifacts/mixed-10k-checkpoints/` sau khi
  DVC xác nhận đồng bộ với OneDrive. Transfer ghi đối tượng DVC trực tiếp bằng
  rclone để tránh giữ toàn bộ checkpoint trong cache mount của ổ local.

## Snapshot 24/11/2026, 15:12 +07

- GitHub private `dangvanhoang1711/experiment_10k_clients`, nhánh `mixedcase`.
  Git bundle `experiment_10k_clients.bundle` nằm cạnh `dvc-storage` trên OneDrive.
- DVC delta [24/11](../../artifacts/mixed-10k-audit-delta-2026-11-24.zip.dvc) gồm 2.779 file,
  cập nhật bằng chứng cho 74 exact version cùng ledger, bảng kết quả và preflight đã lọc.
  Kích thước 2.083.827.018 byte, MD5 `9a987357ccaff0b105e438aadfd64a77`,
  SHA-256 `9e0b03edacd2ef5f7d735248e317c29b091c4332384dbe64419ed1bdbc94aef0`.
  Đã xác minh SHA-256 từng mục từ ZIP. Phạm vi năm baseline đạt 38/45 R50 và 15/15 probe FLOP.
- `dvc push` báo `1 file pushed` vào mount `onedrive`. Khi cần phục hồi từ máy khác,
  kiểm OneDrive đã upload đủ 2.083.827.018 byte.
- Khôi phục bằng `dvc pull artifacts/mixed-10k-audit-2026-11-23.zip.dvc artifacts/mixed-10k-audit-delta-2026-11-24.zip.dvc`.
  Giải nén bản 23/11 trước, chồng delta 24/11 sau. Tensor checkpoint giữ tại Kaggle.

## Mixed case audit — 23/11/2026

- GitHub private `dangvanhoang1711/experiment_10k_clients`, nhánh `mixedcase`.
- DVC remote `onedrive` ở `NCKH/veremi_build/experiment_10k_clients/dvc-storage` trên OneDrive.
  [DVC pointer](../../artifacts/mixed-10k-audit-2026-11-23.zip.dvc).
- ZIP SHA-256 `81bd761d2421a942efce756be30899035bf691c32eb380b2ce69d9c925b0429b`.
  1.134 file gồm manifest, receipt, history, CM, trace FLOP, bảng kết quả và log lỗi theo exact version.
  Phạm vi gồm 14 endpoint R50, 7 biên dưới R50 và 16 lượt đếm FLOP.
  Tensor checkpoint giữ tại output Kaggle. Dữ liệu gốc giữ tại dataset đã khóa.
- `dvc push artifacts/mixed-10k-audit-2026-11-23.zip.dvc` tải một object. `dvc status -c` báo đồng bộ với `onedrive`.
  Khôi phục bằng `dvc pull artifacts/mixed-10k-audit-2026-11-23.zip.dvc`. ZIP có manifest SHA-256 từng file.

## 25/11 — Audited 10k single-model artifact supplement

[Six model archives and per-run checksums](../../reports/10k-final-artifacts/README.md) for private GitHub `main`. All 241 configs and histories, 217 R50 and 14 CANPerFL R10 confusion matrices. The remaining ten matrices are inaccessible on Kaggle (HTTP 403). No checkpoints or mixed-model results in this supplement.

## 24/11 — 10k single-model FL snapshot

Private GitHub `main` snapshot includes checkpoint handling fixes, collection
code, the report with 241 verified finals (223 R50 and 18 CANPerFL R10),
and `reports/10k-result-artifacts.zip`. The archive holds locally collected
round histories, available configs and R50 confusion matrices. Eleven
configurations remain unverified. GPU checkpoints remain outside Git.

## 22/11 — experiment_10k_clients code/results push

Scope: repository/local rename, 315-run plan including centralized seeds 41/42/43,
10k launch/ETA/result-collection tooling, APFed compact state snapshot, and verified
single-model result report available at backup time. Destination: private origin/main.
Unit test, Python compile, secret scan and staged diff checks pass. No credentials,
datasets, checkpoints, generated notebooks or ignored run artifacts included.

## 21/11 — 303-run preparation push

Scope: contract-based mixed audit for all cases, six-model central builder, 303-run
plan and dependency check. Destination remains private origin/main. Plan unittest and
diff checks passed. No credentials, datasets, checkpoints or generated notebooks staged.
GPU pilot and production readiness remain pending; this push is source preparation only.

## 21/11 — dataset10003 configuration

Prepared same private-main Git destination; dataset contract, loader/cache/resume guards,
active builders and new mixed assignment CSVs. No data/checkpoints/credentials/notebooks staged.
Checks:66 BERT tests passed;17 root tests passed/1 CUDA skip; final dataset regression5 passed;
five mixed-method state/CM resume and homogeneous parity checks passed. Compilation/diff checks pass.
Remote sidecar/client table plus two-shard audit scope recorded in knowledge/dataset-10k.md.
No training, DVC upload or cleanup. Historical documentation still contains old unavailable artifact links.

## 21/11 — BERT import update

Git destination remains private `dangvanhoang1711/experiment_10k_clients`, branch `main`.
Code/docs commit `8d297e1bbbc4503ebcd991ea7aa0363e7734ddf2` pushed successfully;
remote `refs/heads/main` matched exactly. Old-main BERT FL suite plus alignment fixes;
CNN-LSTM executable code removed. CPU checks: 75 BERT + 9 centralized passed,
3 environment-dependent skips; notebook follow-up 9 passed. Staged credential scan PASS (125 files).
No checkpoints, data, generated notebooks, credentials or old BERT DVC remotes/manifests included.
No cleanup or DVC/cloud upload requested. Whole-tree doc link check retains historical missing
artifact/archive/PDF targets; current audit navigation resolves.

## Initial private repository — 21/11/2026

- GitHub: `https://github.com/dangvanhoang1711/experiment_10k_clients`;
  visibility `private`; default branch `main`.
- Clean source/docs snapshot: 328 files; initial commit
  `8e1f131fcdc058338c70962453eaa5e5b3811180` verified against remote.
- Excluded from snapshot: prior `artifacts/`, checkpoints, run outputs, generated notebooks,
  local paper PDFs, credentials, `tmp/` and `output/`.
- Checks: forbidden-artifact scan PASS; credential-pattern scan PASS; `compileall` PASS;
  staged diff check PASS. Link scan still reports pre-existing broken links in archived handoff
  and links to local copyrighted PDFs; no new 10.000-client link is broken.
- DVC not configured. No 10.000-client dataset or experiment artifact exists yet.
