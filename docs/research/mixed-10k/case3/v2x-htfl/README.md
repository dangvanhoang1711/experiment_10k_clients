# V2X-HtFL — Mixed Case3

## Cấu hình

Dùng seed 41/42/43 và lịch cosine 50 round. Probe FLOP dùng seed 42.
[Bảng gán và backbone](../README.md) · [Protocol mixed](../../../mixed-10k.md).

Revision a4 dùng CNN loss scale 1024. Gate full-data R2 của seed 42 mở lượt seed 41/43 và probe FLOP.

## Phiên Kaggle

Tra theo `case3`, `v2x_htfl`, seed và vai trò trong ledger `runs/mixed-10k/submissions.json`.
Biên checkpoint và trạng thái audit theo exact version nằm trong `runs/mixed-10k/collection.json`.
[Bàn giao](../../../../operations/continue.md).

## Kết quả

Lọc cột `case` và `method` trong [CSV R50](../../../../../results/10k-mixed-10k-results.csv),
[CSV FLOP](../../../../../compute/results/10k-mixed-10k-compute.csv) và [CSV byte](../../../../../results/communication/10k-mixed-10k-communication.csv).
History đã audit chứa đủ 10 metric mỗi round trong output `training/rounds.jsonl` của exact version.
