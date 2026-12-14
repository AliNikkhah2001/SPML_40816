# SPML 40816 — Homework 2 theoretical solutions

Solutions for Problems 1–4 (all 15 sub-parts of the handout). Each part states what is asked; gives a notation hint and a watch-the-notation box; paraphrases the idea in words; sometimes adds a picture; adds a Mermaid idea-map, a live interactive diagram, and a tiny Python playground when it helps see the claim; works a small numeric example; derives the result step by step with the reason for each step (every named tool is stated with its formula and why its hypotheses hold); checks corner cases; ends with the conclusion and a further-study block. The handout asks for solutions written by hand: the submission artifact is the handwriting sheet, this walkthrough is the study version. Handout: `SPML-HW2-Theoretical.pdf` (due 20 Azar = 11 December 2026).

## Problem 1. Certified Robustness (20 points)

Binary classifier $c(x)=\operatorname{sign}(g(x))$ with $g:\mathbb{R}^d\to\mathbb{R}$, radius $\varepsilon\ge 0$, adversary $\|\delta\|_2\le\varepsilon$. $g$ is $C^1$ on an open set containing the closed ball $B_2(x,\varepsilon)=\{z:\|z-x\|_2\le\varepsilon\}$ and $\|\nabla g(z)\|_2\le L_g$ on that ball ($L_g>0$).

### Part 1 (6 pts) — mean-value radius $\varepsilon<m/L_g$

**Question.** Suppose $g(x)=m>0$. Using the mean-value theorem and Cauchy–Schwarz, prove that $\varepsilon<m/L_g$ guarantees $c(x+\delta)=c(x)$ for every $\|\delta\|_2\le\varepsilon$. Explain why failure of this condition does not imply that an adversarial example exists.

*What is being asked.* I have a score $g$ that is positive at my point $x$ (value $m$), and I know its slope is never larger than $L_g$ anywhere on the ball the adversary can reach. The adversary wants the sign to flip, i.e. wants $g(x+\delta)\le 0$. So the question is: how much can $g$ *drop* when I walk a distance at most $\varepsilon$, if I am only allowed to use "the slope is at most $L_g$"? If the largest possible drop $L_g\varepsilon$ is still smaller than the starting height $m$, the score stays positive and the sign cannot change. Part two asks me to be honest that this is a *sufficient* test, not an iff.

**Notation hint.** $x$ = the clean input, $m=g(x)>0$ its score; $\delta$ = perturbation with $\|\delta\|_2\le\varepsilon$; $L_g$ = bound on $\|\nabla g(z)\|_2$ over the whole closed ball $B_2(x,\varepsilon)$; $\operatorname{sign}$ = $+1$ for positive, $-1$ for negative (value $0$ is a tie — see the corner box).

*Watch the notation.* The mean-value theorem I use is the *one-variable* one, applied to $\varphi(t)=g(x+t\delta)$, not a vector-valued version (that one is false). And $L_g$ must bound the gradient on the ball *of the radius I am certifying*, not just at $x$.

**In words.** Height $m$, maximum steepness $L_g$, walking distance $\varepsilon$: the score can lose at most (steepness)$\times$(distance). If that loss is smaller than the height, the score never reaches zero. The mean-value theorem is just the precise way of saying 'the average slope along the walk is some actual slope somewhere on the walk', and Cauchy–Schwarz turns the slope along my direction into $\|\nabla g\|\,\|\delta\|$.

```mermaid
flowchart LR
  x["clean x<br/>g(x)=m>0"] --> ball["ℓ₂ ball radius ε"]
  ball --> mvt["1-D MVT on φ(t)=g(x+tδ)"]
  mvt --> cs["|∇gᵀδ| ≤ L_g ε"]
  cs --> safe{"m − L_g ε > 0?"}
  safe -->|yes| keep["sign stays +"]
  safe -->|no| maybe["certificate fails<br/>(adversary may or may not exist)"]
```

*Interactive diagram (HTML):* `mean-value-radius`

**Playground.**

```python
# Toy: linear score g(z)=2z-1 at x=3 → m=5, Lg=2
m, Lg = 5.0, 2.0
for eps in [1.0, 2.4, 2.5, 3.0]:
    lower = m - Lg * eps
    print(f"ε={eps:.1f}: lower bound g≥{lower:.2f}  certified={lower>0}")
```

**Warm-up.** Take $d=1$, $g(z)=2z-1$ and $x=3$. Then $m=g(3)=5$, $g'\equiv 2$, so $L_g=2$ and the claim says $\varepsilon<5/2$ is safe. Check by hand: $g(3+\delta)=5+2\delta\ge 5-2\varepsilon>0$ exactly when $\varepsilon<2.5$, and at $\delta=-2.5$ the score is exactly $0$. So in this linear toy the radius $m/L_g$ is not just sufficient, it is the exact boundary. In $d=2$ with $g(z)=a^\top z+b$, $\|a\|=L_g$, the worst direction is $\delta=-\varepsilon a/\|a\|$, giving $g=m-\varepsilon L_g$ again.

**Derivation.**

1. **Reduce the 2-D/high-D statement to a one-variable function.** Fix any $\delta$ with $\|\delta\|_2\le\varepsilon$ and define $\varphi(t)=g(x+t\delta)$ for $t\in[0,1]$. The segment $\{x+t\delta:t\in[0,1]\}$ lies in the closed ball (the ball is convex and contains $x$ and $x+\delta$), and $g$ is $C^1$ on an open set containing the ball, so $\varphi$ is $C^1$ on an open interval containing $[0,1]$. By the chain rule $\varphi'(t)=\nabla g(x+t\delta)^\top\delta$.

   *Why this trick: the mean-value theorem is a statement about a function of one real variable. Slicing $g$ along the line from $x$ to $x+\delta$ turns my $d$-dimensional question into a one-dimensional one without losing anything I need.*

2. **Mean-value theorem (1-D).** Statement: if $\varphi$ is continuous on $[0,1]$ and differentiable on $(0,1)$ there is $\tau\in(0,1)$ with $\varphi(1)-\varphi(0)=\varphi'(\tau)$. Hypotheses hold because $\varphi$ is $C^1$ (previous step). Hence
$$g(x+\delta)-g(x)=\varphi(1)-\varphi(0)=\nabla g(x+\tau\delta)^\top\delta\qquad\text{for some }\tau\in(0,1).$$

   *The point $x+\tau\delta$ is *on the segment*, hence in $B_2(x,\varepsilon)$, so my gradient bound $L_g$ applies at that point even though I do not know $\tau$.*

3. **Cauchy–Schwarz, proved locally.** Claim: for $a,b\in\mathbb{R}^d$, $a^\top b\le\|a\|\,\|b\|$. Proof: if $a=0$ or $b=0$ both sides are $0$. Otherwise expand
$$0\le\big\|\,\|b\|a-\|a\|b\,\big\|^2=\|b\|^2\|a\|^2-2\|a\|\|b\|\,a^\top b+\|a\|^2\|b\|^2=2\|a\|\|b\|\big(\|a\|\|b\|-a^\top b\big),$$
and divide by $2\|a\|\|b\|>0$ to get $a^\top b\le\|a\|\|b\|$. Applying it to $a=-\nabla g(x+\tau\delta)$ and to $a=\nabla g(x+\tau\delta)$ (so I get the bound on $|a^\top b|$), with $b=\delta$:
$$\big|\nabla g(x+\tau\delta)^\top\delta\big|\le\|\nabla g(x+\tau\delta)\|_2\,\|\delta\|_2\le L_g\,\varepsilon .$$

   *First inequality is Cauchy–Schwarz; the second uses (i) $\|\nabla g(x+\tau\delta)\|\le L_g$ because the point is in the ball, (ii) $\|\delta\|\le\varepsilon$.*

4. **Lower-bound the perturbed score and read off the sign.** From steps 2–3: $g(x+\delta)\ge g(x)-L_g\varepsilon=m-L_g\varepsilon$. If $\varepsilon<m/L_g$ then $L_g\varepsilon<m$ (multiply by $L_g>0$), so $g(x+\delta)>0$ strictly. Since $g(x+\delta)>0$ and $g(x)=m>0$,
$$c(x+\delta)=\operatorname{sign}(g(x+\delta))=+1=c(x)\quad\text{for every }\|\delta\|_2\le\varepsilon .$$
For $\delta=0$ nothing moves ($g(x+\delta)=m>0$), and for $\varepsilon=0$ the condition $0<m/L_g$ holds.

   *I need the *strict* inequality $g(x+\delta)>0$ so the sign is unambiguous; with $\ge 0$ a score of exactly $0$ would be a tie whose label depends on the convention for $\operatorname{sign}(0)$.*

5. **Why failing the condition does not give an adversarial example.** The proof only shows the *lower bound* $g(x+\delta)\ge m-L_g\varepsilon$. When $\varepsilon\ge m/L_g$ this lower bound is $\le 0$, which merely says 'the bound no longer rules out a flip'. It is a bound, not a value. Two concrete reasons the true score can still stay positive:

(a) *The slope bound is not attained along any single path.* Take $d=1$, $x=0$, $g(z)=1+0.05\sin(20z)$. Then $g'(z)=\cos(20z)$, so $L_g=1$ is the best possible constant, and $m=g(0)=1$, so the test certifies $\varepsilon<1$ only. But $g(z)\ge 0.95>0$ for **every** $z\in\mathbb{R}$: for $\varepsilon=5$ the test fails ($5\not<1$) and yet no $\delta$ at all flips the sign. The slope is $\pm1$ locally but it keeps changing sign, so the score oscillates instead of descending.

(b) *The constant $L_g$ may simply be loose.* If all I know is a pessimistic bound, e.g. $g(z)=z$ at $x=1$ with the valid-but-wasteful constant $L_g=10$, the test certifies only $\varepsilon<0.1$, but in truth every $\varepsilon<1$ is safe.

   *To claim 'adversarial example exists' I would have to *exhibit* a $\delta$ with $g(x+\delta)\le 0$. A sufficient condition failing never exhibits anything.*

**Corner case.** **Tie at $\varepsilon=m/L_g$.** For the linear $g(z)=a^\top z+b$ with $\|a\|=L_g$, $\delta=-\varepsilon a/\|a\|$ gives $g(x+\delta)=m-L_g\varepsilon=0$ exactly: the score is $0$ and $\operatorname{sign}(0)$ is not $+1$ in general. So the strict inequality cannot be weakened to $\le$ without extra conventions.

**Where is $L_g$ measured?** The hypothesis bounds the gradient on $B_2(x,\varepsilon)$ for the same $\varepsilon$ I am certifying. If I only know $L_g(r)=\sup_{B_2(x,r)}\|\nabla g\|$ as a function of $r$ (non-decreasing in $r$), the certified radius is the largest $\varepsilon$ with $\varepsilon\,L_g(\varepsilon)<m$.

**Negative side.** If $g(x)=-m<0$ apply the result to $-g$: same radius.

**$\varepsilon\to0$.** The condition is automatically true; no perturbation means no change.

**Putting it together.** For $g(x)=m>0$, any $\varepsilon<m/L_g$ gives $g(x+\delta)\ge m-L_g\varepsilon>0$ for all $\|\delta\|_2\le\varepsilon$, hence $c(x+\delta)=c(x)$. The condition is only **sufficient**: it is tight for linear $g$ (equality $\varepsilon=m/L_g$ is a tie), but for general $g$ it can fail while no adversarial example exists (e.g. $g=1+0.05\sin(20z)$ with $L_g=1$, $m=1$, $\varepsilon=5$, or any case with a loose $L_g$).

**Further.** *Bridge.* This is the same 'gradient bound $\times$ distance' move as the Lipschitz module of the teaching deck (`13-lipschitz-stability`) and HW1 Problem 1; here the Lipschitz constant is *local* (gradient bound on the ball) rather than global. *Sample question:* for $g(z)=\tanh(w^\top z)$ with $\|w\|=3$, $g(x)=0.9$, what radius does this give? ($L_g=3$, $m=0.9$, $\varepsilon<0.3$; the true radius is larger because $\tanh$ flattens — compare with the exact $\tanh^{-1}(0.9)/3\approx0.49$ along $w$, which shows the local-gradient bound at $x$ alone would be wrong and the ball-wide sup is essential.) *Further reading:* Cohen–Rosenfeld–Kolter style randomized smoothing turns exactly this into a certificate by making the smoothed score Lipschitz automatically.

### Part 2 (8 pts) — multiclass margin radius $\varepsilon<M/(2L_z)$

**Question.** Multiclass: logits $z_1,\dots,z_K$, $\hat y=\arg\max_j z_j(x)$ unique, each logit is $L_z$-Lipschitz in $\ell_2$, margin $M(x)=z_{\hat y}(x)-\max_{j\ne\hat y}z_j(x)>0$. Derive and prove a certified radius (strict inequality) so that the prediction stays $\hat y$ for all $\|\delta\|_2\le\varepsilon$.

*What is being asked.* Same idea as part 1 but now there are $K$ competing scores. The prediction changes only if some wrong class $j$ overtakes the predicted class $\hat y$. So I need to control the *gap* $z_{\hat y}-z_j$ for every $j\ne\hat y$. I know each individual logit can move by at most $L_z\|\delta\|$, so I have to ask: how much can the gap shrink? Then I find the largest $\varepsilon$ for which the gap stays positive, and check that the constant (a '2' will appear) is not an accident.

**Notation hint.** $z_j(x)$ = $j$-th logit; $\hat y$ = predicted class at the clean $x$; $M=M(x)$ = gap between the best and second-best logit at $x$; $L_z$ = per-logit Lipschitz constant, $|z_j(x+\delta)-z_j(x)|\le L_z\|\delta\|_2$.

*Watch the notation.* $M$ is a gap between *two* logits, but each logit moves by up to $L_z\|\delta\|$ — in *opposite* directions in the worst case — so the gap moves by up to $2L_z\|\delta\|$, not $L_z\|\delta\|$. Forgetting one of the two movers gives a radius twice too large, which is wrong.

**In words.** Two runners: the leader $\hat y$ and the runner-up $j$. A perturbation can slow the leader by at most $L_z\|\delta\|$ and speed the runner-up by at most $L_z\|\delta\|$. They are $M$ apart. They can only swap places once the combined movement $2L_z\|\delta\|$ eats the whole lead $M$. So the lead is safe as long as $2L_z\varepsilon<M$.

**Picture / real-world.** A number line with two dots, leader at height $z_{\hat y}$ and runner-up at height $z_{\hat y}-M$. Each dot can slide by $\pm L_z\varepsilon$; the worst case slides them toward each other, so they meet when $2L_z\varepsilon=M$ (tie) and cross after that.

```mermaid
flowchart TB
  M["margin M = z_ŷ − max_{j≠ŷ} z_j"] --> gap["gap shrinks by ≤ 2 L_z ε"]
  gap --> test{"2 L_z ε < M?"}
  test -->|yes| ok["ŷ unique for every δ in ball"]
  test -->|tie| tie["ε = M/(2L_z): possible tie"]
  test -->|no| flip["prediction can flip"]
```

*Interactive diagram (HTML):* `margin-radius`

**Playground.**

```python
# Multiclass margin: z=(5,3,0), Lz=1 → M=2, radius < 1
z = [5.0, 3.0, 0.0]
Lz = 1.0
M = z[0] - max(z[1:])
print("M =", M, "certified ε <", M/(2*Lz))
for eps in [0.9, 1.0, 1.1]:
    lo = z[0] - Lz*eps
    hi = max(zj + Lz*eps for zj in z[1:])
    print(f"ε={eps}: leader≥{lo:.2f}, best challenger≤{hi:.2f}, safe={lo>hi}")
```

**Warm-up.** Numbers: $K=3$, $z(x)=(5,\,3,\,0)$, so $\hat y=1$, $M=5-3=2$, $L_z=1$. The claim: $\varepsilon<M/(2L_z)=1$. Check the worst case at $\varepsilon=0.9$: leader can fall to $5-0.9=4.1$, runner-up can rise to $3+0.9=3.9$, and $4.1>3.9$; the third class can reach only $0.9$. At $\varepsilon=1$ they could be $4$ and $4$: a tie. So the radius is $1$, not $2$ (the mistake of counting only one mover would suggest $\varepsilon<M/L_z=2$).

**Derivation.**

1. **Move of one logit (the Lipschitz assumption, used as a two-sided bound).** Fix $\delta$ with $\|\delta\|_2\le\varepsilon$. The hypothesis $|z_j(x+\delta)-z_j(x)|\le L_z\|\delta\|_2$ unfolds to two one-sided bounds for every class $j$:
$$z_j(x+\delta)\ge z_j(x)-L_z\|\delta\|_2,\qquad z_j(x+\delta)\le z_j(x)+L_z\|\delta\|_2 .$$

   *Absolute value $|u|\le c$ means $-c\le u\le c$. I use the lower side for the leader and the upper side for every challenger.*

