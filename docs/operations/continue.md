# Bàn giao VeReMi 10k — 29/11/2026 (+07)

## Mixed 10k hoàn tất — 29/11 07:20 (+07)

- **54/54 R50 + 18/18 FLOP mixed đã audit**, `reports/` sync (54 dòng kết quả, 18 dòng compute, byte MobiHet mỗi case = trung bình 3 seed).
- MobiHet Case1 s41 `sunny070306/mix128-10k-case1-mobihet-s41-a3-h2/1` và s42 `gialut/mix128-10k-case1-mobihet-s42-a3-h2/1` PASS R50.
- FLOP MobiHet Case3 s42 `ohkazu/mix128-10k-case3-mobihet-s42-a3-flops/1` PASS. Hai lượt trước (`levanloc1806`, `datle211206`)
  ERROR tất định: BERT AMP skip 100/2509 = 3,99% ở R2 panel 200. **Owner 28/11:** count-mode miễn riêng tiêu chí skip-fraction
  (finite + applied steps vẫn kiểm): `TOTAL_COMPUTE_COUNT=1` do `scripts/compute/total_compute.py count` đặt, `scripts/run_mixed_fl.py`
  in `COUNT_MODE_SKIP_GATE_EXEMPT` (chỉ R2, BERT 0,0399). mm_flops/other_ops bootstrap, R1, R2 train/other trùng từng phase với
  lượt `datle211206`; lượt mới chỉ thêm `r2.eval`. Training không đổi (cờ chỉ bật trong count mode).
- 28/11 22:05 và 29/11 07:08 máy reboot; mạng VNPT chặn TLS đêm 28/11 ([bài học](lessons.md)). Loop MobiHet không cần chạy lại (12/12).
- Backup lineage chạy lại 07:14 (`checkpoint-backup/run-lineages-20261128.sh`, python pid 4394, log `endpoints-20261128.log`).
- Việc kế: FLOP + byte cho single-model đã có kết quả (owner 28/11). Thay đổi 28–29/11 chưa commit.

## MobiHet chính thức — 28/11

- `mobihet_l4` của repo này luôn bật LA (`la_shift = log π_k − log π_g`), không phải MobiHet. Theo owner, đã xóa toàn bộ
  mục của 12 exact version L4: 5 dòng R50 và 3 dòng FLOP trong `reports/`, confusion npz, `runs/mixed-10k/case*/mobihet_l4`,
  notebook, ledger `submissions.json`/`collection.json`, `run-layout-20261125.json`. Giữ lịch sử Git và kernel Kaggle.
  [Log xóa](../../runs/mixed-10k/purge-mobihet-l4-20261128.log). Checkpoint DVC duy nhất đã xóa 27/11 ([backup](backup.md)).
- Code: `methods/mobihet_budget.py` lấy bản `experiment` (thêm `la_mode`); `MOBIHET_HP = [*L4_HP, "la_mode=off"]`;
  method key `mobihet` (không còn `mobihet_l4`). Audit kiểm đủ `MOBIHET_HP` và `la_mode == "off"`.
  `tests/test_mobihet_official.py` khóa trùng byte/HP với `experiment`. Assignment giống baseline từng case.
- Owner chốt: push sau khi queue 5k (`../experiment/runs/ablation-mh/rerun-pending.txt` + `rerun-continue.txt`) cạn.
  Gate: test local + smoke 2 round trong notebook. Cần 9 training (Case1 ~10–11 h, Case3 ~8 h, Case2 ~1 h) + 3 probe FLOP s42.
- Loop duy nhất (giữ `worker.lock`): `runs/mixed-10k/mobihet-20261128/loop.sh`, log `loop.log`, chạy nền trong phiên Claude.
  Mỗi 20 phút: collect 13 owner → `auto_continue.py` (baseline) → nếu queue 5k rỗng, `kaggle_mixed_10k.py run --method mobihet --once`.
  Worker chỉ nối phiên khi COMPLETE đã thấy ≥ 15 phút (`continue-seen.json`). Collect-loop 27/11 đã dừng, thay bằng loop này.
