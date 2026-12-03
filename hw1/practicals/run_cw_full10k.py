#!/usr/bin/env python3
"""Full CIFAR-10 test CW (binary-search) for standard + RobustBench models.

Writes incremental JSON under cw_full10k_results/ so a long run can be resumed.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "cw_full10k_results"
OUT.mkdir(exist_ok=True)

SEED = 42
BATCH = 16  # 6GB laptop GPU; raise on T4/A100
CW_STEPS = 50
CW_BIN_SEARCH = 5
CW_LR = 0.01


class PreActBlock(nn.Module):
    expansion = 1

    def __init__(self, in_planes, planes, stride=1):
        super().__init__()
        self.bn1 = nn.BatchNorm2d(in_planes)
        self.conv1 = nn.Conv2d(in_planes, planes, kernel_size=3, stride=stride, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(planes)
        self.conv2 = nn.Conv2d(planes, planes, kernel_size=3, stride=1, padding=1, bias=False)
        if stride != 1 or in_planes != self.expansion * planes:
            downsample_conv = nn.Conv2d(in_planes, self.expansion * planes, kernel_size=1, stride=stride, bias=False)
            self.shortcut = nn.Sequential(downsample_conv)

    def forward(self, x):
        out = F.relu(self.bn1(x))
        shortcut = self.shortcut(x) if hasattr(self, "shortcut") else x
        out = self.conv1(out)
        out = self.conv2(F.relu(self.bn2(out)))
        out += shortcut
        return out


class PreActResNet(nn.Module):
    def __init__(self, block, num_blocks, num_classes: int = 10, in_channels: int = 3):
        super().__init__()
        self.in_planes = 64
        self.conv1 = nn.Conv2d(in_channels, 64, kernel_size=3, stride=1, padding=1, bias=False)
        self.layer1 = self._make_layer(block, 64, num_blocks[0], stride=1)
        self.layer2 = self._make_layer(block, 128, num_blocks[1], stride=2)
        self.layer3 = self._make_layer(block, 256, num_blocks[2], stride=2)
        self.layer4 = self._make_layer(block, 512, num_blocks[3], stride=2)
        self.bn = nn.BatchNorm2d(512 * block.expansion)
        self.linear = nn.Linear(512 * block.expansion, num_classes)

    def _make_layer(self, block, planes, num_blocks, stride):
        strides = [stride] + [1] * (num_blocks - 1)
        layers = []
        for stride in strides:
            layers.append(block(self.in_planes, planes, stride))
            self.in_planes = planes * block.expansion
        return nn.Sequential(*layers)

    def forward(self, x):
        out = self.conv1(x)
        out = self.layer1(out)
        out = self.layer2(out)
        out = self.layer3(out)
        out = self.layer4(out)
        out = F.relu(self.bn(out))
        out = F.avg_pool2d(out, out.shape[-1])
        out = out.view(out.size(0), -1)
        return self.linear(out)


def PreActResNet18(**kwargs):
    return PreActResNet(PreActBlock, [2, 2, 2, 2], **kwargs)


def f(outputs, labels, kappa):
    batch = torch.arange(outputs.size(0), device=outputs.device)
    real = outputs[batch, labels]
    other = outputs.clone()
    other[batch, labels] = float("-inf")
    return torch.clamp(real - other.max(dim=1).values, min=-kappa)


def cw(model, x, y, c=1.0, kappa=0.0, steps=50, lr=0.01, binary_search_steps=5, c_init=1e-3, c_max=1e2):
    model.eval()
    x = x.detach()
    batch = x.size(0)
    device_x = x.device

    best = x.clone()
    best_dist = torch.full((batch,), float("inf"), device=device_x)
    found = torch.zeros(batch, dtype=torch.bool, device=device_x)

    c_lo = torch.zeros(batch, device=device_x)
    c_hi = torch.full((batch,), c_max, device=device_x)
    hi_set = torch.zeros(batch, dtype=torch.bool, device=device_x)
    c_cur = torch.full((batch,), float(c_init if binary_search_steps > 1 else c), device=device_x)

    for _bs in range(max(1, binary_search_steps)):
        x_tan = (x * 2 - 1).clamp(-1 + 1e-6, 1 - 1e-6)
        w = torch.atanh(x_tan).detach().requires_grad_(True)
        opt = torch.optim.Adam([w], lr=lr)
        local_best = x.clone()
        local_dist = torch.full((batch,), float("inf"), device=device_x)
        local_ok = torch.zeros(batch, dtype=torch.bool, device=device_x)

        for _step in range(steps):
            x_adv = 0.5 * (torch.tanh(w) + 1)
            logits = model(x_adv)
            dist = ((x_adv - x) ** 2).flatten(1).sum(1)
            margin = f(logits, y, kappa)
            cost = (dist + c_cur * margin).sum()
            opt.zero_grad(set_to_none=True)
            cost.backward()
            opt.step()

            with torch.no_grad():
                preds = logits.argmax(1)
                success = preds != y
                improved = success & (dist < local_dist)
                local_best[improved] = x_adv[improved].detach()
                local_dist[improved] = dist[improved].detach()
                local_ok |= success

        with torch.no_grad():
            better = local_ok & (local_dist < best_dist)
            best[better] = local_best[better]
            best_dist[better] = local_dist[better]
            found |= local_ok

            if binary_search_steps <= 1:
                break

            succ = local_ok
            fail = ~local_ok
            c_hi = torch.where(succ, c_cur, c_hi)
            hi_set = hi_set | succ
            c_lo = torch.where(fail, c_cur, c_lo)

            grow = fail & (~hi_set)
            mid = 0.5 * (c_lo + c_hi)
            c_cur = torch.where(grow, (c_cur * 10.0).clamp(max=c_max), mid)

    out = best.clone()
    out[~found] = x[~found]
    return out.detach()


def load_standard(device):
    ckpt = ROOT / "model.pth"
    try:
        model = torch.load(ckpt, map_location=device, weights_only=False)
        if not isinstance(model, nn.Module):
            raise TypeError("not a Module")
        return model.to(device).eval()
    except Exception as err:
        print(f"Full-module load failed ({err}); state_dict path")
        model = PreActResNet18().to(device)
        state = torch.load(ckpt, map_location=device, weights_only=False)
        if isinstance(state, dict) and "state_dict" in state:
            model.load_state_dict(state["state_dict"])
        else:
            model.load_state_dict(state)
        return model.eval()


def load_robust(device):
    from robustbench.utils import load_model

    model = load_model(model_name="Gowal2021Improving_R18_ddpm_100m", dataset="cifar10", threat_model="Linf")
    return model.to(device).eval()


def run_cw(name: str, model: nn.Module, loader: DataLoader, device: torch.device):
    out_path = OUT / f"{name}.json"
    progress_path = OUT / f"{name}_progress.json"
    start_batch = 0
    norms_acc = []
    correct = 0
    total = 0
    t0 = time.time()

    if progress_path.exists():
        prog = json.loads(progress_path.read_text())
        start_batch = int(prog.get("batches_done", 0))
        correct = int(prog.get("correct", 0))
        total = int(prog.get("total", 0))
        norms_acc = prog.get("norms", [])
        print(f"Resuming {name} from batch {start_batch} ({total} images so far)")

    params = dict(steps=CW_STEPS, lr=CW_LR, binary_search_steps=CW_BIN_SEARCH)
    for bi, (x, y) in enumerate(tqdm(loader, desc=f"CW {name}")):
        if bi < start_batch:
            continue
        x, y = x.to(device), y.to(device)
        x_adv = cw(model, x, y, **params)
        with torch.no_grad():
            preds = model(x_adv).argmax(1)
            norms = (x_adv - x).flatten(1).norm(p=2, dim=1)
            correct += (preds == y).sum().item()
            total += y.numel()
            norms_acc.extend(norms.detach().cpu().tolist())

        if (bi + 1) % 5 == 0 or (bi + 1) == len(loader):
            progress_path.write_text(
                json.dumps(
                    {
                        "batches_done": bi + 1,
                        "correct": correct,
                        "total": total,
                        "norms": norms_acc,
                        "elapsed_sec": time.time() - t0,
                        "acc_so_far": 100.0 * correct / max(total, 1),
                    }
                )
            )

    norms_t = torch.tensor(norms_acc)
    result = {
        "name": name,
        "n": total,
        "acc": 100.0 * correct / max(total, 1),
        "l2_mean": float(norms_t.mean()),
        "l2_median": float(norms_t.median()),
        "l2_success_mean": float(norms_t[norms_t > 1e-8].mean()) if (norms_t > 1e-8).any() else None,
        "params": params,
        "batch_size": BATCH,
        "elapsed_sec": time.time() - t0,
        "device": str(device),
    }
    out_path.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
    return result


def main():
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == "cuda":
        torch.cuda.manual_seed_all(SEED)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
    print(f"device={device} batch={BATCH}")

    transform = transforms.Compose([transforms.ToTensor()])
    testset = datasets.CIFAR10(root=str(ROOT / "data"), train=False, download=True, transform=transform)
    loader = DataLoader(testset, batch_size=BATCH, shuffle=False, num_workers=2, pin_memory=device.type == "cuda")
    print(f"test images: {len(testset)}")

    summary = {}
    std_path = OUT / "standard.json"
    if std_path.exists():
        print("standard.json already present; skipping standard model")
        summary["standard"] = json.loads(std_path.read_text())
    else:
        model = load_standard(device)
        summary["standard"] = run_cw("standard", model, loader, device)
        del model
        torch.cuda.empty_cache()

    rb_path = OUT / "robust.json"
    if rb_path.exists():
        print("robust.json already present; skipping robust model")
        summary["robust"] = json.loads(rb_path.read_text())
    else:
        model = load_robust(device)
        summary["robust"] = run_cw("robust", model, loader, device)

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print("Wrote", OUT / "summary.json")


if __name__ == "__main__":
    main()
