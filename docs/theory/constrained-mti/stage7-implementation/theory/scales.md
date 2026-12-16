# Measuring a tolerance in displacement standard errors

[Constants](scales.csv) · [Recalculation](scales.py) · [Simulation populations](../../stage5-implementation/stress/transfer_laws.py)

Fix $c=.90$ and $\gamma=.95$. The MPI here is the population interval with probability $c$ whose retained mean equals the overall mean $\mu$. The displacement of a window starting at rank $u$ is

$$
d_c(u)=c^{-1}\int_u^{u+c}Q(t)\,dt-\mu.
$$

It has a unique zero $u_0$ because it changes sign and has positive derivative $[Q(u+c)-Q(u)]/c$ on the interior. Put $a=Q(u_0)$, $b=Q(u_0+c)$, $J=1_{[a,b]}(Y)$. The displacement score is $(J/c-1)(Y-\mu)$. Its variance follows by expanding its square,

$$
v^2=\operatorname{Var}(Y)+[(1/c-1)^2-1] E[J(Y-\mu)^2].
$$

The score has mean zero and is orthogonal to $J-c$ by mean preservation. The scale $v$ generally differs from the population SD. The ratio $r=\sqrt n e/v$ indexes local alternatives in the theory. It can be evaluated with known population moments in simulation. The analyst still supplies an absolute tolerance $e$ before fitting.

| Population | Left rank | Upper rank | $v$ | $v$/SD | Width derivative in rank |
|---|---:|---:|---:|---:|---:|
| LN | .094793 | .994793 | 3.2308 | .7617 | 2,048.88 |
| Matched | .098448 | .998448 | 13.8589 | .7225 | 71,071.42 |
| Stretch | .098442 | .998442 | 6.8571 | .8427 | 29,873.53 |
| Exponential | .080398 | .980398 | .6357 | .6357 | 49.93 |
| Normal | .050000 | .950000 | .6680 | .6680 | 0 |

The derivative is $Q'(u_0+c)-Q'(u_0)$. For the unit exponential it equals $c/[(1-u_0-c)(1-u_0)]>0$. For $Y=\exp(hZ)$, where $Z$ is standard Gaussian restricted to $Z<t$, the quantile derivative is $h Q(u)\Phi(t)/\phi(\Phi^{-1}(u\Phi(t)))$. At the tabulated endpoints its sign comparison follows also from $\log(a)+\log(b)+2h^2>0$. LN uses $h=1.25$, $t=\infty$. Matched uses $t=3.5$ with the Stage 3 shape $h\approx1.85021215$ that reproduces LN skewness. Stretch multiplies the LN upper quantile derivative by three above rank .99 while leaving the lower derivative unchanged. Its density has a jump at that rank. Both MPI endpoint neighborhoods avoid the jump. Claims requiring continuity throughout the support must either weaken that assumption or exclude this design. The normal is stationary by symmetry. The CSV omits nonstationary oracle quantities for that law.

## Why extrapolation requires care

The expected number of observations above $b$ is $n(1-u_0-c)$, and the probability of observing none is $(u_0+c)^n$. At $n=500$ these pairs are 2.60 and 7.35% for LN, 0.78 and 46.01% for Matched, 0.78 and 45.86% for Stretch, and 9.80 and 0.0050% for the exponential. Thus, on nearly half the samples from the two most extreme designs, a sample-bounded fit cannot reach the MPI upper endpoint. Other intervals may still satisfy a positive tolerance. This calculation concerns endpoint sparsity only.

At $n=500$, setting $e$ to .05 SD gives $r=1.468$ for LN and $1.548$ for Matched. At $e=.50$ for Stretch the ratio is $1.630$. The columns M500 and O500 evaluate the limiting formulas at these arguments. Each is a diagnostic for a hypothetical sequence with that fixed ratio. Neither is a finite-sample probability bound on the corresponding design.

## Numerical checks

Run from the Stage 7 implementation directory with Python, NumPy, pandas and SciPy and assertions enabled.

    python theory/scales.py

The first calculation solves the rank equation using closed-form partial moments. An independent quadrature integrates the transformed latent variable, recovers the mean, SD and both MPI endpoints, and evaluates the squared score separately inside and outside. Gaussian quadrature in latent coordinates uses $[-16,16]$ truncated at $3.5$ for Matched, with a break at the stretch hinge. The exponential calculation integrates over $[0,100]$. The omitted tails are negligible at the check precision. For example $E[\exp(2h Z)1_{Z>16}]=\exp(2h^2)\Phi(2h-16)$ for an unrestricted standard Gaussian. Derivatives are checked by centered four-point differences. These are numerical consistency checks, not exact arithmetic certificates.

The script re-solves the scan convolution and compares with the inherited threshold $z=2.587541688619428$. It integrates normal densities directly to check the two threshold equations independently of evaluating their CDFs. At .95 joint reliability the nonstationary oracle root is $1.69501015$ and the local minimax root is $2.00105759$. At the former the local minimax success is $.905529$. The squared root ratio $1.393717$ compares the local thresholds at the same underlying scale. It supplies no finite-sample prescription. The output file preserves binary64 values for deterministic reuse.
