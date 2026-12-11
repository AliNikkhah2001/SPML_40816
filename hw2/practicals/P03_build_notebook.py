"""Builds P03_BlackBox.ipynb from official/P03_BlackBox.ipynb by filling the student cells.
Only P03 files are touched. Run:  python3 P03_build_notebook.py [--out PATH]
Answers (Q1..Q13) are injected separately by P03_inject_answers.py after the Kaggle run."""
import sys, copy, json
import nbformat

SRC = "official/P03_BlackBox.ipynb"
OUT = "P03_BlackBox.ipynb"
if "--out" in sys.argv:
    OUT = sys.argv[sys.argv.index("--out") + 1]

nb = nbformat.read(SRC, 4)
by_id = {c["id"]: i for i, c in enumerate(nb.cells)}


def rep(cell_id, old, new, count=1):
    c = nb.cells[by_id[cell_id]]
    assert c.source.count(old) >= 1, (cell_id, old[:60])
    c.source = c.source.replace(old, new, count)


def new_code(src):
    return nbformat.v4.new_code_cell(src.strip("\n"))


def new_md(src):
    return nbformat.v4.new_markdown_cell(src.strip("\n"))


inserts = []  # (after_cell_id, [cells])


def insert_after(cell_id, *cells):
    inserts.append((cell_id, list(cells)))


def prepend(cell_id, line):
    c = nb.cells[by_id[cell_id]]
    c.source = line + "\n" + c.source


STUB = "    # YOUR CODE HERE\n    raise NotImplementedError"

# ---------------------------------------------------------------- setup / banner
rep("7829a5b1", "plt.rcParams.update", '''print("torch", torch.__version__, "| numpy", np.__version__, "| cuda available:", torch.cuda.is_available(),
      "| cpu threads:", torch.get_num_threads())
print("The victim is a tiny CNN evaluated on CPU in float64 (see the note in Part 0); no GPU is used.")
plt.rcParams.update''')

insert_after("7829a5b1", new_code(r'''
# ---- evidence plumbing (added by the student): every figure is saved to artifacts/p03 *and* shown,
# ---- every reported number goes into METRICS and is dumped to artifacts/metrics/p03_metrics.json
import json
ART, MET = "artifacts/p03", "artifacts/metrics"
os.makedirs(ART, exist_ok=True); os.makedirs(MET, exist_ok=True)
METRICS = {"seed": SEED}
_FIG = {"name": None, "count": 0}
def set_fig(name): _FIG["name"] = name
_orig_show = plt.show
def _show_and_save(*a, **k):
    _FIG["count"] += 1
    name = _FIG["name"] or f"fig{_FIG['count']:02d}"
    path = f"{ART}/{name}.png"
    plt.gcf().savefig(path, dpi=130, bbox_inches="tight"); print("[saved figure]", path)
    _FIG["name"] = None
    _orig_show(*a, **k)
plt.show = _show_and_save
def _jsonable(o):
    if isinstance(o, (np.floating, np.integer)): return o.item()
    if isinstance(o, np.ndarray): return o.tolist()
    if isinstance(o, torch.Tensor): return o.tolist()
    if isinstance(o, float) and (o != o or o in (float("inf"), float("-inf"))): return str(o)
    return str(o)
def _clean(o):   # strict JSON: NaN/inf -> string, numpy -> python
    if isinstance(o, dict): return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)): o = o.item()
    if isinstance(o, float) and (o != o or o in (float("inf"), float("-inf"))): return str(o)
    return o
def save_metrics():
    with open(f"{MET}/p03_metrics.json", "w") as fh: json.dump(_clean(METRICS), fh, indent=1, default=_jsonable)
    print("[saved metrics]", f"{MET}/p03_metrics.json", "keys:", list(METRICS))
def fnum(v):   # float for JSON (nan/inf -> string handled by _jsonable)
    return None if v is None else float(v)
'''))

rep("10ca8135", "If MNIST cannot be downloaded", "(Added note: the checkpoint is saved to `artifacts/p03/victim_MNIST.pt`; the cell prints whether it *trained* or only *loaded* it.)\nIf MNIST cannot be downloaded")

rep("ecea8352", '''CKPT = f"victim_{DATASET}.pt"
model = Net().float()
if os.path.exists(CKPT):
    model.load_state_dict(torch.load(CKPT))
else:
    t0 = time.time(); model = train_victim(3 if DATASET == "MNIST" else 40); torch.save(model.state_dict(), CKPT)
    print("trained in %.0fs" % (time.time() - t0))''',
'''os.makedirs("artifacts/p03", exist_ok=True)
CKPT = f"artifacts/p03/victim_{DATASET}.pt"
model = Net().float()
if os.path.exists(CKPT):
    model.load_state_dict(torch.load(CKPT))
    print(f"[victim] LOADED existing checkpoint {CKPT} (no training in this run)")
else:
    t0 = time.time(); model = train_victim(3 if DATASET == "MNIST" else 40); torch.save(model.state_dict(), CKPT)
    print(f"[victim] TRAINED from scratch in {time.time() - t0:.0f}s ({3 if DATASET == 'MNIST' else 40} epochs) and SAVED to {CKPT}")''')
rep("ecea8352", 'with torch.no_grad(): print("victim test accuracy: %.4f" % (model(Xte).argmax(1) == yte).double().mean())',
    '''with torch.no_grad(): VICTIM_ACC = (model(Xte).argmax(1) == yte).double().mean().item()
print("victim test accuracy: %.4f" % VICTIM_ACC)
METRICS["victim"] = {"dataset": DATASET, "test_acc": VICTIM_ACC, "ckpt": CKPT}''')

# ---------------------------------------------------------------- Part 1
rep("28a025b1", STUB, r'''    # Work on log-probabilities: a confident net can output p ~ 1e-30 or smaller, where the *probability* margin is
    # numerically zero while the log margin is still a useful signal. clamp_min only protects log(0).
    logp = torch.log(probs.clamp_min(torch.finfo(probs.dtype).tiny))          # [N,K]
    keep = torch.ones(logp.shape[1], dtype=torch.bool, device=logp.device); keep[t] = False
    best_other = logp[:, keep].max(dim=1).values                              # max_{i != t} log F_i
    margin = best_other - logp[:, t] if targeted else logp[:, t] - best_other # untargeted: log F_t0 - max_{i != t0} log F_i
    return margin.clamp_min(-kappa)                                            # max{margin, -kappa}''')

rep("c2f0ca5c", STUB, r'''    B = len(idx); m = w.numel()
    W = w.unsqueeze(0).repeat(2 * B, 1)                         # rows 0..B-1: +h e_i, rows B..2B-1: -h e_i
    rows = torch.arange(B)
    W[rows, idx] += h; W[B + rows, idx] -= h
    vals = obj(W)                                               # ONE call, 2B rows = 2B queries
    return (vals[:B] - vals[B:]) / (2 * h)''')

rep("003b70aa", STUB, r'''    st["t"][idx] += 1                                           # each coordinate has its OWN step counter
    st["m"][idx] = b1 * st["m"][idx] + (1 - b1) * g
    st["v"][idx] = b2 * st["v"][idx] + (1 - b2) * g * g
    t_i = st["t"][idx].to(g.dtype)
    m_hat = st["m"][idx] / (1 - b1 ** t_i)                      # bias correction with the coordinate's own count
    v_hat = st["v"][idx] / (1 - b2 ** t_i)
    w[idx] -= lr * m_hat / (v_hat.sqrt() + eps)''')

rep("228ced4a", STUB, r'''    if m_side == side:
        return lambda W: W.reshape(-1, side * side)
    def up(W):
        img = W.reshape(-1, 1, m_side, m_side)
        return F.interpolate(img, size=(side, side), mode="bilinear", align_corners=False).reshape(-1, side * side)
    return up''')

