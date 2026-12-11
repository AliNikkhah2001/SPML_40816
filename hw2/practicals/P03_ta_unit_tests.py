#!/usr/bin/env python3
"""TA independent unit tests for SPML HW2 P03 (black-box attacks).

Loads ONLY def/class/import statements from the author's P03_BlackBox.ipynb (source, no outputs), binds them to a
tiny fake linear-softmax victim (no MNIST, no Kaggle, no GPU), and re-checks the pure helpers.
Run:  python3 P03_ta_unit_tests.py           (from this folder)
"""
from __future__ import annotations
import ast, json, math, sys
from pathlib import Path
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F

HERE = Path(__file__).parent
nb = json.loads((HERE / "P03_BlackBox.ipynb").read_text())

torch.set_default_dtype(torch.float64)
torch.manual_seed(0); np.random.seed(0)
model = nn.Sequential(nn.Flatten(), nn.Linear(784, 10)).double()
with torch.no_grad():
    model[1].weight.mul_(0.3)
NS = dict(torch=torch, nn=nn, F=F, np=np, math=math, model=model, time=__import__("time"))


def load_defs(src: str):
    """exec only imports / defs / classes of a cell, so no experiment cell (victim training, Kaggle runs) is executed."""
    tree = ast.parse(src)
    keep = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom))]
    exec(compile(ast.Module(body=keep, type_ignores=[]), "<nb>", "exec"), NS)


WANT = ("class QueryBudgetExceeded", "def proj_linf", "def zoo_loss", "def zoo_coord_grad", "def zoo_adam_update",
        "def make_upsampler", "def importance_sampler", "def zoo_binary_search_c", "def zoo_coord_grad_hess",
        "def nes_grad", "def nes_pgd_attack", "def normalize_estimate", "def grid_search", "def partial_score",
        "def nes_eps_decay_attack", "def rank_score", "def jbda_substitute", "def pgd_targeted", "class RoundedBB",
        "def success_curve", "class BlackBox")
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    s = "".join(c["source"])
    if any(w in s for w in WANT):
        load_defs(s)
# make sure ZOO attack / nes helpers were loaded (cell 19 is zoo_attack + upsampler)
for need in ("zoo_attack", "zoo_newton_attack", "nes_pgd_attack_v2", "StatefulDetectorBB", "NoisyBB", "make_label_score",
             "BudgetedQueries", "transfer_eval", "nes_grad_plain", "nes_grad_baseline", "make_partial_score"):
    assert need in NS, need
g = NS
bb = g["BlackBox"](model)
passed, failed = [], []


def check(name):
    def deco(fn):
        try:
            fn(); passed.append(name); print("PASS", name)
        except Exception as e:  # noqa: BLE001
            failed.append((name, repr(e))); print("FAIL", name, "->", repr(e))
        return fn
    return deco


@check("1.1 zoo_loss margins / kappa / p=1e-30 / untargeted")
def _():
    p = torch.tensor([[0.1, 0.7, 0.2], [1e-30, 1.0, 1e-300]])
    targeted = g["zoo_loss"](p, 0, 0.0, True)               # max_{i!=0} log p_i - log p_0, clamped at -kappa=0 from below
    assert torch.allclose(targeted[0], torch.log(torch.tensor(0.7 / 0.1)))
    assert abs(float(targeted[1]) - math.log(1.0 / 1e-30)) < 1e-9          # finite log margin, not 1.0
    # clamp: target already top -> raw margin negative -> clamped to -kappa
    assert float(g["zoo_loss"](torch.tensor([[0.9, 0.05, 0.05]]), 0, 0.0)) == 0.0
    # kappa=0.5: raw margin = -log(0.9/0.05) = -2.89 < -0.5, so the hinge returns exactly -kappa
    assert float(g["zoo_loss"](torch.tensor([[0.9, 0.05, 0.05]]), 0, 0.5)) == -0.5
    # untargeted: log p_t0 - max others
    u = g["zoo_loss"](torch.tensor([[0.9, 0.05, 0.05]]), 0, 0.0, targeted=False)
    assert abs(float(u) - math.log(0.9 / 0.05)) < 1e-12
    assert torch.isfinite(g["zoo_loss"](torch.tensor([[0.0, 1.0, 0.0]]), 0)).all()          # p=0 does not give inf/nan


