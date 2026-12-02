# Single-model 10k: byte, FLOP và MobiHet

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
- Kết quả: [10k-single-model-communication.csv](../../reports/10k-single-model-communication.csv) (mean ± SD theo ô),
  [per-run](../../reports/10k-single-model-communication-per-run.csv). Phạm vi baseline giữ 245 run / 83 ô.
  Thêm 18 MobiHet R50 đã audit, tổng 263 run / 89 ô.

## FLOP

- Queue [single_10k_count.py](../../scripts/compute/single_10k_count.py) = port `run_queue.py` của 5k: 6 backbone × 14 phương pháp
  + MobiHet (6), seed 42, `group_rows=4096`, 2 round eager, lịch cosine 50 round. CANPerFL: FedAvg R1 đổi nhãn R50 làm init,
  đếm 10 epoch fine-tune (`r1 + 9·r2`) cộng FedAvg R50.
- Panel 200 client: quy tắc probe mixed với một nhóm (sắp theo dòng train+val, 10 tầng, 20 client/tầng, `default_rng(7)`).
  Harness `total_compute.py --clients` ép panel vào `fl.Env` như `apply_panel` của 5k; load dữ liệu trong Env là pha `preprocessing`.
- Notebook [build_single_10k_count.py](../../scripts/compute/build_single_10k_count.py): source nhúng có SHA-256, npy chỉ cho panel,
  mỗi GPU một worker. Audit + bảng [report_single_10k_count.py](../../scripts/compute/report_single_10k_count.py):
  `panel R50 = bootstrap + R1 + 49·R2`, preprocessing và eval cột riêng, ×FedAvg, ước lượng 10k = panel × dòng toàn bộ / dòng panel.
- Mô phỏng local trước push: MLP FedAvg/CANPerFL/V2X, DAGSNet NILM, BERT FedAvg/LwFedNIDS, MLP MobiHet đếm được;
  BERT MobiHet OOM 4 GB local (đếm trên T4 như 5k).
- 29/11: 90/90 trace audit PASS. Notebook c1 thiếu `bert/scripts/run_t3.py` trong source nhúng nên `bert-mobihet` lỗi.
  Builder đã thêm file. Bản c2 chỉ chạy `bert-mobihet`, COMPLETE và audit lúc 17:58 (+07).

## MobiHet single-model

- Code như 5k: DAGSNet/CNN-BiGRU/MLP/TabM/SAE `scripts/run_fl.py --method mobihet_l4 --compile`; FeatureBERT
  `bert/scripts/run_t3.py --method mobihet_budget` với `bert/methods/mobihet_budget.py` = bản `../mobihet` có `la_mode`
  (SHA `3c18cc34…`, như builder BERT 5k). Chuỗi `mobihet_*` của `bert/` trùng byte snapshot FeatureBERT-L4 5k.
- hp `MOBIHET_HP` (`scripts/run_mixed_fl.py`, test khóa bằng 5k) + seed; `run_fl.py` nhận giá trị chuỗi trần (`_val`, như 5k).
- Builder [build_mobihet_single_10k.py](../../scripts/build_mobihet_single_10k.py); vận hành
  [mobihet_single_10k.py](../../scripts/mobihet_single_10k.py) (launch, collect, audit R50 từ CM, nối cùng owner ≥ 15 phút).
- Smoke local trên panel 200: MLP R1→R3 có resume, BERT R1→R2; compile gate PASS.
- Lưu resume state: `--save-every 5`, riêng DAGSNet `--save-every 0` (chỉ khi dừng budget hoặc R50). State DAGSNet 10k = 7,5 GiB/rank;
  attempt 1 chết ENOSPC khi ghi R10 (2 bản R5 + `.tmp` = 19,5 GiB `/kaggle/working`). Attempt 2 chạy lại từ R1 (slug `-a2`,
  `launch --retry-failed`); source/hp/lịch không đổi, chỉ đổi tần suất lưu.
- Kết quả R50 và CSV 10 metric từ CM ở [bảng MobiHet](../../reports/10k-single-model-mobihet.md).
  Audit BERT dựa vào source pull theo exact version và hash hợp đồng cache đã kiểm trong notebook. Config BERT đời đầu thiếu `dataset_sha256`.
