# Nine failed runs: repair attempts

Checked UTC: 2026-11-22T15:47:24.494701+00:00

| Model | Method | Seed | Account / notebook | Version | Status | Max hours |
|---|---|---:|---|---:|---|---:|
| dagsnet | apfed | 42 | [phcmnhcngng/dagsnet-10k-fl-apfed-s42-repair1](https://www.kaggle.com/code/phcmnhcngng/dagsnet-10k-fl-apfed-s42-repair1) | 3 | QUEUED | 11.50 |
| cnn-bigru-attention | tinyproto | 42 | [hoangdang1711/cnn-bigru-attention-10k-fl-tinyproto-s42-repair1](https://www.kaggle.com/code/hoangdang1711/cnn-bigru-attention-10k-fl-tinyproto-s42-repair1) | 1 | RUNNING | 10.58 |
| dagsnet | afpha | 43 | [honghunhnh/dagsnet-10k-fl-afpha-s43-repair1](https://www.kaggle.com/code/honghunhnh/dagsnet-10k-fl-afpha-s43-repair1) | 3 | RUNNING | 9.35 |
| dagsnet | v2x_htfl | 42 | [minhgia2026/dagsnet-10k-fl-v2x-htfl-s42-repair1](https://www.kaggle.com/code/minhgia2026/dagsnet-10k-fl-v2x-htfl-s42-repair1) | 3 | RUNNING | 7.36 |
| dagsnet | apfed | 41 | [huynhkyy/dagsnet-10k-fl-apfed-s41-repair2](https://www.kaggle.com/code/huynhkyy/dagsnet-10k-fl-apfed-s41-repair2) | 1 | QUEUED | 7.59 |
| dagsnet | apfed | 43 | [hunhthanhhong/dagsnet-10k-fl-apfed-s43-repair2](https://www.kaggle.com/code/hunhthanhhong/dagsnet-10k-fl-apfed-s43-repair2) | 1 | RUNNING | 3.60 |
| dagsnet | nilm | 41 | [nguynt298/dagsnet-10k-fl-nilm-s41-repair2](https://www.kaggle.com/code/nguynt298/dagsnet-10k-fl-nilm-s41-repair2) | 1 | QUEUED | 3.11 |
| dagsnet | nilm | 42 | [haivohoanggg/dagsnet-10k-fl-nilm-s42-repair2](https://www.kaggle.com/code/haivohoanggg/dagsnet-10k-fl-nilm-s42-repair2) | 1 | RUNNING | 1.93 |
| dagsnet | nilm | 43 | [hibwyli/dagsnet-10k-fl-nilm-s43-repair2](https://www.kaggle.com/code/hibwyli/dagsnet-10k-fl-nilm-s43-repair2) | 1 | QUEUED | 1.54 |

No final metrics yet. RUNNING is session status, not proof of completed training.

Fixes: serialized rank checkpoint writes; NILM/V2X group_rows=2048 (RNG order may differ); periodic checkpoint every10 rounds. Original attempts had no resumable state; replacements restart.

CNN-BiGRU passed model/resume checks and both GPU compile gates. Corrected AFPHA/V2X reached dataset cache. Full-size checkpoint and OOM fixes still need production validation.

Five superseded pre-training packaging attempts remain queued. They have missing imports or wrong cell order and cannot reach training. Their replacements use repair2; retain the ledger to distinguish them. Do not relaunch superseded attempts.

Short-quota runs may stop before R50 and require resume. Detailed receipts: runs/10k-error-repair-wave.json; health: runs/10k-repair-health.json.
