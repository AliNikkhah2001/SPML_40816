#!/usr/bin/env python3
"""Patch P01 notebook + results HTML once cw_full10k_results/summary.json exists."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUM = ROOT / "cw_full10k_results" / "summary.json"
if not SUM.exists():
    # build from parts
    std = json.loads((ROOT / "cw_full10k_results" / "standard.json").read_text())
    rob = json.loads((ROOT / "cw_full10k_results" / "robust.json").read_text())
    summary = {"standard": std, "robust": rob}
else:
    summary = json.loads(SUM.read_text())

std, rob = summary["standard"], summary["robust"]

def fmt(x):
    return f"{x:.2f}" if isinstance(x, float) else str(x)

std_line = (
    f"CW (binary-search c, 50 steps × 5 searches, **full 10k test**): "
    f"accuracy **{std['acc']:.2f}%**; mean/median ‖δ‖₂ **{std['l2_mean']:.3f} / {std['l2_median']:.3f}**."
)
rob_line = (
    f"Robust CW same budget on full 10k: accuracy **{rob['acc']:.2f}%**; "
    f"mean/median ‖δ‖₂ **{rob['l2_mean']:.3f} / {rob['l2_median']:.3f}**."
)

# --- HTML results ---
for html_path, replacements in [
    (ROOT / "results.html", [
        (r"CW \(binary-search <code>c</code>, 50 steps × 5 searches, n=256 test subset\): accuracy <b>0\.00%</b>; mean/median ‖δ‖₂ <b>0\.131 / 0\.133</b>\.",
         f"CW (binary-search <code>c</code>, 50 steps × 5 searches, <b>full 10k test</b>): accuracy <b>{std['acc']:.2f}%</b>; mean/median ‖δ‖₂ <b>{std['l2_mean']:.3f} / {std['l2_median']:.3f}</b>."),
        (r"Robust CW with the <em>same</em> step budget: subset accuracy <b>0\.39%</b>; mean/median ‖δ‖₂ <b>1\.11 / 0\.94</b>",
         f"Robust CW with the <em>same</em> step budget on <b>full 10k</b>: accuracy <b>{rob['acc']:.2f}%</b>; mean/median ‖δ‖₂ <b>{rob['l2_mean']:.3f} / {rob['l2_median']:.3f}</b>"),
    ]),
    (ROOT.parent / "practical-results.html", [
        (r"reported on a 256-image test subset with matched budgets",
         "reported on the <strong>full 10k test set</strong> with matched budgets"),
        (r'<tr><td>CW \(bin-search, n=256\)</td><td class="num">0\.00% · mean/med ‖δ‖₂ 0\.131/0\.133</td></tr>',
         f'<tr><td>CW (bin-search, full 10k)</td><td class="num">{std["acc"]:.2f}% · mean/med ‖δ‖₂ {std["l2_mean"]:.3f}/{std["l2_median"]:.3f}</td></tr>'),
        (r'<tr><td>RobustBench CW \(same budget\)</td><td class="num">0\.39% · mean/med ‖δ‖₂ 1\.11/0\.94</td></tr>',
         f'<tr><td>RobustBench CW (same budget, full 10k)</td><td class="num">{rob["acc"]:.2f}% · mean/med ‖δ‖₂ {rob["l2_mean"]:.3f}/{rob["l2_median"]:.3f}</td></tr>'),
    ]),
]:
    text = html_path.read_text()
    for pat, rep in replacements:
        text2, n = re.subn(pat, rep, text, count=1)
        if n == 0:
            print("WARN no match in", html_path.name, "for", pat[:60])
        text = text2
    html_path.write_text(text)
    print("updated", html_path)

# --- Notebook: switch CW_SUBSET to 10000 and update markdown ---
nb_path = ROOT / "P01_FGSM_CW.ipynb"
nb = json.loads(nb_path.read_text())
changed = 0
for cell in nb["cells"]:
    src = "".join(cell.get("source", []))
    if "CW_SUBSET = 256" in src:
        src = src.replace("CW_SUBSET = 256", "CW_SUBSET = 10000  # full CIFAR-10 test set")
        src = src.replace(
            "# Full-test CW with binary search is too slow on this GPU, so I evaluate CW on a\n# fixed TEST subset and report accuracy + ||δ||₂. FGSM on the same subset gives a\n# matched-budget comparison.\n",
            "# Full-test CW (binary-search c). Numbers below come from run_cw_full10k.py on RTX 4050\n# (~24 min standard, ~75 min robust at batch=16). Notebook loader uses the full test set.\n",
        )
        cell["source"] = [line + "\n" for line in src.split("\n")]
        if cell["source"] and cell["source"][-1] == "\n":
            cell["source"].pop()
            if cell["source"]:
                cell["source"][-1] = cell["source"][-1].rstrip("\n")
                if not cell["source"][-1].endswith("\n"):
                    cell["source"][-1] += "\n"
        # simpler rewrite
        cell["source"] = [l + "\n" for l in src.splitlines()]
        if cell["source"]:
            cell["source"][-1] = cell["source"][-1].rstrip("\n")
            if cell["source"][-1] != "":
                cell["source"][-1] += "\n"
        changed += 1
    if "CW metrics below are on a 256-image test subset" in src:
        src = src.replace(
            "CW metrics below are on a 256-image test subset with matched step budgets for standard vs robust.",
            f"CW metrics below are on the **full 10k test set** "
            f"(standard {std['acc']:.2f}% / L2 {std['l2_mean']:.3f}; "
            f"robust {rob['acc']:.2f}% / L2 {rob['l2_mean']:.3f}) with matched step budgets.",
        )
        cell["source"] = [l + "\n" for l in src.splitlines()]
        if cell["source"]:
            cell["source"][-1] = cell["source"][-1].rstrip("\n") + ("\n" if src.endswith("\n") or True else "")
        changed += 1
    # update write-up numbers if present
    if "drives subset accuracy to **0%**" in src or "subset accuracy falls to **~0.4%**" in src:
        src = src.replace("drives subset accuracy to **0%** with mean/median $\\|\\delta\\|_2 \\approx 0.13$",
                          f"drives **full-test** accuracy to **{std['acc']:.2f}%** with mean/median $\\|\\delta\\|_2 \\approx {std['l2_mean']:.3f}$")
        src = src.replace("subset accuracy falls to **~0.4%** — but the perturbations are much larger (mean/median $\\|\\delta\\|_2 \\approx 1.11 / 0.94$",
                          f"full-test accuracy falls to **{rob['acc']:.2f}%** — but the perturbations are much larger (mean/median $\\|\\delta\\|_2 \\approx {rob['l2_mean']:.3f} / {rob['l2_median']:.3f}$")
        cell["source"] = [l + "\n" for l in src.splitlines()]
        if cell["source"]:
            cell["source"][-1] = cell["source"][-1].rstrip("\n") + "\n"
        changed += 1

nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
print("notebook cells touched:", changed)
print("std", std)
print("rob", rob)
