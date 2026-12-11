# SPML HW2 · P01_DD_ZOO — acceptance gates

**Author status 2026-12-11 16:19:** code complete locally; Kaggle kernel `alinikkhah2001/spml-hw2-p01-dd-zoo` is **RUNNING** (auth OK). **BLOCKED on GPU completion** — no stdout metrics pulled yet; **no invented numbers**. Watcher: `/tmp/kaggle_monitor.py` (COMPLETE→auto-pull → `practicals/_kaggle_pull_p01/`). After COMPLETE: sync notebook/artifacts → fill written answers from real stdout → TA audit path `P01_TA_AUDIT_2026-12-11.md`.
TA checker owns Verdict. Legend: ☐ open · ☑ done · ✗ not satisfied.

Notebook: `P01_DD_ZOO.ipynb` (pristine: `official/P01_DD_ZOO.ipynb`).
Intended kernel: `alinikkhah2001/spml-hw2-p01-dd-zoo` (GPU + internet), packaged at `artifacts/p01/kaggle/`.
Seed: global `torch.manual_seed(0)`; split generator seed 0; models after `torch.manual_seed(100+k)`.

Dimensions per row: **Correctness · Completeness · Metrics/quality · Repro**.

| ID | Part | Pts | Implementation plan | Test / assert | Correctness | Completeness | Metrics / quality | Repro | Evidence |
|----|------|----:|---------------------|---------------|:-----------:|:------------:|:-----------------:|:-----:|----------|
| D1 | `upper_limit/lower_limit`, `InputNormalize` | 5 | limits 1.0/0.0; `(x-mean)/std` buffers | CPU unit: grad=1/std | ☐ needs CIFAR run | ☑ | — | ☐ | local unit test OK |
| D2 | transforms (crop4+flip+ToTensor / ToTensor) | 5 | no Normalize in loaders | printed transform | ☐ | ☑ | — | ☐ | code in notebook |
| D3 | seeded 45k/5k split, separate val view | 5 | `Generator().manual_seed(0)` | supplied asserts | ☐ | ☑ | — | ☐ | code in notebook |
| T1 | `train_step` | 25 | CE on logits/T | smoke finite loss | ☐ | ☑ | — | ☐ | |
| T2 | `train_teacher` (T=100) | 25 | Adam+OneCycle, AMP train | epoch logs | ☐ | ☑ | ☐ BLOCKED | ☐ | needs Kaggle |
| T3 | teacher ResNet-18 CIFAR stem + `test_clean` | 25 | InputNormalize wrap | clean acc print | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| T4 | `distill` + `train_student` | 25 | soft CE, frozen teacher | student clean print | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| A1 | `attack_fgsm` | 15 | sign step, clamp; eps=0→clean | CPU bounds | ☐ | ☑ | — | ☐ | local unit OK |
| A2 | `attack_pgd` | 15 | random start, α=ε/4, 20 it | CPU + val strength cell | ☐ | ☑ | ☐ | ☐ | local unit OK |
| A3 | `test_attack` + teacher/student tables | 15 | clean∧adv over full loader | ε∈{1,2,4,8,16}/255 | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| A4 | written answer (FGSM vs PGD, masking) | 15 | tied to printed numbers | after metrics | ☐ | ✗ pending Kaggle numbers | — | — | placeholder only |
| S1 | surrogate T=1 + eval | 15 | same arch, hard labels | clean+attack tables | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| S2 | `transfer_attack` | 15 | FGSM on surrogate only | transfer table | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| S3 | written answer (transfer / masking / confound) | 15 | uses printed tables | after metrics | ☐ | ✗ pending | — | — | placeholder only |
| N1 | `ScoreOracle` | 25 | float64 log_softmax, budget reject | supplied probe + unit | ☐ | ☑ | — | ☐ | probe+unit OK |
| N2 | `nes_gradient_estimate` | 25 | antithetic margin | shape/query unit | ☐ | ☑ | ☐ | ☐ | local unit OK |
| N3 | `nes_attack` | 25 | sign-PGD, n+1/step, early stop | CPU budget/bounds | ☐ | ☑ | — | ☐ | local unit OK |
| N4 | `test_nes_attack` | 25 | per-image oracle, dict return | contract in code | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| N5 | loaders + `selected_nes_configs` (val grid) | 25 | 50/100/200 × 10/19 × σ | grid printed | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| N6 | NES runner 3×5 on query_loader | 25 | supplied cell | table printed | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| N7 | written answer (NES trade-offs) | 25 | quotes grid+runner | after metrics | ☐ | ✗ pending | — | — | placeholder only |
| R1 | RobustBench teacher load/freeze | 15 | no extra normalize | param check | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| R2 | `ard` KL(q‖p_adv)·T² | 15 | BN eval while attack | kwargs copy | ☐ | ☑ | — | ☐ | |
| R3 | `adv_train_student` + MobileNetV2 | 15 | PGD-7 α=2/255, 15 ep | epoch logs | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| R4 | final comparison table | 15 | clean/FGSM/PGD @8/255 | `ard` final | ☐ | ☑ | ☐ BLOCKED | ☐ | |
| R5 | written answer (ARD trade-off) | 15 | from table | after metrics | ☐ | ✗ pending | — | — | placeholder only |

## Global packaging

| ID | Gate | Status | Evidence |
|----|------|:------:|----------|
| P0 | every claim has a file under `artifacts/` | ☐ | BLOCKED — no Kaggle artifacts yet; expected layout in `P01_ARTIFACTS.md` |
| P1 | `P01_results.html` == stdout == `metrics.json` | ☐ | stub HTML only (explicitly no numbers) |
| P2 | cold re-exec / ckpt reload | ☐ | reload cell implemented; needs GPU ckpts |
| P3 | large checkpoints mirrored (git-LFS) | ☐ | BLOCKED |
| H1 | no stubs in code cells | ☑ | `rg` on code cells: zero `raise NotImplementedError` / `# TODO` / bare `pass` / `= ...` (2026-12-11). Markdown intro still *describes* the placeholder for students. |
| H2 | TRAINED vs LOADED banner truthful | ☑ code | `run_or_load` prints status from the path taken; stdout proof pending Kaggle |

## Push command (when auth works)

```bash
python3 -m kaggle kernels push -p courses/SPML_40816/hw2/practicals/artifacts/p01/kaggle
```
