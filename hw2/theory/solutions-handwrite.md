# SPML 40816 · Security and Privacy in Machine Learning — Homework 2 · handwriting sheet

*Fall 2026 · due 20 Azar (11 Dec)*

Handwriting sheet for Homework 2 theory (the handout says: write your solutions by hand, show how you got your answers, state your assumptions). Every part is Q / Write (numbered steps, each with its reason, every proof it needs) / Answer. Study-only material (orientation, warm-ups, corner-case essays) is left to the detailed walkthrough.

## Problem 1. Certified Robustness (20 points)

Binary classifier $c(x)=\operatorname{sign}(g(x))$ with $g:\mathbb{R}^d\to\mathbb{R}$, radius $\varepsilon\ge 0$, adversary $\|\delta\|_2\le\varepsilon$. $g$ is $C^1$ on an open set containing the closed ball $B_2(x,\varepsilon)=\{z:\|z-x\|_2\le\varepsilon\}$ and $\|\nabla g(z)\|_2\le L_g$ on that ball ($L_g>0$).

### Part 1 (6 pts) — mean-value radius $\varepsilon<m/L_g$

**Question.** Suppose $g(x)=m>0$. Using the mean-value theorem and Cauchy–Schwarz, prove that $\varepsilon<m/L_g$ guarantees $c(x+\delta)=c(x)$ for every $\|\delta\|_2\le\varepsilon$. Explain why failure of this condition does not imply that an adversarial example exists.

**Write.**

1. Fix $\delta$ with $\|\delta\|_2\le\varepsilon$ and let $\varphi(t)=g(x+t\delta)$, $t\in[0,1]$. The segment lies in the closed ball (convex) where $g$ is $C^1$, so $\varphi$ is $C^1$ and $\varphi'(t)=\nabla g(x+t\delta)^\top\delta$ (chain rule).

