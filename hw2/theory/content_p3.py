# -*- coding: utf-8 -*-
"""Detailed walkthrough content, Problem 3 (ZOO, coordinate finite differences)."""

PROBLEM = {
    "id": "p3",
    "title": "Problem 3. ZOO and Coordinate Finite Differences",
    "points": "25",
    "prompt": r"""Classifier $F:\mathbb{R}^d\to[0,1]^K$, $K\ge3$; one query at $x$ returns the whole vector $F(x)$. With hidden logits $z_1,\dots,z_K$, $[F(x)]_j=e^{z_j(x)}/\sum_{k}e^{z_k(x)}$. For target class $t$ and confidence $\kappa\ge0$ the ZOO loss is
$$f(x,t)=\max\Big\{\max_{j\ne t}\big(\log[F(x)]_j-\log[F(x)]_t\big),\,-\kappa\Big\}.$$""",
    "parts": [
        # ------------------------------------------------------------------ 3.1
        {
            "n": "3.1",
            "label": "Part 1 (5 pts) — f in terms of logits",
            "q": r"Express $f(x,t)$ in terms of the logits. Characterize when $f(x,t)=-\kappa$ using the gaps $z_t(x)-z_j(x)$, $j\ne t$.",
            "think": r"""The loss is written with log-probabilities, but the attacker only 'sees' probabilities. I should check that this is secretly a function of *logit differences* (the softmax normalizer should disappear in a difference of logs), and then translate the clipping at $-\kappa$ into a statement about margins of the target class over each other class.""",
            "notation": r"$z_j(x)$ = logit of class $j$; $F_j=[F(x)]_j$ = softmax probability; $Z(x)=\sum_ke^{z_k(x)}>0$ = the normalizer (a *single* number shared by all classes); $t$ = target class; $\kappa\ge0$ = confidence margin.",
            "watch": r"The sign convention: $f$ has $z_j-z_t$ (competitor **minus** target), so *small/negative $f$ is good for the attacker* (target winning); the gaps in the second question are $z_t-z_j$ (target **minus** competitor), with the opposite sign.",
            "in_words": r"Log of a ratio of probabilities is a difference of logits, because the same normalizer sits in the numerator and denominator. So $f$ is 'the biggest amount by which some competitor's logit exceeds the target's', clipped from below at $-\kappa$ so the attacker stops caring once the target wins by a margin $\kappa$.",
            "example": r"""Logits $z=(2,0,-1)$, $t=1$. Normalizer $Z=e^2+1+e^{-1}=7.389+1+0.368=8.757$, so $F=(0.8438,0.1142,0.0420)$. Then $\log F_2-\log F_1=\log(0.1142/0.8438)=-2.000=z_2-z_1$ and $\log F_3-\log F_1=-3.000=z_3-z_1$. For $\kappa=0$: $f=\max\{-2,0\}=0$ (target already wins: clipped). For $\kappa=3$: $f=\max\{-2,-3\}=-2>-\kappa$ because the margin of the target over class 2 is only $2<3$.""",
            "steps": [
                {
                    "title": "Log-softmax and the cancelling normalizer",
                    "body": r"""Since $F_j=e^{z_j}/Z$ with $Z>0$, $\ \log F_j=z_j-\log Z$ (all probabilities are $>0$, so the logs exist). Hence for any $j$ and $t$
$$\log F_j-\log F_t=(z_j-\log Z)-(z_t-\log Z)=z_j-z_t .$$""",
                    "why": r"The term $\log Z$ is the same for every class (it does not depend on $j$), so it cancels exactly. This also shows $f$ is invariant under $z\mapsto z+c\mathbf 1$.",
                },
                {
                    "title": "The loss in logit form",
                    "body": r"""$$f(x,t)=\max\Big\{\max_{j\ne t}\big(z_j(x)-z_t(x)\big),\,-\kappa\Big\}=\max\Big\{-\min_{j\ne t}\big(z_t(x)-z_j(x)\big),\,-\kappa\Big\}.$$""",
                    "why": r"$\max_j(-a_j)=-\min_ja_j$; I wrote it in terms of the gaps $z_t-z_j$ because the next step needs them.",
                },
                {
                    "title": r"When is $f=-\kappa$?",
                    "body": r"""For reals $a,b$: $\max\{a,b\}=b$ iff $a\le b$. With $a=\max_{j\ne t}(z_j-z_t)$ and $b=-\kappa$:
$$f(x,t)=-\kappa\iff\max_{j\ne t}(z_j-z_t)\le-\kappa\iff z_j-z_t\le-\kappa\ \ \forall j\ne t\iff z_t(x)-z_j(x)\ge\kappa\ \ \forall j\ne t .$$
(A maximum of finitely many numbers is $\le c$ iff every one of them is $\le c$.) Otherwise $f=\max_{j\ne t}(z_j-z_t)>-\kappa$. Also $f\ge-\kappa$ always.""",
                    "why": r"Both directions are covered because every step is an 'iff'; in particular the boundary case $z_t-z_j=\kappa$ for some $j$ also gives $f=-\kappa$ (the two arguments of the outer max are then equal).",
                },
                {
                    "title": "Reading the answer",
                    "body": r"""$f=-\kappa$ means: *the target logit beats every other logit by at least $\kappa$*. For $\kappa=0$ this says $t$ is a (weak) arg-max (ties allowed); $f>0$ iff some competitor has a strictly larger logit than the target. For $\kappa>0$ it is a targeted success with confidence margin $\kappa$. Once $f=-\kappa$ the loss is flat in $x$ (a constant), so the attacker stops pushing: that is the purpose of the clip.""",
                    "why": r"This is why $f$ is used for targeted attacks: minimising $f$ drives the target's margin up to $\kappa$ and no further.",
                },
            ],
            "corner": r"""**Ties at $\kappa=0$.** At a point where the target ties with the best competitor $f=0$ exactly, but 'predicted class $=t$' is ambiguous; so use $\kappa>0$ for a strict success.

**Zero probabilities.** In floating point $F_j$ can underflow to $0$ and $\log F_j=-\infty$; mathematically $F_j>0$ always, and in practice ZOO adds a small $\epsilon$ inside the log.

**$K\ge3$.** The identity does not need $K\ge3$; the assumption is only there so that there are at least two competitors (so the inner max is non-trivial).""",
            "final": r"""$f(x,t)=\max\{\max_{j\ne t}(z_j(x)-z_t(x)),-\kappa\}$ (the normalizer cancels), and $\boxed{f(x,t)=-\kappa\iff z_t(x)-z_j(x)\ge\kappa\ \text{for all }j\ne t}$; otherwise $f=\max_{j\ne t}(z_j-z_t)>-\kappa$.""",
            "further": r"""*Sample question:* if $z=(1,4,3)$ and $t=2$, for which $\kappa$ is $f=-\kappa$? gaps $4-1=3$, $4-3=1$, so $\kappa\le1$. *Reading:* Chen et al. 2017 (ZOO) define $f$ with a log-probability margin exactly as in the handout; Carlini–Wagner use the logit version (same up to the $\log Z$ cancellation shown above). *Bridge:* practical notebook `P03_BlackBox` starts with coordinate-based ZOO (this loss) before NES.""",
        },
        # ------------------------------------------------------------------ 3.2(i)
        {
            "n": "3.2i",
            "label": r"Part 2(i) (5 pts) — smooth expression and Taylor expansion at $\pm h$",
            "q": r"On the segment $x+se_i$, $|s|\le h$, assume the same $j^\star\ne t$ uniquely attains the inner maximum and its value stays strictly above $-\kappa$; assume $s\mapsto(z_{j^\star}-z_t)(x+se_i)$ is $C^3$ with $|\text{third derivative}|\le B$ on $[-h,h]$. Identify the smooth expression for $f(x+se_i,t)$ on this segment and expand it at $s=h$ and $s=-h$ about $s=0$.",
            "think": r"""$f$ is a max of several functions, so in general it has kinks. The hypotheses are designed so that, along this one segment, only one of the pieces is active and the clip is inactive, so $f$ *is* just one smooth function. Then I Taylor-expand that function to third order with a remainder at the two points $\pm h$, keeping the remainders explicit because part (ii) will subtract them.""",
            "notation": r"$\varphi(s):=\big(z_{j^\star}-z_t\big)(x+se_i)$ for $|s|\le h$ — a function of one real variable $s$; $\varphi',\varphi'',\varphi'''$ its derivatives; $\xi_\pm$ = unspecified points (Lagrange remainder points).",
            "watch": r"Derivatives of $\varphi$ in $s$ are *partial derivatives of $z_{j^\star}-z_t$ along $e_i$*: $\varphi'(0)=\partial_{x_i}(z_{j^\star}-z_t)(x)$, which equals $\partial f/\partial x_i$ at $x$ only *because* $f=\varphi$ on the segment (shown below).",
            "in_words": r"On this segment $f$ equals one fixed smooth curve. A smooth curve can be approximated near $0$ by a quadratic, and the leftover is controlled by the third derivative; I do this at $+h$ and at $-h$ so that the odd terms will cancel when I subtract.",
            "example": r"""Take $\varphi(s)=e^s$ and $h=0.1$. Then $\varphi(0)=\varphi'(0)=\varphi''(0)=1$ and the quadratic is $1+0.1+0.005=1.105$; the true value is $e^{0.1}=1.105171$, remainder $1.71\cdot10^{-4}$. The Lagrange form says remainder $=\tfrac{h^3}{6}\varphi'''(\xi)=1.667\cdot10^{-4}\,e^{\xi}$ with $\xi\in(0,0.1)$; indeed $e^\xi=1.025$ at $\xi\approx0.025$. At $s=-h$: $e^{-0.1}=0.904837$, quadratic $1-0.1+0.005=0.905$, remainder $-1.63\cdot10^{-4}=-\tfrac{h^3}{6}e^{\xi_-}$ with $\xi_-\in(-0.1,0)$ (the sign flips because $(-h)^3<0$).""",
            "steps": [
                {
                    "title": "On the segment, $f$ is the smooth function $\\varphi$",
                    "body": r"""Fix $s$ with $|s|\le h$ and write $u=x+se_i$. By hypothesis $j^\star$ is the unique maximizer in $\max_{j\ne t}(z_j-z_t)(u)$, so that inner maximum equals $\varphi(s)$, and $\varphi(s)>-\kappa$ strictly. Then
$$f(u,t)=\max\{\varphi(s),-\kappa\}=\varphi(s)\qquad(|s|\le h),$$
because $\max\{a,b\}=a$ when $a>b$.""",
                    "why": r"Uniqueness of the maximizer is what stops a second smooth piece from taking over (a max of two smooth functions has a kink where they cross); 'strictly above $-\kappa$' is what keeps the clip inactive.",
                },
                {
                    "title": "Consequence: $\\partial f/\\partial x_i(x,t)=\\varphi'(0)$",
                    "body": r"""Because $f(x+se_i,t)=\varphi(s)$ for all $|s|\le h$ — an interval around $s=0$ — the difference quotient $\frac{f(x+se_i,t)-f(x,t)}{s}=\frac{\varphi(s)-\varphi(0)}{s}$ for small $s\neq0$, and its limit is $\varphi'(0)$. Hence $\dfrac{\partial f}{\partial x_i}(x,t)$ exists and equals $\varphi'(0)$.""",
                    "why": r"The partial derivative is the derivative of the restriction to the coordinate line, and the restriction agrees with $\varphi$ in a neighbourhood of $0$.",
                },
                {
                    "title": "Taylor expansion with Lagrange remainder at $s=h$ and $s=-h$",
                    "body": r"""Tool (Taylor with Lagrange remainder, order 2): if $\varphi$ is $C^3$ on an interval containing $0$ and $s$, then there is $\xi$ strictly between $0$ and $s$ with
$$\varphi(s)=\varphi(0)+s\varphi'(0)+\tfrac{s^2}{2}\varphi''(0)+\tfrac{s^3}{6}\varphi'''(\xi).$$
Hypothesis holds: $\varphi$ is $C^3$ on $[-h,h]$ by assumption. Apply with $s=h$ and with $s=-h$:
$$\varphi(h)=\varphi(0)+h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)+\tfrac{h^3}{6}\varphi'''(\xi_+),\quad\xi_+\in(0,h),$$
$$\varphi(-h)=\varphi(0)-h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)-\tfrac{h^3}{6}\varphi'''(\xi_-),\quad\xi_-\in(-h,0).$$
Both remainders satisfy $\big|\tfrac{h^3}{6}\varphi'''(\xi_\pm)\big|\le\tfrac{Bh^3}{6}$ since $\xi_\pm\in[-h,h]$.""",
                    "why": r"The minus sign in front of $\tfrac{h^3}{6}\varphi'''(\xi_-)$ and in front of $h\varphi'(0)$ comes from $(-h)^3=-h^3$ and $(-h)^1=-h$; even powers keep their sign. That sign pattern is exactly what makes the central difference work in part (ii).",
                },
            ],
            "corner": r"""**Ties inside the segment.** If $j^\star$ shares the maximum with another class at some $s$ then $f$ can have a kink there; $f=\varphi$ may still hold but $\varphi$ is no longer the expression of 'the max' near the tie — uniqueness (as in the handout) avoids this. Part 3 is exactly the failing case.

**Clip active.** If $\varphi(s)\le-\kappa$ somewhere on the segment, $f=-\kappa$ there and $f$ is flat; gradients of $f$ are $0$ and a ZOO step does nothing.

**$h$ larger than the smooth zone.** If the unique-maximizer region is smaller than $h$ the expansion is false for the corresponding $s$: $h$ must be small enough for the assumption to hold.""",
            "final": r"""On the segment, $f(x+se_i,t)=\varphi(s)=(z_{j^\star}-z_t)(x+se_i)$, so $\partial f/\partial x_i(x,t)=\varphi'(0)$ and
$\varphi(\pm h)=\varphi(0)\pm h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)\pm\tfrac{h^3}{6}\varphi'''(\xi_\pm)$ with $\xi_+\in(0,h)$, $\xi_-\in(-h,0)$ and $|\varphi'''|\le B$.""",
            "further": r"""*Alternative:* the same expansion with the integral remainder $\tfrac12\int_0^{\pm h}(\pm h-r)^2\varphi'''(r)\,dr$ gives the same bound $\tfrac{B|h|^3}{6}$ since $\tfrac12\int_0^h(h-r)^2dr=\tfrac{h^3}{6}$ — and shows why $\tfrac16$ appears. *Bridge:* the teaching deck's `05-hessian-taylor` ('Lagrange remainder intuition').""",
        },
        # ------------------------------------------------------------------ 3.2(ii)
        {
            "n": "3.2ii",
            "label": r"Part 2(ii) (7 pts) — $|\hat g_i-\partial_if|\le Bh^2/6$, and $2d$ queries",
            "q": r"Bound $\big|\hat g_i-\partial f(x,t)/\partial x_i\big|\le c_0Bh^2$ with an explicit $c_0$ for $\hat g_i=\dfrac{f(x+he_i,t)-f(x-he_i,t)}{2h}$. Count the queries to estimate all $d$ coordinates.",
            "think": r"""Now I subtract the two expansions from (i). The terms that do not depend on the sign of $s$ ($\varphi(0)$ and $\varphi''(0)$) should cancel, leaving $2h\varphi'(0)$ plus a remainder of size $h^3$. Dividing by $2h$ gives the true derivative plus an error of order $h^2$, and I want the exact constant. Then I just count how many evaluations of $f$ the formula needs for $d$ coordinates.""",
            "notation": r"$\hat g_i$ = central-difference estimate of the $i$-th partial derivative; $\varphi,\xi_\pm,B$ as in (i); $c_0$ = the constant to be found.",
            "watch": r"The error is $O(h^2)$, *not* $O(h)$: the first-order error term of a one-sided difference cancels by symmetry. And $\hat g_i$ uses *two* values of $f$ per coordinate (it never uses $f(x)$ itself).",
            "in_words": r"Symmetric differences of a smooth function cancel all even-order Taylor terms. What survives of the third-order term is, after dividing by $2h$, an error of size $\tfrac{h^2}{6}\times$(third derivative). So the central difference is as accurate as $h^2$, and each coordinate costs two queries.",
            "example": r"""$\varphi(s)=\cos s$ at $0$: true derivative $\varphi'(0)=0$, $\varphi'''(s)=\sin s$, $B=\sin h\approx h$. Central difference $(\cos h-\cos(-h))/(2h)=0$ — error $0$, consistent with the bound (here the remainders cancel exactly because $\cos$ is even). Take $\varphi(s)=\sin s$: $\varphi'(0)=1$, $B=1$ ($|\cos|\le1$). $h=0.1$: $\hat g=\frac{\sin0.1-\sin(-0.1)}{0.2}=\frac{2\cdot0.0998334}{0.2}=0.998334$; error $1.67\cdot10^{-3}$, bound $Bh^2/6=1.667\cdot10^{-3}$ — essentially equal. And $h=0.05$: error $4.17\cdot10^{-4}$, four times smaller (second-order).""",
            "steps": [
                {
                    "title": "Subtract the two expansions",
                    "body": r"""From (i):
$$\varphi(h)-\varphi(-h)=2h\,\varphi'(0)+\tfrac{h^3}{6}\big(\varphi'''(\xi_+)+\varphi'''(\xi_-)\big).$$
The terms $\varphi(0)$ and $\tfrac{h^2}{2}\varphi''(0)$ appear with the *same* sign in both expansions and cancel; the terms with odd powers add. Since $f(x\pm he_i,t)=\varphi(\pm h)$ (step 1 of (i)):
$$\hat g_i=\frac{\varphi(h)-\varphi(-h)}{2h}=\varphi'(0)+\frac{h^2}{12}\big(\varphi'''(\xi_+)+\varphi'''(\xi_-)\big).$$""",
                    "why": r"Dividing $\tfrac{h^3}{6}(\cdot)$ by $2h$ gives $\tfrac{h^2}{12}(\cdot)$.",
                },
                {
                    "title": "Triangle inequality and the constant",
                    "body": r"""Since $\varphi'(0)=\partial f/\partial x_i(x,t)$ (step 2 of (i)):
$$\Big|\hat g_i-\frac{\partial f}{\partial x_i}(x,t)\Big|=\frac{h^2}{12}\big|\varphi'''(\xi_+)+\varphi'''(\xi_-)\big|\le\frac{h^2}{12}\big(|\varphi'''(\xi_+)|+|\varphi'''(\xi_-)|\big)\le\frac{h^2}{12}\cdot2B=\frac{B\,h^2}{6}.$$
So $\boxed{c_0=\tfrac16}$.""",
                    "why": r"Same as 'each remainder is at most $\tfrac{Bh^3}{6}$, their sum at most $\tfrac{Bh^3}{3}$, divided by $2h$'. In words: $\tfrac{B h^3/6+Bh^3/6}{2h}=\tfrac{Bh^2}{6}$.",
                },
                {
                    "title": "Is $\\tfrac16$ the best constant?",
                    "body": r"""Yes: take $\varphi(s)=\tfrac{B}{6}s^3$ (so $\varphi'''\equiv B$ and $\varphi'(0)=0$). Then $\hat g=\frac{Bh^3/6-(-Bh^3/6)}{2h}=\frac{Bh^2}{6}$, so the bound is attained and no smaller $c_0$ works for all admissible functions. (If $\varphi'''$ is continuous the intermediate value theorem even gives a single $\xi$ with error exactly $\tfrac{h^2}{6}\varphi'''(\xi)$.)""",
                    "why": r"'Optimal' here means: there is an admissible function (cubic) for which equality holds, so the constant cannot be lowered.",
                },
                {
                    "title": "Query count",
                    "body": r"""Each $\hat g_i$ needs $f(x+he_i,t)$ and $f(x-he_i,t)$; each evaluation of $f$ needs one query of $F$ at that point (the whole softmax vector comes back, which is all $f$ uses). The $2d$ points $x\pm he_i$ are distinct, so there is nothing to share: **$2d$ queries** for the full gradient estimate ($f(x)$ is not needed). Under the assumption for every coordinate $i$ (with constants $B_i\le B$) the estimate satisfies $\|\hat g-\nabla f\|_\infty\le\tfrac{Bh^2}{6}$ and $\|\hat g-\nabla f\|_2\le\sqrt d\,\tfrac{Bh^2}{6}$.""",
                    "why": r"A one-sided difference needs only $d+1$ queries (reusing $f(x)$) but its error is $O(h)$ (bound $\tfrac{B_2h}{2}$, $B_2$ a second-derivative bound): the extra $d-1$ queries buy one more order of $h$.",
                },
            ],
            "corner": r"""**Noise / rounding.** If each evaluation of $f$ carries error up to $\eta$, the estimate gets an extra $\le\eta/h$; total $\tfrac{Bh^2}{6}+\tfrac{\eta}{h}$, minimised at $h=(3\eta/B)^{1/3}$. Taking $h\to0$ is not free numerically.

**$B=0$** ($\varphi$ quadratic): the estimate is exact for every $h$ (central differences are exact for quadratics).

**Assumption broken** (kink, tie, active clip): the bound does not apply — see Part 3.

**Per-coordinate hypotheses.** The handout states them on the segment $x+se_i$; for the full vector they must hold for each $i$ (different $j^\star_i$ are fine).""",
            "final": r"""$\hat g_i=\varphi'(0)+\tfrac{h^2}{12}(\varphi'''(\xi_+)+\varphi'''(\xi_-))$, hence $\boxed{\big|\hat g_i-\partial_{x_i}f(x,t)\big|\le\tfrac16Bh^2}$ ($c_0=1/6$, attained by $\varphi=\tfrac B6s^3$). Estimating all $d$ coordinates costs $\boxed{2d}$ queries.""",
            "further": r"""*Sample question:* $\varphi(s)=e^{2s}$ near $0$, $h=0.1$, bound? $B=8e^{0.2}=9.77$, bound $9.77\cdot0.01/6=0.0163$; actual $|\sinh(0.2)/0.1-2|=0.0134$. *Reading:* ZOO (Chen et al. 2017) uses exactly these symmetric differences, coordinate by coordinate, and picks random coordinates per step to cut the $2d$ cost; practical notebook `P03_BlackBox` (coordinate-based ZOO part).""",
        },
        # ------------------------------------------------------------------ 3.3
        {
            "n": "3.3",
            "label": "Part 3 (8 pts) — the kink example",
            "q": r"One-dimensional, three-class, $t=1$, $z_1(x)=0$, $z_2(x)=1+x$, $z_3(x)=1-2x$. Find the one-sided derivatives of $f(x,1)$ at $x=0$. Evaluate $\hat g_1$ at zero and explain what its limit as $h\downarrow0$ says about differentiability.",
            "think": r"""This is the example where the hypotheses of Part 2 fail on purpose: at $x=0$ two competitors, classes 2 and 3, *tie* ($z_2=z_3=1$), so the inner max is a max of two different lines and I expect a corner. I need to compute the function explicitly, get the slopes on each side, then compute the symmetric quotient and compare.""",
            "notation": r"$f(x):=f(x,1)$; $f'_+(0)=\lim_{s\downarrow0}\frac{f(s)-f(0)}{s}$ (right), $f'_-(0)=\lim_{s\uparrow0}\frac{f(s)-f(0)}{s}$ (left, with $s<0$); $\hat g_1(h)=\frac{f(h)-f(-h)}{2h}$.",
            "watch": r"The left derivative uses negative $s$ in the denominator: slope $=\frac{f(0)-f(-h)}{h}$ for the left side. Also $\kappa$ is not specified in the handout: I show the answer does not depend on $\kappa\ge0$.",
            "in_words": r"$f$ is the larger of two straight lines meeting at a corner. The slope to the right of the corner is the slope of one line, to the left the other. The symmetric quotient straddles the corner and returns a blend of the two slopes — a number that is the slope of neither line.",
            "example": r"""Numbers ($\kappa=0$): $f(0)=\max\{1,1,0\}=1$; $f(0.1)=\max\{1.1,0.8,0\}=1.1$; $f(-0.1)=\max\{0.9,1.2,0\}=1.2$. Right slope $(1.1-1)/0.1=1$. Left slope $(f(0)-f(-0.1))/0.1=(1-1.2)/0.1=-2$. Central: $(1.1-1.2)/0.2=-0.5$.""",
            "steps": [
                {
                    "title": "Write $f(x,1)$ explicitly",
                    "body": r"""With $t=1$: $z_2-z_1=1+x$, $z_3-z_1=1-2x$, so
$$f(x,1)=\max\{\,1+x,\ 1-2x,\ -\kappa\,\}.$$
Now $\max\{1+x,1-2x\}=1+\max\{x,-2x\}\ge1$ for every real $x$ (because $\max\{x,-2x\}\ge0$: it is $x$ if $x\ge0$ and $-2x>0$ if $x<0$). Since $-\kappa\le0<1$, the clip never activates, for any $\kappa\ge0$:
$$f(x,1)=1+\max\{x,-2x\}=\begin{cases}1+x,&x\ge0,\\ 1-2x,&x\le0.\end{cases}$$""",
                    "why": r"Checking that the clip $-\kappa$ is *irrelevant* here is the reason the answer is the same for all $\kappa\ge0$; the whole behaviour comes from the max of the two lines.",
                },
                {
                    "title": "One-sided derivatives at $0$",
                    "body": r"""$f(0)=1$. Right: for $s>0$, $\frac{f(s)-f(0)}{s}=\frac{1+s-1}{s}=1$, so $f'_+(0)=1$. Left: for $s<0$, $\frac{f(s)-f(0)}{s}=\frac{(1-2s)-1}{s}=-2$, so $f'_-(0)=-2$. They are different: $f'_+(0)=1\ne-2=f'_-(0)$.""",
                    "why": r"A function is differentiable at a point iff both one-sided derivatives exist and are equal. Here they are not, so $f$ is **not differentiable at $0$** (a corner/kink).",
                },
                {
                    "title": "The central-difference estimate at $0$",
                    "body": r"""For any $h>0$: $f(h)=1+h$ (right branch) and $f(-h)=1-2(-h)=1+2h$ (left branch). So
$$\hat g_1(h)=\frac{f(h)-f(-h)}{2h}=\frac{(1+h)-(1+2h)}{2h}=\frac{-h}{2h}=-\frac12\qquad\text{for every }h>0,$$
independent of $h$ and of $\kappa\ge0$. Hence $\lim_{h\downarrow0}\hat g_1(h)=-\tfrac12$.""",
                    "why": r"The two values $1+h$ and $1+2h$ are each on a different line, and the lines have different slopes, which is exactly what produces $-\frac12$.",
                },
                {
                    "title": "What the limit says",
                    "body": r"""Write $\hat g(h)=\tfrac12\Big(\frac{f(h)-f(0)}{h}+\frac{f(0)-f(-h)}{h}\Big)$ (add and subtract $f(0)$). As $h\downarrow0$ the two quotients tend to $f'_+(0)$ and $f'_-(0)$ respectively, so in general
$$\lim_{h\downarrow0}\hat g(h)=\tfrac12\big(f'_+(0)+f'_-(0)\big)=\tfrac12(1-2)=-\tfrac12 .$$
So: **the limit of the symmetric difference quotient exists although $f$ is not differentiable.** It equals the *average* of the one-sided slopes, a number strictly between $-2$ and $1$ that is neither of them. Existence of the central-difference limit is therefore *not* a proof of differentiability; differentiability needs $f'_+=f'_-$.""",
                    "why": r"Decomposing the symmetric quotient into a right and a left quotient is the whole argument; each half only sees one side of the corner.",
                },
                {
                    "title": "Consequence for ZOO",
                    "body": r"""$f$ is convex (max of affine functions) and $f(x)\ge1=f(0)$, so $x=0$ is the **global minimiser**; its subdifferential is $[-2,1]\ni0$. The estimate $-\tfrac12$ happens to lie in $[-2,1]$ (it is *a* subgradient), but it is not $0$: a ZOO descent step $x\leftarrow x-\eta\hat g=x+\eta/2$ *leaves* the minimiser and increases $f$ ($f(\eta/2)=1+\eta/2$). For a non-symmetric position of the kink relative to the sample points even the *value* of the limit changes with $h$: for $f=|x-a|$ with $|a|<h$, $\hat g=-a/h$. The $O(h^2)$ guarantee of Part 2 is void because its hypotheses (unique maximizer, $C^3$) fail at $x=0$.""",
                    "why": r"So kinks (ties between competitor classes, active clip boundaries) are the places where coordinate-wise ZOO gradient estimates are unreliable: they return something, but it is a blend, not a derivative.",
                },
            ],
            "corner": r"""**Away from $0$.** For $x>0$ the unique maximiser is class 2 and $f'=1$; for $x<0$ it is class 3 and $f'=-2$; at those points Part 2 applies as long as the segment $[x-h,x+h]$ does not contain the corner, i.e. $h<|x|$. For $h>|x|$ the segment crosses the kink and the estimate is again a blend, e.g. at $x=0.1$ and $h=0.2$: $f(0.3)=1.3$, $f(-0.1)=1.2$, $\hat g=0.25$ (neither slope).

**Clip.** With the clip active (larger negative regions, not possible here since $f\ge1$) one would get flat zero-gradient regions instead.

**'One-sided derivative' of the clipped part.** Not needed here: $f\ge1>-\kappa$.""",
            "final": r"""$f(x,1)=\max\{1+x,1-2x\}$ (for every $\kappa\ge0$), so $\boxed{f'_+(0)=1,\ f'_-(0)=-2}$; $\boxed{\hat g_1(h)=-\tfrac12}$ for every $h>0$, hence $\lim_{h\downarrow0}\hat g_1=-\tfrac12=\tfrac12(f'_++f'_-)$. The limit exists but $f$ is not differentiable at $0$ (kink; the tie $z_2=z_3$ breaks the unique-maximizer hypothesis), and the limit is neither one-sided slope.""",
            "further": r"""*Sample question:* same example with $z_3=1-3x$: right $1$, left $-3$, $\hat g=-1$. *Reading:* for convex piecewise-linear $f$ the average of the one-sided slopes is a subgradient, which is why symmetric ZOO still 'works on average' in practice, yet it can stall or oscillate near kinks (here at the minimiser). *Bridge:* in `P03_BlackBox` the coordinate-based ZOO attack is where such kinks (ties between classes, an active clip) can stall the optimisation.""",
        },
    ],
}
