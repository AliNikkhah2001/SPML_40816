#!/usr/bin/env python3
"""Re-evaluate P03 patch defenses with multi-restart attacks (best-of-N)."""
from __future__ import annotations
import json, random, copy
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms
from torchvision.models import resnet18
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "p03_multirestart_results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 42
N_RESTARTS = 5
patch_size = 8
step_size = 0.1
test_steps = 10  # match P03 notebook
n_test = 1000

torch.manual_seed(SEED); np.random.seed(SEED); random.seed(SEED)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def make_mask(images, top, left):
    mask = torch.zeros_like(images)
    mask[:, :, top:top+patch_size, left:left+patch_size] = 1.0
    return mask

def patch_attack(model, images, labels, top, left, steps, n_restarts=1):
    """Best-of-N random-restart patch PGD: keep a restart if it flips a still-correct image."""
    model.eval()
    images = images.detach()
    mask = make_mask(images, top, left)
    best = images.clone()
    with torch.no_grad():
        best_ok = model(images).argmax(1).eq(labels)
    for _r in range(n_restarts):
        attacked = images * (1 - mask) + torch.rand_like(images) * mask
        for _ in range(steps):
            attacked = attacked.detach().requires_grad_(True)
            loss = F.cross_entropy(model(attacked), labels)
            model.zero_grad(set_to_none=True)
            loss.backward()
            grad = attacked.grad.detach()
            attacked = (attacked + step_size * grad.sign()).clamp(0, 1)
            attacked = images * (1 - mask) + attacked * mask
            attacked = attacked.detach()
        with torch.no_grad():
            ok = model(attacked).argmax(1).eq(labels)
            # Prefer any successful flip over a still-correct previous iterate.
            replace = (~ok) & best_ok
            if _r == 0:
                best = attacked
                best_ok = ok
            else:
                best = torch.where(replace.view(-1, 1, 1, 1), attacked, best)
                best_ok = torch.where(replace, ok, best_ok)
    return best.detach()

def evaluate_patches(model, loader, n_restarts):
    model.eval()
    clean_correct = robust_correct = total = 0
    attack_correct = [0, 0, 0]
    positions = [(10, 10), (4, 4), (16, 16)]
    for images, labels in tqdm(loader, desc=f"eval r={n_restarts}"):
        images, labels = images.to(device), labels.to(device)
        with torch.no_grad():
            clean_ok = model(images).argmax(1).eq(labels)
        survives = clean_ok.clone()
        clean_correct += int(clean_ok.sum())
        for i, (top, left) in enumerate(positions):
            attacked = patch_attack(model, images, labels, top, left, test_steps, n_restarts=n_restarts)
            with torch.no_grad():
                ok = model(attacked).argmax(1).eq(labels)
            attack_correct[i] += int(ok.sum())
            survives = survives & ok
        robust_correct += int(survives.sum())
        total += len(labels)
    return [100 * clean_correct / total] + [100 * n / total for n in attack_correct] + [100 * robust_correct / total]

# data
transform = transforms.ToTensor()
test_data = datasets.MNIST(root=str(ROOT/"data"), train=False, download=True, transform=transform)
g = torch.Generator().manual_seed(SEED)
idx = torch.randperm(len(test_data), generator=g)[:n_test]
loader = DataLoader(Subset(test_data, idx.tolist()), batch_size=128, shuffle=False)

ckpt_dir = ROOT / "models" / "mnist_patch"
names = {
    "clean": ckpt_dir / "clean.pt",
    "fixed": ckpt_dir / "fixed_position.pt",
    "random": ckpt_dir / "random_position.pt",
}
# discover actual filenames
files = list(ckpt_dir.glob("*.pt")) + list(ckpt_dir.glob("*.pth"))
print("checkpoints:", files)

def make_model():
    model = resnet18(weights=None, num_classes=10)
    model.conv1 = nn.Conv2d(1, 64, kernel_size=3, stride=1, padding=1, bias=False)
    model.maxpool = nn.Identity()
    return model.to(device)


def load_mnist_resnet(path):
    model = make_model()
    obj = torch.load(path, map_location=device, weights_only=True)
    if isinstance(obj, nn.Module):
        return obj.to(device).eval()
    if isinstance(obj, dict) and "state_dict" in obj:
        model.load_state_dict(obj["state_dict"])
    elif isinstance(obj, dict):
        model.load_state_dict(obj)
    else:
        raise TypeError(type(obj))
    return model.eval()

# evaluate the three fine-tuned defenses (skip warmup base)
wanted = ["clean", "fixed_position", "random_position"]
avail = {p.stem: p for p in files if p.stem in wanted}
results = {"n_restarts": N_RESTARTS, "n_test": n_test, "models": {}}
for key in wanted:
    path = avail[key]
    print("Evaluating", path)
    model = load_mnist_resnet(path)
    single = evaluate_patches(model, loader, n_restarts=1)
    multi = evaluate_patches(model, loader, n_restarts=N_RESTARTS)
    results["models"][key] = {
        "path": str(path),
        "single_restart": {"clean": single[0], "pos": single[1:4], "robust_all3": single[4]},
        "multi_restart": {"clean": multi[0], "pos": multi[1:4], "robust_all3": multi[4]},
    }
    print(key, "single", single, "multi", multi)
    del model
    torch.cuda.empty_cache()

(OUT/"summary.json").write_text(json.dumps(results, indent=2))
print("Wrote", OUT/"summary.json")
