# -*- coding: utf-8 -*-
"""Detailed walkthrough content, Problem 1 (certified robustness)."""

PROBLEM = {
    "id": "p1",
    "title": "Problem 1. Certified Robustness",
    "points": "20",
    "prompt": r"""Binary classifier $c(x)=\operatorname{sign}(g(x))$ with $g:\mathbb{R}^d\to\mathbb{R}$, radius $\varepsilon\ge 0$, adversary $\|\delta\|_2\le\varepsilon$. $g$ is $C^1$ on an open set containing the closed ball $B_2(x,\varepsilon)=\{z:\|z-x\|_2\le\varepsilon\}$ and $\|\nabla g(z)\|_2\le L_g$ on that ball ($L_g>0$).""",
    "parts": [
        # ------------------------------------------------------------------ 1.1
        {
            "n": "1.1",
            "label": r"Part 1 (6 pts) — mean-value radius $\varepsilon<m/L_g$",
            "q": r"Suppose $g(x)=m>0$. Using the mean-value theorem and Cauchy–Schwarz, prove that $\varepsilon<m/L_g$ guarantees $c(x+\delta)=c(x)$ for every $\|\delta\|_2\le\varepsilon$. Explain why failure of this condition does not imply that an adversarial example exists.",
            "think": r"""I have a score $g$ that is positive at my point $x$ (value $m$), and I know its slope is never larger than $L_g$ anywhere on the ball the adversary can reach. The adversary wants the sign to flip, i.e. wants $g(x+\delta)\le 0$. So the question is: how much can $g$ *drop* when I walk a distance at most $\varepsilon$, if I am only allowed to use "the slope is at most $L_g$"? If the largest possible drop $L_g\varepsilon$ is still smaller than the starting height $m$, the score stays positive and the sign cannot change. Part two asks me to be honest that this is a *sufficient* test, not an iff.""",
            "notation": r"$x$ = the clean input, $m=g(x)>0$ its score; $\delta$ = perturbation with $\|\delta\|_2\le\varepsilon$; $L_g$ = bound on $\|\nabla g(z)\|_2$ over the whole closed ball $B_2(x,\varepsilon)$; $\operatorname{sign}$ = $+1$ for positive, $-1$ for negative (value $0$ is a tie — see the corner box).",
            "watch": r"The mean-value theorem I use is the *one-variable* one, applied to $\varphi(t)=g(x+t\delta)$, not a vector-valued version (that one is false). And $L_g$ must bound the gradient on the ball *of the radius I am certifying*, not just at $x$.",
            "in_words": r"Height $m$, maximum steepness $L_g$, walking distance $\varepsilon$: the score can lose at most (steepness)$\times$(distance). If that loss is smaller than the height, the score never reaches zero. The mean-value theorem is just the precise way of saying 'the average slope along the walk is some actual slope somewhere on the walk', and Cauchy–Schwarz turns the slope along my direction into $\|\nabla g\|\,\|\delta\|$.",
            "example": r"""Take $d=1$, $g(z)=2z-1$ and $x=3$. Then $m=g(3)=5$, $g'\equiv 2$, so $L_g=2$ and the claim says $\varepsilon<5/2$ is safe. Check by hand: $g(3+\delta)=5+2\delta\ge 5-2\varepsilon>0$ exactly when $\varepsilon<2.5$, and at $\delta=-2.5$ the score is exactly $0$. So in this linear toy the radius $m/L_g$ is not just sufficient, it is the exact boundary. In $d=2$ with $g(z)=a^\top z+b$, $\|a\|=L_g$, the worst direction is $\delta=-\varepsilon a/\|a\|$, giving $g=m-\varepsilon L_g$ again.""",
            "steps": [
                {
                    "title": "Reduce the 2-D/high-D statement to a one-variable function",
                    "body": r"""Fix any $\delta$ with $\|\delta\|_2\le\varepsilon$ and define $\varphi(t)=g(x+t\delta)$ for $t\in[0,1]$. The segment $\{x+t\delta:t\in[0,1]\}$ lies in the closed ball (the ball is convex and contains $x$ and $x+\delta$), and $g$ is $C^1$ on an open set containing the ball, so $\varphi$ is $C^1$ on an open interval containing $[0,1]$. By the chain rule $\varphi'(t)=\nabla g(x+t\delta)^\top\delta$.""",
                    "why": r"Why this trick: the mean-value theorem is a statement about a function of one real variable. Slicing $g$ along the line from $x$ to $x+\delta$ turns my $d$-dimensional question into a one-dimensional one without losing anything I need.",
                },
                {
                    "title": "Mean-value theorem (1-D)",
                    "body": r"""Statement: if $\varphi$ is continuous on $[0,1]$ and differentiable on $(0,1)$ there is $\tau\in(0,1)$ with $\varphi(1)-\varphi(0)=\varphi'(\tau)$. Hypotheses hold because $\varphi$ is $C^1$ (previous step). Hence
$$g(x+\delta)-g(x)=\varphi(1)-\varphi(0)=\nabla g(x+\tau\delta)^\top\delta\qquad\text{for some }\tau\in(0,1).$$""",
                    "why": r"The point $x+\tau\delta$ is *on the segment*, hence in $B_2(x,\varepsilon)$, so my gradient bound $L_g$ applies at that point even though I do not know $\tau$.",
                },
                {
                    "title": "Cauchy–Schwarz, proved locally",
                    "body": r"""Claim: for $a,b\in\mathbb{R}^d$, $a^\top b\le\|a\|\,\|b\|$. Proof: if $a=0$ or $b=0$ both sides are $0$. Otherwise expand
$$0\le\big\|\,\|b\|a-\|a\|b\,\big\|^2=\|b\|^2\|a\|^2-2\|a\|\|b\|\,a^\top b+\|a\|^2\|b\|^2=2\|a\|\|b\|\big(\|a\|\|b\|-a^\top b\big),$$
and divide by $2\|a\|\|b\|>0$ to get $a^\top b\le\|a\|\|b\|$. Applying it to $a=-\nabla g(x+\tau\delta)$ and to $a=\nabla g(x+\tau\delta)$ (so I get the bound on $|a^\top b|$), with $b=\delta$:
$$\big|\nabla g(x+\tau\delta)^\top\delta\big|\le\|\nabla g(x+\tau\delta)\|_2\,\|\delta\|_2\le L_g\,\varepsilon .$$""",
                    "why": r"First inequality is Cauchy–Schwarz; the second uses (i) $\|\nabla g(x+\tau\delta)\|\le L_g$ because the point is in the ball, (ii) $\|\delta\|\le\varepsilon$.",
                },
                {
                    "title": "Lower-bound the perturbed score and read off the sign",
                    "body": r"""From steps 2–3: $g(x+\delta)\ge g(x)-L_g\varepsilon=m-L_g\varepsilon$. If $\varepsilon<m/L_g$ then $L_g\varepsilon<m$ (multiply by $L_g>0$), so $g(x+\delta)>0$ strictly. Since $g(x+\delta)>0$ and $g(x)=m>0$,
$$c(x+\delta)=\operatorname{sign}(g(x+\delta))=+1=c(x)\quad\text{for every }\|\delta\|_2\le\varepsilon .$$
For $\delta=0$ nothing moves ($g(x+\delta)=m>0$), and for $\varepsilon=0$ the condition $0<m/L_g$ holds.""",
                    "why": r"I need the *strict* inequality $g(x+\delta)>0$ so the sign is unambiguous; with $\ge 0$ a score of exactly $0$ would be a tie whose label depends on the convention for $\operatorname{sign}(0)$.",
                },
                {
                    "title": "Why failing the condition does not give an adversarial example",
                    "body": r"""The proof only shows the *lower bound* $g(x+\delta)\ge m-L_g\varepsilon$. When $\varepsilon\ge m/L_g$ this lower bound is $\le 0$, which merely says 'the bound no longer rules out a flip'. It is a bound, not a value. Two concrete reasons the true score can still stay positive:

(a) *The slope bound is not attained along any single path.* Take $d=1$, $x=0$, $g(z)=1+0.05\sin(20z)$. Then $g'(z)=\cos(20z)$, so $L_g=1$ is the best possible constant, and $m=g(0)=1$, so the test certifies $\varepsilon<1$ only. But $g(z)\ge 0.95>0$ for **every** $z\in\mathbb{R}$: for $\varepsilon=5$ the test fails ($5\not<1$) and yet no $\delta$ at all flips the sign. The slope is $\pm1$ locally but it keeps changing sign, so the score oscillates instead of descending.

(b) *The constant $L_g$ may simply be loose.* If all I know is a pessimistic bound, e.g. $g(z)=z$ at $x=1$ with the valid-but-wasteful constant $L_g=10$, the test certifies only $\varepsilon<0.1$, but in truth every $\varepsilon<1$ is safe.""",
                    "why": r"To claim 'adversarial example exists' I would have to *exhibit* a $\delta$ with $g(x+\delta)\le 0$. A sufficient condition failing never exhibits anything.",
                },
            ],
            "corner": r"""**Tie at $\varepsilon=m/L_g$.** For the linear $g(z)=a^\top z+b$ with $\|a\|=L_g$, $\delta=-\varepsilon a/\|a\|$ gives $g(x+\delta)=m-L_g\varepsilon=0$ exactly: the score is $0$ and $\operatorname{sign}(0)$ is not $+1$ in general. So the strict inequality cannot be weakened to $\le$ without extra conventions.

**Where is $L_g$ measured?** The hypothesis bounds the gradient on $B_2(x,\varepsilon)$ for the same $\varepsilon$ I am certifying. If I only know $L_g(r)=\sup_{B_2(x,r)}\|\nabla g\|$ as a function of $r$ (non-decreasing in $r$), the certified radius is the largest $\varepsilon$ with $\varepsilon\,L_g(\varepsilon)<m$.

**Negative side.** If $g(x)=-m<0$ apply the result to $-g$: same radius.

**$\varepsilon\to0$.** The condition is automatically true; no perturbation means no change.""",
            "final": r"""For $g(x)=m>0$, any $\varepsilon<m/L_g$ gives $g(x+\delta)\ge m-L_g\varepsilon>0$ for all $\|\delta\|_2\le\varepsilon$, hence $c(x+\delta)=c(x)$. The condition is only **sufficient**: it is tight for linear $g$ (equality $\varepsilon=m/L_g$ is a tie), but for general $g$ it can fail while no adversarial example exists (e.g. $g=1+0.05\sin(20z)$ with $L_g=1$, $m=1$, $\varepsilon=5$, or any case with a loose $L_g$).""",
            "further": r"""*Bridge.* This is the same 'gradient bound $\times$ distance' move as the Lipschitz module of the teaching deck (`13-lipschitz-stability`) and HW1 Problem 1; here the Lipschitz constant is *local* (gradient bound on the ball) rather than global. *Sample question:* for $g(z)=\tanh(w^\top z)$ with $\|w\|=3$, $g(x)=0.9$, what radius does this give? ($L_g=3$, $m=0.9$, $\varepsilon<0.3$; the true radius is larger because $\tanh$ flattens — compare with the exact $\tanh^{-1}(0.9)/3\approx0.49$ along $w$, which shows the local-gradient bound at $x$ alone would be wrong and the ball-wide sup is essential.) *Further reading:* Cohen–Rosenfeld–Kolter style randomized smoothing turns exactly this into a certificate by making the smoothed score Lipschitz automatically.""",
        },
        # ------------------------------------------------------------------ 1.2
        {
            "n": "1.2",
            "label": r"Part 2 (8 pts) — multiclass margin radius $\varepsilon<M/(2L_z)$",
            "q": r"Multiclass: logits $z_1,\dots,z_K$, $\hat y=\arg\max_j z_j(x)$ unique, each logit is $L_z$-Lipschitz in $\ell_2$, margin $M(x)=z_{\hat y}(x)-\max_{j\ne\hat y}z_j(x)>0$. Derive and prove a certified radius (strict inequality) so that the prediction stays $\hat y$ for all $\|\delta\|_2\le\varepsilon$.",
            "think": r"""Same idea as part 1 but now there are $K$ competing scores. The prediction changes only if some wrong class $j$ overtakes the predicted class $\hat y$. So I need to control the *gap* $z_{\hat y}-z_j$ for every $j\ne\hat y$. I know each individual logit can move by at most $L_z\|\delta\|$, so I have to ask: how much can the gap shrink? Then I find the largest $\varepsilon$ for which the gap stays positive, and check that the constant (a '2' will appear) is not an accident.""",
            "notation": r"$z_j(x)$ = $j$-th logit; $\hat y$ = predicted class at the clean $x$; $M=M(x)$ = gap between the best and second-best logit at $x$; $L_z$ = per-logit Lipschitz constant, $|z_j(x+\delta)-z_j(x)|\le L_z\|\delta\|_2$.",
            "watch": r"$M$ is a gap between *two* logits, but each logit moves by up to $L_z\|\delta\|$ — in *opposite* directions in the worst case — so the gap moves by up to $2L_z\|\delta\|$, not $L_z\|\delta\|$. Forgetting one of the two movers gives a radius twice too large, which is wrong.""",
            "in_words": r"Two runners: the leader $\hat y$ and the runner-up $j$. A perturbation can slow the leader by at most $L_z\|\delta\|$ and speed the runner-up by at most $L_z\|\delta\|$. They are $M$ apart. They can only swap places once the combined movement $2L_z\|\delta\|$ eats the whole lead $M$. So the lead is safe as long as $2L_z\varepsilon<M$.""",
            "visual": r"A number line with two dots, leader at height $z_{\hat y}$ and runner-up at height $z_{\hat y}-M$. Each dot can slide by $\pm L_z\varepsilon$; the worst case slides them toward each other, so they meet when $2L_z\varepsilon=M$ (tie) and cross after that.",
            "example": r"""Numbers: $K=3$, $z(x)=(5,\,3,\,0)$, so $\hat y=1$, $M=5-3=2$, $L_z=1$. The claim: $\varepsilon<M/(2L_z)=1$. Check the worst case at $\varepsilon=0.9$: leader can fall to $5-0.9=4.1$, runner-up can rise to $3+0.9=3.9$, and $4.1>3.9$; the third class can reach only $0.9$. At $\varepsilon=1$ they could be $4$ and $4$: a tie. So the radius is $1$, not $2$ (the mistake of counting only one mover would suggest $\varepsilon<M/L_z=2$).""",
            "steps": [
                {
                    "title": "Move of one logit (the Lipschitz assumption, used as a two-sided bound)",
                    "body": r"""Fix $\delta$ with $\|\delta\|_2\le\varepsilon$. The hypothesis $|z_j(x+\delta)-z_j(x)|\le L_z\|\delta\|_2$ unfolds to two one-sided bounds for every class $j$:
$$z_j(x+\delta)\ge z_j(x)-L_z\|\delta\|_2,\qquad z_j(x+\delta)\le z_j(x)+L_z\|\delta\|_2 .$$""",
                    "why": r"Absolute value $|u|\le c$ means $-c\le u\le c$. I use the lower side for the leader and the upper side for every challenger.",
                },
                {
                    "title": r"Gap between the leader and a fixed challenger $j\ne\hat y$",
                    "body": r"""Use the lower bound for $\hat y$ and the upper bound for $j$:
$$z_{\hat y}(x+\delta)-z_j(x+\delta)\ \ge\ \big(z_{\hat y}(x)-L_z\|\delta\|\big)-\big(z_j(x)+L_z\|\delta\|\big)=\big(z_{\hat y}(x)-z_j(x)\big)-2L_z\|\delta\|_2 .$$
By definition of $M$, $z_{\hat y}(x)-z_j(x)\ge M$ for every $j\ne\hat y$ (the maximum of $z_j$ over $j\ne\hat y$ is $z_{\hat y}-M$). Therefore
$$z_{\hat y}(x+\delta)-z_j(x+\delta)\ \ge\ M-2L_z\|\delta\|_2\ \ge\ M-2L_z\varepsilon\qquad\forall j\ne\hat y .$$""",
                    "why": r"Subtracting an *upper* bound for $z_j$ (a bigger number) makes the difference smaller, so the inequality direction is right. The factor $2$ is one $L_z\|\delta\|$ from each of the two logits involved.",
                },
                {
                    "title": "Strict positivity of every gap and conclusion",
                    "body": r"""If $\varepsilon<\dfrac{M}{2L_z}$ then $2L_z\varepsilon<M$, so $M-2L_z\varepsilon>0$ and therefore $z_{\hat y}(x+\delta)>z_j(x+\delta)$ for **every** $j\ne\hat y$ and every $\|\delta\|_2\le\varepsilon$. Hence $\hat y$ is the *unique* maximizer at $x+\delta$, i.e. $\arg\max_j z_j(x+\delta)=\hat y$.""",
                    "why": r"Strict inequality for all $j$ at once is exactly 'unique argmax equals $\hat y$' — no ties left to break.",
                },
                {
                    "title": "Is the constant 2 optimal? (tightness witness)",
                    "body": r"""Take $d=1$, $K=2$, $z_1(x)=L_zx$, $z_2(x)=-L_zx$ (each $L_z$-Lipschitz) and the point $x=a>0$. Then $M=2L_za$ and the perturbation $\delta=-a$ has $\|\delta\|=a=M/(2L_z)$ and gives $z_1=z_2=0$: a tie. So for these Lipschitz hypotheses the radius $M/(2L_z)$ cannot be enlarged: at $\varepsilon=M/(2L_z)$ a tie (hence possibly a flipped prediction) occurs, and for $\varepsilon>M/(2L_z)$ the prediction flips.""",
                    "why": r"'Optimal' means: there is an admissible classifier for which the guarantee is false at any larger radius. That is exactly this two-class example.",
                },
            ],
            "corner": r"""**Ties.** At $\varepsilon=M/(2L_z)$ the lower bound on the gap is $0$, which allows a tie; that is why the condition must be strict, as the handout asks.

**Joint Lipschitz is better.** If the whole logit *vector* map $z:\mathbb{R}^d\to\mathbb{R}^K$ is $L$-Lipschitz ($\|z(x+\delta)-z(x)\|_2\le L\|\delta\|_2$) then, writing $u=z_{\hat y}(x+\delta)-z_{\hat y}(x)$, $v=z_j(x+\delta)-z_j(x)$, we have $|u-v|\le\sqrt{2}\sqrt{u^2+v^2}\le\sqrt2L\|\delta\|$, and the radius improves to $M/(\sqrt2L)$. With only *per-logit* constants (the handout's assumption) the answer $M/(2L_z)$ is the right one.

**Different constants.** With per-logit constants $L_j$ the gap bound is $L_{\hat y}+L_j$, so the radius is $M_j/(L_{\hat y}+L_j)$ minimised over $j$ (using the per-class gaps $M_j=z_{\hat y}-z_j$) — often better than a single $L_z=\max_jL_j$.

**$K=2$.** Then $M=|z_1-z_2|$ and it reduces to part 1 for $g=z_1-z_2$ if that difference has Lipschitz constant $2L_z$ (or less).""",
            "final": r"""If $\varepsilon<M(x)/(2L_z)$ then for every $\|\delta\|_2\le\varepsilon$ and every $j\ne\hat y$: $z_{\hat y}(x+\delta)-z_j(x+\delta)\ge M-2L_z\varepsilon>0$, so the prediction stays $\hat y$. Certified radius: $\boxed{\varepsilon<M(x)/(2L_z)}$ (strict; equality allows a tie), and the factor $2$ cannot be improved under per-logit Lipschitz assumptions.""",
            "further": r"""*Sample question:* a $10$-class network has $L_z=4$ and logits at $x$ with top two values $12.0$ and $9.2$. Radius? $M=2.8$, $\varepsilon<2.8/8=0.35$. *Reading:* Lipschitz-margin training (Tsuzuku et al. 2018) uses exactly this margin-over-Lipschitz logic, with the $\sqrt2$ refinement above for a jointly Lipschitz logit vector; randomized smoothing (Cohen et al. 2019) reaches a certificate of the same shape, margin divided by a Lipschitz-type constant, by a different route.""",
        },
        # ------------------------------------------------------------------ 1.3
        {
            "n": "1.3",
            "label": r"Part 3 (6 pts) — interval-style bounds certify $\hat y$",
            "q": r"Suppose that for every $\|\delta\|_2\le\varepsilon$: $z_{\hat y}(x+\delta)\ge\underline{z}_{\hat y}$ and $z_j(x+\delta)\le\overline{z}_j$ for $j\ne\hat y$. Prove that $\underline{z}_{\hat y}>\max_{j\ne\hat y}\overline{z}_j$ certifies $\hat y$ on the whole region. Explain why failing the inequality does not mean the classifier is non-robust, and discuss tightness of the bounds versus strength of the certificate.",
            "think": r"""This is the 'verification tool' view: some algorithm (interval arithmetic, linear relaxation, ...) hands me a guaranteed *lower* bound on the winner's logit and guaranteed *upper* bounds on the others, valid for the entire perturbation region. The proof should be a one-line chain of inequalities. The interesting part is the second half: what does it mean when the check fails, and why would anyone prefer a tighter bound.""",
            "notation": r"$\underline{z}_{\hat y}$ = certified **lower** bound of the winner's logit over the region (underline = lower); $\overline{z}_j$ = certified **upper** bound of competitor $j$ (overline = upper). (In the PDF text the under/overlines are lost; the handout's 'bounds' $z_{\hat y}(x+\delta)\ge z_{\hat y}$ and $z_j(x+\delta)\le z_j$ mean exactly this.)",
            "watch": r"The bounds are valid *separately*, each over the whole region; they may be achieved at *different* perturbations $\delta$. That is why the test is sufficient but not necessary.",
            "in_words": r"I know the worst the winner can ever do ($\underline z_{\hat y}$) and the best any loser can ever do ($\max_j\overline z_j$). If even the winner's worst case beats the losers' best case, the winner wins everywhere. If it does not, I just do not know — the worst case for the winner and the best case for a loser may never happen together.",
            "example": r"""Take $K=3$ and bounds $\underline z_{\hat y}=4.0$, $\overline z_2=3.5$, $\overline z_3=1.0$. Then $\max_j\overline z_j=3.5<4.0$, so certified. Change $\overline z_2$ to $4.2$: now $4.0\not>4.2$ and the test is inconclusive. That does **not** say a perturbation exists with class 2 winning; it says the bounds cannot exclude it. (The two-line example in step 3 below makes this precise: a robust classifier whose independent bounds fail the test.)""",
            "steps": [
                {
                    "title": r"Chain of inequalities for a fixed $\delta$ and a fixed $j\ne\hat y$",
                    "body": r"""Fix $\delta$ with $\|\delta\|_2\le\varepsilon$ and any $j\ne\hat y$. Then
$$z_{\hat y}(x+\delta)\ \overset{(1)}{\ge}\ \underline{z}_{\hat y}\ \overset{(2)}{>}\ \max_{k\ne\hat y}\overline{z}_k\ \overset{(3)}{\ge}\ \overline{z}_j\ \overset{(4)}{\ge}\ z_j(x+\delta).$$
(1) is the given lower bound for the winner, (2) is the hypothesis, (3) holds because a maximum is at least each of its members, (4) is the given upper bound for $j$.""",
                    "why": r"Four elementary comparisons chained; the only strict one is (2), and one strict link makes the whole chain strict.",
                },
                {
                    "title": "Conclude for every competitor and every perturbation",
                    "body": r"""Since $j\ne\hat y$ and $\delta$ with $\|\delta\|\le\varepsilon$ were arbitrary, $z_{\hat y}(x+\delta)>z_j(x+\delta)$ for all $j\ne\hat y$ and all admissible $\delta$. So $\arg\max_jz_j(x+\delta)=\hat y$ uniquely throughout the region: the classifier is *certified*.""",
                    "why": r"No hypothesis about the form of $z$ (neural net, linear, anything) is used — only the validity of the two bounds. All the difficulty lives in *computing* valid bounds.",
                },
                {
                    "title": r"Failure of the inequality $\Rightarrow$ no conclusion (concrete counterexample)",
                    "body": r"""Let $d=1$, $x=0$, $\varepsilon=1$ and $K=2$ with $z_1(x)=1+x$, $z_2(x)=x$, $\hat y=1$. The region is $x\in[-1,1]$.

* Exact robustness: $z_1-z_2\equiv1>0$ on the whole region, so the classifier is robust.
* Independent bounds over the region: $z_1\ge\underline z_1=0$ (at $x=-1$), $z_2\le\overline z_2=1$ (at $x=1$). Both are *valid and tight individually*.
* The test: $\underline z_1=0>\overline z_2=1$? **No.** The test fails although the classifier is robust.

The worst case for $z_1$ ($x=-1$) and the best case for $z_2$ ($x=+1$) are different inputs and can never happen at the same time. Bounding the *difference* $z_1-z_2$ directly (lower bound $1>0$) would certify it.""",
                    "why": r"Interval-style bounds forget that both logits are functions of the *same* $\delta$ (the 'dependency problem'). Failing the test therefore carries zero information about the existence of an adversarial example.",
                },
                {
                    "title": "Tightness of bounds vs strength of the certificate",
                    "body": r"""* **Soundness is independent of tightness**: any *valid* (possibly very loose) bounds give a *correct* certificate when the inequality holds. A certificate is never a false alarm.
* **Strength** (how many inputs/radii get certified) improves as the bounds get tighter: replacing $\underline z_{\hat y}$ by a larger valid value or $\overline z_j$ by a smaller valid value only makes $\underline z_{\hat y}>\max\overline z_j$ easier to satisfy. Since the region grows with $\varepsilon$, tighter bounds also push the largest certifiable $\varepsilon$ up: $\varepsilon_{\rm cert}=\sup\{\varepsilon:\underline z_{\hat y}(\varepsilon)>\max_j\overline z_j(\varepsilon)\}$.
* **The price of tightness is computation.** Interval bounds (cheap, loose, dependency problem) < linear relaxations (CROWN/DeepPoly, tighter) < exact verification (MILP/SMT; complete but NP-hard for ReLU nets). Bounding the margins $z_{\hat y}-z_j$ directly is tighter than bounding logits separately.
* **Part 2 is a special case.** Take $\underline z_{\hat y}=z_{\hat y}(x)-L_z\varepsilon$ and $\overline z_j=z_j(x)+L_z\varepsilon$ (valid by Lipschitz): the test $\underline z_{\hat y}>\max_j\overline z_j$ becomes $z_{\hat y}-L_z\varepsilon>\max_{j\ne\hat y}z_j+L_z\varepsilon$, i.e. $M>2L_z\varepsilon$ — the radius of part 2. Cruder bounds (one common slack for everything) give a smaller certified radius than sharper ones.
* **Too tight = unsound.** A 'bound' that is *not* valid for the whole region (e.g. from sampling attacks) would make false certificates; it is only an upper bound on robustness (empirical robustness), not a proof.""",
                    "why": r"A certificate is a one-way street: 'holds $\Rightarrow$ robust'. The converse needs a *complete* verifier whose bounds are exact.",
                },
            ],
            "corner": r"""**Equality $\underline z_{\hat y}=\max_j\overline z_j$.** Then the chain gives only $\ge$, so a tie is possible: the strict inequality is again required.

**Vacuous bounds.** $\underline z_{\hat y}=-\infty$ or $\overline z_j=+\infty$ are valid but never certify anything.

**$\varepsilon=0$.** Bounds collapse to the point values $z_j(x)$, and the test reduces to $z_{\hat y}(x)>\max_{j\ne\hat y}z_j(x)$ — the uniqueness of the clean argmax. Everything interesting happens as $\varepsilon$ grows and the bounds spread.""",
            "final": r"""If $\underline z_{\hat y}>\max_{j\ne\hat y}\overline z_j$, then $z_{\hat y}(x+\delta)\ge\underline z_{\hat y}>\max_k\overline z_k\ge\overline z_j\ge z_j(x+\delta)$ for all $j\ne\hat y$ and all $\|\delta\|_2\le\varepsilon$, so the prediction is $\hat y$ everywhere in the region. Failing the test only means the bounds are too loose to decide (example $z_1=1+x$, $z_2=x$ on $[-1,1]$: robust, but $0\not>1$); tighter *valid* bounds certify strictly more, while any valid bounds stay sound.""",
            "further": r"""*Sample question (variant):* give bounds for a ReLU unit $y=\max(0,a)$ with $a\in[l,u]$, $l<0<u$ (interval: $[0,u]$; a linear relaxation adds the chord $y\le\frac{u}{u-l}(a-l)$). *Bridge:* the interval/relaxation viewpoint is what the practical notebooks' 'certified vs empirical' comparison is about; empirical attacks give *upper* bounds on robust accuracy, certificates give *lower* bounds. *Reading:* Gowal et al. 2018 (IBP), Wong & Kolter 2018, Zhang et al. 2018 (CROWN).""",
        },
    ],
}
