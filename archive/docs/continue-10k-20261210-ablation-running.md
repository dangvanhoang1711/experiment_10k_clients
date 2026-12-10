# Bàn giao VeReMi 10k — 10/12/2026 07:30 (+07): baseline + MobiHet DT HOÀN TẤT; ablation G0/NB/NC 74/81 PASS, driver DỪNG (owner tắt máy)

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

### Trạng thái 10/12 07:30 — driver ĐÃ DỪNG để owner tắt máy

- **74/81 PASS R50 + backup Release** (biên nhận `runs/mobihet-dtabl-10k-20261208/release-receipts/`). Đủ: dagsnet, tabm, sae, mlp, mixed-case2, mixed-case3 (mỗi kịch bản 9/9); bert G0/NC; cnn G0/NC/NB s41/s43; mixed1 G0; mixed1 NB s41; mixed1 NC s43; bert NB s43.
- **Còn 7 ô** (mọi ô đã có kernel, không ô nào chờ push):

  | ô | phiên mới nhất | Kaggle lúc dừng | phiên chạy từ |
  |---|---|---|---|
  | bert NB s41 | s3 `hngc31256/ursa-dune2/1` (chéo) | RUNNING | R44 |
  | bert NB s42 | s2 `dangthiet/iron-oriel/1` | COMPLETE; pull xong, backup `10k-bert-nb-s42-r050` dừng trước khi ghi biên nhận (driver tự làm lại; part đã upload được xác nhận, không upload lại) | R36 |
  | cnn NB s42 | s3 `qwerasdf3004/thyme-cloister/1` (chéo) | COMPLETE, pull dở | R47 |
  | mixed1 NB s42 | s2 `sonlebaodac/nickel-uplift/1` | COMPLETE, pull dở | R39 |
  | mixed1 NB s43 | s3 `qwerasdf3004/vale-esplanade/1` (chéo) | RUNNING | R45 |
  | mixed1 NC s41 | s2 `nguynkhacao/plum-wynd/1` (chéo) | COMPLETE | R16 (9,7 h, có thể cần phiên 3) |
  | mixed1 NC s42 | s2 `minhtriethihi/rook-aqueduct/1` (chéo) | COMPLETE, pull dở | R14 (7,9 h, **chắc chắn cần phiên 3**) |

  Sau boot chạy lại driver là đủ: pull nối tiếp file `.part`/`.segK`, audit, backup idempotent (part đã lên Release không upload lại), nối phiên tự động.
- **Chạy lại sau boot** (từ repo root; `collect_count.py` đã xong 27/27, không chạy lại):
  ```
  PY=~/Tools/miniconda3/envs/nckh/bin/python
  nohup $PY runs/mobihet-dtabl-10k-20261208/driver.py loop >> runs/mobihet-dtabl-10k-20261208/driver.log 2>&1 &
  ```
  Trước khi chạy: ORICO mount (`/run/media/odixe/ORICO`), **bật VPN Cloudflare WARP**. Kiểm: `ps -eo pid,args | grep "[d]river.p[y] loop"`. Dừng: `kill <PID>` đúng PID.
  **Trước khi tắt máy:** dừng driver, `sync`, `udisksctl unmount -b /dev/sda2` (09/12 tắt máy khi chưa unmount → file pull dở hỏng; [lessons](../../docs/operations/lessons.md)).
  Trạng thái sống từng ô: `kernel_registry.py active --refresh --json --kind all` ghép với `submissions.json`/`collection.json` (`driver.py plan` chỉ đọc ledger).
- **Cấu hình driver hiện tại (10/12):** pull `DTABL_PULL_WORKERS=4` kernel × `DTABL_PULL_JOBS=8` file × `DTABL_PULL_SEGMENTS=8` đoạn Range (file ≥ 256 MiB); staging backup trên NVMe `~/.cache/dtabl-staging` (`DTABL_STAGING`), upload 4 part song song.
  Bench qua WARP: 1 stream 7,5 MiB/s, 8 stream 55 MiB/s (trần); upload 20–30 MiB/s. Staging trên ORICO làm ổ bão hòa (~4 MB/s ghi, `w_await` ~450 ms) → đã dời sang NVMe; sau đó ORICO ghi ~16 MB/s, `w_await` ~31 ms.
