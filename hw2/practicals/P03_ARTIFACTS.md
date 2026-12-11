# P03_BlackBox artifacts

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

Victim of the completed run: MNIST, test acc **0.9845**, seed 0, torch CPU float64.