- Baseline: Case1 V2X-HtFL s42 (`sunny070306/…-h4/1`) và Case3 V2X-HtFL s42 (`tuntrnhvminh/…-h3/1`) đã PASS R50.
  Còn 3 run từ R0 đang chạy: `nlphk252` FedTGP c1 s43, `ohkazu` V2X-HtFL c1 s41, `sunny0703` V2X-HtFL c1 s43.

## Phạm vi và kiểm repo — 28/11 08:00

**Owner 28/11:** bỏ centralized 10k. Làm xong FLOP + byte của mixed case trước, sau đó FLOP + byte cho các run single-model đã có
kết quả; ô single-model còn thiếu bổ sung sau.

- **Backup checkpoint (28/11 18:50):** owner: giữ nhiều checkpoint nhất có thể (cả phiên trung gian). `run-lineages-20261128.sh` →
  `runs/mixed-10k/checkpoint-backup/backup_lineages_20261128.py` (pid 189692, log `endpoints-20261128.log`, trạng thái `backup.json`):
  OneDrive đầy nên kéo về ORICO `experiment-data/experiment_10k_clients/mixed-10k-checkpoints/<case>/<method>/seed-<s>/<owner>/<slug>/v<n>`
  (SHA = receipt, zstd). 18:50: 22 `LOCAL_COPY`, 4 `BACKED_UP` (DVC), 4 lỗi xác thực (account chết/hold), 3 không có cặp shard.
  MobiHet case1 h2 đang train: chạy lại wrapper khi PASS. ORICO còn 51 GB: chuỗi `NO_SPACE` chạy lại sau khi có chỗ.
  `auto_continue.py` (recovery) đã sửa để không nối lại run đã có phiên nối kiểu `parent` ([bài học](lessons.md)).
- **Mixed (54 run):** 52/54 R50 đã audit (MobiHet case1 s43 `fuocs2k6/…-case1-mobihet-s43-a3-h2/1` PASS 19:xx; MobiHet case3 đủ 3 seed: s41 `lcsinh`, s42 `sunny070306`, s43 `levanloc1806` PASS 12:06–13:1x; byte case3 = trung bình 3 seed; còn MobiHet case1 s41/s42/s43 và FLOP case3); 5 baseline đủ 45/45 (`ohkazu/…-case1-v2x-htfl-s41-a4-h2/1` và `sunny0703/…-case1-v2x-htfl-s43-a4-h2/1` PASS 28/11, reports đã sync). Còn chạy (không lỗi, Case1 ~10–11 h, Case3 ~8 h): MobiHet Case1 s41/s42/s43
  (`sunny070306`, `gialut`, `fuocs2k6`), Case3 s41/s42/s43 (`lcsinh`, `sunny070306`, `levanloc1806`), push 03:52–04:41. Case1 sát giới hạn phiên nên có thể cần nối ngắn
  (loop tự nối cùng owner sau ≥ 15 phút).
- **FLOP mixed (seed 42, 18 ô):** 17/18. Còn MobiHet Case3: probe lần 1 `levanloc1806/…-case3-mobihet-s42-a3-flops/1` fail health
  gate (BERT AMP skip 3,99% ở round 1, eager count); owner chọn chạy lại y nguyên `datle211206/mix128-10k-case3-mobihet-s42-a3-flops/1`.
- **Byte mixed:** 5 baseline = ngân sách tính (15/15 ô case × method, theo backbone). MobiHet đo mỗi round trên mọi xe: từng seed ở
  cột `comm_*` của `reports/mixed-10k-results.csv`; `reports/mixed-10k-communication.csv` có một dòng `mobihet,all` mỗi case
  (trung bình seed đã audit, `total_B_R50` gồm bootstrap). Hiện Case2 (3 seed); Case1/Case3 khi run xong.
- `reports/` đồng bộ bằng `python scripts/sync_mixed_10k_reports.py --write` sau mỗi lượt PASS: copy results/compute PASS,
  confusion R50 + `sources.csv`, dòng byte MobiHet; dừng nếu file đã công bố lệch run. 28/11: 46 endpoint, 46 npz, compute 17 dòng.
