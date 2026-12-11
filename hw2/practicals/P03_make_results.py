#!/usr/bin/env python3
"""Generate P03_results.html and P03_ARTIFACTS.md from artifacts/metrics/p03_metrics.json.
Cross-check every headline number against artifacts/metrics/p03_kaggle_run.stdout (gate P1).
Run from this folder:  python3 P03_make_results.py
"""
from __future__ import annotations
import html, json, math, re
from pathlib import Path

here = Path(__file__).parent


def _restore(o):
    """Map strict-JSON 'nan'/'inf'/'-inf' strings back to floats; leave other values alone."""
    if isinstance(o, dict):
        return {k: _restore(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_restore(v) for v in o]
    if isinstance(o, str) and o in ("nan", "inf", "-inf"):
        return float(o)
    return o


def load_metrics(path):
    return _restore(json.loads(Path(path).read_text()))


m = load_metrics(here / "artifacts/metrics/p03_metrics.json")
stdout = (here / "artifacts/metrics/p03_kaggle_run.stdout").read_text()


def _stdout_match(pat, default=None):
    m_ = re.search(pat, stdout, re.M)
    return m_.group(1) if m_ else default


_parts = []
for name in ["full 28×28", "reduced 14×14", "14×14 + importance"]:
    pat = r"^" + re.escape(name) + r"\s+first success @ (\d+|None) queries"
    _parts.append(f"{name} {_stdout_match(pat, '?')}")
variants_line = " · ".join(_parts)
bs_total = _stdout_match(r"total queries of the whole search:\s*([0-9,]+)", "?")
bs_best = _stdout_match(r"best ℓ2:\s*([0-9.]+|None)", "?")
adam_line = _stdout_match(r"^ZO-Adam\s+(.*)$", "?")
newton_line = _stdout_match(r"^ZO-Newton\s+(.*)$", "?")


def fnum(x, d=3):
    if x is None:
        return "None"
    if isinstance(x, str) and x.lower() in ("nan", "inf", "-inf"):
        return x.lower()
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return "nan"
    return f"{x:.{d}f}"


# ---- P1: headline numbers must appear in the run stdout --------------------
checks = {
    "victim acc": f"victim test accuracy: {m['victim']['test_acc']:.4f}",
    "zoo first success": f"first_success_q': {m['p1_single_zoo']['first_success_q']}",
    "zoo queries": f"'queries': {m['p1_single_zoo']['queries']}",
    "nes first success": f"first_success_q': {m['p2_single_nes']['first_success_q']}",
    "substitute queries": f"substitute training cost: {m['p5_substitute']['label_queries']}",
    "adaptive sigma": f"adaptive NES (σ={m['p6_adaptive']['sigma']})",
}


def _flt(x, places=(2, 3)):
    """Match a float printed with 2 or 3 decimals."""
    return "(?:" + "|".join(re.escape(f"{float(x):.{p}f}") for p in places) + ")"


for name, r in m["p7_benchmark"]["rows"].items():
    pat = rf"^{re.escape(name)}\s+{_flt(r['final_success'])}\s+{r['n_final_success']}\s"
    checks[f"bench row {name}"] = ("RE", pat)
for e, r in zip(m["p5_transfer"]["eps"], m["p5_transfer"]["rows"]):
    checks[f"transfer eps={e}"] = (
        "RE",
        rf"ε={e:.1f}\s+white_box_on_sub={_flt(r['white_box_on_sub'])}\s+"
        rf"targeted_transfer={_flt(r['targeted_transfer'])}\s+"
        rf"untargeted_transfer={_flt(r['untargeted_transfer'])}",
    )
for name, r in m["p6_defences"]["rows"].items():
    mq = r["median_q"]
    if isinstance(mq, str) or (isinstance(mq, float) and mq != mq):
        mq_s = "nan"
    else:
        mq_s = f"{mq:,.0f}"
    checks[f"defence {name}"] = (
        "RE",
        rf"^{re.escape(name)}\s+{_flt(r['success'])}\s+{re.escape(mq_s)}\s+{r['blocked']}\s*$",
    )

missing = []
for k, s in checks.items():
    if isinstance(s, tuple):
        if not re.search(s[1], stdout, re.M):
            missing.append((k, s[1]))
        continue
    if s not in stdout:
        alt = {
            "zoo first success": str(m["p1_single_zoo"]["first_success_q"]),
            "nes first success": str(m["p2_single_nes"]["first_success_q"]),
        }.get(k)
        if alt is None or alt not in stdout:
            missing.append((k, s))
if missing:
    raise SystemExit(f"P1 FAILED, not in kaggle stdout: {missing}")
print(
    "P1 ok:",
    len(checks),
    "checks (headline values, benchmark rows, transfer rows, defence rows) matched in p03_kaggle_run.stdout",
)

p1, p2, p3, p4 = m["p1_single_zoo"], m["p2_single_nes"], m["p3_partial_k1"], m["p4_label_only_k3"]
gs = m["p2_grid_search"]
defs = m["p6_defences"]["rows"]
ad = m["p6_adaptive"]
bench = m["p7_benchmark"]["rows"]
tr = m["p5_transfer"]


def def_rows():
    out = []
    for name, r in defs.items():
        out.append(
            f"<tr><td>{html.escape(name)}</td><td>{fnum(r['success'])}</td>"
            f"<td>{fnum(r['median_q'],0)}</td><td>{r['blocked']}</td></tr>"
        )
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
The generator checks the headline values and the benchmark / transfer / defence table rows against
<code>artifacts/metrics/p03_kaggle_run.stdout</code> (gate P1; stdout may print 2 or 3 decimals; this page uses 3 decimals).
Victim: {html.escape(m['victim']['dataset'])}, test acc <b>{m['victim']['test_acc']:.4f}</b>, seed {m['seed']}.</p>

<p><b>Status note.</b> Numbers come from the executed Kaggle script-kernel run of
<code>alinikkhah2001/spml-hw2-p03-blackbox</code> (CPU, internet on), synced into
<code>P03_BlackBox.ipynb</code> (cell outputs present) and <code>artifacts/metrics/p03_metrics.json</code>.
Figures under <code>artifacts/p03/</code> were refreshed from the notebook embeds.</p>
<p><b>Label-only caveat.</b> Discrete rank-score trajectories are brittle: on this run the single-image
<code>k=3</code> attack failed within budget (<code>first_success_q={p4['first_success_q']}</code>, queries={p4['queries']}),
while <code>k=1</code> succeeded at {m['p4_label_only_k1']['first_success_q']}; the Part-7 label-only median first-obs
is from 1 of 8 successes. Treat those query counts as order-of-magnitude.</p>

<h2>Part 1 — ZOO (single image + variants)</h2>
<ul>
<li>Single ZOO (28×28): success={p1['success']}, first_success_q={p1['first_success_q']}, queries={p1['queries']}, ℓ2={fnum(p1['l2'],2)}, ℓ∞={fnum(p1['linf'],2)}</li>
<li>Variants first_success_q (stdout): {html.escape(variants_line)}</li>
<li>Binary search over c: total_queries {html.escape(str(bs_total))} (stdout), best ℓ2 {html.escape(str(bs_best))}</li>
<li>Adam vs Newton (stdout): Adam {html.escape(str(adam_line))} · Newton {html.escape(str(newton_line))}</li>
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

**Packaging status (post-rerun).** Executed notebook is in-repo (`P03_BlackBox.ipynb` with cell outputs).
Metrics/figures/stdout match that run. Script push package: `artifacts/p03/kaggle/`.

| Path | Role | How to reload |
|------|------|---------------|
| `P03_BlackBox.ipynb` | executed notebook (Restart & Run All on Kaggle; cell outputs present) | open / `nbformat.read` |
| `official/P03_BlackBox.ipynb` | pristine handout copy | diff |
| `artifacts/metrics/p03_metrics.json` | all numbers from the post-rerun Kaggle execution | `json.load` / `P03_make_results.load_metrics` |
| `artifacts/metrics/p03_kaggle_run.stdout` | cleaned stdout of that run (refreshed from notebook cell outputs) | text |
| `artifacts/metrics/p03_kaggle_run.log` | raw Kaggle log | text |
| `artifacts/p03/*.png` | figures refreshed from notebook embeds | image |
| `artifacts/p03/victim_MNIST.pt` | victim checkpoint of that run (test acc {m['victim']['test_acc']:.4f}) | `torch.load` |
| `artifacts/p03/kaggle/` | push-ready script kernel | `kaggle kernels push -p …` |
| `P03_results.html` | summary generated by `P03_make_results.py` from the JSON (+ stdout cross-check) | browser |
| `P03_GATES.md` | acceptance gates | text |
| `P03_answers.py` / `P03_build_notebook.py` | answer + rebuild helpers | run |

Victim of the completed run: MNIST, test acc **{m['victim']['test_acc']:.4f}**, seed {m['seed']}.
"""
(here / "P03_ARTIFACTS.md").write_text(arts)
print("wrote P03_results.html and P03_ARTIFACTS.md")
