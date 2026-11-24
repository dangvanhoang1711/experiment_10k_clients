# Bàn giao VeReMi 10k — 24/11/2026 (+07)

Mục tiêu đợt hiện tại trên `mixedcase` là hoàn tất FedProto, FedTGP, TinyProto, V2X-HtFL và pFedES
qua ba case, seed 41/42/43. Tạm dừng MobiHet L4. Hồ sơ dùng cùng cấu trúc cho năm phương pháp trong
[Case1](../research/mixed-10k/case1/README.md), [Case2](../research/mixed-10k/case2/README.md) và [Case3](../research/mixed-10k/case3/README.md).

## Chốt phiên — 15:12 +07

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
health, biên checkpoint và receipt. Output ở `runs/mixed-10k/pulls/<owner>/<slug>/v<version>/`.
Audit xác minh source manifest, config, lịch sử, số mẫu test và metric từ confusion matrix từng client.
Kiểm hash nội dung hai shard checkpoint lúc notebook con nhập phiên cha.

## Worker hiện hành

Máy reboot lúc 06:03 +07. Hai dispatcher cũ và collector 23/11 đã mất PID dù state còn ghi `running`.
Hai worker đợt 12:15 mất tiến trình sau lần reboot tiếp theo. Khởi động lại lúc 15:09 bằng
`codex-long-jobs` với vòng 20 phút, khóa ledger chung, queue báo kết thúc và chờ 15 phút sau COMPLETE.
Worker baseline đã audit pFedES và còn FedTGP đang hold.

| Job | Phạm vi | Log trong `runs/mixed-10k/` |
|---|---|---|
| `mixed10k-baselines-20261124-afternoon` | 38/39 R50 đã audit, FedTGP s43 đang hold | `finish-baselines-20261124-afternoon.log` |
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
