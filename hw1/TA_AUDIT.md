# SPML HW1 — TA final audit (ordered)

Scope: theory + P01–P03. **Live tree was subsequently fixed** (CUDA re-eval + theory deepen). Historical flaw list kept for traceability; see `courses/_shared/hw-fix-campaign/FIXLIST.md` for status.
Audit date: 2026-12-04. Canonical live metrics: `cw_full10k_results/summary.json`, `practicals/results.html`, notebook P02/P03 stdout.

Severity: **blocker** → **major** → **minor** → **nit**.

---

## Blocker

1. **P01 saved eval outputs ≠ current `model.pth`** (`practicals/P01_FGSM_CW.ipynb`)  
   Saved: `eps=0/255 -> 80.53%`, FGSM **1.54%**. Overnight re-eval on current ckpt: clean **81.46%**, noise **79.43%**, FGSM **3.50%** (`fixed/overnight/p01_reeval.json`). FGSM sweep still anchored at 80.53% in live notebook.

2. **`critique.md` practical tables stale**  
   Clean **80.53%**, CW **0.06%**, RobustBench CW **76.72%**, P03 fixed LR **34.8** / all-3 **26.0** / random all-3 **65.2**.  
   Canonical: CW **0.00%** / robust CW **1.47%** (full 10k); P03 notebook single-restart fixed LR **40.2** / all-3 **29.5** / random **64.7**.

---

## Major

3. **No AGENTS “Further” blocks** in any of 19 theory subparts (`solutions-walkthrough.md` / HTML / TeX).  
4. **P1.4** Gaussian concentration / column lower bound partly black-box.  
5. **P3.1** “By Hölder” without local 2-line support-function proof.  
6. **P01 banner** claims “freshly re-trained” while execution **loads** `model.pth`.  
7. **Full-10k CW** via `FORCE_NOTEBOOK_CW=False` + external JSON — notebook-alone weak.  
8. **P03 best-of-5** only in `p03_multirestart_results/summary.json` / HTML, not notebook stdout.  
9. **`fixed/` mirror risk** if graders open the wrong tree (see regenerated `fixed/critique.md`).

---

## Minor (incl. already noted)

10. P01 print source still says “subset” while stdout/JSON are full 10k.  
11. Uniform noise (~78.03%) omitted from results HTML.  
12. Train acc **96.622** → banner **96.62%** vs print **96.63%**.  
13. Clean claim **81.46%** vs measured **81.45%**.  
14. Targeted FGSM critique **53.54%** vs notebook **53.55%**.  
15. RobustBench noise critique **87.23%** vs notebook **87.25%**.  
16. Duplicate / bloated P01 tqdm outputs (ε=0 twice).  
17. No final scalar `clean_acc=` after eval (tqdm only).  
18. Duplicate results pages (`practical-results.html` ≈ `practicals/results.html`).  
19. P02 intro still says complete `# TODO`.  
20. P01 PreActResNet-18 vs P02 hub ResNet-20 — easy to confuse.  
21. P02 median margins (10.21 → −6.01) not in results HTML.  
22. Multirestart JSON single-restart vs notebook slight drift (e.g. fixed clean 98.9 vs 98.7).  
23. P03 Colab metadata `HW2_Patch_Attacks_Student.ipynb`.  
24. Optional `torch.save(model.pth)` after load-only path.  
25. Critique theory P1.4 cites χ²; walkthrough uses Lipschitz concentration.  
26. P4.1 Lagrange remainder cited, not derived.  
27. P2.2 Cauchy–Schwarz one-liner.  
28. P03 prose “~63–65%” vs table **64.7%**.  
29. (Known) Historical under-powered CW — fixed in code; leftover only in stale critique.  
30. (Known) Seed / matched FGSM / ‖δ‖₂ reporting — present in updated results.

---

## Nit

31. Viz `DataLoader(shuffle=True)` + fixed generator.  
32. P02 `trust_repo=True`.  
33. Due-date “6 Azar” without Gregorian in MD.  
34. No `class="practice"` in theory HTML (uses `example` + `final`).

---

## What is OK

- Theory: 19× orient / warm-up / steps / corner / put-together; CSS + PDF present.  
- P02 numerics and margin answers consistent.  
- P03 single-restart ranking + multirestart HTML table match JSON.  
- CW protocol 50×5 full 10k correct once critique/outputs catch up.