2. **Gap between the leader and a fixed challenger $j\ne\hat y$.** Use the lower bound for $\hat y$ and the upper bound for $j$:
$$z_{\hat y}(x+\delta)-z_j(x+\delta)\ \ge\ \big(z_{\hat y}(x)-L_z\|\delta\|\big)-\big(z_j(x)+L_z\|\delta\|\big)=\big(z_{\hat y}(x)-z_j(x)\big)-2L_z\|\delta\|_2 .$$
By definition of $M$, $z_{\hat y}(x)-z_j(x)\ge M$ for every $j\ne\hat y$ (the maximum of $z_j$ over $j\ne\hat y$ is $z_{\hat y}-M$). Therefore
$$z_{\hat y}(x+\delta)-z_j(x+\delta)\ \ge\ M-2L_z\|\delta\|_2\ \ge\ M-2L_z\varepsilon\qquad\forall j\ne\hat y .$$

   *Subtracting an *upper* bound for $z_j$ (a bigger number) makes the difference smaller, so the inequality direction is right. The factor $2$ is one $L_z\|\delta\|$ from each of the two logits involved.*

3. **Strict positivity of every gap and conclusion.** If $\varepsilon<\dfrac{M}{2L_z}$ then $2L_z\varepsilon<M$, so $M-2L_z\varepsilon>0$ and therefore $z_{\hat y}(x+\delta)>z_j(x+\delta)$ for **every** $j\ne\hat y$ and every $\|\delta\|_2\le\varepsilon$. Hence $\hat y$ is the *unique* maximizer at $x+\delta$, i.e. $\arg\max_j z_j(x+\delta)=\hat y$.

   *Strict inequality for all $j$ at once is exactly 'unique argmax equals $\hat y$' — no ties left to break.*

4. **Is the constant 2 optimal? (tightness witness).** Take $d=1$, $K=2$, $z_1(x)=L_zx$, $z_2(x)=-L_zx$ (each $L_z$-Lipschitz) and the point $x=a>0$. Then $M=2L_za$ and the perturbation $\delta=-a$ has $\|\delta\|=a=M/(2L_z)$ and gives $z_1=z_2=0$: a tie. So for these Lipschitz hypotheses the radius $M/(2L_z)$ cannot be enlarged: at $\varepsilon=M/(2L_z)$ a tie (hence possibly a flipped prediction) occurs, and for $\varepsilon>M/(2L_z)$ the prediction flips.

   *'Optimal' means: there is an admissible classifier for which the guarantee is false at any larger radius. That is exactly this two-class example.*

**Corner case.** **Ties.** At $\varepsilon=M/(2L_z)$ the lower bound on the gap is $0$, which allows a tie; that is why the condition must be strict, as the handout asks.

**Joint Lipschitz is better.** If the whole logit *vector* map $z:\mathbb{R}^d\to\mathbb{R}^K$ is $L$-Lipschitz ($\|z(x+\delta)-z(x)\|_2\le L\|\delta\|_2$) then, writing $u=z_{\hat y}(x+\delta)-z_{\hat y}(x)$, $v=z_j(x+\delta)-z_j(x)$, we have $|u-v|\le\sqrt{2}\sqrt{u^2+v^2}\le\sqrt2L\|\delta\|$, and the radius improves to $M/(\sqrt2L)$. With only *per-logit* constants (the handout's assumption) the answer $M/(2L_z)$ is the right one.

**Different constants.** With per-logit constants $L_j$ the gap bound is $L_{\hat y}+L_j$, so the radius is $M_j/(L_{\hat y}+L_j)$ minimised over $j$ (using the per-class gaps $M_j=z_{\hat y}-z_j$) — often better than a single $L_z=\max_jL_j$.

**$K=2$.** Then $M=|z_1-z_2|$ and it reduces to part 1 for $g=z_1-z_2$ if that difference has Lipschitz constant $2L_z$ (or less).

**Putting it together.** If $\varepsilon<M(x)/(2L_z)$ then for every $\|\delta\|_2\le\varepsilon$ and every $j\ne\hat y$: $z_{\hat y}(x+\delta)-z_j(x+\delta)\ge M-2L_z\varepsilon>0$, so the prediction stays $\hat y$. Certified radius: $\boxed{\varepsilon<M(x)/(2L_z)}$ (strict; equality allows a tie), and the factor $2$ cannot be improved under per-logit Lipschitz assumptions.

**Further.** *Sample question:* a $10$-class network has $L_z=4$ and logits at $x$ with top two values $12.0$ and $9.2$. Radius? $M=2.8$, $\varepsilon<2.8/8=0.35$. *Reading:* Lipschitz-margin training (Tsuzuku et al. 2018) uses exactly this margin-over-Lipschitz logic, with the $\sqrt2$ refinement above for a jointly Lipschitz logit vector; randomized smoothing (Cohen et al. 2019) reaches a certificate of the same shape, margin divided by a Lipschitz-type constant, by a different route.

### Part 3 (6 pts) — interval-style bounds certify $\hat y$

**Question.** Suppose that for every $\|\delta\|_2\le\varepsilon$: $z_{\hat y}(x+\delta)\ge\underline{z}_{\hat y}$ and $z_j(x+\delta)\le\overline{z}_j$ for $j\ne\hat y$. Prove that $\underline{z}_{\hat y}>\max_{j\ne\hat y}\overline{z}_j$ certifies $\hat y$ on the whole region. Explain why failing the inequality does not mean the classifier is non-robust, and discuss tightness of the bounds versus strength of the certificate.

*What is being asked.* This is the 'verification tool' view: some algorithm (interval arithmetic, linear relaxation, ...) hands me a guaranteed *lower* bound on the winner's logit and guaranteed *upper* bounds on the others, valid for the entire perturbation region. The proof should be a one-line chain of inequalities. The interesting part is the second half: what does it mean when the check fails, and why would anyone prefer a tighter bound.

**Notation hint.** $\underline{z}_{\hat y}$ = certified **lower** bound of the winner's logit over the region (underline = lower); $\overline{z}_j$ = certified **upper** bound of competitor $j$ (overline = upper). (In the PDF text the under/overlines are lost; the handout's 'bounds' $z_{\hat y}(x+\delta)\ge z_{\hat y}$ and $z_j(x+\delta)\le z_j$ mean exactly this.)

*Watch the notation.* The bounds are valid *separately*, each over the whole region; they may be achieved at *different* perturbations $\delta$. That is why the test is sufficient but not necessary.

**In words.** I know the worst the winner can ever do ($\underline z_{\hat y}$) and the best any loser can ever do ($\max_j\overline z_j$). If even the winner's worst case beats the losers' best case, the winner wins everywhere. If it does not, I just do not know — the worst case for the winner and the best case for a loser may never happen together.

```mermaid
flowchart LR
  under["underline z_ŷ"] --> cmp{"underline z_ŷ > overline z_j<br/>for every j≠ŷ?"}
  over["overline z_j"] --> cmp
  cmp -->|yes| cert["ŷ certified on the whole ball"]
  cmp -->|no| fail["bound too loose"]
```

*Interactive diagram (HTML):* `interval-bounds`

**Playground.**

```python
# Interval-style certificate: lower on leader vs upper on rivals
under_leader = 4.2
over_rivals = [3.9, 2.1, 0.5]
print("certified =", all(under_leader > oj for oj in over_rivals))
print("gaps =", [under_leader - oj for oj in over_rivals])
```

**Warm-up.** Take $K=3$ and bounds $\underline z_{\hat y}=4.0$, $\overline z_2=3.5$, $\overline z_3=1.0$. Then $\max_j\overline z_j=3.5<4.0$, so certified. Change $\overline z_2$ to $4.2$: now $4.0\not>4.2$ and the test is inconclusive. That does **not** say a perturbation exists with class 2 winning; it says the bounds cannot exclude it. (The two-line example in step 3 below makes this precise: a robust classifier whose independent bounds fail the test.)

**Derivation.**

1. **Chain of inequalities for a fixed $\delta$ and a fixed $j\ne\hat y$.** Fix $\delta$ with $\|\delta\|_2\le\varepsilon$ and any $j\ne\hat y$. Then
$$z_{\hat y}(x+\delta)\ \overset{(1)}{\ge}\ \underline{z}_{\hat y}\ \overset{(2)}{>}\ \max_{k\ne\hat y}\overline{z}_k\ \overset{(3)}{\ge}\ \overline{z}_j\ \overset{(4)}{\ge}\ z_j(x+\delta).$$
(1) is the given lower bound for the winner, (2) is the hypothesis, (3) holds because a maximum is at least each of its members, (4) is the given upper bound for $j$.

   *Four elementary comparisons chained; the only strict one is (2), and one strict link makes the whole chain strict.*

2. **Conclude for every competitor and every perturbation.** Since $j\ne\hat y$ and $\delta$ with $\|\delta\|\le\varepsilon$ were arbitrary, $z_{\hat y}(x+\delta)>z_j(x+\delta)$ for all $j\ne\hat y$ and all admissible $\delta$. So $\arg\max_jz_j(x+\delta)=\hat y$ uniquely throughout the region: the classifier is *certified*.

   *No hypothesis about the form of $z$ (neural net, linear, anything) is used — only the validity of the two bounds. All the difficulty lives in *computing* valid bounds.*

3. **Failure of the inequality $\Rightarrow$ no conclusion (concrete counterexample).** Let $d=1$, $x=0$, $\varepsilon=1$ and $K=2$ with $z_1(x)=1+x$, $z_2(x)=x$, $\hat y=1$. The region is $x\in[-1,1]$.

* Exact robustness: $z_1-z_2\equiv1>0$ on the whole region, so the classifier is robust.
* Independent bounds over the region: $z_1\ge\underline z_1=0$ (at $x=-1$), $z_2\le\overline z_2=1$ (at $x=1$). Both are *valid and tight individually*.
* The test: $\underline z_1=0>\overline z_2=1$? **No.** The test fails although the classifier is robust.

The worst case for $z_1$ ($x=-1$) and the best case for $z_2$ ($x=+1$) are different inputs and can never happen at the same time. Bounding the *difference* $z_1-z_2$ directly (lower bound $1>0$) would certify it.

   *Interval-style bounds forget that both logits are functions of the *same* $\delta$ (the 'dependency problem'). Failing the test therefore carries zero information about the existence of an adversarial example.*

4. **Tightness of bounds vs strength of the certificate.** * **Soundness is independent of tightness**: any *valid* (possibly very loose) bounds give a *correct* certificate when the inequality holds. A certificate is never a false alarm.
* **Strength** (how many inputs/radii get certified) improves as the bounds get tighter: replacing $\underline z_{\hat y}$ by a larger valid value or $\overline z_j$ by a smaller valid value only makes $\underline z_{\hat y}>\max\overline z_j$ easier to satisfy. Since the region grows with $\varepsilon$, tighter bounds also push the largest certifiable $\varepsilon$ up: $\varepsilon_{\rm cert}=\sup\{\varepsilon:\underline z_{\hat y}(\varepsilon)>\max_j\overline z_j(\varepsilon)\}$.
* **The price of tightness is computation.** Interval bounds (cheap, loose, dependency problem) < linear relaxations (CROWN/DeepPoly, tighter) < exact verification (MILP/SMT; complete but NP-hard for ReLU nets). Bounding the margins $z_{\hat y}-z_j$ directly is tighter than bounding logits separately.
* **Part 2 is a special case.** Take $\underline z_{\hat y}=z_{\hat y}(x)-L_z\varepsilon$ and $\overline z_j=z_j(x)+L_z\varepsilon$ (valid by Lipschitz): the test $\underline z_{\hat y}>\max_j\overline z_j$ becomes $z_{\hat y}-L_z\varepsilon>\max_{j\ne\hat y}z_j+L_z\varepsilon$, i.e. $M>2L_z\varepsilon$ — the radius of part 2. Cruder bounds (one common slack for everything) give a smaller certified radius than sharper ones.
* **Too tight = unsound.** A 'bound' that is *not* valid for the whole region (e.g. from sampling attacks) would make false certificates; it is only an upper bound on robustness (empirical robustness), not a proof.

   *A certificate is a one-way street: 'holds $\Rightarrow$ robust'. The converse needs a *complete* verifier whose bounds are exact.*

**Corner case.** **Equality $\underline z_{\hat y}=\max_j\overline z_j$.** Then the chain gives only $\ge$, so a tie is possible: the strict inequality is again required.

**Vacuous bounds.** $\underline z_{\hat y}=-\infty$ or $\overline z_j=+\infty$ are valid but never certify anything.

**$\varepsilon=0$.** Bounds collapse to the point values $z_j(x)$, and the test reduces to $z_{\hat y}(x)>\max_{j\ne\hat y}z_j(x)$ — the uniqueness of the clean argmax. Everything interesting happens as $\varepsilon$ grows and the bounds spread.

**Putting it together.** If $\underline z_{\hat y}>\max_{j\ne\hat y}\overline z_j$, then $z_{\hat y}(x+\delta)\ge\underline z_{\hat y}>\max_k\overline z_k\ge\overline z_j\ge z_j(x+\delta)$ for all $j\ne\hat y$ and all $\|\delta\|_2\le\varepsilon$, so the prediction is $\hat y$ everywhere in the region. Failing the test only means the bounds are too loose to decide (example $z_1=1+x$, $z_2=x$ on $[-1,1]$: robust, but $0\not>1$); tighter *valid* bounds certify strictly more, while any valid bounds stay sound.

**Further.** *Sample question (variant):* give bounds for a ReLU unit $y=\max(0,a)$ with $a\in[l,u]$, $l<0<u$ (interval: $[0,u]$; a linear relaxation adds the chord $y\le\frac{u}{u-l}(a-l)$). *Bridge:* the interval/relaxation viewpoint is what the practical notebooks' 'certified vs empirical' comparison is about; empirical attacks give *upper* bounds on robust accuracy, certificates give *lower* bounds. *Reading:* Gowal et al. 2018 (IBP), Wong & Kolter 2018, Zhang et al. 2018 (CROWN).

## Problem 2. Adversarial Training and Robust Risk (20 points)

Fix $\varepsilon\ge0$. For each $\theta$ and label $y$ the loss $x\mapsto\ell(\theta,x,y)$ is continuous (so its maximum on every closed ball is attained); the random variables inside the expectations are measurable and integrable. Adversarial training solves $\min_\theta\mathbb{E}_{(x,y)\sim D}\big[\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\big]$. Standard risk $R(\theta)=\mathbb{E}[\ell(\theta,x,y)]$, robust risk $R_{\rm rob}(\theta)=\mathbb{E}\big[\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\big]$.

### Part 1 (7 pts) — $R_{\rm rob}\ge R$ and $0\le R_{\rm rob}-R\le L_\ell\varepsilon$

**Question.** Prove $R_{\rm rob}(\theta)\ge R(\theta)$. If the loss is $L_\ell$-Lipschitz in the input (uniformly in the relevant inputs and labels), prove $0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon$ and explain what this says about standard versus robust risk.

*What is being asked.* Two statements. First: letting the adversary move can never *help* the learner, so the robust risk is at least the standard risk — this should come from the fact that 'do nothing' ($\delta=0$) is one of the adversary's options. Second: if the loss cannot change faster than $L_\ell$ per unit of input movement, then moving by at most $\varepsilon$ can increase it by at most $L_\ell\varepsilon$, and that *pointwise* bound survives taking expectations.

**Notation hint.** $m_\theta(x,y):=\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)$ is the worst-case loss at the data point $(x,y)$. So $R_{\rm rob}=\mathbb{E}[m_\theta(x,y)]$ and $R=\mathbb{E}[\ell(\theta,x,y)]$. $\theta$ is fixed throughout.

*Watch the notation.* The *max sits inside* the expectation (one worst-case perturbation per data point), not outside; so $R_{\rm rob}\ne\max_\delta\mathbb{E}[\ell(x+\delta)]$ (a single common $\delta$ for the whole dataset).

**In words.** Pointwise: worst-case loss $\ge$ loss with no perturbation, and worst-case loss $\le$ loss with no perturbation plus (Lipschitz constant)$\times$(max movement). Then average over the data; averaging preserves $\le$ and $\ge$.

```mermaid
flowchart TB
  R["R(θ) = E[ℓ(θ,x,y)]"] --> ineq["R ≤ R_rob ≤ R + L_ℓ ε"]
  Rrob["R_rob = E[max_{‖δ‖≤ε} ℓ(θ,x+δ,y)]"] --> ineq
  ineq --> gap["0 ≤ R_rob − R ≤ L_ℓ ε"]
```

*Interactive diagram (HTML):* `robust-risk`

**Playground.**

```python
# Sandwich: R ≤ R_rob ≤ R + L_ell * eps
R, L_ell, eps = 0.25, 1.5, 0.1
R_rob_lo = R
R_rob_hi = R + L_ell * eps
print(f"R={R}, R_rob in [{R_rob_lo:.3f}, {R_rob_hi:.3f}]")
print("gap upper bound =", L_ell * eps)
```

**Warm-up.** Take $d=1$, $\ell(\theta,x,y)=|x-1|$ (Lipschitz constant $L_\ell=1$), $\varepsilon=0.5$ and a dataset with three equally likely inputs $x\in\{0,1,3\}$ (labels irrelevant).

