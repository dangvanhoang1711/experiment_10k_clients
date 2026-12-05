# Archive MobiHet 10k trước DT

MobiHet L4 bỏ logit adjustment, seed 41/42/43. Mỗi thư mục giữ nguyên các hàng kết quả và compute lịch sử của kịch bản.

| Nhóm | Kịch bản |
|---|---|
| Single-model · 18 R50 | [DAGSNet](dagsnet/results.csv), [BERT](bert/results.csv), [CNN-BiGRU](cnn-bigru/results.csv), [MLP](mlp/results.csv), [TabM](tabm/results.csv), [SAE](sae/results.csv) |
| Mixed · 9 R50 | [Case 1](mixed-case1/results.csv), [Case 2](mixed-case2/results.csv), [Case 3](mixed-case3/results.csv) |

- [Báo cáo single-model và cách tái lập](../../../reports/archive/mobihet-pre-dt/10k-single-model-mobihet.md).
- [Snapshot mixed 54 endpoint](../../../reports/10k-mixed-10k-results.csv) giữ 45 baseline và 9 MobiHet. Manifest checkpoint và Release tại [sổ backup](../../../docs/operations/backup.md).
- [MobiHet DT](../../../docs/operations/continue.md#mobihet-dt-10k--đợt-model-nhỏ-02122026-07).
