# SPML 40816 HW1 — Critique (FIXED regenerations)

This file is the **fixed** critique under `hw1/fixed/`. Live `hw1/critique.md` is intentionally left unchanged.
Numbers below match `practicals/cw_full10k_results/summary.json`, `practicals/results.html`, and P02/P03 notebook stdout (2026-12-04).

## Theory — already solid

| Problem | Verdict | Notes |
|--------|---------|--------|
| 1(1)–(3) | Correct | Operator-norm identification, orthogonal/Gram case, entry–Frobenius chain are complete. |
| 1(4) | Correct in spirit | Uses $\|W\|_2\le\|W\|_F$. Walkthrough uses Lipschitz Gaussian concentration (not a χ² derivation). Column lower bound and $\sqrt{n}$ init gap are right. **Gap:** concentration stated without full local derivation; no Further blocks. |
| 2(1)–(5) | Correct | Ball nesting, sharp $\ell_2$ ranges, shell volume $1-1/e$, $\varepsilon=1-0.01^{1/d}$, $\mathbb{E}[\|x\|_2]=d/(d+1)$. |
| 3(1)–(3) | Correct | Dual-norm attack, FGSM $=L_\infty$ optimum on linear logistic, $r_p=m/\|w\|_q$, rescale paradox, $r_2\equiv 1$ under weight decay. **Gap:** Hölder step needs a 2-line local proof. |
| 4(1) | Correct | Remainder $\le\tfrac{M}{2}d\varepsilon^2$; FGSM lower bound; gap $\le Md\varepsilon^2$; sufficient-not-necessary. |
| 4(2)–(3) | Correct | Iterates $1/2\to 1\to 1/2$, losses $4,3,4$, global max $4.125$ at $5/8$. |
| 5(1)–(4) | Correct | Quadratic model, no finite $\varepsilon^\star$ when $g^\top Hg\le 0$, $\varepsilon^\star=\|g\|_2^2/(g^\top Hg)$, eigenview. |

## Theory packaging gaps (fixed tree should address)

1. Add **Further** to each of 19 subparts.
2. Expand P1.4 concentration and P3.1 Hölder locally (no black-box).
3. Align HTML / TeX / walkthrough after edits.

## Practical metrics (canonical)

### P01 — FGSM / CW (CIFAR-10 PreActResNet-18)

| Setting | Metric |
|---------|--------|
| Train acc (epoch 10) | 96.62% |
| Clean test (`model.pth`) | **81.46%** (overnight re-eval; live notebook still prints 80.53%) |
| Uniform noise | **79.43%** (overnight; live ~78.03% was pre-retrain) |
| FGSM @ $\varepsilon=8/255$ | **3.50%** overnight on current ckpt (live notebook **1.54%** is stale pre-retrain) |
| CW (50×5, full 10k) | **0.00%**; mean/median ‖δ‖₂ **0.136 / 0.140** |
| Targeted FGSM success | Live notebook **53.55%** (pre-retrain; re-measure for fixed submit) |
| RobustBench clean / noise / FGSM | **87.35% / 87.25% / 66.37%** |
| RobustBench FGSM @ 32/255 | **26.44%** |
| RobustBench CW (same 50×5, full 10k) | **1.47%**; mean/median ‖δ‖₂ **1.018 / 0.806** |

**Sanity**

- Noise barely hurts; FGSM at $8/255$ still collapses accuracy to a few percent — classic non-robust net.
- CW 0.00% ≪ FGSM 3.50% (overnight): optimization-based attack dominates one-step FGSM.
- Targeted ~54% at same budget is harder than untargeted.
- RobustBench resists FGSM (66% vs 1.5%); equal-budget CW still reaches **1.47%** (old 5-step ~76% was under-optimized).

### P02 — PGD vs FGSM (256 images; 237 clean-correct; hub ResNet-20)

| Metric | Value |
|--------|-------|
| Clean on subset | 92.6% (237/256) |
| FGSM success | 84.8% |
| PGD final / any-step | 100% / 100% |
| Both / PGD-only / FGSM-only | 201 / 36 / 0 |
| Median margin clean → FGSM | 10.21 → −6.01 |
| Endpoint examples | 7542 both; 8214 PGD-only |

### P03 — Patch attacks (MNIST; 1000-image test)

**Single-restart (notebook canonical)**

| Model | Clean | Center | UL | LR | All 3 |
|-------|------:|-------:|---:|---:|------:|
| clean | 99.5 | 3.8 | 21.9 | 23.6 | 0.2 |
| fixed | 98.7 | 94.6 | 55.5 | 40.2 | 29.5 |
| random | 99.1 | 72.2 | 92.0 | 88.6 | **64.7** |

**Best-of-5 restarts** (`p03_multirestart_results/summary.json`)

| Model | Clean | Center | UL | LR | All 3 |
|-------|------:|-------:|---:|---:|------:|
| clean | 99.5 | 2.2 | 15.8 | 18.4 | 0.2 |
| fixed | 98.9 | 92.8 | 49.1 | 32.7 | 23.3 |
| random | 99.4 | 54.0 | 89.0 | 84.6 | **47.7** |

Ranking unchanged under stronger adversary; absolute robustness drops.

## Residual risks

- Report $\varepsilon$, iterations, projection set with every attack number.
- Live notebook P01 outputs still lag `model.pth` — fixed regenerations re-eval.
- P01 vs P02 different CIFAR backbones — always name the model.
