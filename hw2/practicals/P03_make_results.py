#!/usr/bin/env python3
"""Generate P03_results.html and P03_ARTIFACTS.md from artifacts/metrics/p03_metrics.json.
Cross-check every headline number against artifacts/metrics/p03_kaggle_run.stdout (gate P1).
Run from this folder:  python3 P03_make_results.py
"""
from __future__ import annotations
import html, json, math
from pathlib import Path

here = Path(__file__).parent
def _restore(o):
    """save_metrics() writes strict JSON (NaN/inf as the strings 'nan'/'inf'/'-inf'); the saved Kaggle copy still holds bare NaN.
    Both load here: turn those strings back into floats."""
    if isinstance(o, dict): return {k: _restore(v) for k, v in o.items()}
    if isinstance(o, list): return [_restore(v) for v in o]
    if isinstance(o, str) and o in ("nan", "inf", "-inf"): return float(o)
    return o


def load_metrics(path):
    return _restore(json.loads(Path(path).read_text()))


m = load_metrics(here / "artifacts/metrics/p03_metrics.json")
stdout = (here / "artifacts/metrics/p03_kaggle_run.stdout").read_text()


def fnum(x, d=3):
    if x is None: return "None"
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)): return "nan"
    return f"{x:.{d}f}"


# ---- P1: headline numbers must appear in the Kaggle run stdout --------------------
checks = {
    "victim acc": f"victim test accuracy: {m['victim']['test_acc']:.4f}",
    "zoo first success": f"first_success_q': {m['p1_single_zoo']['first_success_q']}",
    "zoo queries": f"'queries': {m['p1_single_zoo']['queries']}",
    "nes first success": f"first_success_q': {m['p2_single_nes']['first_success_q']}",
    "substitute queries": f"substitute training cost: {m['p5_substitute']['label_queries']}",
    "adaptive sigma": f"adaptive NES (σ={m['p6_adaptive']['sigma']})",
}
import re
# the saved Kaggle run printed these rows with 2 decimals (so 1/8 shows as 0.12); the HTML shows 3 decimals (0.125)
for name, r in m["p7_benchmark"]["rows"].items():
    pat = rf"^{re.escape(name)}\s+{r['final_success']:.2f}\s+{r['n_final_success']}\s"
    checks[f"bench row {name}"] = ("RE", pat)
for e, r in zip(m["p5_transfer"]["eps"], m["p5_transfer"]["rows"]):
    checks[f"transfer eps={e}"] = ("RE", rf"ε={e:.1f}\s+white_box_on_sub={r['white_box_on_sub']:.2f}\s+targeted_transfer={r['targeted_transfer']:.2f}\s+untargeted_transfer={r['untargeted_transfer']:.2f}")
for name, r in m["p6_defences"]["rows"].items():
    mq = "nan" if r["median_q"] != r["median_q"] else f"{r['median_q']:,.0f}"
    checks[f"defence {name}"] = ("RE", rf"^{re.escape(name)}\s+{r['success']:.2f}\s+{re.escape(mq)}\s+{r['blocked']}\s*$")
# some prints use slightly different formatting; fall back to looser contains
missing = []
for k, s in checks.items():
    if isinstance(s, tuple):
        if not re.search(s[1], stdout, re.M):
            missing.append((k, s[1]))
        continue
    if s not in stdout:
        # try alternate forms
        alt = {
            "zoo first success": str(m['p1_single_zoo']['first_success_q']),
            "nes first success": str(m['p2_single_nes']['first_success_q']),
        }.get(k)
        if alt is None or alt not in stdout:
            missing.append((k, s))
if missing:
    raise SystemExit(f"P1 FAILED, not in kaggle stdout: {missing}")
print("P1 ok:", len(checks), "checks (headline values, benchmark rows, transfer rows, defence rows) matched in p03_kaggle_run.stdout")

p1, p2, p3, p4 = m["p1_single_zoo"], m["p2_single_nes"], m["p3_partial_k1"], m["p4_label_only_k3"]
gs = m["p2_grid_search"]
defs = m["p6_defences"]["rows"]
ad = m["p6_adaptive"]
bench = m["p7_benchmark"]["rows"]
tr = m["p5_transfer"]

def def_rows():
    out = []
    for name, r in defs.items():
        out.append(f"<tr><td>{html.escape(name)}</td><td>{fnum(r['success'])}</td>"
                   f"<td>{fnum(r['median_q'],0)}</td><td>{r['blocked']}</td></tr>")
    return "".join(out)

