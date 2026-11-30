# SPML 40816 HW1 — Critique

Audit of theoretical solutions (`theory-solutions.html` → `theory/hw1-theory-qa.tex`) and measured practical metrics (notebooks under `practicals/`).

## Theory — already solid

| Problem | Verdict | Notes |
|--------|---------|--------|
| 1(1)–(3) | Correct | Operator-norm identification, orthogonal/Gram case, entry–Frobenius chain are standard and complete. |
| 1(4) | Correct in spirit | Uses part (c) via $\|W\|_2\le\|W\|_F$ as asked. $\chi^2$ / sub-exponential tail stated with absolute constant $c$; homework’s $\varepsilon\asymp\sqrt{\log(1/\delta)/(mn)}$ matches. Column lower bound and $\sqrt{n}$ init gap are right. |
| 2(1)–(5) | Correct | Ball nesting, sharp $\ell_2$ ranges, shell volume $1-1/e$, $\varepsilon=1-0.01^{1/d}$, $\mathbb{E}[\|x\|_2]=d/(d+1)$ all check out. |
| 3(1)–(3) | Correct | Dual-norm attack, FGSM $=$ $L_\infty$ optimum on linear logistic, $r_p=m/\|w\|_q$, rescale paradox, and $r_2\equiv 1$ under weight decay are the intended morals. |
| 4(1) | Correct | Remainder $\le\tfrac{M}{2}d\varepsilon^2$; FGSM lower bound; gap $\le Md\varepsilon^2$; sufficient-not-necessary condition for strict increase. |
| 4(2)–(3) | Correct | Iterates $1/2\to 1\to 1/2$, losses $4,3,4$, global max $4.125$ at $5/8$; best-iterate vs certificate. |
| 5(1)–(4) | Correct | Quadratic model, no finite $\varepsilon^\star$ when $g^\top Hg\le 0$, $\varepsilon^\star=\|g\|_2^2/(g^\top Hg)$, eigenview. |

## Theory — gaps patched / strengthened (no full rewrite)

1. **P1(4) presentation.** The HTML already had the right bound; the distilled Q/A keeps the Frobenius route and spells the init moral more crisply (Frobenius-tuned $\sigma$ can miss spectral scale by $\sim\sqrt{n}$).
2. **P2(2) wording.** The HTML briefly hedged “$\|x\|_2\le\|x\|_1$”; the Q/A states the clean $p\le q\Rightarrow\|\cdot\|_q\le\|\cdot\|_p$ fact used on the unit $\ell_1$ sphere.
3. **P4(1) necessity.** Already noted that the increase condition is sufficient not necessary; critique reiterates this so submission write-ups do not claim necessity.
4. **No wrong closed forms found.** Numerical check of P4(2): $L(1/2)=4$, $L(1)=3$, $L(5/8)=33/8$ — matches the HTML.

## Practical metrics (from notebook outputs)

### P01 — FGSM / CW (CIFAR-10 PreActResNet-18)

| Setting | Metric |
|---------|--------|
| Train acc (epoch 10) | ~96.6% |
| Clean test | 80.53% |
| Uniform noise | 78.24% |
| FGSM @ $\varepsilon=8/255$ | 1.54% |
| CW | 0.06% |
| Targeted FGSM success | 53.54% |
| FGSM curve | 80.53% → 1.54% as $\varepsilon:0\to 8/255$ |
| RobustBench clean / noise / FGSM / CW | 87.35% / 87.23% / 66.37% / 76.72% |
| RobustBench FGSM @ 8/255 … 32/255 | 66.37% → 26.44% |

**Sanity critique**

- Clean ~80% after short CIFAR training is plausible for PreActResNet-18 without heavy augmentation / long schedule.
- Noise barely hurts; FGSM at $8/255$ nearly destroys accuracy — classic non-robust network behavior.
- CW accuracy 0.06% ≪ FGSM 1.54%: optimization-based attack should dominate one-step FGSM on a standard model; directionally correct.
- Targeted success ~54% at the same budget is harder than untargeted (must hit a specific class); below 100% is expected.
- **Why RobustBench resists FGSM better:** adversarially trained / robustified weights flatten loss in the $L_\infty$ ball, so one-step sign gradients yield much smaller accuracy drop (66% vs 1.5%). CW still hurts but far less than on the standard net (76.7% vs 0.06%). Residual degradation at larger $\varepsilon$ (down to ~26% at $32/255$) shows robustness is budget-relative, not absolute.

### P02 — PGD vs FGSM (subset of 256 images; 237 clean-correct)

| Metric | Value |
|--------|-------|
| Clean on subset | 92.6% (237/256) |
| FGSM success | 84.8% |
| PGD final / any-step success | 100% / 100% |
| Both succeed | 201/237 |
| PGD-only | 36/237 |
| FGSM-only | 0/237 |
| One-step PGD ≡ FGSM | max abs diff 0 |
| Median margin clean → FGSM | 10.21 → −6.01 |

**Sanity critique**

- **Why PGD ≥ FGSM success:** multi-step projected ascent re-linearizes the loss; FGSM is one PGD step with step size $=\varepsilon$. Measured FGSM-only $=0$ and PGD-only $=36$ matches the theory that PGD’s feasible set of iterates contains FGSM’s endpoint as a special case and can find better adversaries when the loss is non-linear.
- One-step equivalence check (diff 0) validates the PGD implementation against FGSM.
- Margin sign flip under FGSM is consistent with high attack success on the standard model.
- Subset clean 92.6% > full-test 80.5% from P01 is fine: different model checkpoint / evaluation subset, not a contradiction.

### P03 — Patch attacks (MNIST)

| Model | Clean | Center | UL | LR | All 3 positions |
|-------|------:|-------:|---:|---:|----------------:|
| Fixed-position defense | 98.7 | 94.7 | 55.0 | 34.8 | 26.0 |
| Random-position defense | 99.2 | 73.2 | 94.5 | 86.9 | **65.2** |

**Sanity critique**

- Fixed training memorizes the training location: strong at center (94.7%) but collapses at unseen corners and under the combined “all 3” probe (26%).
- **Why random-position training generalizes:** exposing patches at random locations during fine-tuning forces features that are less position-specific, so held-out corners stay high (94.5 / 86.9) and combined robustness jumps to 65.2%.
- Center is slightly weaker for the random model (73.2%) than fixed (94.7%): expected trade-off when capacity is spent on position invariance rather than one hotspot.
- Clean accuracy remains ~99% — defense does not obviously destroy clean performance.

## Residual risks / submission notes

- Report $\varepsilon$, iteration count, and projection set with every attack number.
- P01 CW vs RobustBench CW: different threat models / runtimes can flip which attack looks stronger; always state the library defaults used.
- Theory write-ups should keep the “sufficient ≠ necessary” wording on the FGSM increase condition (P4.1).