@check("1.2 zoo_coord_grad: quadratic -> 2w, ONE call, 2B rows")
def _():
    calls = []
    def obj(W): calls.append(W.shape); return (W ** 2).sum(1)
    w = torch.randn(10); idx = torch.tensor([1, 4, 7])
    gr = g["zoo_coord_grad"](obj, w, idx)
    assert len(calls) == 1 and calls[0] == (6, 10)
    assert torch.allclose(gr, 2 * w[idx], atol=1e-6)


@check("1.3 zoo_adam_update: first step = lr*sign(g), per-coordinate t")
def _():
    m = 5; w = torch.zeros(m); st = {k: torch.zeros(m) for k in ("m", "v", "t")}
    g["zoo_adam_update"](w, torch.tensor([0, 2]), torch.tensor([3.0, -0.2]), st, lr=0.01)
    assert torch.allclose(w[[0, 2]], torch.tensor([-0.01, 0.01]), atol=1e-6)               # bias-corrected first step
    g["zoo_adam_update"](w, torch.tensor([2]), torch.tensor([-0.2]), st, lr=0.01)
    assert st["t"].tolist() == [1, 0, 2, 0, 0]


@check("1.4 make_upsampler: constants preserved, identity, size")
def _():
    up = g["make_upsampler"](14)
    assert torch.allclose(up(torch.full((3, 196), 0.7)), torch.full((3, 784), 0.7))
    X = torch.randn(2, 784); assert torch.equal(g["make_upsampler"](28)(X), X)


@check("1.4 zoo_attack: queries == 2B*iters + #checks, keys, success from final check")
def _():
    x0 = torch.rand(784); t = 3
    for it, B, le in [(7, 16, 3), (5, 16, 1), (4, 8, 100)]:
        r = g["zoo_attack"](bb, x0, t, iters=it, B=B, log_every=le, attack_side=14)
        chk = sum(1 for i in range(it) if i % le == 0 or i == it - 1)
        assert r["queries"] == 2 * B * it + chk == bb.queries
        assert set(r) == {"x_adv", "success", "queries", "first_success_q", "linf", "l2"}
        assert isinstance(r["success"], bool)


