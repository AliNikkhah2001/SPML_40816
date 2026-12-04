# SPML 40816 — Homework 1 theoretical solutions

Solutions for Problems 1–5. Each part states what is asked, works a small example, derives the result step by step with the reason for each step, checks a corner case, and ends with the conclusion. Handout: `SPML-HW1-Theoretical.pdf` (due 6 Azar).

## Problem 1. Lipschitz constants and weight initialization (25 points)

Let $W\in\mathbb{R}^{m\times n}$ and consider the linear map $f_W(x)=Wx$ with Euclidean norms on both spaces. Write the rows of $W$ as $w_1^\top,\ldots,w_m^\top$ and its columns as $c_1,\ldots,c_n$. The Lipschitz constant is
$$L(W)=\sup_{x\neq y}\frac{\|Wx-Wy\|_2}{\|x-y\|_2}.$$

### Part (1)

**Question.** Prove that $L(W)=\|W\|_2=\sigma_{\max}(W)$, the largest singular value of $W$.

*What is being asked.* Three numbers have to be shown equal: the Lipschitz stretch of $x\mapsto Wx$, the operator (spectral) norm of $W$, and the largest singular value of $W$. The plan: rewrite the two-point definition as a one-vector ratio, recognize that ratio as $\|W\|_2$, and then connect it to singular values through the Gram matrix $W^\top W$.

**Warm-up.** Take the $1\times 1$ matrix $W=(3)$. Then $f(x)=3x$, so $|f(x)-f(y)|=3|x-y|$ and the supremum of the ratio is exactly $3$. Also $\|W\|_2=3$ and the only singular value is $3$. Already $L(W)=\|W\|_2=\sigma_{\max}(W)$ in the simplest possible case — the general argument is the same idea in higher dimension.

**Derivation.**

1. **Rewrite the two-point ratio as a one-vector ratio.** Start from $$L(W)=\sup_{x\neq y}\frac{\|Wx-Wy\|_2}{\|x-y\|_2}.$$ Set $v=x-y$. Every nonzero $v\in\mathbb{R}^n$ arises this way (pick any $y$ and set $x=y+v$). Linearity gives $Wx-Wy=Wv$, so $$L(W)=\sup_{v\neq 0}\frac{\|Wv\|_2}{\|v\|_2}.$$

   *Why rewrite: the Lipschitz definition talks about pairs of points, but for a linear map the stretch depends only on the displacement. This is exactly the definition of the induced operator norm.*

2. **Recognize the operator / spectral norm.** By definition, $$\|W\|_2:=\sup_{v\neq 0}\frac{\|Wv\|_2}{\|v\|_2}=\sup_{\|v\|_2=1}\|Wv\|_2.$$ So the previous display says $L(W)=\|W\|_2$ with no extra work.

   *Why this is not circular: the spectral norm is defined as that supremum. The problem is asking us to notice that Lipschitz for a linear map is the same object people call $\|W\|_2$.*

3. **Upper bound and matching equality via the Gram matrix.** Form $W^\top W\in\mathbb{R}^{n\times n}$. It is symmetric, because $(W^\top W)^\top=W^\top W$, and positive semidefinite, because $v^\top W^\top Wv=\|Wv\|_2^2\ge 0$ for every $v$. By the spectral theorem for real symmetric matrices it has an orthonormal eigenbasis $v_1,\ldots,v_n$ with eigenvalues $\sigma_1^2\ge\cdots\ge\sigma_r^2\ge 0$ (and zeros if needed). The numbers $\sigma_i\ge 0$ are the singular values of $W$; write $\sigma_{\max}(W)=\sigma_1$. For any unit vector $v=\sum_i \alpha_i v_i$ (so $\sum_i\alpha_i^2=1$),
$$\|Wv\|_2^2=v^\top W^\top W v=\sum_i\sigma_i^2\alpha_i^2\le\sigma_{\max}(W)^2\sum_i\alpha_i^2=\sigma_{\max}(W)^2.$$
Taking square roots, $\|Wv\|_2\le\sigma_{\max}(W)$ for every unit $v$, hence $$\|W\|_2=\sup_{\|v\|_2=1}\|Wv\|_2\le\sigma_{\max}(W).$$
For the matching lower bound, take the top right singular vector $v_1$ itself: $\|Wv_1\|_2^2=v_1^\top W^\top W v_1=\sigma_{\max}(W)^2$, so $\|Wv_1\|_2=\sigma_{\max}(W)$. Therefore the supremum is at least $\sigma_{\max}(W)$, and we get equality $$\|W\|_2=\sigma_{\max}(W).$$ Combined with steps 1--2, $L(W)=\|W\|_2=\sigma_{\max}(W)$.

   *Why both directions: the quadratic form only gives $\le$ for an arbitrary unit vector; to pin the operator norm exactly at $\sigma_{\max}$ you must also exhibit one vector (a top singular vector) that attains that stretch.*

**Corner case.** If $W=0$, then $L(W)=0=\|W\|_2=\sigma_{\max}(W)$. If $W$ has a nontrivial kernel, some singular values are zero, but $\sigma_{\max}$ can still be positive — Lipschitz cares only about the worst stretch, not about collapsing directions.

**Putting it together.** $L(W)=\|W\|_2=\sigma_{\max}(W)$.

### Part (2)

**Question.** Suppose $W=\sigma Q$ with $Q$ square orthogonal and $\sigma>0$. Show $L(W)=\sigma$. In particular orthogonal initialization gives $L(W)=1$. More generally show $L(W)=\sigma$ whenever $W^\top W=\sigma^2 I_n$.

*What is being asked.* Orthogonal matrices preserve Euclidean length, so they should have Lipschitz constant $1$. Scaling by $\sigma$ should scale that constant. The Gram condition $W^\top W=\sigma^2 I_n$ is the same statement without forcing $W$ to be square: every right singular value equals $\sigma$.

**Warm-up.** In $\mathbb{R}^2$, let $Q$ be rotation by $\theta$. Then $\|Qx\|_2=\|x\|_2$ for every $x$, so $L(Q)=1$. If $W=2Q$, every vector is stretched by exactly $2$, so $L(W)=2$. You can check $W^\top W=4I_2$.

**Derivation.**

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

*What is being asked.* This is a sandwich of easy-to-compute quantities around the spectral norm. Columns and rows give lower bounds; the Frobenius norm and the largest entry give upper bounds. Each inequality is proved separately from the definition $\|W\|_2=\sup_{\|v\|_2=1}\|Wv\|_2$, and then the inequalities are stacked.

**Warm-up.** Take $W=I_2$. Then each column has norm $1$, $\|W\|_2=1$, $\|W\|_F=\sqrt{2}$, and $\max|W_{ij}|=1$. The chain reads $1\le 1\le 1\le\sqrt{2}\le\sqrt{4}\cdot 1=2$, which checks out and already shows Frobenius can be strictly larger than spectral.

**Derivation.**

1. **Columns vs spectral.** The standard basis vector $e_j$ has $\|e_j\|_2=1$ and $We_j=c_j$. Since $\|W\|_2$ is the supremum of $\|Wv\|_2$ over unit vectors $v$, and $e_j$ is one such vector, $$\|c_j\|_2=\|We_j\|_2\le\|W\|_2.$$ This holds for every $j$, so $\max_j\|c_j\|_2\le\|W\|_2$.

   *Why $e_j$: the operator norm is the worst stretch over the whole unit sphere; evaluating at the $n$ basis vectors only can underestimate that worst stretch, never overestimate it.*

2. **Spectral vs Frobenius (no SVD needed).** Take any unit vector $v\in\mathbb{R}^n$. Write $Wv=\sum_{j=1}^n v_j c_j$ (the product $Wv$ is the combination of the columns with weights $v_j$). By the triangle inequality and then the Cauchy–Schwarz inequality in $\mathbb{R}^n$, $$\|Wv\|_2\le\sum_{j=1}^n|v_j|\,\|c_j\|_2\le\Bigl(\sum_{j=1}^n v_j^2\Bigr)^{1/2}\Bigl(\sum_{j=1}^n\|c_j\|_2^2\Bigr)^{1/2}=1\cdot\|W\|_F,$$ because $\sum_j\|c_j\|_2^2=\sum_{i,j}W_{ij}^2=\|W\|_F^2$. Taking the supremum over unit $v$ gives $\|W\|_2\le\|W\|_F$. (Equivalently, $\|W\|_F^2=\operatorname{tr}(W^\top W)=\sum_k\sigma_k(W)^2\ge\sigma_{\max}(W)^2$, since the trace of the symmetric matrix $W^\top W$ is the sum of its eigenvalues $\sigma_k^2$.)

   *Why this can be loose: if many singular values are comparable to $\sigma_{\max}$, the Frobenius norm is about $\sqrt{r}\,\sigma_{\max}$ while the spectral norm stays $\sigma_{\max}$.*

3. **Transpose invariance, then rows.** First, $$\|W\|_2=\sup_{\|u\|_2=1,\ \|v\|_2=1}u^\top Wv.$$ Proof: for unit $u,v$, Cauchy–Schwarz gives $u^\top Wv\le\|u\|_2\|Wv\|_2\le\|W\|_2$. Conversely, for a unit $v$ with $Wv\neq 0$, the unit vector $u=Wv/\|Wv\|_2$ gives $u^\top Wv=\|Wv\|_2$; taking the supremum over such $v$ recovers $\|W\|_2$ (if $W=0$ both sides are $0$). Now $u^\top Wv=v^\top W^\top u$ is a scalar, so the same supremum, read with the roles of $u$ and $v$ exchanged, is $\|W^\top\|_2$. Hence $\|W\|_2=\|W^\top\|_2$. The rows $w_i$ of $W$ are the columns of $W^\top$, so Step 1 applied to $W^\top$ gives $$\max_i\|w_i\|_2\le\|W^\top\|_2=\|W\|_2.$$

   *Why the bilinear form: it treats the input side and the output side symmetrically, so transpose invariance falls out without singular value decompositions.*

