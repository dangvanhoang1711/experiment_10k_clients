# BERT FL import / six-model scope — 21/11/2026

Owner request: import standalone BERT FL from old main, align with the DAGSNet protocol,
remove CNN-LSTM. No training launch in this step.

Source: old `origin/main` = `1f696b8d1db453db4cee96bfb2ad1cbf2746877b`.
Destination base: `8817a5145cd0ab8b9384927ecec8765a839217d0` in private
`dangvanhoang1711/fl_dagsnet_veremi_10000clients`. Source snapshot only; old repository unchanged.

## Scope and common settings

Six intended models: **DAGSNet, BERT, CNN-BiGRU-Attention, MLP, TabM, SAE**.
BERT FL runs from `bert/scripts/run_fl.py`; other single-model FL uses `scripts/run_fl.py`.
CNN-LSTM classes, factory options, window module, runner/cache handling, notebook choices,
legacy status entries and dedicated artifact-packaging script removed. Historical results/docs retained.

| Contract | Aligned setting |
|---|---|
| Input/output | Same ordered 77 numerical features, same 16-class mapping |
| Seeds | 41, 42, 43 through `--set seed=...`; default remains 42 |
| Local train | One local epoch, train+val; participation follows each method's existing mechanism |
| Rounds | 50; CANPerFL retains 10 fine-tuning rounds after matching FedAvg R50 |
| Batch/group rows | 64 / 8192 |
| Optimizer | AdamW, weight decay 1e-4, clip 1; same per-client optimizer engine |
| LR | Cosine 1e-3 to 1e-5, original total-round horizon retained on resume |
| Evaluation | Same global/own-client views, 10 metrics, per-client distribution and per-round CMs |
| Persistence | `config.json`, `rounds.jsonl`, `cms_rXXX.npz`, per-round server snapshots, full rank state at stop/final |
| Health | Shared applied/skipped-step telemetry and non-finite loss check; >1% skips warns in runner |

Seven common core files and ten architecture-independent method files now match root source.
All 14 methods' `hp.get` defaults are compared by regression tests. Seeded default BERT
initial weights and evaluation logits match centralized BERT exactly for all three seeds.

## Necessary architecture adapters

- BERT remains d64 / 4 heads / FFN128 / 2 layers / dropout0.1, **77,904 parameters**.
  Standalone prototypes use native 64 dimensions; this does not change the mixed-model 128D adapter.
- APFed identifies BERT's `head` instead of DAGSNet's `head.5`.
- LwFedNIDS retains 70% structured pruning, using Transformer residual/FFN/head dependencies.
- pFedES retains the same 77-to-77 convolutional proxy (7 channels by 11 positions).
- V2X-HtFL uses BERT plus its method-specific projection; projection computes FP32 as in root.
  Server shuffle RNG is now checkpointed. Core BERT has no BatchNorm buffers.

Imported main lacked the newer shared telemetry/global RNG handling and projection precision fix.
These repairs change implementation behavior relative to that old branch; do not call old and new
run outputs bit-identical or resume old BERT checkpoints as if they were produced by this version.

Additional reproduced bug: an FP16 cache forced grouped BERT to compute FP16 even when AMP was
disabled. A CPU V2X fixture skipped every step. Outside CUDA autocast, the engine now computes FP32;
FP64 references and CUDA AMP selection remain intact. Real runner resume tests check finite updates,
full saved state and CMs against uninterrupted execution for FedAvg and V2X, seeds41/42/43.

## Packaging and validation

`bert/scripts/gen_notebook.py` embeds an immutable local source snapshot with SHA-256 hashes;
it no longer clones the former standalone repository. Dataset is explicitly required. W&B defaults off.
`--sha` labels base provenance, while embedded hashes identify actual source (including local edits).
Source unpacking, emitted-cell syntax and two-rank parent validation are tested.

CPU validation covers grouped BERT reference/gradients, 14 baseline smoke/state round-trips,
metrics, protocol/default comparisons, six real runner resume cases, notebook packaging and
the changed centralized model/runner suite. CUDA-only and unavailable real-parquet tests are skipped.
Imported proposal/T3 modules and legacy batch launchers are historical source, not validated by this scope.

Recorded CPU results: BERT selected suite **75 passed, 2 skipped**; centralized suite **9 passed,
1 skipped** (plus 7 passing subtests). Compilation and diff whitespace checks pass.
Whole-tree documentation link check still reports inherited archived/artifact/PDF links whose
targets were intentionally not copied; current README/audit navigation resolves.

## Remaining launch gates

Update21/11: dataset configuration and fixed assignment completed; see
[dataset audit](../../knowledge/dataset-10k.md). Dataset-pending paragraph below describes the import milestone.

The new dataset is **not yet configured**: both root and BERT still carry the inherited 5,343-client
loader/subset contract. Freeze the actual 10,000-client data fingerprint, partition and fixed mixed
assignments, then update every loader/runner together. Do not merely rename the old dataset.

No 2xT4 compile/full-data/50-round health or memory-capacity proof was performed here.
In particular BERT V2X CUDA AMP needs its own gate; a CPU resume PASS does not resolve the
earlier mixed BERT AMP overflow evidence. Resolve precision consistently before launching.
No checkpoints, datasets, credentials or generated notebooks committed; old BERT DVC manifests omitted.
