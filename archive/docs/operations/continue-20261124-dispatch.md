> Snapshot trước audit sáng 24/11/2026. Trạng thái hiện hành ở [bàn giao](../../../docs/operations/continue.md).

# Bàn giao VeReMi 10k — 24/11/2026 (+07)

**Phạm vi đợt 24/11.** Owner yêu cầu hoàn tất FedProto, FedTGP, TinyProto, V2X-HtFL và pFedES
cho ba mixed case và seed 41/42/43, nối ngay khi có checkpoint đã audit. MobiHet L4 ngoài phạm vi.

## Dispatch 24/11

- Snapshot 00:35 +07. Kaggle đã nhận 18 exact version gồm 12 phiên nối, 4 lượt a3 mới và
  2 lượt gate a4. Receipt khi push ghi 6 RUNNING và 12 QUEUED. Cả 18 lượt thuộc năm baseline.
  Log startup đã thấy 2×T4 và xác minh checkpoint cha ở bốn phiên nối.
- Recheck 00:36 +07. API xác nhận 11 RUNNING và 7 QUEUED. Job đầu
  `mixed10k-baselines-20261124` thoát trước push do reader chỉ nhận source nén.
  Worker `-v2` đọc được cả source literal và nén. Đã đối chiếu SHA-256 của 18 notebook
  và history/receipt của cả 12 checkpoint cha. Receipt live `runs/mixed-10k/dispatch-status-20261124.json`.
- Bắt đầu từ 23/45 endpoint baseline R50 đã audit. Có 12 biên để nối, 4 lượt mới theo a3 và
  6 lượt V2X-HtFL Case1/3 cần qua gate precision.
- Quota trả kết quả cho 33/34 account. `trietbackup` chưa xác minh. 13 account qua preflight
  có slot và đọc được dataset khóa. Cả 12 checkpoint cha phục vụ đợt này qua kiểm listing đúng version,
  receipt và đọc thử hai shard. Notebook con kiểm SHA-256 đầy đủ trước khi load.
- Worker `mixed10k-baselines-20261124-v2` thu mỗi 20 phút, audit rồi nối từ round đã commit.
  Budget phiên nối theo round chậm nhất trong 10 round gần nhất, thêm 20% và 1 giờ setup.
  Giữ đúng source đã freeze trong notebook cha và lịch cosine R50.
- Worker `mixed10k-v2x-20261124` chạy seed 42 Case1/3 đến R2 full-data với scale CNN 1024,
  giữ gate skip <1% mỗi backbone và scale cũ của các nhóm còn lại. Mỗi case qua audit R2
  mới gửi seed 41/43 và đếm lại FLOP. Seed 42 nối từ chính R2 tới R50. Revision a4
  được ghi trong ledger và lưu riêng với a3.
- Ledger và log nằm trong `runs/mixed-10k/`. State hai worker ở
  `~/.codex/long-jobs/jobs/<tên worker>/state.json`. Hai worker dùng chung khóa, nhận kết quả
  qua queue và chỉ xuất R50 khi auditor PASS.

## Mixed case 10.003 client

Nhánh `mixedcase`. Ma trận gồm ba case, sáu phương pháp và seed 41/42/43.
[Dataset và bảng gán](../../../knowledge/dataset-10k.md) · [Protocol mixed, FLOP và byte](../../../docs/research/mixed-10k.md).

Snapshot audit 07:38 +07, trước đợt push mới.

| Loại | Mục tiêu | Đã submit | Audit đạt | Dưới R50 đã audit | RUNNING | ERROR |
|---|---:|---:|---:|---:|---:|---:|
| Training | 54 | 44 | 14 | 7 | 21 | 2 |
| FLOP | 18 | 18 | 16 | — | 0 | 2 |

- Lượt này thu thêm **Case2 pFedES seed 41 R50**. [Bảng R50 và byte](../../../reports/10k-mixed-10k-results.csv) · [Bảng FLOP](../../../reports/10k-mixed-10k-compute.csv).
- Ba phiên mới được audit tới biên đã ghi là Case3 FedTGP s42 R48, Case3 TinyProto s42 R28 và Case1 FedProto s41 R43.
  Bốn phiên đã biết là Case1 pFedES s42 R17, Case3 pFedES s42 R20, Case1 TinyProto s42 R21 và Case3 FedProto s41 R43.
  Audit kiểm history, CM, cấu hình và receipt của hai rank. Hash nội dung tensor checkpoint sẽ được kiểm khi có phiên nối.
- Bốn lỗi V2X-HtFL seed 42 đều do health gate CNN-BiGRU-Attention: training Case1 skip 1,1714%, Case3 1,4874%.
  Probe FLOP Case1 skip 2,2028%, Case3 1,1638%. Ngưỡng chung 1%. Log theo version ở `runs/mixed-10k/error-logs/`.
- Ledger `runs/mixed-10k/submissions.json` có exact ref. `collection.json` có kết quả audit và biên checkpoint.
  Artifact xuất ở `runs/mixed-10k/pulls/<owner>/<slug>/v<version>/`. [Khôi phục từ DVC](../../../docs/operations/backup.md).
- Chạy `python scripts/kaggle_mixed_10k.py run --collect-only --owners <owner…>` trong env `nckh` để thu một lượt.
  Lấy owner từ ledger và bỏ owner tạm giữ theo [Kaggle](../../../docs/operations/kaggle.md). Lượt này cả 62 version đã submit thuộc owner ngoài danh sách giữ.

### Đợt push sau audit 23/11

Owner giới hạn đợt push ở mixed 10k và giữ V2X-HtFL Case1/3 để chẩn đoán.
Kaggle API báo `sampanh` và `noopthinh` mỗi tài khoản 30/30 giờ GPU, 2 slot trống trước push.

