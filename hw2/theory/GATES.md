# SPML 40816 · HW2 theory — plan + gate table

Handout: `SPML-HW2-Theoretical.pdf` (4 problems, 100 points, due 20 Azar = 11 Dec 2026).
Author: theory-author agent. Checker: separate TA agent (only it may write `Verdict`).
Handout says **"Write your solutions by hand"** → the *handwriting sheet*
(`theory-solutions-handwrite.html` / `theory/hw2-theory-handwrite.pdf`) is the submission
artifact; the detailed walkthrough (`theory-solutions.html` / `theory/hw2-theory-qa.pdf`) is for study.

Gate letters (see `courses/_shared/hw-plans/TA_CHECKER_PROTOCOL.md`):
Correct · Complete · Optimal · Natural · Handwrite. In the columns below
`author` = the author's own self-check (evidence is `verify_theory.py` check name or section);
**Verdict column written by the independent TA checker — see `TA_AUDIT_2026-12-11.md`.**

Evidence for every *Numeric check* cell: run `python3 verify_theory.py` (prints `PASS …` lines).

## Part table

| ID | Pts | Asked | Method / key idea | Numeric check (`verify_theory.py`) | Correct | Complete | Optimal | Natural | Handwrite | Verdict |
|----|----:|-------|-------------------|------------------------------------|---------|----------|---------|---------|-----------|---------|
| P1.1 | 6 | Prove ε < m/L_g ⇒ c(x+δ)=c(x) ∀‖δ‖≤ε (MVT + Cauchy–Schwarz); why failure ≠ adversarial example | φ(t)=g(x+tδ), MVT on [0,1], CS (proved locally), strict ineq. for sign; counterexample g=1+0.05 sin(20z) with L_g=1 and tight linear g at ε=m/L_g | `p1_1_*` (random C¹ g, linear tight case, wiggly counterexample) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P1.2 | 8 | Derive & prove certified radius ε < M/(2 L_z), strict | each logit moves ≤ L_zε: top drops, runner-up rises ⇒ gap ≥ M − 2L_zε; tie at equality; tightness example z=(L_z x,−L_z x); remark √2 L_z if vector map is L_z-Lipschitz | `p1_2_*` (linear logits, random search near radius, tight 2-class witness) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P1.3 | 6 | Prove z̲_ŷ > max z̄_j ⇒ certified; why failure ≠ non-robust; tightness vs strength | chain z_ŷ(x+δ) ≥ z̲_ŷ > max z̄ ≥ z̄_j ≥ z_j(x+δ); dependency-problem counterexample z=(1+x, x) on [−1,1]; sound-but-incomplete | `p1_3_*` (interval bounds on linear logits vs exact margin) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P2.1 | 7 | R_rob ≥ R; 0 ≤ R_rob−R ≤ L_ℓ ε; meaning | δ=0 admissible ⇒ max ≥ ℓ; Lipschitz ⇒ max ≤ ℓ+L_ℓε; take expectations (monotone, linear, integrable); tightness: linear loss | `p2_1_*` (Monte Carlo, linear loss attains L_ℓε, logistic loss) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P2.2 | 7 | Taylor + Cauchy–Schwarz ⇒ max ≈ ℓ+ε‖∇ℓ‖, maximizer δ*=ε∇ℓ/‖∇ℓ‖ | CS proved from a norm identity; equality case; max attained (continuous on compact, explicit); error ≤ ½Λε² via integral remainder (honest "≈") | `p2_2_*` (maximizer, equality, error bound with Hessian bound, quadratic witness) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P2.3 | 6 | AT ≈ min E[ℓ+ε‖∇ℓ‖]; why penalises sensitivity; one limitation | linearity of E; ‖∇ℓ‖ = max directional slope; limitation: remainder ½Λε², curvature example ℓ=Λx²/2 with ∇ℓ=0, ReLU kinks/regions, gradient masking | `p2_3_*` (regulariser vs exact inner max on logistic loss, curvature witness) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P3.1 | 5 | f in terms of logits; f=−κ iff z_t−z_j ≥ κ ∀j≠t | log-softmax difference = logit difference (log-sum-exp cancels); max{·,−κ}=−κ iff inner max ≤ −κ | `p3_1_*` (random logits vs softmax definition, κ cases) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P3.2(i) | 5 | smooth expression for f(x+s e_i) on segment; Taylor at ±h | uniqueness + strictly above −κ ⇒ f=φ(s)=(z_j*−z_t)(x+se_i); Lagrange remainder at ±h; ∂_i f = φ′(0) | `p3_2i_*` (Taylor remainders on cos-type φ) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P3.2(ii) | 7 | |ĝ_i−∂_i f| ≤ c0 B h²; query count | subtract expansions: ĝ_i=φ′(0)+h²(φ‴(ξ₊)+φ‴(ξ₋))/12 ⇒ c0=1/6, tight for φ=Bs³/6; 2d queries (no f(x) needed) | `p3_2ii_*` (bound on cos/sin/exp-type, tightness, random B) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P3.3 | 8 | one-sided derivs of f(x,1) at 0; ĝ_1; meaning of limit | f=max(1+x,1−2x) near 0 (−κ inactive since f ≥ 1); right 1, left −2; ĝ_1=−1/2 ∀h>0; limit = average of one-sided slopes, f not differentiable; −1/2 is a subgradient but ZOO moves off the minimiser | `p3_3_*` (sympy, κ-independence, numeric h) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P4.1(i) | 4 | J as integral; ∇_x log π | J=∫S π dw; log π=−‖w−x‖²/(2σ²)+c ⇒ (w−x)/σ² | `p4_1i_*` (sympy / finite differences) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P4.1(ii) | 10 | ∇J=E[S(x+σξ)ξ]/σ; justify differentiating under integral (domination, C_ρ) | ∇π=π∇log π, w=x+σξ; MVT on difference quotient; bounds ‖w−u‖≤‖w‖+ρ≤max(1,ρ)(1+‖w‖), ‖w−u‖²≥‖w‖²/2−ρ²; C_ρ=A max(1,ρ)e^{ρ²/(2σ²)}/((2π)^{d/2}σ^{d+2}); integrable dominator; DCT; continuity of partials | `p4_1ii_*` (grid check that C_ρ-bound holds, 1-D cubic ∇J, MC) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P4.2 | 7 | antithetic ĝ_NES; unbiased; query count n=2m | ξ→−ξ symmetry ⇒ E[ξS(x−σξ)] = −E[ξS(x+σξ)]; E ĝ=∇J; 2m=n queries | `p4_2_*` (MC unbiasedness on S=w₁³+sin) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P4.3(i) | 5 | Z_i; ∇S(0); E[Z_i] | Z=σ²ξξ₁³, ∇S(0)=0, E Z=3σ²e₁ (=∇J(0)) | `p4_3i_*` (sympy moments, MC) | author | author | author | author | author | PASS (TA 2026-12-11) |
| P4.3(ii) | 9 | E‖ĝ−∇S(0)‖² in n,d,σ; surviving term | E‖Z‖²=σ⁴(15d+90); bias–variance ⇒ 9σ⁴+(2σ⁴/n)(15d+81); 9σ⁴ = ‖∇J−∇S‖² remains | `p4_3ii_*` (sympy exact, MC several (d,n)) | author | author | author | author | author | PASS (TA 2026-12-11) |