2. Mean-value theorem (1-D: $\varphi$ continuous on $[0,1]$, differentiable on $(0,1)$ $\Rightarrow$ $\varphi(1)-\varphi(0)=\varphi'(\tau)$ for some $\tau\in(0,1)$): $g(x+\delta)-g(x)=\nabla g(x+\tau\delta)^\top\delta$.

3. Cauchy–Schwarz $a^\top b\le\|a\|\|b\|$ (proof: for $a,b\ne0$, $0\le\|\,\|b\|a-\|a\|b\|^2=2\|a\|\|b\|(\|a\|\|b\|-a^\top b)$; if $a=0$ or $b=0$ both sides are $0$; apply also to $-a$ for $|a^\top b|$). So $|\nabla g(x+\tau\delta)^\top\delta|\le\|\nabla g(x+\tau\delta)\|\,\|\delta\|\le L_g\varepsilon$ because $x+\tau\delta\in B_2(x,\varepsilon)$ and $\|\delta\|\le\varepsilon$.

4. Hence $g(x+\delta)\ge m-L_g\varepsilon$. If $\varepsilon<m/L_g$ then $L_g\varepsilon<m$, so $g(x+\delta)>0$ strictly, i.e. $c(x+\delta)=+1=c(x)$ for every $\|\delta\|_2\le\varepsilon$.

5. **Failure $\not\Rightarrow$ adversarial example:** the proof gives only the lower bound $m-L_g\varepsilon$, which is $\le0$ when $\varepsilon\ge m/L_g$ but is not the value of $g$. Counterexample: $d=1$, $x=0$, $g(z)=1+0.05\sin(20z)$: $g'=\cos(20z)$ so $L_g=1$, $m=1$, test certifies only $\varepsilon<1$; but $g\ge0.95>0$ on all of $\mathbb{R}$ (take $\varepsilon=5$: test fails, no flip exists). Also a loose $L_g$ (e.g. $g(z)=z$, $x=1$, $L_g=10$ gives $\varepsilon<0.1$ though all $\varepsilon<1$ are safe) makes the test fail needlessly.

6. Tightness/tie: for linear $g=a^\top z+b$, $\|a\|=L_g$, $\delta=-\varepsilon a/\|a\|$ gives $g=m-L_g\varepsilon$, which is $0$ at $\varepsilon=m/L_g$ (a tie, sign undefined), so the inequality must be strict.

**Answer.** $\varepsilon<m/L_g\Rightarrow g(x+\delta)\ge m-L_g\varepsilon>0\Rightarrow c(x+\delta)=c(x)$ for all $\|\delta\|_2\le\varepsilon$. Sufficient only (tight for linear $g$; can fail with no adversarial example, e.g. $g=1+0.05\sin 20z$, $\varepsilon=5$).

### Part 2 (8 pts) — multiclass margin radius $\varepsilon<M/(2L_z)$

**Question.** Multiclass: logits $z_1,\dots,z_K$, $\hat y=\arg\max_j z_j(x)$ unique, each logit is $L_z$-Lipschitz in $\ell_2$, margin $M(x)=z_{\hat y}(x)-\max_{j\ne\hat y}z_j(x)>0$. Derive and prove a certified radius (strict inequality) so that the prediction stays $\hat y$ for all $\|\delta\|_2\le\varepsilon$.

**Write.**

1. Fix $\|\delta\|_2\le\varepsilon$. Lipschitz $|z_j(x+\delta)-z_j(x)|\le L_z\|\delta\|$ means $z_{\hat y}(x+\delta)\ge z_{\hat y}(x)-L_z\|\delta\|$ and, for $j\ne\hat y$, $z_j(x+\delta)\le z_j(x)+L_z\|\delta\|$ (from $|u|\le c\iff-c\le u\le c$).

2. Subtract (lower bound for the leader minus upper bound for the challenger): $z_{\hat y}(x+\delta)-z_j(x+\delta)\ge z_{\hat y}(x)-z_j(x)-2L_z\|\delta\|$. By definition of $M$, $z_{\hat y}(x)-z_j(x)\ge M$ for all $j\ne\hat y$. So $z_{\hat y}(x+\delta)-z_j(x+\delta)\ge M-2L_z\varepsilon$ (the factor 2: leader drops by $\le L_z\|\delta\|$, challenger rises by $\le L_z\|\delta\|$).

3. If $\varepsilon<M/(2L_z)$ then $M-2L_z\varepsilon>0$, so $z_{\hat y}(x+\delta)>z_j(x+\delta)$ for every $j\ne\hat y$ and every $\|\delta\|\le\varepsilon$: $\hat y$ is the unique arg max.

4. Strictness/tie: at $\varepsilon=M/(2L_z)$ the lower bound is $0$, so a tie is possible. Tightness of the constant 2: $d=1$, $K=2$, $z_1=L_zx$, $z_2=-L_zx$, $x=a>0$: $M=2L_za$, and $\delta=-a$ ($\|\delta\|=M/(2L_z)$) gives $z_1=z_2=0$; beyond it the prediction flips.

5. Remark (not needed): if the whole vector $z$ is $L$-Lipschitz in $\ell_2$, then $|u-v|\le\sqrt2\sqrt{u^2+v^2}\le\sqrt2L\|\delta\|$ for the two logit changes, giving $M/(\sqrt2L)$; with per-logit constants only, $M/(2L_z)$.

**Answer.** Certified radius $\varepsilon<M(x)/(2L_z)$ (strict): then $z_{\hat y}(x+\delta)-z_j(x+\delta)\ge M-2L_z\varepsilon>0$ for all $j\ne\hat y$, $\|\delta\|_2\le\varepsilon$. The constant $2$ cannot be improved under per-logit Lipschitz assumptions.

### Part 3 (6 pts) — interval-style bounds certify $\hat y$

**Question.** Suppose that for every $\|\delta\|_2\le\varepsilon$: $z_{\hat y}(x+\delta)\ge\underline{z}_{\hat y}$ and $z_j(x+\delta)\le\overline{z}_j$ for $j\ne\hat y$. Prove that $\underline{z}_{\hat y}>\max_{j\ne\hat y}\overline{z}_j$ certifies $\hat y$ on the whole region. Explain why failing the inequality does not mean the classifier is non-robust, and discuss tightness of the bounds versus strength of the certificate.

**Write.**

1. Fix $\|\delta\|_2\le\varepsilon$ and $j\ne\hat y$. Chain: $z_{\hat y}(x+\delta)\ge\underline z_{\hat y}$ (given lower bound) $>\max_{k\ne\hat y}\overline z_k$ (hypothesis) $\ge\overline z_j$ (a max dominates each member) $\ge z_j(x+\delta)$ (given upper bound).

2. So $z_{\hat y}(x+\delta)>z_j(x+\delta)$ for all $j\ne\hat y$ and all $\delta$ in the region: the prediction is $\hat y$ throughout (certified). Nothing is assumed about the form of $z$; only validity of the bounds.

3. **Failure is inconclusive:** the winner's worst case and a loser's best case may occur at different $\delta$. Example: $d=1$, $x=0$, $\varepsilon=1$, $z_1=1+x$, $z_2=x$: true margin $z_1-z_2\equiv1>0$ (robust), but valid tight independent bounds are $\underline z_1=0$ (at $x=-1$), $\overline z_2=1$ (at $x=1$), and $0>1$ is false. Bounding $z_1-z_2$ directly (lower bound $1>0$) would certify.

4. **Tightness vs strength:** any *valid* bounds (even loose) give a sound certificate. Tighter valid bounds (larger $\underline z_{\hat y}$, smaller $\overline z_j$) make $\underline z_{\hat y}>\max\overline z_j$ easier, so more inputs/larger radii are certified ($\varepsilon_{\rm cert}=\sup\{\varepsilon:\text{test holds}\}$); loose bounds (interval arithmetic) are cheap but certify little; tight ones (linear relaxations, exact MILP) cost more computation. Part 2 is the special case $\underline z_{\hat y}=z_{\hat y}(x)-L_z\varepsilon$, $\overline z_j=z_j(x)+L_z\varepsilon$ (the test becomes $M>2L_z\varepsilon$). Bounds that are not valid (e.g. from attack sampling) would make false certificates.

5. Equality $\underline z_{\hat y}=\max\overline z_j$ gives only $\ge$ in the chain: a tie is possible, so the inequality must be strict.

**Answer.** $\underline z_{\hat y}>\max_{j\ne\hat y}\overline z_j\Rightarrow z_{\hat y}(x+\delta)>z_j(x+\delta)$ $\forall j\ne\hat y,\ \|\delta\|_2\le\varepsilon$. Failing the test is inconclusive (bounds can be loose / dependency problem: $z=(1+x,x)$ on $[-1,1]$); tighter valid bounds certify strictly more, loose valid bounds stay sound.

## Problem 2. Adversarial Training and Robust Risk (20 points)

Fix $\varepsilon\ge0$. For each $\theta$ and label $y$ the loss $x\mapsto\ell(\theta,x,y)$ is continuous (so its maximum on every closed ball is attained); the random variables inside the expectations are measurable and integrable. Adversarial training solves $\min_\theta\mathbb{E}_{(x,y)\sim D}\big[\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\big]$. Standard risk $R(\theta)=\mathbb{E}[\ell(\theta,x,y)]$, robust risk $R_{\rm rob}(\theta)=\mathbb{E}\big[\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\big]$.

### Part 1 (7 pts) — $R_{\rm rob}\ge R$ and $0\le R_{\rm rob}-R\le L_\ell\varepsilon$

**Question.** Prove $R_{\rm rob}(\theta)\ge R(\theta)$. If the loss is $L_\ell$-Lipschitz in the input (uniformly in the relevant inputs and labels), prove $0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon$ and explain what this says about standard versus robust risk.

**Write.**

1. Let $m_\theta(x,y)=\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)$ (exists by continuity on the compact ball). $\delta=0$ is feasible ($\|0\|\le\varepsilon$ since $\varepsilon\ge0$), and a max is at least the value at any feasible point: $m_\theta(x,y)\ge\ell(\theta,x,y)$.

