# 10k single-model FL artifacts

Each ZIP covers one model and preserves the Kaggle owner, notebook slug and version.
Extract archives into the same directory. The manifest maps each run to its files, SHA-256 and any retrieval errors.
[Per-run manifest](10k-final-artifact-collection.json) · [Results table](../../10k-single-model-results.md)

| Model | Runs | Final confusion matrices | ZIP size (MiB) |
|---|---:|---:|---:|
| [dagsnet](dagsnet.zip) | 37 | 36 | 27.28 |
| [bert](bert.zip) | 38 | 33 | 24.87 |
| [cnn-bigru-attention](cnn-bigru-attention.zip) | 40 | 40 | 37.42 |
| [mlp](mlp.zip) | 42 | 40 | 33.20 |
| [tabm](tabm.zip) | 42 | 40 | 33.56 |
| [sae](sae.zip) | 42 | 42 | 37.77 |

All 241 reported runs include their config and contiguous round history.
Final confusion matrices cover 217/223 R50 runs and 14/18 CANPerFL R10 runs.
Kaggle returned HTTP 403 for the ten unavailable confusion matrices.
Every included final matrix reproduces the ten recorded final metrics for each evaluation view.
