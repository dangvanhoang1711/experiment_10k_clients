# Git và DVC — VeReMi 10k

## Snapshot 24/11/2026, 15:12 +07

- GitHub private `dangvanhoang1711/experiment_10k_clients`, nhánh `mixedcase`.
  Git bundle `experiment_10k_clients.bundle` nằm cạnh `dvc-storage` trên OneDrive.
- DVC delta [24/11](../../artifacts/mixed-10k-audit-delta-2026-11-24.zip.dvc) gồm 2.779 file,
  cập nhật bằng chứng cho 74 exact version cùng ledger, bảng kết quả và preflight đã lọc.
  Kích thước 2.083.827.018 byte, MD5 `9a987357ccaff0b105e438aadfd64a77`,
  SHA-256 `9e0b03edacd2ef5f7d735248e317c29b091c4332384dbe64419ed1bdbc94aef0`.
  Đã xác minh SHA-256 từng mục từ ZIP. Phạm vi năm baseline đạt 38/45 R50 và 15/15 probe FLOP.
- `dvc push` báo `1 file pushed` vào mount `onedrive`. Khi cần phục hồi từ máy khác,
  kiểm OneDrive đã upload đủ 2.083.827.018 byte.
- Khôi phục bằng `dvc pull artifacts/mixed-10k-audit-2026-11-23.zip.dvc artifacts/mixed-10k-audit-delta-2026-11-24.zip.dvc`.
  Giải nén bản 23/11 trước, chồng delta 24/11 sau. Tensor checkpoint giữ tại Kaggle.

## Mixed case audit — 23/11/2026

- GitHub private `dangvanhoang1711/experiment_10k_clients`, nhánh `mixedcase`.
- DVC remote `onedrive` ở `NCKH/veremi_build/experiment_10k_clients/dvc-storage` trên OneDrive.
  [DVC pointer](../../artifacts/mixed-10k-audit-2026-11-23.zip.dvc).
- ZIP SHA-256 `81bd761d2421a942efce756be30899035bf691c32eb380b2ce69d9c925b0429b`.
  1.134 file gồm manifest, receipt, history, CM, trace FLOP, bảng kết quả và log lỗi theo exact version.
  Phạm vi gồm 14 endpoint R50, 7 biên dưới R50 và 16 lượt đếm FLOP.
  Tensor checkpoint giữ tại output Kaggle. Dữ liệu gốc giữ tại dataset đã khóa.
- `dvc push artifacts/mixed-10k-audit-2026-11-23.zip.dvc` tải một object. `dvc status -c` báo đồng bộ với `onedrive`.
  Khôi phục bằng `dvc pull artifacts/mixed-10k-audit-2026-11-23.zip.dvc`. ZIP có manifest SHA-256 từng file.

## 22/11 — experiment_10k_clients code/results push

Scope: repository/local rename, 315-run plan including centralized seeds 41/42/43,
10k launch/ETA/result-collection tooling, APFed compact state snapshot, and verified
single-model result report available at backup time. Destination: private origin/main.
Unit test, Python compile, secret scan and staged diff checks pass. No credentials,
datasets, checkpoints, generated notebooks or ignored run artifacts included.

## 21/11 — 303-run preparation push

Scope: contract-based mixed audit for all cases, six-model central builder, 303-run
plan and dependency check. Destination remains private origin/main. Plan unittest and
diff checks passed. No credentials, datasets, checkpoints or generated notebooks staged.
GPU pilot and production readiness remain pending; this push is source preparation only.

## 21/11 — dataset10003 configuration

Prepared same private-main Git destination; dataset contract, loader/cache/resume guards,
active builders and new mixed assignment CSVs. No data/checkpoints/credentials/notebooks staged.
Checks:66 BERT tests passed;17 root tests passed/1 CUDA skip; final dataset regression5 passed;
five mixed-method state/CM resume and homogeneous parity checks passed. Compilation/diff checks pass.
Remote sidecar/client table plus two-shard audit scope recorded in knowledge/dataset-10k.md.
No training, DVC upload or cleanup. Historical documentation still contains old unavailable artifact links.

## 21/11 — BERT import update

Git destination remains private `dangvanhoang1711/experiment_10k_clients`, branch `main`.
Code/docs commit `8d297e1bbbc4503ebcd991ea7aa0363e7734ddf2` pushed successfully;
remote `refs/heads/main` matched exactly. Old-main BERT FL suite plus alignment fixes;
CNN-LSTM executable code removed. CPU checks: 75 BERT + 9 centralized passed,
3 environment-dependent skips; notebook follow-up 9 passed. Staged credential scan PASS (125 files).
No checkpoints, data, generated notebooks, credentials or old BERT DVC remotes/manifests included.
No cleanup or DVC/cloud upload requested. Whole-tree doc link check retains historical missing
artifact/archive/PDF targets; current audit navigation resolves.

## Initial private repository — 21/11/2026

- GitHub: `https://github.com/dangvanhoang1711/experiment_10k_clients`;
  visibility `private`; default branch `main`.
- Clean source/docs snapshot: 328 files; initial commit
  `8e1f131fcdc058338c70962453eaa5e5b3811180` verified against remote.
- Excluded from snapshot: prior `artifacts/`, checkpoints, run outputs, generated notebooks,
  local paper PDFs, credentials, `tmp/` and `output/`.
- Checks: forbidden-artifact scan PASS; credential-pattern scan PASS; `compileall` PASS;
  staged diff check PASS. Link scan still reports pre-existing broken links in archived handoff
  and links to local copyrighted PDFs; no new 10.000-client link is broken.
- DVC not configured. No 10.000-client dataset or experiment artifact exists yet.