2. Monotonicity of expectation: if $U\le V$ a.s., both integrable, then $\mathbb{E}[V-U]\ge0$ (integral of a non-negative function) and $=\mathbb{E}V-\mathbb{E}U$ (linearity). With $U=\ell$, $V=m_\theta$: $R_{\rm rob}(\theta)\ge R(\theta)$, i.e. $R_{\rm rob}-R\ge0$.

3. Lipschitz: for every $\|\delta\|\le\varepsilon$, $\ell(\theta,x+\delta,y)\le\ell(\theta,x,y)+|\ell(\theta,x+\delta,y)-\ell(\theta,x,y)|\le\ell(\theta,x,y)+L_\ell\|\delta\|\le\ell(\theta,x,y)+L_\ell\varepsilon$. An upper bound valid for every feasible $\delta$ holds for the maximizer: $m_\theta(x,y)\le\ell(\theta,x,y)+L_\ell\varepsilon$ ($L_\ell$ uniform in $(x,y)$).

4. Expectation again (monotone, $\mathbb{E}c=c$): $R_{\rm rob}(\theta)\le R(\theta)+L_\ell\varepsilon$. Together: $0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon$.

5. **Meaning:** $R\le R_{\rm rob}\le R+L_\ell\varepsilon$: robust risk upper-bounds standard risk (small robust risk $\Rightarrow$ small standard risk); the price of robustness is at most $L_\ell\varepsilon$ (small for smooth losses/small $\varepsilon$; a large gap signals input sensitivity). Tight: $\ell(x)=a^\top x$, $\|a\|=L_\ell$ gives $\max=\ell+\varepsilon L_\ell$. For deep nets $L_\ell$ is huge, so the bound is loose; for the 0–1 loss no finite $L_\ell$ exists and the gap can be $\approx1$ (mass near the boundary).

**Answer.** $0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon$ (lower: $\delta=0$ feasible; upper: Lipschitz; both preserved by expectation). Standard risk lower-bounds robust risk and they differ by at most $L_\ell\varepsilon$ (attained by linear losses).

### Part 2 (7 pts) — first-order inner maximum $\ell+\varepsilon\|\nabla\ell\|$

**Question.** Assume $\ell$ is $C^2$ in the input near $x$ and use $\ell(\theta,x+\delta,y)\approx\ell(\theta,x,y)+\nabla_x\ell(\theta,x,y)^\top\delta$. Using Cauchy–Schwarz derive $\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\approx\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2$ and identify a perturbation attaining the maximum of the first-order approximation when $\nabla_x\ell\ne0$.

**Write.**

1. Set $g=\nabla_x\ell(\theta,x,y)$. First-order model: $\ell(x+\delta)\approx\ell(x)+g^\top\delta$. Maximize $g^\top\delta$ over $\|\delta\|_2\le\varepsilon$.

2. Cauchy–Schwarz (proof: if $g,\delta\ne0$: $0\le\|\,\|\delta\|g-\|g\|\delta\|^2=2\|g\|\|\delta\|(\|g\|\|\delta\|-g^\top\delta)$; if $g=0$ or $\delta=0$ both sides are $0$; equality iff $\|\delta\|g=\|g\|\delta$, i.e. $\delta$ a non-negative multiple of $g$): $g^\top\delta\le\|g\|\|\delta\|\le\varepsilon\|g\|$ for all feasible $\delta$.

3. Attained: if $g\ne0$ take $\delta^*=\varepsilon g/\|g\|_2$; $\|\delta^*\|=\varepsilon$ (feasible) and $g^\top\delta^*=\varepsilon\|g\|^2/\|g\|=\varepsilon\|g\|$. So $\max_{\|\delta\|\le\varepsilon}[\ell+g^\top\delta]=\ell+\varepsilon\|g\|_2$; for $\varepsilon>0$ the maximizer is unique (equality forces $\|\delta\|=\varepsilon$ and $\delta\parallel g$ positively). If $g=0$ the model is constant: max $=\ell=\ell+\varepsilon\cdot0$, any $\delta$ attains it.

4. **How approximate:** with $\varphi(t)=\ell(x+t\delta)$, integration by parts gives $\varphi(1)=\varphi(0)+\varphi'(0)+\int_0^1(1-t)\varphi''(t)dt$ and $\varphi''(t)=\delta^\top H(x+t\delta)\delta$. If $\Lambda=\sup_{\rm ball}\|H\|_{\rm op}$ (finite: $H$ continuous on a compact ball inside the $C^2$ region), then $|\ell(x+\delta)-\ell(x)-g^\top\delta|\le\tfrac12\Lambda\varepsilon^2$.

5. Hence for the true max $m$: upper $m\le\ell+\varepsilon\|g\|+\tfrac12\Lambda\varepsilon^2$ (bound each $\delta$, use step 2); lower $m\ge\ell(x+\delta^*)\ge\ell+\varepsilon\|g\|-\tfrac12\Lambda\varepsilon^2$. So $|m-(\ell+\varepsilon\|g\|)|\le\tfrac12\Lambda\varepsilon^2$: exact to first order, not exactly equal.

**Answer.** $\max_{\|\delta\|_2\le\varepsilon}\ell(x+\delta)\approx\ell(x)+\varepsilon\|\nabla_x\ell\|_2$ (error $\le\tfrac12\Lambda\varepsilon^2$), attained by the first-order model at $\delta^*=\varepsilon\,\nabla_x\ell/\|\nabla_x\ell\|_2$ (unique for $\varepsilon>0$, $\nabla_x\ell\ne0$).

### Part 3 (6 pts) — AT $\approx$ gradient-norm regularization; its limitation

**Question.** Using part 2, show adversarial training is approximately $\min_\theta\mathbb{E}_{(x,y)\sim D}[\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2]$. Explain mathematically why the extra term penalizes local input sensitivity, and discuss one important limitation: when do higher-order Taylor terms become significant?

**Write.**

