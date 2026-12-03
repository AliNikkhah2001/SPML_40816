> **FIXED tree note (TA audit):** Live walkthrough left unchanged. This copy documents that every subpart still needs an explicit **Further** block (related lecture slide / optional deeper proof / sample HW echo). P1.4 concentration and P3.1 Hölder remain partially black-box in the live text — expand locally before calling the theory packaging complete.

# SPML 40816 — Homework 1 theoretical walkthrough

Student-style solutions for Problems 1–5. Each part walks through *what is being asked*, a warm-up, a slow derivation with justifications, a corner case, and a final wrap-up.

Handout: `SPML-HW1-Theoretical.pdf` · due 6 Azar.

## Problem 1. Lipschitz constants and weight initialization (25 points)

Let $W\in\mathbb{R}^{m\times n}$ and consider the linear map $f_W(x)=Wx$ with Euclidean norms on both spaces. Write the rows of $W$ as $w_1^\top,\ldots,w_m^\top$ and its columns as $c_1,\ldots,c_n$. The Lipschitz constant is
$$L(W)=\sup_{x\neq y}\frac{\|Wx-Wy\|_2}{\|x-y\|_2}.$$

### Part (1)

**Question.** Prove that $L(W)=\|W\|_2=\sigma_{\max}(W)$, the largest singular value of $W$.

*What is this asking?* We need to show three things are the same number: the Lipschitz stretch of the map $x\mapsto Wx$, the operator (spectral) norm of the matrix $W$, and its largest singular value. I am going to start from the two-point definition, rewrite it as a one-vector ratio, recognize that as $\|W\|_2$, and only then connect to singular values via $W^\top W$.

**Warm-up / simple case.** Take the $1\times 1$ matrix $W=(3)$. Then $f(x)=3x$, so $|f(x)-f(y)|=3|x-y|$ and the supremum of the ratio is exactly $3$. Also $\|W\|_2=3$ and the only singular value is $3$. Already $L(W)=\|W\|_2=\sigma_{\max}(W)$ in the simplest possible case — the general argument is the same idea in higher dimension.

**Slow derivation.**

1. **Rewrite the two-point ratio as a one-vector ratio.** Start from $$L(W)=\sup_{x\neq y}\frac{\|Wx-Wy\|_2}{\|x-y\|_2}.$$ Set $v=x-y$. Every nonzero $v\in\mathbb{R}^n$ arises this way (pick any $y$ and set $x=y+v$). Linearity gives $Wx-Wy=Wv$, so $$L(W)=\sup_{v\neq 0}\frac{\|Wv\|_2}{\|v\|_2}.$$

   *Why rewrite: the Lipschitz definition talks about pairs of points, but for a linear map the stretch depends only on the displacement. This is exactly the definition of the induced operator norm.*

2. **Recognize the operator / spectral norm.** By definition, $$\|W\|_2:=\sup_{v\neq 0}\frac{\|Wv\|_2}{\|v\|_2}=\sup_{\|v\|_2=1}\|Wv\|_2.$$ So the previous display says $L(W)=\|W\|_2$ with no extra work.

   *Why this is not circular: the spectral norm is defined as that supremum. The problem is asking us to notice that Lipschitz for a linear map is the same object people call $\|W\|_2$.*

3. **Upper bound and matching equality via the Gram matrix.** Form $W^\top W\in\mathbb{R}^{n\times n}$. It is symmetric and positive semidefinite, so it has an orthonormal eigenbasis $v_1,\ldots,v_n$ with eigenvalues $\sigma_1^2\ge\cdots\ge\sigma_r^2\ge 0$ (and zeros if needed). The numbers $\sigma_i\ge 0$ are the singular values of $W$; write $\sigma_{\max}(W)=\sigma_1$. For any unit vector $v=\sum_i \alpha_i v_i$ (so $\sum_i\alpha_i^2=1$),
$$\|Wv\|_2^2=v^\top W^\top W v=\sum_i\sigma_i^2\alpha_i^2\le\sigma_{\max}(W)^2\sum_i\alpha_i^2=\sigma_{\max}(W)^2.$$
Taking square roots, $\|Wv\|_2\le\sigma_{\max}(W)$ for every unit $v$, hence $$\|W\|_2=\sup_{\|v\|_2=1}\|Wv\|_2\le\sigma_{\max}(W).$$
For the matching lower bound, take the top right singular vector $v_1$ itself: $\|Wv_1\|_2^2=v_1^\top W^\top W v_1=\sigma_{\max}(W)^2$, so $\|Wv_1\|_2=\sigma_{\max}(W)$. Therefore the supremum is at least $\sigma_{\max}(W)$, and we get equality $$\|W\|_2=\sigma_{\max}(W).$$ Combined with steps 1--2, $L(W)=\|W\|_2=\sigma_{\max}(W)$.

   *Why both directions: the quadratic form only gives $\le$ for an arbitrary unit vector; to pin the operator norm exactly at $\sigma_{\max}$ you must also exhibit one vector (a top singular vector) that attains that stretch.*

**Corner case.** If $W=0$, then $L(W)=0=\|W\|_2=\sigma_{\max}(W)$. If $W$ has a nontrivial kernel, some singular values are zero, but $\sigma_{\max}$ can still be positive — Lipschitz cares only about the worst stretch, not about collapsing directions.

**Putting it together.** $L(W)=\|W\|_2=\sigma_{\max}(W)$.

### Part (2)

**Question.** Suppose $W=\sigma Q$ with $Q$ square orthogonal and $\sigma>0$. Show $L(W)=\sigma$. In particular orthogonal initialization gives $L(W)=1$. More generally show $L(W)=\sigma$ whenever $W^\top W=\sigma^2 I_n$.

*What is this asking?* Orthogonal matrices preserve Euclidean length, so they should have Lipschitz constant $1$. Scaling by $\sigma$ should scale that constant. The Gram condition $W^\top W=\sigma^2 I_n$ is the same statement without forcing $W$ to be square: every right singular value equals $\sigma$.

**Warm-up / simple case.** In $\mathbb{R}^2$, let $Q$ be rotation by $\theta$. Then $\|Qx\|_2=\|x\|_2$ for every $x$, so $L(Q)=1$. If $W=2Q$, every vector is stretched by exactly $2$, so $L(W)=2$. You can check $W^\top W=4I_2$.

**Slow derivation.**

1. **Orthogonal matrices are isometries.** Square $Q$ is orthogonal means $Q^\top Q=I$. Then for every $x$, $$\|Qx\|_2^2=x^\top Q^\top Q x=x^\top x=\|x\|_2^2,$$ so $\|Qx\|_2=\|x\|_2$. The ratio $\|Qx\|_2/\|x\|_2$ is constantly $1$, hence $L(Q)=\|Q\|_2=1$. Equivalently every singular value of $Q$ equals $1$.

   *Why $Q^\top Q=I$ is enough: it says the columns are orthonormal, so the linear map preserves the Euclidean inner product and therefore lengths.*

2. **Scale by $\sigma$.** For $W=\sigma Q$ with $\sigma>0$, $$\|Wx\|_2=\|\sigma Qx\|_2=\sigma\|Qx\|_2=\sigma\|x\|_2.$$ The stretch ratio is constantly $\sigma$, so $L(W)=\sigma$. Orthogonal initialization with $\sigma=1$ therefore starts with Lipschitz constant $1$.

   *Why this matters for init: you are pinning down the worst-case stretch of the layer at initialization, not just the average entry variance.*

3. **General Gram condition.** Assume only $W^\top W=\sigma^2 I_n$ (no need for $W$ square or for a left inverse). Then every eigenvalue of $W^\top W$ equals $\sigma^2$, so every singular value of $W$ equals $\sigma$. Part (1) gives $L(W)=\sigma_{\max}(W)=\sigma$.

   *Why this is the right language: $W^\top W=\sigma^2 I_n$ means $W$ is a scaled isometry on its domain — the same spectral story as $\sigma Q$, including tall thin matrices.*

**Corner case.** If $W$ is fat ($n>m$), you cannot have $W^\top W=\sigma^2 I_n$ with $\sigma\neq 0$, because $\mathrm{rank}(W^\top W)\le m<n$. The general claim is about maps that are scaled isometries on the domain; for fat matrices the analogous left condition would be $WW^\top=\sigma^2 I_m$.

**Putting it together.** $L(W)=\sigma$ whenever $W^\top W=\sigma^2 I_n$, including the special case $W=\sigma Q$.

