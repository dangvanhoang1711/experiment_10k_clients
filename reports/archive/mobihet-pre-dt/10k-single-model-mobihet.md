# MobiHet (L4, la_mode=off) — single-model 10k

Sinh bởi `scripts/mobihet_single_10k.py report`: 18/18 run PASS. View private (mô hình riêng mỗi client),
R50, 10 metric tính lại từ `cms_r050.npz` (10.003 client, số mẫu test mỗi client khớp `clients.parquet`).
Đủ 10 metric từng run: [10k-single-model-mobihet.csv](10k-single-model-mobihet.csv).

| Backbone | Seed 41 | Seed 42 | Seed 43 | Mean ± SD (macro F1) | Accuracy mean |
|---|---:|---:|---:|---:|---:|
| dagsnet | 0.93206 | 0.93265 | 0.93157 | 0.93209 ± 0.00054 | 0.93878 |
| bert | 0.94982 | 0.94955 | 0.94991 | 0.94976 ± 0.00019 | 0.95678 |
| cnn-bigru-attention | 0.88850 | 0.88927 | 0.88793 | 0.88857 ± 0.00068 | 0.92662 |
| mlp | 0.92947 | 0.93002 | 0.93063 | 0.93004 ± 0.00058 | 0.94594 |
| tabm | 0.91158 | 0.91646 | 0.91484 | 0.91429 ± 0.00248 | 0.93842 |
| sae | 0.79566 | 0.78834 | 0.79204 | 0.79202 ± 0.00366 | 0.87632 |

[Hướng dẫn tái lập](reproduction.md).