- **Single-model (để sau):** `reports/10k-single-model-results.md` (snapshot 22/11) có 129/252 ô: DAGSNet 17/42, BERT 10/42,
  CNN-BiGRU 16/42, MLP 28/42, TabM 29/42, SAE 29/42. Chưa có FLOP/byte riêng cho 10k. 53 ref còn mở thuộc 27 owner không còn credential.

## Đợt phục hồi — 27/11 18:00 +07 (cũ)

Mục tiêu đợt hiện tại trên `mixedcase` là hoàn tất FedProto, FedTGP, TinyProto, V2X-HtFL và pFedES
qua ba case, seed 41/42/43. Tạm dừng MobiHet L4. Hồ sơ dùng cùng cấu trúc cho năm phương pháp trong
[Case1](../research/mixed-10k/case1/README.md), [Case2](../research/mixed-10k/case2/README.md) và [Case3](../research/mixed-10k/case3/README.md).


Owner cấp 20 account mới (token KGAT, `~/.kaggle/accounts/<user>.mcp-token`) và yêu cầu push chéo, không đợi quota reset.
Đã push 5 endpoint còn thiếu, mỗi account một kernel:

| Endpoint | Exact version mới | Nguồn |
|---|---|---|
| Case1 FedTGP s43 | `nlphk252/mix128-10k-case1-fedtgp-s43-a3-recover1125/1` | bản 25/11 từ R0, 11.5 h |
| Case1 V2X-HtFL s41 | `ohkazu/mix128-10k-case1-v2x-htfl-s41-a4-recover1125/1` | bản 25/11 từ R0, 11.5 h |
| Case1 V2X-HtFL s43 | `sunny0703/mix128-10k-case1-v2x-htfl-s43-a4-recover1125/1` | bản 25/11 từ R0, 11.5 h |
| Case1 V2X-HtFL s42 | `sunny070306/mix128-10k-case1-v2x-htfl-s42-a4-h3/1` | nối chéo từ R46 (`trietbackup/…-move1219-h2/1`, pull lại 27/11 thành công), 2,1 h |
| Case3 V2X-HtFL s42 | `tuntrnhvminh/mix128-10k-case3-v2x-htfl-s42-a4-h3/1` | nối chéo từ R29 (`emtrangtri/…-move1215-h2/1`), 5,3 h |

Hai phiên nối tải checkpoint cha qua URL ký theo exact version, nhúng trong notebook. Nếu kernel nằm QUEUED đến khi URL hết hạn,
bước restore sẽ lỗi, khi đó build lại bằng `runs/mixed-10k/recovery-20261127/cross.py <parent exact ref> <owner>`.
Ba run từ R0 có thể cần phiên nối, dùng cùng script với exact ref vừa audit làm parent.
Script: `runs/mixed-10k/recovery-20261127/{push,cross}.py`. Ledger `submissions.json` đã ghi cả 5 job, kèm `supersedes`.
Collector `recovery-20261127/collect-loop.sh` chạy `--collect-only` mỗi 20 phút (pid trong `collect-loop.pid`, log `collect-loop.log`).
Từ 18:44, collect-loop gọi `recovery-20261127/auto_continue.py`. Run nào `NEEDS_CONTINUATION` và COMPLETE đủ 15 phút thì được
nối bằng `cross.py` trên cùng owner. Nếu owner chưa có slot, lượt sau thử lại.
Token của 20 account mới chỉ dùng trong repo này và repo experiment: `~/.kaggle/accounts-veremi/`. 6 account không có GPU đã bị xóa.
Kaggle MCP: skill `kaggle-mcp`.

## Phục hồi tài khoản — 25/11

Chốt lúc 10:12 +07. Nhánh `mixedcase` ở commit `72d5795`. Tài liệu, thay đổi
đường dẫn collector và pointer DVC mới còn local. Job backup tiếp tục chạy nền.

Đã audit **40/45 R50** và **15/15 probe FLOP** theo ledger đầu ngày. Case3 V2X-HtFL
seed 41 và 43 đã PASS. Loại 15 tài khoản mất quyền khỏi polling và dispatch bằng
`runs/mixed-10k/held-owners-20261124.json`. Endpoint đã pull và audit vẫn dùng được.