rep("228ced4a", '''    # YOUR CODE HERE
    # Initialize the reduced perturbation, upsampler, per-coordinate Adam state, and first success.
    # Build the batched distortion + c * zoo_loss objective using counted probability queries.
    # Implement sampling, finite differences, ZO-Adam, and clamping for every iteration.
    # At the scheduled/final checks, determine counted success and record first_success_q.
    # Log to tracker if supplied; final success must describe the final checked image.
    # Return x_adv, success, queries, first_success_q, linf, and l2.
    raise NotImplementedError("zoo_attack")''', r'''    x0 = x0.reshape(-1); p = x0.numel(); side = int(round(math.sqrt(p)))
    m = attack_side ** 2; B = min(B, m)                       # cannot draw more distinct coordinates than exist
    up = make_upsampler(attack_side, side)
    w = torch.zeros(m, dtype=x0.dtype)                        # reduced perturbation, start at 0
    st = {k: torch.zeros(m, dtype=x0.dtype) for k in ("m", "v", "t")}   # per-coordinate Adam state + step counters
    draw = sampler if sampler is not None else (lambda w_, B_: torch.randperm(m)[:B_])
    image = lambda W: (x0 + up(W)).clamp(0, 1)                # x = clip(x0 + up(w))

    def obj(W):                                               # [N,m] -> [N]; every row = one counted query
        X = image(W)
        return ((X - x0) ** 2).sum(1) + c * zoo_loss(bb.probs(X), t, kappa, targeted=True)

    success, first_success_q = False, None
    for it in range(iters):
        idx = draw(w, B)
        g = zoo_coord_grad(obj, w, idx, h)                    # 2B queries
        zoo_adam_update(w, idx, g, st, lr)
        w.clamp_(-1, 1)
        if it % log_every == 0 or it == iters - 1:            # counted success check (1 query)
            x = image(w.unsqueeze(0))[0]
            success = bool(bb.probs(x.unsqueeze(0))[0].argmax() == t)
            if success and first_success_q is None: first_success_q = bb.queries
            if tracker is not None: tracker.log(x)            # uncounted monitoring
    x_adv = image(w.unsqueeze(0))[0]                          # last iteration always checked, so `success` is for this x_adv
    d = x_adv - x0
    return dict(x_adv=x_adv, success=success, queries=bb.queries, first_success_q=first_success_q,
                linf=float(d.abs().max()), l2=float(d.norm()))''')

rep("0e1d87d4", '''        # YOUR CODE HERE
        raise NotImplementedError''', r'''        m = w.numel(); B = min(B, m)
        a = w.abs().reshape(side, side)
        cw = torch.zeros(side, side, dtype=a.dtype)                   # per-coordinate weight = mean|w| of its region
        for r0 in range(0, side, block):
            for c0 in range(0, side, block):                          # boundary regions are smaller: mean over real coords
                cw[r0:r0 + block, c0:c0 + block] = a[r0:r0 + block, c0:c0 + block].mean()
        cw = cw.reshape(-1)
        if float(cw.sum()) <= 0:                                      # all regional means zero -> uniform
            probs = torch.full((m,), 1.0 / m, dtype=a.dtype)
        else:
            probs = (1 - floor) * cw / cw.sum() + floor / m           # mix with the uniform floor
        return torch.multinomial(probs, B, replacement=False)         # B DISTINCT coordinates''')

rep("0f24861b", STUB, r'''    lo, hi, c = 0.0, None, float(c0)
    best, total, trace = None, 0, []
    for _ in range(steps):
        r = zoo_attack(bb, x0, t, c=c, iters=iters, **kw)           # resets the counter itself
        total += r["queries"]                                       # failures cost queries too
        trace.append((c, bool(r["success"]), r["l2"]))
        if r["success"]:                                            # final counted success only
            if best is None or r["l2"] < best["l2"]: best = r
            hi = c; c = 0.5 * (lo + hi)
        else:
            lo = c; c = c * 5 if hi is None else 0.5 * (lo + hi)
    return dict(best=best, total_queries=total, trace=trace)''')

rep("29bc6407", '''    # YOUR CODE HERE
    raise NotImplementedError

def zoo_newton_update''', r'''    B = len(idx)
    W = w.unsqueeze(0).repeat(2 * B + 1, 1)                     # row 0 = w, rows 1..B = +h, rows B+1..2B = -h
    rows = torch.arange(B)
    W[1 + rows, idx] += h; W[1 + B + rows, idx] -= h
    vals = obj(W)                                               # ONE call, 2B+1 rows
    f0, fp, fm = vals[0], vals[1:B + 1], vals[B + 1:]
    return (fp - fm) / (2 * h), (fp - 2 * f0 + fm) / (h * h)

def zoo_newton_update''')
rep("29bc6407", '''    # YOUR CODE HERE
    raise NotImplementedError

def zoo_newton_attack''', r'''    newton = hs > hmin
    step = torch.where(newton, lr * g / torch.where(newton, hs, torch.ones_like(hs)), eta * g)
    w[idx] -= step

def zoo_newton_attack''')
rep("29bc6407", '''    # YOUR CODE HERE
    # Initialize the reduced perturbation, upsampler, objective, and first-success record.
    # Implement gradient/Hessian estimation, Newton updates, and w clamping to [-1, 1].
    # Implement scheduled/final counted success checks and optional tracking.
    # Return the same result fields and final-success semantics as zoo_attack.
    raise NotImplementedError("zoo_newton_attack")''', r'''    x0 = x0.reshape(-1); p = x0.numel(); side = int(round(math.sqrt(p)))
    m = attack_side ** 2; B = min(B, m)
    up = make_upsampler(attack_side, side)
    w = torch.zeros(m, dtype=x0.dtype)
    image = lambda W: (x0 + up(W)).clamp(0, 1)

    def obj(W):
        X = image(W)
        return ((X - x0) ** 2).sum(1) + c * zoo_loss(bb.probs(X), t, kappa, targeted=True)

    success, first_success_q = False, None
    for it in range(iters):
        idx = torch.randperm(m)[:B]
        g, hs = zoo_coord_grad_hess(obj, w, idx, h)           # 2B+1 queries
        zoo_newton_update(w, idx, g, hs, lr=lr)
        w.clamp_(-1, 1)
        if it % log_every == 0 or it == iters - 1:
            x = image(w.unsqueeze(0))[0]
            success = bool(bb.probs(x.unsqueeze(0))[0].argmax() == t)
            if success and first_success_q is None: first_success_q = bb.queries
            if tracker is not None: tracker.log(x)
    x_adv = image(w.unsqueeze(0))[0]
    d = x_adv - x0
    return dict(x_adv=x_adv, success=success, queries=bb.queries, first_success_q=first_success_q,
                linf=float(d.abs().max()), l2=float(d.norm()))''')

# ---- metric recording for Part 1 + sanity checks
prepend("3f87a1a1", 'set_fig("p1_zoo_progress")')
prepend("eaccc85a", "")  # keep as is (figure saved below)
prepend("d9efdc96", 'set_fig("p1_zoo_adam_vs_newton")')

# the Part-1 variants cell: name the figure
c = nb.cells[by_id["eaccc85a"]]
c.source = c.source.replace("plt.show()", 'set_fig("p1_zoo_three_variants"); plt.show()')
c.source = c.source.strip("\n")

insert_after("3f87a1a1", new_code(r'''
METRICS["p1_single_zoo"] = {"true": y_true, "target": y_adv, **{k: v for k, v in res_zoo.items() if k != "x_adv"}}
print("ZOO single run: expected queries =", 1500 * 2 * 128 + sum(1 for it in range(1500) if it % 5 == 0 or it == 1499), "| measured:", res_zoo["queries"])
assert res_zoo["queries"] == 1500 * 2 * 128 + sum(1 for it in range(1500) if it % 5 == 0 or it == 1499)
'''))

