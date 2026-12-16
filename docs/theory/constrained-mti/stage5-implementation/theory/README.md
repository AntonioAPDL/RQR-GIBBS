# What can an interval selector gain?

[Guarded selection and local frontier](guard.md) · [Verification code](checks.py) · [Local calculations](local.csv)

Consider a prespecified iid experiment. For a closed interval $I$, write $W(I)$ for length, $p_F(I)=P_F(Y\in I)$ and $D_F(I)=E_F[Y\mid Y\in I]-E_F Y$. Count success $J_F(I)=1$ exactly when $p_F(I)\ge c$ and $|D_F(I)|\le e$. A positive $c$ precludes success on any zero-mass interval. On training sample x the available actions are a finite measurable list $I_a(x)$. Include any bootstrap draws needed to form the list in x, with their common conditional law. Randomization to choose from that list comes afterward. In the single-law calculations widths may be divided by any **fixed** positive scale if all costs use those same units.

Three different benchmarks matter. A law-informed selector can see which actions succeed. A rule given only possible laws has to resolve their conflicting recommendations. A policy restricted to a few observable features has still less information for choosing an action, although each action itself may fit on the whole sample. All results concern unconditional averages over fresh experiments.

## 1. Reconstructing the available actions

For distinct ordered responses $x_1<\cdots<x_n$ and integer mass $2\le k<n$, define

$$
 d_j=k^{-1}\sum_{i=j}^{j+k-1}x_i-\bar x,\qquad
 w_j=x_{j+k-1}-x_j.
$$

Write $H_x(b)$ for the shortest closed hull of an empirical quantile slice of length k in observation units with absolute **fractionally weighted** displacement at most b. Break width ties by the lowest start. The empirical fraction for the reported interval is computed with closed membership.

**Path identity.** For $0\le l\le h$ the complete list of distinct winners over $[l,h]$ is obtained by initializing at $H_x(l)$, then processing groups of $|d_j|$ in $(l,h]$ in increasing order. Keep the best pair (width, start) after each whole group. Record only changes, using l and each effective threshold as witness budgets. When there is no eligible whole block, the initial hull is the unique adjacent pair's union bracketing zero.

**Proof.** The block displacements increase strictly, since $d_{j+1}-d_j=(x_{j+k}-x_j)/k$. They bracket zero. A fractional start interpolates the two neighboring displacements and has the union of those blocks as hull. If feasible but neither neighbor is feasible, they must straddle the entire allowed band. This precludes any feasible whole block. Conversely if any block qualifies, every feasible noninteger start contains a feasible neighbor of strictly smaller width. When none qualifies the unique bracketing pair admits a zero displacement, hence exactly that union wins. At the first whole-block threshold a neighbor of the zero crossing enters and strictly shortens the hull. Subsequent changes follow the ordered comparison. Processing a tied group one candidate at a time could record an action that never wins. Dropping all knots below l without initializing at l could omit a winner that persists into the restricted domain. This is the integer case of [Stage 2](../../stage2/empirical.md).

With a count of n there is only the range. With tied observations the positive-weight hull and the closed count may differ by more than one observation. Use aggregated capacities and the general knot construction of Stage 2 or decline the distinct-input algorithm. Width ties under reflection may exchange the left and right minimizers. Under continuous iid sampling a tie between distinct k-block widths has probability zero here. Budget ties still need group processing. Width decreases weakly as b increases. Nothing in the proof orders population success.

## 2. Sharp bound for a single known law

Assume a nonempty finite action list with integrable maximum width. This holds for sample-bounded intervals when $E|Y|<\infty$ at fixed n. Put

$$
 W_0=\min_a W_a,\quad W_+=\min_{a:J_a=1}W_a,\quad
 \Delta=W_+-W_0,\quad p_*=\Pr(\Delta<\infty),
$$

using infinity for the empty minimum. For $0<u<1$ let $Q(u)=\inf\{d\ge0:\Pr(\Delta\le d)\ge u\}$. A minimizer can be selected measurably by the first index. For $r\in[0,1]$, the minimum expected width for joint success at least r is

$$
 V(r)=E W_0+\int_0^r Q(u)\,du
     =E W_0+\sup_{\lambda\ge0}\{\lambda r-E[(\lambda-\Delta)_+]\}.
$$

An empty integral is zero. Integrate from below at $r=p_*$. Both expressions are infinite for $r>p_*$. Here $\lambda$ is a price in width units per unit increase of success probability.

**Proof.** Any action satisfies $W-W_0\ge\lambda J-(\lambda-\Delta)_+$ for each finite $\lambda\ge0$, taking the positive part as zero when $\Delta=\infty$. This gives the dual lower bound after averaging. For $0<r<p_*$ choose $d=Q(r)$ and take the cheapest successful action when $\Delta<d$. On $\Delta=d$ randomize to buy the remaining mass if needed. Otherwise return an ordinary shortest action. If $d=0$, favor a shortest successful action whenever one exists at zero cost, even if this exceeds r. For $d>0$ the cost increment is

