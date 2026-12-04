# Public homework artifacts (SPML HW1 + DGM HW2)

Open, anyone-can-download mirrors of every checkpoint / plot / JSON the notebooks claim.

## Google Drive (open folder)

> **Open folder (anyone with the link):** https://drive.google.com/drive/folders/13HXy_tgMhN9UK12XkiSmYwq0zTcgLtne?usp=sharing  
> Short link: https://drive.google.com/open?id=13HXy_tgMhN9UK12XkiSmYwq0zTcgLtne  
> Folder name: `MSc_Fall_2026_HW_artifacts` (44 files, ~113 MiB)

Uploaded via rclone after OAuth; contains the claimed SPML/DGM checkpoints, figures, and result JSON.

## GitHub public mirrors (also live)

### SPML HW1 — repo [AliNikkhah2001/SPML_40816](https://github.com/AliNikkhah2001/SPML_40816)

| File | Role | Open link |
|---|---|---|
| `hw1/practicals/model.pth` | 10-epoch PreActResNet-18 (seed 42) | [download](https://media.githubusercontent.com/media/AliNikkhah2001/SPML_40816/main/hw1/practicals/model.pth) |
| `hw1/practicals/train_accuracies.npy` | train curve | [raw](https://raw.githubusercontent.com/AliNikkhah2001/SPML_40816/main/hw1/practicals/train_accuracies.npy) |
| `hw1/practicals/cw_full10k_results/summary.json` | full-10k CW (50×5) | [raw](https://raw.githubusercontent.com/AliNikkhah2001/SPML_40816/main/hw1/practicals/cw_full10k_results/summary.json) |
| `hw1/practicals/models/mnist_patch/*.pt` | P03 fine-tunes | [folder](https://github.com/AliNikkhah2001/SPML_40816/tree/main/hw1/practicals/models/mnist_patch) |
| `hw1/practicals/p03_multirestart_results/summary.json` | P03 single vs best-of-5 | [raw](https://raw.githubusercontent.com/AliNikkhah2001/SPML_40816/main/hw1/practicals/p03_multirestart_results/summary.json) |

Browse tree: https://github.com/AliNikkhah2001/SPML_40816/tree/main/hw1/practicals

### DGM HW2 — repo [AliNikkhah2001/DGM_25855](https://github.com/AliNikkhah2001/DGM_25855)

| Path | Role | Open link |
|---|---|---|
| `hw2/simulation/vae_homework_2026_fashion/` | VAE Part I figs + ckpt | [folder](https://github.com/AliNikkhah2001/DGM_25855/tree/main/hw2/simulation/vae_homework_2026_fashion) |
| `hw2/simulation/vae_homework_2026_prior/` | Part II modes + ckpts | [folder](https://github.com/AliNikkhah2001/DGM_25855/tree/main/hw2/simulation/vae_homework_2026_prior) |
| `hw2/simulation/vae_homework_2026_restoration/` | Part III restorations | [folder](https://github.com/AliNikkhah2001/DGM_25855/tree/main/hw2/simulation/vae_homework_2026_restoration) |
| `hw2/simulation/dgm_flow_assignment/figures/` | Flow Parts I–III figures | [folder](https://github.com/AliNikkhah2001/DGM_25855/tree/main/hw2/simulation/dgm_flow_assignment/figures) |
| `hw2/simulation/dgm_flow_assignment/mvtec_results.csv` | tile + hazelnut AUROC table | [raw](https://raw.githubusercontent.com/AliNikkhah2001/DGM_25855/main/hw2/simulation/dgm_flow_assignment/mvtec_results.csv) |
| `hw2/simulation/dgm_flow_assignment/part3_diagnostics.json` | NLL / chroma / MAE | [raw](https://raw.githubusercontent.com/AliNikkhah2001/DGM_25855/main/hw2/simulation/dgm_flow_assignment/part3_diagnostics.json) |
| `hw2/simulation/dgm_flow_assignment/checkpoints/stl10_conditional_flow_latest.pt` | Part II flow weights | [LFS](https://media.githubusercontent.com/media/AliNikkhah2001/DGM_25855/main/hw2/simulation/dgm_flow_assignment/checkpoints/stl10_conditional_flow_latest.pt) |

## Notebook wiring

Each practical notebook has a **Public artifacts** markdown cell near the top that points here. Cells that load checkpoints or write figures use the same relative paths listed above so a clone of the repo (or the Drive folder) is enough to re-run.