insert_after("28a025b1", new_code(r'''
# ---- own check for Task 1.1: hand-computed margins and tiny probabilities (no victim queries)
_pr = torch.tensor([[0.7, 0.2, 0.1], [0.1, 0.8, 0.1], [1e-30, 1.0, 1e-35]])
_l = zoo_loss(_pr, 1, kappa=0.0, targeted=True)               # target 1: max_{i!=1} log p_i - log p_1
assert abs(_l[0] - (math.log(0.7) - math.log(0.2))) < 1e-12 and _l[1] == 0.0       # second row: target already wins -> clamp at -kappa=0
assert abs(zoo_loss(_pr, 1, kappa=5.0)[1] - (math.log(0.1) - math.log(0.8))) < 1e-12
assert abs(zoo_loss(_pr, 1, targeted=False)[1] - (math.log(0.8) - math.log(0.1))) < 1e-12   # untargeted t0=1
assert torch.isfinite(zoo_loss(torch.tensor([[0.0, 1.0, 0.0]]), 0, 0.0)).all()             # exact zeros stay finite
print("zoo_loss: log-margin on p=1e-30 vs 1:", float(zoo_loss(torch.tensor([[1e-30, 1.0]]), 0)), " (probability margin would be ~1.0 - 1e-30)")
'''))

insert_after("c2f0ca5c", new_code(r'''
# ---- own check for Task 1.2: quadratic objective -> exact derivative; exactly ONE obj call with 2B rows
_calls = []
def _quad(W): _calls.append(W.shape); return (W ** 2).sum(1) + 3 * W[:, 0]
_w = torch.randn(10); _idx = torch.tensor([0, 3, 7])
_g = zoo_coord_grad(_quad, _w, _idx, 1e-4)
assert _calls == [(6, 10)], _calls
torch.testing.assert_close(_g, 2 * _w[_idx] + torch.tensor([3., 0., 0.]), atol=1e-6, rtol=0)
print("zoo_coord_grad OK: one call, shape", _calls[0])
'''))

insert_after("003b70aa", new_code(r'''
# ---- own check for Task 1.3: first Adam step has size lr*sign(g); counters are per coordinate
_w = torch.zeros(5); _st = {k: torch.zeros(5) for k in "mvt"}
zoo_adam_update(_w, torch.tensor([0, 1]), torch.tensor([4.0, -0.5]), _st, lr=0.1)
torch.testing.assert_close(_w[:2], torch.tensor([-0.1, 0.1]), atol=1e-6, rtol=0)
zoo_adam_update(_w, torch.tensor([1, 2]), torch.tensor([-0.5, 2.0]), _st, lr=0.1)
assert _st["t"].tolist() == [1, 2, 1, 0, 0], _st["t"]                # coordinate 1 updated twice, 2 once, 3-4 never
assert torch.allclose(_w[2], torch.tensor(-0.1), atol=1e-6) and _w[3] == 0 and _w[4] == 0
print("zoo_adam_update OK, step counters:", _st["t"].tolist())
'''))

insert_after("228ced4a", new_code(r'''
# ---- own checks for Tasks 1.4 / 1.5 / 1.6 / 1.7 helpers and query accounting (tiny runs, same victim)
_up = make_upsampler(14); _ones = torch.ones(2, 196)
assert _up(_ones).shape == (2, 784) and torch.allclose(_up(_ones), torch.ones(2, 784))      # bilinear keeps constants
assert make_upsampler(28)(torch.arange(784.).reshape(1, 784)).equal(torch.arange(784.).reshape(1, 784))
_xq, _yq, _tq = pick_cases(1, seed=3)[0]
_B, _it, _le = 16, 7, 3
_r = zoo_attack(bb, _xq, _tq, iters=_it, B=_B, log_every=_le, attack_side=14)
_chk = sum(1 for i in range(_it) if i % _le == 0 or i == _it - 1)
assert _r["queries"] == 2 * _B * _it + _chk == bb.queries, (_r["queries"], 2 * _B * _it + _chk)
assert set(_r) == {"x_adv", "success", "queries", "first_success_q", "linf", "l2"}
_r = zoo_attack(bb, _xq, _tq, iters=5, B=_B, log_every=1, attack_side=14); assert _r["queries"] == 5 * (2 * _B + 1)
print("ZOO query accounting OK")
'''))


insert_after("29bc6407", new_code(r'''
# ---- own checks for Tasks 1.6 / 1.7: Newton on a quadratic, query accounting of Newton and of the c search
_calls = []
def _quad2(W): _calls.append(W.shape); return (W ** 2).sum(1)
_w = torch.randn(10); _idx = torch.tensor([1, 4, 8])
_g, _hs = zoo_coord_grad_hess(_quad2, _w, _idx, 1e-4)
assert _calls == [(7, 10)] and torch.allclose(_g, 2 * _w[_idx], atol=1e-6) and torch.allclose(_hs, torch.full((3,), 2.0), atol=1e-3)
_w2 = _w.clone(); zoo_newton_update(_w2, _idx, _g, _hs, lr=1.0)                  # one Newton step on x^2 lands on the minimiser
assert torch.allclose(_w2[_idx], torch.zeros(3), atol=1e-5)
_w3 = _w.clone(); zoo_newton_update(_w3, _idx, _g, torch.tensor([-1.0, 0.0, 2.0]), lr=1.0, eta=0.01)   # bad curvature -> gradient step
assert torch.allclose(_w3[_idx[:2]], _w[_idx[:2]] - 0.01 * _g[:2], atol=1e-9)
_xq, _yq, _tq = pick_cases(1, seed=3)[0]
_r = zoo_newton_attack(bb, _xq, _tq, iters=4, B=8, log_every=2, attack_side=14); assert _r["queries"] == 4 * (2 * 8 + 1) + 3   # checks at it=0,2,3
_bs = zoo_binary_search_c(bb, _xq, _tq, c0=1.0, steps=3, iters=6, B=8, attack_side=14, log_every=2)
assert _bs["total_queries"] == 3 * (6 * 16 + 4) and len(_bs["trace"]) == 3          # checks at it=0,2,4,5 -> 4 per trial
print("ZOO-Newton and binary-search checks OK")
'''))


insert_after("0e1d87d4", new_code(r'''
# ---- own check for Task 1.5: distinct indices, heavy region favoured, all-zero w -> uniform
_smp = importance_sampler(14, block=4, floor=0.1)
_wt = torch.zeros(196); _wt.reshape(14, 14)[:4, :4] = 1.0                              # all mass in the top-left region
_idx = _smp(_wt, 64); assert len(set(_idx.tolist())) == 64                              # distinct (no replacement)
_hit = torch.cat([_smp(_wt, 16) for _ in range(200)])
print("importance sampler: share of draws in the heavy 4x4 region = %.2f (uniform would be %.2f)" %
      (float(((_hit // 14 < 4) & (_hit % 14 < 4)).double().mean()), 16 / 196))
assert len(set(_smp(torch.zeros(196), 196).tolist())) == 196                            # all-zero w -> uniform, still distinct
'''))

# ---------------------------------------------------------------- Part 2

rep("6c0f5214", '''    # YOUR CODE HERE
    # Initialize x, best=-inf, plateau state, and first_success_q.
    # Build target log scores using query_api.probs, then estimate gradients with nes_grad.
    # Start an iteration only if query_api.can_fit(n + 1).
    # Implement projected sign steps, the one candidate check, annealing, and early stopping.
    # Reuse the counted candidate response for the metric and first observed success.
    # Add tracker calls if provided; use bb.peek only for final diagnostic success.
    # Return x_adv, diagnostic success, queries, first_success_q, linf, and l2.
    raise NotImplementedError("nes_pgd_attack")''', r'''    x0 = x0.reshape(-1); x = x0.clone()
    best, stall, first_success_q = -float("inf"), 0, None
    score_fn = lambda X: torch.log(query_api.probs(X)[:, y_adv].clamp_min(1e-300))   # F = log P(y_adv), counted, guarded
    if tracker is not None: tracker.log(x, eps)
    while query_api.can_fit(n + 1):                                  # n for the estimate + 1 for the candidate check
        g = nes_grad(score_fn, x, sigma, n)
        x = proj_linf(x + lr * torch.sign(g), x0, eps)               # sign-PGD step (ascent on log P)
        pr = query_api.probs(x.unsqueeze(0))[0]                      # the ONE counted check, reused below
        if tracker is not None: tracker.log(x, eps)
        if int(pr.argmax()) == y_adv:                                # observed success -> stop
            first_success_q = bb.queries
            break
        metric = float(torch.log(pr[y_adv].clamp_min(1e-300)))
        if metric > best: best, stall = metric, 0                    # progress on the plateau metric
        else:
            stall += 1
            if stall >= patience:                                    # plateau -> anneal the step size
                if lr > min_lr: lr = max(lr / lr_decay, min_lr)
                stall = 0
    d = x - x0
    success = bool(bb.peek(x.unsqueeze(0))[0].argmax() == y_adv)     # final diagnostic only, never used to steer
    return dict(x_adv=x, success=success, queries=bb.queries, first_success_q=first_success_q,
                linf=float(d.abs().max()), l2=float(d.norm()))''')


