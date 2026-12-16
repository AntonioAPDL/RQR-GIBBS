# A finite family in which knowing the population changes feasibility

[Locked design](protocol.md) · [Classification bound](classification.py) · [Simulation](witness.py) · [Fresh estimates](verification.csv) · [Checks](check.py)

Consider seven smooth populations with the same absolute tolerance, $c=.90$, $\gamma=.95$, $n=200000$ and scan count $k=180347$. There is an analytical upper bound of **.948392757** on the worst-population reliability of any shared interval rule returning at most $k+1$ observations. This includes every randomized selector on the MTI profile. For each population individually, two witnesses on that profile give a simultaneous **Monte Carlo lower confidence limit of at least .96172766** on the probability of an available success. The error allocation for these seven lower limits is .015. The two sides of the comparison have different evidentiary status. No simulation is required for the upper bound.

This example isolates an information limitation. It uses sharply concentrated components and a large sample size to establish separation in a specific setting. Its numerical values should not be extrapolated to the lognormal or bounded-match studies.

## 1. Construction

Let $f$ be proportional to $\exp[-1/(1-u^2)]$ for $|u|<1$ and zero elsewhere. A component at $b$ with radius $d$ means $b+dU$ with density $f$ for $U$. Set
$$
 a=.073,\qquad p=.023,\qquad \Delta=.0012675,\qquad
 \eta=10^{-14},\qquad j\in\{-3,-2,-1,0,1,2,3\}.
$$
With probability $\eta$ draw a bridge component at zero with radius 2. Otherwise draw one of the four components at $-1,-a,a,1$, in that order, with probabilities
$$
 (p-j\Delta)/2,\quad (1-p)/2,\quad (1-p)/2,\quad (p+j\Delta)/2.
$$
The radius at $-a$ is $d_L=10^{-24}$, the other three have radius $d=10^{-10}$. Call the inner pair the shoulders and the outer pair the tails. Draw iid under a single index $j$. The law $F_j$ has mean $\mu_j=(1-\eta)j\Delta$. The equal shoulder weights and near-point components make displacement especially sensitive to the imbalance of the two tail counts. The unequal shoulder radii force width to favor a predictable direction.

Every density is smooth and positive on $(-2,2)$. These are bounded smooth exponential tilts of $F_0$ at the specified sample size. Indeed $\sqrt n\log(dF_j/dF_0)$ extends smoothly by zero outside the main bumps. Center it under $F_0$ and normalize the exponential. This does not claim a linear one-parameter exponential family or an asymptotic result obtained by varying n with the laws held fixed.

### The tolerance

If an interval $I$ has $.90\le P_j(I)=q\le q_*:=.91574$ and intersects the right tail bump in positive mass, then it must contain the whole right shoulder. Its mass forces it to reach the left shoulder. It cannot also include the left tail, since the two whole shoulders exceed $q_*$. The right shoulder supplies $(1-\eta)(1-p)/2$ mass. At worst the remainder apart from the bridge lies at $-a-d$, and the bridge has mass at most $\eta$ in $[-2,2]$. Hence
$$
 E_j[Y\mid I]\ \ge\
 a\,\frac{(1-\eta)(1-p)-q_*}{q_*}-10^{-8}
 > 3\Delta+.0006337371 .
$$
The reflected estimate holds for a left tail because either shoulder has radius at most $d$. This proves an exclusion for any tolerance below the displayed margin.

At $j=0$ the MPI $I_0$ of mass .90 therefore contains no tail mass. Its two shoulder contributions each differ from .45 by less than $10^{-8}$, by zero first moment, total mass and the component radii. Its endpoints cut the interior of the shoulders. The left density at the cut is much larger than the right one. Indeed each cut has component probabilities above .05 on each side, hence $f$ there is at least $.05/2$ by unimodality on $[-1,1]$. Also $\sup f\le\exp(1/3)<1.5$ by integrating over $[-1/2,1/2]$ in the normalizer. Rescaling by the two radii gives the claim even after adding the bridge. Thus the width derivative in the left rank is strictly positive at the MPI.