@check("1.5 importance_sampler: distinct, heavy region favoured, zero->uniform, boundary regions (side=10)")
def _():
    smp = g["importance_sampler"](14, block=4, floor=0.1)
    w = torch.zeros(196); w.reshape(14, 14)[:4, :4] = 1.0
    idx = smp(w, 64); assert len(set(idx.tolist())) == 64
    hit = torch.cat([smp(w, 16) for _ in range(300)])
    share = float(((hit // 14 < 4) & (hit % 14 < 4)).double().mean())
    assert share > 0.5, share
    assert len(set(smp(torch.zeros(196), 196).tolist())) == 196
    s10 = g["importance_sampler"](10, block=4)
    assert len(set(s10(torch.rand(100), 100).tolist())) == 100               # boundary 2-wide regions do not crash


@check("1.6 zoo_binary_search_c bookkeeping with fake zoo_attack (x5, midpoint, smallest-l2 success, total)")
def _():
    orig = g["zoo_attack"]
    seq = {1.0: (False, 3.0), 5.0: (True, 2.5), 3.0: (True, 2.0), 2.0: (False, 9.0)}
    def fake(bb_, x0, t, c, iters, **kw): s, l2 = seq[c]; return dict(success=s, l2=l2, queries=100 + int(c))
    g["zoo_attack"] = fake
    try:
        r = g["zoo_binary_search_c"](None, None, 0, c0=1.0, steps=4)
    finally:
        g["zoo_attack"] = orig
    assert [t[0] for t in r["trace"]] == [1.0, 5.0, 3.0, 2.0]            # x5 until success, then midpoints of (lo,hi)
    assert r["total_queries"] == sum(100 + int(t[0]) for t in r["trace"])
    assert r["trace"][1][0] == 5.0 and r["trace"][2][0] == 3.0
    assert r["best"]["l2"] == min(x[2] for x in r["trace"] if x[1])


@check("1.7 zoo_coord_grad_hess quadratic: g=2w, hs=2; ONE call with 2B+1 rows; newton update fallback")
def _():
    calls = []
    def obj(W): calls.append(W.shape[0]); return (W ** 2).sum(1)
    w = torch.randn(8); idx = torch.tensor([0, 3, 5])
    gr, hs = g["zoo_coord_grad_hess"](obj, w, idx, h=1e-3)
    assert calls == [7] and torch.allclose(gr, 2 * w[idx], atol=1e-5) and torch.allclose(hs, torch.full((3,), 2.0), atol=1e-3)
    w2 = torch.ones(3); g["zoo_newton_update"](w2, torch.tensor([0, 1]), torch.tensor([2.0, 2.0]), torch.tensor([2.0, -1.0]), lr=1.0, eta=0.01)
    assert torch.allclose(w2, torch.tensor([0.0, 0.98, 1.0]))               # Newton step vs fallback eta*g
    r = g["zoo_newton_attack"](bb, torch.rand(784), 2, iters=5, B=8, log_every=1, attack_side=14)
    assert r["queries"] == 5 * (2 * 8 + 1) + 5


@check("2.1 nes_grad: one call, offset cancels exactly under antithetic, cosine ~ sqrt((n/2)/(n/2+d))")
def _():
    d, n = 200, 400; a = torch.randn(d); x = torch.zeros(d); calls = []
    def mk(off): 
        def f(X): calls.append(X.shape); return X @ a + off
        return f
    torch.manual_seed(1); g1 = g["nes_grad"](mk(0.0), x, 1e-3, n)
    torch.manual_seed(1); g2 = g["nes_grad"](mk(1e6), x, 1e-3, n)
    assert torch.allclose(g1, g2, rtol=1e-6, atol=1e-6 * float(g1.abs().max()) + 1e-3)    # exact up to fp rounding of the huge offset
    assert calls[0] == (n, d) and len(calls) == 2
    cs = []
    for s in range(40):
        torch.manual_seed(s); ge = g["nes_grad"](mk(0.0), x, 1e-3, n); cs.append(float(ge @ a / (ge.norm() * a.norm())))
    th = math.sqrt((n / 2) / (n / 2 + d))
    assert abs(np.mean(cs) - th) < 0.04, (np.mean(cs), th)


@check("2.4 nes_grad_plain / nes_grad_baseline: plain contaminated by offset, baseline cancels it, one call each")
def _():
    d, n = 100, 300; a = torch.randn(d); x = torch.zeros(d); rows = []
    f = lambda X: (rows.append(X.shape[0]), X @ a - 20.0)[1]
    torch.manual_seed(2); gp = g["nes_grad_plain"](f, x, 1e-3, n)
    torch.manual_seed(2); gb = g["nes_grad_baseline"](f, x, 1e-3, n)
    assert rows == [n, n + 1]
    cp = float(gp @ a / (gp.norm() * a.norm())); cb = float(gb @ a / (gb.norm() * a.norm()))
    assert abs(cp) < 0.5 and cb > 0.7, (cp, cb)       # baseline sees a clean signal; plain drowned (F^2/sigma^2 ~ 4e8)


@check("2.2 nes_pgd_attack: queries multiple of n+1, <= L, tiny L -> unchanged, 0 queries")
def _():
    x0 = torch.rand(784); t = 4
    for L in (0, 50, 100, 101, 505, 1000):
        torch.manual_seed(0)
        r = g["nes_pgd_attack"](bb, x0, t, 0.3, L, n=100)
        assert r["queries"] <= L and r["queries"] % 101 == 0, (L, r["queries"])
        if L < 101: assert r["queries"] == 0 and torch.equal(r["x_adv"], x0) and r["first_success_q"] is None
        assert r["linf"] <= 0.3 + 1e-12


@check("2.5 normalize_estimate / v2: zero -> 0 finite, beta=0 vs v1 first step, untargeted sign")
def _():
    assert torch.equal(g["normalize_estimate"](torch.zeros(4)), torch.zeros(4))
    assert torch.allclose(g["normalize_estimate"](torch.tensor([1.0, -3.0])), torch.tensor([0.5, -1.5]))
    x0 = torch.rand(784); torch.manual_seed(3)
    r2 = g["nes_pgd_attack_v2"](bb, x0, 1, 0.3, 400, momentum=0.0, n=100)
    torch.manual_seed(3)
    r1 = g["nes_pgd_attack"](bb, x0, 1, 0.3, 400, n=100)
    assert torch.allclose(r1["x_adv"], r2["x_adv"]) and r1["queries"] == r2["queries"]       # beta=0 reproduces v1
    y0 = int(bb.peek(x0)[0].argmax())
    ru = g["nes_pgd_attack_v2"](bb, x0, y0, 0.3, 3000, targeted=False, n=100)
    assert ru["queries"] <= 3000 and ru["queries"] % 101 == 0


@check("2.6 grid_search: Cartesian product, same seeds across cfgs, sort by (-success, median q, inf last)")
def _():
    seen = []
    def run(case, a, b):
        seen.append((a, b, int(torch.randint(1000, (1,)))))
        return {"success": (a + case) > 1, "first_success_q": 100 * b + case, "queries": 1}
    rows = g["grid_search"](run, {"a": [0, 1], "b": [1, 2]}, [0, 1, 2], seed=0)
    assert len(rows) == 4 and rows[0]["cfg"] == {"a": 1, "b": 1}
    # same RNG draw for the same case index in every config
    by_case = {}
    for k, (a, b, r) in enumerate(seen): by_case.setdefault(k % 3, set()).add(r)
    assert all(len(v) == 1 for v in by_case.values())
    rows2 = g["grid_search"](lambda case, a: {"success": False, "first_success_q": None, "queries": 1}, {"a": [1]}, [0, 1])
    assert rows2[0]["median_q"] == float("inf")


@check("3.1 partial_score toy")
def _():
    lab = torch.tensor([[2, 1], [3, 1], [5, 6]]); pr = torch.tensor([[0.6, 0.3], [0.5, 0.4], [0.9, 0.1]])
    assert torch.allclose(g["partial_score"](lab, pr, 1), torch.tensor([0.3, 0.4, 0.0]))


@check("3.2 nes_eps_decay_attack: queries<=L for many L, eps in [eps_adv,1] monotone, no crash")
def _():
    x0 = torch.rand(784); y = 6
    xs = torch.rand(784)
    sc = g["make_partial_score"](bb, y, 3)
    for L in (1, 2, 50, 101, 202, 303, 1000, 2500):
        torch.manual_seed(0)
        r = g["nes_eps_decay_attack"](bb, x0, xs, y, sc, 3, 0.3, L, n=20)
        assert r["queries"] <= L and 0.3 <= r["eps"] <= 1.0 + 1e-12, (L, r["queries"], r["eps"])


@check("4.1 rank_score / make_label_score: toy ranks, cost B*m queries in one call")
def _():
    lab = torch.tensor([[7, 2, 3], [1, 7, 4], [0, 1, 2], [1, 2, 7]])
    assert g["rank_score"](lab, 7, 3).tolist() == [3.0, 2.0, 0.0, 1.0]
    f = g["make_label_score"](bb, 2, 3, 0.05, 4); bb.reset(); out = f(torch.rand(5, 784))
    assert out.shape == (5,) and bb.queries == 20 and f.queries_per_image == 4


@check("5.1 jbda_substitute: 100 seeds / 3 rounds -> exactly 400 victim label queries, duplicates kept")
def _():
    bb.reset(); X = torch.rand(100, 784)
    sub = g["jbda_substitute"](bb, X, rounds=3, epochs=1)
    assert bb.queries == 400, bb.queries


@check("5.2/5.3 pgd_targeted within eps ball + valid box; transfer_eval queries == #cases")
def _():
    X0 = torch.rand(6, 784); tgt = torch.tensor([1, 2, 3, 4, 5, 6])
    net = nn.Sequential(nn.Flatten(), nn.Linear(784, 10)).double()
    Xa = g["pgd_targeted"](lambda z: net(z.reshape(-1, 784)), X0, tgt, 0.2, steps=5)
    assert (Xa - X0).abs().max() <= 0.2 + 1e-9 and Xa.min() >= 0 and Xa.max() <= 1
    net.forward_orig = net.forward
    cases = [(X0[i], int(bb.peek(X0[i])[0].argmax()), int(tgt[i])) for i in range(6)]
    bb.reset(); r = g["transfer_eval"](bb, net, cases, 0.2, steps=3)
    assert bb.queries == 6 and set(r) == {"white_box_on_sub", "targeted_transfer", "untargeted_transfer"}


@check("6.1 RoundedBB / NoisyBB")
def _():
    x = torch.rand(4, 784)
    pr = g["RoundedBB"](model, 1).probs(x); assert torch.allclose(pr, torch.round(pr, decimals=1))
    pn = g["NoisyBB"](model, 0.1).probs(x); assert torch.allclose(pn.sum(1), torch.ones(4)) and (pn > 0).all()


@check("6.2 StatefulDetectorBB: duplicates flagged, banned batch not counted, history kept")
def _():
    d = g["StatefulDetectorBB"](model, tau=0.5, ban_after=5)
    x = torch.rand(1, 784)
    d.probs(x); assert d.flagged == 0 and d.queries == 1
    d.probs(x); assert d.flagged == 1                                  # exact repeat of history
    d.probs(torch.cat([x, x])); assert d.flagged == 3                  # both rows near history and each other
    q_before = d.queries
    try:
        d.probs(torch.cat([x] * 6)); raised = False
    except g["QueryBlocked"]:
        raised = True
    assert raised and d.queries == q_before                            # blocked before the model was called
    far = g["StatefulDetectorBB"](model); far.probs(torch.rand(10, 784) * 10); assert far.flagged == 0


@check("7.1 success_curve toy + all None")
def _():
    sc = g["success_curve"]([4, None, 10, 50], np.array([5, 10, 100]))
    assert sc.tolist() == [0.25, 0.5, 0.75] and g["success_curve"]([None, None], np.array([5])).tolist() == [0]


@check("Q2(a) coupon-collector sanity: E[iters to cover m=784 with B=128 distinct/iter] ~ (m/B)H_m")
def _():
    rng = np.random.default_rng(0); m, B = 784, 128; T = []
    for _ in range(400):
        seen = np.zeros(m, bool); t = 0
        while not seen.all(): seen[rng.choice(m, B, replace=False)] = True; t += 1
        T.append(t)
    approx = m / B * sum(1 / k for k in range(1, m + 1))
    assert abs(np.mean(T) - approx) / approx < 0.12, (np.mean(T), approx)


print(f"\nTA unit tests: {len(passed)} passed, {len(failed)} failed")
for n_, e in failed: print("  FAILED:", n_, e)
sys.exit(1 if failed else 0)
