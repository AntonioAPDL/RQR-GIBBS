# Why objective accuracy cannot certify the selected count

This note concerns the historical Gaussian mode. The unpenalized Stage 3 estimator solves a different optimization problem. This is a direct calculation for the audit, with no claim of priority.

## Gap bound

Let $q$ denote the **fitted** target, $t=\lambda/\omega>0$ the root-prior precision divided by the learning rate, and $m=nq-t$. Write $s=L+U$, $v=LU$ for the sum and product of the two reported roots. As in [Stage 1, Theorem 11](../../stage1/MTI_Stage1.tex), the fixed-tilt objective divided by the learning rate is

$$
G(s,v)=\sum_i\rho_q(x_i^2-sx_i+v)-nq\delta(s-2\bar x)+t(s^2-2v)/2 .
$$

Here $\rho_q(r)=qr+(-r)_+$. Suppose the largest multiplicity is less than $m<n$, so the fixed-tilt solution has distinct roots. Sort $x_i(s-x_i)$ **in decreasing order** as $z_1(s),\ldots,z_n(s)$. With $j=\lfloor m\rfloor$, define

$$
V_m(s)=
\begin{cases}
\{z_{j+1}(s)\},&m\notin\mathbb Z,\\
[z_{j+1}(s),z_j(s)],&m\in\mathbb Z.
\end{cases}
$$

Put $r_m=\min(m-j,j+1-m)$ for nonintegers and $r_m=1$ for integers. For any reported pair of roots, with $s_*$ the optimal sum and $G_*$ the optimum,

$$
G(s,v)-G_*\ \ge\ \frac{t}{2}(s-s_*)^2+
r_m\,\operatorname{dist}(v,V_m(s)).
$$

**Proof.** At fixed $s$ the dependence on $v$ is $mv+\sum_i(z_i(s)-v)_+$ up to a constant. Its slope between knots is $m-\#\{i:z_i(s)>v\}$. The minimizers form precisely the displayed interval or point, and the magnitude of the slope outside is at least $r_m$. Integrate that bound. Subtracting $ts^2/2$ from $G$ leaves a jointly convex function. Minimizing that function over $v$ preserves convexity. Thus the profiled objective is strongly convex in $s$ with modulus $t$, which gives the other term. The unconstrained minimization over $v$ is legitimate since all knots satisfy $z_i(s)\le s^2/4$ and the multiplicity assumption puts the optimal product strictly below that boundary. This proves the claim.

For an objective gap bounded by $g$, $|s-s_*|\le\sqrt{2g/t}$ and

$$
\operatorname{dist}(v,V_m(s_*))\le
g/r_m + \max_i|x_i|\sqrt{2g/t}.
$$

Indeed each order statistic of the affine functions is Lipschitz with constant at most $\max_i|x_i|$. At integer mass the distance is to a set. Even exact optimization can leave a choice of width at the unique optimal sum. The narrowest solution takes the **largest** product in this set. Close to an integer the bound can be arbitrarily poor. A tiny change to an endpoint can change a closed count at an observed value even when the roots themselves are well localized.

## A sharp example

Take $x=(-10,-1,1,10)$, $\delta=0$, $t=1/4$, $q_0=9/16$. Symmetry and strict convexity of the profile in $s$ imply $s_*=0$. At $q_0$ the effective mass is two. Every $[-h,h]$ with $1\le h\le10$ is optimal. A width tie convention within the solution set is therefore essential. For $q=q_0\pm2^{-53}$ the effective mass is $2\pm2^{-51}$. The optimal width is 2 below and 20 above. The larger and smaller hulls have closed counts 4 and 2. Choosing the wrong extreme costs only $99\cdot 2^{-51}$ in objective value. This realizes the inverse sensitivity to $r_m$ in the product coordinate.

At $n=500$ with $q$ written as .9985, the intended decimal gives $m=499$ exactly. Taking the nearest binary64 value as an exact rational instead gives $m=499+61/2^{51}$. Rounding the intermediate product in floating point can again change which branch is used. See the [menu audit](../history/) for the actual differences. Distinguish fixed-target precision, policy, optimizer convergence and tie convention before replacing the historical solver. Changing a target by snapping it to a convenient grid changes the decision problem unless that grid is the specified input.

Run `python results/conditioning.py` from stage3. The exact script tests the example and compares 17,328 candidate objective gaps with the bounds. These arithmetic checks supplement the proof. They do not make objective-based screening safe.