Danh sách hold gồm `abbafan`, `aligatorr`, `anhtruong1909`, `chiencosieuhang`,
`gaming3`, `goilaaiudi`, `hoangdang20t`, `keocaosu`, `lelovo`, `nguyetquedo`,
`noopthinh`, `novahihi`, `odixeuit`, `soundcore50i` và `truantfu`.

| Endpoint còn thiếu | Biên và bản chuẩn bị |
|---|---|
| Case1 FedTGP seed 43 | `gaming3` có audit R27, lần tải shard trước trả 403. Phiên nối `lelovo` chưa audit. Ưu tiên R27 nếu phục hồi được đủ hai shard. Bản dự phòng a3 từ R0 đã build. |
| Case1 V2X-HtFL seed 41 và 43 | `novahihi` và `keocaosu` chưa có checkpoint full-data đã audit. Đã build hai bản a4 từ R0, CNN loss scale 1024. |
| Case1 V2X-HtFL seed 42 | Phiên đã chuyển sang `trietbackup/mix128-10k-case1-v2x-htfl-s42-a4-move1219-h2/1` báo COMPLETE. Hai lượt pull gặp timeout ở API xác thực Kaggle. Ưu tiên pull lại phiên này. Đã build bản dự phòng nối R2 cùng owner `nocknnock`. |
| Case3 V2X-HtFL seed 42 | Audit đến R29 ở `emtrangtri/mix128-10k-case3-v2x-htfl-s42-a4-move1215-h2/1`. Đã đọc thử hai shard và chuẩn bị phiên nối cùng owner, budget 5,3 giờ. |

Năm bản chuẩn bị và hash notebook nằm trong `runs/mixed-10k/recovery-drafts-20261125.json`.
Ba bản từ R0 có placeholder owner. Chọn account còn quyền khi có đợt push, kiểm quota,
slot và quyền đọc input tại thời điểm đó. Khi đổi owner phiên nối, chuẩn bị input
checkpoint theo exact version với đủ SHA-256. Chưa gửi kernel.

Hai shard R29 đã tải về thư mục Case3, khớp SHA-256 với receipt và đồng bộ DVC.
Job `mixed10k-checkpoint-backup-20261125` tiếp tục theo danh sách đã kiểm kê.
Khi mở lại phiên, đọc `backup.json` và trạng thái job trước khi retry lỗi.
Handoff cho đợt training kế tiếp là thử pull lại bản COMPLETE của Case1 seed 42,
rồi chọn biên tương thích còn đọc được cho các endpoint thiếu. [Sổ backup](backup.md)

Đã chuyển 93 exact version theo [cấu trúc kịch bản và checkpoint](run-layout.md).
SHA-256 của 4.152 file khớp trước và sau khi chuyển. Đường dẫn `pulls/` là liên kết tương thích.
Danh mục exact version sau khi chuyển nằm trong `runs/mixed-10k/run-layout-20261125.json`.

## Chốt phiên 24/11 — 15:12 +07

Đã audit **38/45 R50** và **15/15 probe FLOP**. Case1 11/15, Case2 15/15, Case3 12/15.
Hai endpoint mới là TinyProto Case1 s41 `noopthinh/mix128-10k-case1-tinyproto-s41-a3-move0826-h2/1`
và pFedES Case1 s41 `nocknnock/mix128-10k-case1-pfedes-s41-a3-h2/1`.

| Run V2X-HtFL a4 | Exact version RUNNING | Kiểm startup |
|---|---|---|
| Case1 s42 | `trietbackup/mix128-10k-case1-v2x-htfl-s42-a4-move1219-h2/1` | 2×T4, hash parent R2 đã xác minh |
| Case3 s41 | `chuchimnon/mix128-10k-case3-v2x-htfl-s41-a4/1` | 2×T4, smoke PASS |
| Case3 s42 | `emtrangtri/mix128-10k-case3-v2x-htfl-s42-a4-move1215-h2/1` | 2×T4, hash parent R2 đã xác minh |
| Case3 s43 | `minhtriethihi/mix128-10k-case3-v2x-htfl-s43-a4/1` | 2×T4, smoke PASS |

