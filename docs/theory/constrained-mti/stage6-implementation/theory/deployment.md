# Why the learned policy does not attain the local bound

[Guard and expansion](guard.md) · [Local minimax cost](minimax.md) · [Frozen rows](../study/policies.csv) · [Numerical limits](../study/transfer_limits.csv)

This is a post-lock calculation. Hold the trained mapping, design confidence, content, law and absolute allowance fixed and vary n, using the same count prescription. The question concerns the transferred policy. Retraining at each n defines a different sequence.

## The row that survives in the limit

Suppose the optimum is strictly active and interior under the hypotheses of Lemma B. Relative price is $(W(L)-W(U))/W(U)$ in allowance notation, so it converges in probability to zero as both widths converge to the positive population optimum. The empirical score leverage vanishes by consistency of the variance and $\max_i |Y_i|/\sqrt n\to_p0$. Bootstrap clipping has probability tending to zero by tightness of the multiplier at the specified order rank with 399 draws, as in [Stage 4](../../stage4-implementation/theory/README.md). Thus the probability of cell 000 tends to one. The pooled thresholds are strictly positive. This also holds under each fixed bounded local tilt by contiguity.

The common action has local multiplier $t_0$. In cell 000 all other positive probabilities across these six policies are on grid labels $j$ with $1\le j\le7$. Their allowances are $L+(j/8)(U-L)$. With probability tending to one there is no clipping, so their inward step is
$$
 e-b_j=t_0\widehat v\{(1-j/8)n^{-1/4}+(j/8)n^{-1/2}\}.
$$
For each such j the oriented mean slack diverges on the root-n scale, by the lower bound in Theorem A. Thus joint success tends to $\Phi(z)$. The common action has limit $g(t_0)$. For the chosen width $W^{sel}_n$ and the independent label draw in the limiting row, let $B$ equal zero for common and $1-j/8$ for grid j. Put $p_0=\Pr(B=0)$. Then
$$
 R_n\longrightarrow p_0 g(t_0)+(1-p_0)\Phi(z),\qquad
 n^{1/4}\{W^{sel}_n-W_n(0)\}\ \Rightarrow\ A t_0 B .
$$

To see the width limit, use the exact-tilt competitor argument of Lemma B for each of these finitely many random budgets tending to e. It uses consistency and the local positive width derivative. The fitting slack remains $o_p(n^{-1/2})$ because the comparator has the same mass to that order and the empirical-process terms cancel when subtracting the fitted and competitor displacements. The mean displacement thus differs from the raw one by $s(e-b_j)+o_p(n^{-1/2})$. The true mass difference is $o_p(n^{-1/2})$. The width gradient at the population optimum yields the displayed result. The other rows have probability tending to zero and do not affect weak convergence.

With a finite fourth moment, expectation also converges to $At_0 E B$ on this scale. The spread is bounded by the lower-allowance minus raw width. The [Stage 5 uniform integrability argument](../../stage5-implementation/theory/guard.md) applies between the lower allowance and common. Lemma C controls the common-to-raw part. No fourth moment is necessary to conclude divergence of the normalized root-n cost when $\Pr(B>0)>0$. Weak convergence gives a strictly positive lower bound on the probability of paying at least a fixed multiple of $n^{-1/4}$.

## Interpretation for this experiment

The deployed Out row in cell 000 draws common with probability .498376 and grid6 otherwise. Its $E B$ is about .12541. Its limiting success is about .973 on each primary law. Rate always draws grid6 or grid7 there and its success tends to .99517. Both deliberately spend more than the leading minimum as n grows. Even though the three added upper endpoints all attain the same local bound as the fitted root under their moment conditions, none of the six frozen mixtures does. Portability is a separate issue from the performance of an endpoint.

At n = 5,000 every bounded-match transfer draw belonged to cell 100. Out used L, whereas Old used grid3. This explains the observed width reversal without a single outward move, even though both formulas permit them. It also shows that a cell limit at n approaching infinity cannot be read as a prediction for the next sample size. The policy-specific coefficients under the two primary laws are reproduced by [audit.py](../study/audit.py).