# nes_grad
nes_cell = [c for c in nb.cells if c.source.startswith("def nes_grad(score_fn")][0]
nes_cell.source = nes_cell.source.replace('''    # YOUR CODE HERE
    raise NotImplementedError''', r'''    half = torch.randn(n // 2, x.numel(), dtype=x.dtype)
    D = torch.cat([half, -half])                                  # antithetic: second half is the mirror image
    S = score_fn(x.unsqueeze(0) + sigma * D)                      # ONE call, n rows, probes NOT clipped
    return (S.unsqueeze(1) * D).sum(0) / (sigma * n)''')

c = nb.cells[by_id["6c0f5214"]]
c.source = c.source.replace('show_progress(tr_nes, "NES + sign-PGD, ε=0.3 (query-limited)")', 'set_fig("p2_nes_progress"); show_progress(tr_nes, "NES + sign-PGD, ε=0.3 (query-limited)")')
c.source += '''
METRICS["p2_single_nes"] = {k: v for k, v in res_nes.items() if k != "x_adv"}
METRICS["p2_single_zoo_vs_nes"] = {"zoo_first_success_q": res_zoo["first_success_q"], "nes_first_success_q": res_nes["first_success_q"]}
'''

insert_after("46c69bf5", new_code(r'''
# ---- own check for Task 2.1: linear score F(x)=a.x -> one call, offset cancels, cosine ~ sqrt((n/2)/(n/2+d))
_d = 784; _a = torch.randn(_d); _x = torch.rand(_d); _ncalls = []
def _lin(X, off=0.0): _ncalls.append(X.shape); return X @ _a + off
torch.manual_seed(1); _g1 = nes_grad(lambda X: _lin(X, 0.0), _x, 1e-3, 500)
torch.manual_seed(1); _g2 = nes_grad(lambda X: _lin(X, -20.0), _x, 1e-3, 500)       # same noise, big constant offset
assert _ncalls[0] == (500, _d) and len(_ncalls) == 2
torch.testing.assert_close(_g1, _g2, atol=1e-6, rtol=1e-6)                           # antithetic pairs cancel F(x) exactly
_cs = [cosine(nes_grad(_lin, _x, 1e-3, 500), _a) for _ in range(30)]
print("linear score, n=500: mean cosine %.3f vs theory %.3f" % (np.mean(_cs), math.sqrt(250 / (250 + _d))))
assert abs(np.mean(_cs) - math.sqrt(250 / (250 + _d))) < 0.03
'''))

# Task 2.3 / 2.4 experiment cells
cell32 = [c for c in nb.cells if c.source.startswith("cases10 = pick_cases(10, seed=5)")][0]
cell32.source = r'''cases10 = pick_cases(10, seed=5)
set_fig("p2_cosine_vs_n_sigma")
REPS, D_DIM = 5, 784
logp_target = lambda t: (lambda X: torch.log(bb.probs(X)[:, t].clamp_min(1e-300)))   # F = log P(target), real-valued probes
true_g = []
for (xc, yc, tc) in cases10:                                                           # white-box gradient, diagnostics only
    gt = true_grad(lambda pv, tc=tc: torch.log(pv[tc].clamp_min(1e-300)), xc); assert gt.norm() > 0; true_g.append(gt)
F_clean = [float(torch.log(bb.peek(xc)[0, tc].clamp_min(1e-300))) for (xc, yc, tc) in cases10]
print("clean-image F = log P(target):", np.round(F_clean, 1))

def cos_stats(estimator, n, sigma, seed):
    torch.manual_seed(seed); cs = []
    for (xc, yc, tc), gt in zip(cases10, true_g):
        for _ in range(REPS): cs.append(cosine(gt, estimator(logp_target(tc), xc, sigma, n)))
    return float(np.mean(cs)), float(np.std(cs))

ns = [10, 50, 250, 1000]; sigmas = [1e-4, 1e-3, 1e-2, 1e-1, 3e-1]
cos_n = [cos_stats(nes_grad, n, 1e-3, 1000 + n) for n in ns]
cos_s = [cos_stats(nes_grad, 250, s, 2000 + i) for i, s in enumerate(sigmas)]
theory = lambda n: math.sqrt((n / 2) / (n / 2 + D_DIM))
for n, (mu_, sd_) in zip(ns, cos_n): print(f"n={n:5d} (σ=1e-3): cosine = {mu_:.3f} ± {sd_:.3f}   theory {theory(n):.3f}")
for s, (mu_, sd_) in zip(sigmas, cos_s): print(f"σ={s:7.4f} (n=250): cosine = {mu_:.3f} ± {sd_:.3f}")
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ax[0].errorbar(ns, [a for a, b in cos_n], [b for a, b in cos_n], marker="o", capsize=3, label="NES (antithetic), measured")
ng = np.logspace(1, 3.1, 100); ax[0].plot(ng, [theory(n) for n in ng], "k--", label=r"theory $\sqrt{(n/2)/(n/2+d)}$, d=784")
ax[0].set_xscale("log"); ax[0].set_xlabel("n (samples = queries per estimate)"); ax[0].set_ylabel("cosine with true ∇log P"); ax[0].set_title("σ=1e-3"); ax[0].legend()
ax[1].errorbar(sigmas, [a for a, b in cos_s], [b for a, b in cos_s], marker="o", capsize=3, color="C1")
ax[1].set_xscale("log"); ax[1].set_xlabel("σ"); ax[1].set_title("n=250"); plt.tight_layout(); plt.show()
METRICS["p2_cosine"] = {"reps": REPS, "n_cases": len(cases10), "F_clean": F_clean,
    "vs_n": {str(n): {"mean": a, "std": b, "theory": theory(n)} for n, (a, b) in zip(ns, cos_n)},
    "vs_sigma_n250": {str(s): {"mean": a, "std": b} for s, (a, b) in zip(sigmas, cos_s)}}
'''

nes_g_cell = [c for c in nb.cells if c.source.startswith("def nes_grad_plain")][0]
nes_g_cell.source = nes_g_cell.source.replace('''    # YOUR CODE HERE
    raise NotImplementedError

def nes_grad_baseline''', r'''    D = torch.randn(n, x.numel(), dtype=x.dtype)
    S = score_fn(x.unsqueeze(0) + sigma * D)                      # ONE call, n rows, not clipped
    return (S.unsqueeze(1) * D).sum(0) / (sigma * n)

def nes_grad_baseline''').replace('''    # YOUR CODE HERE
    raise NotImplementedError''', r'''    D = torch.randn(n, x.numel(), dtype=x.dtype)
    X = torch.cat([x.unsqueeze(0), x.unsqueeze(0) + sigma * D])   # row 0 = x itself (the baseline F(x)), rows 1..n = probes
    S = score_fn(X)                                               # ONE call, n+1 rows
    return ((S[1:] - S[0]).unsqueeze(1) * D).sum(0) / (sigma * n)''')

