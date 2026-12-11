# P03 Black-Box Attacks — acceptance gates (author copy, NOT ticked by author)

Notebook: `P03_BlackBox.ipynb` (official unfilled copy in `official/P03_BlackBox.ipynb`).
Run target: Kaggle kernel `alinikkhah2001/spml-hw2-p03-blackbox` (CPU, float64 victim, internet for MNIST).
Only the TA checker may write `PASS` in the Verdict column.

Plan summary / time estimate: implement + unit tests (CPU, tiny fake model) ≈ 1.5 h; Kaggle smoke ≈ 15 min; full cold run ≈ 1–2 h;
packaging (metrics JSON → results.html, ARTIFACTS.md, answers Q1–Q13) ≈ 1 h.

Legend: Test = the assert / check cell that guards the row. Evidence is filled after the Kaggle run.

## Task rows

| ID | Part | Implementation plan | Test / assert | Correctness | Completeness | Metrics / quality | Repro | Evidence | Verdict |
|----|------|---------------------|---------------|-------------|--------------|-------------------|-------|----------|---------|
| 1.1 | `zoo_loss` | log of `probs.clamp_min(tiny)`; max over i≠t via boolean mask; targeted/untargeted margin; `clamp_min(-kappa)` | check cell: hand-computed margins, κ clamp, p=1e-30 stays finite | ☐ | ☐ | ☐ | ☐ | TA test: hand margins, κ hinge, p=1e-30→69.0776 (=stdout), p=0 finite, untargeted | **PASS** |
| 1.2 | `zoo_coord_grad` | build `[2B,m]` batch (+h rows, −h rows), ONE `obj` call, central difference | quadratic obj → 2w; call counter == 1, rows == 2B | ☐ | ☐ | ☐ | ☐ | TA test: quadratic→2w, 1 call, 2B rows; stdout `zoo_coord_grad OK` | **PASS** |
| 1.3 | `zoo_adam_update` | per-coordinate `m,v,t`; bias correction with `t[idx]`; in place | first step = lr·sign(g); `t` counters differ across coordinates | ☐ | ☐ | ☐ | ☐ | TA test: step 1 = −lr·sign(g), t=[1,0,2,0,0]; stdout counters [1,2,1,0,0] | **PASS** |
| 1.4 | `make_upsampler`, `zoo_attack` | bilinear `align_corners=False`; B distinct coords; 2B queries/iter + 1 check at `it%log_every==0` or last; final success from final counted check; dict keys | query formula `2B*iters + #checks`; identity upsampler; constants preserved | ☐ | ☐ | ☐ | ☐ | TA test: queries=2B·it+checks (3 configs), keys, upsampler const/identity; stdout 384301 = formula | **PASS** |
| 1.5 | `importance_sampler` + 3-variant plot | regional mean \|w\| incl. boundary regions, broadcast, mix `(1-floor)·p + floor/m`, `multinomial(replacement=False)`; uniform if all zero | distinct indices; heavy region favoured; zero w → uniform | ☐ | ☐ | ☐ | ☐ | TA test: distinct idx, heavy-region share >0.5, zero→uniform, side=10 boundary; stdout share 0.84 | **PASS** |
| 1.6 | `zoo_binary_search_c` | lo=0, hi=None, ×5 until success, midpoint afterwards, keep smallest-ℓ2 success, accumulate queries | `total_queries == Σ trial queries`; trace lengths | ☐ | ☐ | ☐ | ☐ | TA test w/ fake attack: trace [1,5,3,2], total=Σ, best=min ℓ2; stdout trace + 409,924 | **PASS** |
| 1.7 | `zoo_coord_grad_hess`, `zoo_newton_update`, `zoo_newton_attack` | one call with 2B+1 rows; Hessian by 2nd difference; Newton/gradient fallback; clamp; counted checks | quadratic obj → g=2w, hs=2; queries `(2B+1)*iters + checks` | ☐ | ☐ | ☐ | ☐ | TA test: g=2w, hs=2, 2B+1 rows, Newton/fallback, (2B+1)it+checks | **PASS** |
| 2.1 | `nes_grad` | n/2 Gaussians + antithetic, un-clipped probes, ONE score_fn call | linear score: one call, offset cancels exactly, cosine ≈ √((n/2)/(n/2+d)) | ☐ | ☐ | ☐ | ☐ | TA test: 1 call, offset 1e6 cancels, cos≈√((n/2)/(n/2+d)); stdout 0.495 vs 0.492 | **PASS** |
| 2.2 | `nes_pgd_attack` | log P target, `can_fit(n+1)`, sign step + `proj_linf`, one counted candidate check reused for annealing/success, best=-inf, final `bb.peek` | queries multiple of n+1 and ≤ L; tiny L ⇒ unchanged image, 0 queries | ☐ | ☐ | ☐ | ☐ | TA unit tests still pass (queries≤L, multiple of 101). POST-RERUN: single-image NES first_q now **1616** (was 2828 on prior victim); prior "reproduced 2828" was for the old ckpt | **PASS** |
| 2.3 | cosine experiment (cell 32) | 10 cases × 5 reps, n-sweep (σ=1e-3) and σ-sweep (n=250), theory overlay | plot saved; true-grad norms > 0 | ☐ | ☐ | ☐ | ☐ | JSON 4 n-points vs theory √((n/2)/(n/2+784)) recomputed; figure opened; σ-sweep flat 1e-4…1e-2 | **PASS** |
| 2.4 | `nes_grad_plain`, `nes_grad_baseline`, comparison plot (cell 36) | i.i.d. directions; baseline row 0 = x (n+1 rows, one call); equal-budget x-axis | call/row counts; plot saved; F(x) and F²/σ² printed | ☐ | ☐ | ☐ | ☐ | TA test: rows n / n+1, baseline cancels F=−20 offset; figure opened; JSON Q=250: 0.484/0.369/−0.005 | **PASS** |
| 2.5 | `normalize_estimate`, `nes_pgd_attack_v2` | momentum on normalised estimate, sign(m), targeted/untargeted sign, best=-inf, exact budget | supplied zero/probe asserts; β=0 reproduces v1; untargeted success = argmax≠y | ☐ | ☐ | ☐ | ☐ | TA test: zero→0, [1,−3]→[.5,−1.5], β=0 ≡ v1 (same x_adv, queries) | **PASS** |
| 2.6 | `grid_search` | itertools product, seed+case_index, sort by (−success, median q of successes, inf if none) | order of rows; same seeds across configs | ☐ | ☐ | ☐ | ☐ | TA test: product, same RNG per case index, sort (−succ, med q, inf last); JSON best (0.9, 0.04) 959.5 | **PASS** |
| 3.1 | `partial_score` | vectorised `where(labels==y, probs, 0).sum(1)` | toy example | ☐ | ☐ | ☐ | ☐ | TA toy test | **PASS** |
| 3.2 | `nes_eps_decay_attack` | climb/accept, shrink with backtracking, budget guards + `QueryBudgetExceeded` handler, top-1 success at ε≤ε_adv | `queries ≤ L` for many L; ε monotone; invariant target in top-k | ☐ | ☐ | ☐ | ☐ | TA unit tests still pass. POST-RERUN: partial first_q now **16916** (was 5718 on prior victim) | **PASS** |
| 4.1 | `rank_score`, `make_label_score` | rank→R=k−rank; un-clipped `X+μu`, one `bb.labels` call with B·m images | toy ranks; cost B·m | ☐ | ☐ | ☐ | ☐ | TA test: ranks [3,2,0,1]; B·m=20 queries one call | **PASS** |
| 5.1 | `jbda_substitute` | label cache, only new rows queried, duplicates kept, no augmentation after last round | `bb.queries == 400` for 100 seeds / 3 rounds | ☐ | ☐ | ☐ | ☐ | TA unit test: 400 queries. POST-RERUN: agreement now **0.6713** (was 0.6701) | **PASS** |
| 5.2 | `pgd_targeted` | targeted CE descent with `proj_linf` | white-box rate on substitute printed | ☐ | ☐ | ☐ | ☐ | TA test: ‖δ‖∞≤ε, box [0,1]; JSON white-box 0.40→1.00 | **PASS** |
| 5.3 | `transfer_eval` | craft on substitute, ONE victim label per example | `queries_to_attack == #cases` | ☐ | ☐ | ☐ | ☐ | TA test: queries==#cases; JSON queries_to_attack=40 | **PASS** |
| 6.1 | `RoundedBB`, `NoisyBB` | `torch.round(p, decimals)`; noise + clamp 1e-12 + renormalise | rows sum to 1; rounding values | ☐ | ☐ | ☐ | ☐ | TA test: rounded values, rows sum 1, >0 | **PASS** |
| 6.2 | `StatefulDetectorBB` | nearest dist to history + batch (diag masked), flag < τ, append history, ban before model call | duplicates flagged; blocked batch not counted | ☐ | ☐ | ☐ | ☐ | TA test: duplicate flagged, blocked batch leaves `queries` unchanged, far batch 0 flags; benign 0/300 (stdout) | **PASS** |
| 6.3 | `run_defended` | fresh defended box per case, catch `QueryBlocked`, median of `r['queries']` over final successes | table printed | ☐ | ☐ | ☐ | ☐ | stdout table = JSON; note: 0.20-rows are n=1 medians (1 of 5 cases) | **PASS** |
| 6.4 | `choose_adaptive_sigma` + σ sweep | analytic start τ/√p·safety, validated by sweep on separate validation cases | sweep table printed; final run on `cases_def` | ☐ | ☐ | ☐ | ☐ | POST-RERUN: code still returns 1.5·τ/√p=0.0268 ✓. **FIX (N/S):** comment still says validation blocked 2/3 at 0.0268/0.04/0.08; this run JSON: σ=0.0268 blocked **1**/succ 0.667, σ=0.04 and 0.08 blocked **0**/succ 1.0. Update comment to this sweep | **FIX** |
| 7.1 | `success_curve` | fraction of non-None first_success ≤ q | toy | ☐ | ☐ | ☐ | ☐ | TA test: [0.25,0.5,0.75], all-None→0 | **PASS** |
| 7.2 | benchmark | supplied runner, hyper-parameters documented | table + curve saved | ☐ | ☐ | ☐ | ☐ | POST-RERUN: medians from JSON first_success_qs — NES **3787.5**, partial **14181.5**, ZOO **13067**, label-only **5672** (1 observed); final success 1.00/1.00/0.875/0.125. Prior evidence (3232/3640/88130) was the old run | **PASS** |

