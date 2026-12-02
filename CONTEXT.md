# CONTEXT — experiment_10k_clients

Nghiên cứu phát hiện xâm nhập V2X trên VeReMi NextGen. Phân hoạch khóa có **10.003 subclient từ 5.343 xe**.
Mỗi client học trên train + val và được chấm trên test của chính client. Dùng sáu backbone
DAGSNet, FeatureBERT, CNN-BiGRU-Attention, MLP, TabM và SAE.
[Hợp đồng dữ liệu](knowledge/dataset-10k.md) · [Ma trận thí nghiệm](experiments/10k-experiment-plan.json).

## Trạng thái — 02/12/2026 (+07)

Mixed chính thức đã chốt **54/54 endpoint R50** với đủ hai rank checkpoint trên GitHub Release, gồm 21 replay và 33 ref từ đợt gốc. Đủ 18 probe FLOP đã audit. Tiếp tục thu hồi song song checkpoint Kaggle còn đọc được. Đã dọn 305 object DVC sau khi xác minh archive. [Bàn giao hiện hành](docs/operations/continue.md)

Single-model có 90/90 FLOP, 263 run có bảng byte, MobiHet 18/18 R50. Baseline đã công bố 252/252. Batch DT model nhỏ đang chạy. [Chi phí single-model](docs/research/single-10k-cost.md)

[Sổ backup](docs/operations/backup.md) giữ các biên nhận GitHub Release và DVC.

- Training mixed giữ lịch cosine 50 round và ngưỡng AMP skip dưới 1% trên từng backbone.
  Chỉ ghi kết quả chính sau audit R50. [Protocol chung](docs/research/protocol.md) · [Protocol mixed](docs/research/mixed-10k.md).
- V2X-HtFL a4 Case1/3 dùng CNN loss scale 1024 và đã qua gate R2 full-data seed 42. Ghi rõ precision policy khi so 5k/10k. [Bằng chứng replay](LESSONS.md).
- Nối từ round đã commit và audit. Giữ source, config, fingerprint và lịch R50 của phiên cha. [Vận hành Kaggle](docs/operations/kaggle.md).

## Tra cứu

| Cần xem | Tài liệu |
|---|---|
| Run nào xong, đang chạy hoặc chờ nối? | [Bàn giao](docs/operations/continue.md) |
| Output của từng kịch bản và checkpoint nằm đâu? | [Cấu trúc run](docs/operations/run-layout.md) |
| Bảng kết quả, FLOP và byte theo từng kịch bản 10k? | [Thí nghiệm](experiments/README.md) |
| Dữ liệu, phân hoạch, model và môi trường đã khóa thế nào? | [Knowledge](knowledge/README.md), [BERT](bert/README.md) |
| Hồ sơ năm phương pháp theo mixed case? | [Case1](docs/research/mixed-10k/case1/README.md), [Case2](docs/research/mixed-10k/case2/README.md), [Case3](docs/research/mixed-10k/case3/README.md) |
| Bảng gán, đánh giá và cách tính FLOP/byte? | [Protocol mixed](docs/research/mixed-10k.md) |
| Kết quả 10k nằm đâu? | [Mixed R50](reports/mixed-10k-results.csv), [FLOP](reports/mixed-10k-compute.csv), [Byte](reports/mixed-10k-communication.csv), [Single-model](reports/10k-single-model-results.md), [MobiHet single](reports/10k-single-model-mobihet.md), [Centralized](docs/research/central-backbones.md) |
| Cần đọc bài học nào trước khi chạy? | [Kỹ thuật](LESSONS.md), [Vận hành](docs/operations/lessons.md), [Sổ lỗi notebook](docs/operations/notebook-errors.md) |
| Backup hoặc khôi phục artifact từ đâu? | [Git và DVC](docs/operations/backup.md) |

Giữ quyết định và bằng chứng theo phương pháp trong `docs/`, dữ kiện cố định trong `knowledge/`, trạng thái sống trong bàn giao.
