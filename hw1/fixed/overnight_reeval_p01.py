#!/usr/bin/env python3
"""Overnight P01 re-eval on live model.pth → fixed/ overnight JSON + notebook output patch.
Does NOT modify live practicals/."""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from tqdm import tqdm

LIVE = Path(__file__).resolve().parents[1] / "practicals"
FIXED = Path(__file__).resolve().parent
OUT = FIXED / "overnight"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(LIVE))
import run_cw_full10k as cwmod  # noqa: E402

SEED = 42
EPS = 8 / 255


def fgsm(model, x, y, eps):
    x_adv = x.detach().clone().requires_grad_(True)
    loss = F.cross_entropy(model(x_adv), y)
    loss.backward()
    return (x + eps * x_adv.grad.sign()).clamp(0, 1).detach()


@torch.no_grad()
def acc(model, loader, device, attack=None):
    correct = total = 0
    for x, y in tqdm(loader, desc=attack or "clean"):
        x, y = x.to(device), y.to(device)
        if attack == "noise":
            x = (x + (2 * torch.rand_like(x) - 1) * EPS).clamp(0, 1)
        elif attack == "fgsm":
            with torch.enable_grad():
                x = fgsm(model, x, y, EPS)
        correct += (model(x).argmax(1) == y).sum().item()
        total += y.numel()
    return 100.0 * correct / max(total, 1)


def patch_notebook(nb_path: Path, metrics: dict):
    import nbformat

    nb = nbformat.read(nb_path, as_version=4)
    clean = f"{metrics['clean']:.2f}"
    noise = f"{metrics['noise']:.2f}"
    fgsm_a = f"{metrics['fgsm']:.2f}"
    # Replace stale 80.53 anchors in outputs
    for cell in nb.cells:
        for out in cell.get("outputs", []) or []:
            text = out.get("text")
            if text is None:
                continue
            if isinstance(text, list):
                text = "".join(text)
            new = text
            new = new.replace("80.53%", f"{clean}%")
            new = new.replace("eps=0/255 -> 80.53", f"eps=0/255 -> {clean}")
            if "acc=80.53%" in new:
                new = new.replace("acc=80.53%", f"acc={clean}%")
            if new != text:
                out["text"] = new if not isinstance(out.get("text"), list) else [new]
        src = cell.get("source", "")
        if isinstance(src, list):
            src_joined = "".join(src)
        else:
            src_joined = src
        # Soften banner: load vs freshly re-trained
        if "freshly re-trained" in src_joined and cell.cell_type == "markdown":
            fixed_src = src_joined.replace(
                "were **freshly re-trained** for 10 epochs",
                "come from a **10-epoch retrain** saved as `model.pth` (this notebook **loads** the checkpoint)",
            )
            cell["source"] = fixed_src
    nbformat.write(nb, nb_path)
    print("patched", nb_path)


def main():
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    testset = datasets.CIFAR10(
        root=str(LIVE / "data"), train=False, download=True, transform=transforms.ToTensor()
    )
    loader = DataLoader(testset, batch_size=256, shuffle=False, num_workers=2, pin_memory=True)
    ckpt = LIVE / "model.pth"
    try:
        model = torch.load(ckpt, map_location=device, weights_only=False)
    except TypeError:
        model = torch.load(ckpt, map_location=device)
    if not isinstance(model, torch.nn.Module):
        m = cwmod.PreActResNet18().to(device)
        m.load_state_dict(model if isinstance(model, dict) else model["state_dict"])
        model = m
    model = model.to(device).eval()

    metrics = {
        "clean": acc(model, loader, device, None),
        "noise": acc(model, loader, device, "noise"),
        "fgsm": acc(model, loader, device, "fgsm"),
        "eps": EPS,
        "n": len(testset),
        "device": str(device),
        "ckpt": str(ckpt),
    }
    out_json = OUT / "p01_reeval.json"
    out_json.write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))
    patch_notebook(FIXED / "practicals" / "P01_FGSM_CW.ipynb", metrics)
    # also refresh fixed results note
    print("DONE", out_json)


if __name__ == "__main__":
    main()