Theo yêu cầu, tạm bỏ qua FedTGP Case1 s43 (`lelovo`), V2X-HtFL Case1 s41 (`novahihi`)
và V2X-HtFL Case1 s43 (`keocaosu`). Hai shard FedTGP R27 chưa tải được.
Account mới `tamnp2807` có 30 giờ GPU, 0 phiên active và đọc được dataset lúc preflight.
Snapshot ở `runs/mixed-10k/preflight-tamnp2807-20261124.json`; kiểm lại trước lượt push.

## Nối V2X-HtFL Case1 s42 trên trietbackup — 12:19 +07

Owner mở `trietbackup`. Preflight xác minh 24,59 giờ GPU còn lại, 0 phiên active, quyền đọc dataset và checkpoint cha.
Kaggle nhận `trietbackup/mix128-10k-case1-v2x-htfl-s42-a4-move1219-h2/1` với budget 11.5 giờ, báo `RUNNING` lúc push.
Phiên nối từ R2 giữ source, CNN loss scale 1024 và lịch cosine R50. Phiên gốc trên `odixeuit` đã được thay thế trong ledger.
Log startup xác nhận 2×T4. Đang chờ dòng xác minh hash parent R2.
FedTGP Case1 s43 vẫn vướng HTTP 403 khi tải checkpoint R27.

## Nối phiên — 12:16 +07

Đã audit **36/45 R50** và **15/15 probe FLOP** của năm baseline. Case1 9/15, Case2 15/15, Case3 12/15.
Bốn phiên đã chạy gồm pFedES Case1 s41, TinyProto Case1 s41 và V2X-HtFL Case3 s41/s43.

Kaggle nhận `emtrangtri/mix128-10k-case3-v2x-htfl-s42-a4-move1215-h2/1`, trạng thái `QUEUED` lúc push, sau đó `RUNNING`.
Live log xác nhận 2×T4 và hash checkpoint cha R2. Nối từ R2 full-data đã audit, budget 6 giờ và giữ lịch cosine R50. Phiên gốc trên `nguyetquedo` đã được thay thế trong ledger.
Biên R2 đã audit từ 07:39 +07, qua mốc chờ 15 phút. Worker hiện hành giữ mốc này cho các phiên nối sau.

- Case1 V2X-HtFL s42 còn checkpoint R2. Chưa xác minh slot thứ hai khả dụng trong preflight 12:15.
- Case1 FedTGP s43 có receipt R27. URL checkpoint trả HTTP 403, máy local chưa có hai shard.
- Case1 V2X-HtFL s41/s43 chưa có checkpoint đã audit để nối. Sáu owner tiếp tục ngoài vòng polling.

Preflight và kế hoạch tính quota ở `runs/mixed-10k/preflight-noon-20261124.json`.

## Giữ sáu tài khoản — 08:26 +07

Dừng polling và dispatch cho `anhtruong1909`, `keocaosu`, `lelovo`, `nguyetquedo`, `novahihi` và `odixeuit`.
Worker thay thế đọc `runs/mixed-10k/held-owners-20261124.json`. Tình trạng phiên Kaggle gốc ở sáu owner này chưa được xác minh sau khi dừng polling.

| Owner cũ | Phiên chưa audit | Biên dùng để chuyển | Kết quả |
|---|---|---:|---|
| `anhtruong1909` | Case1 TinyProto s41 a3 h2 | R32 | `noopthinh/mix128-10k-case1-tinyproto-s41-a3-move0826-h2/1`, QUEUED khi nhận |
| `lelovo` | Case1 FedTGP s43 a3 h2 | R27 | Kaggle từ chối lượt gửi sang `sampanh` |
| `nguyetquedo` | Case3 V2X-HtFL s42 a4 h2 | R2 | Kaggle từ chối lượt gửi sang `heykewtiie` |
| `odixeuit` | Case1 V2X-HtFL s42 a4 h2 | R2 | Chưa có slot thay thế |
| `novahihi` | Case1 V2X-HtFL s41 a4 | R1 | Chưa có slot thay thế |
| `keocaosu` | Case1 V2X-HtFL s43 a4 | R1 | Chưa có slot thay thế |

