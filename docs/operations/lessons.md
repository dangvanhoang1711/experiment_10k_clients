# Bài học vận hành MobiHet

- 05/12 slot/kernel: dùng kernel registry của skill kaggle-push (`kernel_registry.py slots|active|show`), không quét status hàng loạt (Kaggle chặn 404 mọi status). [Chi tiết](../../../experiment/docs/operations/lessons.md).

- 05/12: ghi metric BERT đã audit vào results/10k-single-model-supplement-results.csv trước khi sinh bảng thí nghiệm. Sửa trực tiếp results/bert/results.csv sẽ bị experiments_status.py ghi đè. Lưu các dòng bị thay trong archive/results/superseded-20261205.


- 05/12 BERT 10k eval R50. Upload NILM s43 đã xong nhưng ghi receipt lỗi vì `method` xuất hiện cả trong metadata đọc từ state và trong kwargs.
  Khi nối job, kiểm dataset `ready` và kích thước hai file remote trước khi tạo lại receipt nguyên tử. Notebook kiểm SHA-256 hai rank trước khi load.
  Chỉ đánh dấu kết quả hoàn tất khi có cả JSON và CM để tính lại 10 metric.

- 02/12 probe FLOP DT 10k sau reboot. Dùng `runs/single-10k-cost/dataset` và chạy `core.data.validate_root`
  trước khi dựng panel. Bản local `runs/mixed-10k/dataset` có `clients.parquet` cho audit nhưng thiếu `split.json`.
- 02/12 smoke MobiHet CUDA 10k: gọi thẳng mixed `Method.round(1)` với `grouped.TRAIN` mặc định dừng tại guard Q20,
  kể cả trên GPU có đủ bộ nhớ. Chạy `grouped.compile_all()` và `local.compile_gate` theo từng backbone như runner mixed
  trước R1, lưu artifact eager lỗi riêng. Lỗi này xảy ra trước optimizer step.
- 02/12 ORICO exFAT trả EPERM khi tạo symlink cho file upload nhỏ. Stage bằng file thường, giữ bản tải gốc tới khi GitHub xác minh SHA-256 và kích thước.

- 30/11 khôi phục DVC qua OneDrive. `rclone copyto` tải shard nhiều GB có thể vượt một giờ.
  Chạy tải và audit cùng trong job được giám sát, giữ tiến độ theo đoạn byte. File dở do tải song song
  có thể có lỗ, chỉ chốt sau khi đủ size, khớp MD5 DVC và SHA-256 gốc trong receipt.

- 30/11 probe 2×T4. Papermill dừng trước cell khi notebook có metadata GPU nhưng thiếu `kernelspec`.
  Giữ `kernelspec.name=python3` và `language_info` khi tạo probe; chỉ dùng account cho production sau khi kéo marker phần cứng PASS.

- 30/11 single-model MobiHet. BERT R50 báo `KeyError: dataset_sha256` ở verifier dù notebook đã kiểm mount/cache.
  Với artifact legacy này, đối chiếu notebook exact version, source manifest và hash hai file `core/data.py`,
  `knowledge/dataset_contract.json`. Xác minh marker R50 và CM từng client trước khi công bố. Backup kiểm load cả hai rank state và round.

- 29/11 single-model 10k. Mô phỏng cell notebook ở local (bỏ assert 2×T4, đổi `/kaggle`) bắt được thiếu file nhúng trước push:
  harness đếm FLOP import chuỗi `methods.mobihet_*` → cần `scripts/run_p21_recovery.py` dù job không phải MobiHet. MobiHet còn cần
  `MOBIHET_RECOVERY_DIR` và `--compile` (gate Q20; count mode tự cho qua). `run_fl.py` 10k cũ parse `--set` bằng `json.loads` nên hỏng
  với hp chuỗi trần (`arm=none`); đã thêm `_val` như 5k. Panel 20 client làm hỏng assert KM bootstrap (`km2_frac`): smoke MobiHet ≥ 200 client.
  `grep | tee` đệm dòng: đọc ledger thay vì log để biết tiến độ push.

- 22/11 repair notebook: inserting a provenance cell before the source-unpack cell
  caused NameError(Path) although AST validation passed. Metadata cells must import
  their own json/Path dependencies; execute such cells in an isolated namespace before
  push. Confirm early session logs, not just accepted/RUNNING. Preserve failed version
  receipt and wait for terminal status before repushing the same kernel.
  The embedded source cell contains strings from all scripts: substring searches for
  `budget =` can match the embed cell instead of the train cell. Match cell structure
  and assert embed < cache < smoke < production; AST checks alone do not verify order.

