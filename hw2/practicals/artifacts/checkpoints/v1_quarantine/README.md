# Quarantined v1 checkpoints — NOT v2

These files (`teacher.pt`, `student.pt`, `surrogate.pt`) are from the **v1** Kaggle
ERROR run (mtime 2026-12-11 17:08). Clean accuracies on these weights do **not**
match the v2 COMPLETE notebook:

| Model | v1 (these files) | v2 (notebook / metrics) |
|-------|-----------------:|------------------------:|
| teacher | ~92.45% | 92.50% |
| student | ~92.35% | 92.69% |
| surrogate | ~93.2% | 92.75% |

**Do not** copy them back into `artifacts/checkpoints/` as if they were v2.

## User action required

Download the five v2 `.pt` files from the completed kernel output:

https://www.kaggle.com/code/alinikkhah2001/spml-hw2-p01-dd-zoo

Needed: `teacher.pt`, `student.pt`, `surrogate.pt`, `robust_student.pt`,
`robust_student_cifar_strides.pt` → place in `artifacts/checkpoints/`.

CLI (when API auth works from this host):

```bash
export KAGGLE_API_TOKEN="$(tr -d '\n' < ~/.kaggle/access_token)"
python3 -m kaggle kernels output alinikkhah2001/spml-hw2-p01-dd-zoo \
  -p courses/SPML_40816/hw2/practicals/artifacts/p01/kaggle_out
```

As of 2026-12-11 ~23:52 and reconfirmed **2026-12-12 ~01:45**, this host gets
**HTTP 403 / Authentication required** with the stored `~/.kaggle/access_token`
(KGAT_ token present but rejected). Browser download or a fresh API token / VPN
may be required.