### Part (3)

**Question.** Prove $\max_j\|c_j\|_2\le\|W\|_2\le\|W\|_F$. Use $\|W\|_2=\|W^\top\|_2$ to get $\max_i\|w_i\|_2\le\|W\|_2$. Deduce the chain relating $\max|W_{ij}|$, row/column norms, $\|W\|_2$, and $\|W\|_F$.

*What is this asking?* This is a sandwich of easy-to-compute quantities around the spectral norm. Columns and rows give lower bounds; Frobenius and max-entry give upper bounds. I will prove each inequality with a one-line reason, then stack them.

**Warm-up / simple case.** Take $W=I_2$. Then each column has norm $1$, $\|W\|_2=1$, $\|W\|_F=\sqrt{2}$, and $\max|W_{ij}|=1$. The chain reads $1\le 1\le 1\le\sqrt{2}\le\sqrt{4}\cdot 1=2$, which checks out and already shows Frobenius can be strictly larger than spectral.

**Slow derivation.**

1. **Columns vs spectral.** The standard basis vector $e_j$ has $\|e_j\|_2=1$ and $We_j=c_j$. By definition of the operator norm, $$\|c_j\|_2=\|We_j\|_2\le\|W\|_2\|e_j\|_2=\|W\|_2.$$ Maximize over $j$: $\max_j\|c_j\|_2\le\|W\|_2$.

   *Why $e_j$: the operator norm is the worst stretch over the unit sphere; restricting to basis vectors can only underestimate that worst stretch.*

2. **Spectral vs Frobenius.** In the singular basis, $\|W\|_F^2=\sum_k\sigma_k(W)^2$. Every term is nonnegative, so $$\|W\|_F^2\ge\sigma_{\max}(W)^2=\|W\|_2^2,$$ hence $\|W\|_2\le\|W\|_F$.

   *Why this can be loose: if many singular values are comparable to $\sigma_{\max}$, Frobenius grows like $\sqrt{r}\,\sigma_{\max}$ while spectral stays $\sigma_{\max}$.*

3. **Rows via transpose.** Operator norms satisfy $\|W\|_2=\|W^\top\|_2$ (same singular values). Rows of $W$ are columns of $W^\top$, so the column bound applied to $W^\top$ yields $\max_i\|w_i\|_2\le\|W\|_2$.

   *Why transpose: you do not need a separate argument for rows once you know spectral norm is transpose-invariant.*

4. **Entries into the chain.** A single entry is a coordinate of a row or column, so $|W_{ij}|\le\|w_i\|_2$ and $|W_{ij}|\le\|c_j\|_2$. Therefore $$\max_{i,j}|W_{ij}|\le\max\Big\{\max_i\|w_i\|_2,\ \max_j\|c_j\|_2\Big\}\le\|W\|_2.$$ For the Frobenius upper bound, $$\|W\|_F^2=\sum_{i,j}W_{ij}^2\le\sum_{i,j}\max_{a,b}|W_{ab}|^2=mn\max|W_{ij}|^2,$$ so $\|W\|_F\le\sqrt{mn}\,\max|W_{ij}|$.

   *Why both ends use max-entry: the left end says ``no entry exceeds row/column size''; the right end says ``Frobenius is at most $\sqrt{mn}$ times the biggest entry.''*

**Corner case.** Equality $\|W\|_2=\|W\|_F$ holds iff $W$ has rank at most $1$ (only one nonzero singular value). Equality $\max_j\|c_j\|_2=\|W\|_2$ can hold even for higher rank if a top singular vector happens to be a standard basis vector.

**Putting it together.** $\displaystyle\max|W_{ij}|\le\max\big\{\max_i\|w_i\|_2,\max_j\|c_j\|_2\big\}\le\|W\|_2\le\|W\|_F\le\sqrt{mn}\,\max|W_{ij}|$.

### Part (4)

**Question.** Entries $W_{ij}\stackrel{\mathrm{iid}}{\sim}\mathcal{N}(0,\sigma^2)$. Using part (3), show that with probability at least $1-\delta$, $\|W\|_2\le\sigma\sqrt{mn}(1+\varepsilon)$ for $\varepsilon\asymp\sqrt{\log(1/\delta)/(mn)}$. Also show $\max_j\|c_j\|_2\gtrsim\sigma(\sqrt{m}+\sqrt{\log n})$ (up to a constant) with probability $1-\delta$ for $\delta$ not too small. Conclude that when $m\asymp n$ the simple bounds leave a $\sqrt{n}$ gap, and explain the init moral.

*What is this asking?* Part (3) gave a deterministic ladder. Now the matrix is random Gaussian, so we turn those inequalities into high-probability statements. For the upper bound I want a real concentration argument for $\|G\|_F$ (not a hand-waved $\chi^2$ slogan). For the lower bound I will use independence of columns in two different ways, then compare the scales when $m\sim n$.

**Warm-up / simple case.** Suppose $m=n=1$ and $W=(w)$ with $w\sim\mathcal{N}(0,\sigma^2)$. Then $\|W\|_2=|w|$ and $\|W\|_F=|w|$, so there is no gap. The interesting phenomenon appears only when many entries interact: the Frobenius norm sees all $mn$ entries, while the spectral norm sees only the loudest direction.

**Slow derivation.**

1. **Reduce to a standard Gaussian matrix.** Write $W=\sigma G$ with $G_{ij}\stackrel{\mathrm{iid}}{\sim}\mathcal{N}(0,1)$. Then $\|W\|_2=\sigma\|G\|_2$ and $\|W\|_F=\sigma\|G\|_F$. Part (3) gives $\|G\|_2\le\|G\|_F$, so an upper tail bound on $\|G\|_F$ automatically upper-bounds $\|G\|_2$.

   *Why this reduction: scaling out $\sigma$ cleans the concentration statement; everything becomes a fact about standard Gaussians.*

2. **Concentrate $\|G\|_F$ by a Lipschitz argument.** View $G$ as a vector in $\mathbb{R}^{mn}$ with i.i.d. standard normal coordinates. The map $f(G)=\|G\|_F$ is $1$-Lipschitz for the Euclidean norm on that space: by the reverse triangle inequality, $\bigl|\|A\|_F-\|B\|_F\bigr|\le\|A-B\|_F$. A standard Gaussian concentration fact for Lipschitz functions then says that for every $t>0$,
$$\Pr\bigl(\|G\|_F\ge \mathbb{E}\|G\|_F+t\bigr)\le e^{-t^2/2}.$$
Also $\mathbb{E}\|G\|_F\le\sqrt{\mathbb{E}\|G\|_F^2}=\sqrt{mn}$ (because $\mathrm{Var}(\cdot)\ge 0$ gives $(\mathbb{E} Z)^2\le\mathbb{E} Z^2$ with $Z=\|G\|_F$). Therefore
$$\Pr\bigl(\|G\|_F>\sqrt{mn}+t\bigr)\le e^{-t^2/2}.$$
Set $t=\varepsilon\sqrt{mn}$. Then $\Pr\bigl(\|G\|_F>\sqrt{mn}(1+\varepsilon)\bigr)\le e^{-mn\varepsilon^2/2}$. Choosing $\varepsilon\asymp\sqrt{\log(1/\delta)/(mn)}$ makes the right-hand side at most $\delta$. Hence with probability at least $1-\delta$,
$$\|W\|_2\le\|W\|_F\le\sigma\sqrt{mn}\,(1+\varepsilon).$$

   *Why Lipschitz instead of asserting a $\chi^2$ tail: the only property used is that Frobenius norm is $1$-Lipschitz and Gaussians concentrate for Lipschitz maps; the relative scale $\varepsilon\sim 1/\sqrt{mn}$ is exactly $t/\sqrt{mn}$.*

3. **Lower-bound $\max_j\|c_j\|_2$ in two ways.** The columns $c_1,\ldots,c_n$ are i.i.d. $\mathcal{N}(0,\sigma^2 I_m)$. Independence gives two simple lower bounds on the maximum.

(i) Column-norm bound. In particular $\max_j\|c_j\|_2\ge\|c_1\|_2$. Now $\mathbb{E}\|c_1\|_2^2=\sigma^2 m$, and $\|c_1\|_2$ concentrates around that scale, so with probability bounded away from zero (and after adjusting constants / $\delta$ not tiny) one has $\|c_1\|_2\gtrsim\sigma\sqrt{m}$. Thus $\max_j\|c_j\|_2\gtrsim\sigma\sqrt{m}$.

