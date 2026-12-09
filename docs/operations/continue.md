# Bàn giao VeReMi 10k — 08/12/2026 23:45 (+07): baseline + MobiHet DT HOÀN TẤT; ablation G0/NB/NC ĐANG CHẠY

Trạng thái chung 5k + 10k: **[bàn giao chung](../../../experiment/docs/operations/continue.md)**. Việc sống duy nhất: ablation 10k bên dưới.
Lịch sử đến 05/12: [snapshot trước khi rút gọn](../../archive/docs/continue-10k-20261205-before-cleanup.md) · [đến 29/11](../../archive/docs/continue-10k-20261129.md).

## Đã chốt 09/12 (cấu trúc, compute/comm per-round & Drive)

- Push toàn bộ trace profiler gốc g1 vào `compute/raw/` (`b74a198`: 106 `*.count.json` + 17 `mixed-baselines/*/flops.json` + `experiment_manifest.json`).
- Đồng nhất cấu trúc với 5k (`e013cf3`): xóa `CLAUDE.md`, dời `results/artifacts/` → `artifacts/10k-results/`, `results/{communication,mixed-model-v1,10k-*}` → `archive/results-legacy/`, thêm `results/scenarios.json`, `compute/README.md`, commit `ablation/{results.csv,communication.csv}` và `compute/results/10k-mobihet-ablation-compute.csv`.
- Dựng bảng per-round full-client 10.003 client (`d84ac7b`): `compute/results/per-round-compute.csv` (sửa lỗi `Server GFLOPs = 0`/`Unattributed`, mixed scale theo trọng số backbone, đo trực tiếp full-scale server `FedTGP`/`V2X-HtFL` tại `N_p = 106.975` bằng `compute/src/measure_server_fullscale.py` → `compute/raw/server-fullscale-measured.json`), `results/per-round-communication-{summary,seeds}.csv`.
- Cập nhật Drive (`1AHt-h76DmJIgqMSqgzP2pvSXqT2FZ0jR`): `10k - 03. Compute` + 2 file 9-sheet `10k - 04. Per-round Compute` & `10k - 05. Per-round Communication`.

## Ablation MobiHet DT 10k (G0 / NB / NC) — đang chạy, bắt đầu 08/12

Phạm vi (owner 08/12):
- 81 ô gồm 9 kịch bản × 3 arm × seed 41/42/43, cấu hình như ablation 5k.
- Account ít bị QUEUED chạy kịch bản dài (dagsnet, bert, cnn-bigru-attention, mixed-case1/3). 14 account "LOW" chạy kịch bản ngắn (tabm, sae, mlp, mixed-case2).
- Pull đủ mọi file state của từng phiên. Model nhỏ có thêm snapshot mỗi 5 round. Bỏ `inductor-cache.tar`.
- Sau khi pull thì backup lên GitHub Release `checkpoints-10k-mobihet-ablation-{g0,nb,nc}-v1`, kiểm SHA rồi xóa `.pt` local.

Code và ledger: [`runs/mobihet-dtabl-10k-20261208/`](../../runs/mobihet-dtabl-10k-20261208/).

| file | việc |
|---|---|
| `driver.py loop` | push theo tier, collect, audit (`effective_hp(arm)`), backup Release, nối phiên |
| `build_abl.py` | sinh notebook single/mixed + `KEEP_STATE_SNAPSHOTS` |
| `collect_count.py` | FLOP g1: pull trace đếm, tự push đếm G0/NC, ghi `compute/results/10k-mobihet-ablation-compute.csv` |
| `build_count_abl.py` | sinh notebook đếm FLOP (panel 200 client, `group_rows` 64) |
| `report.py` | `ablation/results.csv` + `ablation/communication.csv` từ run PASS R50 |
| `submissions.json`, `collection.json`, `count-submissions.json`, `release-receipts/`, `driver.log`, `collect_count.log` | ledger, log |

### Đang chạy (23:45)