Kiểm lại lúc 08:33 +07 cho thấy cả 14 account ứng viên đều có hai phiên active.
Kaggle trả 403 khi đối chiếu hai lượt gửi bị từ chối. Chưa xác minh được version mới cho hai lượt này.
Từng biên cha được xác minh bằng receipt và đọc thử hai shard trước khi gửi.
Phiên mới giữ source, seed và lịch cosine R50. Ledger đánh dấu phiên TinyProto gốc đã được thay thế.
Nếu cần nhả quota của phiên gốc còn hoạt động, dùng **Stop session** trong Kaggle UI.
Preflight và biên nhận ở `runs/mixed-10k/preflight-transfer-20261124.json` và `runs/mixed-10k/submissions.json`.

## Mixed case 10.003 client

[Protocol, bảng gán và phép đo chi phí](../research/mixed-10k.md) ·
[Endpoint R50](../../reports/mixed-10k-results.csv) · [FLOP](../../reports/mixed-10k-compute.csv) ·
[Byte](../../reports/mixed-10k-communication.csv).

Snapshot audit 07:39 +07. Đối chiếu 89 exact version. Có 40 endpoint R50 và 16 probe FLOP đã audit,
25 biên dưới R50, 4 lỗi health a3 và 4 phiên đang chạy. Trong phạm vi năm baseline, đã đạt **35/45 R50** và **13/15 probe FLOP**.

| Phương pháp | Case1 R50 | Case2 R50 | Case3 R50 |
|---|---:|---:|---:|
| FedProto | 3/3 | 3/3 | 3/3 |
| FedTGP | 2/3 | 3/3 | 3/3 |
| TinyProto | 2/3 | 3/3 | 2/3 |
| V2X-HtFL | 0/3 | 3/3 | 0/3 |
| pFedES | 2/3 | 3/3 | 3/3 |

Đợt này audit thêm FedTGP Case1 s42 và Case3 s43, TinyProto Case3 s43, pFedES Case1 s43 và Case3 s41/s43 tới R50.
Tám phiên mới tải đủ 381/381 file trong phạm vi audit. Bản tóm tắt đủ 10 metric từng view và health nằm ở
`runs/mixed-10k/morning-audit-20261124.json`.

Hai gate a4 seed 42 PASS tại R2 full-data. Case1 `nocknnock/mix128-10k-case1-v2x-htfl-s42-a4/1` có CNN skip tối đa 0,01864%.
Case3 `novahihi/mix128-10k-case3-v2x-htfl-s42-a4/1` có CNN skip tối đa 0,02091%. Mọi backbone giữ dưới 1%.
Hai checkpoint đủ điều kiện để nối. Các lượt a3 training và FLOP Case1/3 lỗi health vẫn giữ riêng.

Đến 08:32 +07, TinyProto Case3 s41 đã thêm một endpoint R50, hai probe V2X-HtFL a4 đã audit PASS.
Tổng năm baseline là **36/45 R50** và **15/15 probe FLOP**.

Ledger `runs/mixed-10k/submissions.json` lưu exact version. `runs/mixed-10k/collection.json` lưu kết luận audit,
health, biên checkpoint và receipt. Output nằm trong [thư mục kịch bản](run-layout.md).
Audit xác minh source manifest, config, lịch sử, số mẫu test và metric từ confusion matrix từng client.
Kiểm hash nội dung hai shard checkpoint lúc notebook con nhập phiên cha.

## Worker ngày 24/11

Máy reboot lúc 06:03 +07. Hai dispatcher cũ và collector 23/11 đã mất PID dù state còn ghi `running`.
Hai worker đợt 12:15 mất tiến trình sau lần reboot tiếp theo. Khởi động lại lúc 15:09 bằng
`codex-long-jobs` với vòng 20 phút, khóa ledger chung, queue báo kết thúc và chờ 15 phút sau COMPLETE.
Worker baseline đã audit pFedES rồi dừng lúc 15:29 +07 với exit 1 vì mục duy nhất còn lại là FedTGP s43 đang hold.
Đã đối chiếu 57 checksum artifact pFedES và chuỗi đủ 50 round với snapshot backup.