(ii) Entrywise extreme-value bound. A column norm dominates every entry of that column, so $\max_j\|c_j\|_2\ge\max_j|W_{1j}|$. The first-row entries $W_{1j}$ are i.i.d. $\mathcal{N}(0,\sigma^2)$, and the maximum of $n$ independent centered Gaussians satisfies $\max_j|W_{1j}|\gtrsim\sigma\sqrt{2\log n}$ with probability $1-\delta$ for $\delta$ not too small (the usual Gaussian tail / extreme-value scale). Hence $\max_j\|c_j\|_2\gtrsim\sigma\sqrt{2\log n}$.

Combining (i) and (ii), $$\max_j\|c_j\|_2\gtrsim\sigma\bigl(\sqrt{m}+\sqrt{\log n}\bigr)$$ up to an absolute constant factor. Part (3) then also lower-bounds $\|W\|_2$ by the same quantity.

   *Why two bounds: the $\sqrt{m}$ piece is ``a typical column is already large''; the $\sqrt{\log n}$ piece is ``among $n$ independent Gaussians, some entry is large.'' Independence lets you keep both without a union-bound disaster for moderate $\delta$.*

4. **The $\sqrt{n}$ gap between the two bounds we derived.** We now have, on a high-probability event,
$$\sigma\bigl(\sqrt{m}+\sqrt{\log n}\bigr)\;\lesssim\;\max_j\|c_j\|_2\;\le\;\|W\|_2\;\le\;\|W\|_F\;\le\;\sigma\sqrt{mn}\,(1+\varepsilon).$$
When $m\asymp n$ and $\varepsilon$ is small, the upper bound is order $\sigma n$, while the lower bound is order $\sigma\sqrt{n}$. Their ratio is order $\sqrt{n}$: the elementary Frobenius ladder leaves a $\sqrt{n}$ dimensional gap. (Sharper random-matrix bounds close most of that gap, but the homework only asked us to see that the simple bounds themselves are that far apart.)

Init moral: if you pick $\sigma$ so a Frobenius / entry heuristic suggests $L(W)\approx 1$, the actual Lipschitz constant can be off by $\sim\sqrt{n}$. Prefer spectral control (orthogonal / scaled-isometry init).

   *Why emphasize ``the two bounds we derived'': the gap is already visible from part (3) plus Gaussian estimates, without quoting a sharp spectral-norm theorem.*

**Corner case.** If $m=1$ and $n$ is large, the entrywise lower bound $\sigma\sqrt{2\log n}$ is the truthful scale of $\|W\|_2$, while Frobenius still gives $\sigma\sqrt{n}$ — again a gap, just not the square-case $\sqrt{n}$ the handout highlights for deep linear layers.

**Putting it together.** W.p. $\ge 1-\delta$: $\|W\|_2\le\sigma\sqrt{mn}(1+\varepsilon)$ with $\varepsilon\asymp\sqrt{\log(1/\delta)/(mn)}$, via $1$-Lipschitz concentration of $\|G\|_F$. Also $\max_j\|c_j\|_2\gtrsim\sigma(\sqrt{m}+\sqrt{\log n})$ from $\|c_1\|_2$ and $\max_j|W_{1j}|$. When $m\asymp n$ the crude upper bound is $\asymp\sqrt{n}$ times larger than that lower bound — use spectral/orthogonal init.

## Problem 2. High-dimensional geometry (20 points)

For $x\in\mathbb{R}^d$ and $1\le p<\infty$,
$\|x\|_p=(\sum_i|x_i|^p)^{1/p}$, and $\|x\|_\infty=\max_i|x_i|$.
Unit ball $B_p^d=\{x:\|x\|_p\le 1\}$.

### Part (1)

**Question.** Show that unit balls grow as $p$ increases: prove $B_p^d\subseteq B_q^d$ whenever $p<q$.

*What is this asking?* ``Balls grow'' means: if a vector already has $\ell_p$-norm at most $1$, then automatically its $\ell_q$-norm is also at most $1$ for larger $q$. Geometrically the diamond sits inside the disk inside the square.

**Warm-up / simple case.** In $\mathbb{R}^2$, take $x=(1,0)$. Then $\|x\|_1=\|x\|_2=\|x\|_\infty=1$, so $x$ lies on the boundary of every $B_p^2$. Now take $y=(1/2,1/2)$: $\|y\|_1=1$ so $y\in B_1^2$, while $\|y\|_2=1/\sqrt{2}<1$ so $y$ is deep inside $B_2^2$. The $\ell_1$ ball is the smallest.

**Slow derivation.**

1. **Coordinates of a unit $\ell_p$ vector cannot exceed $1$.** Take $x$ with $\|x\|_p\le 1$. If some $|x_k|>1$, then $\|x\|_p\ge|x_k|>1$, a contradiction. So every $|x_i|\le 1$.

   *Why this matters next: on $[0,1]$, raising to a higher power makes a number smaller.*

2. **Compare $p$-powers and $q$-powers.** For $q>p$ and $|x_i|\le 1$, we have $|x_i|^q\le|x_i|^p$. Summing over coordinates, $$\sum_i|x_i|^q\le\sum_i|x_i|^p=\|x\|_p^p\le 1,$$ hence $\|x\|_q\le 1$. Thus $x\in B_q^d$.

   *Why summing works: each term shrinks (or stays), so the whole sum shrinks, and taking $q$-th roots preserves the inequality $\le 1$.*

3. **Finish the inclusion.** Since $x\in B_p^d$ was arbitrary, $B_p^d\subseteq B_q^d$.

   *Picture to keep: in 2D, diamond $\subset$ disk $\subset$ square.*

**Corner case.** The inclusion is for unit balls. Norms themselves go the other way: for a fixed $x$, $p<q$ implies $\|x\|_q\le\|x\|_p$. That is consistent — a smaller norm makes it easier to satisfy ``norm $\le 1$.''

**Putting it together.** $p<q\Rightarrow B_p^d\subseteq B_q^d$.

### Part (2)

**Question.** Find sharp lower and upper bounds on $\|x\|_2$ under $\|x\|_1=1$ and under $\|x\|_\infty=1$. Describe the attaining vectors and what each norm favors as a regularizer.

*What is this asking?* On each constraint set I want the closest and farthest points from the origin in Euclidean distance. Those extrema tell you which weight patterns $\ell_1$ and $\ell_\infty$ regularization encourage.

**Warm-up / simple case.** In $\mathbb{R}^2$ on $\|x\|_1=1$: the axis vector $(1,0)$ has $\|x\|_2=1$, while $(1/2,1/2)$ has $\|x\|_2=1/\sqrt{2}$. So Euclidean length ranges from $1/\sqrt{2}$ to $1$ on the diamond. On the square $\|x\|_\infty=1$, the face-center $(1,0)$ has length $1$ and the corner $(1,1)$ has length $\sqrt{2}$.

**Slow derivation.**

1. **On the $\ell_1$ sphere $\|x\|_1=1$.** Cauchy–Schwarz: $1=\|x\|_1=\sum_i|x_i|\le\sqrt{d}\,\|x\|_2$, so $\|x\|_2\ge d^{-1/2}$. For the upper bound use $p\le q\Rightarrow\|x\|_q\le\|x\|_p$, hence $\|x\|_2\le\|x\|_1=1$. Equality: maximum $\|x\|_2=1$ at sparse signed basis vectors $\pm e_i$; minimum $d^{-1/2}$ at equal-magnitude vectors $\pm d^{-1}\mathbf{1}$ (any signs).

   *Why Cauchy–Schwarz: write $\sum|x_i|=\sum 1\cdot|x_i|\le\sqrt{d}\sqrt{\sum x_i^2}$.*

2. **On the $\ell_\infty$ sphere $\|x\|_\infty=1$.** One coordinate already has absolute value $1$, so $\|x\|_2\ge 1$. Upper bound: $\|x\|_2\le\sqrt{d}\,\|x\|_\infty=\sqrt{d}$, with equality when every $|x_i|=1$.

   *Why $\sqrt{d}$: at most $d$ coordinates each contribute at most $1$ to the sum of squares.*

