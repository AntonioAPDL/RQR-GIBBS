# Which samples admit a successful interval?

An estimator can fail for several reasons. The observations may span too little of the population, the count may force a particular interval, or the estimator may choose poorly within that span. The first limitation can be isolated exactly. This is an analysis for Stage 3. Priority in the literature has not been assessed.

## A sharp upper bound for intervals within the sample range

Let $n\ge 2$ observations be iid from a continuous law $F$ with interval support, strictly increasing continuous quantile $Q$ on $(0,1)$ and finite first moment $\mu$. Fix $0<c<1$ and $e\ge 0$. Write $P_F(I)$ for content and $D_F(I)=E_F[X\mid X\in I]-\mu$ for displacement. Let

$$
d_p(u)=\frac{1}{p}\int_u^{u+p}\{Q(v)-\mu\}\,dv,\qquad
[a,b]=\{0\le u\le1-c: |d_c(u)|\le e\}.
$$

The integral is continuous in its endpoints and strictly increasing as a fixed-length window moves to the right. The two extreme averages straddle zero strictly. Thus the set is a nonempty closed interval, possibly a singleton. The same argument applies with unbounded endpoints by integrability.

**Proposition.** Every rule whose reported connected interval $I$ lies within the sample range satisfies

$$
\Pr_F\{P_F(I)\ge c,\ |D_F(I)|\le e\}\ \le\
H_n=1-(1-b)^n-(a+c)^n+c^n-n(b-a)c^{n-1}.
$$

This is sharp over unrestricted rules allowed to know F and to place endpoints anywhere inside the range. Randomization cannot improve it. Abstention counts as a failure. The result does not impose the empirical count, nor does it cover intervals that extrapolate or use the full support as a fallback.

**Proof.** Let $U,V$ be the smallest and largest of the n probability ranks. A successful longer interval of mass $p\ge c$ contains a successful subinterval of mass c. Indeed, the left and right mass-c subintervals have means weakly below and above the longer interval's mean. Sliding the window between them attains the same mean by continuity. Hence feasibility in the observed span is equivalent to

$$
[U,V-c]\cap[a,b]\ne\varnothing
\ \Longleftrightarrow\ U\le b,\quad V\ge a+c,\quad V-U\ge c.
$$

On this event the law-informed rule can choose the start $\max(U,a)$ and return the quantile interval of mass c. Its endpoints need not be sample observations. Off this event no sample-bounded interval succeeds. The joint density of the extremes is $n(n-1)(v-u)^{n-2}$ on $0<u<v<1$. Integrating first over $v$ above $\max(a,u)+c$ gives

$$
\int_0^b n\left[(1-u)^{n-1}-(c+\max(a-u,0))^{n-1}\right]du.
$$

Split the second integral at a to obtain the formula. The feasibility event grows under adding observations, so the first n with $H_n\ge .95$ is a necessary sample size for any such procedure to reach .95 at this law. It is sufficient for the law-informed optimum only.

**Checks and consequences.**

- With all starts allowed, $a=0,b=1-c$, this is the usual range content probability $1-c^n-n(1-c)c^{n-1}$. The same formula applies when both extreme means at c meet the budget.
- At zero allowance $a=b=u_0$, feasibility reduces to bracketing the unique population mean-preserving mass-c interval. For intervals with both endpoints required to be observations, the probability of exact population mean preservation at positive content is **zero**. For any two distinct ordered ranks the joint law has a density, and at fixed left rank the conditional population average increases strictly with the right rank. Its zero set has two-dimensional measure zero by integration over the left rank. A finite union over pairs proves the assertion, even under selection. Exact fractional empirical balance is a different statement.
- The [probability for reporting the entire range](../smoke/README.md) integrates the actual mean of that range. It can lie strictly below $H_n$ because the optimal law-informed interval can trim. If a tight empirical count forces the range, use the actual range probability. For an extrapolating procedure one must analyze its own success event.

## Numerical checks and interpretation

Run `python results/envelope.py` from stage3. [Results](envelope.csv) use the twelve standardized article laws and allowance .10. For each design the program repeats the calculation at the mean-preserving singleton, at .10 and with no mean restriction. An alternative integral conditions on span p and uses the available length

$$
\left[\min(b,1-p)-\max(0,a+c-p)\right]_+.
$$

Agreement within $10^{-10}$, reflection invariance, nesting and the ordering relative to the 36 forced-range probabilities are checked. This verifies implementation of the formula. The law inputs and numerical root searches use the analytic partial moments checked in the [smoke study](../smoke/law_check.csv). Rounding in the output may print a probability extremely close to one as one.

| Design | Laws with ceiling below .95 | Laws with k=n and actual success below .95 |
|---|---:|---:|
| n=50, c=.90 | 10/12 | 12/12 |
| n=100, c=.90 | 2/12 | k=98 |
| n=100, c=.95 | 8/12 | 9/12 |
| n=500, c=.99 | 0/12 | 0/12 |
| Other five designs | 0/60 | k<n |

In total 20 of 108 ceilings are below .95. The count forces the range in 18 of those cells. The actual range fails the target in 21 forced cells. Thus **23 distinct cells** cannot achieve .95 with a sample-bounded procedure respecting the current count. At n=100 and c=.90, the inverse Gaussian and Weibull(.5) have ceilings .93492 and .93571 even though k=98 permits trimming. This is a lower bound on the number of infeasible designs, since the unconstrained ceiling ignores k when k<n.

For the lognormal with log SD 1.25 at c=.90, the .10 SD budget gives $a\approx .06840$ and $b=.10$. At n=50 the range succeeds with probability .67513, and even perfect knowledge of the law within the observed span can raise this only to .79018. The ceiling first reaches .95 at n=94. At n=500 it is essentially one, leaving room to improve the observed .8870. This illustration separates a limitation of the action space from the statistical difficulty of choosing a good interval.
