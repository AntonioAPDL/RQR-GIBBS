# What carries over to the archived MTI fits?

There are two directions to the correspondence. A narrow empirical solution can be reproduced as a mode by changing the inputs. In reverse, a mode is an empirical minimizer at its effective mass and tilt. **Returning the tightest empirical minimizer in this reverse step can shorten an archived interval.** The archives illustrate why the distinction between the set of minimizers and a chosen representative deserves explicit mention in the article.

## Which historical calculation is under review?

We used the November 15 fixed-prior evidence and the [Stage 3 reconstruction](../../stage3/history/README.md). In [main.tex](../../../../../main.tex), equations labelled `eq:mti-computational-loss` and `eq:mti-generalized-posterior` use raw roots $a,b$, tilt $\delta$, fitted content $q$ and learning rate $\omega_{\mathrm R}$. The [supplement](../../../../../rqr-gibbs-supplement.tex) gives the penalized score equations near lines 1258–1278. Here $L,U$ denote the sorted roots, $d$ the input tilt, $s=L+U$, and $t=\lambda/\omega_{\mathrm R}$. The independent $N(0,2^2)$ priors and unit learning rate give $t=1/4$ and penalty $(L^2+U^2)/8$.

The analyst supplies the root prior and learning rate. Each sample generates a menu of contents around a precomputed scan reference, with zero and offsets in sample SD units around a shortest-window tilt. A checked ECM fit is ranked by width among eligible candidates. The archived tie rule uses fitted content, absolute distance from the central tilt, lower root and candidate number in that order. A Gibbs summary at the selected target is a separate output. This audit concerns the ECM decision.

The Dirichlet process for responses has concentration one and base $H=N(0,4^2)$. With closed count $N$, eligibility at $c$ uses the upper beta tail with shapes $N+H(I)$ and $n+1-N-H(I)$. The article uses .995 except at $n=1000,c=.99$, where it uses .996. All reconstructed examples here use .995. In the article $\gamma$ denotes this posterior cutoff. The scan calculation here instead targets simultaneous confidence .95. The [Stage 2 identity](../../stage2/scan.md) makes the posterior gate equivalent to the closed count check $N\ge k$ at the particular cutoff $\Pr\{\operatorname{Bin}(n,c)\le k-1\}$. At $n=100,c=.90,k=98$ this equals .9980551153. The historical .995 and the count check can disagree.

## Stored application winners

[Results by response](winners.csv) use 1,502 training sets of size 100 per response. Splits overlap. Interpret the frequencies as archive descriptions. Each sample retains the original reporting units. We used the stored ECM target with $q$ recovered as a short decimal, as in [Stage 1](../../stage1/mode_audit.py), and checked both the decision and its fixed-target global optimum. Every winner under both optimizers passed .995 and included at least 98 observations. Maximum objective excess was $8.50\times10^{-12}$ and maximum endpoint discrepancy was .000264.

| Operation on each training set | Tensile | Weight RSD |
|---|---:|---:|
| Remove the prior at the historical input, objective unbounded below | 71 | 1,155 |
| Keep the exact historical mode, effective mass equals 98 | 0 | 1,127 |
| Use its effective mass and tilt, tight empirical solution narrower | 0 | 1,153 |
| Same reduction with effective mass exactly 98 | 0 | 1,127 |
| New experiment at zero allowance, unchanged Gaussian inputs give E | 56 | 1,501 |
| Compensate only the mass, nominal tilt zero gives E | 59 | 1,502 |
| Compensate both inputs, recovered E | 1,502 | 1,502 |

For the reverse step, set $m=nq-t$ and $d_{\rm eff}=[nq(\bar x+d)-ts]/m-\bar x$. The script reconstructs both endpoint weights, checks their capacities and verifies equality of the unpenalized objectives at the old mode and the tight hull. The width reduction exceeded $10^{-6}$ in all 1,153 cases and reached .67943 in weight RSD units. No observation or DP eligibility was lost in these particular reductions. Moving an endpoint inward through an empty gap can preserve the observed count while changing the base mass and population content. It also changes the root sum and hence the Gaussian penalty comparison. These reduced intervals need not be Gaussian modes at the original input. In 1,127 weight cases the decimal $q=.9825$ places the effective mass exactly at 98, so the precision convention is scientifically relevant to this diagnostic.