3. **Regularizer interpretation.** Penalizing $\|w\|_1$ favors the diamond’s corners $\Rightarrow$ sparse weights. Penalizing $\|w\|_\infty$ punishes any single large coordinate $\Rightarrow$ equalized / bounded magnitudes. $\ell_2$ sits between them.

   *Same geometry that shapes adversarial budgets: $L_\infty$ attacks nudge every coordinate a little; $L_1$ budgets prefer sparse spikes.*

**Corner case.** If $d=1$, both constraint sets collapse to $\{\pm 1\}$ and $\|x\|_2=1$ with no gap. The interesting spread appears only for $d\ge 2$.

**Putting it together.** $\|x\|_1=1\Rightarrow\|x\|_2\in[d^{-1/2},1]$ (max sparse, min flat). $\|x\|_\infty=1\Rightarrow\|x\|_2\in[1,\sqrt{d}]$ (min axis-aligned, max corners). $\ell_1$ favors sparsity; $\ell_\infty$ equalizes magnitudes.

### Part (3)

**Question.** Show that most of the volume of the Euclidean unit ball $B_2^d$ is concentrated in a shell of thickness $1/d$ just inside its boundary.

*What is this asking?* High-dimensional balls are hollow: almost all volume sits near the skin. ``Thickness $1/d$'' means the shell $\{1-1/d\le\|x\|_2\le 1\}$. I want a statement for every dimension $d$, not only the $d\to\infty$ limit: show that the inner fraction $(1-1/d)^d$ is increasing and at most $1/e$, so the shell fraction is always at least $1-1/e$.

**Warm-up / simple case.** Volume of a radius-$r$ Euclidean ball scales like $r^d$. In $d=1$, the ``ball'' $[-1,1]$ has half its length outside $[-1/2,1/2]$, already a large edge fraction. As $d$ grows the effect sharpens dramatically because of the $r^d$ factor.

**Slow derivation.**

1. **Volume scaling.** Euclidean volume scales as radius to the $d$: $\mathrm{Vol}(r B_2^d)=r^d\,\mathrm{Vol}(B_2^d)$.

   *Why: the ball is a scaled copy of the unit ball under the linear map $x\mapsto r x$, whose determinant absolute value is $r^d$.*

2. **Inner fraction $a_d=(1-1/d)^d$ increases to $1/e$.** For integer $d\ge 2$ set $a_d=(1-1/d)^d$ (and $a_1=0$). Take logarithms: $\log a_d=d\log(1-1/d)$. The Taylor series $\log(1-u)=-\sum_{k\ge 1}u^k/k$ for $u\in(0,1)$ gives
$$d\log\Bigl(1-\frac1d\Bigr)=d\Bigl(-\sum_{k\ge 1}\frac1{k\,d^k}\Bigr)=-\sum_{k\ge 1}\frac1{k\,d^{k-1}}=-1-\frac1{2d}-\frac1{3d^2}-\cdots.$$
Every term after $-1$ becomes less negative as $d$ grows, so $d\log(1-1/d)$ is strictly increasing in $d$ and tends to $-1$. Therefore $(a_d)_{d\ge 2}$ is strictly increasing and $a_d\uparrow e^{-1}$. In particular $a_d\le 1/e$ for every $d\ge 1$.

   *Why the series helps: you see the limit $-1$ and the monotonicity in one stroke, without treating the large-$d$ limit as a black box.*

3. **Shell fraction for every $d$.** The complementary shell $\{1-1/d\le\|x\|_2\le 1\}$ has volume fraction $1-a_d=1-(1-1/d)^d$. Because $a_d\le 1/e$, we get
$$1-(1-1/d)^d\;\ge\;1-\frac1e\approx 0.632$$ for every $d\ge 1$ (with room to spare for $d=1,2$). As $d\to\infty$ the same quantity tends to $1-1/e$ from above.

   *So even a thin $1/d$ peel already holds a majority of the volume in every dimension — not merely in the limit. High-$d$ balls are orange peels, not potatoes.*

**Corner case.** For $d=2$, $a_2=(1/2)^2=1/4$ and the shell fraction is $3/4>1-1/e$. The asymptotic slogan ``thickness $1/d$'' is sharpest at large $d$, but the $\ge 1-1/e$ lower bound already holds uniformly.

**Putting it together.** Shell fraction $1-(1-1/d)^d\ge 1-1/e$ for every $d\ge 1$, because $(1-1/d)^d$ increases to $1/e$. Most volume lies in a thickness-$1/d$ outer shell.

### Part (4)

**Question.** Suppose we want an outer shell of thickness $\varepsilon$ inside $B_2^d$ to contain $99\%$ of its volume. How large must $\varepsilon$ be?

*What is this asking?* Same volume scaling as part (3), but now solve for the thickness that captures $99\%$ instead of the specific choice $\varepsilon=1/d$.

**Warm-up / simple case.** Need the inner ball of radius $1-\varepsilon$ to hold at most $1\%$ of the volume, i.e. $(1-\varepsilon)^d\le 0.01$. For $d=1$ this forces $\varepsilon\ge 0.99$ — almost the whole interval — which matches the intuition that 1D has no ``hollow shell'' phenomenon.

**Slow derivation.**

1. **Write the volume condition.** Require $1-(1-\varepsilon)^d\ge 0.99$, i.e. $(1-\varepsilon)^d\le 0.01$.

   *Outer shell volume fraction is one minus the inner scaled ball’s fraction.*

2. **Solve exactly.** Taking $d$-th roots: $1-\varepsilon\le 0.01^{1/d}$, so $\varepsilon\ge 1-0.01^{1/d}$.

   *This is exact for every $d$; no asymptotic needed yet.*

3. **Large-$d$ expansion.** $0.01^{1/d}=\exp((\ln 0.01)/d)\approx 1+(\ln 0.01)/d$, hence $$\varepsilon\approx -\frac{\ln 0.01}{d}=\frac{\ln 100}{d}\approx\frac{4.605}{d}.$$ Still $O(1/d)$, but with a larger constant than the $1/d$ shell of part (3).

   *Why $\ln 100$: capturing $99\%$ means leaving only $1\%=10^{-2}$ inside, and $\ln(1/0.01)=\ln 100$.*

**Corner case.** As $d\to\infty$, even this $99\%$ shell thickness tends to $0$. Concentration near the sphere becomes arbitrarily sharp.

**Putting it together.** $\varepsilon\ge 1-0.01^{1/d}\approx(\ln 100)/d$.

### Part (5)

**Question.** If $x$ is sampled uniformly from $B_2^d$, show $\mathbb{E}[\|x\|_2]=d/(d+1)$.

*What is this asking?* Uniform-in-the-ball is not uniform-in-radius. The density of the radius comes from shell volumes $\propto r^{d-1}\,dr$. Once that density is written, the expectation is a one-line integral.

**Warm-up / simple case.** For $d=1$, $B_2^1=[-1,1]$. Uniform on $[-1,1]$ gives CDF $\Pr(R\le r)=r$ for $R=|x|$, density $1$ on $[0,1]$, and $\mathbb{E}[R]=\int_0^1 r\,dr=1/2=1/(1+1)$. The formula already matches.

**Slow derivation.**

1. **Radius law from shell volumes.** Let $R=\|x\|_2$. The chance of lying in a thin shell of radius $r$ is proportional to surface area times thickness, i.e. to $r^{d-1}\,dr$ for $r\in[0,1]$.

   *Equivalent view: $\Pr(R\le r)=\mathrm{Vol}(rB_2^d)/\mathrm{Vol}(B_2^d)=r^d$, so the CDF of $R$ is $r^d$.*

2. **Normalize the density.** Differentiating the CDF: $f_R(r)=d r^{d-1}$ on $[0,1]$. Check $\int_0^1 d r^{d-1}\,dr=1$.

   *The factor $d$ is exactly what makes the density integrate to one.*

3. **Compute the expectation.** $$\mathbb{E}[R]=\int_0^1 r\cdot d r^{d-1}\,dr=d\int_0^1 r^d\,dr=\frac{d}{d+1}.$$

   *Consistent with concentration near the boundary: $\mathbb{E}[R]\to 1$ as $d\to\infty$.*

**Corner case.** Uniform on the sphere (surface) would give $\mathbb{E}[\|x\|_2]=1$ exactly. Uniform in the ball pulls the mean slightly inward to $d/(d+1)$.

**Putting it together.** $\mathbb{E}[\|x\|_2]=d/(d+1)$.

## Problem 3. Adversarial attacks and robustness of linear models (20 points)