| Lượt | Exact ref | Biên nối | Trạng thái khi push |
|---|---|---:|---|
| Case2 TinyProto s41 | `sampanh/mix128-10k-case2-tinyproto-s41-a3/1` | — | RUNNING |
| Case2 TinyProto s43 | `noopthinh/mix128-10k-case2-tinyproto-s43-a3/1` | — | RUNNING |
| Case1 pFedES s42 | `sampanh/mix128-10k-case1-pfedes-s42-a3-h2/1` | R17 | RUNNING |
| Case3 pFedES s42 | `noopthinh/mix128-10k-case3-pfedes-s42-a3-h2/1` | R20 | RUNNING |
| Case3 FedTGP s42 | `dinhan20t/mix128-10k-case3-fedtgp-s42-a3-h2/1` | R48 | RUNNING |
| Case1 FedProto s41 | `odixe0502/mix128-10k-case1-fedproto-s41-a3-h2/1` | R43 | RUNNING |

Các phiên nối lấy output đúng version qua URL Kaggle trong notebook private. Chung runner và config với phiên cha.
Cell nhập kiểm SHA-256 của history, CM và hai rank trước decode. Runner giữ lịch cosine R50 và `--require-resume`.
Live log xác nhận 2×T4 cho cả sáu phiên. Hai lượt TinyProto qua smoke R1–R2 và log production đến R5.
Cả bốn phiên nối xác nhận SHA-256 checkpoint theo biên trong bảng.
Budget Case1 pFedES là 11,5 giờ. 33 round còn lại có thể cần thêm một phiên theo thời gian round đã đo.

Kiểm lại quota sau push, 22/22 account ngoài danh sách giữ trả được số liệu. Hai account mới đều kín 2 slot.
Trong các account còn lại, `dinhan20t` có 2,99 giờ khả dụng theo API và đang chạy phiên nối có budget 2,7 giờ.
Chờ một phiên nhả tài nguyên để cấp budget đủ cho lượt tiếp theo.

### Handoff 08:48–09:01 +07

- TinyProto Case2 s41/s43 đã pull 64/64 file mỗi kernel và audit PASS R50. FedTGP Case3 s42 nối từ R48
  pull 57/57 file và audit PASS R50. Tổng 17/54 lượt train audit R50.
  [Bảng kết quả](../../../reports/10k-mixed-10k-results.csv).
- `minhtrit06/mix128-10k-case1-fedtgp-s41-a3/1` audit R25, tài khoản cha còn 0 giờ. Hai account mới nhả slot sau TinyProto Case2.

| Lượt | Exact ref mới | Biên nối | Trạng thái khi push |
|---|---|---:|---|
| Case1 FedTGP s41 | `sampanh/mix128-10k-case1-fedtgp-s41-a3-h2/1` | R25 | RUNNING |
| Case1 TinyProto s42 | `noopthinh/mix128-10k-case1-tinyproto-s42-a3-h2/1` | R21 | RUNNING |
| Case3 FedProto s41 | `dinhan20t/mix128-10k-case3-fedproto-s41-a3-h2/1` | R43 | RUNNING |

Log xác nhận 2×T4 và SHA-256 cha R25/R43. TinyProto Case1 s42 đang chờ log startup. `dinhan20t` còn 2,34 giờ trước push,
cấp budget 2 giờ cho FedProto; theo dõi biên thực tế.

Collector theo dõi 30 exact version mỗi 20 phút. State ở `runs/mixed-10k/collection.json` và `runs/mixed-10k/events-20261123.json`.
Job `mixed10k-20261123-collector` chạy `--collect-only`. Waiter `mixed10k-20261123-handoff-02` tắt theo lệnh dừng push.

### Pull và audit 23/11 23:28 +07

- Đã kiểm 71 exact version từ ledger mixed. 44 PASS gồm 28 endpoint R50 và 16 probe FLOP,
  23 phiên audit được biên dưới R50, 4 lượt V2X-HtFL lỗi đã ghi ở trên.
- Pull song song 64 luồng mỗi kernel. Case1 pFedES s42 `sampanh/mix128-10k-case1-pfedes-s42-a3-h2/1`
  audit R49. Case3 pFedES s42 `noopthinh/mix128-10k-case3-pfedes-s42-a3-h2/1` audit R50.
  [CSV R50](../../../reports/10k-mixed-10k-results.csv).
- Rà 53 ref single-model còn mở trong báo cáo nhánh main. Cả 27 owner thiếu credential local,
  nên trạng thái hiện tại chưa xác minh được. Receipt `runs/collected-10k/status-recheck.json`.

## Single-model và centralized

Hai nhánh công việc dùng [ma trận cấu hình](../../../experiments/10k-experiment-plan.json) và ledger riêng.
Owner giới hạn đợt push hiện tại ở mixed. Xem ma trận và ledger trước khi cập nhật trạng thái single-model hoặc centralized.

## Handoff

1. Case3 TinyProto s42 giữ checkpoint R28 để nối khi owner mở lại push.
2. Bốn lượt chờ lệnh mở lại. Case3 TinyProto s41/s43 và Case2 V2X-HtFL s41/s43.
3. Giữ V2X-HtFL Case1/3 cho cả ba seed và hai FLOP probe lỗi. Replay local xác nhận tràn gradient ở cosine FP16
   và trọng số convolution. Ứng viên ít đổi hơn là giữ AMP và hạ loss scale CNN xuống 1024 cho cả sáu phương pháp
   ở hai quy mô. So sánh chính dùng cùng precision policy. Trước khi khóa revision mới, cần kiểm 2×T4 giữ gate 1%.
   [Đối chiếu precision 5k/10k](../../../LESSONS.md).

Owner giữ các phiên thuộc 11 tài khoản lỗi truy cập.
