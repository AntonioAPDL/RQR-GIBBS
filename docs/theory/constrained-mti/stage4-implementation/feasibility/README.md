# Joint feasibility within the sample range

The following results concern **existence** for a known law. They separate a restriction on the action from the error of choosing an interval with an unknown law. They do not apply to extrapolation or the full line.

| Prespecified e in population SDs | Cells excluded by the count and range | Additional cells where the full range falls short but an observed pair can succeed at .95 | Cells where the full range reaches .95 |
|---|---:|---:|---:|
| .05 | 39 | 4 | 65 |
| .10 | 27 | 0 | 81 |
| .20 | 3 | 0 | 105 |

Each row covers the 108 cells of the [publication registry](../../stage3/smoke/design.csv). At .10, all 12 cells for (50,.90), six for (100,.90) and nine for (100,.95) are excluded. Of the remaining 81 cells, 15 force the full range, 18 permit two omissions and 48 permit more. At .20 the only exclusions are at (50,.90), for Gamma(.5), inverse Gaussian and Weibull(.5).

The [bounds](bounds.csv) classify both unrestricted placement **within** the observed span subject to the count and placement at observed values subject to that count. The empirical MTI path can be a strict subset. The success of a wide interval for one specified law does not establish that a fitted procedure is reliable or efficient.

## A direct conditional derivation

Assume iid scalar observations from a continuous law F with finite first moment and strictly increasing continuous quantile Q on (0,1). Let $2\le k\le n$, $0<c<1$, $e\ge0$. Extend the integrated centered quantile $B(u)=\int_0^u(Q(t)-\mu)\,dt$ by zero at 0 and 1. On the rank interval $[u,v]$ the population displacement is $d(u,v)=(B(v)-B(u))/(v-u)$. It increases strictly and continuously in either endpoint, by comparing the average over the removed or added segment with the retained average.

Write $L=U_{(1)},V=U_{(n)}$ for the extreme uniform ranks and $j=n-k+1$. At span at least c, the largest displacement of a sample-bounded interval meeting the mass and count restrictions is

$$
d(\min\{V-c,U_{(j)}\},V).
$$

Indeed one can always increase the upper endpoint to V, then shift the lower endpoint as far as the two restrictions allow. The minimum is $d(L,\max\{L+c,U_{(k)}\})$ by reflection. The two extremizers can each be expanded continuously to the full range while preserving the restrictions. Therefore an interval exists precisely if the span reaches c, the maximum reaches $-e$ and the minimum is at most $e$. Inversion along either path gives a measurable law-informed choice. This proves sharpness for freely placed endpoints. Randomization cannot overcome failure of existence.

Condition on $V=v$ and consider the event of enough span but an insufficient maximum displacement. For $v\ge c$ let $f(v)$ denote its conditional probability. The other $n-1$ ranks are the order statistics of independent uniforms on $[0,v]$, so

$$
f(v)=
\begin{cases}
1-(c/v)^{n-1}, &d(v-c,v)<-e,\\
0, &d(0,v)\ge-e,\\
\Pr\{\mathrm{Bin}(n-1,r(v)/v)\ge j\}, &\text{otherwise},
\end{cases}
$$

where $d(r(v),v)=-e$ in the third case. In that case failure requires $U_{(j)}<r(v)\le v-c$, which already implies enough span. In the first case all samples with enough span fail on this side. Define $f^-$ likewise for the reflected law, using $B^-(u)=B(1-u)$. Low and high failures are disjoint because they imply opposite failures of the full range. The exact attainable probability is

$$
H_k=1-c^n-n(1-c)c^{n-1}
     -\int_c^1 nv^{n-1}\{f(v)+f^-(v)\}\,dv .
$$

The first term after removing both mass failure terms is the probability of enough span. Splitting out the first branch of each integral recovers the [preparation formula](../../stage4/theory.md). If $d(0,c)\ge-e$, there is no low-side loss. Increasing k shrinks the admissible set and increasing e expands it. No monotonicity across n is needed. At k=n the only action is the full range. At e=0 exact balance with observed endpoints has probability zero for positive content, since at fixed left rank the admissible right rank is at most one point and the order-statistic pair has a density. This last argument does not apply to free interior endpoints.

## A sufficient bound for observed pairs

At .05 the count ceiling and the full-range probability straddle .95 in four cells. Consider a selector that retains the full range if successful and otherwise tries to correct a mean failure by trimming the opposite tail while keeping the failed-side extreme. It examines only sample endpoints. This selector uses F to evaluate candidates.

Suppose the full range misses low but a successful freely placed interval exists. Retain the maximum V. The admissible left ranks, ignoring the count temporarily, form a band $[r(v),s(v)]\subset[0,v-c]$ with $s(v)$ limited by the upper mean bound and mass. Existence implies at most $j-1$ ranks strictly below $r(v)$. Thus **any** observed rank in the band ensures that the first such rank satisfies the count. A lost success requires an empty band.

For $v\in[l,h]$ in a region where the band exists, the lower boundary r decreases weakly with v, clipping at zero. Take an upper bound $r_+$ on $r(l)$ and choose any $t\le l-c$ satisfying $d(t,h)\le e$. Then the common band has length at least $w=[t-r_+]_+$. The conditional empty-band probability is at most $(1-w/h)^{n-1}$. Multiply by $h^n-l^n$ and sum over panels. Panels where continuous success on this side is impossible or low displacement can never fail contribute zero. Use the whole panel probability on unresolved transitions. Repeat after reflection. Subtracting the sum from a lower bound for $H_k$ gives a lower bound for this one-sided trimming rule and hence for observed-pair feasibility. The computation uses 128 panels per side. The midpoint search for t accepts only verified inequalities.