* $x=0$: $\ell=1$, worst case $\max_{|\delta|\le.5}|x+\delta-1|=1.5$, increase $0.5$;
* $x=1$: $\ell=0$, worst case $0.5$, increase $0.5$;
* $x=3$: $\ell=2$, worst case $2.5$, increase $0.5$.

So $R=(1+0+2)/3=1$, $R_{\rm rob}=(1.5+0.5+2.5)/3=1.5$, gap $=0.5=L_\ell\varepsilon$: the upper bound is attained here. (Note the middle point $x=1$ is a perfect point with loss $0$, yet the adversary still raises it to $0.5$.)

**Derivation.**

1. **Pointwise lower bound: doing nothing is allowed.** For a fixed data point $(x,y)$ the perturbation $\delta=0$ satisfies $\|0\|_2=0\le\varepsilon$, so it is a feasible choice in the maximization. The maximum over a set is at least the value at any member of the set:
$$m_\theta(x,y)=\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\ \ge\ \ell(\theta,x+0,y)=\ell(\theta,x,y).$$

   *This is why the hypothesis $\varepsilon\ge0$ matters: it guarantees that the zero vector lies in the ball.*

2. **Take expectations (monotonicity of the expectation).** Fact: if $U\le V$ almost surely and both are integrable, then $\mathbb{E}U\le\mathbb{E}V$. Proof: $V-U\ge0$ a.s., so $\mathbb{E}[V-U]\ge0$ (an integral of a non-negative function is non-negative), and $\mathbb{E}[V-U]=\mathbb{E}V-\mathbb{E}U$ by linearity (both integrable). Apply with $U=\ell(\theta,x,y)$, $V=m_\theta(x,y)$ — both are integrable by the handout's assumption:
$$R_{\rm rob}(\theta)=\mathbb{E}[m_\theta]\ge\mathbb{E}[\ell(\theta,x,y)]=R(\theta).$$
In particular $R_{\rm rob}-R\ge0$.

   *I only need the pointwise inequality *almost surely*; measurability of $m_\theta$ is part of the stated assumptions (in general the max of a continuous function over a ball is a measurable function of $(x,y)$, but we do not need to prove it).*

3. **Pointwise upper bound from the Lipschitz assumption.** The assumption says $|\ell(\theta,x_1,y)-\ell(\theta,x_2,y)|\le L_\ell\|x_1-x_2\|_2$. With $x_1=x+\delta$, $x_2=x$ and $\|\delta\|_2\le\varepsilon$:
$$\ell(\theta,x+\delta,y)\le\ell(\theta,x,y)+|\ell(\theta,x+\delta,y)-\ell(\theta,x,y)|\le\ell(\theta,x,y)+L_\ell\|\delta\|_2\le\ell(\theta,x,y)+L_\ell\varepsilon .$$
This holds for *every* feasible $\delta$, so it holds for the one that attains the maximum:
$$m_\theta(x,y)\le\ell(\theta,x,y)+L_\ell\varepsilon .$$

   *An upper bound that is valid for every element of a set is valid for the maximum of the set. The constant $L_\ell$ being uniform in $(x,y)$ is what makes the right-hand side the same constant for every data point.*

4. **Expectation again, and the sandwich.** Taking expectations (monotonicity from step 2; $\mathbb{E}[c]=c$ for a constant):
$$R_{\rm rob}(\theta)\le\mathbb{E}[\ell(\theta,x,y)]+L_\ell\varepsilon=R(\theta)+L_\ell\varepsilon .$$
Together with step 2: $\ 0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon.$

   *Nothing like independence or a specific distribution $D$ was used: the inequality is pointwise first, so it holds for any $D$.*

5. **What it means.** $R\le R_{\rm rob}\le R+L_\ell\varepsilon$. (i) Robust risk is a *pessimistic upper bound* on standard risk: a small robust risk forces a small standard risk. (ii) The *price of robustness* is at most $L_\ell\varepsilon$: if the loss is smooth in the input (small $L_\ell$) or $\varepsilon$ is small, robust and standard risks are close, so standard training already yields a nearly-robust objective. (iii) Conversely a large gap means the model is *sensitive*: the loss changes quickly under small input changes. (iv) The gap is zero for $\varepsilon=0$ and *can* be as large as $L_\ell\varepsilon$ (example above, linear loss), so the bound is tight in general; for deep networks $L_\ell$ is huge and the bound is vacuous in practice.

   *This is why adversarial training is expected to cost a little standard accuracy but gives control of sensitivity: the two risks are tied together by the Lipschitz constant.*

**Corner case.** **Linear loss witness.** $\ell(x)=a^\top x$, $\|a\|_2=L_\ell$ has $\max_{\|\delta\|\le\varepsilon}a^\top(x+\delta)=a^\top x+\varepsilon L_\ell$, so the gap equals $L_\ell\varepsilon$ for every $D$: the constant cannot be improved.

**Non-uniform constant.** If $L_\ell$ depends on the example, $L_\ell(x,y)$, the same proof gives $R_{\rm rob}-R\le\varepsilon\,\mathbb{E}[L_\ell(x,y)]$.

**Non-Lipschitz loss (0–1 loss).** For $\ell=\mathbf 1[\text{wrong}]$ there is no finite $L_\ell$: a point sitting just on the correct side of the decision boundary has $\ell=0$ but $\max=1$, so $R_{\rm rob}-R$ can be as large as $1$ even for tiny $\varepsilon$ (it equals the probability mass within distance $\varepsilon$ of the boundary). The $L_\ell\varepsilon$ bound is a statement about *Lipschitz surrogate losses* such as cross-entropy on bounded logits.

**Only the ball matters.** The Lipschitz inequality is used only for pairs $(x+\delta,x)$ inside the ball; a local constant suffices.

**Max of a continuous function over a ball** exists because the ball is compact (the handout grants this). If it were only a supremum the same inequalities would hold with sup in place of max.

**Putting it together.** $m_\theta(x,y)\ge\ell(\theta,x,y)$ (take $\delta=0$) and $m_\theta(x,y)\le\ell(\theta,x,y)+L_\ell\varepsilon$ (Lipschitz); averaging preserves both, so $\boxed{0\le R_{\rm rob}(\theta)-R(\theta)\le L_\ell\varepsilon}$. Standard risk is a lower bound for robust risk and the two differ by at most $L_\ell\varepsilon$ (tight for linear losses).

**Further.** *Sample question:* logistic loss $\log(1+e^{-y w^\top x})$ has $L_\ell=\|w\|_2$ (its derivative in the margin has absolute value $\le1$); so $R_{\rm rob}-R\le\varepsilon\|w\|_2$ — and for this loss the inner max is explicit: $\ell(\text{margin}-\varepsilon\|w\|)$, so one can compare. *Bridge:* the teaching deck's Lipschitz module (`13-lipschitz-stability`) and HW1 Problem 1; the adversarial-training objective is the one of the HW1 attack analysis (FGSM/PGD approximate the inner max).

### Part 2 (7 pts) — first-order inner maximum $\ell+\varepsilon\|\nabla\ell\|$

**Question.** Assume $\ell$ is $C^2$ in the input near $x$ and use $\ell(\theta,x+\delta,y)\approx\ell(\theta,x,y)+\nabla_x\ell(\theta,x,y)^\top\delta$. Using Cauchy–Schwarz derive $\max_{\|\delta\|_2\le\varepsilon}\ell(\theta,x+\delta,y)\approx\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2$ and identify a perturbation attaining the maximum of the first-order approximation when $\nabla_x\ell\ne0$.

*What is being asked.* The inner maximization is hard (non-convex in $\delta$ for a neural net). The standard trick is to replace the loss by its tangent plane at $x$: then the maximization of a *linear* function over a Euclidean ball has a closed-form answer. I should (1) set up the approximation, (2) maximize the linear function using Cauchy–Schwarz and say exactly which $\delta$ attains it, and (3) be honest about how far the answer is from the true max — the handout writes '$\approx$'.

**Notation hint.** $g:=\nabla_x\ell(\theta,x,y)\in\mathbb{R}^d$ (gradient w.r.t. the *input*, not $\theta$); $H(z):=\nabla_x^2\ell(\theta,z,y)$ the input Hessian; $\Lambda:=\sup_{\|z-x\|\le\varepsilon}\|H(z)\|_{\rm op}$ (finite when $\ell$ is $C^2$ on a neighbourhood of the closed ball, since $H$ is continuous on a compact set).

*Watch the notation.* '$\approx$' hides an error of order $\varepsilon^2$; it is *not* an equality. The linear function has an exact max, the true loss has a max that differs from it by at most $\tfrac12\Lambda\varepsilon^2$ (derived in step 4).

**In words.** On the tangent plane the loss increases fastest in the direction of the gradient, at rate $\|g\|$ per unit length. Walking the full distance $\varepsilon$ in that direction gains $\varepsilon\|g\|$. Cauchy–Schwarz says nothing can do better.

```mermaid
flowchart LR
  lin["ℓ(x+δ)≈ℓ(x)+∇ℓᵀδ"] --> cs["max ∇ℓᵀδ = ε‖∇ℓ‖₂"]
  cs --> approx["inner max ≈ ℓ + ε‖∇ℓ‖₂"]
```

*Interactive diagram (HTML):* `first-order-max`

**Playground.**

```python
# First-order inner max: max_{‖δ‖≤ε} ∇ᵀδ = ε‖∇‖
import math
grad = (3.0, -4.0)  # ‖∇‖=5
eps = 0.2
gnorm = math.hypot(*grad)
print("‖∇ℓ‖ =", gnorm)
print("max linear gain =", eps * gnorm)
print("worst δ direction =", tuple(-eps * g / gnorm for g in grad))
```

**Warm-up.** $d=2$, $\ell(z)=z_1^2+z_2^2$ at $x=(3,4)$: $\ell(x)=25$, $g=(6,8)$, $\|g\|=10$. First-order prediction with $\varepsilon=0.1$: $25+0.1\cdot10=26$; maximizer $\delta^*=0.1\,(0.6,0.8)=(0.06,0.08)$. The true max of $\|z\|^2$ over the ball is at $x+0.1\,x/\|x\|$ and equals $(5+0.1)^2=26.01$. The error is $0.01=\tfrac12\Lambda\varepsilon^2$ with $\Lambda=2$ (the Hessian is $2I$): the error bound in step 4 is attained here. 1-D: $\ell(z)=z^2$, $x=2$, $\varepsilon=0.1$: prediction $4+0.4=4.4$, truth $2.1^2=4.41$.

**Derivation.**

