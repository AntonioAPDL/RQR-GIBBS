# How much failure is forced by the sample extremes?

This is a retrospective diagnostic for the continuous populations of the study. Take an integrable atomless law with strictly increasing continuous quantile on the open unit interval. Allow the oracle to place **any** interval inside the sample range, with no condition on its empirical count or position on the MTI path. Call its success probability $C_{\rm range}$. This larger class distinguishes the cost of staying inside the extremes from additional restrictions imposed by the MTI procedure. Its endpoints can be arbitrary real numbers.

Write $d_c$ for conditional minus overall mean in a quantile window of mass $c$. The allowed starts $\{u:|d_c(u)|\le e\}$ form a closed interval $[a,b]\subset[0,1-c]$. A successful interval of mass greater than $c$ contains a mass-$c$ subinterval with the same retained mean. Indeed, slide the smaller window within the larger one. Its extreme average values bracket the larger window's average, and the moving integral is continuous. Thus in probability coordinates the event of any success within the sample range is precisely
$$
 U_{\min}\le b,\qquad U_{\max}\ge c+a,\qquad U_{\max}-U_{\min}\ge c,
$$
where the $U_i$ are iid uniform. These inequalities say the available start interval $[U_{\min},U_{\max}-c]$ intersects $[a,b]$.

For $c\le L\le1$, the probability that all observations fall in a specified probability segment of length $L$ with range at least $c$ equals
$$
 G(L)=L^n-nL c^{n-1}+(n-1)c^n .
$$
Integrate the joint density $n(n-1)(v-u)^{n-2}$ of the uniform extremes over that segment with $v-u\ge c$. Among samples with range at least $c$, a maximum below $a+c$ and a minimum above $b$ are disjoint failures since $a\le b$. Therefore
$$
 C_{\rm range}=G(1)-G(a+c)-G(1-b).
$$

It follows for any profile rule with success R that
$$
 1-R=(1-C_{\rm range})+(C_{\rm range}-C_n)+(C_n-R).
$$
These terms measure unavoidable failure inside the observed range, further failure when limited to winning hulls of the count-constrained profile, and the residual relative to a selector knowing the law. The middle term includes both the count and the requirement to minimize width under a fractional allowance. This argument does not separate those restrictions. The last term may contain both information loss and inefficiency of the fitted rule. The range oracle has access to population information and does not constitute a deployable interval.

[Numerical implementation](../study/range.py) checks the analytic expression by independent integration over the lower extreme. [Values](../study/range.csv) use the same scientific tolerances as the primary design. For the bounded match at n = 500 and .05 SD, the maximum attainable success within the observed range is approximately .9862. The fitted profile admits a successful choice about .9174 of the time. The difference between these values establishes a more restrictive obstacle than missing an extreme alone.