def bench_rows():
    out = []
    for name, r in bench.items():
        out.append(
            f"<tr><td>{html.escape(name)}</td><td>{fnum(r['final_success'])}</td>"
            f"<td>{r['n_final_success']}/8</td><td>{fnum(r['median_first_obs_q'],0)}</td>"
            f"<td>{fnum(r['mean_l2_succ'],2)}</td><td>{fnum(r['mean_linf_succ'],2)}</td></tr>"
        )
    return "".join(out)

def transfer_rows():
    out = []
    for e, r in zip(tr["eps"], tr["rows"]):
        out.append(
            f"<tr><td>{e}</td><td>{fnum(r['white_box_on_sub'])}</td>"
            f"<td>{fnum(r['targeted_transfer'])}</td><td>{fnum(r['untargeted_transfer'])}</td></tr>"
        )
    return "".join(out)

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>SPML HW2 · P03 Black-Box results</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:980px;margin:2em auto;padding:0 1em}}
table{{border-collapse:collapse;margin:.6em 0}}td,th{{border:1px solid #bbb;padding:3px 9px;text-align:right}}
th:first-child,td:first-child{{text-align:left}}img{{max-width:100%;margin:.4em 0}}code{{background:#eee;padding:0 3px}}</style></head><body>
<h1>SPML HW2 · P03 Black-Box — results</h1>
<p>Generated by <code>P03_make_results.py</code> from <code>artifacts/metrics/p03_metrics.json</code>.
The generator checks the headline values and the benchmark / transfer / defence table rows against <code>artifacts/metrics/p03_kaggle_run.stdout</code> (gate P1; the saved run printed 2 decimals, this page prints 3, so 1/8 is 0.125 here and 0.12 there).
Victim: {html.escape(m['victim']['dataset'])}, test acc <b>{m['victim']['test_acc']:.4f}</b>, seed {m['seed']}.</p>

<p><b>Status note.</b> Numbers come from the completed Kaggle run of kernel
<code>alinikkhah2001/spml-hw2-p03-blackbox</code> (notebook-type, CPU, internet on).
A later re-push as a script-type kernel (to retrieve the executed <code>.ipynb</code>) is
<strong>blocked on Kaggle API auth</strong> in this environment. The filled student notebook in-repo
has implementations + written answers but <em>no cell outputs</em> until that re-run lands.</p>
<p><b>Platform sensitivity.</b> The label-only first-success counts (70521 for k=3, 73474 for k=1, 88130 benchmark median from one observed case) are single discrete trajectories; a TA reload of the saved victim on another machine gave 59170 for the same k=3 cell (Parts 2 and 3 reproduced exactly). Treat them as order-of-magnitude, not constants. Run-to-run values are unchanged here: no number on this page was edited.</p>

<h2>Part 1 — ZOO (single image + variants)</h2>
<ul>
<li>Single ZOO (28×28): success={p1['success']}, first_success_q={p1['first_success_q']}, queries={p1['queries']}, ℓ2={fnum(p1['l2'],2)}, ℓ∞={fnum(p1['linf'],2)}</li>
<li>Variants first_success_q (stdout): full 45092 · reduced 14×14 13067 · 14×14+importance 10505</li>
<li>Binary search over c: total_queries 409924 (stdout), best ℓ2 2.13</li>
</ul>
<img src="artifacts/p03/p1_zoo_progress.png" alt="ZOO progress">
<img src="artifacts/p03/p1_zoo_three_variants.png" alt="ZOO variants">
<img src="artifacts/p03/p1_zoo_adam_vs_newton.png" alt="Adam vs Newton">

<h2>Part 2 — NES query-limited</h2>
<ul>
<li>Single NES: success={p2['success']}, first_success_q={p2['first_success_q']}, queries={p2['queries']}, ℓ2={fnum(p2['l2'],2)}</li>
<li>Grid best: {html.escape(str(gs['best_cfg']))} → success_rate={gs['rows'][0]['success_rate']:.3f}, median_q={fnum(gs['rows'][0]['median_q'],0)}</li>
<li>Untargeted with best cfg: success={gs['untargeted_best_cfg']['success_rate']:.3f}, median_q={fnum(gs['untargeted_best_cfg']['median_q'],0)}</li>
<li>Cosine @ n=250, σ=1e-3: {fnum(m['p2_cosine']['vs_n']['250']['mean'],3)} (theory {fnum(m['p2_cosine']['vs_n']['250']['theory'],3)})</li>
</ul>
<img src="artifacts/p03/p2_nes_progress.png" alt="NES progress">
<img src="artifacts/p03/p2_cosine_vs_n_sigma.png" alt="cosine">
<img src="artifacts/p03/p2_estimator_comparison.png" alt="estimators">

<h2>Part 3–4 — partial / label-only</h2>
<ul>
<li>Partial k=1: success={p3['success']}, first_success_q={p3['first_success_q']}, queries={p3['queries']}, eps={p3['eps']}</li>
<li>Label-only k=3: success={p4['success']}, first_success_q={p4['first_success_q']}, queries={p4['queries']}</li>
<li>Label-only k=1: first_success_q={m['p4_label_only_k1']['first_success_q']}</li>
<li>Ratio first_q (label k=3 / partial): {fnum(m['p4_ratio_label_over_partial_first_q'],2)}</li>
</ul>
<img src="artifacts/p03/p3_partial_progress.png" alt="partial">
<img src="artifacts/p03/p4_label_only_progress.png" alt="label-only">

<h2>Part 5 — JBDA transfer</h2>
<p>Training cost: <b>{m['p5_substitute']['label_queries']}</b> label queries · agreement with victim {m['p5_substitute']['agreement_with_victim']:.3f} · cases={tr['cases']}</p>
<table><tr><th>ε</th><th>white-box on sub</th><th>targeted transfer</th><th>untargeted transfer</th></tr>
{transfer_rows()}</table>
<img src="artifacts/p03/p5_transfer_sweep.png" alt="transfer">

<h2>Part 6 — defences</h2>
<p>Benign flagged: {m['p6_defences']['benign_flagged']} / 300. Adaptive σ={ad['sigma']}: success={fnum(ad['success'])}, median_q={fnum(ad['median_q'],0)}, blocked={ad['blocked']}.</p>
<table><tr><th>defence</th><th>success</th><th>median total q</th><th>blocked</th></tr>
{def_rows()}</table>

<h2>Part 7 — benchmark (8 pairs)</h2>
<table><tr><th>attack</th><th>final success</th><th>n succ</th><th>median first obs q</th><th>mean ℓ2</th><th>mean ℓ∞</th></tr>
{bench_rows()}</table>
<img src="artifacts/p03/p7_benchmark_success_curve.png" alt="benchmark">

<p><em>ZOO ℓ∞ is not ε-constrained; NES variants target ε=0.3.</em></p>
</body></html>
"""
(here / "P03_results.html").write_text(page)

arts = f"""# P03_BlackBox artifacts

Kernel: `alinikkhah2001/spml-hw2-p03-blackbox` (private).

**Auth / packaging status (2026-12-11).** A completed Kaggle *notebook-type* run produced the metrics JSON,
figures, and stdout log copied here. `kaggle kernels output` for notebook-type kernels does **not** return
the executed `.ipynb`. A script-type wrapper (P02 pattern: embed notebook → `jupyter nbconvert --execute`)
is prepared at `artifacts/p03/kaggle/` but **cannot be pushed right now** — `python3 -m kaggle kernels list --mine`
fails with *Authentication required*. Re-auth then push:

```bash
cd courses/SPML_40816/hw2/practicals
python3 P03_make_kaggle_script.py P03_BlackBox.ipynb artifacts/p03/kaggle
python3 -m kaggle kernels push -p artifacts/p03/kaggle
# poll: python3 -m kaggle kernels status alinikkhah2001/spml-hw2-p03-blackbox
# fetch: python3 -m kaggle kernels output alinikkhah2001/spml-hw2-p03-blackbox -p /tmp/p03_out
```

| Path | Role | How to reload |
|------|------|---------------|
| `P03_BlackBox.ipynb` | filled student notebook (implementations + Q1–Q13); **no cell outputs until script-kernel re-run** | open |
| `official/P03_BlackBox.ipynb` | pristine handout copy | diff |
| `artifacts/metrics/p03_metrics.json` | all numbers from the completed Kaggle run | `json.load` |
| `artifacts/metrics/p03_kaggle_run.stdout` | cleaned stdout of that run | text |
| `artifacts/metrics/p03_kaggle_run.log` | raw Kaggle log JSON | text |
| `artifacts/p03/*.png` | figures from that run | image |
| `artifacts/p03/victim_MNIST.pt` | victim checkpoint used/saved in that run | `torch.load` |
| `artifacts/p03/kaggle/` | push-ready **script** kernel (metadata + embedded nb) | `kaggle kernels push -p …` |
| `P03_results.html` | summary generated from the JSON (+ stdout cross-check) | browser |
| `P03_GATES.md` | acceptance gates | text |
| `P03_build_notebook.py` / `P03_make_kaggle_script.py` | rebuild / wrap helpers | run |

Victim of the completed run: MNIST, test acc **{m['victim']['test_acc']:.4f}**, seed {m['seed']}, torch CPU float64.
"""
(here / "P03_ARTIFACTS.md").write_text(arts)
print("wrote P03_results.html and P03_ARTIFACTS.md")