## Cross-cutting gates (author status)

| Gate | Evidence | Status |
|------|----------|--------|
| Every named tool (MVT, Cauchy–Schwarz, Taylor/Lagrange/integral remainder, dominated convergence, Lipschitz, monotone expectation, change of variables) stated with formula + why hypotheses hold in the same step | detailed + handwrite text | author |
| Strict vs non-strict inequality / ties discussed (P1.1, P1.2, P1.3, P3.1, P3.3) | corner blocks | author |
| Honest "≈" in P2.2 / P2.3 (error ½Λε², not exact) | P2.2 steps, P2.3 corner | author |
| P4.1(ii) domination proof fully written in **handwriting** sheet too | `theory/handwrite_data.py` key `4.1ii` | author |
| md / tex / html / pdf carry same finals | regenerated by `_gen_walkthrough.py` + `_emit_handwrite.py` | author |
| Index card + calendar + homeworks/index | `hw2/index.html`, `homeworks/index.html`, `data/calendar.json` | author |
| PDFs rebuilt after last text change | `theory/hw2-theory-qa.pdf`, `theory/hw2-theory-handwrite.pdf` | author |

## Open points for the checker (handout wording)

* P1.3: the PDF text lost the underline/overline on the bounds; read as
  `z̲_ŷ ≤ z_ŷ(x+δ)` (lower) and `z_j(x+δ) ≤ z̄_j` (upper).
* P3.3: `κ` is not fixed; answer shown to be independent of κ ≥ 0 (f ≥ 1 near x=0).
* P3.2: "queries" counted as evaluations of `f` (each costs one query of F); `f(x)` is not needed.
* P2.3: the handout asks for C² loss; ReLU networks violate it (kinks) — discussed as the limitation.
* P4.3: `ĝ_NES(0) = (1/m) Σ Z_i` with `Z_i = (1/2σ) ξ_i [S(σξ_i) − S(−σξ_i)]`; `n = 2m`.

## Build / evidence log (author)

* `python3 verify_theory.py` → 67 `PASS` lines (TA added 2 non-tautological checks), `ALL CHECKS PASSED` (saved in `verify_output.txt`).
* Sources: `content_p1..p4.py` (detailed, with notation/watch/in-words/visual/warm-up/steps+why/corner/final/further),
  `handwrite_data.py` (Q / Write / Answer), `_gen_walkthrough.py`, `_emit_handwrite.py`, `walkgen_common.py`
  (build-time MathJax → inline SVG via `prerender_math.js`; `npm install` in this folder; `node_modules/` is git-ignored).
* Outputs: `solutions-walkthrough.md`, `hw2-theory-qa.tex/.pdf`, `../theory-solutions.html`,
  `solutions-handwrite.md`, `hw2-theory-handwrite.tex/.pdf`, `../theory-solutions-handwrite.html`.
* PDFs compiled with `pdflatex` (TeX Live 2024; `tectonic` is not installed): detailed 31 pages, handwriting sheet 6 pages.
* Handwriting sheet ≈ 1/3 of the detailed word count (not 1/4–1/5): kept every step + one-clause reason, the full
  domination proof for P4.1(ii), explicit constants (c0 = 1/6, C_ρ, 9σ⁴ + 2σ⁴(15d+81)/n) and tie/strictness remarks.
* Links: `../index.html` (new), `../../homeworks/index.html` (card + nav), `../../data/calendar.json` (2026-12-11 event).
  `../../assets/student-theory.css` refreshed from `_shared/student-theory.css` + a `.further` rule.