- 28/11 máy local. `SSLError: CERTIFICATE_VERIFY_FAILED self-signed certificate` lẻ tẻ trên mọi owner (status/pull UNKNOWN,
  hook token báo DEAD/API FAILED giả) = nhà mạng VNPT chèn trang gia hạn cước vào ~50% kết nối HTTPS (issuer `CN=my.vnpt.com.vn`,
  `curl http://neverssl.com` → 302 `giahan.vnpt.com.vn`). Kiểm `openssl s_client -connect api.kaggle.com:443 | openssl x509 -noout -issuer`
  vài lần trước khi nghi token/account. Không tắt verify TLS; owner gia hạn/đổi mạng rồi collect lại. Kernel Kaggle vẫn chạy bình thường.

- 24/11 mixed 10k. Sau reboot, state local có thể còn ghi `running` dù PID worker và supervisor đã mất.
  Kiểm boot time, PID và mtime ledger/log. Thu lại theo exact version và dùng lại receipt đã audit trước khi khôi phục dispatch.
  Kernel Kaggle tiếp tục chạy qua reboot máy local.

- 23/11 mixed 10k. Hai notebook nối chéo có 48/53 URL checkpoint làm source gửi qua SDK vượt 1 MiB, trả HTTP 400.
  Xác minh slug chưa có version, nén bundle source bằng gzip, kiểm SHA-256 từng file sau giải nén rồi push lại lên v1.
  Source runner và fingerprint giữ nguyên. URL output đúng version chỉ nằm trong notebook private/local `0600`.

- 21/11 private-repo import: old BERT notebook cloned its former standalone repo. Embed exact
  local source with SHA-256 manifest instead; test unpacked files, not only cell syntax. Windows
  snapshot names must use POSIX separators. Dataset is explicit; old account launchers stay historical.

- 19/11 terminal resume: `ERROR`/`CANCEL_ACKNOWLEDGED` không tự chứng minh có checkpoint dùng được.
  Chỉ resume khi tải được marker + checkpoint + history liên tục và fingerprint khớp; nếu child terminal
  thiếu artifact, quay về parent `COMPLETE` gần nhất có committed round, không suy round từ tên slug.

- 19/11 checkpoint transfer: multi-GB GET can fail midstream with ChunkedEncodingError. Resume notebook now uses existing fetch helper, .part + validated Content-Range and bounded retries; a server ignoring Range restarts the partial instead of appending. Tested both interrupted206 continuation and ignored-Range200 cases. Never print signed URLs on retry.

- 19/11 quota admission: a fixed1.1h minimum left usable short quotas idle. Match each continuation to persisted t_train+t_eval with startup/save margins; check remaining time after restore/cache. Running does not prove progress, especially cold compile on sub-hour sessions. Do not change model/round horizon to fit quota.

- 17/11 mixed diagnostic: Kaggle nhận notebook nhưng bỏ `kernel_sources` trỏ tới
  production ERROR (cả ref thường và ref/version); SDK trả invalid_kernel_sources
  dù notebook vẫn RUNNING/QUEUED. Phải kiểm phản hồi + metadata nguồn, không suy
  push thất bại nghĩa là không tạo session. Chuyển checkpoint bằng URL output
  tạm thời exact-version; notebook private, URL chỉ nằm trong runs/notebooks ignored.

- 15/11/2026 — Kaggle quota30h và push accepted không chứng minh account được cấp GPU. `iamabighotdog`
  nhận0 GPU ở4 notebook độc lập, chết đúng gate `torch.cuda.device_count()==2`. Sau owner phone-verify,
  probe private xác nhận đúng2 TeslaT4 capability7.5; mới mở khóa và retry version2 cùng scientific slug.
  Luôn giữ gate2×T4; không sửa model hoặc bỏ assert để tận dụng CPU.
- 14/11/2026 — Kaggle output > một trang phải kéo bằng `pull_kernel_output.py`; CLI một trang từng làm FD-IDS s42
  trông như chỉ có26 CM dù remote đủ50. Helper version-pinned kéo117/117 file,0 missing.
- 14/11/2026 — COMPLETE/ERROR có thể còn giữ batch-GPU slot; `kernels push` vẫn trả maximum2 sessions. Không coi
  status terminal là slot đã nhả; retry sau, không tạo slug né giới hạn.

> Kế thừa từ repo `mobihet` / `mobihet-features` (29/10/2026): mục lịch sử là bằng chứng của các run cũ, không phải trạng thái repo này.

