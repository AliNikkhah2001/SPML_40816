# SPML HW2 · P01_DD_ZOO — artifacts

**Status: Kaggle v2 COMPLETE** (`alinikkhah2001/spml-hw2-p01-dd-zoo`, `KernelWorkerStatus.COMPLETE` at **2026-12-11T21:03:31** per `artifacts/metrics/p01_poll.log`).

Student: **Ali Nikkhah** / `405207341` / `alinikkhah2001`.

**Checkpoint mirror: PARTIAL / BLOCKED (needs-user).** 2026-12-13: `kernels output` briefly
worked then aborted; only `robust_student.pt` mirrored. Later API/browser calls return
HTTP 403 / Authentication required (`~/.kaggle/access_token` introspect inactive; Happ
proxy does not clear WAF). Scientific content (executed notebook, metrics, figures,
written answers, results.html) is synced from the v2 COMPLETE run.

## What landed from v2

| Artifact | Source | Notes |
|----------|--------|-------|
| `P01_DD_ZOO.ipynb` | `kernels output` → `P01_DD_ZOO_executed.ipynb` | Full executed notebook; 0 cell errors; ARD + reload check passed on Kaggle |
| `artifacts/metrics/p01_metrics.json` (+ `metrics.json`, `env.json`, `nes_*.json`) | Rebuilt from executed-notebook stdout (same numbers the Kaggle run printed / wrote) | Poller’s multi-file download truncated after the `.ipynb`; subsequent API calls get HTTP 403 from this network |
| `artifacts/figures/fig_*.png` | Embedded PNG outputs in executed notebook | Includes `fig_ard_training.png`, `fig_ard_comparison.png` |
| `artifacts/checkpoints/robust_student.pt` | **Present** (9.20 MB, v2 meta matches ARD history) | Loaded OK; R3 repro unblocked for this weight only |
| `teacher.pt` / `student.pt` / `surrogate.pt` / `robust_student_cifar_strides.pt` | **Missing locally** | Need browser download or working `kernels output`; v1 ResNets stay in `v1_quarantine/` |

## Quarantined v1 weights (explicit non-v2)

Path: `artifacts/checkpoints/v1_quarantine/{teacher,student,surrogate}.pt`

| Model | These files (v1) | v2 notebook |
|-------|-----------------:|------------:|
| teacher | ~92.45% | 92.50% |
| student | ~92.35% | 92.69% |
| surrogate | ~93.2% | 92.75% |

See `v1_quarantine/README.md`.

## RobustBench teacher weights

Official zoo model `Gowal2021Improving_R18_ddpm_100m` via private dataset
`alinikkhah2001/spml-gowal-r18-ddpm-100m` (DeepMind GCS mirror). Kernel seeds
`models/cifar10/Linf/` before `load_model` — no GDrive.

## User action — download v2 checkpoints

Browser (preferred while API is 403):

https://www.kaggle.com/code/alinikkhah2001/spml-hw2-p01-dd-zoo

Download all five: `teacher.pt`, `student.pt`, `surrogate.pt`, `robust_student.pt`,
`robust_student_cifar_strides.pt` → `artifacts/checkpoints/`.

CLI when auth works again:

```bash
cd courses/SPML_40816/hw2/practicals
export KAGGLE_API_TOKEN="$(tr -d '\n' < ~/.kaggle/access_token)"
# or: kaggle auth login
python3 -m kaggle kernels output alinikkhah2001/spml-hw2-p01-dd-zoo -p artifacts/p01/kaggle_out
# then copy artifacts/checkpoints/*.pt into artifacts/checkpoints/ and regenerate results
python3 P01_make_results.py
```

**Auth diagnosis (2026-12-11, reconfirmed 2026-12-12 01:45):** `~/.kaggle/access_token`
exists (KGAT_ shape, 37 chars); `kaggle.json` absent; env `KAGGLE_*` unset. CLI
(`kernels status` / `kernels output`) + Bearer probes to `www.kaggle.com` /
`api.kaggle.com` both return **403 Forbidden / Authentication required**. Not a missing
token file — host/token rejected. Needs user: fresh token, `kaggle auth login`, VPN, or
browser download.

## Canonical layout

| Path | Role |
|------|------|
| `P01_DD_ZOO.ipynb` | Executed notebook with outputs + written answers |
| `artifacts/checkpoints/*.pt` | **v2 weights missing** (BLOCKED) |
| `artifacts/checkpoints/v1_quarantine/` | Old v1 weights — labeled, not active |
| `artifacts/metrics/p01_metrics.json` | All tables used by `P01_results.html` |
| `artifacts/figures/fig_*.png` | Training / attack / NES / ARD plots |
| `P01_results.html` | Generated from metrics JSON only |
| `P01_GATES.md` / `P01_TA_AUDIT_2026-12-11.md` | Acceptance + independent TA check |

## Key v2 headline numbers (from notebook / metrics JSON)

- Clean: teacher **92.50%**, student **92.69%**, surrogate **92.75%**
- Full-test PGD@8/255: teacher **87.05%**, student **86.25%**, surrogate **0.00%**
- Transfer FGSM→student @8/255: **22.69%**
- NES@8/255 (100 query imgs): teacher **2.00%**, student **3.00%**, surrogate **2.00%**
- ARD @8/255: robust teacher clean/FGSM/PGD **87.35 / 66.38 / 61.32**; robust_student **48.87 / 32.18 / 30.41**; cifar-strides **67.06 / 42.76 / 38.33**

## Pristine handout

`official/P01_DD_ZOO.ipynb` — untouched copy of the stubby handout.