cell36 = [c for c in nb.cells if c.source.startswith("# YOUR CODE HERE\nraise NotImplementedError")][0]
cell36.source = r'''set_fig("p2_estimator_comparison")
budgets = [10, 50, 250, 1000]                      # total queries per gradient estimate (x-axis)
est_cos = {"plain (i.i.d.)": [], "antithetic": [], "baseline (i.i.d., F(x) subtracted)": []}
for Q in budgets:
    est_cos["plain (i.i.d.)"].append(cos_stats(nes_grad_plain, Q, 1e-3, 3000 + Q))
    est_cos["antithetic"].append(cos_stats(nes_grad, Q, 1e-3, 4000 + Q))
    est_cos["baseline (i.i.d., F(x) subtracted)"].append(cos_stats(nes_grad_baseline, Q - 1, 1e-3, 5000 + Q))   # n+1 = Q queries
print(f"{'estimator':38s}" + "".join(f"  Q={Q:<5d}" for Q in budgets))
for k, v in est_cos.items(): print(f"{k:38s}" + "".join(f"  {a:6.3f} " for a, b in v))
plt.figure(figsize=(7, 4.2))
for k, v in est_cos.items(): plt.errorbar(budgets, [a for a, b in v], [b for a, b in v], marker="o", capsize=3, label=k)
plt.xscale("log"); plt.xlabel("queries per gradient estimate (same budget for all)"); plt.ylabel("cosine with true ∇log P"); plt.title("σ=1e-3, clean images, 10 cases × 5 reps"); plt.legend(); plt.show()
Fm = float(np.mean(F_clean)); print(f"mean clean F = {Fm:.1f}; offset-term variance per coordinate and sample F²/σ² = {Fm**2/1e-6:.3g}; at F=-20: {400/1e-6:.3g}")
# calls / rows check for the two new estimators
_c = []; nes_grad_plain(lambda X: (_c.append(X.shape), X.sum(1))[1], torch.zeros(784), 1e-3, 20); nes_grad_baseline(lambda X: (_c.append(X.shape), X.sum(1))[1], torch.zeros(784), 1e-3, 20)
assert _c == [(20, 784), (21, 784)], _c
METRICS["p2_estimators"] = {"budgets": budgets, "sigma": 1e-3, "mean_F_clean": Fm,
    "cosine": {k: [{"mean": a, "std": b} for a, b in v] for k, v in est_cos.items()}, "offset_var_per_coord": Fm ** 2 / 1e-6}
'''

# normalize_estimate + v2
rep("186d9bf0", '''    # YOUR CODE HERE
    # Return a finite normalized estimate; return zeros when g is all zero.
    raise NotImplementedError''', r'''    return g / g.abs().mean().clamp_min(floor)                       # zero estimate -> 0/floor = 0''')
rep("186d9bf0", '''    # YOUR CODE HERE
    # Implement targeted/untargeted score construction, momentum, projection, and annealing.
    # Use normalize_estimate and guarded probabilities; reserve n + 1 queries per iteration.
    # Implement counted success/early stopping and first_success_q yourself.
    # Use uncounted bb.peek only for the final diagnostic success, with the correct mode.
    # Return the same result fields as nes_pgd_attack, including valid no-iteration output.
    raise NotImplementedError("nes_pgd_attack_v2")''', r'''    x0 = x0.reshape(-1); x = x0.clone()
    sgn = 1.0 if targeted else -1.0                                   # we always ASCEND  sgn * log P(y)
    mom = torch.zeros_like(x)
    best, stall, first_success_q = -float("inf"), 0, None
    score_fn = lambda X: sgn * torch.log(query_api.probs(X)[:, y].clamp_min(1e-300))
    is_success = lambda probs: (int(probs.argmax()) == y) if targeted else (int(probs.argmax()) != y)
    if tracker is not None: tracker.log(x, eps)
    while query_api.can_fit(n + 1):
        g = nes_grad(score_fn, x, sigma, n)
        mom = momentum * mom + normalize_estimate(g)
        x = proj_linf(x + lr * torch.sign(mom), x0, eps)             # sign(0) = 0: zero momentum and zero gradient -> no move
        pr = query_api.probs(x.unsqueeze(0))[0]
        if tracker is not None: tracker.log(x, eps)
        if is_success(pr):
            first_success_q = bb.queries
            break
        metric = sgn * float(torch.log(pr[y].clamp_min(1e-300)))     # increasing signed metric
        if metric > best: best, stall = metric, 0
        else:
            stall += 1
            if stall >= patience:
                if lr > min_lr: lr = max(lr / lr_decay, min_lr)
                stall = 0
    d = x - x0
    success = bool(is_success(bb.peek(x.unsqueeze(0))[0]))
    return dict(x_adv=x, success=success, queries=bb.queries, first_success_q=first_success_q,
                linf=float(d.abs().max()), l2=float(d.norm()))''')

insert_after("186d9bf0", new_code(r'''
# ---- own checks for Tasks 2.2 / 2.5: budget accounting and "momentum 0 == plain sign-PGD"
_xq, _yq, _tq = pick_cases(1, seed=7)[0]
for _L in (0, 50, 101, 250, 1000):
    torch.manual_seed(0); _r = nes_pgd_attack(bb, _xq, _tq, 0.3, _L, n=100)
    assert _r["queries"] <= _L and (_r["queries"] % 101 == 0 or _r["first_success_q"] is not None), (_L, _r["queries"])
    if _L < 101: assert _r["queries"] == 0 and torch.equal(_r["x_adv"], _xq) and _r["first_success_q"] is None
torch.manual_seed(5); _r1 = nes_pgd_attack(bb, _xq, _tq, 0.3, 1500)
torch.manual_seed(5); _r2 = nes_pgd_attack_v2(bb, _xq, _tq, 0.3, 1500, targeted=True, momentum=0.0)
assert torch.equal(_r1["x_adv"], _r2["x_adv"]) and _r1["queries"] == _r2["queries"]
torch.manual_seed(5); _r3 = nes_pgd_attack_v2(bb, _xq, _yq, 0.3, 1500, targeted=False, momentum=0.5)
assert _r3["queries"] <= 1500 and _r3["linf"] <= 0.3 + 1e-12
print("NES budget / momentum-0 / untargeted checks OK")
'''))

rep("f8776f1a", STUB, r'''    import itertools
    names = list(grid)
    rows = []
    for vals in itertools.product(*(grid[k] for k in names)):         # full Cartesian product
        cfg = dict(zip(names, vals)); ok, qs = 0, []
        for ci, case in enumerate(cases):
            torch.manual_seed(seed + ci); np.random.seed(seed + ci)    # same randomness for every configuration
            r = run_fn(case, **cfg)
            if r["success"]:
                ok += 1; qs.append(r["first_success_q"] if r["first_success_q"] is not None else r["queries"])
        rows.append(dict(cfg=cfg, success_rate=ok / len(cases), median_q=float(np.median(qs)) if qs else float("inf")))
    rows.sort(key=lambda r: (-r["success_rate"], r["median_q"]))
    return rows''')
c = nb.cells[by_id["c9485802"]]
c.source += '''
METRICS["p2_grid_search"] = {"rows": [{"cfg": r["cfg"], "success_rate": r["success_rate"], "median_q": r["median_q"]} for r in rows],
    "best_cfg": best_cfg, "untargeted_best_cfg": {"success_rate": ur["success_rate"], "median_q": ur["median_q"]}}
# (added) targeted rows above use first_success_q; the same 6 cases, seeds 0..5, are used by every config
'''
insert_after("f8776f1a", new_code(r'''
# ---- own check for Task 2.6 with a fake run_fn: order, seeds, Cartesian product
_seen = []
def _fake(case, a, b):
    _seen.append((a, b, int(torch.randint(1000, (1,))))); return {"success": (a + case) > 1, "first_success_q": 100 * b + case, "queries": 1}
_rows = grid_search(_fake, {"a": [0, 1], "b": [1, 2]}, [0, 1, 2], seed=7)
assert len(_rows) == 4 and len(_seen) == 12
assert _rows[0]["cfg"] == {"a": 1, "b": 1} and _rows[0]["success_rate"] == 2 / 3 and _rows[-1]["success_rate"] == 1 / 3
for ci in range(3): assert len({s[2] for s in _seen[ci::3]}) == 1          # every config sees the same random draw for case ci
print("grid_search OK ->", [(r["cfg"], round(r["success_rate"], 2), r["median_q"]) for r in _rows])
'''))

# ---------------------------------------------------------------- Part 3
rep("1b60224b", '''    # YOUR CODE HERE
    raise NotImplementedError''', r'''    return torch.where(labels == y, probs, torch.zeros_like(probs)).sum(dim=1)   # labels are distinct, so at most one hit''')
