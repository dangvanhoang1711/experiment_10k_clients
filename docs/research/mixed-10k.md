# Mixed-model FL với 10.003 client

Ba case dùng phân hoạch dữ liệu 10k đã khóa và bảng [client → backbone](../../results/mixed-model-10k-v1/manifest.json).
Mỗi case dùng cùng một bảng cho cả sáu phương pháp, cả ba seed 41/42/43, cả hai rank và mọi round.
FedProto, FedTGP, TinyProto, V2X-HtFL, pFedES và MobiHet chạy 50 round theo [ma trận](../../results/10k-experiment-plan.json).
Mỗi client train trên fold train + val và được chấm trên dữ liệu test của chính client đó.
Báo cáo gộp confusion matrix theo client và theo backbone, sau đó tính 10 metric.

| Case | Số client theo backbone |
|---|---|
| 1 | DAGSNet 3.001, BERT 3.001, CNN-BiGRU-Attention 4.001 |
| 2 | TabM 3.001, SAE 3.001, MLP 4.001 |
| 3 | DAGSNet 2.001, BERT 2.001, CNN-BiGRU-Attention 2.001, TabM 2.000, SAE 2.000 |

## Hồ sơ từng case

- [Case1](mixed-10k/case1/README.md)
- [Case2](mixed-10k/case2/README.md)
- [Case3](mixed-10k/case3/README.md)

Mỗi case có năm thư mục phương pháp với cùng các mục cấu hình, phiên Kaggle và kết quả.
MobiHet chính thức hiện hành trên 10k là **phiên bản DT** (`27/27 R50`, kết quả tại [results/mobihet/results.csv](../../results/mobihet/results.csv), payload [communication.csv](../../results/mobihet/communication.csv), FLOP g1 [10k-mobihet-dt-compute.csv](../../compute/results/10k-mobihet-dt-compute.csv)).
Bản L4 bỏ LA trước DT (`a2`/`a3`, 27/27 R50) lưu tại [archive/results/mobihet-pre-dt/](../../archive/results/mobihet-pre-dt/README.md) (bảng [10k-mixed-10k-compute.csv](../../compute/results/10k-mixed-10k-compute.csv) còn giữ 3 dòng `mobihet` lịch sử `a3` cạnh 15/15 baseline g1).
Bản L4 còn LA (`mobihet_l4`) đã bị xóa khỏi `reports/`, `runs/` và ledger ngày 28/11 (`runs/mixed-10k/purge-mobihet-l4-20261128.log`).

## Đối chiếu với experiment

Hai runner giữ batch 64, cosine 50 round (LR 1e-3 → 1e-5), AdamW weight decay 1e-4, clip 1 và packing train 8.192 dòng
cho baseline hoặc 4.096 cho L4. Probe FLOP baseline dùng một client mỗi bước grouped (`group_rows` 64, đếm lại 06/12, đệm < 1 %; bản 4.096 cũ ở [archive/compute-g4096/10k-mixed-10k-compute-g4096.csv](../../archive/compute-g4096/10k-mixed-10k-compute-g4096.csv)). Ba case giữ tập backbone tương ứng.
Đối chiếu config L4 Case2 seed 42 cho thấy 52 khóa HP chung khớp từng giá trị. Config 10k ghi thêm `eval_rows=32768`.
Các lượt 10k ở đây gồm L4 đầy đủ và năm baseline dị thể. So với L4 đầy đủ cùng case/seed của experiment khi đánh giá thay đổi quy mô.
A1–A4 ở experiment phục vụ phép so sánh ablation trong cùng phân hoạch.
Các lượt V2X-HtFL lỗi health gate và các lượt dừng dưới R50 vắng trong bảng so sánh R50.
V2X-HtFL a4 ở Case1/3 dùng AMP loss scale 1024 cho CNN-BiGRU-Attention. Revision a3 10k và a2
5k dùng 4096. Khi so V2X-HtFL giữa hai quy mô, ghi rõ khác biệt này và chỉ diễn giải hiệu ứng
phân hoạch riêng khi hai bên dùng cùng precision policy.