Linear classifier with score $s(z)=w^\top z+b$, $w\neq 0$. Label from $\mathrm{sign}(s)$. For input $x$ with label $y\in\{-1,+1\}$, signed margin $m=y(w^\top x+b)>0$. Logistic loss
$L(z,y)=\log(1+\exp[-y(w^\top z+b)])$, constraint $\|\delta\|_p\le\varepsilon$. No other domain constraints.

### Part (1)

**Question.** For $p\in\{2,\infty\}$, find $\max_{\|\delta\|_p\le\varepsilon} L(x+\delta,y)$ and an optimal perturbation via the dual norm $\|w\|_q$. Show FGSM is exact for $L_\infty$. Compute distance $r_p$ to the decision boundary and discuss $\varepsilon\lessgtr r_p$.

*What is this asking?* Logistic loss is monotone in the signed margin, so maximizing loss is minimizing margin. Minimizing a linear function over an $\ell_p$ ball is a dual-norm computation. FGSM should match the $L_\infty$ optimizer. Distance to the hyperplane is the geometric flip threshold.

**Warm-up / simple case.** Take $d=1$, $w=2$, $b=0$, $x=1$, $y=+1$. Then $m=2$. Under $|\delta|\le\varepsilon$ (both $\ell_2$ and $\ell_\infty$ agree in 1D), the worst margin is $2-2\varepsilon$, and max loss is $\log(1+e^{-2+2\varepsilon})$. The boundary is at $0$, so $r=|x|=1=m/|w|$.

**Slow derivation.**

1. **Loss vs margin.** Write $m(z)=y(w^\top z+b)$. Logistic loss $L=\log(1+e^{-m(z)})$ is strictly decreasing in $m(z)$. Maximizing $L(x+\delta,y)$ is equivalent to minimizing $m(x+\delta)=m+y w^\top\delta$.

   *Why monotone: as the signed margin grows, $\exp(-m)$ shrinks, so the log loss shrinks.*

2. **Dual-norm attack.** By Hölder, for dual pairs $(p,q)\in\{(2,2),(\infty,1)\}$, $$\min_{\|\delta\|_p\le\varepsilon} y w^\top\delta=-\varepsilon\|w\|_q,$$ attained by aligning $\delta$ against $yw$: $$\delta^{(2)}=-\varepsilon y\frac{w}{\|w\|_2},\qquad \delta^{(\infty)}=-\varepsilon y\,\mathrm{sign}(w).$$

   *Why dual norms: the support function of the $\ell_p$ ball is $\varepsilon$ times the dual $\ell_q$ norm.*

3. **Plug into the loss.** The minimized margin is $m-\varepsilon\|w\|_q$, so $$\max_{\|\delta\|_p\le\varepsilon}L(x+\delta,y)=\log\bigl(1+\exp[-m+\varepsilon\|w\|_q]\bigr).$$

   *Exact — no linearization needed, because for a linear score the margin really is linear in $\delta$.*

4. **FGSM matches the $L_\infty$ optimizer.** Compute $\nabla_x L=-y\pi w$ with $\pi=\frac{e^{-m}}{1+e^{-m}}\in(0,1)$. Hence $\mathrm{sign}(\nabla_x L)=-y\,\mathrm{sign}(w)$, and FGSM $\delta=\varepsilon\mathrm{sign}(\nabla_x L)$ coincides with $\delta^{(\infty)}$. So FGSM exactly maximizes logistic loss under $\|\delta\|_\infty\le\varepsilon$ for linear models.

   *Why the positive factor $\pi$ does not matter: $\mathrm{sign}$ ignores positive scaling.*

5. **Distance to the boundary.** The $\ell_p$ distance from $x$ to the hyperplane $\{z:w^\top z+b=0\}$ is $r_p=m/\|w\|_q$. The worst-case margin under $\|\delta\|_p\le\varepsilon$ is $m-\varepsilon\|w\|_q$. Comparing $\varepsilon$ to $r_p$:
if $\varepsilon<r_p$ then $m-\varepsilon\|w\|_q>0$ (label safe);
if $\varepsilon=r_p$ then $m-\varepsilon\|w\|_q=0$ — the margin can reach a tie at the decision boundary, but it cannot go negative under this budget;
if $\varepsilon>r_p$ then the margin can become strictly negative (hard label flips).

   *Why $m/\|w\|_q$: you need $y w^\top\delta=-m$ with smallest $\|\delta\|_p$, and that minimal norm is $m/\|w\|_q$ by the same dual-norm identity. At exactly $\varepsilon=r_p$ you can cancel the margin but not overshoot it.*

**Corner case.** At $\varepsilon=r_p$ the score can be driven to exactly $0$ (a tie). Depending on how $\mathrm{sign}(0)$ is defined, that may or may not count as a ``flip,'' but the signed margin itself does not become negative unless $\varepsilon>r_p$. Treat boundary reachability separately from a strict label change.

**Putting it together.** $\max L=\log(1+e^{-m+\varepsilon\|w\|_q})$ with dual pair $(p,q)$; FGSM is $L_\infty$-optimal; $r_p=m/\|w\|_q$. For $\varepsilon=r_p$ the margin can hit $0$ (tie) but not go negative; strict flips need $\varepsilon>r_p$.

### Part (2)

**Question.** Rescale parameters to $(cw,cb)$ for $c>0$. Show predictions and distance to the boundary stay the same, while $\|\nabla_x L_c(x,y)\|_2\to 0$ as $c\to 0^+$ and as $c\to\infty$. What limitation does this reveal?

*What is this asking?* Positive rescaling does not move the decision hyperplane, so geometry is invariant. But logistic gradients depend on confidence, which does change with $c$. Gradient size can therefore look ``small'' without any robustness gain.

**Warm-up / simple case.** Keep $w=1$, $b=0$, $x=1$, $y=1$. Distance $r_2=1$ for every $c$. Write $\sigma(u)=1/(1+e^{-u})$ for the sigmoid. Then $\|\nabla_x L_c\|_2=c\|w\|_2\,\sigma(-c\cdot m)=c\,\sigma(-c)$. At $c=0.01$ this is tiny because $c$ is tiny; at $c=20$ it is tiny because $\sigma(-20)$ is exponentially small.

**Slow derivation.**

1. **Predictions invariant.** Replace $(w,b)$ by $(cw,cb)$ with $c>0$. Then $\mathrm{sign}(cw^\top x+cb)=\mathrm{sign}(w^\top x+b)$, so hard predictions are unchanged.

   *The zero level set of the score is the same hyperplane.*

2. **Geometric distance invariant.** New margin $m_c=c m$ and $\|cw\|_q=c\|w\|_q$, so $r_p=m_c/\|cw\|_q=m/\|w\|_q$ is unchanged.

   *Numerator and denominator scale identically.*

3. **Gradient vanishes at both extremes.** Let $\sigma(u)=1/(1+e^{-u})$ denote the logistic sigmoid. For parameters $(cw,cb)$ the signed margin is $c\cdot m$, and the input gradient is $\nabla_x L_c=-y\cdot c\cdot\sigma(-c\cdot m)\cdot w$. Taking Euclidean norms,
$$\|\nabla_x L_c\|_2=c\,\|w\|_2\,\sigma(-c\cdot m).$$
As $c\to 0^+$, the prefactor $c\,\sigma(-c m)\to 0$. As $c\to\infty$ with $m>0$, $\sigma(-c m)=e^{-c m}/(1+e^{-c m})$ decays like $e^{-cm}$, so again $c\,\sigma(-c m)\to 0$.

   *Small $c$: everything is scaled down. Large $c$: the model is extremely confident, so logistic gradients saturate to zero. Writing the $\sigma(-c\cdot m)$ factor makes both limits visible in one formula.*

4. **Limitation.** $\|\nabla_x L\|$ can be driven to $0$ by reparameterization even though the decision boundary and $r_p$ never move. Gradient magnitude is not a measure of geometric robustness.

   *Moral for attack/defense metrics: look at margins / certified radii, not raw gradient norms.*

**Corner case.** If $m=0$ (already on the boundary), the $c\to\infty$ vanishing argument fails because confidence does not grow. The problem assumes $m>0$.

**Putting it together.** Predictions and $r_p$ are invariant under $(w,b)\mapsto(cw,cb)$; $\|\nabla_x L_c\|_2=c\|w\|_2\,\sigma(-c\cdot m)\to 0$ as $c\to 0^+$ and as $c\to\infty$. Gradient size $\neq$ robustness.