1. From 2.2, pointwise $\max_{\|\delta\|\le\varepsilon}\ell(x+\delta)=\ell(x)+\varepsilon\|\nabla_x\ell\|_2+r$, $|r|\le\tfrac12\Lambda\varepsilon^2$. Take expectation (linearity; integrability assumed): $R_{\rm rob}(\theta)=R(\theta)+\varepsilon\,\mathbb{E}\|\nabla_x\ell\|_2+\mathbb{E}r$, $|\mathbb{E}r|\le\tfrac12\Lambda\varepsilon^2$. Dropping $\mathbb{E}r$: $\min_\theta R_{\rm rob}\approx\min_\theta\mathbb{E}[\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2]$.

2. **Why it penalizes sensitivity:** $\nabla_x\ell^\top u$ is the rate of change of the loss along the unit direction $u$; by Cauchy–Schwarz $\max_{\|u\|=1}\nabla_x\ell^\top u=\|\nabla_x\ell\|_2$ (at $u=\nabla_x\ell/\|\nabla_x\ell\|$). So $\|\nabla_x\ell\|_2$ is the steepest local rate of loss increase, and an $\varepsilon$-move in the worst direction raises the loss by $\approx\varepsilon\|\nabla_x\ell\|$. Minimizing it flattens the loss around data points (local Lipschitz constant). For cross-entropy $\nabla_x\ell=J_z(x)^\top(p-e_y)$: small when the Jacobian is small or the prediction is confidently correct.

3. **Limitation (higher-order terms):** the dropped remainder can be as large as $\tfrac12\Lambda\varepsilon^2$; it is comparable to the kept term $\varepsilon\|g\|$ when $\varepsilon\gtrsim2\|g\|/\Lambda$, i.e. for large $\varepsilon$ or large curvature $\Lambda$, especially where $\|g\|$ is small. Example: $\ell(z)=\tfrac\Lambda2z^2$ at $x=0$: $g=0$, penalty $0$, but true worst case $=\tfrac\Lambda2\varepsilon^2$ ($\Lambda=10^4$, $\varepsilon=0.1$: $50$).

4. Related: ReLU networks are piecewise linear (zero Hessian inside a region) but have kinks, so the $C^2$ assumption fails and the ball can cross regions where the gradient jumps; the loss is also curved through the softmax. Gradient masking (saturated softmax) can make $\|\nabla_x\ell\|\approx0$ at data points without flattening the loss on the ball. For convex $\ell$ the tangent plane under-estimates, so the regularized objective $\le R_{\rm rob}$.

**Answer.** $R_{\rm rob}(\theta)=R(\theta)+\varepsilon\mathbb{E}\|\nabla_x\ell\|_2+O(\varepsilon^2)$, so AT $\approx\min_\theta\mathbb{E}[\ell+\varepsilon\|\nabla_x\ell\|_2]$ (input-gradient-norm regularizer: $\|\nabla_x\ell\|_2$ = steepest local rate of loss increase). Limitation: the neglected curvature term (up to $\tfrac12\Lambda\varepsilon^2$) matters for large $\varepsilon$/high curvature/kinks inside the ball, even when $\nabla_x\ell=0$.

## Problem 3. ZOO and Coordinate Finite Differences (25 points)

Classifier $F:\mathbb{R}^d\to[0,1]^K$, $K\ge3$; one query at $x$ returns the whole vector $F(x)$. With hidden logits $z_1,\dots,z_K$, $[F(x)]_j=e^{z_j(x)}/\sum_{k}e^{z_k(x)}$. For target class $t$ and confidence $\kappa\ge0$ the ZOO loss is
$$f(x,t)=\max\Big\{\max_{j\ne t}\big(\log[F(x)]_j-\log[F(x)]_t\big),\,-\kappa\Big\}.$$

### Part 1 (5 pts) — f in terms of logits

**Question.** Express $f(x,t)$ in terms of the logits. Characterize when $f(x,t)=-\kappa$ using the gaps $z_t(x)-z_j(x)$, $j\ne t$.

**Write.**

1. $[F]_j=e^{z_j}/Z$, $Z=\sum_ke^{z_k}>0$, so $\log[F]_j=z_j-\log Z$ (all probabilities $>0$).

2. Hence $\log[F]_j-\log[F]_t=(z_j-\log Z)-(z_t-\log Z)=z_j-z_t$: the normalizer $\log Z$ is the same for every class and cancels.

3. So $f(x,t)=\max\{\max_{j\ne t}(z_j(x)-z_t(x)),-\kappa\}$.

4. For reals, $\max\{a,b\}=b\iff a\le b$. With $a=\max_{j\ne t}(z_j-z_t)$, $b=-\kappa$: $f=-\kappa\iff\max_{j\ne t}(z_j-z_t)\le-\kappa\iff z_j-z_t\le-\kappa\ \forall j\ne t$ (a finite max is $\le c$ iff each term is) $\iff z_t(x)-z_j(x)\ge\kappa\ \forall j\ne t$. Otherwise $f=\max_{j\ne t}(z_j-z_t)>-\kappa$; always $f\ge-\kappa$. Boundary $z_t-z_j=\kappa$ is included.

5. Reading: $f=-\kappa$ iff target beats every other logit by $\ge\kappa$ ($\kappa=0$: $t$ is a weak arg max, ties allowed).

**Answer.** $f(x,t)=\max\{\max_{j\ne t}(z_j-z_t),-\kappa\}$ and $f(x,t)=-\kappa\iff z_t(x)-z_j(x)\ge\kappa$ for all $j\ne t$.

### Part 2(i) (5 pts) — smooth expression and Taylor expansion at $\pm h$

**Question.** On the segment $x+se_i$, $|s|\le h$, assume the same $j^\star\ne t$ uniquely attains the inner maximum and its value stays strictly above $-\kappa$; assume $s\mapsto(z_{j^\star}-z_t)(x+se_i)$ is $C^3$ with $|\text{third derivative}|\le B$ on $[-h,h]$. Identify the smooth expression for $f(x+se_i,t)$ on this segment and expand it at $s=h$ and $s=-h$ about $s=0$.

