# Why separate attainability need not imply uniform attainability

This finite-sample example arose while checking the rare-component stress tests. It uses a two-point coupling, a standard statistical lower-bound argument. The particular pairs, order-statistic certificates and numerical checks are calculations for this study. Priority has not been established.

## Statement

Consider two possible laws indexed by a hidden sign $s\in\{-1,+1\}$,

$$
F_s=(1-w)N(0,1)+wN(sm,1),\qquad
\mu_s=swm,\quad \sigma^2=1+w(1-w)m^2 .
$$

Each has a smooth strictly positive density and finite moments of every order. Fix $c=.90$, $e=\eta\sigma$, confidence .95, with k the simultaneous scan count. Success of a returned interval I under sign s means

$$
P_s(I)\ge c,\qquad |E_s[X\mid X\in I]-\mu_s|\le e.
$$

Both laws can be disclosed to the estimator, including the exact common variance. Only the sign is withheld. Every reported interval must stay within the sample range. Abstention counts as failure.

| n | k | w | m | $\eta$ | j | Lower bound if sign known | Upper bound on worse sign if unknown |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 500 | 467 | .004 | 24 | .05 | 11 | .96345 | .932604 |
| 200 | 191 | .011 | 29 | .10 | 8 | .96743 | .945270 |

For each sign separately an observed-endpoint interval containing at least k observations achieves the lower bound or better. For **any single data-dependent rule**, possibly randomized, the smaller of the two success probabilities is below the last column. The upper bound even permits ignoring k. The examples concern fixed laws and fixed sample sizes. They do not contradict pointwise consistency as the sample size increases.

## Proof of the upper bound

Couple $X_i^s=Z_i+smJ_i$, with independent standard normals $Z_i$ and independent Bernoulli indicators $J_i$ of probability w. Use the same randomization for both decisions. On event A, all indicators vanish and $|Z_i|\le6$ throughout. The observed samples and all inputs agree, hence both rules return the same I within $[-6,6]$. The event has probability

$$
p_A=[(1-w)(1-2\Phi(-6))]^n.
$$

Write $p_s=P_s(I)$ and $M_s=E_s[X1_I]$. If either $p_s<c$ then simultaneous success under both signs is impossible. Otherwise the remote component places at most $d=10^{-35}$ on I under either sign, since $m-6\ge18$. Thus $|p_+-p_-|\le 2wd$, $|M_+-M_-|\le12wd$, and $|M_-/p_-|\le6$. Consequently

$$
|M_+/p_+ - M_-/p_-|\le 24wd/c < 2(wm-e).
$$

The last term is the positive distance between the required mean bands. At least one sign must fail on A. Summing the two marginal failure probabilities gives at least $p_A$, so the smaller success probability is at most $1-p_A/2$. Using $2\Phi(-6)<3\cdot10^{-9}$ gives the displayed strict bounds.

If extrapolation is allowed, the same reasoning still applies on the subset of A where the rule stays inside the range. Joint success probability at least .95 for **both laws** therefore requires leaving the observed range with probability at least $p_A-.10$ under **each** law. This is greater than .03479 and .00946 in the two cases. This necessary condition does not suffice for success. Extra data revealing the tail direction or a restriction excluding one sign change the experiment.

## Proof of the lower bound

For sign + use $[X_{(j)},X_{(n)}]$. It contains $n-j+1\ge k$ observations. For sign − reflect this choice, using $[X_{(1)},X_{(n-j+1)}]$. By symmetry it suffices to analyze sign +. For uniform order ranks under this law consider

$$
G=\{l\le U_{(j)}\le h,\quad U_{(n)}\ge v\}.
$$

| n | l | h | v | a | b | t |
|---:|---:|---:|---:|---:|---:|---:|
|500|.010|.038|.990|2.35|1.77|2.50|
|200|.015|.075|.975|2.17|1.43|2.19|

On G content exceeds or equals $v-h\ge c$. The constants satisfy $F_+(-a)<l$, $F_+(-b)>h$, $F_+(t)<v$. Thus the left endpoint lies between $-a$ and $-b$, and the right endpoint is greater than t. The conditional mean is increasing in both endpoints. Its extreme bounds come from $[-a,t]$ and $[-b,\infty)$. With $\varphi$ the standard normal density, the following inequalities put it inside the required band.

$$
\begin{aligned}
E_+[X\mid -a\le X\le t]&\ge (1-w)(\varphi(a)-\varphi(t))-3wd > wm-e,\\
E_+[X\mid X\ge-b]&\le
 \frac{wm+(1-w)\varphi(b)+wd}{1-(1-w)\Phi(-b)-wd}<wm+e.
\end{aligned}
$$

The first numerator is positive and its denominator at most one. In the second bound the negative partial first moment of the remote component is bounded below by $-\varphi(-b-m)>-d$. For $W_q\sim\operatorname{Bin}(n,q)$ the union bound gives

$$
P(G)\ge P(W_l<j)-P(W_h<j)-v^n.
$$

The rational lower bounds are greater than .9634597 and .9674344. Each rule therefore exceeds .95 for its own law. This proof requires neither numerical root searches nor knowledge of the exact ceiling.

## Verification

[barrier.py](barrier.py) checks all inequalities with rational arithmetic, including the adjacent scan counts. Machin's identity and alternating series enclose $\pi$. Consecutive odd and even Taylor polynomials for $\exp(-x)$ bound the normal density and, upon integration, its central probabilities. For distant tails, $\Phi(-x)\le\varphi(x)/x$ follows by inserting the factor $u/x\ge1$ in the tail integral. The only floating-point conversions are for printing summaries.

[pair.py](pair.py) supplements the proof with 3,000 coupled samples per design in a separate exploratory substream. The positive and negative components share the same Gaussian noise, indicators and bootstrap seeds. These samples test the indistinguishability argument directly. They are distinct from the sign-reflection checks in the original stress protocol. The extra comparator detects the sign from the observation with largest absolute value and uses the corresponding j rule. It knows the two possible laws. The script checks identical decisions and exclusion of simultaneous success on A, except for the comparator explicitly supplied the sign. The [results](pair.csv) give per-sign probabilities and differences from the common rule. The shared columns count A and successes on it. The numerical experiment illustrates the argument and does not establish it.