The last three rows are a controlled exercise with the same samples. Set $b=0$, $k=98$ and take E to be the tight empirical solution at $(k/n,0)$. Compare the exact Gaussian mode at $(k/n,0)$, then at $((k+t)/n,0)$, then at $((k+t)/n,t(s_E-\bar x)/(k+t))$. The final comparison uses E to construct the input and independently optimizes the penalized objective. It checks the algebra. There is no inference that the old selection rule chose E. Equality of both endpoints is tested in rational arithmetic. In the CSV, `n` counts fits, `effective_shift` is mean absolute tilt change, `max_tight_excess` is maximal width reduction, `exact_E` counts historical exact winners equal to E, and `G_E`, `M_E`, `R_E` count matches in those three comparisons.

## Reconstructed menus

We reranked all 1,640 candidates in the 17 retained [Stage 3 reconstructed menus](../../stage3/history/comparison.csv). The raw discarded historical fits are unavailable. We reused the retained candidate traces and recomputed the exact optimization, counts and gate. As in the Stage 3 binary analysis the inputs are exact representations of doubles, including $q$. This differs deliberately from the decimal winner audit. In particular, $nq-t$ may be just above or below an integer. The [earlier precision checks](../../stage3/history/boundary.csv) document this sensitivity.

1. Global Gaussian optimization changed 29 counts and 12 DP decisions relative to checked ECM, with all 17 winner indices unchanged. Only 432 of 1,640 modes were tight at their mapped empirical inputs. This frequency includes the deliberately extreme candidates that the grid discards.
2. Replacing the DP gate by $N\ge k$ at fixed binary modes changed 51 eligibility decisions. In the severe lognormal case `sim55001`, the winning candidate changed from 44 to 36. The shorter span had posterior probability .994967, below .995.
3. Allow the tilt at each old $q$ to vary between the smallest and largest inputs in its menu, keeping the count check. For every sample we found a mode attaining the shortest $k$-point span. This proves optimal width on that expanded menu since any eligible interval contains a $k$-point span. Only three discrete count-screened menus were strictly wider, all weight RSD. In `app1503` width fell from 2.41295 to 2.01000. The interpolated fit also passed .995. We imposed no restriction on mean displacement in this comparison.

For the width certificate at $[A,B]$, let $J$ be the strict interior indices, $r=nq-t-|J|$, and $u$ the aggregate weight at $A$. Vary $u$ between $\max(0,r-N_B)$ and $\min(N_A,r)$, where $N_A,N_B$ are the endpoint multiplicities. Intersect the resulting affine range

$$
d(u)=\frac{\sum_{i\in J}x_i+uA+(r-u)B+t(A+B)}{nq}-\bar x
$$

with the menu's tilt range at that $q$. At a midpoint of the intersection, rerun the exact mode solver, including its width tie rule. Accept the certificate only for exact endpoint agreement and zero primal-dual gap. [The menu table](menus.csv) rounds the witnesses for display. The script recomputes them exactly. In the three full-span samples $k=n$, $q=(k+t)/n$ would exceed one. Their witnesses exploit the distinction between the closed count and fractional mass. They make no claim of matching the latter.

## Reproduction

Run from this directory with Python, pandas and SciPy. The first command uses only repository inputs. The second checks the optional menu table against Stage 3 traces. If traces are unavailable, follow the [Stage 3 instructions](../../stage3/history/README.md) with `HISTORY_KEEP=1` and pass its printed private directory's `work` subdirectory. No raw records are added to this branch.

```bash
python3 -B archive.py
python3 -B archive.py --menus /path/to/private/work
```

Append `--write` to regenerate the corresponding CSV. The check compares stored decimal summaries within relative tolerance $10^{-10}$ and absolute tolerance $10^{-13}$. The code uses rational certificates for optimization, ordinary numerical Gaussian and beta CDFs for eligibility and the [exact count solver](../../stage2/scan_check.py) for $k$. The reconstructed menus are a purposeful subset. They support no general ordering of the procedures and provide no new repeated-sampling or posterior uncertainty guarantee.