**Write.**

1. Put $\varphi(s)=(z_{j^\star}-z_t)(x+se_i)$, $|s|\le h$. For such $s$ the inner max $\max_{j\ne t}(z_j-z_t)(x+se_i)$ equals $\varphi(s)$ ($j^\star$ attains it) and $\varphi(s)>-\kappa$, so $f(x+se_i,t)=\max\{\varphi(s),-\kappa\}=\varphi(s)$ (max of $a>b$ is $a$).

2. Since $f(x+se_i,t)=\varphi(s)$ on an interval around $0$, $\frac{f(x+se_i,t)-f(x,t)}{s}=\frac{\varphi(s)-\varphi(0)}{s}\to\varphi'(0)$: $\partial f/\partial x_i(x,t)=\varphi'(0)$.

3. Taylor with Lagrange remainder (order 2; needs $\varphi\in C^3$ on the interval, given): for $|s|\le h$ there is $\xi$ strictly between $0$ and $s$ with $\varphi(s)=\varphi(0)+s\varphi'(0)+\tfrac{s^2}{2}\varphi''(0)+\tfrac{s^3}{6}\varphi'''(\xi)$.

4. At $s=h$: $\varphi(h)=\varphi(0)+h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)+\tfrac{h^3}{6}\varphi'''(\xi_+)$, $\xi_+\in(0,h)$. At $s=-h$: $\varphi(-h)=\varphi(0)-h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)-\tfrac{h^3}{6}\varphi'''(\xi_-)$, $\xi_-\in(-h,0)$ (signs from $(-h)^1,(-h)^3$). Both remainders have $|\cdot|\le Bh^3/6$.

**Answer.** $f(x+se_i,t)=\varphi(s)=(z_{j^\star}-z_t)(x+se_i)$ on $|s|\le h$, $\partial_{x_i}f(x,t)=\varphi'(0)$, and $\varphi(\pm h)=\varphi(0)\pm h\varphi'(0)+\tfrac{h^2}2\varphi''(0)\pm\tfrac{h^3}{6}\varphi'''(\xi_\pm)$.

### Part 2(ii) (7 pts) — $|\hat g_i-\partial_if|\le Bh^2/6$, and $2d$ queries

**Question.** Bound $\big|\hat g_i-\partial f(x,t)/\partial x_i\big|\le c_0Bh^2$ with an explicit $c_0$ for $\hat g_i=\dfrac{f(x+he_i,t)-f(x-he_i,t)}{2h}$. Count the queries to estimate all $d$ coordinates.

**Write.**

1. Subtract the expansions of 3.2(i): $\varphi(0)$ and $\tfrac{h^2}{2}\varphi''(0)$ cancel (same sign in both), odd terms add: $\varphi(h)-\varphi(-h)=2h\varphi'(0)+\tfrac{h^3}{6}[\varphi'''(\xi_+)+\varphi'''(\xi_-)]$.

2. Since $f(x\pm he_i,t)=\varphi(\pm h)$: $\hat g_i=\dfrac{\varphi(h)-\varphi(-h)}{2h}=\varphi'(0)+\tfrac{h^2}{12}[\varphi'''(\xi_+)+\varphi'''(\xi_-)]$.

3. Triangle inequality and $|\varphi'''|\le B$ on $[-h,h]$: $|\hat g_i-\partial_{x_i}f(x,t)|\le\tfrac{h^2}{12}(B+B)=\tfrac{Bh^2}{6}$ (equivalently $(Bh^3/6+Bh^3/6)/(2h)$). So $c_0=1/6$.