| Job | Phạm vi | Log trong `runs/mixed-10k/` |
|---|---|---|
| `mixed10k-v2x-20261124-afternoon` | V2X-HtFL a4 Case1/3, 2 probe đã audit và 4 phiên GPU đang chạy | `finish-v2x-20261124-afternoon.log` |

Một lượt push dùng quota, số slot và quyền đọc dataset vừa xác minh. Phiên nối giữ source và LR cosine R50.
V2X-HtFL a4 giữ loss scale CNN 1024 và skip dưới 1% cho từng backbone. Phiên seed 42 đạt R2 full-data mới mở seed 41/43,
probe FLOP và nối seed 42 tới R50 trong cùng case. Notebook mixed tắt W&B. Xác nhận startup qua Kaggle log và artifact.

## Đợt push a4 — 07:40–07:41 +07

Kaggle nhận đủ 8 exact version. Hai phiên nối lấy parent R2 đã audit và giữ lịch cosine R50.
Bốn phiên seed 41/43 và hai probe FLOP dùng cùng CNN loss scale 1024. Trạng thái trong bảng là lúc push.

| Case | Vai trò | Ref | Trạng thái |
|---|---|---|---|
| Case1 | Nối s42 từ R2 | `odixeuit/mix128-10k-case1-v2x-htfl-s42-a4-h2/1` | RUNNING |
| Case3 | Nối s42 từ R2 | `nguyetquedo/mix128-10k-case3-v2x-htfl-s42-a4-h2/1` | RUNNING |
| Case1 | Training s41 | `novahihi/mix128-10k-case1-v2x-htfl-s41-a4/1` | RUNNING |
| Case1 | Training s43 | `keocaosu/mix128-10k-case1-v2x-htfl-s43-a4/1` | RUNNING |
| Case3 | Training s41 | `chuchimnon/mix128-10k-case3-v2x-htfl-s41-a4/1` | RUNNING |
| Case3 | Training s43 | `minhtriethihi/mix128-10k-case3-v2x-htfl-s43-a4/1` | RUNNING |
| Case1 | FLOP s42 | `emtrangtri/mix128-10k-case1-v2x-htfl-s42-a4-flops/1` | RUNNING |
| Case3 | FLOP s42 | `noopthinh/mix128-10k-case3-v2x-htfl-s42-a4-flops/1` | QUEUED |

Kiểm startup tới 07:43 +07. Log xác nhận 2×T4 ở cả 7 phiên đã vào máy.
Phiên nối Case1 đã xác minh hash parent R2. Phiên nối Case3 đã có 2×T4, đang chờ log xác minh parent.
Receipt ở `runs/mixed-10k/startup-20261124.json`.

Cùng đợt audit, bốn phiên baseline a3 còn RUNNING gồm FedTGP Case1 s43, pFedES Case1 s41,
TinyProto Case1 s41 và Case3 s41. Từng exact version ở ledger chung.

## Tài khoản và các luồng khác

- Owner báo đã khôi phục các tài khoản lỗi hôm trước, còn 5 tài khoản lỗi. File loại trừ VRepair 11 mục là snapshot cũ.
  Dùng kết quả đọc từng owner và exact version để xác định quyền với mixed ledger. [Quy tắc tài khoản](kaggle.md).
- 53 ref single-model còn mở trong báo cáo ngày 22/11 thuộc 27 owner chưa có credential tương ứng trên máy ở lần kiểm này.
  [Báo cáo single-model](../../reports/10k-single-model-results.md) · [Centralized](../research/central-backbones.md).
- MobiHet L4 có checkpoint chờ ở Case1 s42 R49, Case1 s43 R36, Case3 s41 R46 và Case3 s43 R45. Giữ các biên này để dùng khi mở lại L4.

[Lịch sử điều phối và audit trước đợt này](../archive/operations/continue-20261124-dispatch.md) · [Khôi phục artifact](backup.md).
