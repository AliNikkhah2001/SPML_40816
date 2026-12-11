# -*- coding: utf-8 -*-
"""Detailed walkthrough content, Problem 4 (NES black-box gradient estimation)."""

PROBLEM = {
    "id": "p4",
    "title": "Problem 4. Black-Box Gradient Estimation with NES",
    "points": "35",
    "prompt": r"""A black box returns a scalar score $S(w)$ for any $w\in\mathbb{R}^d$; $S$ is measurable with $|S(w)|\le A(1+\|w\|_2)^q$ ($A>0$, $q\ge0$). Fix $\sigma>0$ and write $w=x+\sigma\xi$, $\xi\sim\mathcal N(0,I_d)$, i.e. $w\mid x\sim\mathcal N(x,\sigma^2I_d)$ with density $\pi(w\mid x)$. The smoothed score is $J(x)=\mathbb{E}_{\pi(w\mid x)}[S(w)]$.""",
    "parts": [
        # ------------------------------------------------------------------ 4.1(i)
        {
            "n": "4.1i",
            "label": r"Part 1(i) (4 pts) — $J$ as an integral and $\nabla_x\log\pi$",
            "q": r"Write $J(x)$ as an integral and compute $\nabla_x\log\pi(w\mid x)$.",
            "think": r"""Just set up the objects that part (ii) will use: the Gaussian density written out, $J$ as an integral against it, and the gradient of the *log* of the density with respect to the **mean** $x$ (not with respect to $w$). The log makes the Gaussian's exponential into a quadratic, whose gradient is immediate.""",
            "notation": r"$\pi(w\mid x)=(2\pi\sigma^2)^{-d/2}\exp\!\big(-\|w-x\|_2^2/(2\sigma^2)\big)$; the variable of differentiation is $x$ (the mean), $w$ is the integration variable; $\nabla_x$ is the vector of partials $\partial/\partial x_k$.",
            "watch": r"$\nabla_x\log\pi$ points from $x$ *toward* $w$ (it is $(w-x)/\sigma^2$, positive sign), whereas $\nabla_w\log\pi=-(w-x)/\sigma^2$ has the opposite sign. Mixing up which variable you differentiate flips the sign of the final estimator.",
            "in_words": r"Moving the Gaussian's centre toward a sample $w$ makes $w$ more likely, and the log-likelihood increases fastest in the direction $w-x$, scaled by the inverse variance $1/\sigma^2$.",
            "example": r"""$d=1$, $\sigma=1$, $x=0$, $w=2$: $\log\pi=-\tfrac12\log(2\pi)-\tfrac12(w-x)^2$. Derivative in $x$: $(w-x)=2$. Check by finite differences: $\log\pi(2\mid0.01)-\log\pi(2\mid0)=-\tfrac12(1.99)^2+\tfrac12\cdot4=0.0200$ (actual: $-1.98005+2=0.01995$), divided by $0.01$ gives $\approx1.995\approx2$ ✓.""",
            "steps": [
                {
                    "title": "$J$ as an integral",
                    "body": r"""$$J(x)=\int_{\mathbb{R}^d}S(w)\,\pi(w\mid x)\,dw=\int_{\mathbb{R}^d}S(w)\,(2\pi\sigma^2)^{-d/2}e^{-\|w-x\|^2/(2\sigma^2)}\,dw .$$
It is finite: $|S|\pi\le A(1+\|w\|)^q\pi$, and $\int(1+\|w\|)^q\pi(w\mid x)dw=\mathbb{E}(1+\|x+\sigma\xi\|)^q<\infty$ because a Gaussian vector has finite moments of every order.""",
                    "why": r"Well-definedness is the first thing to check before differentiating anything: polynomial growth against Gaussian tails is what makes everything below work.",
                },
                {
                    "title": "Gradient of the log-density in $x$",
                    "body": r"""$$\log\pi(w\mid x)=-\tfrac d2\log(2\pi\sigma^2)-\frac{1}{2\sigma^2}\sum_{k=1}^d(w_k-x_k)^2 .$$
The first term does not depend on $x$. Differentiating the $k$-th term: $\partial_{x_k}\big[-\tfrac1{2\sigma^2}(w_k-x_k)^2\big]=\tfrac1{\sigma^2}(w_k-x_k)$ (chain rule, the derivative of $(w_k-x_k)$ in $x_k$ is $-1$). Therefore
$$\nabla_x\log\pi(w\mid x)=\frac{w-x}{\sigma^2}.$$""",
                    "why": r"Only the $k$-th summand contains $x_k$; all other summands are constants for $\partial_{x_k}$.",
                },
                {
                    "title": "The density itself (for later)",
                    "body": r"""Since $\nabla_x\pi=\pi\,\nabla_x\log\pi$ (derivative of $e^{\log\pi}$): $\ \nabla_x\pi(w\mid x)=\pi(w\mid x)\,\dfrac{w-x}{\sigma^2}$.""",
                    "why": r"This is the 'log-derivative trick' the handout cites in part (ii).",
                },
            ],
            "corner": r"""**$\sigma\to0$.** $\pi$ becomes a point mass, $J\to S$ and $\nabla_x\log\pi=(w-x)/\sigma^2$ blows up like $1/\sigma$ for typical $w-x=O(\sigma)$ — the source of the $1/\sigma$ in NES.

**Growth too fast.** If $S$ grew like $e^{\|w\|^2}$ the integral could diverge: that is why polynomial growth is assumed.""",
            "final": r"""$J(x)=\int S(w)\,(2\pi\sigma^2)^{-d/2}e^{-\|w-x\|^2/(2\sigma^2)}dw$ (finite), and $\boxed{\nabla_x\log\pi(w\mid x)=(w-x)/\sigma^2}$, so $\nabla_x\pi=\pi\,(w-x)/\sigma^2$.""",
            "further": r"""*Bridge:* Gaussian moments (teaching deck `06-gaussians-concentration`). *Sample question:* for $\pi=\mathcal N(x,\Sigma)$ the same computation gives $\nabla_x\log\pi=\Sigma^{-1}(w-x)$.""",
        },
        # ------------------------------------------------------------------ 4.1(ii)
        {
            "n": "4.1ii",
            "label": r"Part 1(ii) (10 pts) — $\nabla J=\mathbb{E}[S(x+\sigma\xi)\xi]/\sigma$ and the domination proof",
            "q": r"Use $\nabla_x\pi=\pi\nabla_x\log\pi$ and $w=x+\sigma\xi$ to express $\nabla_xJ(x)$ as an expectation over $\xi$, and justify differentiating under the integral (hint: choose $\rho>\|x\|$, a uniform bound for $\|u\|\le\rho$, dominated convergence on the difference quotients).",
            "think": r"""Two jobs. (1) The *formal* computation: push $\nabla_x$ inside the integral, insert the log-derivative from (i), and rewrite the Gaussian average in terms of the standard normal $\xi$. (2) The *rigorous* part, the heavy one: differentiation under the integral sign is not automatic. I must show that the difference quotients of $\pi$ are bounded by one fixed integrable function, uniformly for the parameter near $x$, so that I can swap limit and integral with dominated convergence.""",
            "notation": r"$e_k$ = $k$-th standard basis vector; $u$ = a generic mean-parameter value near $x$ (the point at which the integrand is evaluated); $\rho>\|x\|_2$ = radius of the ball of admissible $u$; $t$ = step of the difference quotient; $C_\rho$ = the constant to be found (independent of $u,w$); $G(w)$ = the dominating function.",
            "watch": r"The dominating function must not depend on $u$ or on $t$ — it only depends on $w$ (and on $\rho,\sigma,A,q$). Also: the *integrand* $S(w)\pi(w\mid u)$ depends on $u$ only through $\pi$; $S$ never needs to be differentiable (it need not even be continuous).",
            "in_words": r"I can differentiate the integral if I can control the derivative of the integrand by something integrable that does not move when the parameter moves a little. Gaussian tails decay faster than any polynomial grows, and the shift $u$ of the Gaussian by at most $\rho$ only costs a constant factor $e^{\rho^2/(2\sigma^2)}$ if I give up half of the exponent in the tail ($\|w\|^2/(2\sigma^2)\to\|w\|^2/(4\sigma^2)$). That is exactly the hint.""",
            "visual": r"A bump (Gaussian) of width $\sigma$ sliding around inside the disc $\|u\|\le\rho$. Its slope at a point $w$ far away is largest for the closest bump position, but even the closest position has a tail $e^{-(\|w\|-\rho)^2/(2\sigma^2)}$; the envelope $e^{-\|w\|^2/(4\sigma^2)}$ (times a constant) lies above all of them.",
            "example": r"""$d=1$, $S(w)=w^3$ (so $|S|\le(1+|w|)^3$: $A=1$, $q=3$), $\sigma=1$. Direct: $J(x)=\mathbb{E}(x+\xi)^3=x^3+3x$ (odd moments of $\xi$ vanish, $\mathbb{E}\xi^2=1$), so $J'(x)=3x^2+3$. Formula: $\mathbb{E}[(x+\xi)^3\xi]=\mathbb{E}[x^3\xi+3x^2\xi^2+3x\xi^3+\xi^4]=0+3x^2+0+3=3x^2+3$ ✓ (using $\mathbb{E}\xi^4=3$). The formula reproduces the true derivative of the smoothed function.""",
            "steps": [
                {
                    "title": "Formal computation (assuming the swap is legal)",
                    "body": r"""Differentiating under the integral and using (i):
$$\nabla_xJ(x)=\int S(w)\nabla_x\pi(w\mid x)\,dw=\int S(w)\,\pi(w\mid x)\frac{w-x}{\sigma^2}\,dw=\mathbb{E}_{w\sim\pi(\cdot\mid x)}\Big[S(w)\frac{w-x}{\sigma^2}\Big].$$
Change of variables $w=x+\sigma\xi$ (the law of $w$ is that of $x+\sigma\xi$ with $\xi\sim\mathcal N(0,I)$; so $\mathbb{E}_w[h(w)]=\mathbb{E}_\xi[h(x+\sigma\xi)]$), with $w-x=\sigma\xi$:
$$\boxed{\nabla_xJ(x)=\frac1{\sigma}\,\mathbb{E}_{\xi\sim\mathcal N(0,I_d)}\big[S(x+\sigma\xi)\,\xi\big]}.$$""",
                    "why": r"The factor: $\frac{\sigma\xi}{\sigma^2}=\frac{\xi}{\sigma}$. Only evaluations of $S$ appear — no derivative of $S$ — which is the whole point of a black-box estimator.",
                },
                {
                    "title": "Setting up the difference quotient",
                    "body": r"""Fix $x$, a coordinate $k$, and $\rho>\|x\|_2$; put $t_0=\rho-\|x\|>0$. For $0<|t|\le t_0$ let $u_t=x+te_k$; then $\|u_t\|\le\|x\|+|t|\le\rho$. Define
$$q_t(w)=S(w)\,\frac{\pi(w\mid x+te_k)-\pi(w\mid x)}{t}.$$
Then $\dfrac{J(x+te_k)-J(x)}{t}=\int q_t(w)\,dw$ (both integrals are finite by (i), so linearity applies). For every fixed $w$, $u\mapsto\pi(w\mid u)$ is $C^\infty$, hence $q_t(w)\to S(w)\,\partial_{u_k}\pi(w\mid x)$ as $t\to0$.""",
                    "why": r"I must show $\int q_t\to\int\lim q_t$. That is exactly the situation of dominated convergence, which needs a *single* integrable $G$ with $|q_t|\le G$ for all small $t$.",
                },
                {
                    "title": "Reduce the quotient to a derivative at an intermediate point (mean-value theorem)",
                    "body": r"""For fixed $w$ the real function $r(s)=\pi(w\mid x+se_k)$ is differentiable, so the one-variable mean-value theorem gives $\tau\in(0,1)$ with $r(t)-r(0)=t\,r'(\tau t)$, i.e.
$$q_t(w)=S(w)\,\partial_{u_k}\pi(w\mid u^\ast),\qquad u^\ast=x+\tau t\,e_k,\ \ \|u^\ast\|\le\rho .$$
Since $|\partial_{u_k}\pi|\le\|\nabla_u\pi\|_2$,
$$|q_t(w)|\le\sup_{\|u\|\le\rho}\big\|S(w)\nabla_u\pi(w\mid u)\big\|_2 .$$""",
                    "why": r"The point $u^\ast$ depends on $w$ and $t$ (I do not know it) but always lies in the ball $\|u\|\le\rho$, which is why the hint asks for a bound uniform over that ball.",
                },
                {
                    "title": "The uniform bound — computing $C_\\rho$",
                    "body": r"""Let $\|u\|\le\rho$. By (i), $\nabla_u\pi(w\mid u)=\pi(w\mid u)\,(w-u)/\sigma^2$, so
$$\|S(w)\nabla_u\pi(w\mid u)\|_2=|S(w)|\,(2\pi\sigma^2)^{-d/2}e^{-\|w-u\|^2/(2\sigma^2)}\,\frac{\|w-u\|}{\sigma^2}.$$
I bound the three factors that involve $u$ or $S$:

(a) *Growth of $S$:* $|S(w)|\le A(1+\|w\|)^q$.

(b) *Size of $w-u$:* triangle inequality $\|w-u\|\le\|w\|+\|u\|\le\|w\|+\rho$; and $\|w\|+\rho\le\max(1,\rho)\,(1+\|w\|)$ (if $\rho\ge1$: $\rho\|w\|+\rho\ge\|w\|+\rho$; if $\rho<1$: $\|w\|+\rho\le\|w\|+1$). So $\|w-u\|\le\max(1,\rho)(1+\|w\|)$.

(c) *Gaussian factor:* $\|w\|\le\|w-u\|+\|u\|$ and $(a+b)^2\le2a^2+2b^2$ (since $2ab\le a^2+b^2$) give $\|w\|^2\le2\|w-u\|^2+2\rho^2$, i.e. $\|w-u\|^2\ge\tfrac{\|w\|^2}2-\rho^2$. Hence
$$e^{-\|w-u\|^2/(2\sigma^2)}\le e^{\rho^2/(2\sigma^2)}\,e^{-\|w\|^2/(4\sigma^2)} .$$

Multiplying (a), (b), (c):
$$\|S(w)\nabla_u\pi(w\mid u)\|_2\le C_\rho\,(1+\|w\|)^{q+1}\exp\!\Big(-\frac{\|w\|^2}{4\sigma^2}\Big),\qquad \boxed{C_\rho=\frac{A\,\max(1,\rho)\,e^{\rho^2/(2\sigma^2)}}{(2\pi)^{d/2}\,\sigma^{d+2}}}$$
which depends on $A,\rho,\sigma,d$ but **not on $u$ or $w$** (nor on $q$ except through the power of $(1+\|w\|)$).""",
                    "why": r"The price of uniformity in $u$ is $e^{\rho^2/(2\sigma^2)}$: I trade half the Gaussian exponent ($\tfrac1{2\sigma^2}\to\tfrac1{4\sigma^2}$) to forget where inside the ball the centre $u$ is.",
                },
                {
                    "title": "The dominating function is integrable",
                    "body": r"""Let $G(w)=C_\rho(1+\|w\|)^{q+1}e^{-\|w\|^2/(4\sigma^2)}$. Then $e^{-\|w\|^2/(4\sigma^2)}=(4\pi\sigma^2)^{d/2}\times$(density of $\mathcal N(0,2\sigma^2I_d)$), so
$$\int G\,dw=C_\rho(4\pi\sigma^2)^{d/2}\,\mathbb{E}\big[(1+\|W\|)^{q+1}\big],\quad W\sim\mathcal N(0,2\sigma^2I_d),$$
which is finite because a Gaussian vector has finite moments of every order. (Directly, in polar coordinates $\int G\,dw=C_\rho\,\Omega_d\int_0^\infty r^{d-1}(1+r)^{q+1}e^{-r^2/(4\sigma^2)}dr$ with $\Omega_d$ the area of the unit sphere; the polynomial $r^{d-1}(1+r)^{q+1}e^{-r^2/(8\sigma^2)}$ is bounded on $[0,\infty)$ and $e^{-r^2/(8\sigma^2)}$ is integrable, so the integral is finite.)""",
                    "why": r"This closes the domination: $|q_t(w)|\le G(w)$ for all $0<|t|\le t_0$, $G\in L^1$.",
                },
                {
                    "title": "Dominated convergence",
                    "body": r"""Theorem (dominated convergence): if $q_n\to q$ pointwise, $q_n$ measurable, and $|q_n|\le G$ with $\int G<\infty$, then $\int q_n\to\int q$. Hypotheses: for any sequence $t_n\to0$ ($0<|t_n|\le t_0$), $q_{t_n}$ is measurable ($S$ measurable times a continuous function of $w$), converges pointwise to $S\,\partial_{u_k}\pi(\cdot\mid x)$ (step 2), and is dominated by $G$ (steps 3–5). Hence
$$\frac{\partial J}{\partial x_k}(x)=\lim_n\int q_{t_n}=\int S(w)\,\partial_{u_k}\pi(w\mid x)\,dw .$$
The sequence was arbitrary, so the limit as $t\to0$ exists. This justifies the swap used in step 1 for every $k$, at every $x$ (with $\rho>\|x\|$ chosen for that $x$).""",
                    "why": r"Same $G$ for the whole sequence is exactly why uniformity in $u$ was needed.",
                },
                {
                    "title": "Is $J$ really differentiable? (continuity of the partials)",
                    "body": r"""For $\|u\|<\rho$ the function $w\mapsto S(w)\partial_{u_k}\pi(w\mid u)$ is dominated by the same $G$ and is continuous in $u$ for each $w$, so by dominated convergence $u\mapsto\int S\,\partial_{u_k}\pi(w\mid u)dw=\partial_kJ(u)$ is continuous on $\{\|u\|<\rho\}$. All partials exist and are continuous, so $J$ is continuously differentiable and $\nabla J$ is its genuine gradient.""",
                    "why": r"Existence of partial derivatives alone does not imply differentiability; continuity of the partials does.",
                },
            ],
            "corner": r"""**$S$ discontinuous.** (e.g. a sign / decision function) The proof never used continuity of $S$: only measurability and polynomial growth. So the smoothed $J$ is $C^1$ even if $S$ is a step function — that is why NES works with hard-label black boxes.

**Faster growth.** With $|S|\le Ae^{c\|w\|}$ the same argument still works (the Gaussian tail beats $e^{c\|w\|}$), but with $e^{c\|w\|^2}$, $c\ge1/(4\sigma^2)$, this domination argument fails (and for $c\ge1/(2\sigma^2)$ even $J$ can be infinite).

**Why $\rho>\|x\|$ and not $\rho=\|x\|$:** the difference quotient moves the centre to $x+te_k$ with $\|x+te_k\|$ possibly $>\|x\|$; the slack $t_0=\rho-\|x\|$ keeps it inside the ball.

**Why the constant explodes with $\rho$.** $e^{\rho^2/(2\sigma^2)}$: only local uniformity is claimed, not global (and none is needed).""",
            "final": r"""With $C_\rho=A\max(1,\rho)e^{\rho^2/(2\sigma^2)}/((2\pi)^{d/2}\sigma^{d+2})$ the quotients $q_t$ are dominated by the integrable $G(w)=C_\rho(1+\|w\|)^{q+1}e^{-\|w\|^2/(4\sigma^2)}$, so dominated convergence allows differentiating under the integral and
$$\boxed{\nabla_xJ(x)=\frac1\sigma\mathbb{E}_{\xi\sim\mathcal N(0,I)}\big[S(x+\sigma\xi)\,\xi\big]}.$$""",
            "further": r"""*Sample question:* check the formula for $S(w)=\|w\|^2$, $x=0$: $\nabla J(0)=\frac1\sigma\mathbb{E}[\sigma^2\|\xi\|^2\xi]=0$ (odd) and indeed $J(x)=\|x\|^2+d\sigma^2$ has $\nabla J(0)=0$. *Alternative route:* integrate by parts (Stein's lemma $\mathbb{E}[\xi h(\xi)]=\mathbb{E}[\nabla h(\xi)]$; its proof is one integration by parts, because the standard normal density $\phi$ satisfies $\nabla\phi=-\xi\phi$ and the boundary terms vanish for polynomially growing $h$) for differentiable $S$ gives $\nabla J=\mathbb{E}[\nabla S(x+\sigma\xi)]$, but that needs $S$ differentiable; the likelihood-ratio form above does not. *Reading:* Salimans et al. 2017 (Evolution strategies), Ilyas et al. 2018 (black-box attacks with NES).""",
        },
        # ------------------------------------------------------------------ 4.2
        {
            "n": "4.2",
            "label": "Part 2 (7 pts) — antithetic estimator, unbiased, n = 2m queries",
            "q": r"For even $n=2m$ draw $\xi_1,\dots,\xi_m$ iid $\mathcal N(0,I_d)$ and use their negatives as antithetic directions. From part 1 construct $\hat g_{\rm NES}(x)$, prove it is unbiased for $\nabla_xJ(x)$ and give its query count.",
            "think": r"""Part 1 says the gradient is an expectation of $\frac1\sigma S(x+\sigma\xi)\xi$. A Monte-Carlo estimator would average this over samples. 'Antithetic' means: for each drawn $\xi_i$ I also use $-\xi_i$ (which is also $\mathcal N(0,I)$-distributed), so the population consists of $m$ mirrored pairs. I must write the estimator, prove unbiasedness (using the symmetry $\xi\to-\xi$ of the Gaussian), and count score evaluations.""",
            "notation": r"$\xi_1,\dots,\xi_m$ iid standard normal vectors; the full population is $\xi_1,\dots,\xi_m,-\xi_1,\dots,-\xi_m$ ($n=2m$ points $x\pm\sigma\xi_i$).",
            "watch": r"Unbiased for $\nabla_xJ$ (the gradient of the *smoothed* score), not for $\nabla S(x)$ — the difference is the smoothing bias, examined in part 3. And the pairs share a $\xi_i$: the $2m$ queries are *not* independent, only the $m$ pairs are.",
            "in_words": r"Plain NES would average $\frac{1}{\sigma}S(x+\sigma\xi)\xi$ over $n$ independent directions. The antithetic version averages $\frac{1}{\sigma}\xi\,\frac{S(x+\sigma\xi)-S(x-\sigma\xi)}{2}$ over $m=n/2$ directions, which is the same as plain NES on the symmetric population $\{\pm\xi_i\}$: a finite-difference along each random direction.""",
            "example": r"""$d=1$, $S(w)=w$ (so $\nabla S=1=\nabla J$). Each pair gives $\xi_i\,\frac{(x+\sigma\xi_i)-(x-\sigma\xi_i)}{2\sigma}=\xi_i^2$ and $\hat g=\frac1m\sum\xi_i^2$, with mean $\mathbb{E}\xi^2=1$ ✓ unbiased (the $x$ cancels). Plain NES would be $\frac1{m}\sum\xi_i(x+\sigma\xi_i)/\sigma=\frac x{\sigma m}\sum\xi_i+\frac1m\sum\xi_i^2$: same mean but an extra noise term $\frac{x}{\sigma m}\sum\xi_i$ that the antithetic pairing removes.""",
            "steps": [
                {
                    "title": "Construction",
                    "body": r"""From $\nabla_xJ=\frac1\sigma\mathbb{E}[S(x+\sigma\xi)\xi]$, applied to the symmetric sample of $n=2m$ directions $\xi_1,\dots,\xi_m,-\xi_1,\dots,-\xi_m$:
$$\hat g_{\rm NES}(x)=\frac1{n\sigma}\sum_{i=1}^m\Big[\xi_iS(x+\sigma\xi_i)+(-\xi_i)S(x-\sigma\xi_i)\Big]=\frac{1}{2m\sigma}\sum_{i=1}^m\xi_i\big[S(x+\sigma\xi_i)-S(x-\sigma\xi_i)\big].$$""",
                    "why": r"The two terms of each pair combine because the direction for the mirrored sample is $-\xi_i$.",
                },
                {
                    "title": "Each expectation is finite",
                    "body": r"""$\|S(x\pm\sigma\xi)\xi\|\le A(1+\|x\|+\sigma\|\xi\|)^q\|\xi\|$, a polynomial in $\|\xi\|$, whose expectation is finite (Gaussian moments). So all expectations below exist and linearity of expectation may be used.""",
                    "why": r"Linearity requires integrability of every term separately; this is where the polynomial-growth assumption enters again.",
                },
                {
                    "title": "The $+$ term",
                    "body": r"""By part 1(ii): $\ \mathbb{E}\big[\xi\,S(x+\sigma\xi)\big]=\sigma\nabla_xJ(x)$.""",
                },
                {
                    "title": "The $-$ term, by symmetry of the Gaussian",
                    "body": r"""Let $\eta=-\xi$. The standard normal law is symmetric ($\mathcal N(0,I)$ has density depending on $\|\xi\|$ only), so $\eta\sim\mathcal N(0,I)$. Then
$$\mathbb{E}\big[\xi\,S(x-\sigma\xi)\big]=\mathbb{E}\big[(-\eta)\,S(x+\sigma\eta)\big]=-\mathbb{E}\big[\eta\,S(x+\sigma\eta)\big]=-\sigma\nabla_xJ(x).$$""",
                    "why": r"Renaming $\eta$ back to $\xi$ is legal because the expectation depends only on the law of the dummy variable, which is the same.",
                },
                {
                    "title": "Unbiasedness and query count",
                    "body": r"""Per pair: $\mathbb{E}\big[\xi_i(S(x+\sigma\xi_i)-S(x-\sigma\xi_i))\big]=\sigma\nabla J-(-\sigma\nabla J)=2\sigma\nabla_xJ(x)$. The $m$ pairs are identically distributed, so by linearity
$$\mathbb{E}\,\hat g_{\rm NES}(x)=\frac1{2m\sigma}\cdot m\cdot2\sigma\,\nabla_xJ(x)=\nabla_xJ(x).$$
**Queries:** each pair uses the two points $x\pm\sigma\xi_i$, so $\boxed{2m=n}$ evaluations of $S$; $S(x)$ itself is never needed.""",
                    "why": r"The two $\sigma$'s and the factor $2$ cancel exactly: that is a check that the normalization $\frac1{2m\sigma}$ is the right one.",
                },
            ],
            "corner": r"""**Baseline invariance.** Replace $S$ by $S+c$: the antithetic estimator is unchanged (the constants cancel in $S(x+\sigma\xi)-S(x-\sigma\xi)$), whereas plain NES gains the term $\frac{c}{n\sigma}\sum\xi_i$ with variance $\frac{c^2d}{n\sigma^2}$. Antithetic sampling removes even-order terms of $S$ along each direction.

**Unbiased for $\nabla J$, not $\nabla S$.** If $S$ is smooth, $\nabla J=\nabla S+O(\sigma^2)$ (part 3 shows an explicit $3\sigma^2e_1$ bias for $S=w_1^3$).

**Odd $n$.** One more unpaired sample breaks the pairing; use $n=2m$ as in the handout.

**$S$ not measurable / too large.** Without the growth assumption the expectation may not exist.""",
            "final": r"""$\hat g_{\rm NES}(x)=\dfrac1{2m\sigma}\sum_{i=1}^m\xi_i\big[S(x+\sigma\xi_i)-S(x-\sigma\xi_i)\big]$ satisfies $\mathbb{E}\hat g_{\rm NES}(x)=\nabla_xJ(x)$ (symmetry $\xi\to-\xi$ turns the minus term into the plus term) and uses $\boxed{n=2m}$ queries.""",
            "further": r"""*Sample question:* $d=1$, $S(w)=w^2$: $S(x+\sigma\xi)-S(x-\sigma\xi)=4x\sigma\xi$, so $\hat g=\frac{1}{2m\sigma}\sum_i\xi_i\,4x\sigma\xi_i=\frac{2x}m\sum_i\xi_i^2$, with mean $2x=\nabla S(x)=\nabla J(x)$ ✓ ($J(x)=x^2+\sigma^2$). *Reading:* Salimans et al. 2017 use mirrored sampling; the practical notebook `P03_BlackBox` uses NES-style estimators.""",
        },
        # ------------------------------------------------------------------ 4.3(i)
        {
            "n": "4.3i",
            "label": r"Part 3(i) (5 pts) — $S(w)=w_1^3$: $Z_i$, $\nabla S(0)$, $\mathbb{E}[Z_i]$",
            "q": r"For $S(w)=w_1^3$ write $\hat g_{\rm NES}(0)=\frac1m\sum_iZ_i$ with $Z_i$ one antithetic pair's term before averaging. Compute $\nabla S(0)$ and $\mathbb{E}[Z_i]$.",
            "think": r"""A concrete test function. At $x=0$ the true gradient of $S$ is zero (the cubic is flat at the origin), so everything that the estimator returns on average is *bias* from smoothing. I need the explicit pair term $Z_i$ (a polynomial in $\xi_i$) and its mean, using Gaussian moments.""",
            "notation": r"$\xi_{i1}$ = first coordinate of $\xi_i$; $e_1$ = first basis vector; $Z_i=\frac1{2\sigma}\xi_i[S(\sigma\xi_i)-S(-\sigma\xi_i)]$ (the $\frac1m$ is outside).",
            "watch": r"$Z_i$ is a *vector in $\mathbb{R}^d$* (the whole direction $\xi_i$ times a scalar that depends only on the first coordinate $\xi_{i1}$); so only the first coordinate of $\mathbb{E}Z_i$ can be non-zero.",
            "in_words": r"The cubic only sees the first coordinate. The pair difference $S(\sigma\xi)-S(-\sigma\xi)$ is twice the odd part, $2\sigma^3\xi_1^3$, so the estimator multiplies the whole random direction by $\sigma^2\xi_1^3$. Averaging over $\xi$, the first coordinate picks up $\mathbb{E}\xi_1^4=3$, the others average to $0$.""",
            "example": r"""$d=1$: $Z=\frac1{2\sigma}\xi\,[\sigma^3\xi^3+\sigma^3\xi^3]=\sigma^2\xi^4$, $\mathbb{E}Z=3\sigma^2$. And $J(x)=\mathbb{E}(x+\sigma\xi)^3=x^3+3\sigma^2x$ so $J'(0)=3\sigma^2$ ✓ matches (unbiasedness) while $S'(0)=0$.""",
            "steps": [
                {
                    "title": "The true gradient at $0$",
                    "body": r"""$S(w)=w_1^3$ has $\nabla S(w)=(3w_1^2,0,\dots,0)^\top$, so $\nabla S(0)=0\in\mathbb{R}^d$.""",
                },
                {
                    "title": "Compute $Z_i$",
                    "body": r"""With $x=0$: $S(\sigma\xi_i)=\sigma^3\xi_{i1}^3$ and $S(-\sigma\xi_i)=-\sigma^3\xi_{i1}^3$ (cubes are odd). Therefore
$$Z_i=\frac1{2\sigma}\xi_i\big[\sigma^3\xi_{i1}^3-(-\sigma^3\xi_{i1}^3)\big]=\frac1{2\sigma}\xi_i\cdot2\sigma^3\xi_{i1}^3=\sigma^2\,\xi_{i1}^3\,\xi_i .$$""",
                    "why": r"Check against the definition in part 2: $\hat g=\frac1{2m\sigma}\sum_i\xi_i[\ldots]=\frac1m\sum_i\big(\frac1{2\sigma}\xi_i[\ldots]\big)$, so $Z_i$ carries the $\frac1{2\sigma}$ and the average $\frac1m$ is outside.",
                },
                {
                    "title": "Mean of $Z_i$",
                    "body": r"""Coordinate $1$: $\mathbb{E}[Z_{i,1}]=\sigma^2\mathbb{E}[\xi_{i1}^4]=3\sigma^2$ (given $\mathbb{E}V^4=3$). Coordinate $k\ge2$: $Z_{i,k}=\sigma^2\xi_{i1}^3\xi_{ik}$ with $\xi_{i1}$ and $\xi_{ik}$ independent, so $\mathbb{E}[Z_{i,k}]=\sigma^2\mathbb{E}[\xi_{i1}^3]\,\mathbb{E}[\xi_{ik}]=0$ (indeed both factors have mean $0$). Hence
$$\mathbb{E}[Z_i]=3\sigma^2e_1 .$$""",
                    "why": r"Independence of distinct coordinates of a standard Gaussian vector (identity covariance $\Rightarrow$ independent coordinates for Gaussians) lets the expectation factor.",
                },
                {
                    "title": "Consistency check with part 2",
                    "body": r"""$J(x)=\mathbb{E}(x_1+\sigma\xi_1)^3=x_1^3+3\sigma^2x_1$ (using $\mathbb{E}\xi_1=\mathbb{E}\xi_1^3=0$, $\mathbb{E}\xi_1^2=1$), so $\nabla J(0)=3\sigma^2e_1=\mathbb{E}[Z_i]$ ✓ — the estimator is unbiased for $\nabla J(0)$, and differs from $\nabla S(0)=0$ by the smoothing bias $3\sigma^2e_1$.""",
                },
            ],
            "corner": r"""**$\sigma\to0$.** The bias $3\sigma^2e_1\to0$: smaller $\sigma$ means less smoothing bias.

**Why bias at all if $\nabla S(0)=0$?** $S$ has curvature in the third derivative: the smoothed function $J=x_1^3+3\sigma^2x_1$ acquires a linear term from the interaction of $x_1$ with the variance of the noise. At $0$ the smoothed gradient is non-zero even though the original is.

**Other coordinates.** $\mathbb{E}Z_{i,k}=0$ for $k\ge2$ but $Z_{i,k}\ne0$: they contribute only variance.""",
            "final": r"""$\boxed{\nabla S(0)=0}$, $\ Z_i=\sigma^2\xi_{i1}^3\xi_i$, $\ \boxed{\mathbb{E}[Z_i]=3\sigma^2e_1}$ $(=\nabla J(0))$.""",
            "further": r"""*Sample question:* $S(w)=w_1^2$: $S(\sigma\xi)-S(-\sigma\xi)=0$ so $Z_i=0$, $\hat g=0=\nabla J(0)=\nabla S(0)$ — even functions are invisible at $0$ to the antithetic estimator. *Bridge:* the same Gaussian-moment bookkeeping as the Gaussians module (`06-gaussians-concentration`).""",
        },
        # ------------------------------------------------------------------ 4.3(ii)
        {
            "n": "4.3ii",
            "label": r"Part 3(ii) (9 pts) — $\mathbb{E}\|\hat g-\nabla S(0)\|^2$ in $n,d,\sigma$",
            "q": r"Use the pair's second moment to derive $\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2$ in terms of $n,d,\sigma$ (using $\mathbb{E}V^4=3$, $\mathbb{E}V^6=15$, $\mathbb{E}V^8=105$). Which term remains as $n\to\infty$ at fixed $\sigma$?",
            "think": r"""The estimator is an average of $m$ iid vectors $Z_i$. Its mean-square error splits into (bias)$^2$ plus variance, with variance $=\frac1m\times$ the single-pair variance. So I need $\|\mathbb{E}Z\|^2$ (done in (i): $9\sigma^4$) and the second moment $\mathbb{E}\|Z\|^2$, which is a Gaussian moment computation involving $\xi_1^8$ and $\xi_k^2\xi_1^6$.""",
            "notation": r"$Z=\sigma^2\xi_1^3\xi$ (drop the index $i$), $\mu=\mathbb{E}Z=3\sigma^2e_1$, $\hat g=\frac1m\sum_iZ_i$, $m=n/2$; $\nabla S(0)=0$ so the error is just $\hat g$.",
            "watch": r"The pair number is $m=n/2$, *not* $n$: the variance term gets $\frac2n$, not $\frac1n$. And do not confuse the second moment $\mathbb{E}\|Z\|^2$ with the variance $\mathbb{E}\|Z-\mu\|^2=\mathbb{E}\|Z\|^2-\|\mu\|^2$.",
            "in_words": r"Mean-squared error = (systematic error)$^2$ + (random error). The systematic part ($3\sigma^2$ in the first coordinate) does not care how many samples I take. The random part is the single-pair spread divided by the number of pairs, so it shrinks like $1/n$ but grows linearly with the dimension $d$ (every coordinate of $\xi$ adds noise).",
            "example": r"""$d=1$, $n=2$ ($m=1$, one pair): $\hat g=Z=\sigma^2\xi^4$, so $\mathbb{E}\|\hat g\|^2=\sigma^4\mathbb{E}\xi^8=105\sigma^4$. The final formula: $9\sigma^4+\frac{2\sigma^4}{2}(15\cdot1+81)=9+96=105$ ✓.""",
            "steps": [
                {
                    "title": "Second moment of one pair",
                    "body": r"""$\|Z\|^2=\sigma^4\xi_1^6\|\xi\|^2=\sigma^4\xi_1^6\big(\xi_1^2+\sum_{k=2}^d\xi_k^2\big)$. Take expectations. First term: $\mathbb{E}\xi_1^8=105$. For $k\ge2$: $\xi_k$ and $\xi_1$ are independent, so $\mathbb{E}[\xi_1^6\xi_k^2]=\mathbb{E}\xi_1^6\cdot\mathbb{E}\xi_k^2=15\cdot1$. There are $d-1$ such terms:
$$\mathbb{E}\|Z\|^2=\sigma^4\big(105+15(d-1)\big)=\sigma^4(15d+90).$$""",
                    "why": r"This uses the three given moments: $\mathbb{E}V^6=15$ and $\mathbb{E}V^8=105$ for the first coordinate, $\mathbb{E}V^2=1$ for the others.",
                },
                {
                    "title": "Bias–variance split of the mean-squared error",
                    "body": r"""Let $\mu=\mathbb{E}Z$, $\hat g=\frac1m\sum Z_i$ (so $\mathbb{E}\hat g=\mu$). Expand $\|\hat g\|^2=\|\mu\|^2+2\mu^\top(\hat g-\mu)+\|\hat g-\mu\|^2$ and take expectations; the cross term vanishes because $\mathbb{E}(\hat g-\mu)=0$:
$$\mathbb{E}\|\hat g\|^2=\|\mu\|^2+\mathbb{E}\|\hat g-\mu\|^2 .$$
The $Z_i$ are independent (different $\xi_i$), so $\mathbb{E}\|\hat g-\mu\|^2=\frac1{m^2}\sum_{i,j}\mathbb{E}\big[(Z_i-\mu)^\top(Z_j-\mu)\big]$ and the cross terms $i\ne j$ are zero (independent, mean zero), leaving
$$\mathbb{E}\|\hat g-\mu\|^2=\frac1m\mathbb{E}\|Z-\mu\|^2=\frac1m\big(\mathbb{E}\|Z\|^2-\|\mu\|^2\big).$$""",
                    "why": r"$\mathbb{E}\|Z-\mu\|^2=\mathbb{E}\|Z\|^2-2\mu^\top\mathbb{E}Z+\|\mu\|^2=\mathbb{E}\|Z\|^2-\|\mu\|^2$.",
                },
                {
                    "title": "Plug in the numbers",
                    "body": r"""$\|\mu\|^2=9\sigma^4$, $\mathbb{E}\|Z\|^2=\sigma^4(15d+90)$, $m=n/2$, $\nabla S(0)=0$:
$$\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2=9\sigma^4+\frac2n\big[\sigma^4(15d+90)-9\sigma^4\big]=\boxed{9\sigma^4+\frac{2\sigma^4}{n}(15d+81)}=\sigma^4\Big(9+\frac{30d+162}{n}\Big).$$""",
                    "why": r"$90-9=81$; $2\cdot(15d+81)=30d+162$.",
                },
                {
                    "title": "What survives as $n\\to\\infty$",
                    "body": r"""At fixed $\sigma$ the second term is $O(d/n)\to0$, but **$9\sigma^4=\|3\sigma^2e_1\|^2=\|\nabla J(0)-\nabla S(0)\|^2$ remains**: the squared *smoothing bias* of the estimator relative to the true gradient $\nabla S(0)=0$. More queries cannot remove it; only decreasing $\sigma$ can (bias $\propto\sigma^2$). Relative to the target $\nabla J(0)$ the error is only the variance: $\mathbb{E}\|\hat g-\nabla J(0)\|^2=\frac{2\sigma^4}{n}(15d+81)\to0$. The variance term is $\approx\frac{30d\sigma^4}{n}$ for large $d$, so one needs $n\gtrsim\frac{10}{3}d$ queries merely to bring it below the bias.""",
                    "why": r"This is the bias–variance trade-off of NES: $\sigma$ small $\Rightarrow$ small bias, but in general (for $S$ with $\nabla S(0)\neq0$) the variance does not shrink with $\sigma$ and finite-precision noise gets amplified by $1/\sigma$.",
                },
            ],
            "corner": r"""**$d$ large.** Variance grows linearly in $d$: dimension dependence is the practical limit of query-based attacks.

**Distinguish the two targets.** Against $\nabla S(0)$: $9\sigma^4+$ variance. Against $\nabla J(0)$: variance only. The handout asks for the first.

**Exact moments used.** $\mathbb{E}V^{2j}=(2j-1)!!$: $3,15,105$ for $j=2,3,4$.

**Check.** $d=1,n=2$ gives $105\sigma^4=\mathbb{E}\sigma^4\xi^8$ ✓.""",
            "final": r"""$\mathbb{E}\|Z\|^2=\sigma^4(15d+90)$, $\|\mathbb{E}Z\|^2=9\sigma^4$, and
$$\boxed{\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2=9\sigma^4+\frac{2\sigma^4}{n}(15d+81)}.$$
As $n\to\infty$ at fixed $\sigma$ the term $\boxed{9\sigma^4}$ (squared smoothing bias $\|\nabla J(0)-\nabla S(0)\|^2$) remains.""",
            "further": r"""*Sample question:* $d=10$, $\sigma=1$, $n=200$: $9+\frac{2\cdot231}{200}=9+2.31=11.31$ (matches the Monte-Carlo check in `verify_theory.py`). *Reading:* Wierstra et al. 2014 (Natural Evolution Strategies) for the estimator and variance considerations; Ilyas et al. 2018 for NES with antithetic sampling in black-box attacks. *Bridge:* the practical notebook `P03_BlackBox` queries a black box with this estimator.""",
        },
    ],
}
