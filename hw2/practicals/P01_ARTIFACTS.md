# SPML HW2 · P01_DD_ZOO — artifacts

**Status: Kaggle re-run v2 in progress** (2026-12-11 17:18+). Prior run **ERROR** at GDrive; partial artifacts below.
Kernel `alinikkhah2001/spml-hw2-p01-dd-zoo` **v2** uses dataset `alinikkhah2001/spml-gowal-r18-ddpm-100m` (no GDrive).
**Synced partial artifacts from v1** (teacher/distill/attacks/transfer/NES):
`artifacts/metrics/p01_metrics.json`, `p01_kaggle_run.log`, checkpoints `teacher/student/surrogate.pt`, four figures.
**Not present:** executed notebook, robust_student checkpoints, ARD metrics, written answers.

## RobustBench teacher weights (GDrive quota workaround)

Official zoo model `Gowal2021Improving_R18_ddpm_100m` is vendored as a **private Kaggle dataset**
(DeepMind GCS mirror, same checkpoint as RobustBench):

```bash
cd courses/SPML_40816/hw2/practicals
# one-time (after placing the .pt under artifacts/p01/kaggle_dataset/…):
python3 -m kaggle datasets create -p artifacts/p01/kaggle_dataset
# or new version:
python3 -m kaggle datasets version -p artifacts/p01/kaggle_dataset -m "refresh"
```

Dataset slug: `alinikkhah2001/spml-gowal-r18-ddpm-100m` (mounted at `/kaggle/input/...`; notebook + kernel script seed `models/cifar10/Linf/` before `load_model`).

## Ready to push (when `kaggle auth login` works)

```bash
cd courses/SPML_40816/hw2/practicals
python3 P01_make_kaggle_script.py P01_DD_ZOO.ipynb artifacts/p01/kaggle   # rebuild if notebook changed
python3 -m kaggle kernels push -p artifacts/p01/kaggle
python3 -m kaggle kernels status alinikkhah2001/spml-hw2-p01-dd-zoo
# poll until complete, then:
python3 -m kaggle kernels output alinikkhah2001/spml-hw2-p01-dd-zoo -p artifacts/p01/kaggle_out
# then copy executed notebook + artifacts into this folder and regenerate results.html
```

Kernel metadata (`artifacts/p01/kaggle/kernel-metadata.json`):

| Field | Value |
|-------|-------|
| id | `alinikkhah2001/spml-hw2-p01-dd-zoo` |
| kernel_type | script (embeds notebook, runs via `jupyter nbconvert --execute`) |
| enable_gpu | true |
| enable_internet | true (CIFAR download + RobustBench weights) |
| is_private | true |

Do **not** touch other kernels (`reno-*`, `heldout-*`, `ml-final-project`, `spml-hw2-p02/p03`, `dgm-hw3-*`).

## Expected on-disk layout after a successful Kaggle run

| Path | Role |
|------|------|
| `P01_DD_ZOO.ipynb` | Executed notebook with outputs (replace the source-only copy) |
| `artifacts/checkpoints/{teacher,student,surrogate,robust_student,robust_student_cifar_strides}.pt` | Trained weights (git-LFS) |
| `artifacts/metrics/env.json` | torch / GPU / seed |
| `artifacts/metrics/metrics.json` | All printed tables |
| `artifacts/metrics/nes_tuning.json` / `nes_test.json` | NES grid + final subset |
| `artifacts/figures/fig_*.png` | Training / attack / NES / ARD plots |
| `P01_results.html` | Generated from `metrics.json` only |
| `P01_GATES.md` | Tick with evidence paths |

## Implementation notes (choices, not results)

- ResNet-18 **CIFAR stem** (3×3 stride-1, no max-pool), from scratch, behind `InputNormalize`.
- Teacher / DD student / surrogate: Adam + OneCycle (max lr 2e-3), 30 epochs, AMP train only.
- Surrogate: same arch, hard labels, T=1.
- NES: validation grid on first 50 val images → `selected_nes_configs`; test on first 100 test images.
- ARD: RobustBench `Gowal2021Improving_R18_ddpm_100m` (Linf), MobileNetV2 student, KL-only, PGD-7 α=2/255, 15 epochs; optional CIFAR-stride MobileNet variant.

## Pristine handout

`official/P01_DD_ZOO.ipynb` — untouched copy of the stubby handout.
