# Thí nghiệm VeReMi 10k

Mỗi kịch bản có cùng bố cục như repo 5k. `README.md` ghi độ phủ, `results.csv` ghi 10 metric theo view và exact version của từng endpoint, `compute.csv` ghi số đo theo phase và nguồn probe. Bảng byte xem qua README từng kịch bản.

| Nhóm | Kịch bản |
|---|---|
| Single-model | [DAGSNet](dagsnet/README.md), [BERT](bert/README.md), [CNN-BiGRU](cnn-bigru/README.md), [MLP](mlp/README.md), [TabM](tabm/README.md), [SAE](sae/README.md) |
| Mixed | [Case 1](mixed-case1/README.md), [Case 2](mixed-case2/README.md), [Case 3](mixed-case3/README.md) |

[Ma trận khóa](10k-experiment-plan.json) và [bàn giao checkpoint](../docs/operations/continue.md). Phạm vi hiện tại gồm 252 baseline single, 18 MobiHet single và 54 mixed. Centralized 10k đã được bỏ theo quyết định ngày 28/11.

Sinh lại bằng `python scripts/experiments_status.py` với lịch sử đã collect trong `runs/`. Finalizer mixed tự cập nhật ba bảng mixed khi các exact version mới được chọn vào bảng chính.