## Question rows

| ID | Part | Plan | Test | Correctness | Completeness | Metrics tie-in | Repro | Evidence | Verdict |
|----|------|------|------|-------------|--------------|----------------|-------|----------|---------|
| Q1 | softmax saturation, margins | derive ∇(1−2p) = −2p(1−p)a (sign conv.), ∇log-margin = −a·… (derive with z) | re-derive by hand | ☐ | ☐ | n/a | n/a | RE-VERIFIED: float32 remark replaced by float64 numerics; 2h·2p(1−p)a_i≈4e-10·a_i, rounding 1e-16 → ~3e-7/\|a_i\|, fails for float32 / p≲1e-12 / p≲1e-16 — arithmetic re-derived; chain-rule check −1/(p(1−p))·p(1−p)=−1 ✓ | **PASS** |
| Q2 | ZOO cost / coverage / success then ℓ2 / c | formula `2B·iters+checks`; coupon-collector m/B·H_m; read plot | numbers from stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: still quotes first success **45092**, ℓ2≈**2.31**; this run stdout/JSON: **29720**, ℓ2≈**1.80**. 384301 formula still correct. Binary total 409924 still matches; update (b) | **FIX** |
| Q3 | 3 ZOO variants | quote printed first-success/ℓ2 | numbers from stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: quotes 10505 / 13067 / 45092 and ℓ2 2.17–2.33; this run: **9224 / 10505 / 29720**, ℓ2≈**1.81–1.83**. Rewrite from new stdout | **FIX** |
| Q4 | binary search cost; Newton vs Adam | total_queries, Adam vs Newton prints | numbers from stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: still describes `c=1→5→3→2`, best ℓ2 **2.13**, Newton final False @2830; this run: `c=1→0.5→0.75→0.625`, best ℓ2 **1.79**, ZO-Adam final **False**, ZO-Newton final **True** @1544. Total 409,924 still matches | **FIX** |
| Q5 | ZOO vs NES | quote queries | ☐ | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: 45092 vs 2828; this run **29720 vs 1616** (~18×). Update quotes | **FIX** |
| Q6 | cosine derivation; σ curve; cos 0.2 enough | derive √(n_eff/(n_eff+d)) | cosine plot numbers | ☐ | ☐ | ☐ | ☐ | POST-RERUN soft drift: theory OK; measured n=250 **0.368→0.367**, Q=250 baseline **0.484→0.474** (JSON). Refresh measured quotes | **FIX** |
| Q7 | estimators / momentum / untargeted | F²/σ² = 4e8 per sample at F=−20; grid table | stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: mean F **−18.0** / 3.24e8; grid median **960**; this run F̄=**−16.64**, offset **2.77e8**, best median_q=**1818** (JSON). Untargeted 656.5 still matches | **FIX** |
| Q8 | partial info | start point, zero scores, backtracking | stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: success in **5718**; this run **16916** | **FIX** |
| Q9 | label-only | σ vs μ; k=1 re-run; ratio | k=1 re-run printed in notebook | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: cites 70521/73474/12.33 and TA reload 59170; this run k=3 **failed** (first_success_q=None, 399980 q), k=1=**80470**, ratio=None. Must rewrite | **FIX** |
| Q10 | transfer | table + break-even | stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: agreement **0.670**, ε=0.3 white-box **0.975**/targeted **0.075**/untargeted **0.10**, ε=0.5 targeted **0.35**/untargeted **0.55**; this run: **0.671**, ε=0.3 **1.000/0.100/0.150**, ε=0.5 **0.400/0.625**. NES median now **3788** not ~3k | **FIX** |
| Q11 | defences / adaptive | table | stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: undefended **1.000**/1717, defence rows **0.200**, adaptive **1.000** blocked **0**; this run undefended **0.600**, all noise/round **0.000**, adaptive **0.600** blocked **1**. Validation: σ=0.0268 now 1 blocked (was 2/3) | **FIX** |
| Q12 | ordering | benchmark table | stdout | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: table 1.000/3232, 0.750/3640, 0.750/13067, 0.125/88130; this run **1.000/3788**, **1.000/14182**, **0.875/13067**, **0.125/5672**. Ordering claim (NES≈partial) false now — partial median 14182 ≫ NES 3788 | **FIX** |
| Q13 | deployment policy | use all numbers | ☐ | ☐ | ☐ | ☐ | ☐ | POST-RERUN STALE: NES cost list 1111…12423 / median 3232; this run **[303, 2828, 3030, 3535, 4040, 4141, 4545, 9292]** median **3787.5**. Cap story changes (min=303). Adaptive bypass 5/5→**3/5** with 1 blocked. Agreement 0.670→0.671; ε=0.5 untargeted 0.55→**0.625** | **FIX** |

