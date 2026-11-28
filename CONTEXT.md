# CONTEXT — experiment_10k_clients

Nghiên cứu phát hiện xâm nhập V2X trên VeReMi NextGen. Phân hoạch khóa có **10.003 subclient từ 5.343 xe**.
Mỗi client học trên train + val và được chấm trên test của chính client. Dùng sáu backbone
DAGSNet, FeatureBERT, CNN-BiGRU-Attention, MLP, TabM và SAE.
[Hợp đồng dữ liệu](knowledge/dataset-10k.md) · [Ma trận thí nghiệm](experiments/10k-experiment-plan.json).

## Trạng thái — 28/11/2026, 08:00 (+07)

Nhánh `mixedcase` đã audit **52/54 R50** mixed (5 baseline 45/45, MobiHet 7/9: case2 + case3 đủ, case1 s43 PASS, s41/s42 phiên nối đang chạy) và **17/18 probe FLOP**. MobiHet L4 còn LA đã xóa (28/11); MobiHet chính thức (L4 bỏ LA, như `experiment`) đang chạy, Case2 đủ 3 seed. Owner 28/11: bỏ centralized 10k;
hoàn tất FLOP + byte mixed trước, rồi tới single-model đã có kết quả.
Ngày 27/11 đã push 5 endpoint còn thiếu lên 5 account mới có 2×T4: 3 run từ R0 và 2 phiên nối chéo từ R46 và R29.
Collect-loop pull và audit mỗi 20 phút. Run nào cần nối thì tự push sau 15 phút. Token của các account này chỉ dùng trong repo này và
repo experiment (`~/.kaggle/accounts-veremi/`). Kaggle MCP: skill `kaggle-mcp`.
[Bàn giao hiện hành](docs/operations/continue.md)

Backup checkpoint lên DVC OneDrive tiếp tục chạy nền. Case3 V2X-HtFL seed 42 R29 đã xác minh
đồng bộ. [Sổ backup](docs/operations/backup.md)

- Training mixed giữ lịch cosine 50 round và ngưỡng AMP skip dưới 1% trên từng backbone.
  Chỉ ghi kết quả chính sau audit R50. [Protocol chung](docs/research/protocol.md) · [Protocol mixed](docs/research/mixed-10k.md).
- V2X-HtFL a4 Case1/3 dùng CNN loss scale 1024 và đã qua gate R2 full-data seed 42. Ghi rõ precision policy khi so 5k/10k. [Bằng chứng replay](LESSONS.md).
- Nối từ round đã commit và audit. Giữ source, config, fingerprint và lịch R50 của phiên cha. [Vận hành Kaggle](docs/operations/kaggle.md).

## Tra cứu

| Cần xem | Tài liệu |
|---|---|
| Run nào xong, đang chạy hoặc chờ nối? | [Bàn giao](docs/operations/continue.md) |
| Output của từng kịch bản và checkpoint nằm đâu? | [Cấu trúc run](docs/operations/run-layout.md) |
| Dữ liệu, phân hoạch, model và môi trường đã khóa thế nào? | [Knowledge](knowledge/README.md), [BERT](bert/README.md) |
| Hồ sơ năm phương pháp theo mixed case? | [Case1](docs/research/mixed-10k/case1/README.md), [Case2](docs/research/mixed-10k/case2/README.md), [Case3](docs/research/mixed-10k/case3/README.md) |
| Bảng gán, đánh giá và cách tính FLOP/byte? | [Protocol mixed](docs/research/mixed-10k.md) |
| Kết quả 10k nằm đâu? | [Mixed R50](reports/mixed-10k-results.csv), [FLOP](reports/mixed-10k-compute.csv), [Byte](reports/mixed-10k-communication.csv), [Single-model](reports/10k-single-model-results.md), [Centralized](docs/research/central-backbones.md) |
| Cần đọc bài học nào trước khi chạy? | [Kỹ thuật](LESSONS.md), [Vận hành](docs/operations/lessons.md), [Sổ lỗi notebook](docs/operations/notebook-errors.md) |
| Backup hoặc khôi phục artifact từ đâu? | [Git và DVC](docs/operations/backup.md) |

Giữ quyết định và bằng chứng theo phương pháp trong `docs/`, dữ kiện cố định trong `knowledge/`, trạng thái sống trong bàn giao.
