# Git và DVC — VeReMi 10k

## Dọn OneDrive — 30/12/2026

OneDrive không còn dữ liệu của repo này. File cuối, Git bundle `experiment_10k_clients.bundle`, đã xóa sau khi kiểm mọi head (`0f90eed` (main), `05b29d5` (mixedcase)) đều nằm trong nhánh trên GitHub.
Nguồn khôi phục: Git trên GitHub, checkpoint/kết quả trên GitHub Release. Các mục nhắc bundle/OneDrive bên dưới là lịch sử.

## Ngừng dùng DVC — 24/12/2026

Đã gỡ 7 pointer `.dvc` và cấu hình DVC khỏi Git. Dữ liệu nằm ở Release `checkpoints-10k-mixed-v1`, chỉ mục `10k-dvc-full-checkpoint-index-20261202.json`.
Pointer cũ còn ở commit `e588212`.
Các mục nhắc DVC bên dưới là lịch sử, lệnh `dvc pull` không còn dùng được.

Checkpoint training trên DVC dùng một thư mục cho mỗi chuỗi run, giữ riêng từng
exact version và round. [Cấu trúc và cách kiểm](run-layout.md#checkpoint-trên-dvc).

## Ablation MobiHet G0/NB/NC — 10/12/2026 (+07)

- Release `checkpoints-10k-mobihet-ablation-{g0,nb,nc}-v1` (~551 GiB): state đủ **96 phiên** (81 R50 + 15 phiên cha `NEEDS_CONTINUATION`),
  snapshot 5 round của model nhỏ, `models.tar`, `config.json`, `rounds.jsonl`, cùng state smoke R1/R2 của 18 phiên mixed đầu (`<ô>-r002-smoke-*`).
  `release-states.py` (repo experiment) chia part 1.900 MiB, kiểm digest SHA-256 qua API rồi mới ghi biên nhận; `.pt` local bị xóa sau đó.
- Biên nhận: `runs/mobihet-dtabl-10k-20261208/release-receipts/` (+ `smoke/`). Cùng nội dung có trên Release, theo khuôn Release DT:
  `<name>-manifest.json` từng phiên, `10k-mobihet-ablation-<arm>-index.json`, `10k-mobihet-ablation-<arm>-results-cost.zip`.
- Chỉ mục: 81 dòng FINAL trong [checkpoint-inventory.csv](checkpoint-inventory.csv), mọi asset trong [releases.csv](releases.csv)
  (`runs/mobihet-dtabl-10k-20261208/finalize_index.py`). Tiêu đề/header chuẩn bằng `../experiment/scripts/release_relabel.py` (dùng chung 5k + 10k).
- Phục hồi: tải các part theo thứ tự trong manifest, ghép, so SHA-256 từng part và cả file.

## Danh sách checkpoint chính thức — 06/12/2026 13:30 (+07)

[checkpoint-inventory.csv](checkpoint-inventory.csv), sinh bằng `python scripts/checkpoint_inventory.py` trong repo experiment
(cùng quy tắc `VERIFIED`: mọi phần còn trên Release đúng kích thước + SHA-256, hoặc asset bằng chứng audit 03/12 còn sống).

- **10k: 329/333 VERIFIED**; 4 ô DT bổ sung còn train (BERT s41/s43, mixed1 s41/s43). BERT dùng ref
  chính thức thay thế ([overrides](../../archive/results-legacy/10k-bert-official-checkpoint-overrides.csv)).

- **Checkpoint trung gian:** [checkpoint-intermediate.csv](checkpoint-intermediate.csv) — **22/23 VERIFIED**; 1 mất:
  mixed1 s42 R43 `khunglongtrex/teasel-causeway/1` (account bị khóa trước khi pull; chuỗi đã thay bằng yarrow-causey → causey-moorland1).
  Driver `remaining-dec05.py` tự backup state cuối phiên (`NEEDS_CONTINUATION`) lên `checkpoints-10k-mobihet-dt-v1` trước khi nối.

## GitHub Release và DVC — 02/12/2026 (+07)

- Đã xác minh GitHub Release Mixed có 54/54 cặp R50, CSV 54 hàng và ZIP nguyên vẹn. Chỉ mục mixed-10k-checkpoint-index-replay20261130.json.
  Lượt dọn cuối gỡ 13 file, giải phóng 17,34 GB trên ổ máy và 17,54 GB trên ORICO theo số đo trước/sau.
- Đã xác minh archive đủ bảy pointer DVC trên Release mixed, gồm hai ZIP audit và năm thư mục checkpoint.
  Đối chiếu SHA-256 và size từng phần, MD5 từng object DVC trong archive. Sau đó đã gỡ 305 object đúng danh sách
  khỏi OneDrive DVC và 16 file local/cache/ORICO. Kiểm lại OneDrive không còn các object này.
  Giữ pointer để đối chiếu lúc phục hồi. Danh mục dvc-full-checkpoint-index-20261202.json và
  dvc-directory-objects-20261202.json trên Release. Receipt ở runs/github-release-10k/cleanup-verified-20261202.json.
  [Mixed Release](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/tag/checkpoints-10k-mixed-v1).
- Đã dọn 24 shard replay từ 12 phiên, tổng 74.949.948.408 byte. Kiểm lại đường dẫn local đã mất và SHA-256/kích thước từng phần trên Release.
  Receipt ở runs/github-release-10k/cleanup-verified-replay-local-20261202.json.
- MobiHet Case1 s42 gialut R49 đã xác minh hai rank và sáu phần trên Release. Lượt push song song 7,93 GB
  mất 1.546,1 giây, trung bình 41,0 Mbit/s tính cả staging và xác minh. Manifest mixed-case1-mobihet-s42-a3-gialut-r049-manifest.json.
- Tìm được ba checkpoint single-model R50 theo ref thay thế. BERT PerFed-SKD s41, CNN-BiGRU NILM s42 và pFedES s43
  có đủ lịch sử R1–R50, mười metric theo view và hai rank khớp SHA-256 với Release. Kaggle trả 403 khi lấy CM.
  Audit bổ sung single-10k-missing-r50-release-audit-20261202.json lưu kết quả và manifest theo ref.
  [Single-model Release](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/tag/results-10k-single-v1).

## GitHub Releases — 30/11/2026 (+07)

- Owner yêu cầu tải dần artifact run chính thức. Ba release private gắn tag tại commit `bbea1ee`.
  [Single-model baseline 245](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/tag/results-10k-single-v1) có cấu hình,
  lịch sử và 235 CM. [Mixed 10k](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/tag/checkpoints-10k-mixed-v1) có ZIP
  54 endpoint R50, 54 CM và bảng FLOP/byte. [MobiHet single-model](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/tag/checkpoints-10k-mobihet-v1)
  có ZIP và CSV audit đủ 18 endpoint, cùng bảng byte 263 run. GitHub khớp SHA-256 của ZIP và CSV.
- Job `official-10k-github-releases-20261130` hoàn tất 43/43 checkpoint từ bản local (28 mixed, 15 MobiHet).
  Job `official-10k-github-mixed-supplement-20261130` hoàn tất 5/6 checkpoint (4 OneDrive và 1 Kaggle) rồi thoát mã 1 vì còn phiên `retired-account-redacted`.
  Từng asset đối chiếu SHA-256 và size từ GitHub trước khi công bố manifest theo run. Logs và receipt tại `runs/github-release-10k/`.
  Với file chia phần, ghép theo thứ tự trong manifest, so SHA-256, rồi giải nén file `.zst` nếu có.
- 05:03 (+07), đối chiếu SHA-256 và kích thước của 169 asset, xác nhận 33/54 cặp checkpoint mixed.
  Snapshot `runs/github-release-10k/verified-mixed-release-20261130-0503.json`.
- 05:57 (+07), `official-10k-dagsnet-mobihet-release-20261130` hoàn tất đủ ba DAGSNet. Mỗi seed có hai rank, mỗi rank chia năm phần.
  Đã đối chiếu SHA-256 và kích thước 194 asset từ GitHub, gồm đủ 18/18 checkpoint MobiHet và hai file kết quả.
  Snapshot `runs/github-release-10k/verified-mobihet-release-20261130-0557.json`. Log `runs/github-release-10k/dagsnet-mobihet.log`.
- Mixed FedProto Case2 seed 43 `retired-account-redacted/mix128-10k-case2-fedproto-s43-a3/1` cần khôi phục quyền đọc Kaggle.
  OAuth trả HTTP 401, KGAT đúng owner nhưng inactive. Có metric R50 và receipt nhưng thiếu cả hai shard.
- BERT có manifest 30/42. TabM, SAE và MLP có manifest 42/42 mỗi model. DAGSNet baseline chưa có tag checkpoint riêng.
- Draft CNN-BiGRU vẫn thiếu phần cuối rank 1 APFed s42 (`hoangdangnhi`). APFed s43 hiện đã thấy phần cuối rank 1 trên GitHub.
  Draft có bốn phần mang nhãn NILM s42 R50, chưa có manifest gắn với exact Kaggle ref hoặc lịch sử R1–R50 để đưa vào bảng chính.

### Dọn bản local đã lên Release — 30/11 09:17 (+07)

- Job `official-10k-release-cleanup-20261130` thành công. Đã gỡ 43 cặp checkpoint (15 MobiHet, 28 mixed) và 3 ZIP đã upload.
  Đối chiếu receipt của 89 file, đã gỡ khỏi local và vẫn khớp SHA-256 trên release. Dọn 19,87 GB trên ổ máy và 152,24 GB trên ORICO.
  Giữ report, receipt, checkpoint trung gian chưa upload và OneDrive. [Khôi phục theo manifest](#github-releases--30112026-07).
- Receipt `runs/github-release-10k/cleanup-20261130.json` chứa đường dẫn, size và SHA-256 từng file đã gỡ.

### Kiểm DVC và GitHub Release — 30/11 (+07)

- OneDrive có đủ object cho 7 pointer hiện tại: 2 ZIP audit và 5 cây checkpoint.
  Kiểm MD5 của 5 manifest thư mục và sự hiện diện của toàn bộ object được tham chiếu.
- Bốn cặp R50 trên DVC khớp SHA-256 với Release: FedTGP Case2 s41/s42, MobiHet Case2 s41 và MobiHet Case1 s43.
  Ba pointer Case2 còn giữ cặp smoke R2. Pointer MobiHet Case1 s43 còn giữ 49 CM giữa round.
- V2X-HtFL Case3 s42 R29 (owner `emtrangtri`) và hai ZIP audit ngày 23–24/11 chưa có
  bản đầy đủ trên GitHub Release. Chưa có pointer nào đủ điều kiện gỡ.
- Đã kéo và kiểm đủ hai shard V2X-HtFL Case1 s43 R41 của `sunny0703/mix128-10k-case1-v2x-htfl-s43-a4-recover1125/1`
  về ORICO. Tổng hai shard 9.125.860.962 byte. Hash, config, lineage và lịch sử R1–R41 đã kiểm.
  Receipt `runs/mixed-10k/checkpoint-backup/intermediate-r41-recovery-20261130.json` và entry `LOCAL_COPY` trong `backup.json`.
- R29 V2X-HtFL Case3 s42. Lượt đầu hết timeout 3.600 giây. Lượt tải theo đoạn `mixed10k-dvc-r29-range-20261130`
  dừng lúc 11:34 do OneDrive trả `activityLimitReached` và lỗi đọc object. ORICO giữ hai prefix tải dở,
  rank 0 ở byte 1.651.507.200 và rank 1 ở byte 2.108.686.336. Chưa có receipt audit local. Giữ pointer DVC.
  Hai object gốc vẫn hiện đúng size. Thử đọc đoạn kế tiếp qua mount OneDrive cũng hết timeout.
  Log `runs/mixed-10k/checkpoint-backup/intermediate-r29-range.log`.

- 01/12, GitHub Release đã nhận và xác minh ba cặp smoke R2 còn thiếu từ DVC.
  Cặp training R29 đã tải xong và xác minh trên Release bởi job `mixed10k-dvc-missing-release-dec01`.
  Cả bốn manifest và các phần đều khớp SHA-256 và kích thước. Các pointer vẫn giữ file audit riêng chưa có bản thay thế đầy đủ. Log `runs/github-release-10k/dvc-missing-dec01.log`.

### Backup toàn bộ DVC lên GitHub Release — 02/12

- Đủ **7/7 pointer hiện tại** trên GitHub Release, gồm 5 cây checkpoint và 2 ZIP audit.
  Kiểm MD5 của 308 object theo manifest DVC và SHA-256 từng phần của 18.967.736.320 byte.
  [Danh mục khôi phục](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/download/checkpoints-10k-mixed-v1/dvc-full-checkpoint-index-20261202.json).
- Job `mixed10k-dvc-release-dec02-verify` in `DVC_FULL_RELEASE_VERIFIED`.
  Log `runs/github-release-10k/{dvc-full-dec02,dvc-verify-dec02}.log`.
- Bản `.dir` gốc của cả 5 cây cũng đã backup và kiểm hash, dùng để dựng lại kho DVC nếu cần.
  [Object thư mục DVC](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/download/checkpoints-10k-mixed-v1/dvc-directory-objects-20261202.json).
- Owner yêu cầu dọn local và OneDrive sau khi mọi backup trong đợt này đã xác minh.
  Job `mixed10k-reclaim-after-verify-dec02` chờ đủ 54 checkpoint mixed và 7 gói DVC.
  Dọn từng file khớp manifest, kèm kho object DVC đã đối chiếu lịch sử Git. Nhật ký `runs/github-release-10k/reclaim-after-verify-dec02.log`.
- Cả 6 pFedES nối phiên đã audit R50. Hai cặp mới đã xác minh trên Release.
  [Biên bản audit](https://github.com/dangvanhoang1711/experiment_10k_clients/releases/download/checkpoints-10k-mixed-v1/mixed-10k-pfedes-continuations-audit-20261202.json).
  Backup checkpoint replay tiếp tục, log `runs/mixed-10k/checkpoint-replay-20261130/collect-release-dec02.log`.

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
  (R48 `.part` của `retired-account-redacted` đã chết; endpoint `dinhan20t` R50 đủ). Log `local-purge-20261128.log`. `.dvc/cache` (6 object) đều có trên remote.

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
- (25/11, đã kết thúc) Job `mixed10k-checkpoint-backup-20261125`. Đã xác minh **5 checkpoint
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

[Six model archives and per-run checksums](../../artifacts/10k-results/10k-final-artifacts/README.md) for private GitHub `main`. All 241 configs and histories, 217 R50 and 14 CANPerFL R10 confusion matrices. The remaining ten matrices are inaccessible on Kaggle (HTTP 403). No checkpoints or mixed-model results in this supplement.

## 24/11 — 10k single-model FL snapshot

Private GitHub `main` snapshot includes checkpoint handling fixes, collection
code, the report with 241 verified finals (223 R50 and 18 CANPerFL R10),
and `results/artifacts/10k-result-artifacts.zip`. The archive holds locally collected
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

## Checkpoint MobiHet single-model 10k — 29/11/2026

Owner: kéo về máy nhiều checkpoint nhất có thể, chỉ của run chính thức (MobiHet bỏ LA); bỏ checkpoint MobiHet có LA.
Script `scripts/backup_mobihet_single_10k.py` (chỉ đọc Kaggle): mỗi phiên COMPLETE của ledger `runs/mobihet-single-10k/`,
phiên cuối R50 trước, rồi phiên trung gian nếu còn chỗ. Đích ORICO `experiment-data/experiment_10k_clients/single-10k-mobihet-checkpoints/<backbone>/seed-<s>/<owner>/<slug>/v<n>/`,
tràn sang `runs/mobihet-single-10k/checkpoints/`. `receipt.json` ghi SHA-256 từng file; `state.pt` load `weights_only=True`, round khớp `rounds.jsonl`.
Kiểm 29/11: không còn checkpoint L4 có LA của 10k trên ORICO, local hay DVC (pointer gỡ 27/11).