- **Nối phiên** (owner 09/12): chéo account được phép, **không chờ reset quota**; ô dài/phiên nối ưu tiên HIGH, ô ngắn ưu tiên LOW. 10/12 đã nối chéo: mixed1 G0 s43, mixed1 NC s41/s42/s43, cnn NB s42 (lần 2), bert NB s41 (lần 2), mixed1 NB s43 (lần 2).
- **Sự cố ORICO 09/12** (xong): `iamabighotdog/nutmeg-outpost/1` hỏng do unmount bẩn → dời sang `.../nutmeg-outpost/1.corrupt-20261209` (**có thể xóa**), pull lại, PASS, backup kiểm CRC OK. Owner đã `fsck.exfat` (clean).
  Kiểm Release tải về (SHA + CRC zip) OK: mixed1 G0 s41, mixed1 NB s42 R38, bert NC s41, dagsnet NB s43 `state.pt`; **chưa kiểm**: dagsnet NB s43 `state_rank1.pt`, dagsnet NB s41, s42 (file pull trước lúc tắt máy, nhưng 276/278 `.pt` local cùng đợt đều CRC OK). Script: scratchpad `tools/relcheck.py` (làm việc trên `~/.cache`, không dùng `/tmp` vì là tmpfs 7,7 GB).
- Dòng "Authentication required to call the Kaggle API" lặp trong `driver.log` nhưng không làm hỏng việc nào; chưa rõ nguồn.

### Chi phí (cập nhật 10/12 07:30)

- Hồ sơ run: 398 (324 baseline + 74 ablation, `results/<kịch bản>/runs/mobihet_<arm>-s<seed>/`). `build_run_dossiers.py` có `load_ablation_rounds()` (ghép `rounds.jsonl` phiên cha + con; đã kiểm mixed1 NB s41: 37 + 50 → đủ R1–R50).
- Per-round compute ablation **27/27** (trace `compute/raw/<kịch bản>-<arm>-g1.count.json`); per-round communication **74/81 seed**. Mọi dòng baseline không đổi (đã diff).
- [ablation/cost-estimate.csv](../../ablation/cost-estimate.csv): đủ 27 ô; compute đo 27/27, byte đo 74/81 seed, phần còn lại ước tính (cột `*_basis`). 7 FLOP ước tính trước đó lệch −1,8…+0,7% so với số đo sau.
  G0 ≈ 0,012–0,021 MB/client, NB ≈ 0,323–0,332, NC 2,185; R50 compute so DT: G0 ×0,75–0,86, NB ×1,63–1,75, NC ×1,00.
- Chuỗi cập nhật sau mỗi đợt PASS: `report.py` → `scripts/build_run_dossiers.py` → `compute/src/build_per_round_costs.py --repo . --is-10k` → `runs/mobihet-dtabl-10k-20261208/estimate_costs.py`.

### Việc tay cho owner

- Sau boot: mount ORICO, **bật VPN Cloudflare WARP**, chạy lại driver (lệnh trên, hoặc nhờ agent).
- (Tùy) `sudo fstrim -v /run/media/odixe/ORICO` nếu ORICO lại ghi chậm (chưa thử).

### Việc tiếp

1. Chạy driver tới 81/81 PASS + backup (7 ô trên). Mỗi đợt PASS chạy chuỗi cập nhật chi phí.
2. Kiểm nốt Release dagsnet NB s41/s42/s43 (`relcheck.py`).
3. Cuối đợt: checkpoint vào `docs/operations/checkpoint-inventory.csv` (để hồ sơ ablation hết `missing_fields`), chạy lại `build_run_dossiers.py`, viết lại `ablation/README.md` (kết quả + chi phí), cập nhật `CONTEXT.md`, `backup.md`, `releases.csv`; xóa `nutmeg-outpost/1.corrupt-20261209` và `~/.cache/dtabl-staging` nếu rỗng.
4. Git: chưa commit (skill `kaggle-push`, `pull_kernel_output.py --segments`, AGENTS, LESSONS/lessons, `runs/mobihet-dtabl-10k-20261208/`, `ablation/*`, `compute/raw/*-g1.count.json`, `results/*/runs/mobihet_*`, per-round CSV, `scripts/build_run_dossiers.py`). Chỉ commit khi owner yêu cầu.

### Bẫy đã gặp

Chi tiết trong [lessons vận hành](../../docs/operations/lessons.md) và [LESSONS](../../LESSONS.md).
- Audit chung so `hp` với `MOBIHET_HP` mặc định, nên báo FAILED giả. Phải dùng `effective_hp`.
- Push bị Kaggle từ chối vì account đã có 2 GPU session của project khác. Driver ghi `PUSH_REFUSED`, đổi account và xóa thư mục notebook.
- `exists()` chỉ đọc dòng cuối của output. Driver dùng `missing()` thay thế.
- Danh sách từ ghép slug đã mở rộng một lần vì bị dùng hết.

## Đã chốt

- Mixed **45/45** baseline R50 (+ 9 MobiHet L4 trong archive), đủ hai rank trên Release. [Bảng theo kịch bản](../../results/README.md) · [Sổ backup](../../docs/operations/backup.md).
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