Let $v^2=E_0[Y^2(1_{I_0}/c-1)^2]$. Replacing all main-component values by their centers changes their squares by at most $3d$. The bridge contributes at most $4\eta$. In $I_0$ the retained shoulder mass is within $\eta$ of .90. Applying these estimates to the total and retained second moments gives
$$
 |v^2-\{p+(1/9-p)a^2\}|<10^{-9}.
$$
In particular $e=1.85v/\sqrt n$ lies between $e_-=.0006337369$ and $e_+=.0006337371$. This one e is used for **all seven** laws. The retained population mean of any interval missing both tail bumps is identical under all laws. Since $(1-\eta)\Delta>2e_+$, such an interval can satisfy the displacement requirement for at most one j.

## 2. Analytical upper bound without the law index

Let $P_n$ be the empirical measure. The [two-sided DKW inequality](https://doi.org/10.1214/aop/1176990746) at .007 bounds the probability of a CDF discrepancy above .007 by $2\exp(-19.6)<10^{-8}$. Off this exceptional event, any interval containing at most $k+1$ observations has
$$
 P_j(I)\le (k+1)/n+.014=.91574 .
$$
This holds simultaneously, including at data-dependent endpoints by taking the appropriate one-sided limits. By Section 1 a successful output must miss both tails and its mean then identifies j. A decoder can assign that index whenever it exists and use an arbitrary index otherwise. Outside the DKW exception, every success implies correct classification. The reduction applies to randomized decisions too.

Use the equal prior on j. The worst reliability is bounded above by the average, itself bounded by the best classification probability plus $10^{-8}$. Give the decoder every latent component label. A bridge occurs among the observations with probability at most $n\eta=2\cdot10^{-9}$, which we charge as a success. Conditional on no bridge, the number of tails $T$ is binomial with parameters $n,p$, independent of j. Given $T=t$, the number of right tails has probability mass $b_j(x;t)$ of the binomial with parameters $t,(p+j\Delta)/(2p)$. All remaining data, conditional on these counts, have the same distribution under each j.

For each $x$, choose a maximizing j. For each adjacent pair of index values, the smaller mass is bounded by the mass of the member farther from that maximizer. Summing these inequalities gives
$$
 L(t)=\frac17\sum_{j=-3}^{2}\sum_{x=0}^t
   \min\{b_j(x;t),b_{j+1}(x;t)\}
 \ \le\ 1-\frac17\sum_{x=0}^t\max_j b_j(x;t).
$$
The right side is the Bayes error. It is nonincreasing in t since an extra sign can always be ignored. Partition $4000<T\le5200$ into bins $(u-20,u]$ of width 20, assign the lower error bound $L(u)$ in each bin and use zero elsewhere. The resulting unconditional error lower bound is
$$
 \sum_u P(u-20<T\le u)L(u)\ \ge\ .05160725569454 .
$$
All terms are nonnegative. The [calculation](classification.py) rounds **down** every factor, multiplication, addition and division at decimal precision 32. For probabilities $x/(x+y)$ the integers x and y are exact. It starts each row with the product of t copies of a lower bound on $y/(x+y)$, then multiplies by $(t-i)x/((i+1)y)$ to advance from i to $i+1$. Taking a minimum preserves lower bounds. Subtract the resulting lower bound from one and add the two exceptional probabilities by rational arithmetic to obtain the announced upper bound. The interval procedure never has to be computed for this direction.

## 3. Lower bounds on law-informed capacity

Condition on no bridge draws. Let $t_L,l,r,t_R$ count the four main components from left to right. There is no need to generate an array of 200,000 responses. Conditional on the counts we need only two order statistics from each shoulder. This avoids rounding tiny real spacings to ties.

For a zero-based starting rank i whose k-block begins in the left shoulder and ends in the right, the displacement obtained by replacing responses by their component centers is
$$
 m_i-\bar x_*=
 a\{1-2(l+t_L-i)/k\}
 - \{t_R-t_L+a(r-l)\}/n .
$$
Its difference from the actual empirical displacement is at most $2d$. Use the first i with centered displacement at least $-e_-+10^{-7}$ and the last i with centered displacement at most $-10^{-7}$, extending the linear formula to all i for this calculation. Reject the entire draw for the lower bound if ranks are invalid or if either shoulder count is less than $n-k+1$. The code also verifies the centered displacements lie strictly between $-e_-+10^{-8}$ and $-10^{-8}$. Thus each chosen block has strictly negative actual displacement with absolute value less than e.

### Why the two blocks are winners

At the absolute empirical displacement of one of these two blocks, every earlier starting k-block is ineligible by strict monotonicity of block means. Every later allowed starting observation lies in the left shoulder because $l\ge n-k+1$. Its movement is at most $2d_L$. If the next right endpoint moves more than $2d_L$, all later blocks are wider. When there is no later block or the next right endpoint is in the tail, this condition is automatic. By the fractional [whole-block equivalence](../../stage2/empirical.md), the eligible winner is then on the exact profile. This argument only uses the existence of the block at its own budget. An analyst need not infer the latent component counts from the observations for the existence claim.

Conditional on the counts, each selected right rank is fixed. The spacing to its next neighbor, on the conditional uniform scale, has law $\mathrm{Beta}(1,r)$ if that neighbor is in the shoulder. A physical gap at most $2d_L$ implies a uniform gap at most $3d_L/d$ by the density bound. The bad probability for either check is at most $6r d_L/d$ after a union bound. Averaging over the counts, the total loss from spacings and bridges is at most
$$
 6n(1-p)d_L/(2d)+n\eta < 10^{-8}.
$$
We need no independence between the two spacing events and the success indicators.

### Scoring and simulation precision

Within the left and right components the one-based endpoint ranks are $i-t_L+1$ and $i+k-t_L-l$. For ranks $u_1<u_2$ among m observations, generate the two ordered uniforms from cumulative normalized independent gammas of shapes $u_1,u_2-u_1,m+1-u_2$. Invalid draws are failures. Denote the resulting conditional CDF values of a candidate's endpoints by $U_L,U_R$. Put
$$
 q_L=(1-p)(1-U_L)/2,\quad q_R=(1-p)U_R/2,\quad
 q=q_L+q_R,\quad s=a(q_R-q_L).
$$
The true population mass is within $\eta$ of q and the centered first moment within $d+6\eta$ of $s-j\Delta q$. The simulation requires both
$$
 q\ge .90+10^{-8},\qquad
 |s-j\Delta q|\le e_-q-10^{-8}.
$$
Thus any unresolved comparison within the guard counts against the witness. The diagnostic column “ambiguous” uses **twice** this distance from either unguarded cutoff, on either candidate, to count near-boundary draws. It includes comparisons beyond the inner guard with resolved signs. One failing candidate does not eliminate a separate certified witness. The margins bound the analytical component approximations and leave room for floating-point arithmetic. As usual the statistical limits presume independent sampling of the specified multinomial and gamma variates. They are not exact arithmetic proofs about a pseudorandom number generator.

## 4. Results and scope

The [protocol](protocol.md) was frozen after 1,000 pilot replicates per law. There were 200,000 fresh independent compressed draws per law. For each law the binary event is that either sufficient comparison succeeds. Apply the one-sided Clopper–Pearson lower bound at error $.015/7$, deduct $10^{-8}$ for bridges and spacings and round down. The seven resulting lower limits in index order are
$$
 .96246913,\ .96227106,\ .96173274,\ .96283992,\
 .96247929,\ .96230661,\ .96172766 .
$$
The [table](verification.csv) records all denominators, hits and fingerprints. Each number bounds the capacity from below, with simultaneous Monte Carlo confidence at least .985 for this family considered alone. The upper bound .948392757 applies even if the shared procedure knows the complete family, its constants and the common tolerance. If either the law index itself or an input encoding it were supplied, the classification argument would no longer apply. Allowing substantially larger empirical counts could also change the answer.

The witness is deliberately extreme. Locally smooth densities and a finite variance alone impose little numerical regularity on order-statistic spacing. This construction gives no reason to expect the same separation at small n, with unimodal densities, or under a fixed lower density bound shared across a broader class.
