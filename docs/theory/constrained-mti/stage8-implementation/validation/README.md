# Independent exact validation

Run `./run.sh` in this directory with a C++17 compiler and GMP development headers. The default verifies both [results](results.txt) and [fixtures](fixtures.tsv) byte for byte, without creating tracked intermediates. To regenerate them use `./run.sh --write`. All inequalities, objectives and minimizer sets in [audit.cpp](audit.cpp) are compared exactly using GMP rational numbers. Assertions are enabled. The TSV file alone projects endpoints to binary64 for external comparisons. No Monte Carlo streams are used.

## Coverage

We checked 381 distinct samples, every subset of sizes 4 through 8 of the nine integers from −4 to 4. Trying each integer $2\le k<n$ yielded 1,200 sample and mass combinations. The grid includes all starts at knots, all quarter, half and three-quarter interior points, and the start for zero empirical tilt. It supplies 12,932 distinct signed targets and 11,380 distinct absolute bands counted within combinations. There were 504 simultaneous absolute thresholds. The comparisons retain all tied minimum-width endpoints before applying the leftmost tie rule.

- The two solvers agreed on all 270,992 queries, including 17,960 with multiple minimum-width intervals. A separate check of 317,568 intervals, including nonminimal modes, found zero dual gaps. Counts here and below overlap. One interval checked at several inputs produces several checks.
- At compensated mass we tested $t=1/4,99/100,101/100$ when $k+t<n$, and $A/B=1,4$ with $t=2B$ and $a=0$. All 73,174 mapped signed targets and 64,218 effective bands reproduced the empirical winners. The band test includes two distinct computations, one filtering effective moments and one solving at the transformed nominal limits. With unchanged nominal bounds 27,540 of the 64,218 leftmost winners differed from the empirical ones. This frequency depends on the grid and has no population interpretation.
- We checked 23,418 extended knot modes at $t=1/4$. All 3,006 occurrences of two excess observations in the certificates were nonminimal. Every width winner on distinct data had strictly fewer than $m+2$ closed observations. For unadjusted $l=k$ the effective mass is $m=k-t$. Tests required $m>1$ and included the quarter-point grid of this noninteger mass as well as its own knots, giving 77,919 fixed-input checks. At $t<1$ every tested unadjusted winner retained at least $k$ observations.
- On a deterministic subsample we checked 936 affine transformations of the entire set of winners. For $x'=13+c x$ use $a'=13+c a$, $b'=|c|b$, $\omega'=\omega/c^2$, $\lambda'=\lambda/c^2$. The values $c=-3,1,5/4$ include reflection, translation and rescaling. Reflection can exchange the leftmost and rightmost choices.
- We separately checked 96 bands involving duplicates, separations of $10^{-9}$, scales up to $10^9$, or a prior center of $10^6$. With duplicates the checks require mass greater than the largest multiplicity. A separate singleton example is flagged as outside that condition.
- The 816 [external fixtures](fixtures.tsv) are nominal-band G, M and C decisions for a deterministic subset of samples, two dyadic budgets per sample including zero and a prespecified integer mass. They are generated in a separate invocation, excluded from the totals above. The [study comparison](../study/compare.py) reads them independently.

For $(10,11,12,13)$, $k=2$, $t=1/4$ and $a=0$, the empirical zero-tilt fit is $[11,12]$. The unchanged Gaussian input gives $[8,11]$. With only mass compensation the answer is $[17/2,11]$. At compensated mass and tilt $23/18$ we recover $[11,12]$.

## Independent chart optimizer

The first solver enumerates the slice segments and knot extensions of [Stage 1](../../stage1/MTI_Stage1.tex). The second solver starts directly from the convex criterion. Put $s=L+U$, $v=LU$, $m=l-t$, $y_i(s)=s x_i-x_i^2$, $H=A+B$ and $D=2Aa$. At fixed $s$ minimize

$$
 \sum_i(y_i(s)-v)_+ +mv
$$

over all real $v$. The minimum is the sum of the largest $m$ values of $y_i$, taking a fraction of the last value for noninteger mass. Its largest minimizing $v$ is $y_{[\lceil m\rceil]}$ in descending order. This choice minimizes endpoint width. On a face with pivot observation $x_j$ at that rank, the roots are $x_j,s-x_j$ and width is $|2x_j-s|$. A check rejects nonpositive widths.

Break at all distinct pair sums $x_i+x_j$ for unequal values. Between breaks the ordering is constant. The slope $M$ of the top-m sum is the corresponding weighted sum of observations. At a break sort tied values by increasing and decreasing $x_i$ to recover both endpoint slopes, including simultaneous crossings. Thus the graph of the profile subgradient is a union of horizontal and vertical segments with two unbounded rays. At nominal tilt $d$ the first-order condition is

$$
 M+Hs-D=l(\bar x+d).
$$

Intersect each segment with the two inequalities for a nominal input band. For an effective band use $m(\bar x-b)\le M\le m(\bar x+b)$ instead. Each intersection projects to a closed sum interval or ray. Clamp $2x_j$ to it and compare widths across faces. At simultaneous ties the chosen pivot has the same distance from $s/2$ for all valid orderings. The use of all pair sums, with no rank-slice calls, makes this a deliberately slow independent optimizer for small data.

For the second band calculation, take the extreme nominal inputs induced by admissible empirical moments, including the full sum range at each knot. For unbounded exterior extensions, clipping the extension at 12,345 response units beyond the tight hull retains every tight winner. This checks the minimum and the winners. It does not test infinitely distant nonwinning pairs.

## Lower bound checked for each certificate

Given the returned endpoints, reconstruct the interior observations and all copies at either endpoint independently. Solve the two mass and moment equations for endpoint weights after intersecting feasible moments with the input band. Put $M=\sum w_i x_i$. The raw objective, including $-ld(s-2\bar x)$ and both quadratic terms, must attain

$$
 \sum_i(l/n-w_i)x_i^2+2ld\bar x+2Aa^2
 -\frac{(M-l(\bar x+d)-D)^2}{2H}.
$$

This follows by substituting the linear minorants $(l/n-w_i)r_i$ and minimizing the remaining quadratic in $s$. If $H=0$, require the linear coefficient to vanish and omit the final fraction. These checks certify global optimality for the recovered input. The separate face search tests width minimization over all admissible inputs. Neither computation establishes population guarantees.
