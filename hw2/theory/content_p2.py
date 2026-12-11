# -*- coding: utf-8 -*-
"""Detailed walkthrough content, Problem 2 (adversarial training and robust risk)."""

PROBLEM = {
    "id": "p2",
    "title": "Problem 2. Adversarial Training and Robust Risk",
    "points": "20",
    "prompt": r"""Fix $\varepsilon\ge0$. For each $\theta$ and label $y$ the loss $x\mapsto\ell(\theta,x,y)$ is continuous (so its maximum on every closed ball is attained); the random variables inside the expectations are measurable and integrable. Adversarial training solves $\min_\theta\mathbb{E}_{(x,y)\sim D}\big[\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\big]$. Standard risk $R(\theta)=\mathbb{E}[\ell(\theta,x,y)]$, robust risk $R_{\rm rob}(\theta)=\mathbb{E}\big[\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\big]$.""",
    "parts": [
        # ------------------------------------------------------------------ 2.1
        {
            "n": "2.1",
            "label": r"Part 1 (7 pts) — $R_{\rm rob}\ge R$ and $0\le R_{\rm rob}-R\le L_\ell\varepsilon$",
            "q": r"Prove $R_{\rm rob}(\theta)\ge R(\theta)$. If the loss is $L_\ell$-Lipschitz in the input (uniformly in the relevant inputs and labels), prove $0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon$ and explain what this says about standard versus robust risk.",
            "think": r"""Two statements. First: letting the adversary move can never *help* the learner, so the robust risk is at least the standard risk — this should come from the fact that 'do nothing' ($\delta=0$) is one of the adversary's options. Second: if the loss cannot change faster than $L_\ell$ per unit of input movement, then moving by at most $\varepsilon$ can increase it by at most $L_\ell\varepsilon$, and that *pointwise* bound survives taking expectations.""",
            "notation": r"$m_\theta(x,y):=\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)$ is the worst-case loss at the data point $(x,y)$. So $R_{\rm rob}=\mathbb{E}[m_\theta(x,y)]$ and $R=\mathbb{E}[\ell(\theta,x,y)]$. $\theta$ is fixed throughout.",
            "watch": r"The *max sits inside* the expectation (one worst-case perturbation per data point), not outside; so $R_{\rm rob}\ne\max_\delta\mathbb{E}[\ell(x+\delta)]$ (a single common $\delta$ for the whole dataset).",
            "in_words": r"Pointwise: worst-case loss $\ge$ loss with no perturbation, and worst-case loss $\le$ loss with no perturbation plus (Lipschitz constant)$\times$(max movement). Then average over the data; averaging preserves $\le$ and $\ge$.",
            "example": r"""Take $d=1$, $\ell(\theta,x,y)=|x-1|$ (Lipschitz constant $L_\ell=1$), $\varepsilon=0.5$ and a dataset with three equally likely inputs $x\in\{0,1,3\}$ (labels irrelevant).

* $x=0$: $\ell=1$, worst case $\max_{|\delta|\le.5}|x+\delta-1|=1.5$, increase $0.5$;
* $x=1$: $\ell=0$, worst case $0.5$, increase $0.5$;
* $x=3$: $\ell=2$, worst case $2.5$, increase $0.5$.

So $R=(1+0+2)/3=1$, $R_{\rm rob}=(1.5+0.5+2.5)/3=1.5$, gap $=0.5=L_\ell\varepsilon$: the upper bound is attained here. (Note the middle point $x=1$ is a perfect point with loss $0$, yet the adversary still raises it to $0.5$.)""",
            "steps": [
                {
                    "title": "Pointwise lower bound: doing nothing is allowed",
                    "body": r"""For a fixed data point $(x,y)$ the perturbation $\delta=0$ satisfies $\|0\|_2=0\le\varepsilon$, so it is a feasible choice in the maximization. The maximum over a set is at least the value at any member of the set:
$$m_\theta(x,y)=\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\ \ge\ \ell(\theta,x+0,y)=\ell(\theta,x,y).$$""",
                    "why": r"This is why the hypothesis $\varepsilon\ge0$ matters: it guarantees that the zero vector lies in the ball.",
                },
                {
                    "title": "Take expectations (monotonicity of the expectation)",
                    "body": r"""Fact: if $U\le V$ almost surely and both are integrable, then $\mathbb{E}U\le\mathbb{E}V$. Proof: $V-U\ge0$ a.s., so $\mathbb{E}[V-U]\ge0$ (an integral of a non-negative function is non-negative), and $\mathbb{E}[V-U]=\mathbb{E}V-\mathbb{E}U$ by linearity (both integrable). Apply with $U=\ell(\theta,x,y)$, $V=m_\theta(x,y)$ — both are integrable by the handout's assumption:
$$R_{\rm rob}(\theta)=\mathbb{E}[m_\theta]\ge\mathbb{E}[\ell(\theta,x,y)]=R(\theta).$$
In particular $R_{\rm rob}-R\ge0$.""",
                    "why": r"I only need the pointwise inequality *almost surely*; measurability of $m_\theta$ is part of the stated assumptions (in general the max of a continuous function over a ball is a measurable function of $(x,y)$, but we do not need to prove it).",
                },
                {
                    "title": "Pointwise upper bound from the Lipschitz assumption",
                    "body": r"""The assumption says $|\ell(\theta,x_1,y)-\ell(\theta,x_2,y)|\le L_\ell\|x_1-x_2\|_2$. With $x_1=x+\delta$, $x_2=x$ and $\|\delta\|_2\le\varepsilon$:
$$\ell(\theta,x+\delta,y)\le\ell(\theta,x,y)+|\ell(\theta,x+\delta,y)-\ell(\theta,x,y)|\le\ell(\theta,x,y)+L_\ell\|\delta\|_2\le\ell(\theta,x,y)+L_\ell\varepsilon .$$
This holds for *every* feasible $\delta$, so it holds for the one that attains the maximum:
$$m_\theta(x,y)\le\ell(\theta,x,y)+L_\ell\varepsilon .$$""",
                    "why": r"An upper bound that is valid for every element of a set is valid for the maximum of the set. The constant $L_\ell$ being uniform in $(x,y)$ is what makes the right-hand side the same constant for every data point.",
                },
                {
                    "title": "Expectation again, and the sandwich",
                    "body": r"""Taking expectations (monotonicity from step 2; $\mathbb{E}[c]=c$ for a constant):
$$R_{\rm rob}(\theta)\le\mathbb{E}[\ell(\theta,x,y)]+L_\ell\varepsilon=R(\theta)+L_\ell\varepsilon .$$
Together with step 2: $\ 0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon.$""",
                    "why": r"Nothing like independence or a specific distribution $D$ was used: the inequality is pointwise first, so it holds for any $D$.",
                },
                {
                    "title": "What it means",
                    "body": r"""$R\le R_{\rm rob}\le R+L_\ell\varepsilon$. (i) Robust risk is a *pessimistic upper bound* on standard risk: a small robust risk forces a small standard risk. (ii) The *price of robustness* is at most $L_\ell\varepsilon$: if the loss is smooth in the input (small $L_\ell$) or $\varepsilon$ is small, robust and standard risks are close, so standard training already yields a nearly-robust objective. (iii) Conversely a large gap means the model is *sensitive*: the loss changes quickly under small input changes. (iv) The gap is zero for $\varepsilon=0$ and *can* be as large as $L_\ell\varepsilon$ (example above, linear loss), so the bound is tight in general; for deep networks $L_\ell$ is huge and the bound is vacuous in practice.""",
                    "why": r"This is why adversarial training is expected to cost a little standard accuracy but gives control of sensitivity: the two risks are tied together by the Lipschitz constant.",
                },
            ],
            "corner": r"""**Linear loss witness.** $\ell(x)=a^\top x$, $\|a\|_2=L_\ell$ has $\max_{\|\delta\|\le\varepsilon}a^\top(x+\delta)=a^\top x+\varepsilon L_\ell$, so the gap equals $L_\ell\varepsilon$ for every $D$: the constant cannot be improved.

**Non-uniform constant.** If $L_\ell$ depends on the example, $L_\ell(x,y)$, the same proof gives $R_{\rm rob}-R\le\varepsilon\,\mathbb{E}[L_\ell(x,y)]$.

**Non-Lipschitz loss (0–1 loss).** For $\ell=\mathbf 1[\text{wrong}]$ there is no finite $L_\ell$: a point sitting just on the correct side of the decision boundary has $\ell=0$ but $\max=1$, so $R_{\rm rob}-R$ can be as large as $1$ even for tiny $\varepsilon$ (it equals the probability mass within distance $\varepsilon$ of the boundary). The $L_\ell\varepsilon$ bound is a statement about *Lipschitz surrogate losses* such as cross-entropy on bounded logits.

**Only the ball matters.** The Lipschitz inequality is used only for pairs $(x+\delta,x)$ inside the ball; a local constant suffices.

**Max of a continuous function over a ball** exists because the ball is compact (the handout grants this). If it were only a supremum the same inequalities would hold with sup in place of max.""",
            "final": r"""$m_\theta(x,y)\ge\ell(\theta,x,y)$ (take $\delta=0$) and $m_\theta(x,y)\le\ell(\theta,x,y)+L_\ell\varepsilon$ (Lipschitz); averaging preserves both, so $\boxed{0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon}$. Standard risk is a lower bound for robust risk and the two differ by at most $L_\ell\varepsilon$ (tight for linear losses).""",
            "further": r"""*Sample question:* logistic loss $\log(1+e^{-y w^\top x})$ has $L_\ell=\|w\|_2$ (its derivative in the margin has absolute value $\le1$); so $R_{\rm rob}-R\le\varepsilon\|w\|_2$ — and for this loss the inner max is explicit: $\ell(\text{margin}-\varepsilon\|w\|)$, so one can compare. *Bridge:* the teaching deck's Lipschitz module (`13-lipschitz-stability`) and HW1 Problem 1; the adversarial-training objective is the one of the HW1 attack analysis (FGSM/PGD approximate the inner max).""",
        },
        # ------------------------------------------------------------------ 2.2
        {
            "n": "2.2",
            "label": r"Part 2 (7 pts) — first-order inner maximum $\ell+\varepsilon\|\nabla\ell\|$",
            "q": r"Assume $\ell$ is $C^2$ in the input near $x$ and use $\ell(\theta,x+\delta,y)\approx\ell(\theta,x,y)+\nabla_x\ell(\theta,x,y)^\top\delta$. Using Cauchy–Schwarz derive $\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\approx\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2$ and identify a perturbation attaining the maximum of the first-order approximation when $\nabla_x\ell\ne0$.",
            "think": r"""The inner maximization is hard (non-convex in $\delta$ for a neural net). The standard trick is to replace the loss by its tangent plane at $x$: then the maximization of a *linear* function over a Euclidean ball has a closed-form answer. I should (1) set up the approximation, (2) maximize the linear function using Cauchy–Schwarz and say exactly which $\delta$ attains it, and (3) be honest about how far the answer is from the true max — the handout writes '$\approx$'.""",
            "notation": r"$g:=\nabla_x\ell(\theta,x,y)\in\mathbb{R}^d$ (gradient w.r.t. the *input*, not $\theta$); $H(z):=\nabla_x^2\ell(\theta,z,y)$ the input Hessian; $\Lambda:=\sup_{\|z-x\|\le\varepsilon}\|H(z)\|_{\rm op}$ (finite when $\ell$ is $C^2$ on a neighbourhood of the closed ball, since $H$ is continuous on a compact set).",
            "watch": r"'$\approx$' hides an error of order $\varepsilon^2$; it is *not* an equality. The linear function has an exact max, the true loss has a max that differs from it by at most $\tfrac12\Lambda\varepsilon^2$ (derived in step 4).",
            "in_words": r"On the tangent plane the loss increases fastest in the direction of the gradient, at rate $\|g\|$ per unit length. Walking the full distance $\varepsilon$ in that direction gains $\varepsilon\|g\|$. Cauchy–Schwarz says nothing can do better.",
            "example": r"""$d=2$, $\ell(z)=z_1^2+z_2^2$ at $x=(3,4)$: $\ell(x)=25$, $g=(6,8)$, $\|g\|=10$. First-order prediction with $\varepsilon=0.1$: $25+0.1\cdot10=26$; maximizer $\delta^*=0.1\,(0.6,0.8)=(0.06,0.08)$. The true max of $\|z\|^2$ over the ball is at $x+0.1\,x/\|x\|$ and equals $(5+0.1)^2=26.01$. The error is $0.01=\tfrac12\Lambda\varepsilon^2$ with $\Lambda=2$ (the Hessian is $2I$): the error bound in step 4 is attained here. 1-D: $\ell(z)=z^2$, $x=2$, $\varepsilon=0.1$: prediction $4+0.4=4.4$, truth $2.1^2=4.41$.""",
            "steps": [
                {
                    "title": "What the Taylor approximation is and how wrong it can be",
                    "body": r"""Fix $\delta$ with $\|\delta\|_2\le\varepsilon$ and put $\varphi(t)=\ell(\theta,x+t\delta,y)$, $t\in[0,1]$ ($C^2$ when the ball lies in the region where $\ell$ is $C^2$; this is the extra requirement 'near each $x$' with $\varepsilon$ small enough). Integrate by parts once:
$$\int_0^1(1-t)\varphi''(t)\,dt=\big[(1-t)\varphi'(t)\big]_0^1+\int_0^1\varphi'(t)\,dt=-\varphi'(0)+\varphi(1)-\varphi(0).$$
Hence the Taylor formula with integral remainder
$$\ell(x+\delta)=\ell(x)+g^\top\delta+\int_0^1(1-t)\,\delta^\top H(x+t\delta)\delta\,dt .$$
(by the chain rule $\varphi'(0)=g^\top\delta$ and $\varphi''(t)=\delta^\top H(x+t\delta)\delta$). Since $|\delta^\top H\delta|\le\|H\|_{\rm op}\|\delta\|^2\le\Lambda\varepsilon^2$ and $\int_0^1(1-t)dt=\tfrac12$,
$$\big|\ell(x+\delta)-\ell(x)-g^\top\delta\big|\le\tfrac12\Lambda\varepsilon^2 .\qquad(\star)$$""",
                    "why": r"This is the precise meaning of '$\approx$': the tangent-plane error is at most $\tfrac12\Lambda\varepsilon^2$, uniformly over the ball. The derivation is local: I prove the remainder formula rather than quoting it.",
                },
                {
                    "title": r"Cauchy–Schwarz, proved: $g^\top\delta\le\|g\|\|\delta\|$",
                    "body": r"""If $g=0$ or $\delta=0$ both sides are $0$. Otherwise $0\le\big\|\,\|\delta\|g-\|g\|\delta\,\big\|^2=2\|g\|^2\|\delta\|^2-2\|g\|\|\delta\|\,g^\top\delta$; divide by $2\|g\|\|\delta\|>0$. Equality holds iff $\|\delta\|g=\|g\|\delta$, i.e. iff $\delta$ is a *non-negative multiple* of $g$. Therefore for every feasible $\delta$:
$$g^\top\delta\le\|g\|_2\|\delta\|_2\le\varepsilon\|g\|_2 .$$""",
                    "why": r"The expansion of the squared norm is the whole proof; no named theorem is needed. The second inequality uses $\|\delta\|\le\varepsilon$ and $\|g\|\ge0$.",
                },
                {
                    "title": "The bound is attained: the maximizer of the linear model",
                    "body": r"""If $g\ne0$ put $\delta^*=\varepsilon\,\dfrac{g}{\|g\|_2}$. Then $\|\delta^*\|_2=\varepsilon$ (feasible) and $g^\top\delta^*=\varepsilon\dfrac{g^\top g}{\|g\|}=\varepsilon\|g\|_2$, so the upper bound of step 2 is achieved:
$$\max_{\|\delta\|_2\le\varepsilon}\big(\ell(x)+g^\top\delta\big)=\ell(x)+\varepsilon\|g\|_2 .$$
For $\varepsilon>0$ it is the *unique* maximizer: equality in step 2 forces $\|\delta\|=\varepsilon$ and $\delta=c\,g$ with $c\ge0$, i.e. $c=\varepsilon/\|g\|$. If $g=0$ the linear model is constant in $\delta$, the max is $\ell(x)=\ell(x)+\varepsilon\cdot0$ and every $\delta$ (e.g. $\delta=0$) attains it.""",
                    "why": r"The maximum exists here for a simple reason — I produced the maximizer. (For the true loss existence follows from continuity on the compact ball, as the handout says.)",
                },
                {
                    "title": "How close is this to the true inner maximum?",
                    "body": r"""Let $m=\max_{\|\delta\|\le\varepsilon}\ell(x+\delta)$. *Upper:* by $(\star)$ and step 2, for each feasible $\delta$, $\ell(x+\delta)\le\ell(x)+g^\top\delta+\tfrac12\Lambda\varepsilon^2\le\ell(x)+\varepsilon\|g\|+\tfrac12\Lambda\varepsilon^2$; so $m\le\ell(x)+\varepsilon\|g\|+\tfrac12\Lambda\varepsilon^2$. *Lower:* $m\ge\ell(x+\delta^*)\ge\ell(x)+g^\top\delta^*-\tfrac12\Lambda\varepsilon^2=\ell(x)+\varepsilon\|g\|-\tfrac12\Lambda\varepsilon^2$. Hence
$$\Big|\,m-\big(\ell(x)+\varepsilon\|g\|_2\big)\Big|\le\tfrac12\Lambda\varepsilon^2 .$$
Also $\ell(x+\delta^*)\ge m-\Lambda\varepsilon^2$: the first-order attack $\delta^*$ is within $\Lambda\varepsilon^2$ of the best attack.""",
                    "why": r"This turns 'approximately' into a theorem with an explicit error, and shows that the approximation is first-order accurate: the error is $O(\varepsilon^2)$ while the main term is $O(\varepsilon)$.",
                },
            ],
            "corner": r"""**$\nabla_x\ell=0$.** The maximizer is not unique (any $\delta$ ties on the linear model) and the formula says 'no gain', but the true loss may still increase by up to $\tfrac12\Lambda\varepsilon^2$ (curvature), e.g. $\ell(z)=\tfrac\Lambda2z^2$ at $x=0$: $g=0$ but $\max=\tfrac\Lambda2\varepsilon^2$. This is the reason part 3 needs a caveat.

**$\varepsilon=0$.** Max is $\ell(x)$, formula consistent.

**Other norms.** For $\|\delta\|_\infty\le\varepsilon$ the maximizer is $\varepsilon\operatorname{sign}(g)$ and the value $\ell+\varepsilon\|g\|_1$ (FGSM of HW1): the answer is the dual norm of the gradient. For $\ell_2$ it is the $\ell_2$ norm again (self-dual).

**Not exactly the loss maximizer.** $\delta^*$ is the one-step $\ell_2$ 'fast gradient method' direction; it maximizes the *model*, not the loss.""",
            "final": r"""Cauchy–Schwarz gives $g^\top\delta\le\|g\|\|\delta\|\le\varepsilon\|g\|$, attained at $\boxed{\delta^*=\varepsilon\,\nabla_x\ell/\|\nabla_x\ell\|_2}$ (unique for $\varepsilon>0$, $g\ne0$). So $\max_{\|\delta\|\le\varepsilon}\ell(x+\delta)\approx\ell(x)+\varepsilon\|\nabla_x\ell\|_2$, with error at most $\tfrac12\Lambda\varepsilon^2$ ($\Lambda$ = sup of the input-Hessian operator norm on the ball): first-order exact, not exact.""",
            "further": r"""*Bridge:* teaching deck `14-fgsm` ('First-order Taylor model of the loss', 'When the linear approximation fails') and `05-hessian-taylor` ('Lagrange remainder intuition'); the $\ell_\infty$ analogue is HW1's FGSM analysis. *Sample question:* maximize $a^\top\delta$ over $\|\delta\|_2\le\varepsilon$ for $a=(3,4)$: $\varepsilon\cdot5$ at $\delta=\varepsilon(0.6,0.8)$. *Further:* PGD iterates this step with projection onto the ball and re-linearization each step, which is what repairs the $O(\varepsilon^2)$ error.""",
        },
        # ------------------------------------------------------------------ 2.3
        {
            "n": "2.3",
            "label": r"Part 3 (6 pts) — AT $\approx$ gradient-norm regularization; its limitation",
            "q": r"Using part 2, show adversarial training is approximately $\min_\theta\mathbb{E}_{(x,y)\sim D}[\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2]$. Explain mathematically why the extra term penalizes local input sensitivity, and discuss one important limitation: when do higher-order Taylor terms become significant?",
            "think": r"""Part 2 replaced the inner max by a closed form. Now I substitute it inside the expectation, use linearity of expectation to split off a regularizer, and then interpret that regularizer: $\|\nabla_x\ell\|$ should be a measure of how fast the loss changes when the input is wiggled. Finally I must say when the tangent-plane picture is misleading — the answer is controlled by the remainder $\tfrac12\Lambda\varepsilon^2$ from part 2.""",
            "notation": r"$\mathcal{R}_{\rm reg}(\theta)=\mathbb{E}[\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2]=R(\theta)+\varepsilon\,\mathbb{E}\|\nabla_x\ell\|_2$ = the regularized objective; $\Lambda$ as in part 2 (uniform bound on the input Hessian over the balls).",
            "watch": r"The gradient in the penalty is with respect to the **input** $x$, while the optimization is over $\theta$: training the regularized objective needs derivatives of $\|\nabla_x\ell\|$ w.r.t. $\theta$ ('double backpropagation'), and the norm is *not squared* (so it is non-smooth where $\nabla_x\ell=0$).",
            "in_words": r"Instead of 'find the worst point in the ball and train on it', the first-order view says 'train on the clean point, but also push down how steeply the loss rises around it'. The steeper the loss, the more an $\varepsilon$-move can hurt, so the penalty is exactly the first-order damage $\varepsilon\|\nabla_x\ell\|$.",
            "example": r"""Logistic regression, $\ell=\log(1+e^{-m})$ with margin $m=y\,w^\top x$, $\|w\|_2=1$, point with $m=2$, $\varepsilon=0.1$. Here $\nabla_x\ell=-\sigma(-m)\,y\,w$, so $\|\nabla_x\ell\|=\sigma(-2)\approx0.1192$. Regularized value: $\ell(2)+0.1\cdot0.1192=0.1269+0.0119=0.1388$. Exact worst case: the loss decreases with the margin and the worst perturbation lowers the margin by $\varepsilon\|w\|=0.1$, giving $\ell(1.9)=0.1393$. Relative error $\approx0.4\%$ — the first-order picture is excellent for small $\varepsilon$ and a smooth loss. At $\varepsilon=2$ the penalty form gives $0.1269+0.2384=0.365$ while the truth is $\ell(0)=0.693$: nearly twice as large.""",
            "steps": [
                {
                    "title": "Plug part 2 into the expectation",
                    "body": r"""For each $(x,y)$, part 2 gives $\max_{\|\delta\|\le\varepsilon}\ell(\theta,x+\delta,y)=\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2+r_\theta(x,y)$ with $|r_\theta|\le\tfrac12\Lambda\varepsilon^2$. Take expectations (linearity):
$$R_{\rm rob}(\theta)=R(\theta)+\varepsilon\,\mathbb{E}\|\nabla_x\ell(\theta,x,y)\|_2+\mathbb{E}[r_\theta],\qquad|\mathbb{E}r_\theta|\le\tfrac12\Lambda\varepsilon^2 .$$
Dropping the last term, $\min_\theta R_{\rm rob}(\theta)\approx\min_\theta\mathbb{E}[\ell+\varepsilon\|\nabla_x\ell\|_2]$, and the two objectives differ by at most $\tfrac12\Lambda\varepsilon^2$ for each $\theta$ (if the Hessian bound is uniform in $\theta$ the minimum values differ by at most the same amount).""",
                    "why": r"Linearity of expectation splits the sum; integrability of $\|\nabla_x\ell\|_2$ is part of the standing integrability assumption.",
                },
                {
                    "title": r"Why $\varepsilon\|\nabla_x\ell\|_2$ measures local sensitivity",
                    "body": r"""For a unit direction $u$ the directional derivative of the loss is $\nabla_x\ell^\top u$, the instantaneous rate of change of the loss per unit input movement along $u$. By Cauchy–Schwarz (part 2) $\max_{\|u\|=1}\nabla_x\ell^\top u=\|\nabla_x\ell\|_2$, attained at $u=\nabla_x\ell/\|\nabla_x\ell\|$. So $\|\nabla_x\ell\|_2$ is *exactly* the steepest local rate of increase of the loss; a movement of length $\varepsilon$ in the worst direction raises the loss by about $\varepsilon\|\nabla_x\ell\|$. Penalizing it therefore forces the loss surface to be flat around the data points (small first-order response in *every* direction), and a model with a small penalty has a small local Lipschitz constant $\|\nabla_x\ell\|$ at the training points.""",
                    "why": r"This links the penalty to part 2.1: there the *global* Lipschitz constant $L_\ell$ bounded the gap; here the *local* constant $\|\nabla_x\ell\|$ plays that role at each data point.",
                },
                {
                    "title": "What the penalty is made of (chain rule)",
                    "body": r"""For cross-entropy on logits $z(x)$ with softmax $p$, $\nabla_x\ell=J_z(x)^\top(p-e_y)$ where $J_z$ is the logit Jacobian. So $\|\nabla_x\ell\|\le\|J_z\|_{\rm op}\,\|p-e_y\|_2$: the penalty is small if the network is locally flat ($J_z$ small) **or** if it is confidently right ($p\approx e_y$). The regularizer thus pushes toward flat *and* confident predictions.""",
                    "why": r"The second factor shows a side effect: well-classified points contribute almost no penalty, so the regularizer concentrates on points near the decision boundary.",
                },
                {
                    "title": "Limitation: higher-order terms",
                    "body": r"""The true inner maximum is within $\tfrac12\Lambda\varepsilon^2$ of $\ell+\varepsilon\|\nabla_x\ell\|$ (part 2 step 4). The second-order term matters when it is comparable to the first-order term, $\tfrac12\Lambda\varepsilon^2\gtrsim\varepsilon\|g\|$, i.e. $\varepsilon\gtrsim2\|g\|/\Lambda$:

* **large $\varepsilon$**, or **high curvature $\Lambda$** (deep nets can have very curved loss surfaces);
* **small gradient but large curvature**: e.g. $\ell(z)=\tfrac\Lambda2z^2$ at $x=0$ has $\nabla\ell=0$, so the penalty is $0$, but the true worst-case loss is $\tfrac\Lambda2\varepsilon^2$ (with $\Lambda=10^4$, $\varepsilon=0.1$: $50$). The penalty says 'perfectly insensitive' while an attack gains $50$;
* **Piecewise-linear (ReLU) networks** have zero Hessian inside each linear region, so the first-order model is exact *inside* a region, but the ball of radius $\varepsilon$ can cross region boundaries (kinks) where the gradient jumps; the loss is not $C^2$ there and the Taylor model sees only the local linear piece;
* the gradient can be **masked** (saturated softmax, shattered gradients): training can drive $\|\nabla_x\ell\|$ to zero at the data points without flattening the loss on the ball, giving a false sense of robustness (a multi-step attack still finds high loss).

For *convex* $\ell$ in $x$ the tangent plane underestimates: $\ell(x+\delta)\ge\ell(x)+g^\top\delta$, so the regularized objective is a *lower* bound on $R_{\rm rob}$ and cannot certify anything.""",
                    "why": r"The honest reading of '$\approx$': first-order accuracy is a statement about small $\varepsilon$ and smooth losses; adversarial training with PGD uses the true inner max (multi-step) precisely to avoid depending on it.",
                },
            ],
            "corner": r"""**$\varepsilon\to0$:** penalty vanishes and we recover standard training; **$\varepsilon$ large:** penalty dominates and the model may underfit.

**Where $\nabla_x\ell=0$** the penalty $\|\cdot\|_2$ is not differentiable in $\theta$ (practice: squared norm or finite-difference double backprop).

**ReLU and $C^2$.** The handout's $C^2$ assumption is false for ReLU networks (kinks), so for them the Taylor remainder formula is only valid inside a linear region and 'approximately' must be read more loosely; the cross-entropy over piecewise-linear logits is still non-quadratic inside a region.

**Mean vs max.** The regularizer averages first-order damage over the data; it is not a worst-case certificate.""",
            "final": r"""$R_{\rm rob}(\theta)=R(\theta)+\varepsilon\,\mathbb{E}\|\nabla_x\ell\|_2+O(\varepsilon^2)$, so adversarial training $\approx\min_\theta\mathbb{E}[\ell+\varepsilon\|\nabla_x\ell\|_2]$, an input-gradient-norm regularizer: $\|\nabla_x\ell\|_2=\max_{\|u\|=1}\nabla_x\ell^\top u$ is the steepest local rate of loss increase. Limitation: the dropped remainder is up to $\tfrac12\Lambda\varepsilon^2$, which matters for large $\varepsilon$, high curvature (even with $\nabla_x\ell=0$) and piecewise-linear networks whose kinks lie inside the ball; gradient masking can also fool the penalty.""",
            "further": r"""*Reading:* gradient regularization / double backpropagation (Drucker & LeCun 1992; Ross & Doshi-Velez 2018) and Simon-Gabriel et al. 2019 ('First-order adversarial vulnerability') for the formal link between $\varepsilon\|\nabla_x\ell\|$ and adversarial damage. *Sample question:* for $\ell(z)=\log(1+e^{-w^\top z})$ with $\|w\|=2$, give the regularized objective at margin $1$ and $\varepsilon=0.05$: $\ell(1)+0.05\cdot2\,\sigma(-1)$. *Bridge:* the practical notebooks use query-based attacks precisely when no gradient is available — the first-order view above then has to be replaced by estimated gradients (Problems 3–4).""",
        },
    ],
}
