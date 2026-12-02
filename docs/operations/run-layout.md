# Cấu trúc run 10k

Tầng kịch bản theo bố cục repo 5k. Mỗi thư mục trong [experiments](../../experiments/README.md)
có `README.md`, `results.csv` và `compute.csv`. Kết quả lưu phương pháp, seed, view,
round cuối, 10 metric và exact ref. Bảng FLOP lưu nguồn probe riêng. Sinh lại với
`python scripts/experiments_status.py` sau khi collect và audit.

## Output trên đĩa

Single baseline dùng `runs/single-10k-cost/artifacts/<owner>/<kernel>/v<version>/<output>/`.
MobiHet single dùng `runs/mobihet-single-10k/kaggle/<owner>/<kernel>/v<version>/`.
Một số baseline bổ sung có tên thư mục theo bản ZIP đã audit. Bảng kết quả ghi exact ref
để tra nguồn chung giữa các đợt. Các đợt replay mixed dùng cây bên dưới và giữ
ledger điều phối riêng tại `runs/mixed-10k/checkpoint-replay-20261130/`.

```text
runs/mixed-10k/
  case{1,2,3}/
    <method>/seed-<seed>/<training|probe|flops>/
      <owner>/<kernel>/v<version>/
        experiment_manifest.json
        source_manifest.json
        clients.parquet
        training/                 # Output training của exact version
        smoke/                    # Output smoke nếu đã tải
        flops.json                # Output đo FLOP nếu có
  pulls/<owner>/<kernel>/v<version>  # Liên kết tương thích
  submissions.json
  collection.json
```

`case1`, `case2` và `case3` là các thư mục kịch bản. Phương pháp, seed và vai trò
tách các loại run trong từng kịch bản. Giữ nguyên cây output của Kaggle trong mỗi exact
version, kể cả run lỗi, pilot hoặc phiên chưa đủ round. Xem trạng thái audit trong
`collection.json` và nguồn của từng lần nối trong `submissions.json`. Dữ liệu đầu vào,
ledger, log điều phối và báo cáo gộp dùng chung ở cấp `runs/mixed-10k/`.

### Checkpoint trên DVC

Mỗi chuỗi training dùng **một thư mục** dưới
`artifacts/mixed-10k-checkpoints/<case>/<method>/seed-<seed>/<run-id>/`.
Lấy `run-id` từ exact version khởi đầu, ví dụ `<owner>--<kernel>--v1`.
Các phiên nối thuộc cùng chuỗi lưu dưới `<owner>/<kernel>/v<version>/training/`
trong thư mục đó. Run khởi động lại từ R0 có `run-id` riêng.

- Gom tất cả checkpoint hoàn chỉnh còn giữ của chuỗi vào thư mục này. Giữ tên
  `checkpoint-rNNN/state_rank{0,1}.pt` và receipt tương ứng cho từng biên, cùng config,
  history, confusion matrix cần để resume và source/experiment manifest của phiên.
- Kiểm SHA-256 hai shard theo receipt, fingerprint và lineage trước `dvc add <thư-mục-run>`.
  Khi bổ sung phiên vào thư mục đã track, kiểm đủ file của manifest cũ trước,
  rồi `dvc push <thư-mục-run>.dvc` và `dvc status -c <thư-mục-run>.dvc`.
- Runner hiện giữ checkpoint đã commit mới nhất mỗi phiên Kaggle. Biên cũ chỉ còn
  nếu đã được thu trước đó. Kiểm hai shard để xác nhận có thể resume.
- Đợt 25/11 nén riêng shard lớn thành `state_rankN.pt.zst` trong thư mục round.
  Sau `dvc pull`, giải nén sang cây output phục hồi và đối chiếu SHA-256 gốc
  trong `checkpoint-backup.json` và receipt trước khi resume.

[Sổ backup](backup.md) lưu các bản đã push. [Bàn giao](continue.md) lưu trạng thái hiện hành.