4. **Entries into the chain.** The entry $W_{ij}$ is one coordinate of the row $w_i$ and one coordinate of the column $c_j$. A single coordinate is at most the Euclidean norm of the vector, because $\|w_i\|_2^2=\sum_k W_{ik}^2\ge W_{ij}^2$. Hence $|W_{ij}|\le\|w_i\|_2$ and $|W_{ij}|\le\|c_j\|_2$, and therefore $$\max_{i,j}|W_{ij}|\le\max\Big\{\max_i\|w_i\|_2,\ \max_j\|c_j\|_2\Big\}\le\|W\|_2.$$ For the top of the chain, each of the $mn$ terms in $\|W\|_F^2=\sum_{i,j}W_{ij}^2$ is at most $\max_{a,b}W_{ab}^2$, so $\|W\|_F^2\le mn\max_{a,b}W_{ab}^2$ and $\|W\|_F\le\sqrt{mn}\,\max_{i,j}|W_{ij}|$.

   *Why both ends use the largest entry: the left end says no entry exceeds its row or column size; the right end says the Frobenius norm is at most $\sqrt{mn}$ times the largest entry.*

**Corner case.** Equality $\|W\|_2=\|W\|_F$ holds if and only if $W$ has rank at most $1$: from $\|W\|_F^2=\sum_k\sigma_k^2$ and $\|W\|_2^2=\sigma_1^2$, equality means $\sigma_k=0$ for all $k\ge 2$, i.e. at most one nonzero singular value, which is exactly rank $\le 1$. Equality $\max_j\|c_j\|_2=\|W\|_2$ can hold for higher rank, for example $W=\mathrm{diag}(3,1)$, where $\|c_1\|_2=3=\|W\|_2$.

**Putting it together.** $\displaystyle\max|W_{ij}|\le\max\big\{\max_i\|w_i\|_2,\max_j\|c_j\|_2\big\}\le\|W\|_2\le\|W\|_F\le\sqrt{mn}\,\max|W_{ij}|$.

### Part (4)

**Question.** Entries $W_{ij}\stackrel{\mathrm{iid}}{\sim}\mathcal{N}(0,\sigma^2)$. Using part (3), show that with probability at least $1-\delta$, $\|W\|_2\le\sigma\sqrt{mn}(1+\varepsilon)$ for $\varepsilon\asymp\sqrt{\log(1/\delta)/(mn)}$. Also show $\max_j\|c_j\|_2\gtrsim\sigma(\sqrt{m}+\sqrt{\log n})$ (up to a constant) with probability $1-\delta$ for $\delta$ not too small. Conclude that when $m\asymp n$ the simple bounds leave a $\sqrt{n}$ gap, and explain the init moral.

*What is being asked.* Part (3) gave a deterministic ladder. Now the matrix is Gaussian, so each rung becomes a high-probability statement. The upper bound comes from Gaussian concentration of the $1$-Lipschitz function $\|G\|_F$. The lower bound comes from independence of the columns, used twice: once through a column norm (a $\chi^2$ lower tail proved by a Chernoff argument) and once through the largest entry of the first row (a Gaussian tail lower bound proved from scratch). Then the two scales are compared when $m\asymp n$.

**Warm-up.** Suppose $m=n=1$ and $W=(w)$ with $w\sim\mathcal{N}(0,\sigma^2)$. Then $\|W\|_2=\|W\|_F=|w|$, so there is no gap at all. The gap appears only when many entries interact: the Frobenius norm adds up the energy of all $mn$ entries, while the spectral norm only measures the single most-stretched direction.

**Derivation.**

1. **Reduce to a standard Gaussian matrix.** Write $W=\sigma G$ with $G_{ij}\stackrel{\mathrm{iid}}{\sim}\mathcal{N}(0,1)$. Norms are positively homogeneous, so $\|W\|_2=\sigma\|G\|_2$ and $\|W\|_F=\sigma\|G\|_F$. Part (3) gives $\|G\|_2\le\|G\|_F$, so an upper tail bound on $\|G\|_F$ is automatically an upper tail bound on $\|G\|_2$.

   *Why this reduction: scaling out $\sigma$ turns every statement into a fact about standard Gaussians.*

2. **Upper bound: concentrate $\|G\|_F$.** View $G$ as a vector in $\mathbb{R}^{mn}$ with i.i.d. $\mathcal{N}(0,1)$ coordinates. The map $f(G)=\|G\|_F$ is the Euclidean norm on $\mathbb{R}^{mn}$, hence $1$-Lipschitz: $\bigl|\|A\|_F-\|B\|_F\bigr|\le\|A-B\|_F$ by the reverse triangle inequality. The Gaussian concentration inequality (Tsirelson–Ibragimov–Sudakov) states: if $Z\sim\mathcal{N}(0,I_N)$ and $f:\mathbb{R}^N\to\mathbb{R}$ is $1$-Lipschitz, then $\Pr\bigl(f(Z)\ge\mathbb{E}f(Z)+t\bigr)\le e^{-t^2/2}$ for every $t>0$. Next, $\mathbb{E}\|G\|_F\le\sqrt{\mathbb{E}\|G\|_F^2}=\sqrt{mn}$, because $\mathrm{Var}(\|G\|_F)=\mathbb{E}\|G\|_F^2-(\mathbb{E}\|G\|_F)^2\ge 0$ and $\mathbb{E}\|G\|_F^2=\sum_{i,j}\mathbb{E}G_{ij}^2=mn$. Therefore $$\Pr\bigl(\|G\|_F\ge\sqrt{mn}+t\bigr)\le\Pr\bigl(\|G\|_F\ge\mathbb{E}\|G\|_F+t\bigr)\le e^{-t^2/2}.$$ Put $t=\varepsilon\sqrt{mn}$ and choose $$\varepsilon=\sqrt{\frac{2\log(1/\delta)}{mn}},\qquad\text{so that}\qquad e^{-mn\varepsilon^2/2}=\delta.$$ With probability at least $1-\delta$, $$\|W\|_2\le\|W\|_F\le\sigma\sqrt{mn}\,(1+\varepsilon),\qquad\varepsilon=\sqrt{2\log(1/\delta)/(mn)}\asymp\sqrt{\log(1/\delta)/(mn)}.$$

   *Why Lipschitz concentration: the only property of $\|G\|_F$ used is that it is $1$-Lipschitz; the relative error $\varepsilon$ is $t/\sqrt{mn}$, which is why it shrinks like $1/\sqrt{mn}$.*

3. **Lower bound (i): one column already has norm of order $\sigma\sqrt{m}$.** Let $Q=\|c_j\|_2^2/\sigma^2=\sum_{i=1}^m g_i^2$ with $g_i$ i.i.d. $\mathcal{N}(0,1)$ (a $\chi^2_m$ variable). For $\lambda>0$, $\mathbb{E}e^{-\lambda g^2}=\int\frac{1}{\sqrt{2\pi}}e^{-(1+2\lambda)x^2/2}dx=(1+2\lambda)^{-1/2}$, so by independence $\mathbb{E}e^{-\lambda Q}=(1+2\lambda)^{-m/2}$. Markov's inequality applied to $e^{-\lambda Q}$ gives $$\Pr(Q\le m/2)=\Pr\bigl(e^{-\lambda Q}\ge e^{-\lambda m/2}\bigr)\le e^{\lambda m/2}(1+2\lambda)^{-m/2}.$$ Take $\lambda=1/2$: $$\Pr(Q\le m/2)\le\exp\Bigl(-m\bigl(\tfrac{\ln 2}{2}-\tfrac14\bigr)\Bigr)=e^{-c_0m},\qquad c_0=\tfrac{\ln 2}{2}-\tfrac14\approx 0.0966>0.$$ The columns are independent, so $$\Pr\Bigl(\max_j\|c_j\|_2\le\sigma\sqrt{m/2}\Bigr)=\prod_{j=1}^n\Pr\bigl(\|c_j\|_2\le\sigma\sqrt{m/2}\bigr)\le e^{-c_0mn}.$$

   *Why a Chernoff bound on the lower tail: it is the cleanest self-contained way to say that a sum of $m$ independent squares is unlikely to be less than half its mean; the constant $c_0$ comes out explicitly.*

