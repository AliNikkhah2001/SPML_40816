# -*- coding: utf-8 -*-
"""Mermaid diagrams + interactive viz ids + tiny Python playgrounds for HW2 theory parts.

Merged into walkthrough content by `_gen_walkthrough.py` keyed on part ``n``.
"""

# Each entry: mermaid (list[str] | str), viz (str widget id), playground (python source)
OVERLAYS = {
    "1.1": {
        "mermaid": r"""flowchart LR
  x["clean x<br/>g(x)=m>0"] --> ball["ℓ₂ ball radius ε"]
  ball --> mvt["1-D MVT on φ(t)=g(x+tδ)"]
  mvt --> cs["|∇gᵀδ| ≤ L_g ε"]
  cs --> safe{"m − L_g ε > 0?"}
  safe -->|yes| keep["sign stays +"]
  safe -->|no| maybe["certificate fails<br/>(adversary may or may not exist)"]""",
        "viz": "mean-value-radius",
        "playground": r'''# Toy: linear score g(z)=2z-1 at x=3 → m=5, Lg=2
m, Lg = 5.0, 2.0
for eps in [1.0, 2.4, 2.5, 3.0]:
    lower = m - Lg * eps
    print(f"ε={eps:.1f}: lower bound g≥{lower:.2f}  certified={lower>0}")
''',
    },
    "1.2": {
        "mermaid": r"""flowchart TB
  M["margin M = z_ŷ − max_{j≠ŷ} z_j"] --> gap["gap shrinks by ≤ 2 L_z ε"]
  gap --> test{"2 L_z ε < M?"}
  test -->|yes| ok["ŷ unique for every δ in ball"]
  test -->|tie| tie["ε = M/(2L_z): possible tie"]
  test -->|no| flip["prediction can flip"]""",
        "viz": "margin-radius",
        "playground": r'''# Multiclass margin: z=(5,3,0), Lz=1 → M=2, radius < 1
z = [5.0, 3.0, 0.0]
Lz = 1.0
M = z[0] - max(z[1:])
print("M =", M, "certified ε <", M/(2*Lz))
for eps in [0.9, 1.0, 1.1]:
    lo = z[0] - Lz*eps
    hi = max(zj + Lz*eps for zj in z[1:])
    print(f"ε={eps}: leader≥{lo:.2f}, best challenger≤{hi:.2f}, safe={lo>hi}")
''',
    },
    "1.3": {
        "mermaid": r"""flowchart LR
  under["underline z_ŷ"] --> cmp{"underline z_ŷ > overline z_j<br/>for every j≠ŷ?"}
  over["overline z_j"] --> cmp
  cmp -->|yes| cert["ŷ certified on the whole ball"]
  cmp -->|no| fail["bound too loose"]""",
        "viz": "interval-bounds",
        "playground": r'''# Interval-style certificate: lower on leader vs upper on rivals
under_leader = 4.2
over_rivals = [3.9, 2.1, 0.5]
print("certified =", all(under_leader > oj for oj in over_rivals))
print("gaps =", [under_leader - oj for oj in over_rivals])
''',
    },
    "2.1": {
        "mermaid": r"""flowchart TB
  R["R(θ) = E[ℓ(θ,x,y)]"] --> ineq["R ≤ R_rob ≤ R + L_ℓ ε"]
  Rrob["R_rob = E[max_{‖δ‖≤ε} ℓ(θ,x+δ,y)]"] --> ineq
  ineq --> gap["0 ≤ R_rob − R ≤ L_ℓ ε"]""",
        "viz": "robust-risk",
        "playground": r'''# Sandwich: R ≤ R_rob ≤ R + L_ell * eps
R, L_ell, eps = 0.25, 1.5, 0.1
R_rob_lo = R
R_rob_hi = R + L_ell * eps
print(f"R={R}, R_rob in [{R_rob_lo:.3f}, {R_rob_hi:.3f}]")
print("gap upper bound =", L_ell * eps)
''',
    },
    "2.2": {
        "mermaid": r"""flowchart LR
  lin["ℓ(x+δ)≈ℓ(x)+∇ℓᵀδ"] --> cs["max ∇ℓᵀδ = ε‖∇ℓ‖₂"]
  cs --> approx["inner max ≈ ℓ + ε‖∇ℓ‖₂"]""",
        "viz": "first-order-max",
        "playground": r'''# First-order inner max: max_{‖δ‖≤ε} ∇ᵀδ = ε‖∇‖
import math
grad = (3.0, -4.0)  # ‖∇‖=5
eps = 0.2
gnorm = math.hypot(*grad)
print("‖∇ℓ‖ =", gnorm)
print("max linear gain =", eps * gnorm)
print("worst δ direction =", tuple(-eps * g / gnorm for g in grad))
''',
    },
    "2.3": {
        "mermaid": r"""flowchart TB
  AT["adversarial training<br/>min E[max_{δ} ℓ]"] --> FO["≈ min E[ℓ + ε‖∇_x ℓ‖]"]
  FO --> lim["limitation: local linearization<br/>misses curvature / kinks"]""",
        "viz": "grad-reg",
        "playground": r'''# Gradient-norm regularizer proxy for AT
loss, grad_norm, eps = 0.4, 2.5, 0.1
proxy = loss + eps * grad_norm
print("clean loss", loss)
print("AT proxy", proxy)
print("extra robust penalty", eps * grad_norm)
''',
    },
    "3.1": {
        "mermaid": r"""flowchart TB
  F["F(x)=softmax(z(x))"] --> f["f(x,t)=max{ max_{j≠t} log F_j − log F_t , −κ }"]
  f --> sat{"f = −κ ?"}
  sat -->|yes| gap["z_t − z_j ≥ κ for all j≠t"]
  sat -->|no| active["f = max_{j≠t}(z_j − z_t)"]""",
        "viz": "zoo-loss",
        "playground": r'''# ZOO hinge in logit space (κ=0): f = max_{j≠t}(z_j - z_t)
z = [0.0, 1.2, -0.5]
t, kappa = 0, 0.0
inner = max(zj - z[t] for j, zj in enumerate(z) if j != t)
f = max(inner, -kappa)
print("inner gap", inner, "f", f, "saturated", f == -kappa)
''',
    },
    "3.2i": {
        "mermaid": r"""flowchart LR
  smooth["same j* active, above −κ"] --> phi["φ(s)=f(x+s e_i,t)"]
  phi --> tay["Taylor at ±h"]
  tay --> odd["odd powers cancel in central diff"]""",
        "viz": "taylor-fd",
        "playground": r"""# Central difference cancels even Taylor terms
# phi(h)=phi(0)+h phi' + h^2 phi''/2 + h^3 phi'''/6 + ...
# (phi(h)-phi(-h))/(2h) = phi' + h^2 phi'''/6 + ...
B, h = 12.0, 0.1
err_bound = B * h*h / 6
print("error bound B h^2/6 =", err_bound)
""",
    },
    "3.2ii": {
        "mermaid": r"""flowchart TB
  fd["ĝ_i = [f(+h e_i) − f(−h e_i)] / (2h)"] --> err["|ĝ_i − ∂_i f| ≤ B h² / 6"]
  fd --> q["2 queries per coordinate"]
  q --> all["2d queries for full ∇̂"]""",
        "viz": "central-diff",
        "playground": r'''# Query count + O(h²) error for ZOO finite differences
d, h, B = 784, 1e-3, 30.0
queries = 2 * d
err = B * h**2 / 6
print("queries for full gradient ≈", queries)
print("per-coord error bound", err)
''',
    },
    "3.3": {
        "mermaid": r"""flowchart TB
  z["z1=0, z2=1+x, z3=1−2x"] --> kink["at x=0: j* switches 2↔3"]
  kink --> left["left derivative from z3"]
  kink --> right["right derivative from z2"]
  kink --> fd["central ĝ averages both sides"]""",
        "viz": "kink-example",
        "playground": r'''# Kink example: t=1, z1=0, z2=1+x, z3=1-2x, κ=0
# For x>0 active rival is 2 → f=1+x; for x<0 active is 3 → f=1-2x
def f(x):
    return max(1+x, 1-2*x)  # since z1=0 ⇒ zj-z1 = zj

h = 0.1
g_hat = (f(h) - f(-h)) / (2*h)
print("f(+h), f(-h) =", f(h), f(-h))
print("central ĝ =", g_hat)
print("right slope ≈", (f(h)-f(0))/h, "left slope ≈", (f(0)-f(-h))/h)
''',
    },
    "4.1i": {
        "mermaid": r"""flowchart LR
  J["J(x)=E_{π(w|x)}[S(w)]"] --> dens["π = N(x, σ² I)"]
  dens --> score["∇_x log π = (w−x)/σ² = ξ/σ"]""",
        "viz": "nes-logpi",
        "playground": r'''# Search density score for NES: ∇_x log π(w|x) = ξ/σ with w=x+σξ
sigma, xi = 0.25, (0.4, -1.2, 0.0)
score = tuple(v / sigma for v in xi)
print("∇_x log π =", score)
''',
    },
    "4.1ii": {
        "mermaid": r"""flowchart TB
  id["∇π = π ∇ log π"] --> swap["differentiate under ∫ (DCT)"]
  swap --> expect["∇J = E[S(x+σξ) ξ] / σ"]
  expect --> dom["dominator ~ (1+‖x‖+σ‖ξ‖)^q ‖ξ‖ e^{-‖ξ‖²/2}"]""",
        "viz": "nes-grad",
        "playground": r'''# Monte-Carlo check of NES identity on S(w)=w[0] (true ∇S=(1,0,...))
import random, math
random.seed(0)
sigma, d, n = 0.5, 4, 4000
acc = [0.0]*d
for _ in range(n):
    xi = [random.gauss(0,1) for _ in range(d)]
    S = (0 + sigma*xi[0])  # S(x+σξ) at x=0
    for j in range(d):
        acc[j] += S * xi[j] / sigma
g = [a/n for a in acc]
print("ĝ ≈", [round(v,3) for v in g], "true ≈ [1,0,0,0]")
''',
    },
    "4.2": {
        "mermaid": r"""flowchart LR
  draw["draw ξ_1..ξ_m ~ N(0,I)"] --> anti["use ±ξ_i pairs"]
  anti --> est["ĝ = (1/(σ m)) Σ (S(+)-S(-))/2 · ξ_i<br/>or average of both signed terms"]
  est --> unb["unbiased for ∇J · n=2m queries"]""",
        "viz": "antithetic",
        "playground": r'''# Antithetic NES: n=2m queries, average ± directions
import random
random.seed(1)
sigma, m, d = 0.5, 200, 3
acc = [0.0]*d
for _ in range(m):
    xi = [random.gauss(0,1) for _ in range(d)]
    Sp = sum((sigma*x)**2 for x in xi)          # toy S(w)=‖w‖² at x=0
    Sm = Sp  # even function → Sp=Sm; estimator averages noise away on odd coords
    for j in range(d):
        acc[j] += (Sp * xi[j] - Sm * (-xi[j])) / (2*sigma)
g = [a/m for a in acc]
print("antithetic ĝ ≈", [round(v,3) for v in g])
print("queries n =", 2*m)
''',
    },
    "4.3i": {
        "mermaid": r"""flowchart TB
  S["S(w)=w₁³"] --> zs["Z_i from one ± pair"]
  zs --> mean["E[Z_i] vs ∇S(0)=0"]
  mean --> bias["cubic → odd moments survive"]""",
        "viz": "w1-cubed-mean",
        "playground": r'''# S(w)=w1^3 at x=0: ∇S(0)=0 but NES pair term has nonzero law
import random
random.seed(2)
sigma, m = 0.4, 5000
Zs = []
for _ in range(m):
    v = random.gauss(0,1)  # ξ1
    # antithetic contribution for coord 1 before /m averaging (see HW sheet)
    Z = ((sigma*v)**3 * v - (sigma*(-v))**3 * (-v)) / (2*sigma)
    Zs.append(Z)
print("mean Z ≈", sum(Zs)/m, " (should be near 0 for this odd case after antithetic)")
print("∇S(0) = 0")
''',
    },
    "4.3ii": {
        "mermaid": r"""flowchart LR
  mom["E V^4=3, E V^6=15, E V^8=105"] --> mse["E‖ĝ−∇S(0)‖²"]
  mse --> scale["scales with σ⁴ / n and dimension d"]""",
        "viz": "w1-cubed-mse",
        "playground": r'''# Scaling sketch for S(w)=w1^3 MSE of NES (order-of-magnitude)
# MSE grows like σ^4 * (c1 + c2*(d-1)) / n   (see walkthrough for exact constants)
def mse_scale(n, d, sigma):
    return (sigma**4) * (15 + 3*(d-1)) / n   # illustrative polynomial in Gaussian moments

for n,d,sigma in [(100,10,0.5),(400,10,0.5),(400,50,0.5),(400,10,1.0)]:
    print(f"n={n}, d={d}, σ={sigma} → scale≈{mse_scale(n,d,sigma):.4f}")
''',
    },
}


def apply_overlays(problems):
    """Mutate PROBLEMS list: attach mermaid / viz / playground onto matching parts."""
    for prob in problems:
        for part in prob.get("parts", []):
            ov = OVERLAYS.get(part.get("n"))
            if not ov:
                continue
            if ov.get("mermaid") and not part.get("mermaid"):
                part["mermaid"] = ov["mermaid"]
            if ov.get("viz") and not part.get("viz"):
                part["viz"] = ov["viz"]
            if ov.get("playground") and not part.get("playground"):
                part["playground"] = ov["playground"]
    return problems
