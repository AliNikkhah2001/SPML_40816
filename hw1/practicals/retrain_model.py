#!/usr/bin/env python3
"""Fresh 10-epoch PreActResNet-18 CIFAR-10 train; replaces model.pth + train_accuracies.npy."""
from __future__ import annotations
import time
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim import Adam
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from tqdm import tqdm

# reuse architecture from run_cw_full10k
import run_cw_full10k as cwmod

ROOT = Path(__file__).resolve().parent
SEED = 42
EPOCHS = 10
BATCH = 128

def train(model, optimizer, loader, device):
    accs = []
    for epoch in range(EPOCHS):
        model.train()
        correct = total = 0
        for x, y in tqdm(loader, desc=f"epoch {epoch+1}/{EPOCHS}"):
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(x)
            loss = F.cross_entropy(logits, y)
            loss.backward()
            optimizer.step()
            correct += (logits.argmax(1) == y).sum().item()
            total += y.numel()
        acc = 100.0 * correct / max(total, 1)
        accs.append(acc)
        print(f"epoch {epoch+1}: train acc {acc:.2f}%")
    return np.array(accs, dtype=np.float64)

def main():
    torch.manual_seed(SEED); np.random.seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == "cuda":
        torch.cuda.manual_seed_all(SEED)
    transform = transforms.Compose([
        transforms.RandomCrop(32, padding=4),
        transforms.RandomHorizontalFlip(),
        transforms.ToTensor(),
    ])
    # match notebook if it used plain ToTensor — check; for CIFAR homework often just ToTensor
    # Prefer the notebook's train transform if simple:
    transform = transforms.ToTensor()
    trainset = datasets.CIFAR10(root=str(ROOT/"data"), train=True, download=True, transform=transform)
    testset = datasets.CIFAR10(root=str(ROOT/"data"), train=False, download=True, transform=transforms.ToTensor())
    loader = DataLoader(trainset, batch_size=BATCH, shuffle=True, num_workers=2, pin_memory=True)
    testloader = DataLoader(testset, batch_size=256, shuffle=False, num_workers=2)

    # backup old checkpoint
    ckpt = ROOT/"model.pth"
    if ckpt.exists():
        bak = ROOT/f"model.pth.bak_{int(time.time())}"
        ckpt.rename(bak)
        print("backed up old model to", bak)

    model = cwmod.PreActResNet18().to(device)
    opt = Adam(model.parameters())
    accs = train(model, opt, loader, device)
    np.save(ROOT/"train_accuracies.npy", accs)
    torch.save(model, ckpt)
    # quick clean test
    model.eval(); correct=total=0
    with torch.no_grad():
        for x,y in testloader:
            x,y=x.to(device),y.to(device)
            correct += (model(x).argmax(1)==y).sum().item(); total += y.numel()
    print(f"saved {ckpt}; train curve {accs.tolist()}; clean test {100*correct/total:.2f}%")

if __name__ == "__main__":
    main()
