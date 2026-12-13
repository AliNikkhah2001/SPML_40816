# SPML HW2 · P01_DD_ZOO — artifacts

**Status: DONE** — Kaggle v2 COMPLETE + **public notebook is the official large-weight mirror**.

Student: **Ali Nikkhah** / `405207341` / `alinikkhah2001`.

## Public reproducibility mirror (preferred over git-LFS `.pt` blobs)

| Role | Link |
|------|------|
| **Executed kernel + Output (checkpoints)** | https://www.kaggle.com/code/alinikkhah2001/spml-hw2-p01-dd-zoo |

Make the notebook **Public**. Graders / future-you reload weights from **Output** on that page
(`teacher.pt`, `student.pt`, `surrogate.pt`, `robust_student.pt`,
`robust_student_cifar_strides.pt`) instead of shipping multi‑hundred‑MB files in git.

Kernel: `alinikkhah2001/spml-hw2-p01-dd-zoo` · `KernelWorkerStatus.COMPLETE` at
**2026-12-11T21:03:31** (`artifacts/metrics/p01_poll.log`). Reload check **passed on
Kaggle** for all five named checkpoints.

## Synced into this repo

| Artifact | Notes |
|----------|-------|
| `P01_DD_ZOO.ipynb` | Full executed notebook (0 cell errors; ARD + reload on Kaggle) |
| `artifacts/metrics/p01_metrics.json` (+ `nes_*.json`, `env.json`) | From v2 stdout / run |
| `artifacts/figures/fig_*.png` | Including ARD figs |
| `artifacts/checkpoints/robust_student.pt` | Optional local LFS copy (9.20 MB, v2 meta) |
| `P01_results.html` | From `P01_make_results.py` |

## Quarantined v1 weights (explicit non-v2)

`artifacts/checkpoints/v1_quarantine/{teacher,student,surrogate}.pt` — older ERROR-run
partials; **not** the public-mirror v2 weights. See `v1_quarantine/README.md`.

## RobustBench teacher

Zoo id `Gowal2021Improving_R18_ddpm_100m` via dataset
`alinikkhah2001/spml-gowal-r18-ddpm-100m` (seeded before `load_model` — no GDrive).

## Key v2 headline numbers

- Clean: teacher **92.50%**, student **92.69%**, surrogate **92.75%**
- Full-test PGD@8/255: teacher **87.05%**, student **86.25%**, surrogate **0.00%**
- Transfer FGSM→student @8/255: **22.69%**
- NES@8/255 (100 query imgs): teacher **2.00%**, student **3.00%**, surrogate **2.00%**
- ARD @8/255: robust teacher **87.35 / 66.38 / 61.32**; robust_student **48.87 / 32.18 / 30.41**; cifar-strides **67.06 / 42.76 / 38.33**

## Pristine handout

`official/P01_DD_ZOO.ipynb`
