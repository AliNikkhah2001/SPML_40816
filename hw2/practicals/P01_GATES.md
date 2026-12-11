# SPML HW2 · P01_DD_ZOO — acceptance gates

**Author status 2026-12-11 17:18:** **Re-run v2 pushed** — RobustBench teacher seeded from Kaggle dataset `alinikkhah2001/spml-gowal-r18-ddpm-100m` (DeepMind GCS mirror; same `Gowal2021Improving_R18_ddpm_100m` checkpoint). Prior ERROR run partial pull still on disk until v2 COMPLETE sync. **TA audit: BLOCKED** until full metrics/notebook (`P01_TA_AUDIT_2026-12-11.md`).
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
| T2 | `train_teacher` (T=100) | 25 | Adam+OneCycle, AMP train | epoch logs | ☑ | ☑ | ☑ partial | ☐ | `p01_metrics.json` teacher history |
| T3 | teacher ResNet-18 CIFAR stem + `test_clean` | 25 | InputNormalize wrap | clean acc print | ☑ | ☑ | ☑ 92.45% | ☐ | metrics + `teacher.pt` |
| T4 | `distill` + `train_student` | 25 | soft CE, frozen teacher | student clean print | ☑ | ☑ | ☑ 92.35% | ☐ | metrics + `student.pt` |
| A1 | `attack_fgsm` | 15 | sign step, clamp; eps=0→clean | CPU bounds | ☐ | ☑ | — | ☐ | local unit OK |
| A2 | `attack_pgd` | 15 | random start, α=ε/4, 20 it | CPU + val strength cell | ☐ | ☑ | ☐ | ☐ | local unit OK |
| A3 | `test_attack` + teacher/student tables | 15 | clean∧adv over full loader | ε∈{1,2,4,8,16}/255 | ☑ | ☑ | ☑ | ☐ | `full_test` in metrics |
| A4 | written answer (FGSM vs PGD, masking) | 15 | tied to printed numbers | after metrics | — | ✗ | — | — | BLOCKED — no prose |
| S1 | surrogate T=1 + eval | 15 | same arch, hard labels | clean+attack tables | ☑ | ☑ | ☑ | ☐ | `surrogate.pt` + metrics |
| S2 | `transfer_attack` | 15 | FGSM on surrogate only | transfer table | ☑ | ☑ | ☑ | ☐ | `transfer` in metrics |
| S3 | written answer (transfer / masking / confound) | 15 | uses printed tables | after metrics | — | ✗ | — | — | BLOCKED |
| N1 | `ScoreOracle` | 25 | float64 log_softmax, budget reject | supplied probe + unit | ☐ | ☑ | — | ☐ | probe+unit OK |
| N2 | `nes_gradient_estimate` | 25 | antithetic margin | shape/query unit | ☐ | ☑ | ☐ | ☐ | local unit OK |
| N3 | `nes_attack` | 25 | sign-PGD, n+1/step, early stop | CPU budget/bounds | ☐ | ☑ | — | ☐ | local unit OK |
| N4 | `test_nes_attack` | 25 | per-image oracle, dict return | contract in code | ☑ | ☑ | ☑ | ☐ | `nes_test.json` |
| N5 | loaders + `selected_nes_configs` (val grid) | 25 | 50/100/200 × 10/19 × σ | grid printed | ☑ | ☑ | ☑ | ☐ | `nes_tuning.json` |
| N6 | NES runner 3×5 on query_loader | 25 | supplied cell | table printed | ☑ | ☑ | ☑ | ☐ | metrics + fig |
| N7 | written answer (NES trade-offs) | 25 | quotes grid+runner | after metrics | — | ✗ | — | — | BLOCKED |
| R1 | RobustBench teacher load/freeze | 15 | no extra normalize | param check | — | ☑ | ✗ ERROR | — | GDrive quota in log |
| R2 | `ard` KL(q‖p_adv)·T² | 15 | BN eval while attack | kwargs copy | — | ☑ | ✗ not run | — | |
| R3 | `adv_train_student` + MobileNetV2 | 15 | PGD-7 α=2/255, 15 ep | epoch logs | — | ☑ | ✗ not run | — | |
| R4 | final comparison table | 15 | clean/FGSM/PGD @8/255 | `ard` final | — | ☑ | ✗ not run | — | `ard` {} |
| R5 | written answer (ARD trade-off) | 15 | from table | after metrics | — | ✗ | — | — | BLOCKED |

## Global packaging

| ID | Gate | Status | Evidence |
|----|------|:------:|----------|
| P0 | every claim has a file under `artifacts/` | ☐ | partial — teacher/student/surrogate only |
| P1 | `P01_results.html` == stdout == `metrics.json` | ☐ | HTML from JSON; notebook has no outputs |
| P2 | cold re-exec / ckpt reload | ☐ | partial ckpts; no full nb exec |
| P3 | large checkpoints mirrored (git-LFS) | ☐ | 3/5 expected `.pt` files |
| H1 | no stubs in code cells | ☑ | `rg` on code cells: zero `raise NotImplementedError` / `# TODO` / bare `pass` / `= ...` (2026-12-11). Markdown intro still *describes* the placeholder for students. |
| H2 | TRAINED vs LOADED banner truthful | ☑ metrics | JSON `status: TRAINED` matches checkpoints pulled |

## Push command (when auth works)

```bash
python3 -m kaggle kernels push -p courses/SPML_40816/hw2/practicals/artifacts/p01/kaggle
```
