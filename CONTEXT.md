# CONTEXT — experiment_10k_clients

Nghiên cứu phát hiện xâm nhập V2X trên VeReMi NextGen. Phân hoạch khóa có **10.003 subclient từ 5.343 xe**.
Mỗi client học trên train + val và được chấm trên test của chính client. Dùng sáu backbone
DAGSNet, FeatureBERT, CNN-BiGRU-Attention, MLP, TabM và SAE.
[Hợp đồng dữ liệu](knowledge/dataset-10k.md) · [Ma trận thí nghiệm](results/10k-experiment-plan.json).
[Chỉ mục dự án](INDEX.md).

## Trạng thái — 05/12/2026 18:30 (+07)

Ba mixed case có **45/45 endpoint baseline R50**. Snapshot GitHub Release gồm 54 endpoint (45 baseline + 9 MobiHet L4), đủ hai rank. [Bàn giao hiện hành](docs/operations/continue.md).

Single-model **252/252 baseline có metric chính thức** (cộng mixed: 297/297). MobiHet (phiên bản DT) **27/27 R50** đã audit, checkpoint 333/333 ô chính thức VERIFIED (06/12). [Bàn giao chung 5k + 10k](../experiment/docs/operations/continue.md). [Bảng baseline](results/10k-single-model-results.md) · [Chi phí single-model và phạm vi đo](docs/research/single-10k-cost.md).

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
| Bảng kết quả, FLOP và byte theo từng kịch bản 10k? | [Thí nghiệm](results/README.md) |
| Dữ liệu, phân hoạch, model và môi trường đã khóa thế nào? | [Knowledge](knowledge/README.md), [BERT](bert/README.md) |
| Hồ sơ năm phương pháp theo mixed case? | [Case1](docs/research/mixed-10k/case1/README.md), [Case2](docs/research/mixed-10k/case2/README.md), [Case3](docs/research/mixed-10k/case3/README.md) |
| Bảng gán, đánh giá và cách tính FLOP/byte? | [Protocol mixed](docs/research/mixed-10k.md) |
| Kết quả 10k nằm đâu? | [Mixed R50](results/10k-mixed-10k-results.csv), [FLOP](compute/results/10k-mixed-10k-compute.csv), [Byte](results/communication/10k-mixed-10k-communication.csv), [Single-model](results/10k-single-model-results.md), [archive MobiHet](archive/results/mobihet-pre-dt/README.md) |
| Cần đọc bài học nào trước khi chạy? | [Kỹ thuật](LESSONS.md), [Vận hành](docs/operations/lessons.md), [Sổ lỗi notebook](docs/operations/notebook-errors.md) |
| Backup hoặc khôi phục artifact từ đâu? | [Git và DVC](docs/operations/backup.md) |

Giữ quyết định và bằng chứng theo phương pháp trong `docs/`, dữ kiện cố định trong `knowledge/`, trạng thái sống trong bàn giao.