- Hai tiến trình local nền: `driver.py loop` (PID 28385) và `collect_count.py` (PID 6090), chạy lại 09/12 tối sau reboot 17:34 (driver chết từ 11:10). Pull 4 kernel × 8 luồng ([lessons](lessons.md)).
  Owner 09/12:
  - nối phiên **chéo account** được phép, để xong trong tuần;
  - ô ngắn push lên mọi account HIGH hoặc LOW; bỏ luật "chỉ HIGH" cho các ô bị xóa đêm 08/12;
  - ô dài và phiên nối ưu tiên HIGH; khi HIGH không còn account đủ quota thì dùng LOW (owner 09/12 10:50). Ô ngắn ưu tiên LOW.
  Cách nối chéo: [lessons](lessons.md).
  Cả hai chạy lại lúc 09/12 08:54–09:25, sau khi máy tắt 00:08–08:25.
  Từ 09:25 driver chạy đồng thời: 4 kernel pull/audit/backup cùng lúc, kèm một luồng push ưu tiên nối phiên trước khi push ô mới.
  Khởi động bằng `~/Tools/miniconda3/envs/nckh/bin/python` (sau boot PATH không có `python`).
  Ghi vào registry tag `experiment_10k_clients:dtabl-10k` và `experiment_10k_clients:dtabl-10k-flops`.
  Kiểm: `ps -eo pid,args | grep "[p]ython runs/mobihet-dtabl"`.
  Dừng: `kill <PID>` theo đúng PID; **không** dùng `pkill -f`, vì nó khớp cả shell đang gõ lệnh và tự kill shell đó.
- **Owner 08/12 khoảng 23:10:** đã xóa 19 kernel QUEUED trên các account ưu tiên thấp (15 train, 4 đếm FLOP).
  Cả 19 đã kiểm `denied` và có event CANCELLED trong registry. Entry lưu ở `cancelled.json` (trường `ledger` cho biết file gốc).
  - Ô train đã xóa chỉ được push lại lên account ưu tiên cao: `driver.py`, biến `moved`.
  - Kernel đếm FLOP push lại lên account cao: `collect_count.py`. Slug thêm hậu tố `2`; có cả NB. Mỗi arm chỉ push khi đủ 9 notebook seed 42 (NB và G0 phải chờ các ô seed 42 vừa xóa được push lại).
  - Account cao hết slot (Kaggle báo đã đủ 2 GPU session, `PUSH_REFUSED`): ô đó chờ lượt sau (owner: "push lại ở slot khác nếu còn chỗ, còn không thì để lượt sau").
- Kernel đếm còn giữ: `nlphk252/g0-g1count-bay` (RUNNING lúc xóa) và `fuocs2k6/nb-g1count-ash` (COMPLETE, đã tính).
- Còn chưa push 25 ô (đếm lúc 23:45):
  - 16 ô chỉ lên account cao: các ô vừa xóa chưa push lại, cộng cnn-bigru-attention NC s41/s42/s43.
  - 9 ô ngắn lên account thấp theo luật cũ: tabm NC s41/s42/s43, sae G0 s43, sae NC s41, mlp G0 s41, mlp NC s41/s42/s43.
  - Danh sách sống: chạy `todo` như trong `launch()`.

### Đã xong

- **12/81 PASS R50** (backup Release xong hoặc đang chờ thử lại):
  - mixed-case2 NB s41/s43
  - sae NB s41/s42
  - mlp NB s41/s42
  - mixed-case2 G0 s41/s42/s43
  - tabm G0 s41/s42
  - sae NC s42
  - cnn-bigru-attention NB s42 tới R22, đã backup, chờ driver nối phiên.
- **Byte:** `ablation/communication.csv`. G0 mixed2 19,3 kB/client. NB khoảng 329–332 kB/client, gần mức DT 10k (~327 kB).
- **FLOP NB seed 42**, so với DT 10k là 1,16× FedAvg; ở 5k, NB/DT là 2,02×:

  | kịch bản | TFLOP | × FedAvg | NB / DT |
  |---|---|---|---|
  | dagsnet | 1216,8 | 2,03× | 1,74× |
  | bert | 3699,4 | 2,03× | 1,75× |

  Mô phỏng local mixed2-NB cho 1,66× DT.

### Việc tay cho owner

- Không có. Ổ ORICO đã cắm lại lúc khoảng 23:08 ngày 08/12; driver đã pull bù các run bị dồn. Ổ phải luôn mount, vì driver và `report.py` cần nó.

### Việc tiếp

1. Giữ driver chạy cho tới khi 81/81 PASS R50 và đã backup.
   - Run nhiều phiên (NB bert/mixed1/dagsnet/mixed3/cnn, có thể G0 mixed1) được driver tự nối trên cùng owner khi quota ≥ 3h.
   - Account thiếu quota phải chờ quota reset ngày 12/12.