### Part (3)

**Question.** Two 1D examples $(1,1)$ and $(-1,-1)$, $b=0$, objective $F_\lambda(w)=\log(1+e^{-w})+\lambda w^2$. Prove the minimizer $w_\lambda$ is unique and positive and decreases in $\lambda$. Does shrinking $w$ increase distance to the boundary?

*What is this asking?* This is a 1D convex optimization warm-up about weight decay. I need uniqueness/positivity/monotonicity of $w_\lambda$, then check whether smaller $|w|$ means a larger geometric margin in input space — spoiler: for this homogeneous setup, no.

**Warm-up / simple case.** Without regularization ($\lambda\to 0^+$), logistic wants $w\to+\infty$ on these perfectly separable points. With large $\lambda$, the quadratic dominates and $w_\lambda$ is forced near $0$. So $w_\lambda$ should decrease as $\lambda$ grows.

**Slow derivation.**

1. **Critical-point equation.** $F_\lambda(w)=\log(1+e^{-w})+\lambda w^2$. Derivative: $$F_\lambda'(w)=-\frac{1}{1+e^{w}}+2\lambda w.$$ Critical points satisfy $2\lambda w=\frac{1}{1+e^{w}}>0$, so any critical point has $w>0$.

   *Why average loss reduces to one term: the two antipodal examples contribute the same logistic term $\log(1+e^{-w})$.*

2. **Uniqueness via convexity / crossing.** Left side $2\lambda w$ is strictly increasing from $0$; right side is strictly decreasing from $1/2$. Exactly one intersection. Moreover $F_\lambda''(w)>0$ (logistic second derivative positive plus $2\lambda$), so $F_\lambda$ is strictly convex and the critical point is the unique global minimizer $w_\lambda>0$.

   *Strict convexity is the cleanest uniqueness proof; the monotone crossing picture makes positivity obvious.*

3. **Monotone in $\lambda$ by implicit differentiation.** Write the critical-point equation as $2\lambda w=h(w)$ with $h(w)=1/(1+e^{w})$. Then $h'(w)=-e^{w}/(1+e^{w})^2<0$. Differentiate both sides in $\lambda$, treating $w=w(\lambda)$:
$$2w+2\lambda w'=h'(w)\,w'.$$
Rearrange: $2w=w'\bigl(h'(w)-2\lambda\bigr)$, so
$$w'(\lambda)=\frac{-2w}{2\lambda-h'(w)}.$$
Here $w=w_\lambda>0$. Because $h'<0$, the denominator satisfies $2\lambda-h'(w)=2\lambda+|h'(w)|>0$. Therefore $w'(\lambda)<0$: stronger weight decay pulls $w$ toward $0$.

   *Why this formula: the $h'$ term comes from the chain rule on the logistic side. The sign of $h'$ is what makes the denominator safely positive, so the negativity of $w'$ is not a handwave.*

4. **Geometric distance does not grow.** For $(x,y)=(1,1)$, margin $m=w$ and $r_2=m/|w|=1$ (similarly for the antipodal point). Shrinking $w$ does not increase input-space distance to the boundary.

   *Weight decay changed the parameterization, not the geometry, for this homogeneous linear setup. $L_2$ regularization $\neq$ automatic robustness.*

**Corner case.** If a bias $b$ were free and data were not centered through the origin, weight decay could interact with the intercept differently. Here $b=0$ is fixed and the two points are symmetric, so the geometry is scale-invariant.

