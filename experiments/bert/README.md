# bert · 10k

<!-- Sinh bằng scripts/experiments_status.py -->

- [Kết quả và exact version](results.csv) · 34/42 run có metric chính thức.
- [FLOP và nguồn probe](compute.csv) · 14 phép đo.
- [Byte](../../reports/10k-single-model-communication.csv) · [Protocol chung](../../docs/research/protocol.md).

`MISSING` là ô thiếu kết quả. `HISTORY_ONLY` có đủ lịch sử round. `CM_PRESENT` có thêm CM cuối. `CM_AUDITED` lấy trực tiếp số đã đối chiếu CM.
`METRICS_PENDING` đã chốt checkpoint chính thức, chờ metric từ đúng version. `CHECKPOINT_PENDING` chờ đủ hai rank checkpoint.
[Bàn giao và trạng thái checkpoint](../../docs/operations/continue.md) · [MobiHet trước DT](../archive/mobihet-pre-dt/README.md).
