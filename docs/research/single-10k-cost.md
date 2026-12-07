# Single-model 10k: byte và FLOP

Owner 29/11/2026: đo FLOP + byte cho các run single-model đã có kết quả theo cách của repo `../experiment` (không dùng lại số 5k),
và bổ sung MobiHet (L4 bỏ LA) cho 6 backbone × seed 41/42/43.

## Byte truyền thông

- Script [single_10k_communication.py](../../scripts/single_10k_communication.py), quy ước của
  `../experiment/artifacts/communication-budget` (payload mô phỏng, không phải traffic mạng; download tính một bản mỗi client nhận;
  loại chấm điểm, checkpoint, log). Mỗi run tính từ `config.json` + `rounds.jsonl` của chính nó.
- Công thức: họ dense `K·R·4(P+B)` lên và xuống (AFPHA `+4K(R−1)` μ_i); LwFedNIDS `K·R·4(P′+B′)`; PerFed-SKD `4(P+B)·Σ_r n_sel,r + 4K(R−1)`;
  pFedES `K·R·1.404`; FedProto/FedTGP/TinyProto/V2X-HtFL lên `R·N_p·b_lớp`, xuống `K·R·4·16·d` (TinyProto `s = ⌈d/10⌉`);
  CANPerFL `K·4(P+B)` một lần (θ⁵⁰), pha FedAvg ghi riêng ở cột attributed; MobiHet đo `K·Σ bytes_up + K·Σ bytes_down + K·bootstrap`.
- `N_p = 106.975` cặp (client, lớp) có dòng train+val, đọc từ dataset zip đã khóa (`class_support`), khớp CSV mixed.
- Kiểm: rounds liền 1..R; `P,B` dựng lại model trên CPU bằng `Layout(cfg)` (V2X-HtFL cộng projection chuẩn hóa trọng số `d² + 2d`);
  `payload = 4(P+B)` cho họ dense; tính tay DAGSNet FedAvg `2·10.003·50·1.594.688` và FedProto khớp.
- Lệch có ghi chú: `payload_bytes.up` của V2X-HtFL cộng 4 B count/lớp nhưng server chỉ nhận prototype (`fedtgp._gather`): tính `4d`
  như audit 5k. Bootstrap uplink MobiHet dùng hằng `SPARSE_HIST_UP_MEAN = 73.847 B` đo trên 5.343 xe của 5k (như mixed 10k).
- Kết quả: [10k-single-model-communication.csv](../../results/communication/10k-single-model-communication.csv) (mean ± SD theo ô),
  [per-run](../../results/communication/10k-single-model-communication-per-run.csv). Phạm vi baseline giữ 245 run / 83 ô.
  Thêm 18 MobiHet R50 đã audit, tổng 263 run / 89 ô.

## FLOP

- Queue [single_10k_count.py](../../compute/src/single_10k_count.py) = port `run_queue.py` của 5k: 6 backbone × 14 phương pháp
  + MobiHet (6), seed 42, `group_rows=4096`, 2 round eager, lịch cosine 50 round. CANPerFL: FedAvg R1 đổi nhãn R50 làm init,
  đếm 10 epoch fine-tune (`r1 + 9·r2`) cộng FedAvg R50.
- Panel 200 client: quy tắc probe mixed với một nhóm (sắp theo dòng train+val, 10 tầng, 20 client/tầng, `default_rng(7)`).
  Harness `total_compute.py --clients` ép panel vào `fl.Env` như `apply_panel` của 5k; load dữ liệu trong Env là pha `preprocessing`.
- Notebook [build_single_10k_count.py](../../compute/src/build_single_10k_count.py): source nhúng có SHA-256, npy chỉ cho panel,
  mỗi GPU một worker. Audit + bảng [report_single_10k_count.py](../../compute/src/report_single_10k_count.py):
  `panel R50 = bootstrap + R1 + 49·R2`, preprocessing và eval cột riêng, ×FedAvg, ước lượng 10k = panel × dòng toàn bộ / dòng panel.
- Mô phỏng local trước push: MLP FedAvg/CANPerFL/V2X, DAGSNet NILM, BERT FedAvg/LwFedNIDS, MLP MobiHet đếm được;
  BERT MobiHet OOM 4 GB local (đếm trên T4 như 5k).
- 29/11: 90/90 trace audit PASS. Notebook c1 thiếu `bert/scripts/run_t3.py` trong source nhúng nên `bert-mobihet` lỗi.
  Builder đã thêm file. Bản c2 chỉ chạy `bert-mobihet`, COMPLETE và audit lúc 17:58 (+07).

[Hồ sơ MobiHet L4 trước DT](../../archive/results/mobihet-pre-dt/README.md) giữ kết quả và hướng dẫn tái lập.

## MobiHet DT

**Kết quả đủ 27/27 R50 đã audit (9 kịch bản × 3 seed, 06/12).** Checkpoint R50 của cả 27 ô VERIFIED trên Release
`checkpoints-10k-mobihet-dt-v1`.

| Kịch bản | View | Accuracy (TB 3 seed) | F1 macro (TB 3 seed) |
|---|---|---:|---:|
| dagsnet | private | 0.9387 | 0.9320 |
| bert | private | 0.9567 | 0.9497 |
| cnn-bigru-attention | private | 0.9268 | 0.8888 |
| tabm | private | 0.9384 | 0.9143 |
| sae | private | 0.8763 | 0.7921 |
| mlp | private | 0.9459 | 0.9300 |
| mixed-case1 | client | 0.9419 | 0.9244 |
| mixed-case2 | client | 0.9396 | 0.9199 |
| mixed-case3 | client | 0.9407 | 0.9224 |

Byte truyền thông là trung bình ba seed, tính bootstrap và payload hai chiều trong 50 round.
FLOP g1 dùng source frozen của seed 42, panel 200 subclient và đếm eager trên Kaggle 2×T4.
Chi phí R50 bằng bootstrap + R1 + 49 × R2, tách preprocessing và evaluation. CSV có thêm ước lượng toàn 10k theo tỷ lệ số dòng train.

FLOP dưới đây đo theo cấu hình chung **g1** (`group_rows=64`, panel 200, seed 42, R50 = bootstrap + R1 + 49×R2, đệm 0,47–0,62%) cho đủ 9 kịch bản. Bản cũ g4096 đã lưu tại [archive/compute-g4096/10k-mobihet-dt-compute-g4096.csv](../../archive/compute-g4096/10k-mobihet-dt-compute-g4096.csv). Còn 1 ô `so đối chứng` (`cnn-bigru-attention`) chờ baseline FedAvg g1.

| Kịch bản | TFLOP R50 trên panel | So đối chứng | kB/subclient R50 |
|---|---:|---:|---:|
| dagsnet | 697.481 | 1.161× FedAvg | 323.55 |
| bert | 2113.803 | 1.162× FedAvg | 327.65 |
| cnn-bigru-attention | 1271.607 | chờ FedAvg g1 | 330.10 |
| tabm | 5.347 | 1.210× FedAvg | 331.13 |
| sae | 1.436 | 1.345× FedAvg | 332.05 |
| mlp | 2.099 | 1.281× FedAvg | 329.86 |
| mixed-case1 | 1252.297 | 1.221× FedProto | 327.60 |
| mixed-case2 | 6.937 | 1.231× FedProto | 330.35 |
| mixed-case3 | 748.302 | 1.252× FedProto | 329.23 |

[CSV FLOP](../../compute/results/10k-mobihet-dt-compute.csv) · [CSV payload](../../results/mobihet/communication.csv) ·
[CSV 10 metric](../../results/mobihet/results.csv).