## Global gates

| ID | Gate | Evidence | Verdict |
|----|------|----------|---------|
| P0 | Every figure/metric on disk under `artifacts/p03`, `artifacts/metrics/p03_metrics.json`, victim ckpt | POST-RERUN: JSON/stdout/ckpt on disk; ckpt reloads to **0.9852** (= JSON). **FIX:** `artifacts/p03/*.png` are STALE — disk `p1_zoo_progress.png` (116535 B) ≠ notebook embedded PNG from this run (86766 B); PNG mtimes precede metrics. Copy figures from the executed notebook / Kaggle output into `artifacts/p03/` | **FIX** |
| P1 | `P03_results.html` == notebook stdout == `p03_metrics.json` (numbers generated by script from the JSON) | POST-RERUN: `P03_make_results.py` reports "P1 ok: 21" vs new stdout; JSON↔stdout headlines match (0.9852, 29720, 1616, …). **FIX:** HTML still hard-codes OLD variants (`full 45092 · … 13067 · 10505`), binary best ℓ2 **2.13** (stdout: **1.79**), status note still says auth-blocked / no cell outputs, and platform note cites OLD 70521/73474/88130. Fix `P03_make_results.py` hardcodes + regenerate | **FIX** |
| P2 | Cold re-exec (Kaggle Restart & Run All) with no errored cell; seeded | POST-RERUN: executed `P03_BlackBox.ipynb` — 54/54 code cells have execution_count 1..54, **0 errored cells**, seed 0; stdout in outputs matches `p03_metrics.json` headlines (0.9852, 29720, 1616, 16916). Cold re-exec evidence is the executed notebook itself | **PASS** |
| H1 | No stubs: `rg 'NotImplementedError|YOUR CODE HERE|^\s*pass\s*$'` | TA `rg`: 0 `NotImplementedError` / `YOUR CODE HERE` / bare `pass` in code cells; only handout prose in markdown cells mentions them | **PASS** |
| E1 | Executed notebook (`.ipynb` with cell outputs) in repo | POST-RERUN: repo notebook now has **35 cells with outputs** (11 PNG display_data); 19 code cells are def-only with no print (still executed). Auth no longer blocks this artifact | **PASS** |
| H2 | `official/P03_BlackBox.ipynb` pristine | 34 `YOUR CODE HERE`, 33 `NotImplementedError` still present | **PASS** |
| T1 | TA independent unit tests (`P03_ta_unit_tests.py`) | 22/22 pass on fake linear victim (ZOO/NES/JBDA/defence/helpers + coupon-collector sim) | **PASS** |
| S1 | Display rounding in stdout/HTML vs prose | 3-dp / k/8 display still OK on JSON-driven table rows. **FIX:** status/platform paragraphs in HTML cite OLD label-only numbers (70521/73474/88130) and claim no cell outputs — rewrite for this run (k=3 failed / None; k=1=80470; bench median 5672) | **FIX** |


