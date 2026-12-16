# A paired certificate for the value of sample-specific selection

Suppose the model library and the policy are fixed before fresh evaluation. Can a fixed mixture of the same actions be at least as reliable for every law while achieving smaller worst-law expected width? Fitting an LP to evaluation means provides a descriptive answer. This supplement bounds the **population objective gap** in one direction with explicit Monte Carlo error control, using the same simulated samples for all actions and the frozen policy. It works even if the estimated optimal mixture is unstable.

## Six hypotheses fixed before evaluating stream 504

Use three sets of fixed mixtures. One is the frozen guarded menu of five actions. The second consists of raw, common, bootstrap and zero, which can use allowances outside the guarded domain. The third is a denser guarded menu, including all five actions and seven further evenly spaced interior grid points. This checks how much the result depends on restricting fixed mixtures to a sparse menu. Fix **one** adaptive policy P chosen on stream 503. Test each mixture family under each of two requirements.

- Matched reliability, $r_l=E J_{lP}$ for each law l. This is the primary comparison for the value of selection. Use error probability .005 per family.
- Common target, $r_l=.95$ for each law l. Use error probability .005/3 per family. The policy's own reliability at .95 needs a separate check.

Error allowance across the six lower bounds is .02. There are two independent iid streams of complete training samples in evaluation, one per law, paired by replication number. Let $W_{la}$ be a random width in the generating law's SD units, and $J_{la}$ a population success indicator. For P integrate the final random choice over its frozen probabilities conditional on the sample and bootstrap seed. This gives $W_{lP}$ and $J_{lP}$, possibly fractional. Put $T_l=J_{lP}$ for the matched comparison and $T_l=.95$ otherwise.

## Proof of the paired bound

Let $V(r)$ be the minimum of maximum expected standardized width over all fixed mixtures in the indicated family with reliability at least r in each law. Let $C_P=\max_j E W_{jP}$. Choose any nonnegative vector of reliability prices $\lambda$ and any simplex vector $\alpha$ on laws. On each paired replication compute one contrast per action a and adaptive cost law j,

$$
D_{ja}=\sum_l\{\alpha_l W_{la}+\lambda_l(T_l-J_{la})\}-W_{jP}.
$$

Then

$$
V(r)-C_P\ \ge\ \min_{j,a} E D_{ja}.
$$

Indeed for any feasible fixed mixture its largest expected width dominates the $\alpha$-average. Adding the expected reliability penalty cannot increase that average. The resulting linear function of the mixing probabilities is bounded below by its value at the least expensive action. Subtracting the largest adaptive cost gives the displayed minimum. An infeasible comparator has value $+\infty$ by convention. A positive bound in that case only asserts that no such comparator matches or beats the policy on both criteria. Feasibility requires separate evidence. A nonpositive lower bound is inconclusive.

Choose the weights by maximizing the training version of this lower bound on stream 503 with $0\le\lambda_l\le100$. This is a small linear program. The cap prevents divergence for nearly infeasible comparisons. Weak duality holds for every such witness, even when the price cap binds or the validation solution is noisy. Freeze the witnesses before stream 504. The final lower bound applies to every fixed mixture, including one proposed after inspection of the results. It applies only to the single frozen adaptive policy.

## One-sided inference retaining the pairing

Since all widths are nonnegative and success differences lie in $[-1,1]$, put $B_j=H_j+\sum_l\lambda_l$ and $X_{ja}=\max(D_{ja},-B_j)$. Then

$$
0\le X_{ja}-D_{ja}\le (W_{jP}-H_j)_+.
$$

Only the negative tail needs control. For the bounded match take $H_j=34$ since the maximum possible response in SD units is about 33.843. For the lognormal take $H_j=150$. Since the observations are nonnegative, the standardized width is bounded by the standardized largest response. Bounding the excess of the maximum by the sum of excesses gives

$$
E(W_{jP}-150)_+\le
500\{(\mu/\sigma)\Phi(h-z)-150\Phi(-z)\}<.003,
\quad z=\log(150\sigma)/h,\quad h=1.25.
$$

The inequality follows by integrating the lognormal density, yielding about .002623. For an independent check, write $R(x)=\Phi(-x)/\varphi(x)$. The expression on the right before rounding equals $75000\varphi(z)\{R(z-h)-R(z)\}$. At $5.164<z<5.165$ even the bounds $x/(x^2+1)\le R(x)\le(x^2+2)/(x^3+3x)$ give less than .003. They follow by using $R'=xR-1$, checking the sign of the differential inequalities for the rational bounds and integrating against $\exp(-x^2/2)$ to infinity. Denote the corresponding conservative deductions by $d_j=.003$ or zero.

For fixed j and a, let B denote its shift. For independent replicates of $X=X_{ja}$ and any $m>-B$ test $EX\le m$ by

$$
K(m)=\prod_{i=1}^{N}\left[(1-f)+f\frac{X_i+B}{m+B}\right], \qquad 0<f<1.
$$

Each factor is positive with null expectation at most one. Independence and Markov's inequality bound $P(K(m)\ge 1/\delta)$ by $\delta$. K decreases in m. Taking the supremum of the rejected values, starting at $-B$, gives a lower limit for $EX$ with error at most $\delta$. If $EX=-B$ the observations equal $-B$ almost surely and nothing is rejected. Subtract $d_j$ to bound $ED_{ja}$. This is an elementary one-sided betting test. See [Waudby-Smith and Ramdas, Proposition 2 and §4.1](https://doi.org/10.1093/jrsssb/qkad116) for the related capital-process approach to bounded observations. The proof here allows an unbounded positive tail. No normal approximation or bootstrap enters the bound.

On stream 503, with mean x and SD s of X, set f by clipping

$$
\sqrt{2\log(1/\delta)/20000}\,(x+B)/\max(.1,s)
$$

to [.01,.9]. This is a heuristic choice of bet size. Given all development data, f is deterministic before the evaluation stream. Code inverts the monotone log product by bisection, deducting a small numerical buffer. The [tail verifier](tail_bounds.py) encloses the two distribution-specific deductions and Mills comparison by the [Stage 4 directed arithmetic](../../stage4-implementation/feasibility/README.md) at the matched generator's actual binary shape. These deductions concern the ideal continuous laws. LP, betting inversion, fitted score and simulation calculations use ordinary floating point.

Finally, report the **minimum** lower limit over $(j,a)$ within each comparison. No per-action multiplicity penalty is needed for this single number. Conditional on development, choose one fixed true minimizer of $ED_{ja}$. An error of the reported lower limit requires an error at this fixed minimizer. No simultaneous claim for the individual contrasts follows. The reported limiting cost law and action identify where the smallest computed limit occurred and have no separate inferential interpretation.

## Verification

Run from stage5-implementation. The first command checks 100 synthetic paired LPs, excess bounds, both numerical support deductions and exact binomial errors for two-point laws at a grid of probabilities. The second reads only the locked policy and stream 503. The third is for independent evaluation after freezing.

    python dual/witness.py test
    python dual/witness.py lock /tmp/m5cache
    python dual/witness.py evaluate /tmp/m5cache

The latter two accept an output directory with --out. To evaluate a copy of the lock, pass --frozen followed by its path. [Frozen weights](frozen.json) record the policy file hash. [Bounds](bounds.csv) reports the sample minimum with frozen dual weights, the inferential lower limit in SD units and the largest count of affected rows among the truncated contrasts.