2. Sau mỗi đợt PASS, chạy `report.py`. Khi đủ 27 số FLOP, kiểm `compute/results/10k-mobihet-ablation-compute.csv`.
3. Cuối đợt:
   - thêm checkpoint vào `docs/operations/checkpoint-inventory.csv`;
   - kiểm lịch sử round;
   - chạy `scripts/build_run_dossiers.py` để tạo `results/<kịch bản>/runs/mobihet_<arm>-s<seed>/`;
   - viết lại `ablation/README.md`;
   - cập nhật `CONTEXT.md`, `backup.md` và `releases.csv`.
4. Git: chưa commit gì (skill `kaggle-push`, CLAUDE/AGENTS, LESSONS, `runs/mobihet-dtabl-10k-20261208/`, `ablation/*.csv`). Chỉ commit khi owner yêu cầu.

### Bẫy đã gặp

Chi tiết trong [lessons vận hành](lessons.md) và [LESSONS](../../LESSONS.md).
- Audit chung so `hp` với `MOBIHET_HP` mặc định, nên báo FAILED giả. Phải dùng `effective_hp`.
- Push bị Kaggle từ chối vì account đã có 2 GPU session của project khác. Driver ghi `PUSH_REFUSED`, đổi account và xóa thư mục notebook.
- `exists()` chỉ đọc dòng cuối của output. Driver dùng `missing()` thay thế.
- Danh sách từ ghép slug đã mở rộng một lần vì bị dùng hết.

## Đã chốt

- Mixed **45/45** baseline R50 (+ 9 MobiHet L4 trong archive), đủ hai rank trên Release. [Bảng theo kịch bản](../../results/README.md) · [Sổ backup](backup.md).
- Single-model baseline **252/252** (BERT 42/42 chấm lại từ checkpoint R50 chính thức). [Bảng](../../results/10k-single-model-results.md) ·
  [Ref BERT chính thức](../../results/10k-bert-official-checkpoint-overrides.csv).
- MobiHet (phiên bản DT) **27/27 PASS R50**, checkpoint 27/27 VERIFIED. [CSV](../../results/mobihet/results.csv) · [Payload](../../results/mobihet/communication.csv).
- Checkpoint **333/333** ô chính thức VERIFIED; trung gian 23/24 (`teasel-causeway` LOST, chuỗi đã chạy lại).
- FLOP g1: **84/84** đơn model ([bảng](../../compute/results/10k-single-model-compute.csv)), **15/15** mixed ([bảng](../../compute/results/10k-mixed-10k-compute.csv)),
  **9/9** MobiHet DT đủ tỷ số `× FedAvg` ([bảng](../../compute/results/10k-mobihet-dt-compute.csv), `cnn-bigru-attention = 1.162034`).
- Payload 270/270 lượt / 90/90 dòng ([results/communication/](../../results/communication/)). Lịch sử 50 round 9/9 kịch bản: 324/324 round cuối khớp bảng (08/12 sửa nguồn 5 ô, `scripts/fix_rounds_zips_dec08.py`).
- Hồ sơ run 324/324, mỗi run đúng 5 file (`rounds.jsonl` trong Git, bỏ `log/`, owner 08/12). Release `results-10k-final` 13/13 asset verified; chỉ mục `docs/operations/releases.csv`.
- Cấu trúc thư mục đợt 3 xong (07/12, `7ca3520`). 08/12: link tài liệu BERT archive trỏ sang repo 5k (`../experiment/archive/docs/bert/`).

## Quyết định chờ owner

- Repo 10k vẫn **private**; public cần quét credential toàn bộ lịch sử trước.

## Dọn kernel local — 05/12 19:55

- `notebooks/` và `bert/notebooks/` (gitignored) chỉ giữ thư mục build của **15 kernel đang QUEUED/RUNNING** theo kernel registry
  (12 DT bổ sung, 3 BERT metric). 237 bản build đã xong hoặc đã bị thay (gồm `teasel-causeway`, bị `yarrow-causey` thay) chuyển vào
  `notebooks/_archive-20261205/` và `bert/notebooks/_archive-20261205/`, mỗi nơi có README liệt kê thư mục → exact kernel.
  Nối phiên mixed DT cần notebook cha: builder đọc thư mục cha, nên thư mục của kernel đang chạy phải ở nguyên chỗ.
- Kernel trên Kaggle **không bị xóa**: output/checkpoint của chúng vẫn là nguồn collect theo exact ref.
- `docs/research/results.md` (bảng 5k DAGSNet 04/11, chép nhầm sang repo này) → [archive](../../archive/docs/research/results-5k-dagsnet-20261104.md).