## Kaggle

[Builder](../../scripts/build_mixed_fl.py) tạo notebook private 2×T4 với source, SHA-256 của bảng gán và hợp đồng dữ liệu đã khóa.
Notebook huấn luyện kiểm tra GPU, compile và resume R1 → R2 trên panel nhỏ trước khi chạy đủ 10.003 client.
Một lượt có thể đi qua nhiều phiên Kaggle. Phiên tiếp theo kiểm hash của hai checkpoint rank và lịch sử đã ghi trước khi
khôi phục. [Auditor](../../scripts/audit_mixed_10k.py) đối chiếu metric với confusion matrix, số mẫu test từng client,
bảng gán, nguồn và biên checkpoint trước khi ghi kết quả R50.

## Chi phí tính toán

Mỗi case × phương pháp có một notebook đếm seed 42, tổng 18 notebook.
Mỗi case chọn cùng 200 client cho cả sáu phương pháp, theo backbone và 10 tầng kích thước train.
Dùng ATen eager như repo experiment để đếm hai round trên train + val, giữ lịch cosine 50 round.
Count mode miễn riêng ngưỡng AMP skip < 1% (owner 28/11; finite loss và applied steps vẫn kiểm): bước bị skip vẫn chạy
forward/backward. Chỉ MobiHet Case3 chạm ngưỡng (BERT 3,99% ở R2 trên panel 200); training full-data giữ nguyên gate.
Bảng lưu FLOP theo công thức, ước lượng phép tính số học và thao tác phần tử ở các cột riêng. Evaluation được ghi riêng.
Tổng panel R50 = bootstrap + R1 + 49 × R2. Bảng dùng số nguyên Python khi nhân tỷ lệ quy mô để tránh tràn int64. Ước lượng cho 10.003 client nhân thêm tỷ lệ số dòng train + val của toàn bộ
dataset trên panel. Padding, phần việc server cố định và chính sách synthetic theo giai đoạn của L4 ảnh hưởng sai số
ngoại suy. Cột ước lượng dùng để đối chiếu quy mô, còn trace R1/R2 cung cấp số đếm trực tiếp.

## Chi phí truyền thông

Tính uplink, downlink và bootstrap theo byte của payload mô phỏng client–server. Downlink tính một bản cho mỗi client nhận.
FedProto, FedTGP, TinyProto và V2X-HtFL tính uplink theo số lớp hiện diện ở từng client trên train + val.
FedProto cộng 4 byte cho số mẫu của mỗi lớp. TinyProto đếm 13 tọa độ FP32 trên mỗi prototype.
pFedES đếm 1.404 byte của proxy FP32 mỗi chiều trên mỗi client mỗi round, tương đương 1.404.421.200 byte cho R50.
[CSV chi phí truyền thông của năm baseline](../../results/communication/10k-mixed-10k-communication.csv) chứa toàn bộ ba case,
gộp theo case và theo backbone. Script [tính lại từ dataset Kaggle](../../scripts/communication_budget_10k.py)
kiểm hash bốn sidecar và đối chiếu số mẫu train, val của từng client trước khi ghi bảng.
MobiHet không tính trước được: byte đo mỗi round trên mọi xe (`bytes_up`, `bytes_down`), cộng bootstrap một lần.
CSV có một dòng `mobihet,all` mỗi case (trung bình các seed đã audit; `total_B_R50` gồm bootstrap), sinh bằng
`scripts/sync_mixed_10k_reports.py`; số từng seed ở cột `comm_*` của [kết quả R50](../../results/10k-mixed-10k-results.csv).
MobiHet đọc độ dài packet đã mã hóa ở bootstrap và từng round. Kết quả loại chi phí chấm điểm, checkpoint, Kaggle và W&B.

[Tiến độ và kết quả](../operations/continue.md#mixed-case-10003-client)
