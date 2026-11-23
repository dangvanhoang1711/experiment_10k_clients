# CONTEXT — experiment_10k_clients

Federated IDS V2X trên VeReMi NextGen với **10.003 client** và sáu backbone
DAGSNet, FeatureBERT, CNN-BiGRU-Attention, MLP, TabM và SAE. Mỗi client học trên train + val
của phân hoạch đã khóa và được chấm trên test của chính client. [Dataset và fingerprint](knowledge/dataset-10k.md).

Nhánh `mixedcase` xây ba case với bảng gán backbone cố định, sáu phương pháp dị thể và seed 41/42/43.
[Phương pháp, đánh giá, FLOP và byte](docs/research/mixed-10k.md) · [Ma trận cấu hình](experiments/10k-experiment-plan.json).

## Trạng thái — 23/11/2026 (+07)

Đã audit 14/54 lượt mixed R50 và 16/18 probe FLOP. Phiên hiện tại chỉ thu và audit.
[Bàn giao các phiên Kaggle, lỗi V2X-HtFL và biên checkpoint](docs/operations/continue.md).

## Tài liệu

| Cần xem | Tài liệu |
|---|---|
| Dữ liệu, phân hoạch và model | [dataset](knowledge/dataset-10k.md), [BERT](bert/README.md) |
| Cấu hình chung và sai khác theo backbone | [protocol](docs/research/protocol.md), [BERT alignment](docs/research/bert-import-alignment.md) |
| Quy ước kỹ thuật và vận hành | [LESSONS](LESSONS.md), [bài học vận hành](docs/operations/lessons.md), [Kaggle](docs/operations/kaggle.md) |
| Kết quả 10k | [R50](reports/mixed-10k-results.csv), [FLOP](reports/mixed-10k-compute.csv), [byte baseline](reports/mixed-10k-communication.csv) |
| Git và artifact | [backup](docs/operations/backup.md) |