4. Optimality: $\varphi(s)=\tfrac B6s^3$ has $\varphi'''\equiv B$, $\varphi'(0)=0$, $\hat g=\frac{Bh^3/6+Bh^3/6}{2h}=\tfrac{Bh^2}{6}$: the constant cannot be lowered.

5. Queries: $\hat g_i$ needs $f(x+he_i,t)$ and $f(x-he_i,t)$, one query of $F$ each; the $2d$ points are distinct and $f(x)$ is not needed: $2d$ queries for all $d$ coordinates (hypotheses assumed for every $i$; then $\|\hat g-\nabla f\|_\infty\le Bh^2/6$).

**Answer.** $|\hat g_i-\partial_{x_i}f(x,t)|\le\tfrac16Bh^2$ ($c_0=\tfrac16$, attained by $\varphi=\tfrac B6s^3$); all $d$ coordinates cost $2d$ queries.

### Part 3 (8 pts) — the kink example

**Question.** One-dimensional, three-class, $t=1$, $z_1(x)=0$, $z_2(x)=1+x$, $z_3(x)=1-2x$. Find the one-sided derivatives of $f(x,1)$ at $x=0$. Evaluate $\hat g_1$ at zero and explain what its limit as $h\downarrow0$ says about differentiability.

**Write.**

1. $t=1$: $z_2-z_1=1+x$, $z_3-z_1=1-2x$, so $f(x,1)=\max\{1+x,1-2x,-\kappa\}$. Since $\max\{x,-2x\}\ge0$ ($x$ if $x\ge0$, $-2x>0$ if $x<0$): $\max\{1+x,1-2x\}=1+\max\{x,-2x\}\ge1>0\ge-\kappa$ for all real $x$ and all $\kappa\ge0$, so the clip never acts: $f(x,1)=1+x$ for $x\ge0$, $f(x,1)=1-2x$ for $x\le0$; $f(0,1)=1$.

2. Right derivative: $s>0$: $\frac{f(s)-f(0)}{s}=\frac{1+s-1}{s}=1\Rightarrow f'_+(0)=1$. Left derivative: $s<0$: $\frac{f(s)-f(0)}{s}=\frac{1-2s-1}{s}=-2\Rightarrow f'_-(0)=-2$. They differ, so $f(\cdot,1)$ is not differentiable at $0$ (kink; $z_2=z_3=1$ tie at $x=0$, so the unique-maximizer hypothesis of Problem 3.2 fails).

3. For any $h>0$: $f(h)=1+h$, $f(-h)=1-2(-h)=1+2h$. So $\hat g_1(h)=\frac{(1+h)-(1+2h)}{2h}=-\tfrac12$, for every $h>0$ and every $\kappa\ge0$.

4. Limit: $\lim_{h\downarrow0}\hat g_1=-\tfrac12$. Reason: $\hat g(h)=\tfrac12\big[\frac{f(h)-f(0)}{h}+\frac{f(0)-f(-h)}{h}\big]\to\tfrac12(f'_+(0)+f'_-(0))=\tfrac12(1-2)=-\tfrac12$.

5. Interpretation: the symmetric-difference limit exists although $f$ is not differentiable; it is the average of the one-sided slopes, equal to neither ($-2<-\tfrac12<1$). So existence of the central-difference limit does not imply differentiability (that needs $f'_+=f'_-$), and the $O(h^2)$ bound of 3.2 does not apply. $f$ is convex (max of affine), $x=0$ is its global minimizer ($f\ge1$), $\partial f(0)=[-2,1]\ni-\tfrac12$, but $\hat g=-\tfrac12\ne0$: a ZOO step $x\leftarrow x-\eta\hat g$ leaves the minimizer.

**Answer.** $f(x,1)=\max\{1+x,1-2x\}$; $f'_+(0)=1$, $f'_-(0)=-2$; $\hat g_1(h)=-\tfrac12$ for all $h>0$, so $\lim_{h\downarrow0}\hat g_1=-\tfrac12=\tfrac12(f'_++f'_-)$: the limit exists but $f$ is not differentiable at $0$ and $-\tfrac12$ is not a one-sided derivative.

## Problem 4. Black-Box Gradient Estimation with NES (35 points)

A black box returns a scalar score $S(w)$ for any $w\in\mathbb{R}^d$; $S$ is measurable with $|S(w)|\le A(1+\|w\|_2)^q$ ($A>0$, $q\ge0$). Fix $\sigma>0$ and write $w=x+\sigma\xi$, $\xi\sim\mathcal N(0,I_d)$, i.e. $w\mid x\sim\mathcal N(x,\sigma^2I_d)$ with density $\pi(w\mid x)$. The smoothed score is $J(x)=\mathbb{E}_{\pi(w\mid x)}[S(w)]$.

### Part 1(i) (4 pts) — $J$ as an integral and $\nabla_x\log\pi$

**Question.** Write $J(x)$ as an integral and compute $\nabla_x\log\pi(w\mid x)$.

**Write.**

1. $\pi(w\mid x)=(2\pi\sigma^2)^{-d/2}\exp(-\|w-x\|^2/(2\sigma^2))$ and $J(x)=\int_{\mathbb{R}^d}S(w)\pi(w\mid x)\,dw$. Finite: $|S|\pi\le A(1+\|w\|)^q\pi$ and $\mathbb{E}(1+\|x+\sigma\xi\|)^q<\infty$ (Gaussian moments).

2. $\log\pi(w\mid x)=-\tfrac d2\log(2\pi\sigma^2)-\frac1{2\sigma^2}\sum_k(w_k-x_k)^2$; only the $k$-th term depends on $x_k$, $\partial_{x_k}[-\frac{(w_k-x_k)^2}{2\sigma^2}]=\frac{w_k-x_k}{\sigma^2}$ (chain rule). So $\nabla_x\log\pi=\frac{w-x}{\sigma^2}$ and $\nabla_x\pi=\pi\nabla_x\log\pi=\pi\frac{w-x}{\sigma^2}$.

**Answer.** $J(x)=\int S(w)(2\pi\sigma^2)^{-d/2}e^{-\|w-x\|^2/(2\sigma^2)}dw$; $\nabla_x\log\pi(w\mid x)=(w-x)/\sigma^2$.

### Part 1(ii) (10 pts) — $\nabla J=\mathbb{E}[S(x+\sigma\xi)\xi]/\sigma$ and the domination proof

**Question.** Use $\nabla_x\pi=\pi\nabla_x\log\pi$ and $w=x+\sigma\xi$ to express $\nabla_xJ(x)$ as an expectation over $\xi$, and justify differentiating under the integral (hint: choose $\rho>\|x\|$, a uniform bound for $\|u\|\le\rho$, dominated convergence on the difference quotients).

**Write.**

1. **Formal step.** $\nabla_xJ=\int S(w)\nabla_x\pi\,dw=\int S(w)\pi(w\mid x)\frac{w-x}{\sigma^2}dw=\mathbb{E}_{w}[S(w)\frac{w-x}{\sigma^2}]$. Substitute $w=x+\sigma\xi$ ($\mathbb{E}_wh(w)=\mathbb{E}_\xi h(x+\sigma\xi)$, $w-x=\sigma\xi$): $\nabla_xJ(x)=\frac1\sigma\mathbb{E}_{\xi\sim\mathcal N(0,I)}[S(x+\sigma\xi)\xi]$. It remains to justify differentiating under the integral.

2. **Setup.** Fix $x$, coordinate $k$, $\rho>\|x\|$, $t_0=\rho-\|x\|>0$. For $0<|t|\le t_0$, $\|x+te_k\|\le\rho$. Let $q_t(w)=S(w)\frac{\pi(w\mid x+te_k)-\pi(w\mid x)}{t}$, so $\frac{J(x+te_k)-J(x)}{t}=\int q_t\,dw$ ($J$ finite). Pointwise $q_t(w)\to S(w)\partial_{u_k}\pi(w\mid x)$ since $u\mapsto\pi(w\mid u)$ is smooth.

3. **Mean-value theorem** (1-D, applied to $s\mapsto\pi(w\mid x+se_k)$, differentiable): $\exists\tau\in(0,1)$ with $\pi(w\mid x+te_k)-\pi(w\mid x)=t\,\partial_{u_k}\pi(w\mid u^*)$, $u^*=x+\tau te_k$, $\|u^*\|\le\rho$. So $|q_t(w)|\le\sup_{\|u\|\le\rho}\|S(w)\nabla_u\pi(w\mid u)\|_2$ (as $|\partial_k\pi|\le\|\nabla\pi\|$).

4. **Uniform bound.** For $\|u\|\le\rho$: $\|S(w)\nabla_u\pi(w\mid u)\|=|S(w)|(2\pi\sigma^2)^{-d/2}e^{-\|w-u\|^2/(2\sigma^2)}\|w-u\|/\sigma^2$ (by part (i)). (a) $|S(w)|\le A(1+\|w\|)^q$. (b) $\|w-u\|\le\|w\|+\rho\le\max(1,\rho)(1+\|w\|)$ (triangle inequality; if $\rho\ge1$, $\|w\|+\rho\le\rho\|w\|+\rho$; if $\rho<1$, $\le\|w\|+1$). (c) $\|w\|\le\|w-u\|+\|u\|$ and $(a+b)^2\le2a^2+2b^2$ give $\|w\|^2\le2\|w-u\|^2+2\rho^2$, i.e. $\|w-u\|^2\ge\frac{\|w\|^2}{2}-\rho^2$, hence $e^{-\|w-u\|^2/(2\sigma^2)}\le e^{\rho^2/(2\sigma^2)}e^{-\|w\|^2/(4\sigma^2)}$.

5. Multiplying (a),(b),(c): $\|S(w)\nabla_u\pi(w\mid u)\|\le C_\rho(1+\|w\|)^{q+1}e^{-\|w\|^2/(4\sigma^2)}=:G(w)$ with $C_\rho=\dfrac{A\max(1,\rho)\,e^{\rho^2/(2\sigma^2)}}{(2\pi)^{d/2}\sigma^{d+2}}$, independent of $u$ and $w$. Hence $|q_t(w)|\le G(w)$ for all $0<|t|\le t_0$.

6. **$G$ is integrable:** $e^{-\|w\|^2/(4\sigma^2)}=(4\pi\sigma^2)^{d/2}\times$ density of $\mathcal N(0,2\sigma^2I)$, so $\int G=C_\rho(4\pi\sigma^2)^{d/2}\mathbb{E}(1+\|W\|)^{q+1}<\infty$ (Gaussian vectors have all moments; in polar coordinates $\int_0^\infty r^{d-1}(1+r)^{q+1}e^{-r^2/(4\sigma^2)}dr<\infty$, polynomial $\times$ Gaussian).

7. **Dominated convergence** (if $q_n\to q$ pointwise, $q_n$ measurable, $|q_n|\le G\in L^1$, then $\int q_n\to\int q$): for any sequence $t_n\to0$, $q_{t_n}$ is measurable, converges pointwise (step 2) and is dominated by $G$. So $\partial_kJ(x)=\lim\int q_{t_n}=\int S\,\partial_{u_k}\pi(w\mid x)\,dw$, for every $k$ and every $x$ (choose $\rho>\|x\|$): the swap in step 1 is justified.

8. Continuity: for $\|u\|<\rho$ the same $G$ dominates $S\,\partial_k\pi(\cdot\mid u)$, which is continuous in $u$; by dominated convergence $\partial_kJ$ is continuous, so $J\in C^1$ and $\nabla J$ is the gradient. (Only measurability and polynomial growth of $S$ were used — no continuity.)

**Answer.** $\nabla_xJ(x)=\dfrac1\sigma\mathbb{E}_{\xi\sim\mathcal N(0,I_d)}[S(x+\sigma\xi)\,\xi]$, justified by dominated convergence with dominator $G(w)=C_\rho(1+\|w\|)^{q+1}e^{-\|w\|^2/(4\sigma^2)}$, $C_\rho=A\max(1,\rho)e^{\rho^2/(2\sigma^2)}/((2\pi)^{d/2}\sigma^{d+2})$.

### Part 2 (7 pts) — antithetic estimator, unbiased, n = 2m queries

**Question.** For even $n=2m$ draw $\xi_1,\dots,\xi_m$ iid $\mathcal N(0,I_d)$ and use their negatives as antithetic directions. From part 1 construct $\hat g_{\rm NES}(x)$, prove it is unbiased for $\nabla_xJ(x)$ and give its query count.

**Write.**

1. Apply part 1 to the symmetric population $\xi_1,\dots,\xi_m,-\xi_1,\dots,-\xi_m$ ($n=2m$): $\hat g_{\rm NES}(x)=\frac1{n\sigma}\sum_{i=1}^m[\xi_iS(x+\sigma\xi_i)+(-\xi_i)S(x-\sigma\xi_i)]=\dfrac1{2m\sigma}\sum_{i=1}^m\xi_i\big[S(x+\sigma\xi_i)-S(x-\sigma\xi_i)\big]$.

2. All expectations are finite: $\|S(x\pm\sigma\xi)\xi\|\le A(1+\|x\|+\sigma\|\xi\|)^q\|\xi\|$, a polynomial in $\|\xi\|$ (Gaussian moments), so linearity applies.

3. By part 1(ii): $\mathbb{E}[\xi S(x+\sigma\xi)]=\sigma\nabla_xJ(x)$. Symmetry: $\eta=-\xi\sim\mathcal N(0,I)$ (density depends on $\|\xi\|$ only), so $\mathbb{E}[\xi S(x-\sigma\xi)]=\mathbb{E}[(-\eta)S(x+\sigma\eta)]=-\sigma\nabla_xJ(x)$.

4. Each pair has mean $\sigma\nabla J-(-\sigma\nabla J)=2\sigma\nabla_xJ(x)$; the $m$ pairs are identically distributed, so $\mathbb{E}\hat g_{\rm NES}=\frac{1}{2m\sigma}\cdot m\cdot2\sigma\nabla_xJ=\nabla_xJ(x)$ (unbiased for $\nabla J$, not $\nabla S$).

5. Queries: points $x\pm\sigma\xi_i$, $i\le m$: $2m=n$ evaluations of $S$ ($S(x)$ not needed).

**Answer.** $\hat g_{\rm NES}(x)=\frac1{2m\sigma}\sum_{i=1}^m\xi_i[S(x+\sigma\xi_i)-S(x-\sigma\xi_i)]$, $\mathbb{E}\hat g_{\rm NES}=\nabla_xJ(x)$, using $n=2m$ queries.

### Part 3(i) (5 pts) — $S(w)=w_1^3$: $Z_i$, $\nabla S(0)$, $\mathbb{E}[Z_i]$

**Question.** For $S(w)=w_1^3$ write $\hat g_{\rm NES}(0)=\frac1m\sum_iZ_i$ with $Z_i$ one antithetic pair's term before averaging. Compute $\nabla S(0)$ and $\mathbb{E}[Z_i]$.

**Write.**

1. $S(w)=w_1^3\Rightarrow\nabla S(w)=(3w_1^2,0,\dots,0)$, so $\nabla S(0)=0$.

2. $\hat g_{\rm NES}(0)=\frac1{2m\sigma}\sum_i\xi_i[S(\sigma\xi_i)-S(-\sigma\xi_i)]=\frac1m\sum_iZ_i$ with $Z_i=\frac1{2\sigma}\xi_i[S(\sigma\xi_i)-S(-\sigma\xi_i)]$. Cubes are odd: $S(\sigma\xi_i)=\sigma^3\xi_{i1}^3$, $S(-\sigma\xi_i)=-\sigma^3\xi_{i1}^3$, so $Z_i=\frac1{2\sigma}\xi_i\cdot2\sigma^3\xi_{i1}^3=\sigma^2\xi_{i1}^3\,\xi_i$.

3. Coordinate 1: $\mathbb{E}Z_{i,1}=\sigma^2\mathbb{E}\xi_{i1}^4=3\sigma^2$ ($\mathbb{E}V^4=3$). Coordinate $k\ge2$: $\xi_{i1},\xi_{ik}$ independent, $\mathbb{E}Z_{i,k}=\sigma^2\mathbb{E}[\xi_{i1}^3]\mathbb{E}[\xi_{ik}]=0$. So $\mathbb{E}Z_i=3\sigma^2e_1$.

4. Check: $J(x)=\mathbb{E}(x_1+\sigma\xi_1)^3=x_1^3+3\sigma^2x_1$ ($\mathbb{E}\xi_1=\mathbb{E}\xi_1^3=0$, $\mathbb{E}\xi_1^2=1$), so $\nabla J(0)=3\sigma^2e_1=\mathbb{E}Z_i$: unbiased for $\nabla J(0)$, with smoothing bias $3\sigma^2e_1$ relative to $\nabla S(0)=0$.

**Answer.** $\nabla S(0)=0$; $Z_i=\sigma^2\xi_{i1}^3\xi_i$; $\mathbb{E}[Z_i]=3\sigma^2e_1$ $(=\nabla J(0))$.

### Part 3(ii) (9 pts) — $\mathbb{E}\|\hat g-\nabla S(0)\|^2$ in $n,d,\sigma$

**Question.** Use the pair's second moment to derive $\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2$ in terms of $n,d,\sigma$ (using $\mathbb{E}V^4=3$, $\mathbb{E}V^6=15$, $\mathbb{E}V^8=105$). Which term remains as $n\to\infty$ at fixed $\sigma$?

**Write.**

1. Second moment: $\|Z\|^2=\sigma^4\xi_1^6\|\xi\|^2=\sigma^4\xi_1^6(\xi_1^2+\sum_{k\ge2}\xi_k^2)$. $\mathbb{E}\xi_1^8=105$; for $k\ge2$, $\xi_k\perp\xi_1$: $\mathbb{E}[\xi_1^6\xi_k^2]=\mathbb{E}\xi_1^6\,\mathbb{E}\xi_k^2=15\cdot1$. So $\mathbb{E}\|Z\|^2=\sigma^4(105+15(d-1))=\sigma^4(15d+90)$.

2. Let $\mu=\mathbb{E}Z=3\sigma^2e_1$ ($\|\mu\|^2=9\sigma^4$), $\hat g=\frac1m\sum Z_i$, $\nabla S(0)=0$. Expand $\|\hat g\|^2=\|\mu\|^2+2\mu^\top(\hat g-\mu)+\|\hat g-\mu\|^2$; cross term has mean $0$ ($\mathbb{E}\hat g=\mu$): $\mathbb{E}\|\hat g\|^2=\|\mu\|^2+\mathbb{E}\|\hat g-\mu\|^2$.

3. The $Z_i$ are independent (distinct $\xi_i$), so cross terms $\mathbb{E}[(Z_i-\mu)^\top(Z_j-\mu)]$, $i\ne j$, vanish: $\mathbb{E}\|\hat g-\mu\|^2=\frac1m\mathbb{E}\|Z-\mu\|^2=\frac1m(\mathbb{E}\|Z\|^2-\|\mu\|^2)$.

4. With $m=n/2$: $\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2=9\sigma^4+\frac2n[\sigma^4(15d+90)-9\sigma^4]=9\sigma^4+\frac{2\sigma^4}{n}(15d+81)=\sigma^4\big(9+\frac{30d+162}{n}\big)$.

5. As $n\to\infty$ at fixed $\sigma$ the second term $\to0$ but $9\sigma^4=\|\nabla J(0)-\nabla S(0)\|^2$ (squared smoothing bias $(3\sigma^2)^2$) remains; only $\sigma\to0$ removes it. (About $\nabla J(0)$ the error is the variance $\frac{2\sigma^4}{n}(15d+81)$ only.) Check $d=1,n=2$: $9+96=105=\mathbb{E}\xi^8$.

**Answer.** $\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2=9\sigma^4+\dfrac{2\sigma^4}{n}(15d+81)$; the term $9\sigma^4$ (squared smoothing bias) remains as $n\to\infty$.