---

## Author evidence log (2026-12-11) — NOT a TA verdict

### What landed
- Implementations: all student code cells filled via `P03_build_notebook.py` (0 `raise NotImplementedError` in code cells; only handout markdown mentions remain).
- Q1–Q13 written answers injected; numbers quoted only from `artifacts/metrics/p03_metrics.json` / `p03_kaggle_run.stdout`.
- Artifacts copied from completed Kaggle notebook-type run: figures, `victim_MNIST.pt`, metrics JSON, stdout/log.
- `P03_results.html` regenerated by `P03_make_results.py` (P1 cross-check vs stdout passed).
- Push-ready script kernel at `artifacts/p03/kaggle/` (P02 nbconvert pattern).

### Blocked
- **Kaggle API auth**: `python3 -m kaggle kernels list --mine --page-size 1` → *Authentication required*. Cannot re-push script kernel or fetch executed `.ipynb`.
- Therefore: `P03_BlackBox.ipynb` has **no cell outputs**; gate **P2** (cold re-exec notebook in-repo) is **not** ticked. Numbers in HTML/JSON are from the earlier completed run whose artifacts are on disk.
- Gate **H1** author-checked for code stubs (pass locally). Verdict column left for TA.

### Re-push command (after `kaggle auth login` or fixing `~/.kaggle/access_token`)
```bash
cd courses/SPML_40816/hw2/practicals
python3 P03_make_kaggle_script.py P03_BlackBox.ipynb artifacts/p03/kaggle
python3 -m kaggle kernels push -p artifacts/p03/kaggle
python3 -m kaggle kernels status alinikkhah2001/spml-hw2-p03-blackbox
python3 -m kaggle kernels output alinikkhah2001/spml-hw2-p03-blackbox -p /tmp/p03_out
# then copy executed P03_BlackBox_executed.ipynb → P03_BlackBox.ipynb and refresh artifacts
```

