# Locked 10k dataset — 21/11/2026

Source (re-upload 30/12/2026, same bytes; original owner account lost): https://www.kaggle.com/datasets/trietbackup/veremi-nextgen-v4-scaled-10k-clients
Keep `dataset` in dataset_contract.json unchanged: it is part of CONTRACT_SHA256.

Actual population **10,003 clients**, IDs 0..10002, from **5,343 parent vehicles**.
The 1,165 largest vehicles each become five subclients, label-wise Dirichlet alpha0.1,
partition seed20261121. These are not 10,003 independent vehicles. Preserve supplied partition.

Audited all 10,003 rows in clients.parquet: every client has train/val/test;
minimum rows100; minima by fold65/10/7. Summed counts: train32,685,166,
val4,676,107, test9,347,679; FL train+val37,361,273. Counts unchanged from original data.
Feature order/scaler order and label mapping match original: 77 inputs, 16 classes.
parent_client_id is metadata only, never a model input.

API inventory:826 files,4,564,168,316 bytes. Downloaded sidecars and one shard per split:
train13,400 rows, test3,242; matching88-column schemas, int8 labels, finite77-feature arrays,
sample range[-3.7190165519714355,3.7190165519714355]. This is a sample/schema audit,
not a full 46.7-million-row equality, duplicate or class-distribution audit.
Dataset README states original feature values and temporal folds are unchanged.

[Locked contract](dataset_contract.json) records SHA256 of split.json, clients.parquet,
scaler.json and label_mapping.json. Loader verifies sidecars before reading data;
full cache builds check every client, split/fold totals, finite features and IDs.
Old caches/checkpoints are rejected by dataset fingerprint. No new normalization.

## Mixed assignment

New files: [manifest](../results/mixed-model-10k-v1/manifest.json).
Same assignment algorithm/seed2026, independent of training seeds41/42/43.

| Case | Model order | Counts |
|---|---|---|
|1|DAGSNet, BERT, CNN-BiGRU-Attention|3001 / 3001 / 4001|
|2|TabM, SAE, MLP|3001 / 3001 / 4001|
|3|DAGSNet, BERT, CNN-BiGRU-Attention, TabM, SAE|2001 / 2001 / 2001 / 2000 / 2000|

Every method, training seed, round and GPU shard reuses the same case mapping.
Old mixed-model-v1 files remain historical, not overwritten or used by active runners.

Active builders: scripts/gen_notebook.py (DAGSNet), scripts/build_tabm_fl.py (four other
backbones), bert/scripts/gen_notebook.py (BERT), scripts/build_central_backbones.py,
scripts/build_mixed_fl.py. Historical account-wave/proposal scripts are not the launch plan.
No training launched. GPU memory/compile/precision/full-data gates remain before production.
Training hyperparameters, architectures, losses and evaluation definitions unchanged.
