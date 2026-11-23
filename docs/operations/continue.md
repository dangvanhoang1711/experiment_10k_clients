# Bàn giao VeReMi 10k — 23/11/2026 (+07)

## Mixed case 10.003 client

Nhánh `mixedcase`. Ma trận gồm ba case, sáu phương pháp và seed 41/42/43.
[Dataset và bảng gán](../../knowledge/dataset-10k.md) · [Protocol mixed, FLOP và byte](../research/mixed-10k.md).

Snapshot sau lượt audit 07:38 +07.

| Loại | Mục tiêu | Đã submit | Audit đạt | Dưới R50 đã audit | RUNNING | ERROR |
|---|---:|---:|---:|---:|---:|---:|
| Training | 54 | 44 | 14 | 7 | 21 | 2 |
| FLOP | 18 | 18 | 16 | — | 0 | 2 |

- Lượt này thu thêm **Case2 pFedES seed 41 R50**. [Bảng R50 và byte](../../reports/mixed-10k-results.csv) · [Bảng FLOP](../../reports/mixed-10k-compute.csv).
- Ba phiên mới được audit tới biên đã ghi là Case3 FedTGP s42 R48, Case3 TinyProto s42 R28 và Case1 FedProto s41 R43.
  Bốn phiên đã biết là Case1 pFedES s42 R17, Case3 pFedES s42 R20, Case1 TinyProto s42 R21 và Case3 FedProto s41 R43.
  Audit kiểm history, CM, cấu hình và receipt của hai rank. Hash nội dung tensor checkpoint sẽ được kiểm khi có phiên nối.
- Bốn lỗi V2X-HtFL seed 42 đều do health gate CNN-BiGRU-Attention: training Case1 skip 1,1714%, Case3 1,4874%.
  Probe FLOP Case1 skip 2,2028%, Case3 1,1638%. Ngưỡng chung 1%. Log theo version ở `runs/mixed-10k/error-logs/`.
- Ledger `runs/mixed-10k/submissions.json` có exact ref. `collection.json` có kết quả audit và biên checkpoint.
  Artifact xuất ở `runs/mixed-10k/pulls/<owner>/<slug>/v<version>/`. [Khôi phục từ DVC](backup.md).
- Chạy `python scripts/kaggle_mixed_10k.py run --collect-only --owners <owner…>` trong env `nckh` để thu một lượt.
  Lấy owner từ ledger và bỏ owner tạm giữ theo [Kaggle](kaggle.md). Lượt này cả 62 version đã submit thuộc owner ngoài danh sách giữ.

## Single-model và centralized

Hai nhánh công việc dùng [ma trận cấu hình](../../experiments/10k-experiment-plan.json) và ledger riêng.
Phiên 23/11 chỉ thu và audit mixed. Xem ma trận và ledger trước khi cập nhật trạng thái single-model hoặc centralized.

## Handoff

Owner giữ các phiên thuộc 11 tài khoản lỗi truy cập. Việc tiếp theo trong chế độ thu là audit các kernel mixed khi đến terminal.
Các phiên dưới R50 đang chờ quyết định chạy tiếp. Khi giải quyết lỗi V2X-HtFL, giữ 1% làm cổng so sánh và xác minh precision trên batch gây lỗi.