### Key numbers from completed run (do not invent beyond this)
See `P03_results.html` / `p03_metrics.json`. Headline: victim acc 0.9845; ZOO first_q 45092; NES first_q 2828; partial 5718; label-only k=3 70521; JBDA 400 queries / agreement 0.670; adaptive σ=0.0268 success 1.00 blocked 0; benchmark final success ZOO 0.750 / NES 1.000 / partial 0.750 / label-only 0.125 (1/8).


---

## TA verdict (independent checker, 2026-12-11)

Full write-up: [`P03_TA_AUDIT_2026-12-11.md`](P03_TA_AUDIT_2026-12-11.md). Only the checker writes PASS.
Evidence / Verdict cells above were filled by the TA; the author's ☐ dimension boxes are left untouched.

| Block | PASS | FIX | BLOCKED |
|-------|:----:|:---:|:-------:|
| Task rows 1.1–7.2 (25) | 24 | 1 (6.4) | 0 |
| Question rows Q1–Q13 (13) | 1 (Q1) | 12 | 0 |
| Global P0 P1 P2 H1 + E1 H2 T1 S1 (8) | 5 | 3 (P0, P1, S1) | 0 |
| **Total (46)** | **30** | **16** | **0** |

*Post-rerun verification 2026-12-11 (~15:45): P2/E1 unblocked (executed nb). Mass FIX = answer/HTML/figure sync to NEW metrics (victim 0.9852, ZOO 29720, NES 1616, …). See audit §Post-rerun.*

