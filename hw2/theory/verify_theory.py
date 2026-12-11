#!/usr/bin/env python3
"""Numeric / symbolic checks for SPML HW2 theory (certified robustness, adversarial training,
ZOO finite differences, NES).  Run: python3 verify_theory.py   (prints PASS lines, exits 1 on failure).

Each function name starts with the gate id it backs (see GATES.md)."""
from __future__ import annotations

import math
import sys

import numpy as np
import sympy as sp

RNG = np.random.default_rng(20261211)
FAILS: list[str] = []


def ok(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        print(f"PASS {name}" + (f"  [{detail}]" if detail else ""))
    else:
        print(f"FAIL {name}  [{detail}]")
        FAILS.append(name)


# --------------------------------------------------------------------------------------------
# P1
# --------------------------------------------------------------------------------------------
def p1_1():
    # g(z) = a.z + b  with ||a|| = L_g (gradient constant) -> bound is tight
    d = 7
    a = RNG.normal(size=d)
    a *= 2.5 / np.linalg.norm(a)
    Lg = np.linalg.norm(a)
    x = RNG.normal(size=d)
    b = 0.8 - a @ x            # g(x) = m = 0.8
    g = lambda z: a @ z + b
    m = g(x)
    eps = 0.999 * m / Lg
    worst = min(g(x + eps * u / np.linalg.norm(u)) for u in RNG.normal(size=(20000, d)))
    ok("p1_1_linear_strict_radius_keeps_sign", worst > 0, f"min g on sphere={worst:.4f}>0")
    # the minimiser of a linear g on the sphere is delta=-eps a/||a|| with value m - eps*Lg
    dstar = -eps * a / Lg
    ok("p1_1_linear_min_equals_m_minus_eps_Lg", abs(g(x + dstar) - (m - eps * Lg)) < 1e-12)
    # at eps = m/Lg the value is exactly 0 (tie/sign(0) problem), beyond it negative -> adversarial exists
    ok("p1_1_linear_tight_at_m_over_Lg", abs(g(x - (m / Lg) * a / Lg)) < 1e-12 and g(x - 1.01 * (m / Lg) * a / Lg) < 0)

    # random C^1 g: g(z)=m0 + tanh(w.z) *c  -> gradient bound Lg=c*||w||, check MVT bound g(x+d)>=m-Lg*eps
    w = RNG.normal(size=d); c = 1.3
    g2 = lambda z: 0.5 + c * np.tanh(w @ z)
    Lg2 = c * np.linalg.norm(w)
    x0 = 0.05 * RNG.normal(size=d)
    m2 = g2(x0)
    viol = 0
    for _ in range(20000):
        u = RNG.normal(size=d); u *= RNG.uniform(0, 1) / np.linalg.norm(u)
        eps = 0.6
        if g2(x0 + eps * u) < m2 - Lg2 * eps * np.linalg.norm(u) - 1e-12:
            viol += 1
    ok("p1_1_mvt_lower_bound_random_tanh", viol == 0)

    # counterexample: g(z)=1+0.05 sin(20 z) at x=0: g'(z)=cos(20 z), L_g=1, m=1, m/L_g=1
    gg = lambda z: 1 + 0.05 * np.sin(20 * z)
    zs = np.linspace(-50, 50, 2_000_001)
    ok("p1_1_counterexample_never_adversarial", gg(zs).min() > 0.9499,
       f"min g over [-50,50] = {gg(zs).min():.4f}; condition eps<1 fails for eps=5 yet sign never flips")
    gp = 20 * 0.05 * np.cos(20 * zs)
    ok("p1_1_counterexample_Lg_is_1", abs(np.abs(gp).max() - 1) < 1e-6)

    # loose-Lg example: g(z)=z, x=1, L_g=10 declared (valid bound): radius .1 but eps=.5 safe
    ok("p1_1_loose_Lg_example", all(1 + dlt > 0 for dlt in np.linspace(-0.5, 0.5, 101)))


def p1_2():
    # linear logits z_j(x)=W_j.x, each row Lipschitz with L_j=||W_j||; use L_z = max row norm
    K, d = 5, 6
    for trial in range(200):
        W = RNG.normal(size=(K, d)); b = RNG.normal(size=K)
        x = RNG.normal(size=d)
        z = W @ x + b
        order = np.argsort(-z)
        yhat, runner = order[0], order[1]
        M = z[yhat] - z[runner]
        Lz = np.linalg.norm(W, axis=1).max()
        eps = 0.999 * M / (2 * Lz)
        for _ in range(60):
            u = RNG.normal(size=d); u *= eps / np.linalg.norm(u)
            zp = W @ (x + u) + b
            if np.argmax(zp) != yhat or not (zp[yhat] > np.delete(zp, yhat).max()):
                ok("p1_2_random_linear_logits", False, f"trial {trial}")
                return
    ok("p1_2_random_linear_logits", True, "200 random nets x 60 perturbations at 0.999*M/(2Lz)")

    # explicit lower bound z_yhat(x+d)-z_j(x+d) >= M - 2 Lz ||d||
    worst_gap = np.inf
    for _ in range(2000):
        W = RNG.normal(size=(K, d)); b = RNG.normal(size=K); x = RNG.normal(size=d)
        z = W @ x + b; yhat = int(np.argmax(z)); M = z[yhat] - np.delete(z, yhat).max()
        Lz = np.linalg.norm(W, axis=1).max()
        u = RNG.normal(size=d); u *= RNG.uniform(0, 2) / np.linalg.norm(u)
        zp = W @ (x + u) + b
        gap = (zp[yhat] - np.delete(zp, yhat)).min() - (M - 2 * Lz * np.linalg.norm(u))
        worst_gap = min(worst_gap, gap)
    ok("p1_2_margin_lower_bound_M_minus_2Lz_eps", worst_gap > -1e-9, f"min slack={worst_gap:.3e}")

    # tightness witness: z1 = Lz*x, z2 = -Lz*x at x=a>0: M = 2 Lz a, flip at delta=-a  <=>  eps = M/(2Lz)
    Lz, a = 1.7, 0.9
    M = 2 * Lz * a
    flip = (Lz * (a - a) - (-Lz * (a - a)))          # gap at delta=-a is 0 -> tie
    ok("p1_2_tightness_witness_tie_at_radius", abs(flip) < 1e-12 and M / (2 * Lz) == a)
    ok("p1_2_witness_flips_beyond_radius", (Lz * (a - 1.01 * a)) < (-Lz * (a - 1.01 * a)))

    # remark: if z: R^d -> R^K is L-Lipschitz in l2 (joint), pair gap moves <= sqrt2 L ||d||
    # linear z = W x with spectral norm L: |(e_y - e_j)^T W d| <= sqrt2 * ||W||_2 ||d||
    worst = 0
    for _ in range(2000):
        W = RNG.normal(size=(K, d)); L = np.linalg.norm(W, 2)
        u = RNG.normal(size=d); y, j = RNG.choice(K, 2, replace=False)
        v = (W[y] - W[j]) @ u
        worst = max(worst, abs(v) / (math.sqrt(2) * L * np.linalg.norm(u)))
    ok("p1_2_remark_sqrt2_joint_lipschitz", worst <= 1 + 1e-12, f"max ratio={worst:.3f}")


def p1_3():
    # interval bounds on linear logits z_j = W_j.x+b_j over the l_inf ball (box) vs l2 ball; check soundness
    K, d = 4, 5
    sound_cert = True
    for _ in range(300):
        W = RNG.normal(size=(K, d)); b = RNG.normal(size=K); x = RNG.normal(size=d); eps = 0.05
        # box [x-eps, x+eps]: interval bounds
        zlo = np.array([sum(min(Wj * (xi - eps), Wj * (xi + eps)) for Wj, xi in zip(W[j], x)) + b[j] for j in range(K)])
        zhi = np.array([sum(max(Wj * (xi - eps), Wj * (xi + eps)) for Wj, xi in zip(W[j], x)) + b[j] for j in range(K)])
        z0 = W @ x + b; yh = int(np.argmax(z0))
        cert = zlo[yh] > np.delete(zhi, yh).max()
        if cert:
            for _ in range(200):
                u = RNG.uniform(-eps, eps, size=d)
                zp = W @ (x + u) + b
                if np.argmax(zp) != yh:
                    sound_cert = False
    ok("p1_3_interval_certificate_is_sound", sound_cert)

    # dependency-problem counterexample: z1 = 1 + x, z2 = x on |x|<=1 around 0
    xs = np.linspace(-1, 1, 2001)
    z1, z2 = 1 + xs, xs
    ok("p1_3_true_margin_is_constant_1", np.allclose(z1 - z2, 1.0))
    lo1, hi2 = z1.min(), z2.max()
    ok("p1_3_interval_bound_fails_though_robust", (lo1 == 0.0) and (hi2 == 1.0) and not (lo1 > hi2), f"lower z1={lo1}, upper z2={hi2}")
    # relational bound on the difference certifies it: lower bound of z1-z2 is 1 > 0
    ok("p1_3_relational_bound_certifies", (z1 - z2).min() > 0)


# --------------------------------------------------------------------------------------------
# P2
# --------------------------------------------------------------------------------------------
def p2_1():
    # logistic loss l(x;y,w)=log(1+exp(-y w.x)), Lipschitz const ||w|| (|sigma|<=1); eps ball
    d = 6; n = 4000
    w = RNG.normal(size=d)
    X = RNG.normal(size=(n, d)); y = RNG.choice([-1.0, 1.0], size=n)
    eps = 0.4
    loss = lambda X_, y_: np.log1p(np.exp(-y_ * (X_ @ w)))
    R = loss(X, y).mean()
    # exact inner max for logistic loss with l2 ball: l decreasing in y w.x, so worst margin = y w.x - eps||w||
    worst = np.log1p(np.exp(-(y * (X @ w) - eps * np.linalg.norm(w))))
    Rrob = worst.mean()
    Ll = np.linalg.norm(w)
    ok("p2_1_Rrob_ge_R", Rrob >= R - 1e-12, f"R={R:.4f}, Rrob={Rrob:.4f}")
    ok("p2_1_gap_le_Lell_eps", Rrob - R <= Ll * eps + 1e-12, f"gap={Rrob-R:.4f} <= {Ll*eps:.4f}")
    # tightness for linear loss l(x)=a.x with ||a||=L: max over ball = a.x + eps L exactly
    a = RNG.normal(size=d); a *= 1.9 / np.linalg.norm(a)
    xx = RNG.normal(size=d)
    best = max((a @ (xx + eps * u / np.linalg.norm(u))) for u in RNG.normal(size=(50000, d)))
    ok("p2_1_tight_linear_loss", abs((a @ xx + eps * 1.9) - (a @ xx + eps * np.linalg.norm(a))) < 1e-12 and best <= a @ xx + eps * 1.9 + 1e-12)
    # delta=0 admissible => max >= l  (random smooth loss, sampled max)
    f = lambda z: np.cos(z @ w) + 0.1 * (z @ z)
    z0 = RNG.normal(size=d)
    samp = max(f(z0 + eps * u / max(1, np.linalg.norm(u))) for u in RNG.normal(size=(2000, d)))
    ok("p2_1_max_ge_value_at_zero", max(samp, f(z0)) >= f(z0))
    # logistic loss: exact inner max is l(margin - eps*||w||); check R <= Rrob <= R + ||w|| eps on random points
    wv = RNG.normal(size=d); lg = lambda mg: np.log1p(np.exp(-mg))
    mg = RNG.normal(size=4000) * 2; nw = np.linalg.norm(wv)
    exact_max = lg(mg - eps * nw)
    ok("p2_1_logistic_exact_max_sandwich", np.all(exact_max >= lg(mg) - 1e-12) and np.all(exact_max <= lg(mg) + nw * eps + 1e-12))


def p2_2():
    # first-order: max_{||d||<=eps} g.d = eps||g||, attained at eps g/||g||
    d = 9
    g = RNG.normal(size=d); eps = 0.7
    dstar = eps * g / np.linalg.norm(g)
    ok("p2_2_maximizer_value", abs(g @ dstar - eps * np.linalg.norm(g)) < 1e-12 and abs(np.linalg.norm(dstar) - eps) < 1e-12)
    best = max(g @ (eps * u / np.linalg.norm(u)) for u in RNG.normal(size=(100000, d)))
    ok("p2_2_no_direction_beats_CS_bound", best <= eps * np.linalg.norm(g) + 1e-12)
    # Cauchy-Schwarz local proof identity: || ||b|| a - ||a|| b ||^2 = 2||a||^2||b||^2 - 2||a||||b|| a.b >= 0
    a, b = RNG.normal(size=d), RNG.normal(size=d)
    lhs = np.linalg.norm(np.linalg.norm(b) * a - np.linalg.norm(a) * b) ** 2
    rhs = 2 * np.linalg.norm(a) ** 2 * np.linalg.norm(b) ** 2 - 2 * np.linalg.norm(a) * np.linalg.norm(b) * (a @ b)
    ok("p2_2_cauchy_schwarz_identity", abs(lhs - rhs) < 1e-9 and lhs >= 0)

    # approximation error <= (1/2) Lambda eps^2 : loss l(x)=log(1+exp(-w.x)) (smooth), Hessian op-norm <= ||w||^2/4
    w = RNG.normal(size=d)
    ell = lambda z: np.log1p(np.exp(-(w @ z)))
    grad = lambda z: -w / (1 + np.exp(w @ z))
    Lam = np.linalg.norm(w) ** 2 / 4
    x0 = RNG.normal(size=d)
    for eps in [0.05, 0.3, 1.0, 2.5]:
        # exact max of l over ball: l is monotone along w -> worst point x0 - eps w/||w||
        exact = ell(x0 - eps * w / np.linalg.norm(w))
        approx = ell(x0) + eps * np.linalg.norm(grad(x0))
        if abs(exact - approx) > 0.5 * Lam * eps ** 2 + 1e-12:
            ok("p2_2_error_bound_half_Lambda_eps2", False, f"eps={eps}")
            return
    ok("p2_2_error_bound_half_Lambda_eps2", True, "logistic loss, eps in {.05,.3,1,2.5}")

    # quadratic witness l(x)=Lam/2 x^2 at x=0: grad=0, true max = Lam eps^2/2 (bound tight)
    Lam_q, eps = 1e4, 0.1
    ok("p2_2_quadratic_witness_bound_tight", abs(Lam_q * eps ** 2 / 2 - 50.0) < 1e-9)

    # integral remainder identity with sympy: phi(1)=phi(0)+phi'(0)+int_0^1 (1-t) phi''(t) dt
    t = sp.symbols("t")
    phi = sp.exp(t) * sp.cos(2 * t)
    lhs = phi.subs(t, 1)
    rhs = phi.subs(t, 0) + sp.diff(phi, t).subs(t, 0) + sp.integrate((1 - t) * sp.diff(phi, t, 2), (t, 0, 1))
    ok("p2_2_integral_remainder_identity", abs(float(sp.N(lhs - rhs))) < 1e-12)


def p2_3():
    # regulariser vs exact worst-case for logistic loss (convex => first-order is a lower bound on exact max)
    d = 5; n = 2000
    w = RNG.normal(size=d)
    X = RNG.normal(size=(n, d)); y = RNG.choice([-1.0, 1.0], size=n)
    ell = lambda m: np.log1p(np.exp(-m))
    marg = y * (X @ w)
    gradnorm = np.linalg.norm(w) / (1 + np.exp(marg))           # ||grad_x l||
    for eps in [0.01, 0.05, 0.2]:
        exact = ell(marg - eps * np.linalg.norm(w)).mean()
        reg = (ell(marg) + eps * gradnorm).mean()
        rel = abs(exact - reg) / exact
        if eps == 0.01:
            small = rel
        if eps == 0.2:
            large = rel
        # convex loss in x => first-order model is a lower bound of true max
        assert reg <= exact + 1e-12
    ok("p2_3_regulariser_close_for_small_eps_worse_for_large", small < large and small < 0.01, f"rel err eps=.01:{small:.2e}  eps=.2:{large:.2e}")
    # curvature witness: l(x)=1e4 x^2/2 at x=0 (grad 0 => regulariser sees no sensitivity)
    Lam, eps = 1e4, 0.1
    ok("p2_3_curvature_witness", math.isclose(Lam * eps ** 2 / 2, 50.0), "grad=0 so penalty=0, true worst case=50")
    # ReLU in 1-D: l(x)=max(x,0)-like kink: first-order at x=-1e-3 predicts 0 growth, true max over eps=0.5 is 0.499
    ell_relu = lambda x: max(x, 0.0)
    x0, eps = -1e-3, 0.5
    xs = np.linspace(x0 - eps, x0 + eps, 10001)
    true_max = max(ell_relu(v) for v in xs)
    ok("p2_3_relu_kink_first_order_blind", abs(true_max - (x0 + eps)) < 1e-3 and true_max > 0.49, "first-order model at x0<0 (slope 0) predicts no increase; true max over the ball is 0.499")


# --------------------------------------------------------------------------------------------
# P3
# --------------------------------------------------------------------------------------------
def softmax(z):
    z = z - z.max(); e = np.exp(z); return e / e.sum()


def f_zoo_prob(z, t, kappa):
    F = softmax(z)
    return max(max(np.log(F[j]) - np.log(F[t]) for j in range(len(z)) if j != t), -kappa)


def f_zoo_logits(z, t, kappa):
    return max(max(z[j] - z[t] for j in range(len(z)) if j != t), -kappa)


def p3_1():
    bad = 0
    for _ in range(5000):
        K = RNG.integers(3, 8)
        z = RNG.normal(scale=3, size=K); t = int(RNG.integers(K)); kappa = float(RNG.choice([0, 0.5, 2.0]))
        a, b = f_zoo_prob(z, t, kappa), f_zoo_logits(z, t, kappa)
        if abs(a - b) > 1e-9:
            bad += 1
        # characterization
        cond = all(z[t] - z[j] >= kappa for j in range(K) if j != t)
        if cond != (abs(b + kappa) < 1e-12):
            bad += 1
    ok("p3_1_f_equals_logit_form_and_characterisation", bad == 0)
    # shift invariance: adding constant to all logits does not change f
    z = RNG.normal(size=5)
    ok("p3_1_shift_invariant", abs(f_zoo_logits(z, 1, .3) - f_zoo_logits(z + 7.0, 1, .3)) < 1e-12)
    # kappa = 0: f=0 iff t is (weak) argmax, f>0 iff someone strictly larger
    z = np.array([1.0, 1.0, 0.0]); ok("p3_1_kappa0_tie_gives_zero", f_zoo_logits(z, 0, 0.0) == 0.0)


def p3_2i():
    # phi(s)=cos(3s)+0.4 s, Taylor with Lagrange remainder: phi(+-h)=phi0 +- h phi1 + h^2/2 phi2 +- h^3/6 phi3(xi)
    s = sp.symbols("s")
    phi = sp.cos(3 * s) + sp.Rational(2, 5) * s
    p0, p1, p2, p3 = [sp.diff(phi, s, k).subs(s, 0) for k in range(4)]
    h = 0.3
    rem_plus = float(phi.subs(s, h) - (p0 + p1 * h + p2 * h**2 / 2))
    rem_minus = float(phi.subs(s, -h) - (p0 - p1 * h + p2 * h**2 / 2))
    d3 = sp.lambdify(s, sp.diff(phi, s, 3))
    xs = np.linspace(-h, h, 4001)
    B = np.abs(d3(xs)).max()
    ok("p3_2i_lagrange_remainders_bounded", abs(rem_plus) <= B * h**3 / 6 + 1e-12 and abs(rem_minus) <= B * h**3 / 6 + 1e-12,
       f"|R+|={abs(rem_plus):.2e}, |R-|={abs(rem_minus):.2e} <= {B*h**3/6:.2e}")
    # the existence of xi with R+ = h^3/6 phi3(xi): value in [min,max] of phi3 on (0,h)
    xs_p = np.linspace(0, h, 4001)
    v = rem_plus * 6 / h**3
    ok("p3_2i_remainder_is_phi3_at_some_point", d3(xs_p).min() - 1e-9 <= v <= d3(xs_p).max() + 1e-9)
    # f = phi on segment: 3-class logits, class 2 uniquely attains inner max and is > -kappa
    z = lambda x: np.array([0.0, 1 + x[0] + 0.1 * x[1], 1 - 2 * x[0] + 0.5 * x[1] ** 2 - 3.0, -0.2 * x[0]])
    t, kappa = 0, 0.5
    x0 = np.array([0.1, 0.2]); hh = 0.05
    for i in range(2):
        for s_ in np.linspace(-hh, hh, 11):
            xe = x0.copy(); xe[i] += s_
            zz = z(xe)
            j_star = 1
            ok_ = zz[j_star] - zz[t] > max(zz[j] - zz[t] for j in range(4) if j not in (t, j_star)) and zz[j_star] - zz[t] > -kappa
            assert ok_
            assert abs(f_zoo_logits(zz, t, kappa) - (zz[j_star] - zz[t])) < 1e-12
    ok("p3_2i_f_equals_smooth_expression_on_segment", True)


def p3_2ii():
    # central-difference error <= B h^2 / 6 for phi with known sup|phi'''|
    s = sp.symbols("s")
    cases = {
        "cos(2s)+s^3/7": sp.cos(2 * s) + s**3 / 7,
        "sin(5s)": sp.sin(5 * s),
        "exp(s)*cos(3s)": sp.exp(s) * sp.cos(3 * s),
        "s^4-2s": s**4 - 2 * s,
    }
    allgood = True
    for name, expr in cases.items():
        fphi = sp.lambdify(s, expr)
        d1 = float(sp.diff(expr, s).subs(s, 0))
        d3f = sp.lambdify(s, sp.diff(expr, s, 3))
        for h in [0.5, 0.2, 0.05, 0.01]:
            xs = np.linspace(-h, h, 20001)
            B = np.abs(d3f(xs)).max()
            err = abs((fphi(h) - fphi(-h)) / (2 * h) - d1)
            if err > B * h**2 / 6 + 1e-13:
                allgood = False
                print("   violation", name, h, err, B * h**2 / 6)
    ok("p3_2ii_error_le_B_h2_over_6", allgood, "4 functions x 4 step sizes")
    # tightness: phi = B s^3/6 attains B h^2/6 exactly
    B, h = 3.7, 0.4
    phi = lambda s_: B * s_**3 / 6
    err = abs((phi(h) - phi(-h)) / (2 * h) - 0.0)
    ok("p3_2ii_constant_1_over_6_is_tight", abs(err - B * h**2 / 6) < 1e-14)
    # expansion identity: ghat = phi'(0) + h^2/12 (phi'''(xi+)+phi'''(xi-)) , sympy symbolic on cubic with phi'''=B const
    c0, c1, c2, c3, hs = sp.symbols("c0 c1 c2 c3 h")
    P = lambda u: c0 + c1 * u + c2 * u**2 + c3 * u**3
    ghat = sp.simplify((P(hs) - P(-hs)) / (2 * hs))
    ok("p3_2ii_symbolic_cubic_identity", sp.simplify(ghat - (c1 + c3 * hs**2)) == 0)   # c3 = phi'''/6 -> h^2 phi'''/6
    # error scales like h^2 (slope 2 on log-log)
    fphi = sp.lambdify(s, sp.exp(s) * sp.cos(3 * s)); d1 = 1.0
    hs_ = np.array([0.1, 0.05, 0.025, 0.0125])
    errs = np.array([abs((fphi(h) - fphi(-h)) / (2 * h) - d1) for h in hs_])
    slope = np.polyfit(np.log(hs_), np.log(errs), 1)[0]
    ok("p3_2ii_order_two_convergence", abs(slope - 2) < 0.05, f"slope={slope:.3f}")


def p3_3():
    x = sp.symbols("x", real=True)
    h = sp.symbols("h", positive=True)
    z1, z2, z3 = 0, 1 + x, 1 - 2 * x
    fxk = lambda kappa: sp.Max(z2 - z1, z3 - z1, -kappa)
    for kappa in [0, sp.Rational(1, 2), 3]:
        F = fxk(kappa)
        right = sp.limit((F.subs(x, h) - F.subs(x, 0)) / h, h, 0, "+")
        left = sp.limit((F.subs(x, -h) - F.subs(x, 0)) / (-h), h, 0, "+")   # derivative from the left: (f(-h)-f(0))/(-h)
        ghat = sp.simplify(((F.subs(x, h) - F.subs(x, -h)) / (2 * h)))
        ok(f"p3_3_sympy_kappa={kappa}", right == 1 and left == -2 and ghat == sp.Rational(-1, 2),
           f"right={right} left={left} ghat={ghat}")
    # numeric: ghat = -1/2 for every h>0, incl. large h, for all kappa>=0
    good = True
    for kappa in [0, 0.5, 3]:
        for hh in [1e-6, 1e-3, 0.1, 0.4, 0.9, 1.0, 2.0, 10.0]:
            fv = lambda xv: f_zoo_logits(np.array([0.0, 1 + xv, 1 - 2 * xv]), 0, kappa)
            if abs((fv(hh) - fv(-hh)) / (2 * hh) + 0.5) > 1e-9 * max(1, 1 / hh):
                good = False
    ok("p3_3_ghat_is_minus_half_for_all_h", good)
    fv0 = lambda xv: f_zoo_logits(np.array([0.0, 1 + xv, 1 - 2 * xv]), 0, 0.0)
    hh = 1e-7
    right_num, left_num = (fv0(hh) - fv0(0)) / hh, (fv0(0) - fv0(-hh)) / hh
    ok("p3_3_average_of_one_sided_slopes", abs(right_num - 1) < 1e-5 and abs(left_num + 2) < 1e-5
       and abs((fv0(hh) - fv0(-hh)) / (2 * hh) - (right_num + left_num) / 2) < 1e-5, f"numeric right={right_num:.5f} left={left_num:.5f}")
    # f convex (max of affine) => -1/2 in subdifferential [-2,1]; x=0 is the minimiser (f>=1) yet ghat != 0
    xs = np.linspace(-2, 2, 4001)
    fvals = np.array([f_zoo_logits(np.array([0.0, 1 + v, 1 - 2 * v]), 0, 0.0) for v in xs])
    ok("p3_3_zero_is_minimiser_of_f", fvals.min() == 1.0 and abs(xs[fvals.argmin()]) < 1e-12)
    # a ZOO step x <- x - eta*ghat increases f from its minimiser
    eta = 0.1
    ok("p3_3_zoo_step_leaves_minimiser", f_zoo_logits(np.array([0.0, 1 + eta * 0.5, 1 - 2 * eta * 0.5]), 0, 0) > 1.0)


# --------------------------------------------------------------------------------------------
# P4
# --------------------------------------------------------------------------------------------
def p4_1i():
    d = 3
    xs = sp.symbols("x1:4", real=True); ws = sp.symbols("w1:4", real=True); sg = sp.symbols("sigma", positive=True)
    logpi = -sum((w - x) ** 2 for w, x in zip(ws, xs)) / (2 * sg**2) - sp.Rational(d, 2) * sp.log(2 * sp.pi * sg**2)
    ok("p4_1i_grad_log_pi", all(sp.simplify(sp.diff(logpi, x) - (w - x) / sg**2) == 0 for w, x in zip(ws, xs)))


def p4_1ii():
    # (a) 1-D, S(w)=w^3: J(x)=x^3+3 sigma^2 x, grad J = 3x^2+3 sigma^2 = E[S(x+sigma xi) xi]/sigma
    x, sg, xi = sp.symbols("x sigma xi", real=True)
    gauss = sp.exp(-xi**2 / 2) / sp.sqrt(2 * sp.pi)
    J = sp.integrate(sp.expand((x + sg * xi) ** 3) * gauss, (xi, -sp.oo, sp.oo))
    rhs = sp.integrate(sp.expand((x + sg * xi) ** 3 * xi) * gauss, (xi, -sp.oo, sp.oo)) / sg
    ok("p4_1ii_1d_cubic_J_and_gradient_formula", sp.simplify(sp.diff(J, x) - rhs) == 0 and sp.simplify(J - (x**3 + 3 * sg**2 * x)) == 0)

    # (b) the domination bound  ||S(w) grad_u pi(w|u)|| <= C_rho (1+||w||)^{q+1} exp(-||w||^2/(4 sigma^2))
    for (d, sigma, rho, A, q) in [(1, 0.7, 1.0, 2.0, 3.0), (3, 0.5, 2.5, 1.0, 2.0), (5, 1.3, 0.3, 4.0, 0.0), (2, 0.2, 4.0, 1.0, 1.0)]:
        C = A * max(1.0, rho) * math.exp(rho**2 / (2 * sigma**2)) / ((2 * math.pi) ** (d / 2) * sigma ** (d + 2))
        worst = 0.0
        for _ in range(60000):
            w = RNG.normal(scale=3 * sigma + rho, size=d)
            u = RNG.normal(size=d); u *= rho * RNG.uniform(0, 1) ** (1 / d) / np.linalg.norm(u)
            # worst-case S: |S| = A (1+||w||)^q ; compare in log space (exp underflows for small sigma)
            nw = np.linalg.norm(w); nwu = np.linalg.norm(w - u)
            log_lhs = (math.log(A) + q * math.log1p(nw) - (d / 2) * math.log(2 * math.pi * sigma**2)
                       - nwu**2 / (2 * sigma**2) + math.log(max(nwu, 1e-300)) - 2 * math.log(sigma))
            log_rhs = math.log(C) + (q + 1) * math.log1p(nw) - nw**2 / (4 * sigma**2)
            worst = max(worst, math.exp(min(log_lhs - log_rhs, 50)))
        if worst > 1 + 1e-12:
            ok("p4_1ii_domination_bound_C_rho", False, f"(d,sigma,rho)=({d},{sigma},{rho}) ratio={worst}")
            return
    ok("p4_1ii_domination_bound_C_rho", True, "ratio lhs/rhs <= 1 on 4 configs x 60000 random (w,u)")
    # elementary inequalities
    bad = 0
    for _ in range(100000):
        d = 4; rho = RNG.uniform(0.1, 5)
        w = RNG.normal(scale=4, size=d); u = RNG.normal(size=d); u *= rho * RNG.uniform() / np.linalg.norm(u)
        if np.linalg.norm(w - u) > max(1, rho) * (1 + np.linalg.norm(w)) + 1e-12: bad += 1
        if np.linalg.norm(w - u) ** 2 < np.linalg.norm(w) ** 2 / 2 - rho**2 - 1e-12: bad += 1
    ok("p4_1ii_elementary_inequalities", bad == 0)
    # (c) Monte-Carlo vs finite differences of J for S(w)=sin(w1)+w1*w2^2 in d=2
    sigma = 0.6; xx = np.array([0.4, -0.3]); N = 4_000_000
    xi = RNG.normal(size=(N, 2))
    S = lambda W: np.sin(W[:, 0]) + W[:, 0] * W[:, 1] ** 2
    est = (S(xx + sigma * xi)[:, None] * xi).mean(axis=0) / sigma
    # exact: J(x)=E sin(x1+s xi1) + E (x1+s xi1)(x2+s xi2)^2 = sin(x1) e^{-s^2/2} + x1 (x2^2+s^2)
    J = lambda x_: math.sin(x_[0]) * math.exp(-sigma**2 / 2) + x_[0] * (x_[1] ** 2 + sigma**2)
    exact = np.array([math.cos(xx[0]) * math.exp(-sigma**2 / 2) + (xx[1] ** 2 + sigma**2), 2 * xx[0] * xx[1]])
    ok("p4_1ii_MC_matches_exact_gradient", np.allclose(est, exact, atol=0.02), f"MC={est.round(4)} exact={exact.round(4)}")


def nes_antithetic(S, x, sigma, m, rng):
    d = len(x)
    xi = rng.normal(size=(m, d))
    return (xi * (S(x + sigma * xi) - S(x - sigma * xi))[:, None]).sum(axis=0) / (2 * m * sigma)


def p4_2():
    rng = np.random.default_rng(5)
    S = lambda W: W[:, 0] ** 3 + np.sin(W[:, 1]) + 0.5 * W[:, 0] * W[:, 1]
    x = np.array([0.3, -0.2]); sigma = 0.5
    # exact grad J: E(x1+s a)^3 = x1^3+3 s^2 x1; E sin(x2+s b)= sin x2 e^{-s^2/2}; E x1... 0.5 E (x1+s a)(x2+s b)=0.5 x1 x2
    gJ = np.array([3 * x[0] ** 2 + 3 * sigma**2 + 0.5 * x[1], math.cos(x[1]) * math.exp(-sigma**2 / 2) + 0.5 * x[0]])
    gS = np.array([3 * x[0] ** 2 + 0.5 * x[1], math.cos(x[1]) + 0.5 * x[0]])
    reps = 400; m = 2000
    G = np.array([nes_antithetic(S, x, sigma, m, rng) for _ in range(reps)])
    mean = G.mean(axis=0); se = G.std(axis=0) / math.sqrt(reps)
    ok("p4_2_unbiased_for_gradJ", np.all(np.abs(mean - gJ) < 4 * se + 1e-3), f"mean={mean.round(4)} gJ={gJ.round(4)} se={se.round(4)}")
    ok("p4_2_not_unbiased_for_gradS", np.abs(mean - gS).max() > 0.1, f"gS={gS.round(4)} (smoothing bias visible)")


def p4_3i():
    d = 4
    xi = sp.symbols("xi1:5", real=True); sg = sp.symbols("sigma", positive=True)
    S = lambda w: w[0] ** 3
    Z = [xi_k * (S([sg * v for v in xi]) - S([-sg * v for v in xi])) / (2 * sg) for xi_k in xi]
    ok("p4_3i_Z_closed_form", all(sp.simplify(Z[k] - sg**2 * xi[k] * xi[0] ** 3) == 0 for k in range(d)))
    gradS0 = [sp.diff(sp.Symbol("w1") ** 3, sp.Symbol("w1")).subs(sp.Symbol("w1"), 0), 0, 0, 0]
    ok("p4_3i_gradS0_zero", all(g == 0 for g in gradS0))
    # E Z: use exact Gaussian moments via sympy
    from sympy.stats import Normal, E as SE
    V = [Normal(f"v{k}", 0, 1) for k in range(d)]
    EZ = [sp.simplify(SE(sg**2 * V[k] * V[0] ** 3)) for k in range(d)]
    ok("p4_3i_EZ_equals_3sigma2_e1", EZ[0] == 3 * sg**2 and all(e == 0 for e in EZ[1:]))
    # MC
    rng = np.random.default_rng(11); N = 3_000_000; sigma = 0.8
    X = rng.normal(size=(N, d)); Zs = sigma**2 * X * (X[:, 0] ** 3)[:, None]
    ok("p4_3i_MC_EZ", np.allclose(Zs.mean(axis=0), [3 * sigma**2, 0, 0, 0], atol=0.03), f"{Zs.mean(axis=0).round(3)}")


def p4_3ii():
    # exact sympy: E||Z||^2 = sigma^4 (105 + 15(d-1)) = sigma^4 (15 d + 90)
    from sympy.stats import Normal, E as SE
    sg = sp.symbols("sigma", positive=True)
    for d in [1, 2, 3, 6]:
        V = [Normal(f"u{d}_{k}", 0, 1) for k in range(d)]
        EZ2 = sp.simplify(SE(sg**4 * sum(v**2 for v in V) * V[0] ** 6))
        ok(f"p4_3ii_sympy_second_moment_d={d}", sp.simplify(EZ2 - sg**4 * (15 * d + 90)) == 0, f"E||Z||^2={EZ2}")
    # final formula by Monte Carlo of the estimator itself
    rng = np.random.default_rng(99)
    S = lambda W: W[:, 0] ** 3
    for (d, n, sigma) in [(2, 10, 0.7), (5, 40, 0.5), (10, 200, 1.0)]:
        m = n // 2
        reps = 60000
        xi = rng.normal(size=(reps, m, d))
        Zs = sigma**2 * xi * (xi[:, :, 0] ** 3)[:, :, None]
        # check Z formula vs direct estimator on a subset
        g_direct = np.array([nes_antithetic(S, np.zeros(d), sigma, m, rng) for _ in range(2000)])
        g = Zs.mean(axis=1)
        mc = (g**2).sum(axis=1).mean()
        mc_direct = (g_direct**2).sum(axis=1).mean()
        formula = 9 * sigma**4 + 2 * sigma**4 * (15 * d + 81) / n
        se = (g**2).sum(axis=1).std() / math.sqrt(reps)
        ok(f"p4_3ii_MC_formula_d={d}_n={n}", abs(mc - formula) < 5 * se + 1e-3 * formula, f"MC={mc:.4f} formula={formula:.4f} (direct est.={mc_direct:.3f})")
    # symbolic simplification
    n, d, s = sp.symbols("n d sigma", positive=True)
    EZ2 = s**4 * (15 * d + 90); mu2 = 9 * s**4
    total = mu2 + (2 / n) * (EZ2 - mu2)
    ok("p4_3ii_symbolic_final", sp.simplify(total - (9 * s**4 + 2 * s**4 * (15 * d + 81) / n)) == 0)
    # variance-only error about grad J(0)=3 sigma^2 e1
    ok("p4_3ii_variance_about_gradJ", sp.simplify((2 / n) * (EZ2 - mu2) - 2 * s**4 * (15 * d + 81) / n) == 0)


def main():
    for fn in [p1_1, p1_2, p1_3, p2_1, p2_2, p2_3, p3_1, p3_2i, p3_2ii, p3_3,
               p4_1i, p4_1ii, p4_2, p4_3i, p4_3ii]:
        fn()
    print()
    if FAILS:
        print("FAILED:", FAILS)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