4. **Lower bound (ii): the largest entry of the first row has size $\sigma\sqrt{\log n}$.** First a Gaussian tail lower bound. Let $\varphi(s)=e^{-s^2/2}/\sqrt{2\pi}$ and $h(s)=\int_s^\infty\varphi(t)\,dt-\frac{s}{1+s^2}\varphi(s)$. Using $\varphi'(s)=-s\varphi(s)$, $$h'(s)=-\varphi(s)\Bigl[1+\frac{1-s^2}{(1+s^2)^2}-\frac{s^2}{1+s^2}\Bigr]=-\frac{2\varphi(s)}{(1+s^2)^2}<0,$$ and $h(s)\to 0$ as $s\to\infty$. A decreasing function with limit $0$ is nonnegative, so $$\Pr(g>s)\ge\frac{s}{1+s^2}\varphi(s)\qquad(s>0).$$ Now let $n\ge 3$ and $s=\sqrt{\log n}\ge 1$. Then $\varphi(s)=1/\sqrt{2\pi n}$ and $\frac{s}{1+s^2}\ge\frac{1}{2s}$ (because $1+s^2\le 2s^2$), so $$\Pr(|g|>s)=2\Pr(g>s)\ge\frac{1}{s\sqrt{2\pi n}}.$$ The entries $W_{11},\ldots,W_{1n}$ are i.i.d. $\mathcal{N}(0,\sigma^2)$. Using independence and $1-u\le e^{-u}$, $$\Pr\Bigl(\max_j|W_{1j}|\le\sigma\sqrt{\log n}\Bigr)=\bigl(1-\Pr(|g|>s)\bigr)^n\le\exp\bigl(-n\Pr(|g|>s)\bigr)\le\exp\Bigl(-\sqrt{\frac{n}{2\pi\log n}}\Bigr).$$ Finally $|W_{1j}|\le\|c_j\|_2$ (an entry is at most the norm of its column), so $\max_j\|c_j\|_2\ge\max_j|W_{1j}|$.

   *Why $\sqrt{\log n}$: each entry exceeds $\sigma\sqrt{\log n}$ with probability about $1/\sqrt{n\log n}$, and there are $n$ independent tries, so about $\sqrt{n/\log n}$ of them succeed on average; the probability that none succeeds is exponentially small in that number.*

5. **Combine the two lower bounds.** By the union bound, with probability at least $1-e^{-c_0mn}-\exp\bigl(-\sqrt{n/(2\pi\log n)}\bigr)$ both events hold, $\max_j\|c_j\|_2>\sigma\sqrt{m/2}$ and $\max_j\|c_j\|_2>\sigma\sqrt{\log n}$. Using $\max(a,b)\ge\frac{a+b}{2}$, $$\|W\|_2\ge\max_j\|c_j\|_2\ge\frac{\sigma}{2}\Bigl(\sqrt{m/2}+\sqrt{\log n}\Bigr)\ge\frac{\sigma}{2\sqrt2}\bigl(\sqrt m+\sqrt{\log n}\bigr).$$ So the statement holds with probability $1-\delta$ for every $\delta\ge e^{-c_0mn}+\exp\bigl(-\sqrt{n/(2\pi\log n)}\bigr)$; this is the precise meaning of $\delta$ not too small. The first inequality is part (3).

   *Why $\max(a,b)\ge(a+b)/2$: it turns two separate lower bounds into one bound of the form $\sqrt m+\sqrt{\log n}$ at the price of the absolute constant $1/(2\sqrt2)$.*