insert_after("1b60224b", new_code(r'''
_lab = torch.tensor([[3, 1], [5, 3], [9, 8]]); _pb = torch.tensor([[0.6, 0.3], [0.5, 0.4], [0.9, 0.05]])
assert partial_score(_lab, _pb, 3).tolist() == [0.6, 0.4, 0.0] and partial_score(_lab, _pb, 7).tolist() == [0, 0, 0]
print("partial_score OK")
'''))

rep("d00d07bf", '''    # YOUR CODE HERE
    # Project/validate x_start; initialize eps, delta, learning-rate state, and first success.
    # Implement climb, accepted-state commits, backtracking shrink, and learning-rate changes.
    # Use budgeted_score, in_topk, and query_api.labels for all counted calls.
    # Catch QueryBudgetExceeded and retain the last accepted x/eps and all consumed queries.
    # Skip shrink at eps_adv; require top-1 target success, not just top-k membership.
    # Implement tracker calls and first_success_q from counted top-1 responses.
    # Return Task 2.2's fields plus eps; final diagnostic success also requires eps<=eps_adv.
    raise NotImplementedError("nes_eps_decay_attack")''', r'''    x_orig = x_orig.reshape(-1)
    eps, delta, lr_cap = float(eps_init), delta0, lr                   # lr_cap = initial step size
    x = proj_linf(x_start.reshape(-1), x_orig, eps)                    # start inside the initial ball
    first_success_q, done = None, False

    def top1_observed():
        """Did the last committed (x, eps) show the target as top-1 at eps <= eps_adv?  k=1 -> the top-k check already was a top-1 check."""
        if k == 1: return True
        return bool(query_api.labels(x.unsqueeze(0), 1)[0, 0] == y_adv)   # extra counted top-1 query (own guard)

    try:
        if not in_topk(x): done = True                                 # target not visible: nothing to climb with
        elif eps <= eps_adv and top1_observed():
            first_success_q, done = bb.queries, True                   # already a final-radius success
        if tracker is not None: tracker.log(x, eps)
        while not done and query_api.can_fit(n * cost + 1):
            # ---- climb: NES step on the visible score, accept only if y_adv stays in the top-k
            g = nes_grad(budgeted_score, x, sigma, n)
            x_new = proj_linf(x + lr * torch.sign(g), x_orig, eps)
            changed = False
            if in_topk(x_new):
                x, changed = x_new, True; lr = min(lr * 1.1, lr_cap)
            else:
                lr = max(lr / 2, 1e-3)
            if changed and eps <= eps_adv and top1_observed():
                first_success_q, done = bb.queries, True
            # ---- shrink the ball with backtracking (skipped at the final radius)
            if not done and eps > eps_adv:
                for _ in range(max_bt):
                    e_try = max(eps - delta, eps_adv)
                    cand = proj_linf(x, x_orig, e_try)
                    if in_topk(cand):                                  # commit (x, eps) together
                        x, eps = cand, e_try; delta = min(delta * 1.5, delta0)
                        if eps <= eps_adv and top1_observed(): first_success_q, done = bb.queries, True
                        break
                    delta /= 2
            if tracker is not None: tracker.log(x, eps)
    except QueryBudgetExceeded:
        pass                                                           # keep last accepted (x, eps) and consumed queries
    d = x - x_orig
    success = bool(eps <= eps_adv and bb.peek(x.unsqueeze(0))[0].argmax() == y_adv)   # final diagnostic only
    return dict(x_adv=x, success=success, queries=bb.queries, first_success_q=first_success_q,
                linf=float(d.abs().max()), l2=float(d.norm()), eps=float(eps))''')
c = nb.cells[by_id["d00d07bf"]]
c.source = c.source.replace('show_progress(tr_pi,', 'set_fig("p3_partial_progress"); show_progress(tr_pi,')
c.source += '''
METRICS["p3_partial_k1"] = {k: v for k, v in res_pi.items() if k != "x_adv"}
'''
insert_after("d00d07bf", new_code(r'''
# ---- own check for Task 3.2: never exceed L, eps non-increasing, result schema (small budgets, partial score)
_xs = sample_of_class(_tq)
for _L in (1, 2, 30, 51, 52, 53, 160, 600):
    torch.manual_seed(1); _r = nes_eps_decay_attack(bb, _xq, _xs, _tq, make_partial_score(bb, _tq, 1), 1, 0.3, _L, n=50)
    assert _r["queries"] <= _L and 0.3 <= _r["eps"] <= 1.0 and set(_r) >= {"x_adv", "success", "queries", "first_success_q", "linf", "l2", "eps"}, (_L, _r["queries"])
    assert _r["linf"] <= _r["eps"] + 1e-9
print("nes_eps_decay_attack budget guard OK")
'''))

# ---------------------------------------------------------------- Part 4
rep("3b171023", '''    # YOUR CODE HERE
    raise NotImplementedError

def make_label_score''', r'''    hit = labels == y                                                       # [B,k]
    rank = hit.double().argmax(dim=1)                                       # first (only) hit position, 0-indexed
    return torch.where(hit.any(dim=1), (k - rank).double(), torch.zeros(len(labels), dtype=torch.float64))

def make_label_score''')
rep("3b171023", '''        # YOUR CODE HERE
        # Query labels for un-clipped X + mu * u probes; return the mean rank score.
        raise NotImplementedError''', r'''        B = X.shape[0]
        U = torch.rand(B, m, X.shape[1], dtype=X.dtype) * 2 - 1              # u ~ U[-1,1]^p
        probes = (X.unsqueeze(1) + mu * U).reshape(B * m, -1)                 # NOT clipped (see the notebook convention)
        R = rank_score(bb.labels(probes, k), y, k)                            # ONE call, B*m queries
        return R.reshape(B, m).mean(dim=1)''')
insert_after("3b171023", new_code(r'''
_lab = torch.tensor([[3, 5, 1], [5, 3, 1], [9, 8, 7]])
assert rank_score(_lab, 5, 3).tolist() == [2, 3, 0] and rank_score(_lab, 1, 3).tolist() == [1, 1, 0] and rank_score(_lab[:, :1], 5, 1).tolist() == [0, 1, 0]
_bq = bb.queries; _s = make_label_score(bb, _tq, 3, 0.05, 8)(torch.stack([_xq, _xs])); assert _s.shape == (2,) and bb.queries - _bq == 16
print("rank_score / make_label_score OK (B*m queries:", bb.queries - _bq, ")")
'''))
c = nb.cells[by_id["2fadf342"]]
c.source = c.source.replace('show_progress(tr_lo,', 'set_fig("p4_label_only_progress"); show_progress(tr_lo,')
c.source += '''
METRICS["p4_label_only_k3"] = {k: v for k, v in res_lo.items() if k != "x_adv"}
'''
# k=1 re-run for Q9(b): new cell after the runner
insert_after("2fadf342", new_code(r'''
# (added for Q9b) the same attack with k=1: the rank score collapses to the 0/1 indicator "is the target the top-1 label?"
tr_lo1 = Tracker(bb, x0, y_true, y_adv); torch.manual_seed(0); t0 = time.time()
res_lo1 = nes_eps_decay_attack(bb, x0, x_start, y_adv, make_label_score(bb, y_adv, 1, mu=0.05, m=8), k=1, eps_adv=0.3,
                               L=400000, n=20, sigma=0.05, lr=0.02, delta0=0.02, tracker=tr_lo1)
print("k=1:", {k: v for k, v in res_lo1.items() if k != "x_adv"}, "| %.0fs" % (time.time() - t0))
set_fig("p4_label_only_k1_progress"); show_progress(tr_lo1, "Label-only with k=1 (indicator score)")
METRICS["p4_label_only_k1"] = {k: v for k, v in res_lo1.items() if k != "x_adv"}
METRICS["p4_ratio_label_over_partial_first_q"] = (None if (res_lo["first_success_q"] is None or res_pi["first_success_q"] is None)
                                                 else res_lo["first_success_q"] / res_pi["first_success_q"])
print("label-only(k=3) / partial(k=1) first-success queries:", METRICS["p4_ratio_label_over_partial_first_q"])
'''))

