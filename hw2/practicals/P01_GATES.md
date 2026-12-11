# SPML HW2 · P01_DD_ZOO — acceptance gates

**Author status 2026-12-12 01:45:** Kaggle v2 **COMPLETE** at 2026-12-11T21:03:31. Executed notebook + metrics/figures/written answers synced. **Checkpoints BLOCKED (needs-user):** v2 `.pt` not on disk (download truncated; **2026-12-12** re-try of `kernels output` / Bearer probes still HTTP 403 / Authentication required with stored `~/.kaggle/access_token`). Former on-disk ResNet weights quarantined under `artifacts/checkpoints/v1_quarantine/` — they are **v1**, not v2.
**TA audit:** see `P01_TA_AUDIT_2026-12-11.md` (PASS only where file evidence matches; packaging rows that need `.pt` download are **BLOCKED**, not FIX).

Legend: ☐ open · ☑ done · ✗ not satisfied · **PASS** / **FIX** / **BLOCKED** (TA).

Notebook: `P01_DD_ZOO.ipynb` (pristine: `official/P01_DD_ZOO.ipynb`).
Kernel: `alinikkhah2001/spml-hw2-p01-dd-zoo` v2 (GPU + internet + dataset `spml-gowal-r18-ddpm-100m`).
Seed: global `torch.manual_seed(0)`; split generator seed 0; models after `torch.manual_seed(100+k)`.

Dimensions per row: **Correctness · Completeness · Metrics/quality · Repro**.

| ID | Part | Pts | Implementation plan | Test / assert | Correctness | Completeness | Metrics / quality | Repro | Evidence |
|----|------|----:|---------------------|---------------|:-----------:|:------------:|:-----------------:|:-----:|----------|
| D1 | `upper_limit/lower_limit`, `InputNormalize` | 5 | limits 1.0/0.0; `(x-mean)/std` buffers | CPU unit: grad=1/std | PASS | PASS | — | PASS | code + executed nb |
| D2 | transforms (crop4+flip+ToTensor / ToTensor) | 5 | no Normalize in loaders | printed transform | PASS | PASS | — | PASS | executed nb |
| D3 | seeded 45k/5k split, separate val view | 5 | `Generator().manual_seed(0)` | supplied asserts | PASS | PASS | — | PASS | executed nb |
| T1 | `train_step` | 25 | CE on logits/T | smoke finite loss | PASS | PASS | — | PASS | executed nb |
| T2 | `train_teacher` (T=100) | 25 | Adam+OneCycle, AMP train | epoch logs | PASS | PASS | PASS | BLOCKED | metrics + nb; local v2 `teacher.pt` missing (v1 quarantined) |
| T3 | teacher ResNet-18 CIFAR stem + `test_clean` | 25 | InputNormalize wrap | clean acc print | PASS | PASS | PASS 92.50% | BLOCKED | nb stdout; no live v2 `teacher.pt` |
| T4 | `distill` + `train_student` | 25 | soft CE, frozen teacher | student clean print | PASS | PASS | PASS 92.69% | BLOCKED | nb stdout; no live v2 `student.pt` |
| A1 | `attack_fgsm` | 15 | sign step, clamp; eps=0→clean | CPU bounds | PASS | PASS | — | PASS | code + nb |
| A2 | `attack_pgd` | 15 | random start, α=ε/4, 20 it | CPU + val strength cell | PASS | PASS | PASS | PASS | `pgd_strength` in metrics |
| A3 | `test_attack` + teacher/student tables | 15 | clean∧adv over full loader | ε∈{1,2,4,8,16}/255 | PASS | PASS | PASS | PASS | `full_test` + fig |
| A4 | written answer (FGSM vs PGD, masking) | 15 | tied to printed numbers | after metrics | PASS | PASS | PASS | — | markdown cell quotes v2 numbers |
| S1 | surrogate T=1 + eval | 15 | same arch, hard labels | clean+attack tables | PASS | PASS | PASS 92.75% | BLOCKED | nb; no live v2 `surrogate.pt` |
| S2 | `transfer_attack` | 15 | FGSM on surrogate only | transfer table | PASS | PASS | PASS | PASS | `transfer` in metrics |
| S3 | written answer (transfer / masking / confound) | 15 | uses printed tables | after metrics | PASS | PASS | PASS | — | markdown cell |
| N1 | `ScoreOracle` | 25 | float64 log_softmax, budget reject | supplied probe + unit | PASS | PASS | — | PASS | executed nb |
| N2 | `nes_gradient_estimate` | 25 | antithetic margin | shape/query unit | PASS | PASS | — | PASS | executed nb |
| N3 | `nes_attack` | 25 | sign-PGD, n+1/step, early stop | CPU budget/bounds | PASS | PASS | — | PASS | executed nb |
| N4 | `test_nes_attack` | 25 | per-image oracle, dict return | contract in code | PASS | PASS | PASS | PASS | `nes_test.json` |
| N5 | loaders + `selected_nes_configs` (val grid) | 25 | 50/100/200 × 10/19 × σ | grid printed | PASS | PASS | PASS | PASS | `nes_tuning.json` |
| N6 | NES runner 3×5 on query_loader | 25 | supplied cell | table printed | PASS | PASS | PASS | PASS | metrics + fig |
| N7 | written answer (NES trade-offs) | 25 | quotes grid+runner | after metrics | PASS | PASS | PASS | — | markdown cell |
| R1 | RobustBench teacher load/freeze | 15 | no extra normalize | param check | PASS | PASS | PASS | PASS | nb: Gowal loaded, 12548426 params |
| R2 | `ard` KL(q‖p_adv)·T² | 15 | BN eval while attack | kwargs copy | PASS | PASS | PASS | PASS | ARD epoch logs in nb |
| R3 | `adv_train_student` + MobileNetV2 | 15 | PGD-7 α=2/255, 15 ep | epoch logs | PASS | PASS | PASS | BLOCKED | trained on Kaggle; **no local `.pt`** |
| R4 | final comparison table | 15 | clean/FGSM/PGD @8/255 | `ard` final | PASS | PASS | PASS | PASS | `ard.final` in metrics + fig |
| R5 | written answer (ARD trade-off) | 15 | from table | after metrics | PASS | PASS | PASS | — | markdown cell |