$$
 E[\Delta 1\{\Delta<d\}]+d\{r-\Pr(\Delta<d)\}
 =dr-E[(d-\Delta)_+]=\int_0^r Q(u)\,du.
$$

The last equality follows by pushing uniform measure through the generalized inverse, splitting the atom at d. The convention at zero gives the same value. For $r=p_*$ choose a cheapest success whenever possible. Then $\lambda p_*-E[(\lambda-\Delta)_+]=E[\min(\lambda,\Delta)1\{\Delta<\infty\}]$ tends to its cost increment by monotone convergence. For $r>p_*$ the extra $\lambda(r-p_*)$ diverges. For $r=0$ use a shortest action and price zero. This proves sharpness including a nonattained dual supremum at an unbounded upper quantile.

In a finite empirical distribution sort the finite increments and pay the first $Nr$, fractionally at the cutoff. Compare any policy with this bound at **its own** achieved r, on exactly the same draws and menu. Changes in the baseline $E W_0$ matter when comparing menus. Conditioning on the existence of a successful action, then averaging $W_+$, misses both the reliability allocation and the cost on failures.

**Monte Carlo bounds near the boundary.** For N independent draws, a simultaneous empirical CDF error bound $\epsilon$ for the increments implies

$$
 \widehat Q(u-\epsilon)\le Q(u)\le \widehat Q(u+\epsilon),
$$