Đọc cùng [LESSONS kỹ thuật](../../LESSONS.md) sau [CONTEXT](../../CONTEXT.md). Lỗi kernel cụ thể (triệu chứng → cách tránh) ở
[sổ lỗi kernel](notebook-errors.md); quy trình account/quota ở [kaggle](kaggle.md), Git/DVC ở [backup (repo mobihet-features)](https://github.com/odixe06/mobihet-features/blob/main/docs/operations/backup.md).
Bài học ở đây là quy tắc rút ra khi chạy thí nghiệm và hạ tầng; bài học về phương pháp/train/đánh giá ghi ở LESSONS.

## Thiết lập host

- 14/11 Windows: `kaggle_account.py` import `fcntl` ngay khi khởi động làm cả lệnh chỉ đọc `list/quota` chết trước API.
  Dùng `fcntl.flock` trên Unix, `msvcrt.locking` một byte trên Windows; không bỏ khóa hoặc dùng credential global song song.

- 26/10: nhận diện máy từ cả OS nền và desktop session: `/etc/os-release` báo Ubuntu nhưng
  session là Lubuntu/LXQt. RAM vật lý và swap phải đo riêng; không kế thừa hạn mức WSL cũ.
  Số đo và đường dẫn hiện tại chỉ giữ tại [local-env](../../knowledge/local-env.md).
- 25/10: lỗi DNS/NVIDIA-SMI trong sandbox không chứng minh mạng hoặc driver host hỏng. Đối chiếu terminal
  host với quyền phiên; sau khi owner bật quyền, Git clone và CUDA hoạt động.
- Đích OneDrive hiện là rclone mount. Kiểm mount trước push để tránh ghi nhầm thư mục local bên dưới;
  kiểm cloud bằng rclone độc lập với VFS cache. [Remote và bằng chứng (repo mobihet-features)](https://github.com/odixe06/mobihet-features/blob/main/docs/operations/backup.md).

## Kaggle, notebook và đường pipeline

- 14/11 Kaggle image có package top-level `tests` sẵn; thư mục `tests/` local không có `__init__.py` có thể bị che khi gọi
  `python -m tests.x`. Chạy file `python tests/x.py` với `PYTHONPATH` trỏ source root, hoặc biến local thành package rõ ràng.
  Probe TabM v1 chết trước train vì lỗi import này; v2 chỉ sửa launcher test.

- 31/10 RelKD val v1: `state_rank1.pt` cố ý chỉ giữ round/method_state/RNG; metadata chung `method/cfg/hp/gen` chỉ ở
  rank0 `state.pt`. Smoke checker không được assert `state["method"]` trên mọi rank. V1 đã train+resume smoke r1–2 khỏe rồi ERROR
  ở checker này; sửa assertion rank-aware, không đổi model/gate/data và repush cùng slug.

- 31/10 P0 eval-only: cùng checkpoint nhưng eager và compiled eval lệch vài dự đoán (accuracy ~1,2e-6, macro-F1 ~4,6e-6),
  làm percentile p10 client lệch ~5e-4. Assertion tái lập không dùng tolerance 1e-12 qua backend; khóa tolerance theo metric.
  Kernel ERROR sau khi đã ghi CM/JSON vẫn có thể audit artifact hợp lệ; không rerun chỉ để đổi nhãn terminal.

- 30/10: owner tắt W&B cho MobiHet mới. `gen_notebook.py --no-wandb` bỏ login cell và cờ `--wandb`;
  không cần nhúng key. CLI2.2.4 stream log có hậu tố `/version` trả404, cùng slug không version đọc được live log;
  vẫn giữ version cụ thể khi status/pull. Xác nhận version đang chạy trước khi diễn giải stream latest.

- **20/10 final startup crash:** test `--smoke --final` vẫn đọc pilot fixture, không chứng minh đường production final-only.
  Gaussian legacy còn hash cứng pilot manifest ⇒ r24 zc/zi crash trước round1. Test bắt buộc: không tồn tại pilot,
  Gaussian đọc final manifest; đối chiếu context pilot với legacy. Notebook phải lan truyền exit code subprocess,
  không biến `rc=1, epochs=0` thành Kaggle COMPLETE. Source đã push giữ nguyên; sửa ở tag mới.
- **20/10 upload source:** `datasets create` có thể exit1/JSON parse error dù server đã tạo dataset ready.
  Đọc status, verify manifest names/sizes trước retry; không upload/push trùng từ exit code đơn lẻ.
- **Sửa 20/10: CLI hiện tại đọc được log live bằng `kaggle kernels logs <owner/slug> --follow` (SSE).** Đã đọc W&B auth và
  `Prepared real pilot … old cut: 0` khi r24 vẫn RUNNING; lệnh không `--follow` có thể vẫn rỗng. Dùng account-scoped, đọc có timeout;
  exit 124 do hết thời gian đọc không phải kernel ERROR. Các ghi chú cũ "chỉ có W&B khi đang chạy" không còn đúng ở môi trường này.
  [Bằng chứng startup](https://github.com/odixe06/mobihet/blob/main/docs/archive/operations/final-r24-2026-10-20/final-startup-2026-10-20.json). Log/status chưa thay terminal artifact audit.
- Fixture được fingerprint phải chính là fixture driver đọc. `--final` trước 20/10 chọn dữ liệu final ở Run nhưng main hash pilot; chưa có run final production. Dùng chung `fixture_path`, và evaluator từ chối manifest khác training. Smoke dùng pilot không phát hiện được sai đường dẫn production.
- Exact-resume fixture phải cover state của cả local/control và FL arm. CrossClientRank pooled replay PASS
  đã bỏ sót CE empty-byte state, khiến production verifier dừng dù r3 hợp lệ;
  [repro và recovery](notebook-errors.md) giữ nguyên weights/source, không cần SGD lại.

- **29/10: `kaggle datasets files` trả tối đa 200 file/trang**, kể cả với `--page-size 1000`, và in dòng `Next Page Token = …` lẫn vào đầu ra
  `--csv`. Đối chiếu dataset nhiều file phải lặp `--page-token` tới khi hết token, rồi so tập tên với thư mục local (v3: 823/823).

- **29/11: tính đĩa `/kaggle/working` (~19,5 GiB) theo state thật trước khi đặt `--save-every`.** MobiHet DAGSNet 10k: 7,5 GiB/rank;
  bản R5 (15 GiB) + `.tmp` R10 chạm 19,50 GiB → ENOSPC ở R10 cả 3 seed. Quy tắc: `2·state + max_rank_state + output` < 19,5 GiB,
  không thì chỉ lưu khi dừng budget/R50 (như APFed/V2X 23/11). Dung lượng output: `GET` URL listing, đọc `content-length`.
- **29/11: mô phỏng notebook phải chạy source giải nén từ chính notebook**, không chạy từ repo. FLOP c1 thiếu `bert/scripts/run_t3.py`
  trong source nhúng; mô phỏng từ repo vẫn chạy được nên không phát hiện, Kaggle rc 1 sau 8 s.
- **29/11: không build thử vào `notebooks/<slug>` của một kernel đã push.** Builder ghi đè thư mục đó; cell id nbformat ngẫu nhiên
  nên SHA notebook không tái tạo được. Khôi phục: `kaggle kernels pull <ref> -m` rồi so từng cell với builder.

## Collect, poll và máy local

- 09/12 máy tắt sạch (systemd poweroff) lúc 00:08 ngày 09/12 và chỉ bật lại lúc 08:25. `driver.py loop` và `collect_count.py` chạy bằng `nohup`, không tự khởi động lại, nên ~8 h không ai pull. Lúc đó 20 kernel đã COMPLETE nhưng chưa collect. Ổ ORICO cũng không mount.
  Đây không phải lỗi mạng. Sau mỗi boot làm theo thứ tự:
  1. `journalctl --list-boots`: xem máy tắt từ lúc nào.
  2. `ps -eo pid,args | grep "[p]ython runs/mobihet-dtabl"`: kiểm tiến trình còn sống không.
  3. Mount ORICO.
  4. Chạy lại hai tiến trình bằng `~/Tools/miniconda3/envs/nckh/bin/python`. Sau boot shell không có `python` trên PATH.
  Driver đọc lại ledger. Kernel COMPLETE vẫn kéo được từ Kaggle, nên không mất output.
- 09/12 `kernel_registry.py active --refresh` crash `TimeoutExpired` khi một owner treo quá 60 s (Kaggle trả chậm sau boot; gọi lại riêng owner đó chỉ mất 6 s).
  Cả lượt refresh mất, dù status đã ghi cho các owner trước. Đã sửa `query()`: timeout trả `QUERY_ERROR` cho owner đó rồi đi tiếp. Bản sửa áp cho ba bản copy skill.
  `QUERY_ERROR` nghĩa là chưa biết, không phải slot trống.
- 09/12 sáng mạng tới Kaggle chập chờn: DNS ổn, ping 0% mất gói nhưng RTT 28–227 ms, khoảng 1/6 request `curl` timeout 20 s ngay từ bước kết nối.
  - `pull_kernel_output.py` gặp `ConnectTimeout` ở bước liệt kê output rồi trả `PULL_PENDING`.
  - Pull chỉ đạt 7 MiB/s (đêm 08/12 là 71–73 MiB/s).
  - Driver tự thử lại sau 5 phút. Không coi kernel đó là lỗi, không push lại.
- 09/12 18:xx sau reboot, driver 8 kernel × `-j 64` (khoảng 140 kết nối 443): 4 kernel liên tiếp `PULL_PENDING` do `ConnectTimeout`, curl từ máy timeout 2/5.
  Đo 60–90 s mỗi cấu hình (`du` trước/sau, probe curl 2 s):
  - không pull: curl vẫn timeout 15%. Lỗi kết nối một phần do mạng/Kaggle, không chỉ do số luồng.
  - 1×8: 10 MiB/s; 2×16: 22 MiB/s; 4×8: 20 MiB/s; 4×16: 17 MiB/s; 2×32: 13 MiB/s. Trần khoảng 20 MiB/s, thêm luồng không tăng.
  - Chốt `DTABL_PULL_WORKERS=4`, `DTABL_PULL_JOBS=8` (mặc định trong `driver.py`). Mạng nhanh lại thì nâng qua biến môi trường.
  - Lỗi `Authentication required` sau `ConnectTimeout` ở `GenerateAccessToken` là mạng, không phải token. `collect_one` thử pull 3 lần cách 30 s rồi mới `PULL_PENDING`.
- 09/12 driver chuyển sang chạy đồng thời (owner):
  - Tối đa 4 kernel pull/audit/backup cùng lúc, mỗi kernel `-j 8` (từ 09/12 tối; trước đó `-j 64`). Audit chạy tuần tự vì `audit_job` đổi `MOBIHET_HP` toàn cục.
  - Luồng push chạy `continue_runs` trước `launch`. Account có run chờ nối phiên được giữ slot cho phiên nối.
  - Mốc 15 phút tính từ lần đầu thấy COMPLETE (`complete_seen`), không tính từ lúc audit xong.
  - Mọi lần ghi ledger đều đọc lại file dưới lock.
- 09/12 nối phiên chéo account (owner muốn xong trong tuần). Ô nào chủ cũ còn < 3 h, hoặc đã đủ 2 session, thì chuyển sang account khác còn slot.
  - Ô dài chỉ lên account HIGH.
  - Single dùng `build_single(parent_urls=…)`. Notebook bật internet, tải 8 luồng từ URL output đã ký của parent:
    - file tải: manifest gốc + thư mục run, bỏ `snapshots/` và `models/` (đã có trên Release);
    - kiểm size + SHA-256 với receipt Release (file state) và bản pull trên ORICO (file khác), rồi resume từ `/kaggle/temp/parent`.
  - Mixed dùng `parent_urls` có sẵn của `build_mixed_fl`.
  - Notebook chứa URL để quyền 0600.
  - Đã thử với bert NB s42 R35: 44 file; `rounds.jsonl` và `source_manifest.json` tải về khớp SHA; `state.pt` đúng 1.634.421.899 byte qua Range.
- 09/12 push `hiulhuy/sage-valley` trả `CalledProcessError` không kèm version, `missing()` không trả 404, nên driver báo `REVIEW_REQUIRED` và dừng push.
  Registry lại ghi push accepted v1 và `kernels status` trả RUNNING. Cách xử lý: dừng driver, ghi `version=1` vào `submissions.json`, chạy lại.
  Tuyệt đối không push lại slug đó.
- 09/12 10:22 lúc mạng chập chờn, `dataset-access` của một account timeout 90 s và ném `TimeoutExpired`. Lỗi làm hỏng cả lượt `continue_runs`.
  Đã sửa: `access_ok()` và kiểm capacity bắt timeout, coi như account đó tạm không dùng được rồi xét account kế tiếp.
  Mọi lời gọi mạng trong vòng lặp push phải chỉ làm hỏng phần việc của account đó, không làm hỏng cả bước.

- 15/11 GitHub Actions dispatcher: Kaggle SDK2.2.4/0.1.37 `kernels_list_with_response`
  có thể trả `enable_gpu=False`/`current_version_number=0` mặc định dù kernel GPU/version1 thật.
  Không dùng các field listing này để suy slot trống hoặc version parent; lấy metadata kernel cho version.
  `next_page_token` rỗng vẫn có trang2 khi trang1 đủ100: phải hỗ trợ `page=2` và chặn trang lặp.
  Status404 của draft phải đối chiếu metadata (version0), không coi mọi404 là không có job.
  Query status hàng loạt gây429: throttle và cache terminal theo ref/last_run_time, không retry push mù.
  GitHub runner sạch cần khai báo `six` cho stack Kaggle này; local cài sẵn che mất dependency thiếu.
  Phản hồi `save_kernel` không đủ để xác nhận identity/version: đã gặp job version1 QUEUED/RUNNING
  nhưng gate dựa ref/URL/version response báo review giả. Khi không có explicit error/invalid inputs,
  đọc lại kernel thật, so toàn bộ cell source, private/GPU và current_version_number; chỉ khi khớp mới ghi success.
  Draft status404 + metadata current_version0 không phải batch session; không để draft GPU cũ khóa account mãi.

- 14/11 Windows: đọc notebook UTF-8 bằng `Path.read_text()` mặc định có thể thành mojibake trong docstring, tạo source mismatch giả dù manifest/hash remote đúng. Dùng `encoding="utf-8"` khi đọc notebook/source để audit; không normalize hoặc sửa bytes artifact để ép khớp. Đã gặp khi audit CNN-BiGRU version1.

- 13/11/2026 Windows CPU test centralized gặp `WinError 5` khi rename thư mục epoch vừa ghi, kể cả ngoài sandbox. Retry có giới hạn 2 giây cho `PermissionError` trên Windows giữ thao tác commit nguyên tử và giúp 8 test hoàn tất, gồm resume. Lỗi cleanup memmap trong traceback là hậu quả của exception còn giữ tensor. Linux vẫn raise ngay. [Runner](../../scripts/run_central_backbones.py).

- Máy local ngủ (WSL) làm poll nền dừng, Kaggle vẫn chạy. Sau khi thức đừng để watcher mở collector cho mọi session cùng
  lúc (mỗi audit đỉnh ~4 GB): chia nhóm session rời nhau cho 2–4 tiến trình `collect_fd.py --only`, pull ~20 s/session.
- Collector có thể thoát 0 mà chưa pull nếu thiếu `PUSHED`. Kiểm `AUDITED.json` và completion cụ thể; chỉ dựng lại marker sau khi
  xác nhận đúng kernel từ status account-scoped, rồi vẫn đối chiếu executed source trước audit (ya-v2, 20/10).
- **Không tạm dừng (SIGSTOP) tiến trình pull; giới hạn audit song song theo RAM còn trống.** 22/10: dừng pull để ưu tiên kernel khác làm đứt
  stream (`ChunkedEncodingError`); cùng lúc audit lớn (~2,6–4 GB mỗi audit 100 client) với tác vụ khác của owner đẩy RAM trống còn ~600 MiB
  và bộ canh RAM dừng hai collector. Ưu tiên bằng thứ tự hàng đợi, tối đa 2 audit cùng lúc trên máy 10 GB; pull nối tiếp được từ `.part`.

## Git, DVC và lưu trữ cloud

- SHA của `.git/index` khác chưa có nghĩa nội dung staged đổi. Kiểm staged tree và HEAD riêng; ghi cả byte identity và content identity,
  không khôi phục index chỉ để ép SHA trùng snapshot cũ (20/10).
- 30/10: resume state của phương pháp per-client phải ghi **theo rank** (mỗi rank giữ bank client riêng); bản cũ chỉ rank 0 ghi ⇒
  resume sai lặng lẽ. Bank W = 1 ≈ 4,2 GB/rank, ghi atomic giữ 2 bản ⇒ vượt ~20 GB `/kaggle/working`: chỉ ghi khi dừng budget,
  xóa bản copy vào sau khi nạp. Quyết định dừng budget phải đồng thuận giữa các rank (all_reduce), không thì treo collective.
- 30/10: owner cấm trailer `Co-Authored-By:` trong commit (skill repo-backup); quy tắc này thắng reminder attribution của harness.
  Commit trước 30/10 ~02:00 còn trailer này — không sửa lịch sử (force-push đã bị từ chối).
- 30/10: `gen_notebook.py` chép `--set` thô vào literal Python `"..."` rồi shell, `run_fl.py` đọc bằng `json.loads` ⇒ giá trị chuỗi
  cần `--set "k='\\\"v\\\"'"`. Luôn `ast.parse` mọi cell + `shlex.split` lệnh trước khi push (bản đầu fl2-canperfl lỗi cú pháp).
- 30/10: method giữ tensor per-client trên host (APFed θ pinned ~4 GB/rank) không được tạo bản tạm cùng cỡ trong `state()`
  (`1 − θ` fp32): 2 rank × (θ + bank copy + tạm) vượt 30 GB RAM Kaggle ⇒ SIGKILL ở lần ghi state cuối, sau khi train xong. Tính theo khối.
- 30/10: mạng tới `api.kaggle.com` chập chờn (ConnectTimeout lúc listing) ⇒ status trả rỗng / pull fail ngẫu nhiên: thử lại, đừng đọc
  status rỗng là lỗi kernel. Pull nhiều kernel song song (mỗi kernel một tiến trình, `-j 16`) nhanh hơn chuỗi tuần tự.
# 16/11/2026 — ledger/push aligned-v2

- Parent private thiếu quota không có nghĩa phải đợi reset. Có thể chạy trên account khác của owner bằng
  cách tải output từ phiên parent cố định qua signed URLs trong notebook private; không nhúng API token.
  Kiểm GET (HEAD có thể404), byte count, ghi atomic, lưu SHA256 receipt, xác minh source hashes và cả2rank
  checkpoint đúng round/method/seed trước train. URLs có hạn: giữ trong runs/notebooks gitignored,
  không log URL hoặc raw exception chứa URL. Chỉ được gọi transfer PASS khi worker đã xác nhận restore.

- Không chạy hai launcher cùng ghi một JSON ledger song song: remote push đều thành công nhưng tiến trình ghi sau có thể
  làm mất entry của tiến trình kia. Chạy tuần tự hoặc dùng lock/append atomic; luôn đối chiếu biên nhận remote.
- Inventory cũ không được quyết định retry: entry `submitted` mới hơn mtime inventory phải chặn local để tránh tạo version
  trùng trước lần refresh tiếp theo.
- MLP + V2X-HtFL không qua smoke telemetry ở cả seed 41/42/43: `skipped_frac` r1 khoảng 39,7–40,8%,
  r2 khoảng 16,3–23,3%, vượt gate 1%. Đây là lỗi số học có lặp lại, không phải lỗi slot; không retry nguyên trạng.
- **28/11/2026 — `runs/mixed-10k/recovery-20261127/auto_continue.py` chỉ coi run đã nối khi ledger có `supersedes`; worker MobiHet
  (`kaggle_mixed_10k.py run --method mobihet`) ghi phiên nối bằng `parent`.** Run MobiHet của owner trong danh sách recovery
  (`sunny070306`) bị auto_continue thử nối lại mỗi lượt loop (chỉ hỏng vì lỗi xác thực) → nguy cơ push phiên nối trùng.
  Đã sửa: run nào là `parent` của job khác cũng tính là đã nối. Hai công cụ nối cùng chạy trong một loop phải dùng chung một dấu hiệu.
- **08/12/2026: Kaggle từ chối push khi account đã có 2 GPU batch session, kể cả session của project khác.**
  Lỗi trả về là `Maximum batch GPU session count of 2 reached.`; reply `confirm_http_403`; không có kernel nào được tạo (status 404).
  Ở đây `slots()` đếm thiếu session của project khác trên levanloc1806.
  `mobihet_single_10k.exists()` chỉ đọc dòng cuối của output; với 404 thì dòng cuối là dòng gợi ý, nên hàm retry rồi raise chứ không trả `False`.
  Đã sửa trong driver ablation: helper `missing()` đọc toàn bộ output; khi gặp 404 thì bỏ entry, bỏ account và push ô đó sang account kế (`PUSH_REFUSED`).
- **08/12/2026: account "ưu tiên cao" cũng hay đủ 2 GPU batch session vì đang chạy kernel của project khác.**
  Registry không ghi các kernel đó, nên `slots()` đếm thiếu, và chỉ biết lúc push bị từ chối (`confirm_http_403`).
  Driver xử lý bằng `PUSH_REFUSED`: bỏ account đó trong lượt hiện tại và thử lại ở lượt sau.
  Đừng dừng driver ngay sau một dòng `PUSH ... None`: phải đợi dòng `PUSH_REFUSED`, nếu không entry chưa xác nhận sẽ còn lại và chặn `launch()`.
- **09/12/2026: tắt máy khi ORICO (exFAT) chưa unmount sạch làm hỏng file đang pull dở, dù file có đủ kích thước.**
  Mount sau boot báo `exFAT-fs (sda2): Volume was not properly unmounted. Some data may be corrupt. Please run fsck.`.
  Kernel `iamabighotdog/nutmeg-outpost/1` (bert NC s41) đang pull lúc tắt máy. Sau boot, `pull_kernel_output.py` nối tiếp `.part` bằng Range.
  Kết quả là `state.pt`/`state_rank1.pt` đúng size nhưng không phải zip hợp lệ (`state_rank1.pt` có đuôi toàn byte 0).
  Audit vẫn PASS vì chỉ đọc metric và round, và một lần đọc qua page cache cho SHA khác lần đọc thẳng từ đĩa. Backup bắt được lỗi vì digest lệch.
  Kiểm theo size không phát hiện được lỗi này. Sau một lần unmount bẩn: dừng driver, cho người dùng chạy `fsck.exfat`, rồi kiểm `zipfile.testzip()`
  cho mọi `.pt` còn trên ổ và các bản Release đã backup sau boot. Những kernel đang pull dở lúc tắt máy thì xóa hoặc dời bản local và pull lại toàn bộ.
  Trước khi tắt máy: dừng driver, `sync`, rồi `udisksctl unmount -b /dev/sda2`.
- **10/12/2026: pull chậm vì mỗi file chỉ tải bằng một HTTP stream, không phải vì thiếu luồng.** `pull_kernel_output.py -j` là số
  *file* tải song song. Mỗi file `state*.pt` 2–8 GB chạy một stream, khoảng 7,5 MiB/s qua WARP, nên phần cuối mỗi kernel chỉ còn khoảng 5 MiB/s.
  Bench Range trên một file Kaggle output: 1 stream 7,5 MiB/s; 4 stream 30; 8 stream 55; 16 stream 53; 32 stream 51.
  Đã thêm `--segments N` (mặc định 1, tức tắt): file ≥ `--segment-min` (256 MiB) được chia N đoạn Range tải song song vào `.segK`,
  mỗi đoạn tự nối tiếp, ghép thành `.part` rồi mới đổi tên. Thử với file 2,7 GB: 47 MiB/s, SHA khớp biên nhận Release, CRC zip OK; ngắt giữa chừng rồi chạy lại vẫn khớp.
  Driver ablation dùng `DTABL_PULL_SEGMENTS=8`. Upload Release (8 part × `gh`) đạt khoảng 20–30 MiB/s, bằng trần upload đo được, nên không cần sửa.
- **10/12/2026: `/tmp` là tmpfs 7,7 GB (RAM). Không tải checkpoint vào scratchpad** (`/tmp/claude-1000/...`): file 8 GB làm đầy `/tmp`, và mọi lệnh Bash mất output.
  File tạm lớn để trên NVMe (`~/.cache/...`), xóa ngay sau khi dùng.
- **10/12/2026: `pgrep -f`/`pkill -f` với mẫu chữ thường sẽ khớp cả shell đang chạy chính lệnh đó** (dòng lệnh của shell chứa mẫu),
  nên script tự giết mình giữa chừng (ví dụ trước khi kịp khởi động lại driver). Dùng mẫu `driver.p[y]`, `release-state[s].py`, hoặc kill đúng PID.
- **10/12/2026 02:2x: sau khi bật pull chia đoạn, nút cổ chai chuyển từ mạng sang ổ ORICO.** `iostat`: ổ ghi chỉ khoảng 3,7 MB/s, bận 85%, `w_await` khoảng 450 ms,
  `r_await` khoảng 500 ms; kernel không báo lỗi. Từ lúc boot ổ đã nhận khoảng 367 GB ghi. Đây là SSD qua USB (UAS 5 Gbps), exFAT, có thể không TRIM,
  nên có khả năng bộ nhớ đệm ghi đã cạn và SSD đang tự dọn khối (chưa xác nhận). Mỗi byte được ghi 3 lần (`.segK`, ghép `.part`, bản sao `staging/` để upload).
  Đã chuyển `staging` của backup sang NVMe (`~/.cache/dtabl-staging`, `DTABL_STAGING`) và upload 4 part song song.
  Khi ổ chậm: đo `iostat -dxm sda`; owner có thể chạy `sudo fstrim -v /run/media/odixe/ORICO` (chưa thử).
- **10/12/2026 chiều: pull chậm vì đường FPT → WARP mất gói, không phải vì máy hay code.** Wi‑Fi tới router ổn (2–22 ms), nhưng WARP (MASQUE)
  báo `Network: unstable`, mất ~2,5% gói, RTT 1,3–3,3 s, tự tạo lại giao diện; mỗi lần như vậy mọi stream pull đứt (`ChunkedEncodingError`),
  tổng tốc độ còn 0–3 MiB/s. Tắt WARP còn tệ hơn: GCS (output Kaggle) đi thẳng qua FPT chỉ ~0,1 MiB/s mỗi stream.
  Cách đã giúp: `warp-cli --accept-tos disconnect && connect` (RTT 1,8 s → 81 ms), rồi `warp-cli --accept-tos tunnel protocol set WireGuard`
  (ổn định hơn, ~8 MiB/s). Kiểm nhanh: `warp-cli --accept-tos status` (dòng `Network:`), `ping -c5 1.1.1.1`, so với `ping` router.
  Sau khi đứt mạng, pull treo tối đa `--timeout` 120 s rồi driver tự pull lại, nối tiếp `.segK`; không cần làm tay.
- **10/12/2026: owner muốn số trước, checkpoint sau.** Driver ablation có `DTABL_DEFER_BACKUP=1`: vẫn pull, audit, nối phiên, nhưng `backup()`
  trả `BACKUP_PENDING` không upload. Lượt hoãn in lại dòng `AUDIT ... BACKUP_PENDING` mỗi 5 phút (monitor phải lọc lần đầu theo ref).
  Single-model cần nối chéo account phải có biên nhận Release, nên khi hoãn backup chỉ nối được cùng account. Xong số thì chạy lại driver không cờ.
- **10/12/2026: upload Release quá nhiều luồng trên đường ~5 MiB/s → `HTTP 408 Upload body timed out due to inactivity`.** Driver ablation chạy
  4 ô × 4 part = 16 `gh release upload` cùng lúc, mỗi luồng ~300 KiB/s; 15 lần 408 + `TLS handshake timeout` trong ~1 h, mỗi lần mất cả part tới 2 GB
  và `release-states.py` bỏ cả ô (driver thử lại lượt sau). Asset dở để lại `state=starter`; `release-states.py` tự xóa (`stale`) trước khi upload lại.
  Khi uplink thấp: `DTABL_PULL_WORKERS=1` (1 ô × 4 part). Dừng driver chạy bằng `setsid`: `kill -- -<PGID>` để dừng cả các `gh` con.
- **10/12/2026: backup của driver ablation chỉ quét thư mục run (`training/`), bỏ sót state smoke R1/R2 của phiên mixed đầu** (27 phiên, ~3 GiB `smoke/checkpoint-r00*/`).
  Phát hiện khi đếm `.pt` còn lại sau khi mọi biên nhận đã đủ. Đã backup bằng `release-states.py --run-dir <pull>/smoke --name <ô>-r002-smoke` (biên nhận `release-receipts/smoke/`).
  Trước khi tuyên bố "đã backup đủ": `find <pull> -name '*.pt'` phải rỗng sau khi xóa các file đã khớp SHA với biên nhận.
