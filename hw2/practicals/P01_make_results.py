#!/usr/bin/env python3
"""Generate P01_results.html from artifacts/metrics/p01_metrics.json.

Numbers come only from that JSON (itself synced from the Kaggle v2 executed notebook
stdout / metrics). Never hand-type metrics into the HTML.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import nbformat

here = Path(__file__).parent
m = json.loads((here / "artifacts/metrics/p01_metrics.json").read_text())
env_path = here / "artifacts/metrics/env.json"
env = json.loads(env_path.read_text()) if env_path.exists() else m.get("env", {})

kernel = m.get("kernel", {})
kernel_status = kernel.get("status", "UNKNOWN")
completed_at = kernel.get("completed_at", "?")
ard = m.get("ard") or {}
ard_final = ard.get("final") or {}
ard_ok = bool(ard_final)

nb_path = here / "P01_DD_ZOO.ipynb"
stdout = ""
p1_note = ""
if nb_path.exists():
    try:
        nb = nbformat.read(nb_path, 4)
        for c in nb.cells:
            if c.cell_type != "code":
                continue
            for o in c.outputs:
                if o.output_type == "stream" and getattr(o, "name", "stdout") == "stdout":
                    stdout += o.text
        if any(c.get("outputs") for c in nb.cells if c.cell_type == "code"):
            checks = []
            if "teacher" in m.get("models", {}) and "clean_test_acc" in m["models"]["teacher"]:
                checks.append(f"{m['models']['teacher']['clean_test_acc']:.2f}")
            if "student" in m.get("models", {}) and "clean_test_acc" in m["models"]["student"]:
                checks.append(f"{m['models']['student']['clean_test_acc']:.2f}")
            missing = [x for x in checks if x not in stdout]
            if missing:
                p1_note = f"P1 not asserted: {len(missing)} headline strings absent from notebook stdout."
            else:
                p1_note = "P1 ok: headline clean accuracies found in notebook stdout."
        else:
            p1_note = "P1 skipped: notebook has no executed outputs."
    except Exception as e:
        p1_note = f"P1 skipped: could not read notebook ({e})."
else:
    p1_note = "P1 skipped: no P01_DD_ZOO.ipynb."


def pct(x):
    return f"{float(x):.2f}%"


models = m.get("models", {})
full = m.get("full_test", {})
rows_att = []
for model in ("teacher", "student", "surrogate"):
    if model not in full:
        continue
    for eps, attacks in sorted(full[model].items(), key=lambda t: int(t[0])):
        rows_att.append(
            f"<tr><td>{model}</td><td>{eps}/255</td>"
            f"<td>{pct(attacks['fgsm'])}</td><td>{pct(attacks['pgd'])}</td></tr>"
        )

transfer = m.get("transfer", {})
eps_cols = ("1", "2", "4", "8", "16")
rows_tr = "".join(
    f"<tr><td>{html.escape(k)}</td>"
    + "".join(f"<td>{pct(v[e])}</td>" for e in eps_cols if e in v)
    + "</tr>"
    for k, v in transfer.items()
)

nes = m.get("nes_test", {})
rows_nes = []
for name in ("teacher", "student", "surrogate"):
    if name not in nes:
        continue
    cfg = nes[name].get("config", {})
    rows_nes.append(
        f"<tr><td>{name}</td><td>{html.escape(str(cfg))}</td>"
        f"<td>{pct(nes[name].get('clean', 0))}</td></tr>"
    )
rows_nes_eps = []
for name in ("teacher", "student", "surrogate"):
    if name not in nes:
        continue
    for e in eps_cols:
        ep = nes[name].get("eps", {}).get(e)
        if not ep:
            continue
        rows_nes_eps.append(
            f"<tr><td>{name}</td><td>{e}/255</td>"
            f"<td>{pct(ep.get('nes', 0))}</td>"
            f"<td>{ep.get('nes_mean_queries', 0):.1f}</td>"
            f"<td>{pct(ep['fgsm']) if 'fgsm' in ep else '—'}</td>"
            f"<td>{pct(ep['pgd']) if 'pgd' in ep else '—'}</td>"
            f"<td>{pct(ep['transfer']) if 'transfer' in ep else '—'}</td></tr>"
        )

rows_ard = "".join(
    f"<tr><td>{html.escape(k)}</td><td>{pct(v['clean'])}</td>"
    f"<td>{pct(v['fgsm'])}</td><td>{pct(v['pgd'])}</td></tr>"
    for k, v in ard_final.items()
)

ckpt_dir = here / "artifacts/checkpoints"
ckpt_notes = []
for name in (
    "teacher",
    "student",
    "surrogate",
    "robust_student",
    "robust_student_cifar_strides",
):
    p = ckpt_dir / f"{name}.pt"
    if p.exists() and p.stat().st_size > 1024:
        note = f"{name}.pt ({p.stat().st_size / 1e6:.1f} MB)"
        # Local ResNet weights still match the v1 ERROR pull (clean acc mismatch vs this JSON).
        if name in ("teacher", "student", "surrogate"):
            note += " [on-disk file is pre-v2; replace when kernels output works]"
        ckpt_notes.append(note)
    else:
        ckpt_notes.append(f"{name}.pt MISSING/empty")

if ard_ok and kernel_status == "COMPLETE":
    banner = (
        f"<div class='ok'><p><b>Kaggle kernel COMPLETE</b> "
        f"(<code>alinikkhah2001/spml-hw2-p01-dd-zoo</code> v2 @ {html.escape(str(completed_at))}). "
        "Metrics / figures synced from the executed notebook; ARD block present.</p>"
        f"<p><code>{html.escape(p1_note)}</code></p>"
        f"<p>Checkpoints on disk: {html.escape(', '.join(ckpt_notes))}.</p></div>"
    )
elif ard_ok:
    banner = (
        f"<div class='ok'><p><b>ARD metrics present</b> (kernel meta: "
        f"{html.escape(str(kernel_status))} @ {html.escape(str(completed_at))}).</p>"
        f"<p><code>{html.escape(p1_note)}</code></p></div>"
    )
else:
    banner = (
        "<div class='warn'><p><b>ARD block missing</b> in metrics JSON.</p>"
        f"<p><code>{html.escape(p1_note)}</code></p></div>"
    )

student = m.get("student", {})
student_line = ""
if student:
    student_line = (
        f"<p>Student: {html.escape(str(student.get('name', '?')))} "
        f"({html.escape(str(student.get('id', '?')))}) · "
        f"Kaggle {html.escape(str(student.get('kaggle', '?')))}</p>"
    )

fig_names = [
    "fig_training_curves.png",
    "fig_attacks_vs_eps.png",
    "fig_nes_vs_baselines.png",
    "fig_logit_gaps.png",
    "fig_ard_training.png",
    "fig_ard_comparison.png",
]
figs = "".join(
    f'<img src="artifacts/figures/{fn}" alt="{fn}"/>'
    for fn in fig_names
    if (here / "artifacts/figures" / fn).exists()
)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<title>SPML HW2 · P01_DD_ZOO results</title>
<style>
body {{ font: 15px/1.5 system-ui, sans-serif; max-width: 960px; margin: 2em auto; padding: 0 1em; }}
table {{ border-collapse: collapse; margin: 0.6em 0; }}
td, th {{ border: 1px solid #bbb; padding: 4px 10px; text-align: right; }}
th:first-child, td:first-child {{ text-align: left; }}
.warn {{ border: 2px solid #a40; background: #fff6ef; padding: 1rem; }}
.ok {{ border: 2px solid #2a7; background: #f2fff6; padding: 1rem; }}
img {{ max-width: 100%; margin: 0.4em 0; }}
code {{ background: #eee; padding: 0 3px; }}
</style></head><body>
<h1>SPML HW2 · P01 Distillation Under Attack</h1>
{banner}
{student_line}
<p>Generated by <code>P01_make_results.py</code> · env: torch {html.escape(str(env.get('torch','?')))},
{html.escape(str(env.get('gpu','?')))}, seed {html.escape(str(env.get('global_seed','?')))}
· gates <a href="P01_GATES.md">P01_GATES.md</a> · <a href="P01_ARTIFACTS.md">P01_ARTIFACTS.md</a></p>

<h2>Training (test clean)</h2>
<table><tr><th>model</th><th>status</th><th>epochs</th><th>clean test acc</th><th>train seconds</th></tr>
{''.join(
    f"<tr><td>{k}</td><td>{models[k].get('status','?')}</td><td>{models[k].get('epochs','?')}</td>"
    f"<td>{pct(models[k]['clean_test_acc']) if 'clean_test_acc' in models[k] else '—'}</td>"
    f"<td>{models[k].get('train_seconds', '—')}</td></tr>"
    for k in ('teacher','student','surrogate','robust_student','robust_student_cifar_strides','robust_teacher')
    if k in models
)}
</table>

<h2>Full-test FGSM / PGD</h2>
<table><tr><th>model</th><th>ε</th><th>FGSM</th><th>PGD</th></tr>
{''.join(rows_att)}
</table>

<h2>Transfer (FGSM on surrogate)</h2>
<table><tr><th>victim</th>{''.join(f'<th>ε={e}/255</th>' for e in eps_cols)}</tr>{rows_tr}</table>

<h2>NES (100 query images)</h2>
<table><tr><th>model</th><th>selected config</th><th>subset clean</th></tr>
{''.join(rows_nes)}
</table>
<table><tr><th>model</th><th>ε</th><th>NES</th><th>mean queries</th><th>FGSM</th><th>PGD</th><th>transfer</th></tr>
{''.join(rows_nes_eps)}
</table>

<h2>ARD final (full test, ε=8/255)</h2>
<table><tr><th>model</th><th>clean</th><th>FGSM</th><th>PGD</th></tr>
{rows_ard if rows_ard else '<tr><td colspan="4">ARD empty</td></tr>'}
</table>

<h2>Figures (on disk)</h2>
<p>{figs}</p>
</body></html>
"""
out = here / "P01_results.html"
out.write_text(page)
print("Wrote", out)
print(p1_note)
print("ARD final keys:", list(ard_final))