| Law | n | c | Lower bound on observed success | Upper bound on full-range success |
|---|---:|---:|---:|---:|
| Normal | 100 | .90 | .97014 | .89367 |
| Student with 3 df | 100 | .90 | .96969 | .85956 |
| Lognormal, log SD 1.50 | 500 | .90 | .99188 | .94682 |
| Lognormal, log SD 1.50 | 500 | .95 | .97016 | .94652 |

These are sufficient bounds, not an exact expression for the observed-pair success probability. The proof does not require this selector to belong to the MTI path.

## Numerical verification

From this directory, using the Stage 3 Python dependencies, run

    python -B certify.py
    python -B checks.py

[certify.py](certify.py) integrates the direct failure identity using outward bounds. It reads design keys and counts, and uses earlier probability estimates only for a final consistency check. On a panel entirely in the first branch, integrate exactly as $h^n-l^n-n(h-l)c^{n-1}$. On the remaining branches, after the first switch, r and the binomial tail decrease weakly. Multiply the verified upper and lower endpoint tails by $h^n-l^n$. A panel straddling the first switch is bounded by zero and its enough-span probability. Bisect the largest error contribution. Stop only when the whole enclosure classifies .95 and has width at most .005, tightened to .0001 if the enclosure intersects [.948,.952]. Output endpoints are rounded outward again at ten decimal places. For example, the exponential range probability at (100,.90) and e=.10 is enclosed in [.9510526300,.9511525010]. The two partition columns count final panels summed over both sides.

[enclose.py](enclose.py) implements integer intervals with denominator $10^{40}$ and exact rational rank grid denominator $100\cdot2^{32}$. Square roots use integer square root. For exp and log the decimal input is exact and the correctly rounded 60-digit Python Decimal result is widened by a neighboring representable value on each side. The implementation therefore assumes the documented Decimal rounding behavior and ordinary correctness of integer operations. Arctangent uses two half-angle reductions and the alternating series with first omitted term bounded by the last included power. Machin's formula gives π. For the Gaussian CDF use

$$
\Phi(z)=1/2+\phi(z)\sum_{j\ge0}z^{2j+1}/(2j+1)!! .
$$

The series follows from differentiating $(\Phi-1/2)/\phi$. Once subsequent ratios are at most one half, the omitted tail is bounded by the last included absolute term. Both series stop only after that bound is at most $10^{-37}$. Floating-point roots and quantiles are proposals. Acceptance requires enclosing signs from the analytic CDF or integrated quantile. The answer does not assume that the proposal is correctly rounded. A failed inverse-CDF bracket stops the run. These are arithmetic enclosures subject to the stated formulas and software assumptions, without a formal proof assistant.

The primitive formulas use centered, population-standardized units, $s=1-u$, $z=\Phi^{-1}(u)$ and $w=-\log s$. Each can be checked by differentiation with $B(0)=B(1)=0$.

| Law | Primitive or transformation |
|---|---|
| Normal | $-\phi(z)$ |
| Student 3 | For the standardized variate $x$, $u=1/2+(\arctan x+x/(1+x^2))/\pi$, $B=-1/[\pi(1+x^2)]$ |
| Exponential | $-sw$ |
| Beta(1,8) | $-\sqrt{80}s(1-s^{1/8})$ |
| Gamma(.5) | $-\sqrt{2}t\phi(t)$ with $t=\Phi^{-1}((1+u)/2)$ |
| Lognormal | $[\Phi(z-h)-u]/\sqrt{\exp(h^2)-1}$ for log SD h |
| Inverse Gaussian | Mean 1, shape .25. Solve $u=\Phi((r-1/r)/2)+G$ for positive r, with $G=\exp(.5)\Phi(-(r+1/r)/2)$, then $B=-G$ |
| Lomax(3.5) | $-\sqrt{21}s(s^{-2/7}-1)/2$ |
| Weibull(.5) | $-sw(w+2)/\sqrt{20}$ |
| Asymmetric Laplace | For $u\le .1$ use $u[\log(10u)-9]/\sqrt{82}$, otherwise $-s[9\log(.9/s)+1]/\sqrt{82}$ |
| Two-piece normal | For $u\le1/13$ use $[-2\phi(\Phi^{-1}(13u/2))/13-\mu u]/\sigma$, otherwise $[\mu s-288\phi(\Phi^{-1}((11+13u)/24))/13]/\sigma$, with $\mu=11\sqrt{2/\pi}$ and $\sigma^2=133-\mu^2$ |

[checks.py](checks.py) verifies the grid against the exact scan recurrence and compares 96 primitive values with the older partial moments. For a standardized uniform law, $d(u,v)=\sqrt{3}(u+v-1)$ and the active threshold is $1-e/\sqrt{3}-v$. Integrating the resulting binomial polynomial at 72-digit precision checks 32 combinations, including saturation, two-sided failure, monotonicity, k=n and zero allowance.

A separate diagnostic uses seed vector [31071963,415,article law index,n] with 20,000 draws per gap cell. The two lognormal content levels reuse observations. Each draw uses the first and last $n-k+1$ uniform order statistics generated by normalized independent exponential spacings and one aggregated gamma spacing. It verifies reflection, the full-range event, the one-sided rule, every observed endpoint pair with sufficient count and the continuous criterion. In table order the one-sided rule succeeded 19,527, 19,567, 19,879 and 19,504 times. Enumeration of all observed pairs added two successes in the normal cell and zero in the others. These simulations check construction, while the analytic enclosures establish the classification.