6. **The $\sqrt n$ gap between the two bounds.** On the intersection of the events of Steps 2 and 5 (probability at least $1-\delta-e^{-c_0mn}-e^{-\sqrt{n/(2\pi\log n)}}$), $$\frac{\sigma}{2\sqrt2}\bigl(\sqrt m+\sqrt{\log n}\bigr)\le\max_j\|c_j\|_2\le\|W\|_2\le\|W\|_F\le\sigma\sqrt{mn}\,(1+\varepsilon).$$ Take $m=n$. Because $\log n\le n$, the lower bound is at most $\frac{\sigma}{2\sqrt2}\cdot 2\sqrt n=\frac{\sigma\sqrt n}{\sqrt2}$, while the upper bound is at least $\sigma n$. The ratio of upper to lower bound is therefore at least $\sqrt{2n}$: the elementary ladder leaves a gap of order $\sqrt n$. Init moral: if $\sigma$ is chosen so that the Frobenius heuristic gives $\sigma\sqrt{mn}\approx 1$, the true Lipschitz constant can be smaller by a factor of order $\sqrt n$; if $\sigma$ is chosen from the entry or column heuristic, the Frobenius bound can overestimate by the same factor. Neither elementary bound pins down $\|W\|_2$, which is why spectral control (orthogonal or scaled-isometry initialization, part (2)) is preferred.

   *For context only, not needed for the homework: the sharp random-matrix result $\mathbb{E}\|G\|_2\le\sqrt m+\sqrt n$ (Gordon's inequality) shows the truth sits near the lower end of the ladder.*

**Corner case.** If $m=1$, then $W$ is a single row, so it has rank $1$ and $\|W\|_2=\|W\|_F=\|w_1\|_2\approx\sigma\sqrt n$; there is no spectral–Frobenius gap. The gap in that case is between the truth $\sigma\sqrt n$ and the cheap lower bound $\max_j|W_{1j}|\approx\sigma\sqrt{\log n}$, which is loose by a factor $\sqrt{n/\log n}$. The square case $m\asymp n$ is the one where the upper end of the ladder (Frobenius) is also off.

**Putting it together.** With probability $\ge 1-\delta$: $\|W\|_2\le\sigma\sqrt{mn}(1+\varepsilon)$ with $\varepsilon=\sqrt{2\log(1/\delta)/(mn)}$. With probability $\ge 1-e^{-c_0mn}-e^{-\sqrt{n/(2\pi\log n)}}$ (for $n\ge 3$, $c_0=\frac{\ln2}{2}-\frac14$): $\|W\|_2\ge\max_j\|c_j\|_2\ge\frac{\sigma}{2\sqrt2}(\sqrt m+\sqrt{\log n})$. For $m=n$ the two bounds differ by a factor at least $\sqrt{2n}$, so initialization should control the spectral norm directly.

## Problem 2. High-dimensional geometry (20 points)

For $x\in\mathbb{R}^d$ and $1\le p<\infty$,
$\|x\|_p=(\sum_i|x_i|^p)^{1/p}$, and $\|x\|_\infty=\max_i|x_i|$.
Unit ball $B_p^d=\{x:\|x\|_p\le 1\}$.

### Part (1)

**Question.** Show that unit balls grow as $p$ increases: prove $B_p^d\subseteq B_q^d$ whenever $p<q$.

*What is being asked.* ``Balls grow'' means: if a vector already has $\ell_p$-norm at most $1$, then automatically its $\ell_q$-norm is also at most $1$ for larger $q$. Geometrically the diamond sits inside the disk inside the square.

**Warm-up.** In $\mathbb{R}^2$, take $x=(1,0)$. Then $\|x\|_1=\|x\|_2=\|x\|_\infty=1$, so $x$ lies on the boundary of every $B_p^2$. Now take $y=(1/2,1/2)$: $\|y\|_1=1$ so $y\in B_1^2$, while $\|y\|_2=1/\sqrt{2}<1$ so $y$ is deep inside $B_2^2$. The $\ell_1$ ball is the smallest.

**Derivation.**

1. **Coordinates of a unit $\ell_p$ vector cannot exceed $1$.** Take $x$ with $\|x\|_p\le 1$. If some $|x_k|>1$, then $\|x\|_p\ge|x_k|>1$, a contradiction. So every $|x_i|\le 1$.

   *Why this matters next: on $[0,1]$, raising to a higher power makes a number smaller.*

2. **Compare $p$-powers and $q$-powers.** Let $p<q<\infty$ and $|x_i|\le 1$ for all $i$. For $0\le a\le 1$ and $q>p$ we have $a^q=a^p\,a^{q-p}\le a^p$ because $a^{q-p}\le 1$. Hence $|x_i|^q\le|x_i|^p$ and, summing over coordinates, $$\sum_i|x_i|^q\le\sum_i|x_i|^p=\|x\|_p^p\le 1,$$ so $\|x\|_q\le 1$ and $x\in B_q^d$.

   *Why summing works: each term shrinks (or stays), so the whole sum shrinks, and taking $q$-th roots preserves the inequality $\le 1$.*

3. **The case $q=\infty$.** If $q=\infty$, then $\|x\|_\infty=\max_i|x_i|$ and Step 1 already shows $|x_i|\le 1$ for all $i$, so $\|x\|_\infty\le 1$ and $x\in B_\infty^d$.

   *Why a separate case: $\|x\|_\infty$ is not of the form $(\sum_i|x_i|^q)^{1/q}$, so the power comparison does not apply literally.*

4. **Finish the inclusion.** Since $x\in B_p^d$ was arbitrary, $B_p^d\subseteq B_q^d$.

   *Picture to keep: in 2D, diamond $\subset$ disk $\subset$ square.*

**Corner case.** The inclusion is for unit balls. Norms themselves go the other way: for a fixed $x$, $p<q$ implies $\|x\|_q\le\|x\|_p$. That is consistent — a smaller norm makes it easier to satisfy ``norm $\le 1$.''

**Putting it together.** $p<q\Rightarrow B_p^d\subseteq B_q^d$.

### Part (2)

**Question.** Find sharp lower and upper bounds on $\|x\|_2$ under $\|x\|_1=1$ and under $\|x\|_\infty=1$. Describe the attaining vectors and what each norm favors as a regularizer.

*What is being asked.* On each constraint set we need the closest and farthest points from the origin in Euclidean distance, together with the exact vectors that attain them. Those extremes tell which weight patterns an $\ell_1$ or an $\ell_\infty$ penalty makes cheap.

**Warm-up.** In $\mathbb{R}^2$ on $\|x\|_1=1$: the axis vector $(1,0)$ has $\|x\|_2=1$, while $(1/2,1/2)$ has $\|x\|_2=1/\sqrt{2}$. So Euclidean length ranges from $1/\sqrt{2}$ to $1$ on the diamond. On the square $\|x\|_\infty=1$, the face-center $(1,0)$ has length $1$ and the corner $(1,1)$ has length $\sqrt{2}$.

**Derivation.**

1. **Lower bound on the $\ell_1$ sphere and its equality case.** Let $\|x\|_1=1$. By Cauchy–Schwarz applied to the vectors $(|x_1|,\ldots,|x_d|)$ and $(1,\ldots,1)$, $$1=\sum_{i=1}^d1\cdot|x_i|\le\sqrt d\Bigl(\sum_i x_i^2\Bigr)^{1/2}=\sqrt d\,\|x\|_2,$$ so $\|x\|_2\ge d^{-1/2}$. Equality in Cauchy–Schwarz holds if and only if the two vectors are proportional, i.e. all $|x_i|$ are equal; with $\sum_i|x_i|=1$ this means $|x_i|=1/d$ for every $i$. The minimizers are exactly $x=\frac1d(\pm1,\ldots,\pm1)$, with any signs.

   *Why Cauchy–Schwarz: $\sum_i|x_i|$ is an inner product with the all-ones vector, whose Euclidean norm is $\sqrt d$.*

2. **Upper bound on the $\ell_1$ sphere and its equality case.** Expand the square: $$1=\Bigl(\sum_i|x_i|\Bigr)^2=\sum_i x_i^2+\sum_{i\neq k}|x_i|\,|x_k|\ge\sum_i x_i^2=\|x\|_2^2,$$ so $\|x\|_2\le 1$. Equality holds if and only if every cross term $|x_i||x_k|$ with $i\neq k$ vanishes, i.e. at most one coordinate is nonzero. With $\|x\|_1=1$ the maximizers are exactly $x=\pm e_i$.

   *Why expand the square: the cross terms are exactly what separates $\|x\|_1^2$ from $\|x\|_2^2$, and they are zero only for $1$-sparse vectors.*

3. **Both bounds on the $\ell_\infty$ sphere and their equality cases.** Let $\|x\|_\infty=1$, so $|x_k|=1$ for some $k$ and $|x_i|\le 1$ for all $i$. Lower bound: $\|x\|_2^2=x_k^2+\sum_{i\neq k}x_i^2\ge 1$, with equality if and only if $x_i=0$ for all $i\neq k$; the minimizers are exactly $\pm e_k$. Upper bound: $\|x\|_2^2=\sum_i x_i^2\le d$ because each $x_i^2\le 1$, with equality if and only if $|x_i|=1$ for every $i$; the maximizers are exactly the $2^d$ cube vertices $(\pm1,\ldots,\pm1)$.

   *Why $\sqrt d$: at most $d$ coordinates each contribute at most $1$ to the sum of squares.*

4. **What each norm favors as a regularizer.** By homogeneity, Steps 1–3 say that for every $x\neq 0$ $$\|x\|_2\le\|x\|_1\le\sqrt d\,\|x\|_2,\qquad\frac{\|x\|_2}{\sqrt d}\le\|x\|_\infty\le\|x\|_2.$$ Fix the Euclidean size $\|x\|_2=r$. The $\ell_1$ norm then takes its smallest possible value $r$ exactly at $1$-sparse vectors (Step 2), so an $\ell_1$ penalty is cheapest, at a given Euclidean size, for sparse weights; it favors sparsity. The $\ell_\infty$ norm takes its smallest possible value $r/\sqrt d$ exactly when all $|x_i|$ are equal (Step 3, scaled), so an $\ell_\infty$ penalty is cheapest for weights of equal magnitude; it favors spread-out, sign-like weights and punishes any single large coordinate.

   *Same geometry as adversarial budgets: an $\ell_\infty$ budget moves every coordinate a little; an $\ell_1$ budget concentrates on a few coordinates.*

**Corner case.** If $d=1$, both constraint sets collapse to $\{\pm 1\}$ and $\|x\|_2=1$ with no gap. The interesting spread appears only for $d\ge 2$.

**Putting it together.** $\|x\|_1=1\Rightarrow d^{-1/2}\le\|x\|_2\le 1$, minimum exactly at $\frac1d(\pm1,\ldots,\pm1)$, maximum exactly at $\pm e_i$. $\|x\|_\infty=1\Rightarrow 1\le\|x\|_2\le\sqrt d$, minimum exactly at $\pm e_k$, maximum exactly at $(\pm1,\ldots,\pm1)$. At fixed Euclidean size, $\ell_1$ is smallest for sparse vectors and $\ell_\infty$ is smallest for equal-magnitude vectors.

### Part (3)

**Question.** Show that most of the volume of the Euclidean unit ball $B_2^d$ is concentrated in a shell of thickness $1/d$ just inside its boundary.

*What is being asked.* High-dimensional balls are hollow: almost all volume sits near the skin. ``Thickness $1/d$'' means the shell $\{1-1/d\le\|x\|_2\le 1\}$. The goal is a statement for every dimension $d$, not only the $d\to\infty$ limit: show that the inner fraction $(1-1/d)^d$ is increasing and at most $1/e$, so the shell fraction is always at least $1-1/e$.

**Warm-up.** Volume of a radius-$r$ Euclidean ball scales like $r^d$. In $d=1$, the ``ball'' $[-1,1]$ has half its length outside $[-1/2,1/2]$, already a large edge fraction. As $d$ grows the effect sharpens dramatically because of the $r^d$ factor.

**Derivation.**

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

*What is being asked.* Same volume scaling as part (3), but now solve for the thickness that captures $99\%$ instead of the specific choice $\varepsilon=1/d$.

**Warm-up.** Need the inner ball of radius $1-\varepsilon$ to hold at most $1\%$ of the volume, i.e. $(1-\varepsilon)^d\le 0.01$. For $d=1$ this forces $\varepsilon\ge 0.99$ — almost the whole interval — which matches the intuition that 1D has no ``hollow shell'' phenomenon.

**Derivation.**

1. **Write the volume condition.** Require $1-(1-\varepsilon)^d\ge 0.99$, i.e. $(1-\varepsilon)^d\le 0.01$.

   *Outer shell volume fraction is one minus the inner scaled ball’s fraction.*

2. **Solve exactly.** Taking $d$-th roots: $1-\varepsilon\le 0.01^{1/d}$, so $\varepsilon\ge 1-0.01^{1/d}$.

   *This is exact for every $d$; no asymptotic needed yet.*

3. **A simple sufficient thickness and the large-$d$ behaviour.** For every real $u$, $1-u\le e^{-u}$: the function $k(u)=e^{-u}-1+u$ satisfies $k(0)=0$ and $k'(u)=1-e^{-u}$, which is negative for $u<0$ and positive for $u>0$, so $k\ge 0$. With $u=\varepsilon\in[0,1]$, $$(1-\varepsilon)^d\le e^{-\varepsilon d}\le 0.01\quad\text{whenever}\quad\varepsilon\ge\frac{\ln 100}{d}\approx\frac{4.605}{d}.$$ So $\varepsilon=\ln(100)/d$ is always enough. It is also asymptotically exact: $1-0.01^{1/d}=1-e^{-\ln(100)/d}$ and $e^{-a}=1-a+O(a^2)$ give $1-0.01^{1/d}=\frac{\ln 100}{d}+O(d^{-2})$. Numerically, for $d=100$ the exact threshold is $1-0.01^{1/100}\approx 0.04501$, slightly below $\ln(100)/100\approx 0.04605$.

   *Why $\ln 100$: capturing $99\%$ leaves $1\%=10^{-2}$ inside, and $\ln(1/0.01)=\ln 100$. The order is still $1/d$, with a larger constant than the $1/d$ shell of part (3).*

**Corner case.** As $d\to\infty$, even this $99\%$ shell thickness tends to $0$. Concentration near the sphere becomes arbitrarily sharp.

**Putting it together.** Exactly: $\varepsilon\ge 1-0.01^{1/d}$. Sufficient for every $d$: $\varepsilon\ge\ln(100)/d$, and the two agree to first order in $1/d$ (for $d=100$: $0.04501$ vs $0.04605$).

### Part (5)

**Question.** If $x$ is sampled uniformly from $B_2^d$, show $\mathbb{E}[\|x\|_2]=d/(d+1)$.

*What is being asked.* Uniform-in-the-ball is not uniform-in-radius. The density of the radius comes from shell volumes $\propto r^{d-1}\,dr$. Once that density is written, the expectation is a one-line integral.

**Warm-up.** For $d=1$, $B_2^1=[-1,1]$. Uniform on $[-1,1]$ gives CDF $\Pr(R\le r)=r$ for $R=|x|$, density $1$ on $[0,1]$, and $\mathbb{E}[R]=\int_0^1 r\,dr=1/2=1/(1+1)$. The formula already matches.

**Derivation.**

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

*What is being asked.* Logistic loss is monotone in the signed margin, so maximizing loss is minimizing margin. Minimizing a linear function over an $\ell_p$ ball is a dual-norm computation. FGSM should match the $L_\infty$ optimizer. Distance to the hyperplane is the geometric flip threshold.

**Warm-up.** Take $d=1$, $w=2$, $b=0$, $x=1$, $y=+1$. Then $m=2$. Under $|\delta|\le\varepsilon$ (both $\ell_2$ and $\ell_\infty$ agree in 1D), the worst margin is $2-2\varepsilon$, and max loss is $\log(1+e^{-2+2\varepsilon})$. The boundary is at $0$, so $r=|x|=1=m/|w|$.

**Derivation.**

1. **Loss vs margin.** Write $m(z)=y(w^\top z+b)$ and $m=m(x)>0$. The logistic loss $L(z,y)=\log(1+e^{-m(z)})$ is a strictly decreasing function of $m(z)$, because $u\mapsto\log(1+e^{-u})$ has derivative $-e^{-u}/(1+e^{-u})<0$. Hence maximizing $L(x+\delta,y)$ over a set of $\delta$ is the same as minimizing $m(x+\delta)=m+y\,w^\top\delta$ over that set.

   *Why monotone: a larger signed margin makes $e^{-m}$ smaller, so the log-loss smaller.*

2. **Hölder's inequality and the dual-norm attack.** Hölder's inequality for the dual pairs $(p,q)=(2,2)$ and $(\infty,1)$ reads $|w^\top\delta|\le\|w\|_q\|\delta\|_p$. For $(2,2)$ this is Cauchy–Schwarz. For $(\infty,1)$: $|w^\top\delta|\le\sum_i|w_i||\delta_i|\le\|\delta\|_\infty\sum_i|w_i|$. Therefore, for $\|\delta\|_p\le\varepsilon$, $$y\,w^\top\delta\ge-\|w\|_q\|\delta\|_p\ge-\varepsilon\|w\|_q.$$ The bound is attained: $$\delta^{(2)}=-\varepsilon y\frac{w}{\|w\|_2}:\ \ y\,w^\top\delta^{(2)}=-\varepsilon\|w\|_2,$$ $$\delta^{(\infty)}=-\varepsilon y\,\mathrm{sign}(w):\ \ y\,w^\top\delta^{(\infty)}=-\varepsilon\sum_i|w_i|=-\varepsilon\|w\|_1,$$ using $y^2=1$ and $w_i\,\mathrm{sign}(w_i)=|w_i|$; both are feasible since $\|\delta^{(2)}\|_2=\varepsilon$ and $\|\delta^{(\infty)}\|_\infty\le\varepsilon$. Hence $\min_{\|\delta\|_p\le\varepsilon}y\,w^\top\delta=-\varepsilon\|w\|_q$ (assume $w\neq 0$).

   *Why dual norms: the largest value of a linear function over the $\ell_p$ ball of radius $\varepsilon$ is $\varepsilon$ times the dual $\ell_q$ norm of its coefficient vector.*

3. **Plug into the loss.** The minimal margin over the ball is $m-\varepsilon\|w\|_q$, and by Step 1 $$\max_{\|\delta\|_p\le\varepsilon}L(x+\delta,y)=\log\bigl(1+\exp[-m+\varepsilon\|w\|_q]\bigr),$$ attained at $\delta^{(p)}$.

   *Exact, with no linearization: for a linear score the margin really is linear in $\delta$.*

4. **FGSM is exact for $L_\infty$.** Put $u=m(x)$. By the chain rule, $\nabla_xL=\frac{d}{du}\log(1+e^{-u})\cdot\nabla_x u=-\frac{e^{-u}}{1+e^{-u}}\cdot y\,w=-y\,\pi\,w$ with $\pi=\frac{e^{-m}}{1+e^{-m}}\in(0,1)$. Since $\pi>0$, $\mathrm{sign}(\nabla_xL)=-y\,\mathrm{sign}(w)$ coordinatewise, so the FGSM step $\varepsilon\,\mathrm{sign}(\nabla_xL)$ equals $\delta^{(\infty)}$. FGSM is therefore an exact maximizer of the logistic loss over $\|\delta\|_\infty\le\varepsilon$ for linear models.

   *Why the factor $\pi$ does not matter: $\mathrm{sign}$ ignores positive scaling.*

5. **Distance to the boundary.** Let $H=\{z:w^\top z+b=0\}$ and $r_p=\inf_{z\in H}\|z-x\|_p$. Since $y\in\{\pm1\}$ and $m=y(w^\top x+b)>0$, we have $w^\top x+b=ym$. For $z\in H$ and $\delta=z-x$: $w^\top\delta=-(w^\top x+b)=-ym$, so by Hölder $m=|w^\top\delta|\le\|w\|_q\|\delta\|_p$, i.e. $\|\delta\|_p\ge m/\|w\|_q$. The value is attained by $\delta=-\frac{m}{\|w\|_2^2}\,y\,w$ for $p=2$ and by $\delta=-\frac{m}{\|w\|_1}\,y\,\mathrm{sign}(w)$ for $p=\infty$: in both cases $w^\top\delta=-ym$, so $x+\delta\in H$, and $\|\delta\|_p=m/\|w\|_q$. Hence $r_p=m/\|w\|_q$. Comparing with the worst-case margin $m-\varepsilon\|w\|_q=\|w\|_q(r_p-\varepsilon)$ from Step 3: if $\varepsilon<r_p$, every perturbation in the ball keeps a strictly positive margin, so the label cannot change; if $\varepsilon=r_p$, the margin stays $\ge 0$ for every perturbation and equals $0$ at $\delta^{(p)}$, which puts $x+\delta^{(p)}$ on the boundary (a tie), never strictly on the wrong side; if $\varepsilon>r_p$, the margin at $\delta^{(p)}$ is strictly negative, so the predicted label flips.

   *Why $m/\|w\|_q$: reaching the boundary requires $y\,w^\top\delta=-m$, and the cheapest way to make a linear function equal $-m$ in $\ell_p$ norm costs $m/\|w\|_q$.*

**Corner case.** At $\varepsilon=r_p$ the score can be driven to exactly $0$ (a tie). Depending on how $\mathrm{sign}(0)$ is defined, that may or may not count as a ``flip,'' but the signed margin itself does not become negative unless $\varepsilon>r_p$. Treat boundary reachability separately from a strict label change.

**Putting it together.** $\max L=\log(1+e^{-m+\varepsilon\|w\|_q})$ with dual pair $(p,q)$; FGSM is $L_\infty$-optimal; $r_p=m/\|w\|_q$. For $\varepsilon=r_p$ the margin can hit $0$ (tie) but not go negative; strict flips need $\varepsilon>r_p$.

### Part (2)

**Question.** Rescale parameters to $(cw,cb)$ for $c>0$. Show predictions and distance to the boundary stay the same, while $\|\nabla_x L_c(x,y)\|_2\to 0$ as $c\to 0^+$ and as $c\to\infty$. What limitation does this reveal?

*What is being asked.* Positive rescaling does not move the decision hyperplane, so geometry is invariant. But logistic gradients depend on confidence, which does change with $c$. Gradient size can therefore look ``small'' without any robustness gain.

**Warm-up.** Keep $w=1$, $b=0$, $x=1$, $y=1$. Distance $r_2=1$ for every $c$. Write $\sigma(u)=1/(1+e^{-u})$ for the sigmoid. Then $\|\nabla_x L_c\|_2=c\|w\|_2\,\sigma(-c\cdot m)=c\,\sigma(-c)$. At $c=0.01$ this is tiny because $c$ is tiny; at $c=20$ it is tiny because $\sigma(-20)$ is exponentially small.

**Derivation.**

1. **Predictions invariant.** Replace $(w,b)$ by $(cw,cb)$ with $c>0$. Then $\mathrm{sign}(cw^\top x+cb)=\mathrm{sign}(w^\top x+b)$, so hard predictions are unchanged.

   *The zero level set of the score is the same hyperplane.*

2. **Geometric distance invariant.** New margin $m_c=c m$ and $\|cw\|_q=c\|w\|_q$, so $r_p=m_c/\|cw\|_q=m/\|w\|_q$ is unchanged.

   *Numerator and denominator scale identically.*

3. **Gradient vanishes at both extremes.** Let $\sigma(u)=1/(1+e^{-u})$. For parameters $(cw,cb)$ the signed margin at $x$ is $u=c\,m$, and the chain rule (as in part (1)) gives $\nabla_xL_c=-y\,\sigma(-cm)\,c\,w$, because $\frac{d}{du}\log(1+e^{-u})=-\sigma(-u)$ and $\nabla_x u=c\,y\,w$. Taking Euclidean norms, $$\|\nabla_xL_c\|_2=c\,\|w\|_2\,\sigma(-cm).$$ As $c\to 0^+$: $0<\sigma(-cm)<1$, so $0<c\|w\|_2\sigma(-cm)\le c\|w\|_2\to 0$. As $c\to\infty$ (with $m>0$): $\sigma(-t)=\frac{1}{1+e^{t}}\le e^{-t}$, and $e^{t}\ge t^2/2$ for $t\ge 0$ (two terms of the exponential series), so $$c\,\sigma(-cm)\le c\,e^{-cm}\le\frac{2c}{(cm)^2}=\frac{2}{c\,m^2}\to 0.$$ In both limits $\|\nabla_xL_c\|_2\to 0$.

   *Small $c$: everything is scaled down. Large $c$: the model is extremely confident, so logistic gradients saturate to zero. Writing the $\sigma(-c\cdot m)$ factor makes both limits visible in one formula.*

4. **Limitation.** $\|\nabla_x L\|$ can be driven to $0$ by reparameterization even though the decision boundary and $r_p$ never move. Gradient magnitude is not a measure of geometric robustness.

   *Moral for attack/defense metrics: look at margins / certified radii, not raw gradient norms.*

**Corner case.** If $m=0$ (already on the boundary), the $c\to\infty$ vanishing argument fails because confidence does not grow. The problem assumes $m>0$.

**Putting it together.** Predictions and $r_p$ are invariant under $(w,b)\mapsto(cw,cb)$; $\|\nabla_x L_c\|_2=c\|w\|_2\,\sigma(-c\cdot m)\to 0$ as $c\to 0^+$ and as $c\to\infty$. Gradient size $\neq$ robustness.

### Part (3)

**Question.** Two 1D examples $(1,1)$ and $(-1,-1)$, $b=0$, objective $F_\lambda(w)=\log(1+e^{-w})+\lambda w^2$. Prove the minimizer $w_\lambda$ is unique and positive and decreases in $\lambda$. Does shrinking $w$ increase distance to the boundary?

*What is being asked.* A one-dimensional convex problem about weight decay. Three facts about $w_\lambda$ are needed (unique, positive, decreasing in $\lambda$), each proved from the derivative. Then the question is whether a smaller $|w|$ means a larger distance to the boundary, or more robustness; for this homogeneous model it does neither.

**Warm-up.** Without regularization ($\lambda\to 0^+$), logistic wants $w\to+\infty$ on these perfectly separable points. With large $\lambda$, the quadratic dominates and $w_\lambda$ is forced near $0$. So $w_\lambda$ should decrease as $\lambda$ grows.

**Derivation.**

1. **Reduce to one term and differentiate.** For $(x,y)=(1,1)$ the margin is $yw x=w$; for $(-1,-1)$ it is $(-1)w(-1)=w$. Both examples contribute $\log(1+e^{-w})$, so the average loss is $\log(1+e^{-w})$ and $F_\lambda(w)=\log(1+e^{-w})+\lambda w^2$ with $\lambda>0$. Then $$F_\lambda'(w)=-\frac{e^{-w}}{1+e^{-w}}+2\lambda w=-\frac{1}{1+e^{w}}+2\lambda w,\qquad F_\lambda''(w)=\frac{e^{w}}{(1+e^{w})^2}+2\lambda>0.$$

   *Why one term: the two examples are mirror images, so they have the same margin for every $w$.*

2. **Existence, uniqueness and positivity.** $F_\lambda'$ is continuous and strictly increasing (because $F_\lambda''>0$). At $w=0$, $F_\lambda'(0)=-\tfrac12<0$. For $w\ge\frac{1}{2\lambda}$, $F_\lambda'(w)\ge 1-\frac{1}{1+e^w}>0$. By the intermediate value theorem $F_\lambda'$ has a root, and by strict monotonicity exactly one root $w_\lambda$, which lies in $(0,\frac{1}{2\lambda})$. Since $F_\lambda'<0$ to the left of $w_\lambda$ and $>0$ to the right, $F_\lambda$ decreases then increases, so $w_\lambda$ is the unique global minimizer, and $w_\lambda>0$.

   *Why not just convexity: strict convexity gives at most one minimizer; the sign change of $F_\lambda'$ is what proves that a minimizer exists.*

3. **$w_\lambda$ decreases in $\lambda$ (elementary proof).** Let $0<\lambda_1<\lambda_2$ and $w_1=w_{\lambda_1}>0$. Then $$F_{\lambda_2}'(w_1)=2\lambda_2w_1-\frac{1}{1+e^{w_1}}>2\lambda_1w_1-\frac{1}{1+e^{w_1}}=F_{\lambda_1}'(w_1)=0.$$ Since $F_{\lambda_2}'$ is strictly increasing and vanishes at $w_{\lambda_2}$, the inequality $F_{\lambda_2}'(w_1)>0$ forces $w_{\lambda_2}<w_1$. So $\lambda\mapsto w_\lambda$ is strictly decreasing.

   *Why this works: increasing $\lambda$ raises $F'$ at every positive $w$, which pushes its root to the left.*

4. **The same result by implicit differentiation.** Let $G(w,\lambda)=2\lambda w-h(w)$ with $h(w)=\frac{1}{1+e^{w}}$, so $G(w_\lambda,\lambda)=0$. Here $\partial_wG=2\lambda-h'(w)=2\lambda+\frac{e^{w}}{(1+e^{w})^2}>0$, so the implicit function theorem gives a differentiable $\lambda\mapsto w_\lambda$ with $$w'(\lambda)=-\frac{\partial_\lambda G}{\partial_wG}=-\frac{2w_\lambda}{2\lambda-h'(w_\lambda)}<0.$$

   *Why the sign is safe: $h'<0$ makes the denominator a sum of two positive terms.*

5. **Distance to the boundary and robustness do not improve.** With $b=0$ the boundary is $\{0\}$ for every $w>0$, and part (1) gives $r=m/|w|=w/w=1$ for both points, independent of $\lambda$. Under an attack $|\delta|\le\varepsilon$ the worst margin is $w-\varepsilon w=w(1-\varepsilon)$, so the label can be flipped exactly when $\varepsilon>1$ (a tie at $\varepsilon=1$), for every $w>0$. The worst-case loss $\log(1+e^{-w(1-\varepsilon)})$ is, for $\varepsilon<1$, a decreasing function of $w$; shrinking $w$ makes it larger. Weight decay leaves the robust radius unchanged and makes both the clean and the adversarial loss larger (less confident predictions).

   *For this homogeneous linear model, weight decay changes the parameterization, not the geometry; $L_2$ regularization is not automatic robustness.*

**Corner case.** If a bias $b$ were free and data were not centered through the origin, weight decay could interact with the intercept differently. Here $b=0$ is fixed and the two points are symmetric, so the geometry is scale-invariant.

**Putting it together.** $w_\lambda$ is the unique root of $2\lambda w=\frac{1}{1+e^{w}}$, lies in $(0,\frac{1}{2\lambda})$, and strictly decreases in $\lambda$ ($w'=-2w/(2\lambda-h'(w))<0$). The distance to the boundary stays $1$ and the flip threshold stays $\varepsilon=1$; shrinking $w$ does not buy robustness here.

## Problem 4. Theoretical analysis of FGSM and PGD attacks (20 points)

Input $x\in[0,1]^d$ with true label $y$, correctly classified. Loss $L(z)=\ell(f_\theta(z),y)$ for an untargeted attack. Feasible set $C=B_\infty(x,\varepsilon)\cap[0,1]^d$, projection $\Pi_C$. Convention $\mathrm{sign}(0)=0$.

### Part (1)

**Question.** Assume $B_\infty(x,\varepsilon)\subseteq[0,1]^d$, $L$ is $C^2$ near the ball, and $\|\nabla^2 L(z)\|_{2\to 2}\le M$. With $g=\nabla L(x)\neq 0$ and $\delta_F=\varepsilon\mathrm{sign}(g)$, prove $$L(x+\delta_F)-L(x)\ge\varepsilon\|g\|_1-\tfrac{M}{2}d\varepsilon^2,$$ and $$0\le L(x+\delta^\star)-L(x+\delta_F)\le Md\varepsilon^2.$$ Give a sufficient condition for FGSM to strictly increase the loss and say whether it is necessary.

*What is being asked.* FGSM maximizes the linear approximation of $L$. Taylor with remainder turns that into a real increase guarantee, minus a curvature penalty, and also bounds how far FGSM can be from a true maximizer.

**Warm-up.** If $L$ is exactly linear, then $M=0$, FGSM is optimal, the increase equals $\varepsilon\|g\|_1$, and the optimality gap is $0$. Curvature is the only reason FGSM can underperform or even fail to increase $L$.

**Derivation.**

1. **Feasibility of the FGSM step.** Let $g=\nabla L(x)\neq 0$ and $\delta_F=\varepsilon\,\mathrm{sign}(g)$. Each coordinate satisfies $|(\delta_F)_i|=\varepsilon|\mathrm{sign}(g_i)|\le\varepsilon$, so $\|\delta_F\|_\infty\le\varepsilon$. By the standing assumption $B_\infty(x,\varepsilon)\subseteq[0,1]^d$, the point $x+\delta_F$ stays inside the box, hence $\delta_F$ is feasible for $C=B_\infty(x,\varepsilon)\cap[0,1]^d$.

   *Why check feasibility first: the Taylor comparison only competes among feasible perturbations; $\varepsilon\,\mathrm{sign}(g)$ is the $\ell_\infty$-linear maximizer and it really does lie in the ball.*

2. **Taylor with controlled remainder on a convex segment.** Lagrange form: $$L(x+\delta)=L(x)+\langle g,\delta\rangle+\tfrac12\delta^\top\nabla^2 L(\xi)\delta$$ for some $\xi$ on the segment between $x$ and $x+\delta$. The $\ell_\infty$ ball $B_\infty(x,\varepsilon)$ is convex, so that whole segment stays inside the ball (where $\|\nabla^2 L\|_{2\to 2}\le M$ is assumed). Thus the absolute remainder is $\le\tfrac{M}{2}\|\delta\|_2^2$. Under $\|\delta\|_\infty\le\varepsilon$ we have $\|\delta\|_2^2\le d\varepsilon^2$, so the remainder is at most $\tfrac{M}{2}d\varepsilon^2$.

   *Why convexity matters: without it, the intermediate $\xi$ might leave the region where the Hessian bound holds. The $\ell_\infty$ ball being convex closes that gap.*

3. **FGSM increase and optimality gap.** For $\delta_F=\varepsilon\,\mathrm{sign}(g)$ one has $\langle g,\delta_F\rangle=\varepsilon\sum_i g_i\,\mathrm{sign}(g_i)=\varepsilon\sum_i|g_i|=\varepsilon\|g\|_1$, and $\|\delta_F\|_2^2\le d\varepsilon^2$. Step 2 therefore gives $$L(x+\delta_F)-L(x)\ge\varepsilon\|g\|_1-\tfrac{M}{2}d\varepsilon^2.$$ A maximizer $\delta^\star$ exists: the feasible set $\{\delta:\|\delta\|_\infty\le\varepsilon\}$ is closed and bounded, and $\delta\mapsto L(x+\delta)$ is continuous on it (Weierstrass). For any feasible $\delta$, Hölder gives $\langle g,\delta\rangle\le\|g\|_1\|\delta\|_\infty\le\varepsilon\|g\|_1$, so Step 2 gives $$L(x+\delta)-L(x)\le\varepsilon\|g\|_1+\tfrac{M}{2}d\varepsilon^2.$$ Apply this to $\delta^\star$ and subtract the FGSM lower bound: $$L(x+\delta^\star)-L(x+\delta_F)\le\Bigl(\varepsilon\|g\|_1+\tfrac{M}{2}d\varepsilon^2\Bigr)-\Bigl(\varepsilon\|g\|_1-\tfrac{M}{2}d\varepsilon^2\Bigr)=Md\varepsilon^2.$$ The left side is $\ge 0$ because $\delta_F$ is feasible and $\delta^\star$ maximizes over the feasible set.

   *Linear gain minus / plus worst-case curvature. The gap is $O(d\varepsilon^2)$ — small $\varepsilon$ makes the linear attack nearly optimal.*

4. **Sufficient but not necessary.** A sufficient condition for a strict increase is $\varepsilon\|g\|_1>\tfrac{M}{2}d\varepsilon^2$, i.e. $\|g\|_1>\tfrac{M}{2}d\varepsilon$: then the lower bound of Step 3 is positive. It is not necessary, even when $M$ is the sharpest possible constant. Counterexample: $d=1$, $x=\tfrac12$, $\varepsilon=\tfrac14$ (so $B_\infty(x,\varepsilon)=[\tfrac14,\tfrac34]\subseteq[0,1]$), and $L(z)=(z-x)+8(z-x)^2$. Then $g=L'(x)=1$, $L''\equiv 16$, so the smallest valid $M$ is $16$. The condition reads $1>\tfrac{16}{2}\cdot\tfrac14=2$, which is false. Yet $L(x+\delta_F)-L(x)=L(\tfrac34)-L(\tfrac12)=\tfrac14+8\cdot\tfrac1{16}=\tfrac34>0$. The bound fails because $M$ bounds $|L''|$, so it treats positive curvature (which helps the attack) as if it could be negative.

   *Sufficient means the Taylor estimate is already positive; the actual increase can be positive while the worst-case estimate is not. The exact necessary and sufficient condition is $L(x+\delta_F)>L(x)$ itself.*

**Corner case.** If $g=0$, FGSM returns $\delta_F=0$ under the $\mathrm{sign}(0)=0$ convention and the linear gain term vanishes — the bounds become uninformative, which is why the handout assumes $g\neq 0$.

**Putting it together.** $\delta_F$ is feasible; $L(x+\delta_F)-L(x)\ge\varepsilon\|g\|_1-\tfrac{M}{2}d\varepsilon^2$ and $0\le L(x+\delta^\star)-L(x+\delta_F)\le Md\varepsilon^2$ (Taylor on the convex $\ell_\infty$ segment). Sufficient (not necessary) for a strict increase: $\|g\|_1>\tfrac{M}{2}d\varepsilon$.

### Part (2)

**Question.** Scalar $L(z)=1+10z-8z^2$ on $[0,1]$, $x^{(0)}=x=1/2$, $\alpha=\varepsilon=1/2$. Compute the first three PGD iterates and losses; find the true maximum; conclude whether FGSM must increase loss and whether more PGD steps must help.

*What is being asked.* A concrete concave quadratic where a large sign-step overshoots the peak. Numerics first, morals second.

**Warm-up.** Before iterating, note $L'(z)=10-16z$ and $L''(z)=-16<0$, so $L$ is strictly concave on $[0,1]$ with critical point at $z=10/16=5/8$.

**Derivation.**

1. **Identify the feasible set $C$.** Here $x=1/2$ and $\varepsilon=1/2$, so $B_\infty(x,\varepsilon)=[x-\varepsilon,x+\varepsilon]=[0,1]$. Intersecting with the domain box $[0,1]$ does nothing: $C=B_\infty(x,\varepsilon)\cap[0,1]=[0,1]$. PGD therefore projects onto $[0,1]$ by ordinary clipping: $$x^{(k+1)}=\Pi_{[0,1]}\bigl(x^{(k)}+\alpha\,\mathrm{sign}(L'(x^{(k)}))\bigr)$$ with $\alpha=\varepsilon=1/2$ and $x^{(0)}=1/2$.

   *Why spell out $C=[0,1]$ before projecting: the general template is $C=B_\infty(x,\varepsilon)\cap[0,1]^d$; in this scalar example the two constraints coincide, so clipping to $[0,1]$ is exactly $\Pi_C$.*

2. **First PGD step (FGSM).** At the start, $x^{(0)}=1/2$ and $L(1/2)=1+10\cdot\tfrac12-8\cdot\tfrac14=1+5-2=4$. Gradient $L'(1/2)=10-16\cdot\tfrac12=2>0$, so $$x^{(1)}=\Pi_{[0,1]}(1/2+1/2)=1,\qquad L(1)=1+10-8=3.$$ One-step FGSM decreased the loss ($4\to 3$).

   *The sign step jumped past the peak at $5/8$ all the way to the right endpoint.*

3. **Next two iterates.** Now $L'(1)=10-16=-6<0$, so $$x^{(2)}=\Pi_{[0,1]}(1-1/2)=1/2,\qquad L(1/2)=4.$$ The same ascent as the first step then gives $$x^{(3)}=\Pi_{[0,1]}(1/2+1/2)=1,\qquad L(1)=3.$$ So the first three PGD iterates are $x^{(1)}=1$, $x^{(2)}=1/2$, $x^{(3)}=1$ with losses $3,4,3$. The trajectory oscillates $1/2\leftrightarrow 1$ thereafter.

   *More steps do not improve the final iterate — they bounce. Keep the labeling as post-update iterates $(x^{(1)},x^{(2)},x^{(3)})$, not the initialization.*

4. **True maximum.** Set $L'=0$: $10-16z=0$ gives $z=5/8\in[0,1]=C$. Then $$L(5/8)=1+10\cdot\frac{5}{8}-8\cdot\frac{25}{64}=1+\frac{50}{8}-\frac{200}{64}=1+\frac{25}{4}-\frac{25}{8}=\frac{8}{8}+\frac{50}{8}-\frac{25}{8}=\frac{33}{8}.$$ Never visited by this PGD trajectory. Moral: FGSM need not increase loss; more PGD steps need not help; large $\alpha$ plus concavity causes overshoot.

   *The global max on $C$ is interior; sign-PGD with step $1/2$ cannot land on $5/8$.*

5. **Link with part (a), and when a single step helps.** Here $d=1$, $|L''|\equiv 16$ so $M=16$, $\varepsilon=\tfrac12$, and $\|g\|_1=|L'(\tfrac12)|=2$. The part (a) lower bound is $\varepsilon\|g\|_1-\tfrac M2d\varepsilon^2=1-8\cdot\tfrac14=-1$, and the actual change is $L(1)-L(\tfrac12)=3-4=-1$: the bound is attained, because $L$ is a quadratic whose curvature is exactly $-M$ everywhere. The sufficient condition $\|g\|_1>\tfrac M2d\varepsilon$ reads $2>4$ and fails, consistent with the decrease. More generally, for any $z$ and step $a$, $$L(z+a)=1+10(z+a)-8(z+a)^2=L(z)+a(10-16z)-8a^2=L(z)+aL'(z)-8a^2,$$ so when $L'(z)>0$ a step of size $a>0$ increases the loss if and only if $0<a<L'(z)/8$. At $z=\tfrac12$ this means $a<\tfrac14$; the step $\alpha=\tfrac12$ is too large.

   *This shows the part (a) bound is tight in the worst case: for a concave quadratic, nothing better than the Taylor lower bound can be said.*

**Corner case.** If one chose a tiny step size $\alpha\ll 1$, PGD could climb toward $5/8$ instead of jumping to the boundary. The failure mode is about step size interacting with curvature, not about PGD being ``wrong'' as an algorithm family.

**Putting it together.** With $C=[0,1]$, the first three PGD iterates are $1,\,\tfrac12,\,1$ with losses $3,4,3$; the global maximum is $\tfrac{33}{8}$ at $\tfrac58$. FGSM decreased the loss by exactly the part (a) lower bound ($-1$); more PGD steps need not improve the final point; a step $a$ improves from $z$ iff $a<L'(z)/8$.

### Part (3)

**Question.** Define the rule that returns the best iterate seen so far. Prove reported loss is nondecreasing along a trajectory. Using part (b), explain why this does not guarantee the global maximum. Does attack failure prove robustness on $C$?

*What is being asked.* Best-so-far bookkeeping fixes the ``last iterate got worse'' issue, but it cannot invent points the trajectory never visited. Attack failure is evidence about the adversary, not a certificate about the model.

**Warm-up.** In part (2), the raw iterates after updates have losses $3,4,3,\ldots$ while the initialization had loss $4$. Best-so-far reports $4,4,4,\ldots$ — monotone, yet still stuck below $33/8$.

**Derivation.**

1. **Define the best-iterate rule and prove monotonicity.** Run PGD from $x^{(0)}=x\in C$ and, after $K$ steps, report $$\hat x_K=x^{(j_K)},\qquad j_K=\min\Bigl\{j\in\{0,\ldots,K\}:L(x^{(j)})=\max_{0\le i\le K}L(x^{(i)})\Bigr\},$$ with reported loss $\hat L_K=L(\hat x_K)=\max_{0\le i\le K}L(x^{(i)})$ (the smallest index breaks ties). Every iterate lies in $C$: $x^{(0)}=x\in C$ and each update ends with the projection $\Pi_C$, so $\hat x_K$ is a valid adversarial candidate. Monotonicity: $\{0,\ldots,K\}\subseteq\{0,\ldots,K+1\}$, and a maximum over a larger finite set is at least the maximum over a subset, so $\hat L_{K+1}\ge\hat L_K$.

   *Purely set-theoretic: no property of $L$ or of PGD is needed beyond evaluating the same trajectory.*

2. **Monotone does not mean globally optimal.** In part (2), the best value seen is $4<33/8$. Nondecreasing reported loss does not imply convergence to a global maximizer on $C$.

   *You only maximize over visited points; the peak at $5/8$ was never eligible.*

3. **Attack failure is not a robustness proof.** If a heuristic attack does not find a misclassified point in $C$, the only conclusion is that this attack, with these hyperparameters and starting point, did not find one. Part (b) shows a trajectory that never visits the true maximizer, so a misclassified point could exist that the attack never evaluates. A certificate must hold for every $z\in C$; it requires an exact search, a sound relaxation that upper-bounds the worst case, or a probabilistic certificate such as randomized smoothing.

   *Absence of evidence from one attacker is not evidence of absence of adversarial examples.*

**Corner case.** Exact global maximization can certify robustness when the objective encodes misclassification. With the margin loss $\ell(z)=\max_{k\neq y}f_k(z)-f_y(z)$, $\max_{z\in C}\ell(z)<0$ means no point in $C$ is misclassified. With cross-entropy, $\max_{z\in C}\bigl(-\log p_y(z)\bigr)<\log 2$ means $p_y(z)>\tfrac12$ on all of $C$, so $y$ is the predicted class everywhere in $C$. A large maximal cross-entropy alone does not prove a misclassification, since the loss can be high while $y$ still has the largest probability.

**Putting it together.** Best-iterate loss is nondecreasing but need not reach the global max (part (b): $4<33/8$). Attack failure $\neq$ proof of robustness on $C$.

## Problem 5. Second-order optimization (15 points)

Near $x_0$, approximate $f$ by
$f(x)\approx f(x_0)+(x-x_0)^\top\nabla f(x_0)+\tfrac12(x-x_0)^\top H(x-x_0)$
with $H=\nabla^2 f(x_0)$.

### Part (1)

**Question.** Let $g=\nabla f(x_0)$ and consider $x=x_0-\varepsilon g$. Approximate $f(x_0-\varepsilon g)$ through the quadratic term.

*What is being asked.* Just substitute the gradient step into the given Taylor model and simplify. Keep terms through $\varepsilon^2$.

**Warm-up.** In 1D, $f(t)=\tfrac12 a t^2$ at $t_0$, with $g=a t_0$ and $H=a$. The step $t_0-\varepsilon g$ plugged into the exact quadratic (which equals its Taylor model) gives $f(t_0)-\varepsilon g^2+\tfrac12\varepsilon^2 a g^2$.

**Derivation.**

1. **Substitute the step.** Let $g=\nabla f(x_0)$ and set $x-x_0=-\varepsilon g$ in $$f(x)\approx f(x_0)+(x-x_0)^\top g+\tfrac12(x-x_0)^\top H(x-x_0).$$

   *The model is already quadratic; we are not re-deriving Taylor, only evaluating it along the GD ray.*

2. **Simplify.** This yields $$f(x_0-\varepsilon g)\approx f(x_0)-\varepsilon\|g\|_2^2+\tfrac12\varepsilon^2\,g^\top H g.$$

   *Linear term in $\varepsilon$ is the usual directional decrease; quadratic term encodes curvature along $g$.*

**Corner case.** If $g=0$ you are already at a stationary point and the model says $f$ is unchanged to first order, with second-order behavior governed by $H$ in other directions — but the GD step is then zero for every $\varepsilon$.

**Putting it together.** $f(x_0-\varepsilon g)\approx f(x_0)-\varepsilon\|g\|_2^2+\tfrac12\varepsilon^2\,g^\top Hg$.

### Part (2)

**Question.** If $g^\top Hg$ is negative or zero, how does changing $\varepsilon$ affect the approximate value? Why is learning-rate selection via this model unsuitable then?

*What is being asked.* The approximate value as a function of $\varepsilon$ is a parabola opening downward (or a straight line) when directional curvature is nonpositive. There is then no finite positive minimizer.

**Warm-up.** If $g^\top Hg=-4$ and $\|g\|_2^2=1$, the model is $f_0-\varepsilon-2\varepsilon^2$, which decreases without bound as $\varepsilon\to\infty$. Blindly ``optimizing $\varepsilon$'' would prescribe an infinite step.

**Derivation.**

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

*What is being asked.* Now the model is a genuine upward-opening parabola in $\varepsilon$. Set the derivative to zero.

**Warm-up.** 1D bowl $f(t)=\tfrac12 a t^2$, $a>0$, at $t_0\neq 0$: $g=a t_0$, $H=a$, so $\varepsilon^\star=g^2/(H g^2)=1/a$. One step lands exactly at $0$ — Newton in 1D.

**Derivation.**

1. **Differentiate the model.** Let $\phi(\varepsilon)=f(x_0)-\varepsilon\|g\|_2^2+\tfrac12\varepsilon^2\,g^\top Hg$ with $g^\top Hg>0$. Then $\phi'(\varepsilon)=-\|g\|_2^2+\varepsilon\,g^\top Hg$.

   *Ordinary one-variable calculus on the quadratic model.*

2. **Critical point.** Set $\phi'=0$: $$\varepsilon^\star=\frac{\|g\|_2^2}{g^\top H g}.$$ Second derivative $\phi''=g^\top Hg>0$ confirms a minimum.

   *This is the exact minimizer of the quadratic model along the ray $x_0-\varepsilon g$.*

**Corner case.** If $g^\top Hg$ is positive but tiny, $\varepsilon^\star$ becomes huge — the formula can prescribe an aggressive step that leaves the region where the Taylor model is trustworthy. That is another reason trust regions appear in practice.

**Putting it together.** $\varepsilon^\star=\|g\|_2^2/(g^\top Hg)$.

### Part (4)

**Question.** Using $\varepsilon^\star$, explain when the optimal learning rate is largest and when it is smallest. Hint: expand $Hg$ in the eigenbasis of $H$.

*What is being asked.* Rewrite the denominator $g^\top Hg$ as a curvature-weighted energy of $g$. If $H\succ 0$ this energy sits between $\lambda_{\min}\|g\|_2^2$ and $\lambda_{\max}\|g\|_2^2$, which sandwiches $\varepsilon^\star$. Large curvature energy $\Rightarrow$ small step; small curvature energy $\Rightarrow$ large step.

**Warm-up.** If $g$ aligns with an eigenvector of eigenvalue $\lambda>0$, then $g^\top Hg=\lambda\|g\|_2^2$ and $\varepsilon^\star=1/\lambda$. Steep eigendirection $\Rightarrow$ tiny step; gentle eigendirection $\Rightarrow$ large step.

**Derivation.**

1. **Eigen-expansion.** Diagonalize $H=Q\Lambda Q^\top$ (Hessians are symmetric) and expand $g=\sum_i\alpha_i q_i$. Then $$g^\top Hg=\sum_i\lambda_i\alpha_i^2.$$

   *The denominator is a weighted average of eigenvalues with weights $\alpha_i^2$.*

2. **Sandwich when $H\succ 0$.** Assume $H$ is positive definite, with eigenvalues $0<\lambda_{\min}\le\cdots\le\lambda_{\max}$. Then $$\lambda_{\min}\|g\|_2^2\le g^\top Hg\le\lambda_{\max}\|g\|_2^2,$$ and dividing into $\|g\|_2^2$ reverses the inequalities:
$$\frac1{\lambda_{\max}}\;\le\;\varepsilon^\star=\frac{\|g\|_2^2}{g^\top Hg}\;\le\;\frac1{\lambda_{\min}}.$$
So the optimal rate is largest when $g$ lives mostly in small-eigenvalue directions (close to $1/\lambda_{\min}$) and smallest when $g$ aligns with large eigenvalues (close to $1/\lambda_{\max}$).

   *Same slogan as classical step-size lore: take shorter steps where the landscape bends faster. The sandwich makes ``largest / smallest'' quantitative.*

3. **What changes if $H$ is not positive definite.** Suppose only $g^\top Hg>0$ is assumed (so $\varepsilon^\star$ exists), while $H$ may have eigenvalues $\le 0$. The lower bound survives: $g^\top Hg=\sum_i\lambda_i\alpha_i^2\le\lambda_{\max}\sum_i\alpha_i^2=\lambda_{\max}\|g\|_2^2$, and $\lambda_{\max}>0$ because $g^\top Hg>0$; hence $\varepsilon^\star\ge 1/\lambda_{\max}$ still holds. The upper bound fails: if $\lambda_{\min}\le 0$ then $1/\lambda_{\min}$ is undefined or negative, and $\varepsilon^\star$ can be arbitrarily large, since $g^\top Hg$ can be any small positive number when $g$ mixes positive- and negative-curvature directions. Example: $H=\mathrm{diag}(1,-1)$ and $g=(1,t)$ with $0<t<1$ give $g^\top Hg=1-t^2$ and $\varepsilon^\star=\frac{1+t^2}{1-t^2}\to\infty$ as $t\to 1$. If $g^\top Hg\le 0$, part (2) applies and no finite $\varepsilon^\star$ exists.

   *Indefinite Hessians are exactly the negative-curvature regime where tuning $\varepsilon$ from the quadratic model fails.*

**Corner case.** If $g$ has components in both tiny and huge positive eigenvalues, $\varepsilon^\star$ is a compromise — often too large for the steep components and too small for the flat ones. That tension is exactly why diagonal preconditioning / Adam-style adaptivity helps.

**Putting it together.** For $H\succ 0$: $1/\lambda_{\max}\le\varepsilon^\star\le 1/\lambda_{\min}$, large when $g$ lies in flat directions and small when it lies in steep ones. If $H$ is indefinite but $g^\top Hg>0$, only $\varepsilon^\star\ge 1/\lambda_{\max}$ remains and $\varepsilon^\star$ is unbounded above.
