# Vendored external playgrounds — attribution

Local mirrors for SPML 40816 Homework 2 theory study. Upstream licenses are preserved
in each subdirectory. These are educational mirrors, not affiliated with the upstream authors.

| Folder | Upstream | License | HW2 topics |
|--------|----------|---------|------------|
| `adversarial-lab/` | [niansia/adversarial-lab](https://github.com/niansia/adversarial-lab) · [live](https://niansia.com/lab/adversarial/) | MIT | P1/P2 — FGSM/PGD, decision maps, AT vs standard |
| `truncation-error/` | [novasolver/physics-simulators `tools/truncation-error`](https://github.com/novasolver/physics-simulators/tree/main/tools/truncation-error) · [live](https://novasolver.jp/en/tools/truncation-error.html) | MIT | P3 — central FD \(O(h^2)\), \(Bh^2/6\) intuition |
| `deel-lip-demos/` | [deel-ai/deel-lip](https://github.com/deel-ai/deel-lip) notebooks | MIT | P1 — Lip networks, margin certificates `(top1−top2)/2` |
| `randomized-smoothing/` | [locuslab/smoothing](https://github.com/locuslab/smoothing) (`core.py` + scripts) | see README (Cohen et al.) | P1 further — \(R=\sigma\Phi^{-1}(p_A)\) |
| `secureai-zoo/` | [SecureAI-luc/SecureAI-Lab](https://github.com/SecureAI-luc/SecureAI-Lab) Workshop 04 | see upstream | P3 — ZOO / SimBA Colab notebooks |

## Not vendored (no usable open browser source found)

- **mysimulator.uk** randomized-smoothing / robust-margins sims — closed / no public repo; keep external links only.
- **ExploreSims derivative visualizer** — no public source dump found.
- **UIUC FDA applet** — legacy Java module; linked externally.
- **Ilyas et al. NES** — paper + reference implementations online; local HW2 canvases cover the antithetic estimator.

## Local path fixes

- `truncation-error/index.html` script tags rewritten to `./vendor/chart.umd.min.js` and `./vendor/tools-common.js` (NovaSolver site chrome JS/CSS omitted so the page runs standalone under GitHub Pages).