1. **What the Taylor approximation is and how wrong it can be.** Fix $\delta$ with $\|\delta\|_2\le\varepsilon$ and put $\varphi(t)=\ell(\theta,x+t\delta,y)$, $t\in[0,1]$ ($C^2$ when the ball lies in the region where $\ell$ is $C^2$; this is the extra requirement 'near each $x$' with $\varepsilon$ small enough). Integrate by parts once:
$$\int_0^1(1-t)\varphi''(t)\,dt=\big[(1-t)\varphi'(t)\big]_0^1+\int_0^1\varphi'(t)\,dt=-\varphi'(0)+\varphi(1)-\varphi(0).$$
Hence the Taylor formula with integral remainder
$$\ell(x+\delta)=\ell(x)+g^\top\delta+\int_0^1(1-t)\,\delta^\top H(x+t\delta)\delta\,dt .$$
(by the chain rule $\varphi'(0)=g^\top\delta$ and $\varphi''(t)=\delta^\top H(x+t\delta)\delta$). Since $|\delta^\top H\delta|\le\|H\|_{\rm op}\|\delta\|^2\le\Lambda\varepsilon^2$ and $\int_0^1(1-t)dt=\tfrac12$,
$$\big|\ell(x+\delta)-\ell(x)-g^\top\delta\big|\le\tfrac12\Lambda\varepsilon^2 .\qquad(\star)$$

   *This is the precise meaning of '$\approx$': the tangent-plane error is at most $\tfrac12\Lambda\varepsilon^2$, uniformly over the ball. The derivation is local: I prove the remainder formula rather than quoting it.*

2. **Cauchy–Schwarz, proved: $g^\top\delta\le\|g\|\|\delta\|$.** If $g=0$ or $\delta=0$ both sides are $0$. Otherwise $0\le\big\|\,\|\delta\|g-\|g\|\delta\,\big\|^2=2\|g\|^2\|\delta\|^2-2\|g\|\|\delta\|\,g^\top\delta$; divide by $2\|g\|\|\delta\|>0$. Equality holds iff $\|\delta\|g=\|g\|\delta$, i.e. iff $\delta$ is a *non-negative multiple* of $g$. Therefore for every feasible $\delta$:
$$g^\top\delta\le\|g\|_2\|\delta\|_2\le\varepsilon\|g\|_2 .$$

   *The expansion of the squared norm is the whole proof; no named theorem is needed. The second inequality uses $\|\delta\|\le\varepsilon$ and $\|g\|\ge0$.*

3. **The bound is attained: the maximizer of the linear model.** If $g\ne0$ put $\delta^*=\varepsilon\,\dfrac{g}{\|g\|_2}$. Then $\|\delta^*\|_2=\varepsilon$ (feasible) and $g^\top\delta^*=\varepsilon\dfrac{g^\top g}{\|g\|}=\varepsilon\|g\|_2$, so the upper bound of step 2 is achieved:
$$\max_{\|\delta\|_2\le\varepsilon}\big(\ell(x)+g^\top\delta\big)=\ell(x)+\varepsilon\|g\|_2 .$$
For $\varepsilon>0$ it is the *unique* maximizer: equality in step 2 forces $\|\delta\|=\varepsilon$ and $\delta=c\,g$ with $c\ge0$, i.e. $c=\varepsilon/\|g\|$. If $g=0$ the linear model is constant in $\delta$, the max is $\ell(x)=\ell(x)+\varepsilon\cdot0$ and every $\delta$ (e.g. $\delta=0$) attains it.

   *The maximum exists here for a simple reason — I produced the maximizer. (For the true loss existence follows from continuity on the compact ball, as the handout says.)*

4. **How close is this to the true inner maximum?.** Let $m=\max_{\|\delta\|\le\varepsilon}\ell(x+\delta)$. *Upper:* by $(\star)$ and step 2, for each feasible $\delta$, $\ell(x+\delta)\le\ell(x)+g^\top\delta+\tfrac12\Lambda\varepsilon^2\le\ell(x)+\varepsilon\|g\|+\tfrac12\Lambda\varepsilon^2$; so $m\le\ell(x)+\varepsilon\|g\|+\tfrac12\Lambda\varepsilon^2$. *Lower:* $m\ge\ell(x+\delta^*)\ge\ell(x)+g^\top\delta^*-\tfrac12\Lambda\varepsilon^2=\ell(x)+\varepsilon\|g\|-\tfrac12\Lambda\varepsilon^2$. Hence
$$\Big|\,m-\big(\ell(x)+\varepsilon\|g\|_2\big)\Big|\le\tfrac12\Lambda\varepsilon^2 .$$
Also $\ell(x+\delta^*)\ge m-\Lambda\varepsilon^2$: the first-order attack $\delta^*$ is within $\Lambda\varepsilon^2$ of the best attack.

   *This turns 'approximately' into a theorem with an explicit error, and shows that the approximation is first-order accurate: the error is $O(\varepsilon^2)$ while the main term is $O(\varepsilon)$.*

**Corner case.** **$\nabla_x\ell=0$.** The maximizer is not unique (any $\delta$ ties on the linear model) and the formula says 'no gain', but the true loss may still increase by up to $\tfrac12\Lambda\varepsilon^2$ (curvature), e.g. $\ell(z)=\tfrac\Lambda2z^2$ at $x=0$: $g=0$ but $\max=\tfrac\Lambda2\varepsilon^2$. This is the reason part 3 needs a caveat.

**$\varepsilon=0$.** Max is $\ell(x)$, formula consistent.

**Other norms.** For $\|\delta\|_\infty\le\varepsilon$ the maximizer is $\varepsilon\operatorname{sign}(g)$ and the value $\ell+\varepsilon\|g\|_1$ (FGSM of HW1): the answer is the dual norm of the gradient. For $\ell_2$ it is the $\ell_2$ norm again (self-dual).

**Not exactly the loss maximizer.** $\delta^*$ is the one-step $\ell_2$ 'fast gradient method' direction; it maximizes the *model*, not the loss.

**Putting it together.** Cauchy–Schwarz gives $g^\top\delta\le\|g\|\|\delta\|\le\varepsilon\|g\|$, attained at $\boxed{\delta^*=\varepsilon\,\nabla_x\ell/\|\nabla_x\ell\|_2}$ (unique for $\varepsilon>0$, $g\ne0$). So $\max_{\|\delta\|\le\varepsilon}\ell(x+\delta)\approx\ell(x)+\varepsilon\|\nabla_x\ell\|_2$, with error at most $\tfrac12\Lambda\varepsilon^2$ ($\Lambda$ = sup of the input-Hessian operator norm on the ball): first-order exact, not exact.

**Further.** *Bridge:* teaching deck `14-fgsm` ('First-order Taylor model of the loss', 'When the linear approximation fails') and `05-hessian-taylor` ('Lagrange remainder intuition'); the $\ell_\infty$ analogue is HW1's FGSM analysis. *Sample question:* maximize $a^\top\delta$ over $\|\delta\|_2\le\varepsilon$ for $a=(3,4)$: $\varepsilon\cdot5$ at $\delta=\varepsilon(0.6,0.8)$. *Further:* PGD iterates this step with projection onto the ball and re-linearization each step, which is what repairs the $O(\varepsilon^2)$ error.

### Part 3 (6 pts) — AT $\approx$ gradient-norm regularization; its limitation

**Question.** Using part 2, show adversarial training is approximately $\min_\theta\mathbb{E}_{(x,y)\sim D}[\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2]$. Explain mathematically why the extra term penalizes local input sensitivity, and discuss one important limitation: when do higher-order Taylor terms become significant?

*What is being asked.* Part 2 replaced the inner max by a closed form. Now I substitute it inside the expectation, use linearity of expectation to split off a regularizer, and then interpret that regularizer: $\|\nabla_x\ell\|$ should be a measure of how fast the loss changes when the input is wiggled. Finally I must say when the tangent-plane picture is misleading — the answer is controlled by the remainder $\tfrac12\Lambda\varepsilon^2$ from part 2.

**Notation hint.** $\mathcal{R}_{\rm reg}(\theta)=\mathbb{E}[\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2]=R(\theta)+\varepsilon\,\mathbb{E}\|\nabla_x\ell\|_2$ = the regularized objective; $\Lambda$ as in part 2 (uniform bound on the input Hessian over the balls).

*Watch the notation.* The gradient in the penalty is with respect to the **input** $x$, while the optimization is over $\theta$: training the regularized objective needs derivatives of $\|\nabla_x\ell\|$ w.r.t. $\theta$ ('double backpropagation'), and the norm is *not squared* (so it is non-smooth where $\nabla_x\ell=0$).

**In words.** Instead of 'find the worst point in the ball and train on it', the first-order view says 'train on the clean point, but also push down how steeply the loss rises around it'. The steeper the loss, the more an $\varepsilon$-move can hurt, so the penalty is exactly the first-order damage $\varepsilon\|\nabla_x\ell\|$.

```mermaid
flowchart TB
  AT["adversarial training<br/>min E[max_{δ} ℓ]"] --> FO["≈ min E[ℓ + ε‖∇_x ℓ‖]"]
  FO --> lim["limitation: local linearization<br/>misses curvature / kinks"]
```

*Interactive diagram (HTML):* `grad-reg`

**Playground.**

```python
# Gradient-norm regularizer proxy for AT
loss, grad_norm, eps = 0.4, 2.5, 0.1
proxy = loss + eps * grad_norm
print("clean loss", loss)
print("AT proxy", proxy)
print("extra robust penalty", eps * grad_norm)
```

**Warm-up.** Logistic regression, $\ell=\log(1+e^{-m})$ with margin $m=y\,w^\top x$, $\|w\|_2=1$, point with $m=2$, $\varepsilon=0.1$. Here $\nabla_x\ell=-\sigma(-m)\,y\,w$, so $\|\nabla_x\ell\|=\sigma(-2)\approx0.1192$. Regularized value: $\ell(2)+0.1\cdot0.1192=0.1269+0.0119=0.1388$. Exact worst case: the loss decreases with the margin and the worst perturbation lowers the margin by $\varepsilon\|w\|=0.1$, giving $\ell(1.9)=0.1393$. Relative error $\approx0.4\%$ — the first-order picture is excellent for small $\varepsilon$ and a smooth loss. At $\varepsilon=2$ the penalty form gives $0.1269+0.2384=0.365$ while the truth is $\ell(0)=0.693$: nearly twice as large.

**Derivation.**

1. **Plug part 2 into the expectation.** For each $(x,y)$, part 2 gives $\max_{\|\delta\|\le\varepsilon}\ell(\theta,x+\delta,y)=\ell(\theta,x,y)+\varepsilon\|\nabla_x\ell(\theta,x,y)\|_2+r_\theta(x,y)$ with $|r_\theta|\le\tfrac12\Lambda\varepsilon^2$. Take expectations (linearity):
$$R_{\rm rob}(\theta)=R(\theta)+\varepsilon\,\mathbb{E}\|\nabla_x\ell(\theta,x,y)\|_2+\mathbb{E}[r_\theta],\qquad|\mathbb{E}r_\theta|\le\tfrac12\Lambda\varepsilon^2 .$$
Dropping the last term, $\min_\theta R_{\rm rob}(\theta)\approx\min_\theta\mathbb{E}[\ell+\varepsilon\|\nabla_x\ell\|_2]$, and the two objectives differ by at most $\tfrac12\Lambda\varepsilon^2$ for each $\theta$ (if the Hessian bound is uniform in $\theta$ the minimum values differ by at most the same amount).

   *Linearity of expectation splits the sum; integrability of $\|\nabla_x\ell\|_2$ is part of the standing integrability assumption.*

2. **Why $\varepsilon\|\nabla_x\ell\|_2$ measures local sensitivity.** For a unit direction $u$ the directional derivative of the loss is $\nabla_x\ell^\top u$, the instantaneous rate of change of the loss per unit input movement along $u$. By Cauchy–Schwarz (part 2) $\max_{\|u\|=1}\nabla_x\ell^\top u=\|\nabla_x\ell\|_2$, attained at $u=\nabla_x\ell/\|\nabla_x\ell\|$. So $\|\nabla_x\ell\|_2$ is *exactly* the steepest local rate of increase of the loss; a movement of length $\varepsilon$ in the worst direction raises the loss by about $\varepsilon\|\nabla_x\ell\|$. Penalizing it therefore forces the loss surface to be flat around the data points (small first-order response in *every* direction), and a model with a small penalty has a small local Lipschitz constant $\|\nabla_x\ell\|$ at the training points.

   *This links the penalty to part 2.1: there the *global* Lipschitz constant $L_\ell$ bounded the gap; here the *local* constant $\|\nabla_x\ell\|$ plays that role at each data point.*

3. **What the penalty is made of (chain rule).** For cross-entropy on logits $z(x)$ with softmax $p$, $\nabla_x\ell=J_z(x)^\top(p-e_y)$ where $J_z$ is the logit Jacobian. So $\|\nabla_x\ell\|\le\|J_z\|_{\rm op}\,\|p-e_y\|_2$: the penalty is small if the network is locally flat ($J_z$ small) **or** if it is confidently right ($p\approx e_y$). The regularizer thus pushes toward flat *and* confident predictions.

   *The second factor shows a side effect: well-classified points contribute almost no penalty, so the regularizer concentrates on points near the decision boundary.*

4. **Limitation: higher-order terms.** The true inner maximum is within $\tfrac12\Lambda\varepsilon^2$ of $\ell+\varepsilon\|\nabla_x\ell\|$ (part 2 step 4). The second-order term matters when it is comparable to the first-order term, $\tfrac12\Lambda\varepsilon^2\gtrsim\varepsilon\|g\|$, i.e. $\varepsilon\gtrsim2\|g\|/\Lambda$:

* **large $\varepsilon$**, or **high curvature $\Lambda$** (deep nets can have very curved loss surfaces);
* **small gradient but large curvature**: e.g. $\ell(z)=\tfrac\Lambda2z^2$ at $x=0$ has $\nabla\ell=0$, so the penalty is $0$, but the true worst-case loss is $\tfrac\Lambda2\varepsilon^2$ (with $\Lambda=10^4$, $\varepsilon=0.1$: $50$). The penalty says 'perfectly insensitive' while an attack gains $50$;
* **Piecewise-linear (ReLU) networks** have zero Hessian inside each linear region, so the first-order model is exact *inside* a region, but the ball of radius $\varepsilon$ can cross region boundaries (kinks) where the gradient jumps; the loss is not $C^2$ there and the Taylor model sees only the local linear piece;
* the gradient can be **masked** (saturated softmax, shattered gradients): training can drive $\|\nabla_x\ell\|$ to zero at the data points without flattening the loss on the ball, giving a false sense of robustness (a multi-step attack still finds high loss).

For *convex* $\ell$ in $x$ the tangent plane underestimates: $\ell(x+\delta)\ge\ell(x)+g^\top\delta$, so the regularized objective is a *lower* bound on $R_{\rm rob}$ and cannot certify anything.

   *The honest reading of '$\approx$': first-order accuracy is a statement about small $\varepsilon$ and smooth losses; adversarial training with PGD uses the true inner max (multi-step) precisely to avoid depending on it.*

**Corner case.** **$\varepsilon\to0$:** penalty vanishes and we recover standard training; **$\varepsilon$ large:** penalty dominates and the model may underfit.

**Where $\nabla_x\ell=0$** the penalty $\|\cdot\|_2$ is not differentiable in $\theta$ (practice: squared norm or finite-difference double backprop).

**ReLU and $C^2$.** The handout's $C^2$ assumption is false for ReLU networks (kinks), so for them the Taylor remainder formula is only valid inside a linear region and 'approximately' must be read more loosely; the cross-entropy over piecewise-linear logits is still non-quadratic inside a region.

**Mean vs max.** The regularizer averages first-order damage over the data; it is not a worst-case certificate.

**Putting it together.** $R_{\rm rob}(\theta)=R(\theta)+\varepsilon\,\mathbb{E}\|\nabla_x\ell\|_2+O(\varepsilon^2)$, so adversarial training $\approx\min_\theta\mathbb{E}[\ell+\varepsilon\|\nabla_x\ell\|_2]$, an input-gradient-norm regularizer: $\|\nabla_x\ell\|_2=\max_{\|u\|=1}\nabla_x\ell^\top u$ is the steepest local rate of loss increase. Limitation: the dropped remainder is up to $\tfrac12\Lambda\varepsilon^2$, which matters for large $\varepsilon$, high curvature (even with $\nabla_x\ell=0$) and piecewise-linear networks whose kinks lie inside the ball; gradient masking can also fool the penalty.

**Further.** *Reading:* gradient regularization / double backpropagation (Drucker & LeCun 1992; Ross & Doshi-Velez 2018) and Simon-Gabriel et al. 2019 ('First-order adversarial vulnerability') for the formal link between $\varepsilon\|\nabla_x\ell\|$ and adversarial damage. *Sample question:* for $\ell(z)=\log(1+e^{-w^\top z})$ with $\|w\|=2$, give the regularized objective at margin $1$ and $\varepsilon=0.05$: $\ell(1)+0.05\cdot2\,\sigma(-1)$. *Bridge:* the practical notebooks use query-based attacks precisely when no gradient is available — the first-order view above then has to be replaced by estimated gradients (Problems 3–4).

## Problem 3. ZOO and Coordinate Finite Differences (25 points)

Classifier $F:\mathbb{R}^d\to[0,1]^K$, $K\ge3$; one query at $x$ returns the whole vector $F(x)$. With hidden logits $z_1,\dots,z_K$, $[F(x)]_j=e^{z_j(x)}/\sum_{k}e^{z_k(x)}$. For target class $t$ and confidence $\kappa\ge0$ the ZOO loss is
$$f(x,t)=\max\Big\{\max_{j\ne t}\big(\log[F(x)]_j-\log[F(x)]_t\big),\,-\kappa\Big\}.$$

### Part 1 (5 pts) — f in terms of logits

**Question.** Express $f(x,t)$ in terms of the logits. Characterize when $f(x,t)=-\kappa$ using the gaps $z_t(x)-z_j(x)$, $j\ne t$.

*What is being asked.* The loss is written with log-probabilities, but the attacker only 'sees' probabilities. I should check that this is secretly a function of *logit differences* (the softmax normalizer should disappear in a difference of logs), and then translate the clipping at $-\kappa$ into a statement about margins of the target class over each other class.

**Notation hint.** $z_j(x)$ = logit of class $j$; $F_j=[F(x)]_j$ = softmax probability; $Z(x)=\sum_ke^{z_k(x)}>0$ = the normalizer (a *single* number shared by all classes); $t$ = target class; $\kappa\ge0$ = confidence margin.

*Watch the notation.* The sign convention: $f$ has $z_j-z_t$ (competitor **minus** target), so *small/negative $f$ is good for the attacker* (target winning); the gaps in the second question are $z_t-z_j$ (target **minus** competitor), with the opposite sign.

**In words.** Log of a ratio of probabilities is a difference of logits, because the same normalizer sits in the numerator and denominator. So $f$ is 'the biggest amount by which some competitor's logit exceeds the target's', clipped from below at $-\kappa$ so the attacker stops caring once the target wins by a margin $\kappa$.

```mermaid
flowchart TB
  F["F(x)=softmax(z(x))"] --> f["f(x,t)=max{ max_{j≠t} log F_j − log F_t , −κ }"]
  f --> sat{"f = −κ ?"}
  sat -->|yes| gap["z_t − z_j ≥ κ for all j≠t"]
  sat -->|no| active["f = max_{j≠t}(z_j − z_t)"]
```

*Interactive diagram (HTML):* `zoo-loss`

**Playground.**

```python
# ZOO hinge in logit space (κ=0): f = max_{j≠t}(z_j - z_t)
z = [0.0, 1.2, -0.5]
t, kappa = 0, 0.0
inner = max(zj - z[t] for j, zj in enumerate(z) if j != t)
f = max(inner, -kappa)
print("inner gap", inner, "f", f, "saturated", f == -kappa)
```

**Warm-up.** Logits $z=(2,0,-1)$, $t=1$. Normalizer $Z=e^2+1+e^{-1}=7.389+1+0.368=8.757$, so $F=(0.8438,0.1142,0.0420)$. Then $\log F_2-\log F_1=\log(0.1142/0.8438)=-2.000=z_2-z_1$ and $\log F_3-\log F_1=-3.000=z_3-z_1$. For $\kappa=0$: $f=\max\{-2,0\}=0$ (target already wins: clipped). For $\kappa=3$: $f=\max\{-2,-3\}=-2>-\kappa$ because the margin of the target over class 2 is only $2<3$.

**Derivation.**

1. **Log-softmax and the cancelling normalizer.** Since $F_j=e^{z_j}/Z$ with $Z>0$, $\ \log F_j=z_j-\log Z$ (all probabilities are $>0$, so the logs exist). Hence for any $j$ and $t$
$$\log F_j-\log F_t=(z_j-\log Z)-(z_t-\log Z)=z_j-z_t .$$

   *The term $\log Z$ is the same for every class (it does not depend on $j$), so it cancels exactly. This also shows $f$ is invariant under $z\mapsto z+c\mathbf 1$.*

2. **The loss in logit form.** $$f(x,t)=\max\Big\{\max_{j\ne t}\big(z_j(x)-z_t(x)\big),\,-\kappa\Big\}=\max\Big\{-\min_{j\ne t}\big(z_t(x)-z_j(x)\big),\,-\kappa\Big\}.$$

   *$\max_j(-a_j)=-\min_ja_j$; I wrote it in terms of the gaps $z_t-z_j$ because the next step needs them.*

3. **When is $f=-\kappa$?.** For reals $a,b$: $\max\{a,b\}=b$ iff $a\le b$. With $a=\max_{j\ne t}(z_j-z_t)$ and $b=-\kappa$:
$$f(x,t)=-\kappa\iff\max_{j\ne t}(z_j-z_t)\le-\kappa\iff z_j-z_t\le-\kappa\ \ \forall j\ne t\iff z_t(x)-z_j(x)\ge\kappa\ \ \forall j\ne t .$$
(A maximum of finitely many numbers is $\le c$ iff every one of them is $\le c$.) Otherwise $f=\max_{j\ne t}(z_j-z_t)>-\kappa$. Also $f\ge-\kappa$ always.

   *Both directions are covered because every step is an 'iff'; in particular the boundary case $z_t-z_j=\kappa$ for some $j$ also gives $f=-\kappa$ (the two arguments of the outer max are then equal).*

4. **Reading the answer.** $f=-\kappa$ means: *the target logit beats every other logit by at least $\kappa$*. For $\kappa=0$ this says $t$ is a (weak) arg-max (ties allowed); $f>0$ iff some competitor has a strictly larger logit than the target. For $\kappa>0$ it is a targeted success with confidence margin $\kappa$. Once $f=-\kappa$ the loss is flat in $x$ (a constant), so the attacker stops pushing: that is the purpose of the clip.

   *This is why $f$ is used for targeted attacks: minimising $f$ drives the target's margin up to $\kappa$ and no further.*

**Corner case.** **Ties at $\kappa=0$.** At a point where the target ties with the best competitor $f=0$ exactly, but 'predicted class $=t$' is ambiguous; so use $\kappa>0$ for a strict success.

**Zero probabilities.** In floating point $F_j$ can underflow to $0$ and $\log F_j=-\infty$; mathematically $F_j>0$ always, and in practice ZOO adds a small $\epsilon$ inside the log.

**$K\ge3$.** The identity does not need $K\ge3$; the assumption is only there so that there are at least two competitors (so the inner max is non-trivial).

**Putting it together.** $f(x,t)=\max\{\max_{j\ne t}(z_j(x)-z_t(x)),-\kappa\}$ (the normalizer cancels), and $\boxed{f(x,t)=-\kappa\iff z_t(x)-z_j(x)\ge\kappa\ \text{for all }j\ne t}$; otherwise $f=\max_{j\ne t}(z_j-z_t)>-\kappa$.

**Further.** *Sample question:* if $z=(1,4,3)$ and $t=2$, for which $\kappa$ is $f=-\kappa$? gaps $4-1=3$, $4-3=1$, so $\kappa\le1$. *Reading:* Chen et al. 2017 (ZOO) define $f$ with a log-probability margin exactly as in the handout; Carlini–Wagner use the logit version (same up to the $\log Z$ cancellation shown above). *Bridge:* practical notebook `P03_BlackBox` starts with coordinate-based ZOO (this loss) before NES.

### Part 2(i) (5 pts) — smooth expression and Taylor expansion at $\pm h$

**Question.** On the segment $x+se_i$, $|s|\le h$, assume the same $j^\star\ne t$ uniquely attains the inner maximum and its value stays strictly above $-\kappa$; assume $s\mapsto(z_{j^\star}-z_t)(x+se_i)$ is $C^3$ with $|\text{third derivative}|\le B$ on $[-h,h]$. Identify the smooth expression for $f(x+se_i,t)$ on this segment and expand it at $s=h$ and $s=-h$ about $s=0$.

*What is being asked.* $f$ is a max of several functions, so in general it has kinks. The hypotheses are designed so that, along this one segment, only one of the pieces is active and the clip is inactive, so $f$ *is* just one smooth function. Then I Taylor-expand that function to third order with a remainder at the two points $\pm h$, keeping the remainders explicit because part (ii) will subtract them.

**Notation hint.** $\varphi(s):=\big(z_{j^\star}-z_t\big)(x+se_i)$ for $|s|\le h$ — a function of one real variable $s$; $\varphi',\varphi'',\varphi'''$ its derivatives; $\xi_\pm$ = unspecified points (Lagrange remainder points).

*Watch the notation.* Derivatives of $\varphi$ in $s$ are *partial derivatives of $z_{j^\star}-z_t$ along $e_i$*: $\varphi'(0)=\partial_{x_i}(z_{j^\star}-z_t)(x)$, which equals $\partial f/\partial x_i$ at $x$ only *because* $f=\varphi$ on the segment (shown below).

**In words.** On this segment $f$ equals one fixed smooth curve. A smooth curve can be approximated near $0$ by a quadratic, and the leftover is controlled by the third derivative; I do this at $+h$ and at $-h$ so that the odd terms will cancel when I subtract.

```mermaid
flowchart LR
  smooth["same j* active, above −κ"] --> phi["φ(s)=f(x+s e_i,t)"]
  phi --> tay["Taylor at ±h"]
  tay --> odd["odd powers cancel in central diff"]
```

*Interactive diagram (HTML):* `taylor-fd`

**Playground.**

```python
# Central difference cancels even Taylor terms
# phi(h)=phi(0)+h phi' + h^2 phi''/2 + h^3 phi'''/6 + ...
# (phi(h)-phi(-h))/(2h) = phi' + h^2 phi'''/6 + ...
B, h = 12.0, 0.1
err_bound = B * h*h / 6
print("error bound B h^2/6 =", err_bound)
```

**Warm-up.** Take $\varphi(s)=e^s$ and $h=0.1$. Then $\varphi(0)=\varphi'(0)=\varphi''(0)=1$ and the quadratic is $1+0.1+0.005=1.105$; the true value is $e^{0.1}=1.105171$, remainder $1.71\cdot10^{-4}$. The Lagrange form says remainder $=\tfrac{h^3}{6}\varphi'''(\xi)=1.667\cdot10^{-4}\,e^{\xi}$ with $\xi\in(0,0.1)$; indeed $e^\xi=1.025$ at $\xi\approx0.025$. At $s=-h$: $e^{-0.1}=0.904837$, quadratic $1-0.1+0.005=0.905$, remainder $-1.63\cdot10^{-4}=-\tfrac{h^3}{6}e^{\xi_-}$ with $\xi_-\in(-0.1,0)$ (the sign flips because $(-h)^3<0$).

**Derivation.**

1. **On the segment, $f$ is the smooth function $\varphi$.** Fix $s$ with $|s|\le h$ and write $u=x+se_i$. By hypothesis $j^\star$ is the unique maximizer in $\max_{j\ne t}(z_j-z_t)(u)$, so that inner maximum equals $\varphi(s)$, and $\varphi(s)>-\kappa$ strictly. Then
$$f(u,t)=\max\{\varphi(s),-\kappa\}=\varphi(s)\qquad(|s|\le h),$$
because $\max\{a,b\}=a$ when $a>b$.

   *Uniqueness of the maximizer is what stops a second smooth piece from taking over (a max of two smooth functions has a kink where they cross); 'strictly above $-\kappa$' is what keeps the clip inactive.*

2. **Consequence: $\partial f/\partial x_i(x,t)=\varphi'(0)$.** Because $f(x+se_i,t)=\varphi(s)$ for all $|s|\le h$ — an interval around $s=0$ — the difference quotient $\frac{f(x+se_i,t)-f(x,t)}{s}=\frac{\varphi(s)-\varphi(0)}{s}$ for small $s\neq0$, and its limit is $\varphi'(0)$. Hence $\dfrac{\partial f}{\partial x_i}(x,t)$ exists and equals $\varphi'(0)$.

   *The partial derivative is the derivative of the restriction to the coordinate line, and the restriction agrees with $\varphi$ in a neighbourhood of $0$.*

3. **Taylor expansion with Lagrange remainder at $s=h$ and $s=-h$.** Tool (Taylor with Lagrange remainder, order 2): if $\varphi$ is $C^3$ on an interval containing $0$ and $s$, then there is $\xi$ strictly between $0$ and $s$ with
$$\varphi(s)=\varphi(0)+s\varphi'(0)+\tfrac{s^2}{2}\varphi''(0)+\tfrac{s^3}{6}\varphi'''(\xi).$$
Hypothesis holds: $\varphi$ is $C^3$ on $[-h,h]$ by assumption. Apply with $s=h$ and with $s=-h$:
$$\varphi(h)=\varphi(0)+h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)+\tfrac{h^3}{6}\varphi'''(\xi_+),\quad\xi_+\in(0,h),$$
$$\varphi(-h)=\varphi(0)-h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)-\tfrac{h^3}{6}\varphi'''(\xi_-),\quad\xi_-\in(-h,0).$$
Both remainders satisfy $\big|\tfrac{h^3}{6}\varphi'''(\xi_\pm)\big|\le\tfrac{Bh^3}{6}$ since $\xi_\pm\in[-h,h]$.

   *The minus sign in front of $\tfrac{h^3}{6}\varphi'''(\xi_-)$ and in front of $h\varphi'(0)$ comes from $(-h)^3=-h^3$ and $(-h)^1=-h$; even powers keep their sign. That sign pattern is exactly what makes the central difference work in part (ii).*

**Corner case.** **Ties inside the segment.** If $j^\star$ shares the maximum with another class at some $s$ then $f$ can have a kink there; $f=\varphi$ may still hold but $\varphi$ is no longer the expression of 'the max' near the tie — uniqueness (as in the handout) avoids this. Part 3 is exactly the failing case.

**Clip active.** If $\varphi(s)\le-\kappa$ somewhere on the segment, $f=-\kappa$ there and $f$ is flat; gradients of $f$ are $0$ and a ZOO step does nothing.

**$h$ larger than the smooth zone.** If the unique-maximizer region is smaller than $h$ the expansion is false for the corresponding $s$: $h$ must be small enough for the assumption to hold.

**Putting it together.** On the segment, $f(x+se_i,t)=\varphi(s)=(z_{j^\star}-z_t)(x+se_i)$, so $\partial f/\partial x_i(x,t)=\varphi'(0)$ and
$\varphi(\pm h)=\varphi(0)\pm h\varphi'(0)+\tfrac{h^2}{2}\varphi''(0)\pm\tfrac{h^3}{6}\varphi'''(\xi_\pm)$ with $\xi_+\in(0,h)$, $\xi_-\in(-h,0)$ and $|\varphi'''|\le B$.

**Further.** *Alternative:* the same expansion with the integral remainder $\tfrac12\int_0^{\pm h}(\pm h-r)^2\varphi'''(r)\,dr$ gives the same bound $\tfrac{B|h|^3}{6}$ since $\tfrac12\int_0^h(h-r)^2dr=\tfrac{h^3}{6}$ — and shows why $\tfrac16$ appears. *Bridge:* the teaching deck's `05-hessian-taylor` ('Lagrange remainder intuition').

### Part 2(ii) (7 pts) — $|\hat g_i-\partial_if|\le Bh^2/6$, and $2d$ queries

**Question.** Bound $\big|\hat g_i-\partial f(x,t)/\partial x_i\big|\le c_0Bh^2$ with an explicit $c_0$ for $\hat g_i=\dfrac{f(x+he_i,t)-f(x-he_i,t)}{2h}$. Count the queries to estimate all $d$ coordinates.

*What is being asked.* Now I subtract the two expansions from (i). The terms that do not depend on the sign of $s$ ($\varphi(0)$ and $\varphi''(0)$) should cancel, leaving $2h\varphi'(0)$ plus a remainder of size $h^3$. Dividing by $2h$ gives the true derivative plus an error of order $h^2$, and I want the exact constant. Then I just count how many evaluations of $f$ the formula needs for $d$ coordinates.

**Notation hint.** $\hat g_i$ = central-difference estimate of the $i$-th partial derivative; $\varphi,\xi_\pm,B$ as in (i); $c_0$ = the constant to be found.

*Watch the notation.* The error is $O(h^2)$, *not* $O(h)$: the first-order error term of a one-sided difference cancels by symmetry. And $\hat g_i$ uses *two* values of $f$ per coordinate (it never uses $f(x)$ itself).

**In words.** Symmetric differences of a smooth function cancel all even-order Taylor terms. What survives of the third-order term is, after dividing by $2h$, an error of size $\tfrac{h^2}{6}\times$(third derivative). So the central difference is as accurate as $h^2$, and each coordinate costs two queries.

```mermaid
flowchart TB
  fd["ĝ_i = [f(+h e_i) − f(−h e_i)] / (2h)"] --> err["|ĝ_i − ∂_i f| ≤ B h² / 6"]
  fd --> q["2 queries per coordinate"]
  q --> all["2d queries for full ∇̂"]
```

*Interactive diagram (HTML):* `central-diff`

**Playground.**

```python
# Query count + O(h²) error for ZOO finite differences
d, h, B = 784, 1e-3, 30.0
queries = 2 * d
err = B * h**2 / 6
print("queries for full gradient ≈", queries)
print("per-coord error bound", err)
```

**Warm-up.** $\varphi(s)=\cos s$ at $0$: true derivative $\varphi'(0)=0$, $\varphi'''(s)=\sin s$, $B=\sin h\approx h$. Central difference $(\cos h-\cos(-h))/(2h)=0$ — error $0$, consistent with the bound (here the remainders cancel exactly because $\cos$ is even). Take $\varphi(s)=\sin s$: $\varphi'(0)=1$, $B=1$ ($|\cos|\le1$). $h=0.1$: $\hat g=\frac{\sin0.1-\sin(-0.1)}{0.2}=\frac{2\cdot0.0998334}{0.2}=0.998334$; error $1.67\cdot10^{-3}$, bound $Bh^2/6=1.667\cdot10^{-3}$ — essentially equal. And $h=0.05$: error $4.17\cdot10^{-4}$, four times smaller (second-order).

**Derivation.**

1. **Subtract the two expansions.** From (i):
$$\varphi(h)-\varphi(-h)=2h\,\varphi'(0)+\tfrac{h^3}{6}\big(\varphi'''(\xi_+)+\varphi'''(\xi_-)\big).$$
The terms $\varphi(0)$ and $\tfrac{h^2}{2}\varphi''(0)$ appear with the *same* sign in both expansions and cancel; the terms with odd powers add. Since $f(x\pm he_i,t)=\varphi(\pm h)$ (step 1 of (i)):
$$\hat g_i=\frac{\varphi(h)-\varphi(-h)}{2h}=\varphi'(0)+\frac{h^2}{12}\big(\varphi'''(\xi_+)+\varphi'''(\xi_-)\big).$$

   *Dividing $\tfrac{h^3}{6}(\cdot)$ by $2h$ gives $\tfrac{h^2}{12}(\cdot)$.*

2. **Triangle inequality and the constant.** Since $\varphi'(0)=\partial f/\partial x_i(x,t)$ (step 2 of (i)):
$$\Big|\hat g_i-\frac{\partial f}{\partial x_i}(x,t)\Big|=\frac{h^2}{12}\big|\varphi'''(\xi_+)+\varphi'''(\xi_-)\big|\le\frac{h^2}{12}\big(|\varphi'''(\xi_+)|+|\varphi'''(\xi_-)|\big)\le\frac{h^2}{12}\cdot2B=\frac{B\,h^2}{6}.$$
So $\boxed{c_0=\tfrac16}$.

   *Same as 'each remainder is at most $\tfrac{Bh^3}{6}$, their sum at most $\tfrac{Bh^3}{3}$, divided by $2h$'. In words: $\tfrac{B h^3/6+Bh^3/6}{2h}=\tfrac{Bh^2}{6}$.*

3. **Is $\tfrac16$ the best constant?.** Yes: take $\varphi(s)=\tfrac{B}{6}s^3$ (so $\varphi'''\equiv B$ and $\varphi'(0)=0$). Then $\hat g=\frac{Bh^3/6-(-Bh^3/6)}{2h}=\frac{Bh^2}{6}$, so the bound is attained and no smaller $c_0$ works for all admissible functions. (If $\varphi'''$ is continuous the intermediate value theorem even gives a single $\xi$ with error exactly $\tfrac{h^2}{6}\varphi'''(\xi)$.)

   *'Optimal' here means: there is an admissible function (cubic) for which equality holds, so the constant cannot be lowered.*

4. **Query count.** Each $\hat g_i$ needs $f(x+he_i,t)$ and $f(x-he_i,t)$; each evaluation of $f$ needs one query of $F$ at that point (the whole softmax vector comes back, which is all $f$ uses). The $2d$ points $x\pm he_i$ are distinct, so there is nothing to share: **$2d$ queries** for the full gradient estimate ($f(x)$ is not needed). Under the assumption for every coordinate $i$ (with constants $B_i\le B$) the estimate satisfies $\|\hat g-\nabla f\|_\infty\le\tfrac{Bh^2}{6}$ and $\|\hat g-\nabla f\|_2\le\sqrt d\,\tfrac{Bh^2}{6}$.

   *A one-sided difference needs only $d+1$ queries (reusing $f(x)$) but its error is $O(h)$ (bound $\tfrac{B_2h}{2}$, $B_2$ a second-derivative bound): the extra $d-1$ queries buy one more order of $h$.*

**Corner case.** **Noise / rounding.** If each evaluation of $f$ carries error up to $\eta$, the estimate gets an extra $\le\eta/h$; total $\tfrac{Bh^2}{6}+\tfrac{\eta}{h}$, minimised at $h=(3\eta/B)^{1/3}$. Taking $h\to0$ is not free numerically.

**$B=0$** ($\varphi$ quadratic): the estimate is exact for every $h$ (central differences are exact for quadratics).

**Assumption broken** (kink, tie, active clip): the bound does not apply — see Part 3.

**Per-coordinate hypotheses.** The handout states them on the segment $x+se_i$; for the full vector they must hold for each $i$ (different $j^\star_i$ are fine).

**Putting it together.** $\hat g_i=\varphi'(0)+\tfrac{h^2}{12}(\varphi'''(\xi_+)+\varphi'''(\xi_-))$, hence $\boxed{\big|\hat g_i-\partial_{x_i}f(x,t)\big|\le\tfrac16Bh^2}$ ($c_0=1/6$, attained by $\varphi=\tfrac B6s^3$). Estimating all $d$ coordinates costs $\boxed{2d}$ queries.

**Further.** *Sample question:* $\varphi(s)=e^{2s}$ near $0$, $h=0.1$, bound? $B=8e^{0.2}=9.77$, bound $9.77\cdot0.01/6=0.0163$; actual $|\sinh(0.2)/0.1-2|=0.0134$. *Reading:* ZOO (Chen et al. 2017) uses exactly these symmetric differences, coordinate by coordinate, and picks random coordinates per step to cut the $2d$ cost; practical notebook `P03_BlackBox` (coordinate-based ZOO part).

### Part 3 (8 pts) — the kink example

**Question.** One-dimensional, three-class, $t=1$, $z_1(x)=0$, $z_2(x)=1+x$, $z_3(x)=1-2x$. Find the one-sided derivatives of $f(x,1)$ at $x=0$. Evaluate $\hat g_1$ at zero and explain what its limit as $h\downarrow0$ says about differentiability.

*What is being asked.* This is the example where the hypotheses of Part 2 fail on purpose: at $x=0$ two competitors, classes 2 and 3, *tie* ($z_2=z_3=1$), so the inner max is a max of two different lines and I expect a corner. I need to compute the function explicitly, get the slopes on each side, then compute the symmetric quotient and compare.

**Notation hint.** $f(x):=f(x,1)$; $f'_+(0)=\lim_{s\downarrow0}\frac{f(s)-f(0)}{s}$ (right), $f'_-(0)=\lim_{s\uparrow0}\frac{f(s)-f(0)}{s}$ (left, with $s<0$); $\hat g_1(h)=\frac{f(h)-f(-h)}{2h}$.

*Watch the notation.* The left derivative uses negative $s$ in the denominator: slope $=\frac{f(0)-f(-h)}{h}$ for the left side. Also $\kappa$ is not specified in the handout: I show the answer does not depend on $\kappa\ge0$.

**In words.** $f$ is the larger of two straight lines meeting at a corner. The slope to the right of the corner is the slope of one line, to the left the other. The symmetric quotient straddles the corner and returns a blend of the two slopes — a number that is the slope of neither line.

```mermaid
flowchart TB
  z["z1=0, z2=1+x, z3=1−2x"] --> kink["at x=0: j* switches 2↔3"]
  kink --> left["left derivative from z3"]
  kink --> right["right derivative from z2"]
  kink --> fd["central ĝ averages both sides"]
```

*Interactive diagram (HTML):* `kink-example`

**Playground.**

```python
# Kink example: t=1, z1=0, z2=1+x, z3=1-2x, κ=0
# For x>0 active rival is 2 → f=1+x; for x<0 active is 3 → f=1-2x
def f(x):
    return max(1+x, 1-2*x)  # since z1=0 ⇒ zj-z1 = zj

h = 0.1
g_hat = (f(h) - f(-h)) / (2*h)
print("f(+h), f(-h) =", f(h), f(-h))
print("central ĝ =", g_hat)
print("right slope ≈", (f(h)-f(0))/h, "left slope ≈", (f(0)-f(-h))/h)
```

**Warm-up.** Numbers ($\kappa=0$): $f(0)=\max\{1,1,0\}=1$; $f(0.1)=\max\{1.1,0.8,0\}=1.1$; $f(-0.1)=\max\{0.9,1.2,0\}=1.2$. Right slope $(1.1-1)/0.1=1$. Left slope $(f(0)-f(-0.1))/0.1=(1-1.2)/0.1=-2$. Central: $(1.1-1.2)/0.2=-0.5$.

**Derivation.**

1. **Write $f(x,1)$ explicitly.** With $t=1$: $z_2-z_1=1+x$, $z_3-z_1=1-2x$, so
$$f(x,1)=\max\{\,1+x,\ 1-2x,\ -\kappa\,\}.$$
Now $\max\{1+x,1-2x\}=1+\max\{x,-2x\}\ge1$ for every real $x$ (because $\max\{x,-2x\}\ge0$: it is $x$ if $x\ge0$ and $-2x>0$ if $x<0$). Since $-\kappa\le0<1$, the clip never activates, for any $\kappa\ge0$:
$$f(x,1)=1+\max\{x,-2x\}=\begin{cases}1+x,&x\ge0,\\ 1-2x,&x\le0.\end{cases}$$

   *Checking that the clip $-\kappa$ is *irrelevant* here is the reason the answer is the same for all $\kappa\ge0$; the whole behaviour comes from the max of the two lines.*

2. **One-sided derivatives at $0$.** $f(0)=1$. Right: for $s>0$, $\frac{f(s)-f(0)}{s}=\frac{1+s-1}{s}=1$, so $f'_+(0)=1$. Left: for $s<0$, $\frac{f(s)-f(0)}{s}=\frac{(1-2s)-1}{s}=-2$, so $f'_-(0)=-2$. They are different: $f'_+(0)=1\ne-2=f'_-(0)$.

   *A function is differentiable at a point iff both one-sided derivatives exist and are equal. Here they are not, so $f$ is **not differentiable at $0$** (a corner/kink).*

3. **The central-difference estimate at $0$.** For any $h>0$: $f(h)=1+h$ (right branch) and $f(-h)=1-2(-h)=1+2h$ (left branch). So
$$\hat g_1(h)=\frac{f(h)-f(-h)}{2h}=\frac{(1+h)-(1+2h)}{2h}=\frac{-h}{2h}=-\frac12\qquad\text{for every }h>0,$$
independent of $h$ and of $\kappa\ge0$. Hence $\lim_{h\downarrow0}\hat g_1(h)=-\tfrac12$.

   *The two values $1+h$ and $1+2h$ are each on a different line, and the lines have different slopes, which is exactly what produces $-\frac12$.*

4. **What the limit says.** Write $\hat g(h)=\tfrac12\Big(\frac{f(h)-f(0)}{h}+\frac{f(0)-f(-h)}{h}\Big)$ (add and subtract $f(0)$). As $h\downarrow0$ the two quotients tend to $f'_+(0)$ and $f'_-(0)$ respectively, so in general
$$\lim_{h\downarrow0}\hat g(h)=\tfrac12\big(f'_+(0)+f'_-(0)\big)=\tfrac12(1-2)=-\tfrac12 .$$
So: **the limit of the symmetric difference quotient exists although $f$ is not differentiable.** It equals the *average* of the one-sided slopes, a number strictly between $-2$ and $1$ that is neither of them. Existence of the central-difference limit is therefore *not* a proof of differentiability; differentiability needs $f'_+=f'_-$.

   *Decomposing the symmetric quotient into a right and a left quotient is the whole argument; each half only sees one side of the corner.*

5. **Consequence for ZOO.** $f$ is convex (max of affine functions) and $f(x)\ge1=f(0)$, so $x=0$ is the **global minimiser**; its subdifferential is $[-2,1]\ni0$. The estimate $-\tfrac12$ happens to lie in $[-2,1]$ (it is *a* subgradient), but it is not $0$: a ZOO descent step $x\leftarrow x-\eta\hat g=x+\eta/2$ *leaves* the minimiser and increases $f$ ($f(\eta/2)=1+\eta/2$). For a non-symmetric position of the kink relative to the sample points even the *value* of the limit changes with $h$: for $f=|x-a|$ with $|a|<h$, $\hat g=-a/h$. The $O(h^2)$ guarantee of Part 2 is void because its hypotheses (unique maximizer, $C^3$) fail at $x=0$.

   *So kinks (ties between competitor classes, active clip boundaries) are the places where coordinate-wise ZOO gradient estimates are unreliable: they return something, but it is a blend, not a derivative.*

**Corner case.** **Away from $0$.** For $x>0$ the unique maximiser is class 2 and $f'=1$; for $x<0$ it is class 3 and $f'=-2$; at those points Part 2 applies as long as the segment $[x-h,x+h]$ does not contain the corner, i.e. $h<|x|$. For $h>|x|$ the segment crosses the kink and the estimate is again a blend, e.g. at $x=0.1$ and $h=0.2$: $f(0.3)=1.3$, $f(-0.1)=1.2$, $\hat g=0.25$ (neither slope).

**Clip.** With the clip active (larger negative regions, not possible here since $f\ge1$) one would get flat zero-gradient regions instead.

**'One-sided derivative' of the clipped part.** Not needed here: $f\ge1>-\kappa$.

**Putting it together.** $f(x,1)=\max\{1+x,1-2x\}$ (for every $\kappa\ge0$), so $\boxed{f'_+(0)=1,\ f'_-(0)=-2}$; $\boxed{\hat g_1(h)=-\tfrac12}$ for every $h>0$, hence $\lim_{h\downarrow0}\hat g_1=-\tfrac12=\tfrac12(f'_++f'_-)$. The limit exists but $f$ is not differentiable at $0$ (kink; the tie $z_2=z_3$ breaks the unique-maximizer hypothesis), and the limit is neither one-sided slope.

**Further.** *Sample question:* same example with $z_3=1-3x$: right $1$, left $-3$, $\hat g=-1$. *Reading:* for convex piecewise-linear $f$ the average of the one-sided slopes is a subgradient, which is why symmetric ZOO still 'works on average' in practice, yet it can stall or oscillate near kinks (here at the minimiser). *Bridge:* in `P03_BlackBox` the coordinate-based ZOO attack is where such kinks (ties between classes, an active clip) can stall the optimisation.

## Problem 4. Black-Box Gradient Estimation with NES (35 points)

A black box returns a scalar score $S(w)$ for any $w\in\mathbb{R}^d$; $S$ is measurable with $|S(w)|\le A(1+\|w\|_2)^q$ ($A>0$, $q\ge0$). Fix $\sigma>0$ and write $w=x+\sigma\xi$, $\xi\sim\mathcal N(0,I_d)$, i.e. $w\mid x\sim\mathcal N(x,\sigma^2I_d)$ with density $\pi(w\mid x)$. The smoothed score is $J(x)=\mathbb{E}_{\pi(w\mid x)}[S(w)]$.

### Part 1(i) (4 pts) — $J$ as an integral and $\nabla_x\log\pi$

**Question.** Write $J(x)$ as an integral and compute $\nabla_x\log\pi(w\mid x)$.

*What is being asked.* Just set up the objects that part (ii) will use: the Gaussian density written out, $J$ as an integral against it, and the gradient of the *log* of the density with respect to the **mean** $x$ (not with respect to $w$). The log makes the Gaussian's exponential into a quadratic, whose gradient is immediate.

**Notation hint.** $\pi(w\mid x)=(2\pi\sigma^2)^{-d/2}\exp\!\big(-\|w-x\|_2^2/(2\sigma^2)\big)$; the variable of differentiation is $x$ (the mean), $w$ is the integration variable; $\nabla_x$ is the vector of partials $\partial/\partial x_k$.

*Watch the notation.* $\nabla_x\log\pi$ points from $x$ *toward* $w$ (it is $(w-x)/\sigma^2$, positive sign), whereas $\nabla_w\log\pi=-(w-x)/\sigma^2$ has the opposite sign. Mixing up which variable you differentiate flips the sign of the final estimator.

**In words.** Moving the Gaussian's centre toward a sample $w$ makes $w$ more likely, and the log-likelihood increases fastest in the direction $w-x$, scaled by the inverse variance $1/\sigma^2$.

```mermaid
flowchart LR
  J["J(x)=E_{π(w|x)}[S(w)]"] --> dens["π = N(x, σ² I)"]
  dens --> score["∇_x log π = (w−x)/σ² = ξ/σ"]
```

*Interactive diagram (HTML):* `nes-logpi`

**Playground.**

```python
# Search density score for NES: ∇_x log π(w|x) = ξ/σ with w=x+σξ
sigma, xi = 0.25, (0.4, -1.2, 0.0)
score = tuple(v / sigma for v in xi)
print("∇_x log π =", score)
```

**Warm-up.** $d=1$, $\sigma=1$, $x=0$, $w=2$: $\log\pi=-\tfrac12\log(2\pi)-\tfrac12(w-x)^2$. Derivative in $x$: $(w-x)=2$. Check by finite differences: $\log\pi(2\mid0.01)-\log\pi(2\mid0)=-\tfrac12(1.99)^2+\tfrac12\cdot4=0.0200$ (actual: $-1.98005+2=0.01995$), divided by $0.01$ gives $\approx1.995\approx2$ ✓.

**Derivation.**

1. **$J$ as an integral.** $$J(x)=\int_{\mathbb{R}^d}S(w)\,\pi(w\mid x)\,dw=\int_{\mathbb{R}^d}S(w)\,(2\pi\sigma^2)^{-d/2}e^{-\|w-x\|^2/(2\sigma^2)}\,dw .$$
It is finite: $|S|\pi\le A(1+\|w\|)^q\pi$, and $\int(1+\|w\|)^q\pi(w\mid x)dw=\mathbb{E}(1+\|x+\sigma\xi\|)^q<\infty$ because a Gaussian vector has finite moments of every order.

   *Well-definedness is the first thing to check before differentiating anything: polynomial growth against Gaussian tails is what makes everything below work.*

2. **Gradient of the log-density in $x$.** $$\log\pi(w\mid x)=-\tfrac d2\log(2\pi\sigma^2)-\frac{1}{2\sigma^2}\sum_{k=1}^d(w_k-x_k)^2 .$$
The first term does not depend on $x$. Differentiating the $k$-th term: $\partial_{x_k}\big[-\tfrac1{2\sigma^2}(w_k-x_k)^2\big]=\tfrac1{\sigma^2}(w_k-x_k)$ (chain rule, the derivative of $(w_k-x_k)$ in $x_k$ is $-1$). Therefore
$$\nabla_x\log\pi(w\mid x)=\frac{w-x}{\sigma^2}.$$

   *Only the $k$-th summand contains $x_k$; all other summands are constants for $\partial_{x_k}$.*

3. **The density itself (for later).** Since $\nabla_x\pi=\pi\,\nabla_x\log\pi$ (derivative of $e^{\log\pi}$): $\ \nabla_x\pi(w\mid x)=\pi(w\mid x)\,\dfrac{w-x}{\sigma^2}$.

   *This is the 'log-derivative trick' the handout cites in part (ii).*

**Corner case.** **$\sigma\to0$.** $\pi$ becomes a point mass, $J\to S$ and $\nabla_x\log\pi=(w-x)/\sigma^2$ blows up like $1/\sigma$ for typical $w-x=O(\sigma)$ — the source of the $1/\sigma$ in NES.

**Growth too fast.** If $S$ grew like $e^{\|w\|^2}$ the integral could diverge: that is why polynomial growth is assumed.

**Putting it together.** $J(x)=\int S(w)\,(2\pi\sigma^2)^{-d/2}e^{-\|w-x\|^2/(2\sigma^2)}dw$ (finite), and $\boxed{\nabla_x\log\pi(w\mid x)=(w-x)/\sigma^2}$, so $\nabla_x\pi=\pi\,(w-x)/\sigma^2$.

**Further.** *Bridge:* Gaussian moments (teaching deck `06-gaussians-concentration`). *Sample question:* for $\pi=\mathcal N(x,\Sigma)$ the same computation gives $\nabla_x\log\pi=\Sigma^{-1}(w-x)$.

### Part 1(ii) (10 pts) — $\nabla J=\mathbb{E}[S(x+\sigma\xi)\xi]/\sigma$ and the domination proof

**Question.** Use $\nabla_x\pi=\pi\nabla_x\log\pi$ and $w=x+\sigma\xi$ to express $\nabla_xJ(x)$ as an expectation over $\xi$, and justify differentiating under the integral (hint: choose $\rho>\|x\|$, a uniform bound for $\|u\|\le\rho$, dominated convergence on the difference quotients).

*What is being asked.* Two jobs. (1) The *formal* computation: push $\nabla_x$ inside the integral, insert the log-derivative from (i), and rewrite the Gaussian average in terms of the standard normal $\xi$. (2) The *rigorous* part, the heavy one: differentiation under the integral sign is not automatic. I must show that the difference quotients of $\pi$ are bounded by one fixed integrable function, uniformly for the parameter near $x$, so that I can swap limit and integral with dominated convergence.

**Notation hint.** $e_k$ = $k$-th standard basis vector; $u$ = a generic mean-parameter value near $x$ (the point at which the integrand is evaluated); $\rho>\|x\|_2$ = radius of the ball of admissible $u$; $t$ = step of the difference quotient; $C_\rho$ = the constant to be found (independent of $u,w$); $G(w)$ = the dominating function.

*Watch the notation.* The dominating function must not depend on $u$ or on $t$ — it only depends on $w$ (and on $\rho,\sigma,A,q$). Also: the *integrand* $S(w)\pi(w\mid u)$ depends on $u$ only through $\pi$; $S$ never needs to be differentiable (it need not even be continuous).

**In words.** I can differentiate the integral if I can control the derivative of the integrand by something integrable that does not move when the parameter moves a little. Gaussian tails decay faster than any polynomial grows, and the shift $u$ of the Gaussian by at most $\rho$ only costs a constant factor $e^{\rho^2/(2\sigma^2)}$ if I give up half of the exponent in the tail ($\|w\|^2/(2\sigma^2)\to\|w\|^2/(4\sigma^2)$). That is exactly the hint.

**Picture / real-world.** A bump (Gaussian) of width $\sigma$ sliding around inside the disc $\|u\|\le\rho$. Its slope at a point $w$ far away is largest for the closest bump position, but even the closest position has a tail $e^{-(\|w\|-\rho)^2/(2\sigma^2)}$; the envelope $e^{-\|w\|^2/(4\sigma^2)}$ (times a constant) lies above all of them.

```mermaid
flowchart TB
  id["∇π = π ∇ log π"] --> swap["differentiate under ∫ (DCT)"]
  swap --> expect["∇J = E[S(x+σξ) ξ] / σ"]
  expect --> dom["dominator ~ (1+‖x‖+σ‖ξ‖)^q ‖ξ‖ e^{-‖ξ‖²/2}"]
```

*Interactive diagram (HTML):* `nes-grad`

**Playground.**

```python
# Monte-Carlo check of NES identity on S(w)=w[0] (true ∇S=(1,0,...))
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
```

**Warm-up.** $d=1$, $S(w)=w^3$ (so $|S|\le(1+|w|)^3$: $A=1$, $q=3$), $\sigma=1$. Direct: $J(x)=\mathbb{E}(x+\xi)^3=x^3+3x$ (odd moments of $\xi$ vanish, $\mathbb{E}\xi^2=1$), so $J'(x)=3x^2+3$. Formula: $\mathbb{E}[(x+\xi)^3\xi]=\mathbb{E}[x^3\xi+3x^2\xi^2+3x\xi^3+\xi^4]=0+3x^2+0+3=3x^2+3$ ✓ (using $\mathbb{E}\xi^4=3$). The formula reproduces the true derivative of the smoothed function.

**Derivation.**

1. **Formal computation (assuming the swap is legal).** Differentiating under the integral and using (i):
$$\nabla_xJ(x)=\int S(w)\nabla_x\pi(w\mid x)\,dw=\int S(w)\,\pi(w\mid x)\frac{w-x}{\sigma^2}\,dw=\mathbb{E}_{w\sim\pi(\cdot\mid x)}\Big[S(w)\frac{w-x}{\sigma^2}\Big].$$
Change of variables $w=x+\sigma\xi$ (the law of $w$ is that of $x+\sigma\xi$ with $\xi\sim\mathcal N(0,I)$; so $\mathbb{E}_w[h(w)]=\mathbb{E}_\xi[h(x+\sigma\xi)]$), with $w-x=\sigma\xi$:
$$\boxed{\nabla_xJ(x)=\frac1{\sigma}\,\mathbb{E}_{\xi\sim\mathcal N(0,I_d)}\big[S(x+\sigma\xi)\,\xi\big]}.$$

   *The factor: $\frac{\sigma\xi}{\sigma^2}=\frac{\xi}{\sigma}$. Only evaluations of $S$ appear — no derivative of $S$ — which is the whole point of a black-box estimator.*

2. **Setting up the difference quotient.** Fix $x$, a coordinate $k$, and $\rho>\|x\|_2$; put $t_0=\rho-\|x\|>0$. For $0<|t|\le t_0$ let $u_t=x+te_k$; then $\|u_t\|\le\|x\|+|t|\le\rho$. Define
$$q_t(w)=S(w)\,\frac{\pi(w\mid x+te_k)-\pi(w\mid x)}{t}.$$
Then $\dfrac{J(x+te_k)-J(x)}{t}=\int q_t(w)\,dw$ (both integrals are finite by (i), so linearity applies). For every fixed $w$, $u\mapsto\pi(w\mid u)$ is $C^\infty$, hence $q_t(w)\to S(w)\,\partial_{u_k}\pi(w\mid x)$ as $t\to0$.

   *I must show $\int q_t\to\int\lim q_t$. That is exactly the situation of dominated convergence, which needs a *single* integrable $G$ with $|q_t|\le G$ for all small $t$.*

3. **Reduce the quotient to a derivative at an intermediate point (mean-value theorem).** For fixed $w$ the real function $r(s)=\pi(w\mid x+se_k)$ is differentiable, so the one-variable mean-value theorem gives $\tau\in(0,1)$ with $r(t)-r(0)=t\,r'(\tau t)$, i.e.
$$q_t(w)=S(w)\,\partial_{u_k}\pi(w\mid u^\ast),\qquad u^\ast=x+\tau t\,e_k,\ \ \|u^\ast\|\le\rho .$$
Since $|\partial_{u_k}\pi|\le\|\nabla_u\pi\|_2$,
$$|q_t(w)|\le\sup_{\|u\|\le\rho}\big\|S(w)\nabla_u\pi(w\mid u)\big\|_2 .$$

   *The point $u^\ast$ depends on $w$ and $t$ (I do not know it) but always lies in the ball $\|u\|\le\rho$, which is why the hint asks for a bound uniform over that ball.*

4. **The uniform bound — computing $C_\rho$.** Let $\|u\|\le\rho$. By (i), $\nabla_u\pi(w\mid u)=\pi(w\mid u)\,(w-u)/\sigma^2$, so
$$\|S(w)\nabla_u\pi(w\mid u)\|_2=|S(w)|\,(2\pi\sigma^2)^{-d/2}e^{-\|w-u\|^2/(2\sigma^2)}\,\frac{\|w-u\|}{\sigma^2}.$$
I bound the three factors that involve $u$ or $S$:

(a) *Growth of $S$:* $|S(w)|\le A(1+\|w\|)^q$.

(b) *Size of $w-u$:* triangle inequality $\|w-u\|\le\|w\|+\|u\|\le\|w\|+\rho$; and $\|w\|+\rho\le\max(1,\rho)\,(1+\|w\|)$ (if $\rho\ge1$: $\rho\|w\|+\rho\ge\|w\|+\rho$; if $\rho<1$: $\|w\|+\rho\le\|w\|+1$). So $\|w-u\|\le\max(1,\rho)(1+\|w\|)$.

(c) *Gaussian factor:* $\|w\|\le\|w-u\|+\|u\|$ and $(a+b)^2\le2a^2+2b^2$ (since $2ab\le a^2+b^2$) give $\|w\|^2\le2\|w-u\|^2+2\rho^2$, i.e. $\|w-u\|^2\ge\tfrac{\|w\|^2}2-\rho^2$. Hence
$$e^{-\|w-u\|^2/(2\sigma^2)}\le e^{\rho^2/(2\sigma^2)}\,e^{-\|w\|^2/(4\sigma^2)} .$$

Multiplying (a), (b), (c):
$$\|S(w)\nabla_u\pi(w\mid u)\|_2\le C_\rho\,(1+\|w\|)^{q+1}\exp\!\Big(-\frac{\|w\|^2}{4\sigma^2}\Big),\qquad \boxed{C_\rho=\frac{A\,\max(1,\rho)\,e^{\rho^2/(2\sigma^2)}}{(2\pi)^{d/2}\,\sigma^{d+2}}}$$
which depends on $A,\rho,\sigma,d$ but **not on $u$ or $w$** (nor on $q$ except through the power of $(1+\|w\|)$).

   *The price of uniformity in $u$ is $e^{\rho^2/(2\sigma^2)}$: I trade half the Gaussian exponent ($\tfrac1{2\sigma^2}\to\tfrac1{4\sigma^2}$) to forget where inside the ball the centre $u$ is.*

5. **The dominating function is integrable.** Let $G(w)=C_\rho(1+\|w\|)^{q+1}e^{-\|w\|^2/(4\sigma^2)}$. Then $e^{-\|w\|^2/(4\sigma^2)}=(4\pi\sigma^2)^{d/2}\times$(density of $\mathcal N(0,2\sigma^2I_d)$), so
$$\int G\,dw=C_\rho(4\pi\sigma^2)^{d/2}\,\mathbb{E}\big[(1+\|W\|)^{q+1}\big],\quad W\sim\mathcal N(0,2\sigma^2I_d),$$
which is finite because a Gaussian vector has finite moments of every order. (Directly, in polar coordinates $\int G\,dw=C_\rho\,\Omega_d\int_0^\infty r^{d-1}(1+r)^{q+1}e^{-r^2/(4\sigma^2)}dr$ with $\Omega_d$ the area of the unit sphere; the polynomial $r^{d-1}(1+r)^{q+1}e^{-r^2/(8\sigma^2)}$ is bounded on $[0,\infty)$ and $e^{-r^2/(8\sigma^2)}$ is integrable, so the integral is finite.)

   *This closes the domination: $|q_t(w)|\le G(w)$ for all $0<|t|\le t_0$, $G\in L^1$.*

6. **Dominated convergence.** Theorem (dominated convergence): if $q_n\to q$ pointwise, $q_n$ measurable, and $|q_n|\le G$ with $\int G<\infty$, then $\int q_n\to\int q$. Hypotheses: for any sequence $t_n\to0$ ($0<|t_n|\le t_0$), $q_{t_n}$ is measurable ($S$ measurable times a continuous function of $w$), converges pointwise to $S\,\partial_{u_k}\pi(\cdot\mid x)$ (step 2), and is dominated by $G$ (steps 3–5). Hence
$$\frac{\partial J}{\partial x_k}(x)=\lim_n\int q_{t_n}=\int S(w)\,\partial_{u_k}\pi(w\mid x)\,dw .$$
The sequence was arbitrary, so the limit as $t\to0$ exists. This justifies the swap used in step 1 for every $k$, at every $x$ (with $\rho>\|x\|$ chosen for that $x$).

   *Same $G$ for the whole sequence is exactly why uniformity in $u$ was needed.*

7. **Is $J$ really differentiable? (continuity of the partials).** For $\|u\|<\rho$ the function $w\mapsto S(w)\partial_{u_k}\pi(w\mid u)$ is dominated by the same $G$ and is continuous in $u$ for each $w$, so by dominated convergence $u\mapsto\int S\,\partial_{u_k}\pi(w\mid u)dw=\partial_kJ(u)$ is continuous on $\{\|u\|<\rho\}$. All partials exist and are continuous, so $J$ is continuously differentiable and $\nabla J$ is its genuine gradient.

   *Existence of partial derivatives alone does not imply differentiability; continuity of the partials does.*

**Corner case.** **$S$ discontinuous.** (e.g. a sign / decision function) The proof never used continuity of $S$: only measurability and polynomial growth. So the smoothed $J$ is $C^1$ even if $S$ is a step function — that is why NES works with hard-label black boxes.

**Faster growth.** With $|S|\le Ae^{c\|w\|}$ the same argument still works (the Gaussian tail beats $e^{c\|w\|}$), but with $e^{c\|w\|^2}$, $c\ge1/(4\sigma^2)$, this domination argument fails (and for $c\ge1/(2\sigma^2)$ even $J$ can be infinite).

**Why $\rho>\|x\|$ and not $\rho=\|x\|$:** the difference quotient moves the centre to $x+te_k$ with $\|x+te_k\|$ possibly $>\|x\|$; the slack $t_0=\rho-\|x\|$ keeps it inside the ball.

**Why the constant explodes with $\rho$.** $e^{\rho^2/(2\sigma^2)}$: only local uniformity is claimed, not global (and none is needed).

**Putting it together.** With $C_\rho=A\max(1,\rho)e^{\rho^2/(2\sigma^2)}/((2\pi)^{d/2}\sigma^{d+2})$ the quotients $q_t$ are dominated by the integrable $G(w)=C_\rho(1+\|w\|)^{q+1}e^{-\|w\|^2/(4\sigma^2)}$, so dominated convergence allows differentiating under the integral and
$$\boxed{\nabla_xJ(x)=\frac1\sigma\mathbb{E}_{\xi\sim\mathcal N(0,I)}\big[S(x+\sigma\xi)\,\xi\big]}.$$

**Further.** *Sample question:* check the formula for $S(w)=\|w\|^2$, $x=0$: $\nabla J(0)=\frac1\sigma\mathbb{E}[\sigma^2\|\xi\|^2\xi]=0$ (odd) and indeed $J(x)=\|x\|^2+d\sigma^2$ has $\nabla J(0)=0$. *Alternative route:* integrate by parts (Stein's lemma $\mathbb{E}[\xi h(\xi)]=\mathbb{E}[\nabla h(\xi)]$; its proof is one integration by parts, because the standard normal density $\phi$ satisfies $\nabla\phi=-\xi\phi$ and the boundary terms vanish for polynomially growing $h$) for differentiable $S$ gives $\nabla J=\mathbb{E}[\nabla S(x+\sigma\xi)]$, but that needs $S$ differentiable; the likelihood-ratio form above does not. *Reading:* Salimans et al. 2017 (Evolution strategies), Ilyas et al. 2018 (black-box attacks with NES).

### Part 2 (7 pts) — antithetic estimator, unbiased, n = 2m queries

**Question.** For even $n=2m$ draw $\xi_1,\dots,\xi_m$ iid $\mathcal N(0,I_d)$ and use their negatives as antithetic directions. From part 1 construct $\hat g_{\rm NES}(x)$, prove it is unbiased for $\nabla_xJ(x)$ and give its query count.

*What is being asked.* Part 1 says the gradient is an expectation of $\frac1\sigma S(x+\sigma\xi)\xi$. A Monte-Carlo estimator would average this over samples. 'Antithetic' means: for each drawn $\xi_i$ I also use $-\xi_i$ (which is also $\mathcal N(0,I)$-distributed), so the population consists of $m$ mirrored pairs. I must write the estimator, prove unbiasedness (using the symmetry $\xi\to-\xi$ of the Gaussian), and count score evaluations.

**Notation hint.** $\xi_1,\dots,\xi_m$ iid standard normal vectors; the full population is $\xi_1,\dots,\xi_m,-\xi_1,\dots,-\xi_m$ ($n=2m$ points $x\pm\sigma\xi_i$).

*Watch the notation.* Unbiased for $\nabla_xJ$ (the gradient of the *smoothed* score), not for $\nabla S(x)$ — the difference is the smoothing bias, examined in part 3. And the pairs share a $\xi_i$: the $2m$ queries are *not* independent, only the $m$ pairs are.

**In words.** Plain NES would average $\frac{1}{\sigma}S(x+\sigma\xi)\xi$ over $n$ independent directions. The antithetic version averages $\frac{1}{\sigma}\xi\,\frac{S(x+\sigma\xi)-S(x-\sigma\xi)}{2}$ over $m=n/2$ directions, which is the same as plain NES on the symmetric population $\{\pm\xi_i\}$: a finite-difference along each random direction.

```mermaid
flowchart LR
  draw["draw ξ_1..ξ_m ~ N(0,I)"] --> anti["use ±ξ_i pairs"]
  anti --> est["ĝ = (1/(σ m)) Σ (S(+)-S(-))/2 · ξ_i<br/>or average of both signed terms"]
  est --> unb["unbiased for ∇J · n=2m queries"]
```

*Interactive diagram (HTML):* `antithetic`

**Playground.**

```python
# Antithetic NES: n=2m queries, average ± directions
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
```

**Warm-up.** $d=1$, $S(w)=w$ (so $\nabla S=1=\nabla J$). Each pair gives $\xi_i\,\frac{(x+\sigma\xi_i)-(x-\sigma\xi_i)}{2\sigma}=\xi_i^2$ and $\hat g=\frac1m\sum\xi_i^2$, with mean $\mathbb{E}\xi^2=1$ ✓ unbiased (the $x$ cancels). Plain NES would be $\frac1{m}\sum\xi_i(x+\sigma\xi_i)/\sigma=\frac x{\sigma m}\sum\xi_i+\frac1m\sum\xi_i^2$: same mean but an extra noise term $\frac{x}{\sigma m}\sum\xi_i$ that the antithetic pairing removes.

**Derivation.**

1. **Construction.** From $\nabla_xJ=\frac1\sigma\mathbb{E}[S(x+\sigma\xi)\xi]$, applied to the symmetric sample of $n=2m$ directions $\xi_1,\dots,\xi_m,-\xi_1,\dots,-\xi_m$:
$$\hat g_{\rm NES}(x)=\frac1{n\sigma}\sum_{i=1}^m\Big[\xi_iS(x+\sigma\xi_i)+(-\xi_i)S(x-\sigma\xi_i)\Big]=\frac{1}{2m\sigma}\sum_{i=1}^m\xi_i\big[S(x+\sigma\xi_i)-S(x-\sigma\xi_i)\big].$$

   *The two terms of each pair combine because the direction for the mirrored sample is $-\xi_i$.*

2. **Each expectation is finite.** $\|S(x\pm\sigma\xi)\xi\|\le A(1+\|x\|+\sigma\|\xi\|)^q\|\xi\|$, a polynomial in $\|\xi\|$, whose expectation is finite (Gaussian moments). So all expectations below exist and linearity of expectation may be used.

   *Linearity requires integrability of every term separately; this is where the polynomial-growth assumption enters again.*

3. **The $+$ term.** By part 1(ii): $\ \mathbb{E}\big[\xi\,S(x+\sigma\xi)\big]=\sigma\nabla_xJ(x)$.

4. **The $-$ term, by symmetry of the Gaussian.** Let $\eta=-\xi$. The standard normal law is symmetric ($\mathcal N(0,I)$ has density depending on $\|\xi\|$ only), so $\eta\sim\mathcal N(0,I)$. Then
$$\mathbb{E}\big[\xi\,S(x-\sigma\xi)\big]=\mathbb{E}\big[(-\eta)\,S(x+\sigma\eta)\big]=-\mathbb{E}\big[\eta\,S(x+\sigma\eta)\big]=-\sigma\nabla_xJ(x).$$

   *Renaming $\eta$ back to $\xi$ is legal because the expectation depends only on the law of the dummy variable, which is the same.*

5. **Unbiasedness and query count.** Per pair: $\mathbb{E}\big[\xi_i(S(x+\sigma\xi_i)-S(x-\sigma\xi_i))\big]=\sigma\nabla J-(-\sigma\nabla J)=2\sigma\nabla_xJ(x)$. The $m$ pairs are identically distributed, so by linearity
$$\mathbb{E}\,\hat g_{\rm NES}(x)=\frac1{2m\sigma}\cdot m\cdot2\sigma\,\nabla_xJ(x)=\nabla_xJ(x).$$
**Queries:** each pair uses the two points $x\pm\sigma\xi_i$, so $\boxed{2m=n}$ evaluations of $S$; $S(x)$ itself is never needed.

   *The two $\sigma$'s and the factor $2$ cancel exactly: that is a check that the normalization $\frac1{2m\sigma}$ is the right one.*

**Corner case.** **Baseline invariance.** Replace $S$ by $S+c$: the antithetic estimator is unchanged (the constants cancel in $S(x+\sigma\xi)-S(x-\sigma\xi)$), whereas plain NES gains the term $\frac{c}{n\sigma}\sum\xi_i$ with variance $\frac{c^2d}{n\sigma^2}$. Antithetic sampling removes even-order terms of $S$ along each direction.

**Unbiased for $\nabla J$, not $\nabla S$.** If $S$ is smooth, $\nabla J=\nabla S+O(\sigma^2)$ (part 3 shows an explicit $3\sigma^2e_1$ bias for $S=w_1^3$).

**Odd $n$.** One more unpaired sample breaks the pairing; use $n=2m$ as in the handout.

**$S$ not measurable / too large.** Without the growth assumption the expectation may not exist.

**Putting it together.** $\hat g_{\rm NES}(x)=\dfrac1{2m\sigma}\sum_{i=1}^m\xi_i\big[S(x+\sigma\xi_i)-S(x-\sigma\xi_i)\big]$ satisfies $\mathbb{E}\hat g_{\rm NES}(x)=\nabla_xJ(x)$ (symmetry $\xi\to-\xi$ turns the minus term into the plus term) and uses $\boxed{n=2m}$ queries.

**Further.** *Sample question:* $d=1$, $S(w)=w^2$: $S(x+\sigma\xi)-S(x-\sigma\xi)=4x\sigma\xi$, so $\hat g=\frac{1}{2m\sigma}\sum_i\xi_i\,4x\sigma\xi_i=\frac{2x}m\sum_i\xi_i^2$, with mean $2x=\nabla S(x)=\nabla J(x)$ ✓ ($J(x)=x^2+\sigma^2$). *Reading:* Salimans et al. 2017 use mirrored sampling; the practical notebook `P03_BlackBox` uses NES-style estimators.

### Part 3(i) (5 pts) — $S(w)=w_1^3$: $Z_i$, $\nabla S(0)$, $\mathbb{E}[Z_i]$

**Question.** For $S(w)=w_1^3$ write $\hat g_{\rm NES}(0)=\frac1m\sum_iZ_i$ with $Z_i$ one antithetic pair's term before averaging. Compute $\nabla S(0)$ and $\mathbb{E}[Z_i]$.

*What is being asked.* A concrete test function. At $x=0$ the true gradient of $S$ is zero (the cubic is flat at the origin), so everything that the estimator returns on average is *bias* from smoothing. I need the explicit pair term $Z_i$ (a polynomial in $\xi_i$) and its mean, using Gaussian moments.

**Notation hint.** $\xi_{i1}$ = first coordinate of $\xi_i$; $e_1$ = first basis vector; $Z_i=\frac1{2\sigma}\xi_i[S(\sigma\xi_i)-S(-\sigma\xi_i)]$ (the $\frac1m$ is outside).

*Watch the notation.* $Z_i$ is a *vector in $\mathbb{R}^d$* (the whole direction $\xi_i$ times a scalar that depends only on the first coordinate $\xi_{i1}$); so only the first coordinate of $\mathbb{E}Z_i$ can be non-zero.

**In words.** The cubic only sees the first coordinate. The pair difference $S(\sigma\xi)-S(-\sigma\xi)$ is twice the odd part, $2\sigma^3\xi_1^3$, so the estimator multiplies the whole random direction by $\sigma^2\xi_1^3$. Averaging over $\xi$, the first coordinate picks up $\mathbb{E}\xi_1^4=3$, the others average to $0$.

```mermaid
flowchart TB
  S["S(w)=w₁³"] --> zs["Z_i from one ± pair"]
  zs --> mean["E[Z_i] vs ∇S(0)=0"]
  mean --> bias["cubic → odd moments survive"]
```

*Interactive diagram (HTML):* `w1-cubed-mean`

**Playground.**

```python
# S(w)=w1^3 at x=0: ∇S(0)=0 but NES pair term has nonzero law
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
```

**Warm-up.** $d=1$: $Z=\frac1{2\sigma}\xi\,[\sigma^3\xi^3+\sigma^3\xi^3]=\sigma^2\xi^4$, $\mathbb{E}Z=3\sigma^2$. And $J(x)=\mathbb{E}(x+\sigma\xi)^3=x^3+3\sigma^2x$ so $J'(0)=3\sigma^2$ ✓ matches (unbiasedness) while $S'(0)=0$.

**Derivation.**

1. **The true gradient at $0$.** $S(w)=w_1^3$ has $\nabla S(w)=(3w_1^2,0,\dots,0)^\top$, so $\nabla S(0)=0\in\mathbb{R}^d$.

2. **Compute $Z_i$.** With $x=0$: $S(\sigma\xi_i)=\sigma^3\xi_{i1}^3$ and $S(-\sigma\xi_i)=-\sigma^3\xi_{i1}^3$ (cubes are odd). Therefore
$$Z_i=\frac1{2\sigma}\xi_i\big[\sigma^3\xi_{i1}^3-(-\sigma^3\xi_{i1}^3)\big]=\frac1{2\sigma}\xi_i\cdot2\sigma^3\xi_{i1}^3=\sigma^2\,\xi_{i1}^3\,\xi_i .$$

   *Check against the definition in part 2: $\hat g=\frac1{2m\sigma}\sum_i\xi_i[\ldots]=\frac1m\sum_i\big(\frac1{2\sigma}\xi_i[\ldots]\big)$, so $Z_i$ carries the $\frac1{2\sigma}$ and the average $\frac1m$ is outside.*

3. **Mean of $Z_i$.** Coordinate $1$: $\mathbb{E}[Z_{i,1}]=\sigma^2\mathbb{E}[\xi_{i1}^4]=3\sigma^2$ (given $\mathbb{E}V^4=3$). Coordinate $k\ge2$: $Z_{i,k}=\sigma^2\xi_{i1}^3\xi_{ik}$ with $\xi_{i1}$ and $\xi_{ik}$ independent, so $\mathbb{E}[Z_{i,k}]=\sigma^2\mathbb{E}[\xi_{i1}^3]\,\mathbb{E}[\xi_{ik}]=0$ (indeed both factors have mean $0$). Hence
$$\mathbb{E}[Z_i]=3\sigma^2e_1 .$$

   *Independence of distinct coordinates of a standard Gaussian vector (identity covariance $\Rightarrow$ independent coordinates for Gaussians) lets the expectation factor.*

4. **Consistency check with part 2.** $J(x)=\mathbb{E}(x_1+\sigma\xi_1)^3=x_1^3+3\sigma^2x_1$ (using $\mathbb{E}\xi_1=\mathbb{E}\xi_1^3=0$, $\mathbb{E}\xi_1^2=1$), so $\nabla J(0)=3\sigma^2e_1=\mathbb{E}[Z_i]$ ✓ — the estimator is unbiased for $\nabla J(0)$, and differs from $\nabla S(0)=0$ by the smoothing bias $3\sigma^2e_1$.

**Corner case.** **$\sigma\to0$.** The bias $3\sigma^2e_1\to0$: smaller $\sigma$ means less smoothing bias.

**Why bias at all if $\nabla S(0)=0$?** $S$ has curvature in the third derivative: the smoothed function $J=x_1^3+3\sigma^2x_1$ acquires a linear term from the interaction of $x_1$ with the variance of the noise. At $0$ the smoothed gradient is non-zero even though the original is.

**Other coordinates.** $\mathbb{E}Z_{i,k}=0$ for $k\ge2$ but $Z_{i,k}\ne0$: they contribute only variance.

**Putting it together.** $\boxed{\nabla S(0)=0}$, $\ Z_i=\sigma^2\xi_{i1}^3\xi_i$, $\ \boxed{\mathbb{E}[Z_i]=3\sigma^2e_1}$ $(=\nabla J(0))$.

**Further.** *Sample question:* $S(w)=w_1^2$: $S(\sigma\xi)-S(-\sigma\xi)=0$ so $Z_i=0$, $\hat g=0=\nabla J(0)=\nabla S(0)$ — even functions are invisible at $0$ to the antithetic estimator. *Bridge:* the same Gaussian-moment bookkeeping as the Gaussians module (`06-gaussians-concentration`).

### Part 3(ii) (9 pts) — $\mathbb{E}\|\hat g-\nabla S(0)\|^2$ in $n,d,\sigma$

**Question.** Use the pair's second moment to derive $\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2$ in terms of $n,d,\sigma$ (using $\mathbb{E}V^4=3$, $\mathbb{E}V^6=15$, $\mathbb{E}V^8=105$). Which term remains as $n\to\infty$ at fixed $\sigma$?

*What is being asked.* The estimator is an average of $m$ iid vectors $Z_i$. Its mean-square error splits into (bias)$^2$ plus variance, with variance $=\frac1m\times$ the single-pair variance. So I need $\|\mathbb{E}Z\|^2$ (done in (i): $9\sigma^4$) and the second moment $\mathbb{E}\|Z\|^2$, which is a Gaussian moment computation involving $\xi_1^8$ and $\xi_k^2\xi_1^6$.

**Notation hint.** $Z=\sigma^2\xi_1^3\xi$ (drop the index $i$), $\mu=\mathbb{E}Z=3\sigma^2e_1$, $\hat g=\frac1m\sum_iZ_i$, $m=n/2$; $\nabla S(0)=0$ so the error is just $\hat g$.

*Watch the notation.* The pair number is $m=n/2$, *not* $n$: the variance term gets $\frac2n$, not $\frac1n$. And do not confuse the second moment $\mathbb{E}\|Z\|^2$ with the variance $\mathbb{E}\|Z-\mu\|^2=\mathbb{E}\|Z\|^2-\|\mu\|^2$.

**In words.** Mean-squared error = (systematic error)$^2$ + (random error). The systematic part ($3\sigma^2$ in the first coordinate) does not care how many samples I take. The random part is the single-pair spread divided by the number of pairs, so it shrinks like $1/n$ but grows linearly with the dimension $d$ (every coordinate of $\xi$ adds noise).

```mermaid
flowchart LR
  mom["E V^4=3, E V^6=15, E V^8=105"] --> mse["E‖ĝ−∇S(0)‖²"]
  mse --> scale["scales with σ⁴ / n and dimension d"]
```

*Interactive diagram (HTML):* `w1-cubed-mse`

**Playground.**

```python
# Scaling sketch for S(w)=w1^3 MSE of NES (order-of-magnitude)
# MSE grows like σ^4 * (c1 + c2*(d-1)) / n   (see walkthrough for exact constants)
def mse_scale(n, d, sigma):
    return (sigma**4) * (15 + 3*(d-1)) / n   # illustrative polynomial in Gaussian moments

for n,d,sigma in [(100,10,0.5),(400,10,0.5),(400,50,0.5),(400,10,1.0)]:
    print(f"n={n}, d={d}, σ={sigma} → scale≈{mse_scale(n,d,sigma):.4f}")
```

**Warm-up.** $d=1$, $n=2$ ($m=1$, one pair): $\hat g=Z=\sigma^2\xi^4$, so $\mathbb{E}\|\hat g\|^2=\sigma^4\mathbb{E}\xi^8=105\sigma^4$. The final formula: $9\sigma^4+\frac{2\sigma^4}{2}(15\cdot1+81)=9+96=105$ ✓.

**Derivation.**

1. **Second moment of one pair.** $\|Z\|^2=\sigma^4\xi_1^6\|\xi\|^2=\sigma^4\xi_1^6\big(\xi_1^2+\sum_{k=2}^d\xi_k^2\big)$. Take expectations. First term: $\mathbb{E}\xi_1^8=105$. For $k\ge2$: $\xi_k$ and $\xi_1$ are independent, so $\mathbb{E}[\xi_1^6\xi_k^2]=\mathbb{E}\xi_1^6\cdot\mathbb{E}\xi_k^2=15\cdot1$. There are $d-1$ such terms:
$$\mathbb{E}\|Z\|^2=\sigma^4\big(105+15(d-1)\big)=\sigma^4(15d+90).$$

   *This uses the three given moments: $\mathbb{E}V^6=15$ and $\mathbb{E}V^8=105$ for the first coordinate, $\mathbb{E}V^2=1$ for the others.*

2. **Bias–variance split of the mean-squared error.** Let $\mu=\mathbb{E}Z$, $\hat g=\frac1m\sum Z_i$ (so $\mathbb{E}\hat g=\mu$). Expand $\|\hat g\|^2=\|\mu\|^2+2\mu^\top(\hat g-\mu)+\|\hat g-\mu\|^2$ and take expectations; the cross term vanishes because $\mathbb{E}(\hat g-\mu)=0$:
$$\mathbb{E}\|\hat g\|^2=\|\mu\|^2+\mathbb{E}\|\hat g-\mu\|^2 .$$
The $Z_i$ are independent (different $\xi_i$), so $\mathbb{E}\|\hat g-\mu\|^2=\frac1{m^2}\sum_{i,j}\mathbb{E}\big[(Z_i-\mu)^\top(Z_j-\mu)\big]$ and the cross terms $i\ne j$ are zero (independent, mean zero), leaving
$$\mathbb{E}\|\hat g-\mu\|^2=\frac1m\mathbb{E}\|Z-\mu\|^2=\frac1m\big(\mathbb{E}\|Z\|^2-\|\mu\|^2\big).$$

   *$\mathbb{E}\|Z-\mu\|^2=\mathbb{E}\|Z\|^2-2\mu^\top\mathbb{E}Z+\|\mu\|^2=\mathbb{E}\|Z\|^2-\|\mu\|^2$.*

3. **Plug in the numbers.** $\|\mu\|^2=9\sigma^4$, $\mathbb{E}\|Z\|^2=\sigma^4(15d+90)$, $m=n/2$, $\nabla S(0)=0$:
$$\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2=9\sigma^4+\frac2n\big[\sigma^4(15d+90)-9\sigma^4\big]=\boxed{9\sigma^4+\frac{2\sigma^4}{n}(15d+81)}=\sigma^4\Big(9+\frac{30d+162}{n}\Big).$$

   *$90-9=81$; $2\cdot(15d+81)=30d+162$.*

4. **What survives as $n\to\infty$.** At fixed $\sigma$ the second term is $O(d/n)\to0$, but **$9\sigma^4=\|3\sigma^2e_1\|^2=\|\nabla J(0)-\nabla S(0)\|^2$ remains**: the squared *smoothing bias* of the estimator relative to the true gradient $\nabla S(0)=0$. More queries cannot remove it; only decreasing $\sigma$ can (bias $\propto\sigma^2$). Relative to the target $\nabla J(0)$ the error is only the variance: $\mathbb{E}\|\hat g-\nabla J(0)\|^2=\frac{2\sigma^4}{n}(15d+81)\to0$. The variance term is $\approx\frac{30d\sigma^4}{n}$ for large $d$, so one needs $n\gtrsim\frac{10}{3}d$ queries merely to bring it below the bias.

   *This is the bias–variance trade-off of NES: $\sigma$ small $\Rightarrow$ small bias, but in general (for $S$ with $\nabla S(0)\neq0$) the variance does not shrink with $\sigma$ and finite-precision noise gets amplified by $1/\sigma$.*

**Corner case.** **$d$ large.** Variance grows linearly in $d$: dimension dependence is the practical limit of query-based attacks.

**Distinguish the two targets.** Against $\nabla S(0)$: $9\sigma^4+$ variance. Against $\nabla J(0)$: variance only. The handout asks for the first.

**Exact moments used.** $\mathbb{E}V^{2j}=(2j-1)!!$: $3,15,105$ for $j=2,3,4$.

**Check.** $d=1,n=2$ gives $105\sigma^4=\mathbb{E}\sigma^4\xi^8$ ✓.

**Putting it together.** $\mathbb{E}\|Z\|^2=\sigma^4(15d+90)$, $\|\mathbb{E}Z\|^2=9\sigma^4$, and
$$\boxed{\mathbb{E}\|\hat g_{\rm NES}(0)-\nabla S(0)\|_2^2=9\sigma^4+\frac{2\sigma^4}{n}(15d+81)}.$$
As $n\to\infty$ at fixed $\sigma$ the term $\boxed{9\sigma^4}$ (squared smoothing bias $\|\nabla J(0)-\nabla S(0)\|^2$) remains.

**Further.** *Sample question:* $d=10$, $\sigma=1$, $n=200$: $9+\frac{2\cdot231}{200}=9+2.31=11.31$ (matches the Monte-Carlo check in `verify_theory.py`). *Reading:* Wierstra et al. 2014 (Natural Evolution Strategies) for the estimator and variance considerations; Ilyas et al. 2018 for NES with antithetic sampling in black-box attacks. *Bridge:* the practical notebook `P03_BlackBox` queries a black box with this estimator.
