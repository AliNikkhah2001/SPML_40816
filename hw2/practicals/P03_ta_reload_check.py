#!/usr/bin/env python3
"""TA checkpoint-reload spot check for P03 (no Kaggle, no retraining of the victim).

1. torch.load artifacts/p03/victim_MNIST.pt  -> test accuracy must equal metrics JSON (0.9845).
2. Re-run the cheap *seeded* single-image cells (NES, partial-info k=1, label-only k=3, JBDA) with the author's
   function source from P03_BlackBox.ipynb and compare to p03_metrics.json.  Expensive cells (ZOO 384k queries,
   Part 7 benchmark ~15 min) are NOT re-run -> listed as needs-rerun.
MNIST idx files are read from hw1/practicals/data/MNIST/raw (read only).
"""
import ast, json, math, struct, sys, time, os
from pathlib import Path
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F

HERE = Path(__file__).parent
M = json.loads((HERE / "artifacts/metrics/p03_metrics.json").read_text())
nb = json.loads((HERE / "P03_BlackBox.ipynb").read_text())
RAW = HERE.parent.parent / "hw1/practicals/data/MNIST/raw"

def idx(p):
    b = (RAW / p).read_bytes(); nd = struct.unpack(">I", b[:4])[0] & 0xff
    dims = struct.unpack(">" + "I" * nd, b[4:4 + 4 * nd])
    return np.frombuffer(b, dtype=np.uint8, offset=4 + 4 * nd).reshape(dims).copy()

Xte = torch.tensor(idx("t10k-images-idx3-ubyte")).float().div(255).unsqueeze(1)
yte = torch.tensor(idx("t10k-labels-idx1-ubyte")).long()
Xtr = torch.tensor(idx("train-images-idx3-ubyte")).float().div(255).unsqueeze(1)
ytr = torch.tensor(idx("train-labels-idx1-ubyte")).long()

class Net(nn.Module):                      # copied verbatim from notebook cell 5
    def __init__(self):
        super().__init__()
        self.c1, self.c2 = nn.Conv2d(1, 16, 5), nn.Conv2d(16, 32, 5)
        self.f1, self.f2 = nn.Linear(512, 128), nn.Linear(128, 10)
    def forward(self, x):
        x = F.max_pool2d(F.relu(self.c1(x)), 2)
        x = F.max_pool2d(F.relu(self.c2(x)), 2)
        return self.f2(F.relu(self.f1(x.flatten(1))))

model = Net().float(); model.load_state_dict(torch.load(HERE / "artifacts/p03/victim_MNIST.pt")); model.eval()
model = model.double(); torch.set_default_dtype(torch.float64)
for p in model.parameters(): p.requires_grad_(False)
Xte, Xtr = Xte.double(), Xtr.double()
with torch.no_grad(): acc = (model(Xte).argmax(1) == yte).double().mean().item()
print(f"[1] reloaded ckpt test acc = {acc:.4f}   json = {M['victim']['test_acc']}   match={abs(acc - M['victim']['test_acc']) < 1e-12}")

SEED = 0
NS = dict(torch=torch, nn=nn, F=F, np=np, math=math, os=os, time=time, model=model, Xte=Xte, yte=yte, Xtr=Xtr, ytr=ytr, SEED=SEED)
def load_defs(src):
    t = ast.parse(src); keep = [n for n in t.body if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom))]
    exec(compile(ast.Module(body=keep, type_ignores=[]), "<nb>", "exec"), NS)
for c in nb["cells"]:
    if c["cell_type"] != "code": continue
    s = "".join(c["source"])
    if any(k in s for k in ("class QueryBudgetExceeded", "def proj_linf", "def nes_grad", "def nes_pgd_attack", "def partial_score",
                            "def nes_eps_decay_attack", "def rank_score", "def jbda_substitute", "class RoundedBB",
                            "def sample_of_class", "def normalize_estimate")):
        load_defs(s)
exec("bb = BlackBox(model)", NS)
g = NS; bb = g["bb"]
x0, y_true, y_adv = g["pick_cases"](1, seed=3)[0]
print(f"[2] case: true {y_true} -> target {y_adv}   json: {M['p1_single_zoo']['true']} -> {M['p1_single_zoo']['target']}")

def cmp(name, r, j, keys=("success", "queries", "first_success_q")):
    ok = all(r[k] == j[k] for k in keys) and abs(r["l2"] - j["l2"]) < 1e-6
    print(f"    {name}: queries {r['queries']} (json {j['queries']}), first_q {r['first_success_q']} (json {j['first_success_q']}), "
          f"l2 {r['l2']:.4f} (json {j['l2']:.4f})  -> {'MATCH' if ok else 'DIFF'}")
    return ok

res = []
torch.manual_seed(0); r = g["nes_pgd_attack"](bb, x0, y_adv, eps=0.3, L=20000); res.append(cmp("NES (Part 2)", r, M["p2_single_nes"]))
x_start = g["sample_of_class"](y_adv)
torch.manual_seed(0)
r = g["nes_eps_decay_attack"](bb, x0, x_start, y_adv, g["make_partial_score"](bb, y_adv, 1), k=1, eps_adv=0.3, L=60000, n=50, sigma=1e-3, lr=0.02, delta0=0.02)
res.append(cmp("partial k=1 (Part 3)", r, M["p3_partial_k1"]))
torch.manual_seed(0); t0 = time.time()
r = g["nes_eps_decay_attack"](bb, x0, x_start, y_adv, g["make_label_score"](bb, y_adv, 3, 0.05, 8), k=3, eps_adv=0.3, L=400000, n=20, sigma=0.05, lr=0.02)
res.append(cmp("label-only k=3 (Part 4)", r, M["p4_label_only_k3"])); print(f"    ({time.time() - t0:.0f}s)")
bb.reset(); sub = g["jbda_substitute"](bb, Xtr[:100].reshape(100, 784))
with torch.no_grad(): agree = (sub(Xte.reshape(-1, 784)).argmax(1) == model(Xte).argmax(1)).double().mean().item()
print(f"    JBDA: label queries {bb.queries} (json {M['p5_substitute']['label_queries']}), agreement {agree:.4f} (json {M['p5_substitute']['agreement_with_victim']})")
res.append(bb.queries == 400 and abs(agree - M['p5_substitute']['agreement_with_victim']) < 5e-3)
print("[3] reproduced:", sum(res), "/", len(res))