# ---------------------------------------------------------------- Part 5
rep("deb3c29c", '''    # YOUR CODE HERE
    # Seed reproducibly, create a substitute, and initialize the data/label cache.
    # Implement label caching, training, and Jacobian-based augmentation for each round.
    # Query only seed/new rows; keep duplicates as new rows; do not augment after the last round.
    # Return the trained substitute. The model builder and fit_substitute are provided helpers.
    raise NotImplementedError("jbda_substitute")''', r'''    torch.manual_seed(seed); np.random.seed(seed)
    sub = make_substitute()
    X = X_seed.reshape(-1, 784).clone()
    y = bb.labels(X, 1)[:, 0]                                         # seed labels, queried ONCE and cached
    for r in range(rounds):
        fit_substitute(sub, X, y, epochs=epochs)                      # train on the whole cached dataset
        if r == rounds - 1: break                                     # no augmentation after the last round
        Xg = X.clone().requires_grad_(True)
        score = sub(Xg).gather(1, y.unsqueeze(1)).sum()               # [sub(x)]_{y(x)} with the victim's cached label
        grad = torch.autograd.grad(score, Xg)[0]
        X_new = (X + lam * grad.sign()).clamp(0, 1)                   # Jacobian-based augmentation (duplicates are kept)
        y_new = bb.labels(X_new, 1)[:, 0]                             # label ONLY the new rows
        X, y = torch.cat([X, X_new]), torch.cat([y, y_new])
    return sub''')
c = nb.cells[by_id["735136bf"]]
c.source += '''
assert q_sub == 100 + 100 + 200, q_sub                       # seeds + new rows of rounds 1 and 2
METRICS["p5_substitute"] = {"label_queries": q_sub, "agreement_with_victim": fid}
'''
rep("8ea73910", '''    # YOUR CODE HERE
    raise NotImplementedError

def transfer_eval''', r'''    x0 = x0.reshape(-1, 784); x = x0.clone()
    tt = torch.as_tensor(t, dtype=torch.long).expand(len(x0)) if not torch.is_tensor(t) or t.dim() == 0 else t
    for _ in range(steps):
        x.requires_grad_(True)
        loss = F.cross_entropy(net(x.reshape(-1, 1, 28, 28)), tt, reduction="sum")   # minimise CE to the target
        g, = torch.autograd.grad(loss, x)
        x = proj_linf(x.detach() - alpha * g.sign(), x0, eps)
    return x.detach()

def transfer_eval''')
rep("8ea73910", '''    # YOUR CODE HERE
    # Use the supplied bb.labels only; one victim label query per crafted image.
    raise NotImplementedError''', r'''    X0 = torch.stack([c[0] for c in cases]); ytrue = torch.tensor([c[1] for c in cases]); tgt = torch.tensor([c[2] for c in cases])
    Xa = pgd_targeted(sub, X0, tgt, eps, steps, alpha)                 # white-box on the substitute: no victim query
    with torch.no_grad(): wb = (sub(Xa).argmax(1) == tgt).double().mean().item()
    lab = bb.labels(Xa, 1)[:, 0]                                       # ONE victim label query per crafted image
    return dict(white_box_on_sub=wb, targeted_transfer=(lab == tgt).double().mean().item(),
                untargeted_transfer=(lab != ytrue).double().mean().item())''')
c = nb.cells[by_id["d5abbee9"]]
c.source = 'set_fig("p5_transfer_sweep")\n' + c.source
c.source += '''
assert all(r["queries_to_attack"] == len(cases_tr) for r in rows)
METRICS["p5_transfer"] = {"cases": len(cases_tr), "eps": epss, "rows": rows}
'''

# ---------------------------------------------------------------- Part 6
rep("e55f9a80", '''        # YOUR CODE HERE
        raise NotImplementedError

class NoisyBB''', r'''        return torch.round(super().probs(x), decimals=self.decimals)       # no renormalisation, ties possible

class NoisyBB''')
rep("e55f9a80", '''        # YOUR CODE HERE
        raise NotImplementedError

class StatefulDetectorBB''', r'''        p = super().probs(x)
        p = (p + self.std * torch.randn_like(p)).clamp_min(1e-12)           # fresh noise on every query
        return p / p.sum(dim=1, keepdim=True)

class StatefulDetectorBB''')
rep("e55f9a80", '''        # YOUR CODE HERE
        # Implement distances/self-mask, flagged count, history update, and ban handling.
        # If accepted, answer via super().probs(x) so every answered image is counted.
        raise NotImplementedError''', r'''        nearest = torch.full((x.shape[0],), float("inf"), dtype=x.dtype)
        if len(self.hist) > 0:                                              # distance to the stored history
            nearest = torch.minimum(nearest, torch.cdist(x, self.hist.to(x.dtype)).min(dim=1).values)
        if x.shape[0] > 1:                                                  # distance to the other rows of this batch
            Dm = torch.cdist(x, x); Dm.fill_diagonal_(float("inf"))         # mask only the row itself (duplicates still count)
            nearest = torch.minimum(nearest, Dm.min(dim=1).values)
        self.flagged += int((nearest < self.tau).sum())
        self.hist = torch.cat([self.hist.to(x.dtype), x.detach()])[-self.max_hist:]   # even a blocked batch stays in the history
        if self.flagged > self.ban_after: raise QueryBlocked               # before the model sees anything
        return super().probs(x)''')
insert_after("e55f9a80", new_code(r'''
# ---- own checks for Tasks 6.1 / 6.2
_xx = torch.stack([_xq, _xs])
_r1 = RoundedBB(model, 1).probs(_xx); assert torch.allclose(_r1 * 10, torch.round(_r1 * 10)) and RoundedBB(model, 1).queries == 0
_nb = NoisyBB(model, 0.1); _pn = _nb.probs(_xx); assert torch.allclose(_pn.sum(1), torch.ones(2)) and _pn.min() >= 0 and _nb.queries == 2
_sd = StatefulDetectorBB(model, tau=0.5, ban_after=5, max_hist=10)
_sd.probs(torch.stack([_xq, _xq]))                                          # duplicates inside ONE batch: both rows flagged
assert _sd.flagged == 2 and _sd.queries == 2 and len(_sd.hist) == 2
_sd.probs(_xs.unsqueeze(0)); assert _sd.flagged == 2                       # a far-away image is not flagged
_sd.probs(_xs.unsqueeze(0)); assert _sd.flagged == 3                       # resubmitting it is flagged (history match)
_sd.ban_after = 3; _q = _sd.queries
try: _sd.probs(_xs.unsqueeze(0)); raise AssertionError("should have been blocked")
except QueryBlocked: pass
assert _sd.queries == _q and len(_sd.hist) == 5                            # blocked batch: not answered, but kept in history
_sd.reset(); assert _sd.queries == 0 and _sd.flagged == 0 and len(_sd.hist) == 0
print("RoundedBB / NoisyBB / StatefulDetectorBB checks OK")
'''))
# the above check is replaced below with an exact version (kept tiny)

# ---- run_defended
rep("56a831b6", '''    # YOUR CODE HERE
    # Blocked cases are failures; median uses r['queries'] on final diagnostic successes.
    # Return NaN if there are no such successes; never take a median over None.
    raise NotImplementedError''', r'''    ok, qs, blocked = 0, [], 0
    for i, (xc, yc, tc) in enumerate(cases):
        torch.manual_seed(1000 + i)
        box = make_bb()                                                    # fresh defended API per case
        try:
            r = nes_pgd_attack(box, xc, tc, 0.3, 20000, **nes_kw)
        except QueryBlocked:
            blocked += 1; continue                                         # blocked case = failure
        if r["success"]:                                                   # final diagnostic success on the underlying model
            ok += 1; qs.append(r["queries"])                               # total answered queries, not first_success_q
    return ok / len(cases), (float(np.median(qs)) if qs else float("nan")), blocked''')
