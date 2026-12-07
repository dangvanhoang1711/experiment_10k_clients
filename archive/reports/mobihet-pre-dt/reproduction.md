# Tái lập MobiHet L4 single-model 10k

- Code như 5k: DAGSNet/CNN-BiGRU/MLP/TabM/SAE `scripts/run_fl.py --method mobihet_l4 --compile`; FeatureBERT
  `bert/scripts/run_t3.py --method mobihet_budget` với `bert/methods/mobihet_budget.py` = bản `../mobihet` có `la_mode`
  (SHA `3c18cc34…`, như builder BERT 5k). Chuỗi `mobihet_*` của `bert/` trùng byte snapshot FeatureBERT-L4 5k.
- hp `MOBIHET_HP` (`scripts/run_mixed_fl.py`, test khóa bằng 5k) + seed; `run_fl.py` nhận giá trị chuỗi trần (`_val`, như 5k).
- Builder [build_mobihet_single_10k.py](../../../scripts/build_mobihet_single_10k.py); vận hành
  [mobihet_single_10k.py](../../../scripts/mobihet_single_10k.py) (launch, collect, audit R50 từ CM, nối cùng owner ≥ 15 phút).
- Smoke local trên panel 200: MLP R1→R3 có resume, BERT R1→R2; compile gate PASS.
- Lưu resume state: `--save-every 5`, riêng DAGSNet `--save-every 0` (chỉ khi dừng budget hoặc R50). State DAGSNet 10k = 7,5 GiB/rank;
  attempt 1 chết ENOSPC khi ghi R10 (2 bản R5 + `.tmp` = 19,5 GiB `/kaggle/working`). Attempt 2 chạy lại từ R1 (slug `-a2`,
  `launch --retry-failed`); source/hp/lịch không đổi, chỉ đổi tần suất lưu.
- Kết quả R50 và CSV 10 metric từ CM ở [bảng MobiHet](10k-single-model-mobihet.md).
  Audit BERT dựa vào source pull theo exact version và hash hợp đồng cache đã kiểm trong notebook. Config BERT đời đầu thiếu `dataset_sha256`.