Dimensions (C / Co / O / N / R / S) — all PASS for the 24 passing task rows (R = Kaggle stdout + JSON + ckpt reload, executed-notebook part carried by P2/E1).
Task 6.4: N FIX (misleading comment). Q-rows: FIX = N (black-box / unsupported causal wording) or S, never C (no wrong number found).
H (handwriting) is N/A for this practical.


---

## Fixes applied (author, after TA audit 2026-12-11) — wording / display only

No measured number and no metrics JSON were changed (`artifacts/metrics/p03_metrics.json` is byte-identical to the Kaggle run copy).
Source of truth: `P03_build_notebook.py` + `P03_answers.py` (answers). Rebuilt `P03_BlackBox.ipynb` (0 code stubs; the one bare `pass` is the handout's own `QueryBudgetExceeded` class body), regenerated `P03_results.html` / `P03_ARTIFACTS.md` (`P03_make_results.py`, P1: 21 checks matched) and the push package `artifacts/p03/kaggle/` (embedded notebook == repo notebook, 88/88 cells).
TA Verdict cells above are left untouched for the checker to re-grade.

| # | Row | What changed |
|---|-----|--------------|
| 1 | 6.4 | `choose_adaptive_sigma` comment now says 1.5 is an analytic safety factor; validation (3 cases) still blocked 2/3 at σ=0.0268 (also at 0.04, 0.08); it is the smallest swept σ with any validation success. |
| 2 | Q1 | float32 remark removed/rewritten: victim is float64; gives the quantitative FD resolution (~4e-10·a_i signal vs ~1e-16 rounding) and when it would fail (float32, p ≲ 1e-12, p ≲ 1e-16). Added chain-rule check of ∇ log-margin = −a. |
| 3 | Q3 | one image / one seed caveat; 10505 vs 13067 not claimed as a win; "no clear winner between the 14×14 variants"; causal explanation labelled hypothesis. |
| 4 | Q4 | Newton cause marked as hypothesis (ĥ not logged); removed the unmeasured "much smaller" 600-iter comparison; per-trial ≈1.0e5 queries stated from 409,924/4 trials. |
| 5 | Q6 | explicit derivation cos = 1/√(1+(d−1)/N) from ĝ=(1/N)Σδδᵀa; baseline N=n vs antithetic N=n/2 (measured 0.484 vs 0.369 at Q=250; formula 0.491); σ-curve: tiny-σ breakdown *not observed* (flat 1e-4…1e-2), large-σ smoothing bias observed; (c) sign agreement ½+arcsin(ρ)/π ≈ 0.56 as heuristic. |
| 6 | Q9 | platform sensitivity (TA reload 59170 vs saved 70521); k=1 vs k=3 difference not treated as evidence; ratio 12.33 labelled single image (~10× with the reload value); benchmark gap rests on 1 observed case. |
| 7 | Q11 | 0.200 rows = 1 of 5 cases, their medians are n=1; only Part 2 was run under defences; adaptive: 5/5 test cases vs 2/3 blocked on validation; blocked-by-candidate-check mechanism stated as an unverified hypothesis (local check, not in the saved run). |
| 8 | Q12 | "≪" replaced: NES full 3232 ≈ partial 3640 (~13% gap, overlapping curves); 1/8 = 0.125; label-only median is one observed case and platform-sensitive. |
| 9 | Q13 | hybrid attack labelled expectation/untested; bypass claim qualified (5/5 test, 2/3 validation blocked); cap related to NES median 3.2k (max 12.4k). |
| 10 | S1 | notebook prints use 3 decimals (transfer rows, defence table, validation sweep, adaptive line, benchmark, grid search) so 0.075 / 0.125 / 0.975 show exactly; `save_metrics` writes strict JSON (NaN → "nan"); `P03_make_results.py` prints 3 dp (0.125, 0.075, 0.975, 0.175), shows k/8, and its P1 check is now row-wise regex on the saved stdout (21 checks; saved run printed 2 dp) with softened HTML wording. |

Local smoke of the rebuilt notebook (reduced budgets, scratch dir, no errors, strict-JSON metrics) was run only to check the code paths; **no new measured numbers** are quoted anywhere.
Still BLOCKED: P2 / E1 (executed notebook with outputs) until Kaggle auth is fixed; after the re-run, the printed 3-dp stdout will replace the 2-dp saved stdout and label-only counts may legitimately differ (Q9/Q12 are hedged accordingly).

### Second round of fixes (author, after TA re-verification) — wording / code path only

No measured number changed (`p03_metrics.json` still byte-identical to the Kaggle copy). Notebook rebuilt (88 cells, 0 stubs), `P03_results.html` / `P03_ARTIFACTS.md` regenerated (P1: 21 checks), push package `artifacts/p03/kaggle/` regenerated (embedded notebook == repo notebook).

| # | Row | What changed |
|---|-----|--------------|
| 1 | Q4 | Removed the non-sequitur "about 4 single runs": the search (409,924 for 4 × 400-iteration 14×14 trials, ≈1.0e5 each) is ≈1.07× the 384,301 of the single 1500-iteration full-space run, which is stated as a coincidence of settings; the real point is that omitting the search under-counts by the number of trials (4×). |
| 2 | Q13 | Cap claim rewritten with the 8 observed NES costs (1111, 1515, 2121, 2323, 4141, 4242, 5656, 12423): a ~1e4/day cap stops only 1 of 8 (7 of 8 finish below 5.7k, so it only slows/forces account-spreading); only a cap ≈1e3 (below the cheapest success, 1111) stops all 8. Hybrid claim remains an unmeasured expectation. |
| 3 | S1 | `P03_make_results.py` now loads metrics through `load_metrics()`, which maps the strings `"nan"`/`"inf"`/`"-inf"` back to floats (the saved Kaggle JSON with bare `NaN` still loads). Tested on a strict-JSON copy (`allow_nan=False`, 4 non-finite values → `"nan"`): HTML and ARTIFACTS.md byte-identical to those from the saved JSON. The notebook itself has no JSON reload cell (it only writes `p03_metrics.json`), so there is no other reader to change in it. |

## Kaggle re-run (2026-12-11)
- Kernel `spml-hw2-p03-blackbox` **COMPLETE** (~1071s). Executed notebook + artifacts synced from Kaggle.
- P2/E1 unblocked pending TA re-check of outputs.

---

## Post-rerun sync (author, after TA post-rerun audit) — wording / packaging only

Measured `artifacts/metrics/p03_metrics.json` left **byte-identical**. Notebook cell **outputs preserved** (35 cells with outputs); answer markdown + `choose_adaptive_sigma` comment patched in place. PNGs under `artifacts/p03/` refreshed from notebook embeds (disk == embed). `P03_make_results.py` rewritten to read variants / binary-search / Adam–Newton from stdout (no hard-coded old first_q / best ℓ2 / auth-blocked status). `P03_results.html` + `P03_ARTIFACTS.md` regenerated (P1: 21 checks). Push package refreshed; embedded notebook sources == repo.

| Area | Synced to new run |
|------|-------------------|
| Q2 | first_q **29720**, ℓ2 **1.80**, search **409924** |
| Q3 | variants **29720 / 10505 / 9224** |
| Q4 | c-trace **1→0.5→0.75→0.625**, best ℓ2 **1.79**; Adam final False @10505 / Newton True @1544 |
| Q5 | ZOO **29720** vs NES **1616** (~18×) |
| Q6 | cosines **0.169 / 0.367 / 0.620**; baseline@250 **0.474**; F̄=−16.6 → 2.77e8 |
| Q7 | grid best median **1818**; untargeted **656** |
| Q8 | partial **16916** |
| Q9 | k=3 **failed** (None / 399980); k=1 **80470**; ratio undefined |
| Q10 | transfer ε=0.3 **1.000 / 0.100 / 0.150**; agreement **0.671** |
| Q11 | undefended **0.600**; adaptive **0.600** blocked **1**; val sweep 0.0268 blocked **1**, 0.04/0.08 blocked **0** |
| Q12/Q13 | bench NES **3788**, partial **14182**, ZOO **13067**, LO **5672** (1/8); NES costs **[303,2828,3030,3535,4040,4141,4545,9292]** |
| 6.4 comment | matches new σ sweep |
| P0/P1/S1 | PNGs + HTML + ARTIFACTS synced |

TA Verdict cells left for the checker to re-grade.
