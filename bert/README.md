# FeatureBERT FL — imported from old main

Source: old `origin/main` commit `1f696b8d1db453db4cee96bfb2ad1cbf2746877b`.
This is a source snapshot, not a subtree-history merge.

Active entrypoint: `bert/scripts/run_fl.py`. Run commands from `bert/`.
14 baselines: FedAvg, FedProx, AFPHA, FD-IDS, APFed, LwFedNIDS, V2X-HtFL,
CANPerFL, TinyProto, pFedES, NILM-FL, FedTGP, PerFed-SKD, FedProto.

FeatureBERT: 77 numeric inputs, 16 classes, 2 encoder layers, d=64,
4 attention heads, FFN=128, dropout=0.1, **77,904 parameters** before method-specific pruning/projection.
Common FL protocol and alignment evidence: [audit](../docs/research/bert-import-alignment.md).

```bash
# Local fixture tests, no dataset or Kaggle launch:
python -m pytest tests/test_grouped.py tests/test_methods.py tests/test_units.py tests/test_import_alignment.py tests/test_runner_resume.py tests/test_notebooks.py -q

# After the new dataset/protocol gates are approved:
python scripts/gen_notebook.py --owner OWNER --slug bert-fedavg-s41 --method fedavg --dataset OWNER/DATASET --set seed=41
```

The generator embeds source and SHA-256 hashes; no private GitHub clone or GitHub token.
W&B defaults off; `--wandb` requires credential embedding before launch. Generated notebooks stay ignored.
CANPerFL requires a matching FedAvg round-50 checkpoint; its fine-tuning schedule is 10 rounds,
as in the old protocol.

Dataset now configured for **10,003 clients**; see [audit](../knowledge/dataset-10k.md).
Root/BERT loaders, subset sampling, cache and checkpoint identity use the same locked contract.
GPU 2xT4/compile/full-data health checks remain required.

Other imported scripts, MobiHet/T3 modules and [old documentation](../docs/bert/README.md)
are historical source, outside this baseline import validation. Do not use old batch launchers,
account lists or result tables as the new experiment plan. No old checkpoints, DVC remotes or
artifacts were imported.