**Putting it together.** Unique $w_\lambda>0$ with $w'(\lambda)=-2w/(2\lambda-h'(w))<0$ (since $h'<0$); geometric distances stay $1$ — shrinking $\|w\|$ does not buy robustness here.

## Problem 4. Theoretical analysis of FGSM and PGD attacks (20 points)

Input $x\in[0,1]^d$ with true label $y$, correctly classified. Loss $L(z)=\ell(f_\theta(z),y)$ for an untargeted attack. Feasible set $C=B_\infty(x,\varepsilon)\cap[0,1]^d$, projection $\Pi_C$. Convention $\mathrm{sign}(0)=0$.

### Part (1)

**Question.** Assume $B_\infty(x,\varepsilon)\subseteq[0,1]^d$, $L$ is $C^2$ near the ball, and $\|\nabla^2 L(z)\|_{2\to 2}\le M$. With $g=\nabla L(x)\neq 0$ and $\delta_F=\varepsilon\mathrm{sign}(g)$, prove $$L(x+\delta_F)-L(x)\ge\varepsilon\|g\|_1-\tfrac{M}{2}d\varepsilon^2,$$ and $$0\le L(x+\delta^\star)-L(x+\delta_F)\le Md\varepsilon^2.$$ Give a sufficient condition for FGSM to strictly increase the loss and say whether it is necessary.

*What is this asking?* FGSM maximizes the linear approximation of $L$. Taylor with remainder turns that into a real increase guarantee, minus a curvature penalty, and also bounds how far FGSM can be from a true maximizer.

**Warm-up / simple case.** If $L$ is exactly linear, then $M=0$, FGSM is optimal, the increase equals $\varepsilon\|g\|_1$, and the optimality gap is $0$. Curvature is the only reason FGSM can underperform or even fail to increase $L$.

**Slow derivation.**

1. **Feasibility of the FGSM step.** Let $g=\nabla L(x)\neq 0$ and $\delta_F=\varepsilon\,\mathrm{sign}(g)$. Each coordinate satisfies $|(\delta_F)_i|=\varepsilon|\mathrm{sign}(g_i)|\le\varepsilon$, so $\|\delta_F\|_\infty\le\varepsilon$. By the standing assumption $B_\infty(x,\varepsilon)\subseteq[0,1]^d$, the point $x+\delta_F$ stays inside the box, hence $\delta_F$ is feasible for $C=B_\infty(x,\varepsilon)\cap[0,1]^d$.

   *Why check feasibility first: the Taylor comparison only competes among feasible perturbations; $\varepsilon\,\mathrm{sign}(g)$ is the $\ell_\infty$-linear maximizer and it really does lie in the ball.*

2. **Taylor with controlled remainder on a convex segment.** Lagrange form: $$L(x+\delta)=L(x)+\langle g,\delta\rangle+\tfrac12\delta^\top\nabla^2 L(\xi)\delta$$ for some $\xi$ on the segment between $x$ and $x+\delta$. The $\ell_\infty$ ball $B_\infty(x,\varepsilon)$ is convex, so that whole segment stays inside the ball (where $\|\nabla^2 L\|_{2\to 2}\le M$ is assumed). Thus the absolute remainder is $\le\tfrac{M}{2}\|\delta\|_2^2$. Under $\|\delta\|_\infty\le\varepsilon$ we have $\|\delta\|_2^2\le d\varepsilon^2$, so the remainder is at most $\tfrac{M}{2}d\varepsilon^2$.

   *Why convexity matters: without it, the intermediate $\xi$ might leave the region where the Hessian bound holds. The $\ell_\infty$ ball being convex closes that gap.*

3. **FGSM increase and optimality gap.** For $\delta_F=\varepsilon\mathrm{sign}(g)$ one has $\langle g,\delta_F\rangle=\varepsilon\|g\|_1$. Therefore $$L(x+\delta_F)-L(x)\ge\varepsilon\|g\|_1-\tfrac{M}{2}d\varepsilon^2.$$
For any feasible $\delta$, $\langle g,\delta\rangle\le\varepsilon\|g\|_1$, hence $$L(x+\delta)-L(x)\le\varepsilon\|g\|_1+\tfrac{M}{2}d\varepsilon^2.$$ Apply to a maximizer $\delta^\star$ and subtract the FGSM lower bound: $$0\le L(x+\delta^\star)-L(x+\delta_F)\le Md\varepsilon^2.$$

   *Linear gain minus / plus worst-case curvature. The gap is $O(d\varepsilon^2)$ — small $\varepsilon$ makes the linear attack nearly optimal.*

4. **Sufficient vs necessary, with a counterexample.** A sufficient condition for a strict increase under FGSM is $\varepsilon\|g\|_1>\tfrac{M}{2}d\varepsilon^2$, i.e. $\|g\|_1>\tfrac{M}{2}d\varepsilon$: then the Taylor lower bound is already positive. It is not necessary. Counterexample in $d=1$: take $\varepsilon=1$, $g=1$, true Hessian $\kappa=-1$ along the segment (so the true increase is $1-\tfrac12=\tfrac12>0$), but only a loose curvature certificate $M=4$. Then $\|g\|_1=1\le \tfrac{M}{2}d\varepsilon=2$, so the sufficient condition fails, yet FGSM still strictly increases the loss. The remainder bound used $M$, not the smaller true curvature.

   *Sufficient means ``our estimate is positive''; the actual function can still increase when a pessimistic $M$ makes the estimate nonpositive.*

**Corner case.** If $g=0$, FGSM returns $\delta_F=0$ under the $\mathrm{sign}(0)=0$ convention and the linear gain term vanishes — the bounds become uninformative, which is why the handout assumes $g\neq 0$.

**Putting it together.** $\delta_F$ is feasible; $L(x+\delta_F)-L(x)\ge\varepsilon\|g\|_1-\tfrac{M}{2}d\varepsilon^2$ and $0\le L(x+\delta^\star)-L(x+\delta_F)\le Md\varepsilon^2$ (Taylor on the convex $\ell_\infty$ segment). Sufficient (not necessary) for a strict increase: $\|g\|_1>\tfrac{M}{2}d\varepsilon$.

### Part (2)

**Question.** Scalar $L(z)=1+10z-8z^2$ on $[0,1]$, $x^{(0)}=x=1/2$, $\alpha=\varepsilon=1/2$. Compute the first three PGD iterates and losses; find the true maximum; conclude whether FGSM must increase loss and whether more PGD steps must help.

*What is this asking?* A concrete concave quadratic where a large sign-step overshoots the peak. Numerics first, morals second.

**Warm-up / simple case.** Before iterating, note $L'(z)=10-16z$ and $L''(z)=-16<0$, so $L$ is strictly concave on $[0,1]$ with critical point at $z=10/16=5/8$.

**Slow derivation.**

1. **Identify the feasible set $C$.** Here $x=1/2$ and $\varepsilon=1/2$, so $B_\infty(x,\varepsilon)=[x-\varepsilon,x+\varepsilon]=[0,1]$. Intersecting with the domain box $[0,1]$ does nothing: $C=B_\infty(x,\varepsilon)\cap[0,1]=[0,1]$. PGD therefore projects onto $[0,1]$ by ordinary clipping: $$x^{(k+1)}=\Pi_{[0,1]}\bigl(x^{(k)}+\alpha\,\mathrm{sign}(L'(x^{(k)}))\bigr)$$ with $\alpha=\varepsilon=1/2$ and $x^{(0)}=1/2$.

   *Why spell out $C=[0,1]$ before projecting: the general template is $C=B_\infty(x,\varepsilon)\cap[0,1]^d$; in this scalar example the two constraints coincide, so clipping to $[0,1]$ is exactly $\Pi_C$.*

2. **First PGD step (FGSM).** At the start, $x^{(0)}=1/2$ and $L(1/2)=1+10\cdot\tfrac12-8\cdot\tfrac14=1+5-2=4$. Gradient $L'(1/2)=10-16\cdot\tfrac12=2>0$, so $$x^{(1)}=\Pi_{[0,1]}(1/2+1/2)=1,\qquad L(1)=1+10-8=3.$$ One-step FGSM decreased the loss ($4\to 3$).

   *The sign step jumped past the peak at $5/8$ all the way to the right endpoint.*

3. **Next two iterates.** Now $L'(1)=10-16=-6<0$, so $$x^{(2)}=\Pi_{[0,1]}(1-1/2)=1/2,\qquad L(1/2)=4.$$ The same ascent as the first step then gives $$x^{(3)}=\Pi_{[0,1]}(1/2+1/2)=1,\qquad L(1)=3.$$ So the first three PGD iterates are $x^{(1)}=1$, $x^{(2)}=1/2$, $x^{(3)}=1$ with losses $3,4,3$. The trajectory oscillates $1/2\leftrightarrow 1$ thereafter.

   *More steps do not improve the final iterate — they bounce. Keep the labeling as post-update iterates $(x^{(1)},x^{(2)},x^{(3)})$, not the initialization.*

4. **True maximum.** Set $L'=0$: $10-16z=0$ gives $z=5/8\in[0,1]=C$. Then $$L(5/8)=1+10\cdot\frac{5}{8}-8\cdot\frac{25}{64}=1+\frac{50}{8}-\frac{200}{64}=1+\frac{25}{4}-\frac{25}{8}=\frac{8}{8}+\frac{50}{8}-\frac{25}{8}=\frac{33}{8}.$$ Never visited by this PGD trajectory. Moral: FGSM need not increase loss; more PGD steps need not help; large $\alpha$ plus concavity causes overshoot.

   *The global max on $C$ is interior; sign-PGD with step $1/2$ cannot land on $5/8$.*

**Corner case.** If one chose a tiny step size $\alpha\ll 1$, PGD could climb toward $5/8$ instead of jumping to the boundary. The failure mode is about step size interacting with curvature, not about PGD being ``wrong'' as an algorithm family.

**Putting it together.** With $C=[0,1]$, the first three PGD iterates are $1,\,1/2,\,1$ with losses $3,4,3$; global max $33/8$ at $5/8$. FGSM can decrease loss; more PGD steps need not improve the final point.

### Part (3)

**Question.** Define the rule that returns the best iterate seen so far. Prove reported loss is nondecreasing along a trajectory. Using part (b), explain why this does not guarantee the global maximum. Does attack failure prove robustness on $C$?

*What is this asking?* Best-so-far bookkeeping fixes the ``last iterate got worse'' issue, but it cannot invent points the trajectory never visited. Attack failure is evidence about the adversary, not a certificate about the model.

**Warm-up / simple case.** In part (2), the raw iterates after updates have losses $3,4,3,\ldots$ while the initialization had loss $4$. Best-so-far reports $4,4,4,\ldots$ — monotone, yet still stuck below $33/8$.

**Slow derivation.**

1. **Best-iterate is monotone.** Define $L_{\mathrm{best}}^{(k)}=\max_{0\le j\le k} L(x^{(j)})$. Extending $k$ only enlarges the candidate set, so $L_{\mathrm{best}}^{(k+1)}\ge L_{\mathrm{best}}^{(k)}$.

   *This is purely set-theoretic — no property of $L$ or of PGD is required beyond evaluating the same trajectory.*

2. **Monotone does not mean globally optimal.** In part (2), the best value seen is $4<33/8$. Nondecreasing reported loss does not imply convergence to a global maximizer on $C$.

   *You only maximize over visited points; the peak at $5/8$ was never eligible.*

3. **Attack failure is not a robustness proof.** If an attack fails to find a misclassification, that only means this adversary with these hyperparameters failed. It is not a certificate that every point of $C$ is safe. Certificates need exhaustive search, convex relaxations, randomized smoothing, etc.

   *Absence of evidence from one attacker is not evidence of absence of adversarial examples.*

**Corner case.** Even an oracle that returns $\max_{z\in C}L(z)$ would certify loss increase, but not necessarily misclassification — a robust model can have higher loss inside $C$ without crossing the decision boundary.

**Putting it together.** Best-iterate loss is nondecreasing but need not reach the global max (part (b): $4<33/8$). Attack failure $\neq$ proof of robustness on $C$.

## Problem 5. Second-order optimization (15 points)

Near $x_0$, approximate $f$ by
$f(x)\approx f(x_0)+(x-x_0)^\top\nabla f(x_0)+\tfrac12(x-x_0)^\top H(x-x_0)$
with $H=\nabla^2 f(x_0)$.

### Part (1)

**Question.** Let $g=\nabla f(x_0)$ and consider $x=x_0-\varepsilon g$. Approximate $f(x_0-\varepsilon g)$ through the quadratic term.

*What is this asking?* Just substitute the gradient step into the given Taylor model and simplify. Keep terms through $\varepsilon^2$.

**Warm-up / simple case.** In 1D, $f(t)=\tfrac12 a t^2$ at $t_0$, with $g=a t_0$ and $H=a$. The step $t_0-\varepsilon g$ plugged into the exact quadratic (which equals its Taylor model) gives $f(t_0)-\varepsilon g^2+\tfrac12\varepsilon^2 a g^2$.

**Slow derivation.**

1. **Substitute the step.** Let $g=\nabla f(x_0)$ and set $x-x_0=-\varepsilon g$ in $$f(x)\approx f(x_0)+(x-x_0)^\top g+\tfrac12(x-x_0)^\top H(x-x_0).$$

   *The model is already quadratic; we are not re-deriving Taylor, only evaluating it along the GD ray.*

2. **Simplify.** This yields $$f(x_0-\varepsilon g)\approx f(x_0)-\varepsilon\|g\|_2^2+\tfrac12\varepsilon^2\,g^\top H g.$$

   *Linear term in $\varepsilon$ is the usual directional decrease; quadratic term encodes curvature along $g$.*

**Corner case.** If $g=0$ you are already at a stationary point and the model says $f$ is unchanged to first order, with second-order behavior governed by $H$ in other directions — but the GD step is then zero for every $\varepsilon$.

**Putting it together.** $f(x_0-\varepsilon g)\approx f(x_0)-\varepsilon\|g\|_2^2+\tfrac12\varepsilon^2\,g^\top Hg$.

### Part (2)

**Question.** If $g^\top Hg$ is negative or zero, how does changing $\varepsilon$ affect the approximate value? Why is learning-rate selection via this model unsuitable then?

*What is this asking?* The approximate value as a function of $\varepsilon$ is a parabola opening downward (or a straight line) when directional curvature is nonpositive. There is then no finite positive minimizer.

**Warm-up / simple case.** If $g^\top Hg=-4$ and $\|g\|_2^2=1$, the model is $f_0-\varepsilon-2\varepsilon^2$, which decreases without bound as $\varepsilon\to\infty$. Blindly ``optimizing $\varepsilon$'' would prescribe an infinite step.

**Slow derivation.**

1. **Negative curvature.** If $g^\top Hg<0$, the coefficient of $\varepsilon^2$ is negative, so as $\varepsilon\to\infty$ the approximate value $\to-\infty$. Increasing $\varepsilon$ always looks better to the model.

   *The local parabola opens downward along the gradient direction.*

2. **Zero curvature.** If $g^\top Hg=0$, the model decreases linearly in $\varepsilon$ with slope $-\|g\|_2^2<0$ (assuming $g\neq 0$), again with no quadratic floor.

   *Flat directional curvature means the quadratic model gives no reason to stop.*

3. **Why unsuitable.** In either case there is no finite minimizer over $\varepsilon>0$. Choosing a learning rate by minimizing this local model fails along flat or concave directions — use damping, trust regions, or a different step rule.

   *The model is locally useful only when the directional curvature is positive enough to create a bowl.*

**Corner case.** Negative $g^\top Hg$ can happen even if $H$ has some positive eigenvalues — what matters is curvature along $g$, not positive-definiteness of all of $H$.

**Putting it together.** When $g^\top Hg\le 0$ the model decreases without a finite $\varepsilon^\star$; $\varepsilon$-tuning from this approximation is unsuitable (use damping / trust regions).

### Part (3)

**Question.** If $g^\top Hg>0$, find the optimal learning rate $\varepsilon^\star$ for the approximation by differentiating in $\varepsilon$.

*What is this asking?* Now the model is a genuine upward-opening parabola in $\varepsilon$. Set the derivative to zero.

**Warm-up / simple case.** 1D bowl $f(t)=\tfrac12 a t^2$, $a>0$, at $t_0\neq 0$: $g=a t_0$, $H=a$, so $\varepsilon^\star=g^2/(H g^2)=1/a$. One step lands exactly at $0$ — Newton in 1D.

**Slow derivation.**

1. **Differentiate the model.** Let $\phi(\varepsilon)=f(x_0)-\varepsilon\|g\|_2^2+\tfrac12\varepsilon^2\,g^\top Hg$ with $g^\top Hg>0$. Then $\phi'(\varepsilon)=-\|g\|_2^2+\varepsilon\,g^\top Hg$.

   *Ordinary one-variable calculus on the quadratic model.*

2. **Critical point.** Set $\phi'=0$: $$\varepsilon^\star=\frac{\|g\|_2^2}{g^\top H g}.$$ Second derivative $\phi''=g^\top Hg>0$ confirms a minimum.

   *This is the exact minimizer of the quadratic model along the ray $x_0-\varepsilon g$.*

**Corner case.** If $g^\top Hg$ is positive but tiny, $\varepsilon^\star$ becomes huge — the formula can prescribe an aggressive step that leaves the region where the Taylor model is trustworthy. That is another reason trust regions appear in practice.

**Putting it together.** $\varepsilon^\star=\|g\|_2^2/(g^\top Hg)$.

### Part (4)

**Question.** Using $\varepsilon^\star$, explain when the optimal learning rate is largest and when it is smallest. Hint: expand $Hg$ in the eigenbasis of $H$.

*What is this asking?* Rewrite the denominator $g^\top Hg$ as a curvature-weighted energy of $g$. If $H\succ 0$ this energy sits between $\lambda_{\min}\|g\|_2^2$ and $\lambda_{\max}\|g\|_2^2$, which sandwiches $\varepsilon^\star$. Large curvature energy $\Rightarrow$ small step; small curvature energy $\Rightarrow$ large step.

**Warm-up / simple case.** If $g$ aligns with an eigenvector of eigenvalue $\lambda>0$, then $g^\top Hg=\lambda\|g\|_2^2$ and $\varepsilon^\star=1/\lambda$. Steep eigendirection $\Rightarrow$ tiny step; gentle eigendirection $\Rightarrow$ large step.

**Slow derivation.**

1. **Eigen-expansion.** Diagonalize $H=Q\Lambda Q^\top$ (Hessians are symmetric) and expand $g=\sum_i\alpha_i q_i$. Then $$g^\top Hg=\sum_i\lambda_i\alpha_i^2.$$

   *The denominator is a weighted average of eigenvalues with weights $\alpha_i^2$.*

2. **Sandwich when $H\succ 0$.** Assume $H$ is positive definite, with eigenvalues $0<\lambda_{\min}\le\cdots\le\lambda_{\max}$. Then $$\lambda_{\min}\|g\|_2^2\le g^\top Hg\le\lambda_{\max}\|g\|_2^2,$$ and dividing into $\|g\|_2^2$ reverses the inequalities:
$$\frac1{\lambda_{\max}}\;\le\;\varepsilon^\star=\frac{\|g\|_2^2}{g^\top Hg}\;\le\;\frac1{\lambda_{\min}}.$$
So the optimal rate is largest when $g$ lives mostly in small-eigenvalue directions (close to $1/\lambda_{\min}$) and smallest when $g$ aligns with large eigenvalues (close to $1/\lambda_{\max}$).

   *Same slogan as classical step-size lore: take shorter steps where the landscape bends faster. The sandwich makes ``largest / smallest'' quantitative.*

3. **What breaks if $H$ is indefinite.** If $H$ has a nonpositive eigenvalue, the story changes. Then $g^\top Hg$ can be $\le 0$ for some $g\neq 0$, in which case part (2) says there is no finite $\varepsilon^\star$ at all. Even when $g^\top Hg>0$, the lower bound $1/\lambda_{\max}$ need not be meaningful in the same way if $\lambda_{\min}\le 0$ (the upper bound $1/\lambda_{\min}$ would be nonpositive or undefined). Positive-definiteness is essential for $1/\lambda_{\max}\le\varepsilon^\star\le 1/\lambda_{\min}$.

   *Indefinite Hessians are exactly the flat / negative-curvature regime where tuning $\varepsilon$ from the quadratic model fails.*

**Corner case.** If $g$ has components in both tiny and huge positive eigenvalues, $\varepsilon^\star$ is a compromise — often too large for the steep components and too small for the flat ones. That tension is exactly why diagonal preconditioning / Adam-style adaptivity helps.

**Putting it together.** For $H\succ 0$, $1/\lambda_{\max}\le\varepsilon^\star\le 1/\lambda_{\min}$: large in flat directions, small in steep ones. The sandwich breaks if $H$ is indefinite.


---

## Appendix — Further stubs (FIXED packaging)

For each of Q1.1–Q5.4, a full export should end with a **Further** block pointing at:

- the matching lecture slide / guide section when one exists;
- a one-line optional deeper proof (e.g. full sub-Gaussian tail for P1.4; support-function form of Hölder for P3.1; Lagrange remainder for P4.1);
- a tiny practice echo (“recompute with …”).

This appendix marks the gap without rewriting all 19 bodies in-place overnight; treat it as required follow-up for a grade-complete walkthrough export.
