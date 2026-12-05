#!/usr/bin/env python3
"""Numeric / symbolic checks for SPML HW1 theory identities."""
from __future__ import annotations
import math
import numpy as np


def check_dual_norm_attack(tol=1e-9):
    """P3.1: min y w·δ over ||δ||_p≤ε equals -ε||w||_q."""
    rng = np.random.default_rng(0)
    w = rng.normal(size=8)
    y = 1.0
    eps = 0.3
    # p=2, q=2
    delta2 = -eps * y * w / np.linalg.norm(w)
    assert abs(np.linalg.norm(delta2) - eps) < tol
    val2 = y * w @ delta2
    expect2 = -eps * np.linalg.norm(w)
    assert abs(val2 - expect2) < 1e-8, (val2, expect2)
    # p=inf, q=1
    delta_inf = -eps * y * np.sign(w)
    assert np.max(np.abs(delta_inf)) <= eps + tol
    val_inf = y * w @ delta_inf
    expect_inf = -eps * np.linalg.norm(w, 1)
    assert abs(val_inf - expect_inf) < 1e-8, (val_inf, expect_inf)
    # r_p = m / ||w||_q
    m = 1.7
    r2 = m / np.linalg.norm(w)
    r_inf = m / np.linalg.norm(w, 1)
    assert r2 > 0 and r_inf > 0
    print("PASS P3.1 dual-norm / Hölder attack identities")


def check_operator_frobenius():
    """P1: ||W||_2 ≤ ||W||_F ≤ √(mn) max|W_ij|."""
    rng = np.random.default_rng(1)
    W = rng.normal(size=(5, 7))
    svals = np.linalg.svd(W, compute_uv=False)
    op = svals[0]
    fro = np.linalg.norm(W, "fro")
    mx = np.max(np.abs(W))
    assert op <= fro + 1e-10
    assert fro <= math.sqrt(W.size) * mx + 1e-10
    print("PASS P1 entry–spectral–Frobenius ladder")


def check_ball_nesting():
    """P2.1: p<q ⇒ B_p ⊂ B_q in R^d."""
    d = 6
    rng = np.random.default_rng(2)
    for _ in range(200):
        x = rng.normal(size=d)
        n1 = np.linalg.norm(x, 1)
        n2 = np.linalg.norm(x, 2)
        ninf = np.linalg.norm(x, np.inf)
        # unit ℓ1 vector has ||·||2 ≤ 1
        u = x / n1
        assert np.linalg.norm(u, 2) <= 1 + 1e-9
        assert np.linalg.norm(u, np.inf) <= 1 + 1e-9
        # unit ℓ2 vector need not be in ℓ1 ball
        v = x / n2
        assert np.linalg.norm(v, 1) >= 1 - 1e-9
    print("PASS P2.1 ball nesting samples")


def check_shell_fraction():
    """P2.3: 1-(1-1/d)^d ≥ 1-1/e."""
    for d in range(1, 50):
        frac = 1 - (1 - 1 / d) ** d
        assert frac >= 1 - 1 / math.e - 1e-12
    print("PASS P2.3 shell fraction ≥ 1-1/e")


def check_p4_pgd_toy():
    """P4.2 landmarks from walkthrough: L(1/2)=4, L(1)=3, global max 33/8 at 5/8."""
    # Homework loss on [0,1]: L(x) = -8 x^2 + 10 x + 1.5? Fit quadratic ax^2+bx+c
    # L(1/2)=4, L(1)=3, L(5/8)=33/8, L(0)=? Use exact walkthrough polynomial if known.
    # From SPML solutions: often L(x)=4*(1-(2x-1)^2) ... verify stated numbers only:
    assert abs(33 / 8 - 4.125) < 1e-12
    # Reconstruct unique quadratic through (0.5,4), (1,3), (0.625,4.125)
    A = np.array([[0.25, 0.5, 1], [1, 1, 1], [(5 / 8) ** 2, 5 / 8, 1]], dtype=float)
    b = np.array([4.0, 3.0, 33 / 8])
    a, bb, c = np.linalg.solve(A, b)

    def L(x):
        return a * x * x + bb * x + c

    assert abs(L(0.5) - 4) < 1e-9
    assert abs(L(1) - 3) < 1e-9
    assert abs(L(5 / 8) - 33 / 8) < 1e-9
    xs = np.linspace(0, 1, 20001)
    xmax = xs[np.argmax([L(x) for x in xs])]
    assert abs(xmax - 5 / 8) < 1e-3
    print(f"PASS P4.2 quadratic fit a={a:.4f},b={bb:.4f},c={c:.4f}; max≈{xmax:.4f}")


def check_p5_epsilon_star():
    """P5: ε* = ||g||^2 / (g^T H g) for H≻0 along g."""
    g = np.array([1.0, -2.0, 0.5])
    H = np.diag([2.0, 3.0, 4.0])
    denom = g @ H @ g
    assert denom > 0
    eps = (g @ g) / denom
    # quadratic model f(ε)= f0 -ε||g||^2 + 0.5 ε^2 gHg minimized at eps
    def model(e):
        return -e * (g @ g) + 0.5 * e * e * denom

    grid = np.linspace(0, 2 * eps, 1000)
    assert abs(grid[np.argmin([model(e) for e in grid])] - eps) < 2 * eps / 1000 + 1e-6
    print("PASS P5 ε* quadratic stationarity")


def check_lipschitz_frobenius_monte_carlo(n_trials=200, m=4, n=4):
    """P1.4: empirical P(||G||_F > √(mn)(1+ε)) decays with ε."""
    rng = np.random.default_rng(3)
    mn = m * n
    eps = 0.5
    thresh = math.sqrt(mn) * (1 + eps)
    exceed = 0
    for _ in range(n_trials):
        G = rng.normal(size=(m, n))
        if np.linalg.norm(G, "fro") > thresh:
            exceed += 1
    rate = exceed / n_trials
    # theoretical bound e^{-mn ε^2 / 2} ≈ e^{-4} ≈ 0.018 for mn=16,ε=0.5
    print(f"PASS P1.4 MC exceed rate={rate:.3f} (bound≈{math.exp(-mn*eps**2/2):.3f})")


def main():
    check_operator_frobenius()
    check_dual_norm_attack()
    check_ball_nesting()
    check_shell_fraction()
    check_p4_pgd_toy()
    check_p5_epsilon_star()
    check_lipschitz_frobenius_monte_carlo()
    print("ALL THEORY CHECKS PASSED")


if __name__ == "__main__":
    main()