## Global packaging

| ID | Gate | Status | Evidence |
|----|------|:------:|----------|
| P0 | every claim has a file under `artifacts/` | BLOCKED | metrics+figs+nb OK; live v2 ckpts missing; v1 ResNet weights quarantined (not presented as v2) |
| P1 | `P01_results.html` == stdout == `metrics.json` | PASS | `P01_make_results.py`; headline accs in nb stdout |
| P2 | cold re-exec / ckpt reload | BLOCKED | reload check **passed on Kaggle** (nb cell); cannot re-run locally without v2 ckpts |
| P3 | large checkpoints mirrored (git-LFS) | BLOCKED | need `kernels output` / browser download of 5× `.pt` from https://www.kaggle.com/code/alinikkhah2001/spml-hw2-p01-dd-zoo |
| H1 | no stubs in code cells | PASS | no `NotImplementedError` / `# TODO` / bare `pass` in code |
| H2 | TRAINED vs LOADED banner truthful | PASS | JSON statuses TRAINED/LOADED match Kaggle run prints |

## Re-pull command (when auth works)

```bash
export KAGGLE_API_TOKEN="$(tr -d '\n' < ~/.kaggle/access_token)"
python3 -m kaggle kernels output alinikkhah2001/spml-hw2-p01-dd-zoo -p courses/SPML_40816/hw2/practicals/artifacts/p01/kaggle_out
```

**User action if API stays 403:** open the kernel page above in a browser, download the five checkpoint files into `artifacts/checkpoints/`, then re-run `P01_make_results.py` and the independent TA reload check.