c = nb.cells[by_id["56a831b6"]]
c.source = c.source.replace('print(f"{\'defence\':20s}', 'def_rows = {}\nprint(f"{\'defence\':20s}')
c.source = c.source.replace('s, mq, bl = run_defended(mk, cases_def); print(', 's, mq, bl = run_defended(mk, cases_def); def_rows[name] = dict(success=s, median_q=mq, blocked=bl); print(')
c.source += '''
METRICS["p6_defences"] = {"cases": len(cases_def), "benign_flagged": sd.flagged, "rows": def_rows}
'''

rep("be72fd45", '''    # YOUR CODE HERE
    # Propose a starting sigma using Task 6.4 and tune on validation experiments.
    # Return the positive sigma to use in the supplied test-case runner.
    raise NotImplementedError("choose_adaptive_sigma")''', r'''    # Distance between two independent probes is sigma*sqrt(2p) (=tau at sigma = tau/sqrt(2p) ~ 0.0126), BUT the detector also
    # sees the iterate itself (probe-to-centre distance is only sigma*sqrt(p)), and the minimum over ~100 probes sits
    # below the typical value.  So we need sigma*sqrt(p) > tau with a safety factor.  1.5 is an ANALYTIC safety factor, not a
    # tuned guarantee: in the validation sweep above (only 3 validation cases) no sigma avoided blocking everywhere --
    # sigma = 0.0268 still got 2 of 3 validation cases blocked (success 0.333), and so did 0.04 and 0.08.  It is simply the
    # smallest sigma of the sweep at which at least one validation case succeeded (larger sigma only degrades the gradient).
    return round(1.5 * tau / math.sqrt(p), 4)''')
c = nb.cells[by_id["be72fd45"]]
c.source = c.source.replace('print(f"adaptive NES', 'METRICS["p6_adaptive"] = dict(sigma=SIGMA_ADAPT, success=s, median_q=mq, blocked=bl, cases=len(cases_def))\nprint(f"adaptive NES')

# validation sweep cell before choose_adaptive_sigma
idx_adapt = by_id["be72fd45"]
sweep = new_code(r'''
# ---- (added) validation sweep for the adaptive sigma: different cases than the final test (`cases_def`, seed 61)
cases_val = pick_cases(3, seed=62)
print(f"analytic starting point tau/sqrt(2p) = {0.5 / math.sqrt(2 * 784):.4f}; probe-to-centre distance sigma*sqrt(p) must also exceed tau -> sigma > {0.5 / math.sqrt(784):.4f}")
sweep_rows = []
print(f"{'sigma':>8s} {'success':>8s} {'median q':>9s} {'blocked':>8s}")
for sg in [1e-3, 0.0126, 0.0179, 0.0268, 0.04, 0.08]:
    s_, mq_, bl_ = run_defended(lambda: StatefulDetectorBB(model), cases_val, sigma=sg)
    sweep_rows.append(dict(sigma=sg, success=s_, median_q=mq_, blocked=bl_)); print(f"{sg:8.4f} {s_:8.3f} {mq_:9,.0f} {bl_:8d}")
METRICS["p6_sigma_sweep_validation"] = sweep_rows
''')
inserts.append(("a24f1f88" if "a24f1f88" in by_id else "a24f1f88", [sweep]))

# ---------------------------------------------------------------- Part 7
rep("93fabccd", '''    # YOUR CODE HERE
    raise NotImplementedError''', r'''    qs = np.array([q for q in first_success_qs if q is not None], dtype=float)
    n = max(len(first_success_qs), 1)
    return np.array([(qs <= g).sum() / n for g in np.asarray(grid)])''')
insert_after("93fabccd", new_code(r'''
_g = np.array([5, 10, 100]); _sc = success_curve([4, None, 10, 50], _g)
assert _sc.tolist() == [0.25, 0.5, 0.75] and success_curve([None, None], _g).tolist() == [0, 0, 0]
print("success_curve OK")
'''))
c = nb.cells[by_id["f958b8ce"]]
c.source = c.source.replace('plt.xscale("log"); plt.xlabel("answered queries")', 'set_fig("p7_benchmark_success_curve"); plt.xscale("log"); plt.xlabel("answered queries")')
c.source = c.source.replace('''    print(f"{name:28s} {np.mean([r['success'] for r in rs]):13.2f}''', '''    BENCH_ROWS[name] = dict(final_success=float(np.mean([r['success'] for r in rs])), n_final_success=len(final_successes),
        median_first_obs_q=fnum(median_first_q), n_observed=len(qs), mean_l2_succ=fnum(mean_l2), mean_linf_succ=fnum(mean_linf),
        first_success_qs=[r["first_success_q"] for r in rs], total_queries=[r["queries"] for r in rs])
    print(f"{name:28s} {np.mean([r['success'] for r in rs]):13.3f}''')
c.source = c.source.replace('print(f"\\n{\'attack\':28s}', 'BENCH_ROWS = {}\nprint(f"\\n{\'attack\':28s}')
c.source += '''
METRICS["p7_benchmark"] = {"cases": len(bench_cases), "eps": EPS, "zoo_iters": ZOO_ITERS, "budgets": QUERY_BUDGETS, "k_label_only": BENCH_K_LO, "rows": BENCH_ROWS}
save_metrics()
'''

# final cell: save metrics again at the end (after answers if any)
nb.cells.append(new_code('save_metrics()\nprint("done:", sorted(os.listdir(ART)))'))

# ---- apply inserts (by id), later inserts after earlier ones in the same anchor keep order
for anchor, cells in inserts:
    i = [k for k, c in enumerate(nb.cells) if c.get("id") == anchor]
    assert i, anchor
    nb.cells[i[0] + 1:i[0] + 1] = cells

# ---- display precision: 3 decimals so that 0.075 / 0.125 / 0.975 are not shown as 0.07 / 0.12 / 0.97
def sub_src(cid, old, new):
    c = [x for x in nb.cells if x.get('id') == cid][0]; assert old in c.source, (cid, old); c.source = c.source.replace(old, new)
sub_src("d5abbee9", 'f"{k}={v:.2f}"', 'f"{k}={v:.3f}"')
sub_src("c9485802", "success={r['success_rate']:.2f}", "success={r['success_rate']:.3f}")
sub_src("c9485802", "success={ur['success_rate']:.2f}", "success={ur['success_rate']:.3f}")
sub_src("56a831b6", "{s:8.2f}", "{s:8.3f}")
sub_src("be72fd45", "success={s:.2f}", "success={s:.3f}")

# ---- written answers (source of truth: P03_answers.py)
from P03_answers import ANSWERS
n_ans = 0
for c in nb.cells:
    if c.cell_type == "markdown" and c.get("id") in ANSWERS:
        c.source = ANSWERS[c["id"]]; n_ans += 1
assert n_ans == len(ANSWERS), n_ans
c = [x for x in nb.cells if x.get("id") == "9b41602a"][0]
c.source += ("\n\n**Documented choices for this submission.** Defaults from Parts 1-4 unless noted. "
             "ZOO uses `c=5`, `attack_side=14`, `iters=ZOO_ITERS` (no kappa). NES uses the Part-2 defaults "
             "(n=100, sigma=1e-3, lr=0.03, patience=20); the Part-2 grid search selected `{momentum: 0.9, lr: 0.04}` for `nes_pgd_attack_v2`, "
             "but the benchmark cell calls the supplied `nes_pgd_attack` (no momentum). Partial / label-only use the supplied Part-3/4 hyper-parameters. "
             "The adaptive-defence sigma comes from `choose_adaptive_sigma` (= 1.5*tau/sqrt(p) = 0.0268), see the validation sweep and its caveat.")

# sweep goes BEFORE choose_adaptive_sigma's code cell: we inserted after markdown a24f1f88? make sure ids exist
for k, c in enumerate(nb.cells):
    if "id" not in c or not c["id"]: c["id"] = f"p03-added-{k}"
seen = set()
for c in nb.cells:
    if c["id"] in seen: c["id"] = c["id"] + "-x"
    seen.add(c["id"])
nbformat.write(nb, OUT)
print("wrote", OUT, "cells:", len(nb.cells))