taking the lower extension zero and the upper extension infinity outside $(0,1)$. To avoid endpoint conventions these inequalities suffice almost everywhere. The [Massart–DKW bound](https://doi.org/10.1214/aop/1176990746) with $\epsilon=\sqrt{\log(2/\alpha)/(2N)}$ applies after the monotone map $d\mapsto d/(1+d)$ sending infinity to one. Integrate each side to r, add independent or jointly protected bounds on $E W_0$ and intersect with a binomial interval for $p_*$. No independence of these confidence statements is needed under an error split. The upper bound may be infinite near $p_*$. An empirical infeasibility alone does not settle population infeasibility. The plug-in value has no universal downward bias guarantee: the empirical supremum over prices can be upward biased, even infinite. The optimism here concerns access to F for the decisions.

## 3. A pair of laws with identical observed inputs

Take densities f and g of the full observed experiment relative to a common dominating measure ν. These include any menu randomization. The same rules and supplied constants must apply under both laws. Put $B_i(x)=\{a:J_i(I_a(x))=1\}$, $E_i=\{B_i=\emptyset\}$, and $C=\{B_f,B_g\ne\emptyset,\ B_f\cap B_g=\emptyset\}$, where both sets must be nonempty on C. Let $L_i$ be the failure probability of a rule under i. For any $a,b\ge0$,

$$
 \inf_\pi(aL_f+bL_g)
 =aP_f(E_f)+bP_g(E_g)+\int_C\min(af,bg)\,d\nu .
$$

**Proof.** At each x, an empty success set forces the corresponding loss. If only one is nonempty, select an action in it. If they intersect, use their intersection. Otherwise choose a success under the larger weighted density. This attains the pointwise minimum. Finite measurable tie breaking and integration prove equality. In particular $L_f+L_g$ is at least the integral of $\min(f,g)$ over the entire empty-intersection event. The exact expression also charges empty sets at their own law's density, which can give a much stronger obstruction.

Under the equal mixture $m=(f+g)/2$, estimate the terms with weights $f/m,g/m,\min(af,bg)/m$. The first two are at most two. For $a+b=1$ the conflict weight is at most $2ab$ by maximizing it on $f/m+g/m=2$. The pointwise weighted loss is at most $2\max(a,b)$. For simulation in separate fixed strata from f and g, average the two stratum means with equal weights and calculate the variance using the actual sampling design.

**Reflection.** When the two laws are reflections and the action menu reflects equivariantly up to a permutation almost surely, the minimum worst-law failure is exactly half the displayed optimum for $a=b=1$. The average lower-bounds the maximum. Tossing a fair coin between a sum-optimal rule and its reflected version equalizes the failures without changing their sum. If reflection symmetry is unavailable, maximizing the displayed expression over $a+b=1$ gives the minimax failure by convex separation as below. A small lower bound does not certify that a particular fitted rule is good. A rule using the exact densities of a pair has more information than the proposed deployment procedure.

## 4. How the information set enters the optimization

Index finitely many possible laws by i. Let a range over a fixed finite list of procedures, each of which can use the full sample. Let $G=G(x)$ locate x in a common measurable finite partition. Only the choice among procedures is restricted to G. With $\sigma_i>0$ fixed, define

$$
 q_{iga}=E_i[1\{G=g\}J_{ia}],\qquad
 w_{iga}=E_i[1\{G=g\}W_a/\sigma_i].
$$

The entries include their cell probabilities. If $\pi_{ga}\ge0$ and $\sum_a\pi_{ga}=1$, then $R_i=\sum_{ga}\pi_{ga}q_{iga}$ and $C_i=\sum_{ga}\pi_{ga}w_{iga}$ by iterated expectation. Minimize t over these rows subject to $R_i\ge r_i,\ C_i\le t$ for every i. The equivalent dual optimum is

$$
 \sup_{\alpha_i,\lambda_i\ge0,\ \sum_i\alpha_i=1}
 \left\{\sum_i\lambda_i r_i+
 \sum_g\min_a\sum_i(\alpha_i w_{iga}-\lambda_i q_{iga})\right\}.
$$

**Proof.** Multiply the cost inequalities by α and the reliability shortfalls by λ. Minimizing the Lagrangian over unrestricted t forces $\sum_i\alpha_i=1$. Each simplex row minimizes a linear function at a least expensive action. For a feasible problem the set of rows is compact and all costs finite. Finite-dimensional LP strong duality gives equality and attainment. Equivalently, replace each minimum by a variable bounded above by every action's coefficient. At optimality each positive α prices a worst law, each positive λ prices a binding reliability constraint, and every supported action minimizes its cell coefficient. These conditions and feasibility are sufficient by equality in weak duality. Any refinement can copy the parent probabilities, so it can only weakly improve the objective. An empty deployment cell needs a predeclared mapping even though a cell with zero probability under every training law has no objective contribution.

For a single law with two actions in each cell, remove conditional dominance and choose the cheaper action by default, favoring greater reliability at equal cost. Every remaining upgrade has positive mass-weighted cost d and reliability increment h. Buy in increasing order of $d/h$, randomizing at the threshold. Indeed the Lagrangian changes by $d-\lambda h$. This ranks conditional incremental success per cost, since the cell mass cancels. A fixed mixture is the one-cell case. Data-dependent weights trained on simulations estimate these conditional quantities for the specified laws only.

**Full observation benchmark.** Allow the policy to use x itself, with possible laws known. For the joint densities $f_i$ with respect to their equal mixture ν the same dual holds after replacing the cell sum by

$$
 \int \min_a\sum_i f_i(x)\{\alpha_i W_a(x)/\sigma_i-\lambda_i J_{ia}(x)\}\,d\nu(x).
$$

To prove this, pad variable menus with duplicate actions up to a finite maximum. Probability rows are bounded measurable functions of x. The attainable vector of costs and reliabilities is convex compact: probability rows form a weak-star closed subset of the product of unit balls of $L^\infty(\nu)$, compact by Banach–Alaoglu. Positivity and row sum are tested against integrable functions. Each coordinate uses an integrable coefficient, hence is continuous for that topology. Add the closed orthant of increases in costs and decreases in reliabilities. For any t strictly below feasible optimum, strictly separate the point $(t\mathbf1,r)$ from this closed convex sum. The separating functional charging costs positively and reliabilities negatively must have nonnegative prices by the orthant. At least one cost price is positive, since some feasible reliability vector exists. Normalize their sum to one. Pointwise minimization is measurable and gives a dual value greater than t. Let t increase to the optimum. A maximizing finite multiplier need not exist. For infeasible reliability requirements separate r from the downward closure of achievable reliabilities alone. Scaling those reliability prices sends the dual to infinity. The same argument with losses only and no reliability constraints gives the minimax identity in Section 3.

These are population comparisons. A single observed sample contains neither its true success labels nor the law-specific cost expectations. The numerical LP, certification of a frozen simulation policy, and distribution-free confidence for an interval are separate claims.

## 5. Numerical checks

Run **python theory/checks.py** from the Stage 5 implementation directory with the Stage 4 Python dependencies. Add **--write** to regenerate the local calculation table. These checks are deterministic.

- All 12,096 combinations of three sample states, two actions per state, three possible cost differences, arbitrary binary labels and seven target reliabilities were checked. Of these, 9,504 are feasible. Exact rational comparisons of the sorted and dual costs are supplemented by 2,548 direct LP comparisons after removing state permutations.
- All 256 binary label tables for two laws, two states and two actions were checked at the likelihood kinks and additional weights by enumerating deterministic choices. A minimax LP allowing randomized actions agreed with the maximum over kinks.
- All 256 analogous label tables for two decision cells at each of two target vectors gave 344 feasible and 168 infeasible problems. Direct primal vertex enumeration was compared with an explicit dual LP, including complementary slackness and unboundedness for the infeasible cases.
- The 16 local coefficients in [local.csv](local.csv) use the Stage 4 population slope and Gaussian constants, with independent conditional-normal integrals in the two integration orders for direct and dual costs. The column named ceiling is the limiting probability reachable at bounded root-n cost as the bound increases. It need not equal existence on the unrestricted path.
