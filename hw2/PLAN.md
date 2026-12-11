# SPML 40816 · HW2 — plan (scaffold, handout pending)

**Status: BLOCKED on input.** The repo contains no SPML HW2 handout
(`homeworks/` only has `HW1/`, `data/calendar.json` has no HW2 deadline, slides
stop at `Lec3.pdf`, `origin/main` has no other branch). The plan below is fixed
in structure; the part tables are filled the moment the PDF / ZIP lands in
`homeworks/HW2/`. Nothing is invented in the meantime.

Shared rules: `courses/_shared/hw-plans/{README,PLAN_TEMPLATE,TA_CHECKER_PROTOCOL}.md`,
`AGENTS.md`, skills `student-theory-solutions` and `student-simulation-notebooks`.

## 0. Lessons already paid for (SPML HW1 TA audit)

| HW1 failure | Prevention in HW2 |
|-------------|-------------------|
| Saved eval output ≠ shipped `model.pth` (80.53 vs 81.46) | Every metric cell is run **after** the final checkpoint is written, then JSON is read back and printed; `results.html` is generated from that JSON, not typed |
| "freshly re-trained" banner on a load-only path | Banner is a variable: `TRAINED_THIS_RUN` / `LOADED_FROM` |
| `critique.md` / HTML / stdout rounding drift (96.62 vs 96.63) | One `metrics.json`, one rounding helper (`fmt(x, 2)`) used by all outputs |
| Full-10k attack run outside notebook, notebook said "subset" | Long attacks run in the notebook (or a script whose stdout is pasted in a cell); strings generated from the same constants |
| Black-box Hölder / Lagrange / Cauchy–Schwarz / concentration | Local 2–3 line proof in the same step (Further block) |
| `model.pth` is a git-LFS **pointer** (133 bytes) in a plain clone | Run `git lfs pull` (or Kaggle dataset) before any re-exec; gate P3 checks `size > 1 MB` |
| `# TODO` in intro cell, wrong Colab name | `rg` stub gate H1 |

## 1. Schedule (theory ∥ simulation, two independent tracks)

| Phase | Theory track T | Simulation track S | Est. |
|-------|----------------|--------------------|-----:|
| 0 | Ingest PDF → extract part table → `theory/GATES.md` | Unzip → list TODO/points → `simulation/GATES.md`; machine probe (Kaggle GPU) | 40 min |
| 1 | Solve on scratch + numeric/`sympy` verification script (`verify_theory.py`) | Helpers + unit tests on CPU; smoke 1–2 epochs | 2–3 h |
| 2 | Write detailed walkthrough JSON + hints | Full run on Kaggle (T4/P100), save ckpt+metrics+figs | 2–4 h |
| 3 | Handwriting sheet (`handwrite_data.py`) | `results.html` generated from `metrics.json`, `ARTIFACTS.md` | 1–2 h |
| 4 | Emit md/tex/html, compile PDF (`tectonic`) | Cold re-exec / ckpt reload | 1 h |
| 5 | **TA checker** (separate agent) solves independently, grades | **TA checker** compares claim↔stdout↔file↔html, views every figure | 1–2 h |
| 6 | Fix → re-grade failing rows | Fix → re-run only affected cells | 1 h |
| 7 | Index card + calendar entry + semester submodule bump | | 20 min |

Tracks only share the index page and the `PLAN.md`; they can run as two agents.

## 2. Theory track T — part table (fill from the handout)

| ID | Problem | Sub-part | Asked | Method | Proof needed | Numeric check | Pts | C | Co | O | N | H | Verdict |
|----|---------|----------|-------|--------|--------------|---------------|----:|---|----|---|---|---|---------|
| T1.a | | | | | | | | ☐ | ☐ | ☐ | ☐ | ☐ | — |
| T1.b | | | | | | | | ☐ | ☐ | ☐ | ☐ | ☐ | — |
| … | | | | | | | | | | | | | |

Per-row deliverables (all must hold for PASS):
- **C** matches the checker's independent solution and a numeric/symbolic check in `verify_theory.py`.
- **Co** every sub-sub-part answered; each named tool (Hölder, Lipschitz concentration, Lagrange remainder, Cauchy–Schwarz, DP composition, …) stated with formula + why hypotheses hold *in that step*.
- **O** tightest correct bound / shortest valid argument; no overclaim ("tight" only with a witness).
- **N** orient → warm-up (toy numbers) → steps+why → corner/what-if → put together → further; reads like a student, not a textbook.
- **H** handwriting sheet: `Q / Write (numbered, reason per step) / Answer`, every step present, no study fluff, same final answer as detailed.

Likely SPML topics to prepare for (lecture arc, **not** a claim about the handout):
adversarial robustness and norms (done in HW1), then whatever Lec3+ introduces —
the teaching decks under `teach/content/modules/` are the first place to look
for background once the handout is known.

## 3. Simulation track S — step table (fill from the notebooks)

| ID | Notebook / part | Asked | Implementation | Test / assert | Artifact | Time | Pts | Correct | Complete | Metrics | Repro |
|----|-----------------|-------|----------------|---------------|----------|-----:|----:|---------|----------|---------|-------|
| S0 | all | Name/ID, seed, device, versions printed | | | `artifacts/metrics/env.json` | 5 m | — | ☐ | ☐ | — | ☐ |
| S1 | | | | | | | | ☐ | ☐ | ☐ | ☐ |

Required for every row: unit test on a toy case before any long run; smoke run;
full run; evaluation cell that **reloads the checkpoint**; figure saved to
`artifacts/figures/` **and** displayed; markdown answer tied to *these* numbers
(not generic prose); baseline comparison where the handout asks "does it help".

Compute: Mac has no CUDA. Heavy parts run on Kaggle (token placed at
`~/.kaggle/access_token`; push notebook with `kaggle kernels push`, pull outputs
with `kaggle kernels output`). Pin `seed`, `torch` version and dataset version
in `artifacts/metrics/env.json`.

## 4. Global gates

| ID | Gate | Evidence |
|----|------|----------|
| H0 | Name / ID filled | cell 1 |
| H1 | No stubs | `rg -n "TO DO|TODO|NotImplemented|^\s*pass\s*$|= None"` empty |
| P0 | Every claim has a file | `ARTIFACTS.md` paths all exist, weights > 1 MB (not LFS pointers) |
| P1 | `results.html` == stdout == `metrics.json` | script diff |
| P2 | Cold re-exec reproduces within tolerance | log |
| P3 | Large weights mirrored | public link |
| X1 | Theory ↔ practical consistency (e.g. norm / ε convention) | grep |
| X2 | Index card, calendar deadline, `homeworks/index.html` link, handwriting + detailed links, PDFs rebuilt | page diff |

## 5. Open questions for the owner
1. Handout PDF/ZIP for SPML HW2 (theory + practical) — where is it?
2. Due date (Persian + Gregorian) for `data/calendar.json`.
3. Is Kaggle GPU acceptable for the practical (no Colab / university cluster requirement)?
