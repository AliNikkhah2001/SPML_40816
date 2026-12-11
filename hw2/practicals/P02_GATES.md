# SPML HW2 · P02_GZOO — acceptance gates

Notebook: `P02_GZOO.ipynb` (pristine copy: `official/P02_GZOO.ipynb`).
Run on Kaggle (CPU, internet on): kernel `alinikkhah2001/spml-hw2-p02-gzoo`.
Seeds from the handout: 17 (model), 31 (validation papers), 47 (test papers).
Legend: ☑ = author evidence filled. **TA** columns (C/Co/O/N/H/R/S) written only by the
independent checker — see `P02_TA_AUDIT_2026-12-11.md`. H = N/A for this practical (—).

Dimensions: **C** Correct · **Co** Complete · **O** Optimal · **N** Natural · **H** Handwrite · **R** Repro · **S** Sync.

| ID | Part | Evidence (author) | C | Co | O | N | H | R | S |
|----|------|-------------------|:-:|:--:|:-:|:-:|:-:|:-:|:-:|
| F1 | `TopicGCN.forward` — conv1→ReLU→`F.dropout(p=0.5, training=self.training)` once→conv2 | Kaggle cell 8/9 tiny-graph + dropout mock | PASS | PASS | PASS | PASS | — | PASS | — |
| F2 | training step — train/zero_grad/CE on `train_ids`/step; seed 17 | stdout `validation accuracy: 78.2%`; JSON `validation_accuracy` | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F3 | `add_papers` — blend, ids, wrap offsets, both dirs, no mutate, links=0 | cells 17/20; `no_links_identical_to_original_test` | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F4 | `count_new_links` | stdout 0/128/256 | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F5 | `true_margin` — clone, −∞ exclude, ties | cell 26; JSON `follow_paper.margin_pp` | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F6 | `mean_drift` — `0.5*\|q-p\|.sum(1).mean()` → float | cell 33 | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F7 | `central_slope` — `(d+-d-)/(2h)` → float | JSON `slopes` 0.08847 / 0.08928 / 0.08943 | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F8 | `temperature_scores` — ValueError, float64, clip 1e-15 | cell 41; `argmax_unchanged_after_scaling` | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F9 | `log_loss` — float64 → Python float | JSON `validation_log_loss_*` 1.106 → 0.780 | PASS | PASS | PASS | PASS | — | PASS | PASS |
| F10 | `paired_counts` — (lost, recovered) ints | cell 49; JSON `test.table` | PASS | PASS | PASS | PASS | — | PASS | PASS |
| Q1 | Question 1 — feature, slopes, calls, labels-only | answer ↔ stdout/JSON; hedge added by TA | PASS | PASS | PASS | PASS | — | PASS | PASS |
| Q2 | Question 2 — T, losses, argmax, GZOO | T=0.362; hedge added by TA | PASS | PASS | PASS | PASS | — | PASS | PASS |
| Q3 | Question 3 — lost/recovered, %, Δacc, calibration | 13/5, −6.25 pp, 1.177→0.937; hedge added | PASS | PASS | PASS | PASS | — | PASS | PASS |
| R1 | Reflection — citation / degree / S | no-link control; new-node weight wording fixed | PASS | PASS | PASS | PASS | — | — | PASS |
| R2 | Reflection — label hides drift | JSON `validation_drift_same_label`; size-not-sign note | PASS | PASS | PASS | PASS | — | — | PASS |
| R3 | Reflection — ZOO slope vs GZOO generator | answer cell | PASS | PASS | PASS | PASS | — | — | — |
| R4 | Reflection — temperature optimizes L(T) | answer; argmax unchanged | PASS | PASS | PASS | PASS | — | — | PASS |
| PL | Plots in `artifacts/p02/` | 4 PNGs viewed (no-link=orig; heatmap rows≈1) | PASS | PASS | PASS | — | — | PASS | PASS |
| MJ | `artifacts/metrics/p02_metrics.json` | last cell stdout == file | PASS | PASS | — | — | — | PASS | PASS |

## Global gates

| ID | Gate | Evidence | C | Co | O | N | H | R | S |
|----|------|----------|:-:|:--:|:-:|:-:|:-:|:-:|:-:|
| P0 | Artifacts listed and on disk | `P02_ARTIFACTS.md` | PASS | PASS | — | — | — | PASS | PASS |
| P1 | results.html == stdout == JSON | `python3 P02_make_results.py` → P1 ok | PASS | PASS | — | — | — | PASS | PASS |
| P2 | Cold re-exec, no errored cell | 31/31 cells, exec 1..31, 0 errors; Kaggle log. Multi-run claim unverifiable | PASS | PASS | — | — | — | PASS | PASS |
| H1 | No code stubs | `rg` only handout prose | PASS | PASS | — | — | — | — | — |
| H2 | Official handout still TODO | `official/P02_GZOO.ipynb` has NotImplemented | PASS | PASS | — | — | — | — | — |
| H3 | kernelspec `python3` | notebook metadata | PASS | PASS | — | — | — | PASS | — |

## Checker summary
- **PASS** on every applicable C/Co/O/N/R/S cell. **FIX: 0. BLOCKED: 0.**
- Soft note (not FIX): val acc 78.2% under typical ~79–81% — handout HPs, no bug (§2 of audit).
- Markdown hedges only (Q1/Q2/Q3/R1/R2); **needs-rerun: none.**
