# Could a finer fixed grid erase the advantage?

The [protocol](protocol.md) addresses this concern with a separate experiment on stream 507. The frozen five-action adaptive policy C and dense adaptive policy E face a fixed rule allowed to randomize over **all real relative budgets** and all twelve named actions. Decisions use the same full sample. There are 40,000 fresh independent samples per law at n=500. This additional study has its own 95% simultaneous simulation confidence statement. Its error allowance is separate from the primary analysis.

## Why finitely many computations suffice

Let L and U be the lower and common internal allowances on a sample. Label actions by $t\in[0,1]$ with $b=L+t(U-L)$. The comparator may use any probability measure across these labels and the extra actions, independent of the sample and bootstrap seed. The individual fits and the budget endpoints still depend on the sample. The comparator does not include arbitrary data-dependent choices of t.

Use Matched for the entire dual cost weight and its reliability price $p\ge0$. The LN price is zero. On each Matched sample define $Q(t)=W(t)-pJ(t)$ in SD units. For every closed bin $B_h=[h/256,(h+1)/256]$, set

$$
Q_h=\min_{t\in B_h}Q(t)
=\min\{W_{\min,h}, W_{+,h}-p\}.
$$

Here $W_{+,h}$ is the minimum width among successful fits in the bin, or infinity if none. The identity follows since $p\ge0$. Treat each named action as an additional singleton bin. Lowering each realized cost to this minimum gives the fixed comparator access to the population law and sample within each bin. Therefore

$$
\inf_t E Q(t)\ge \min_h E Q_h.
$$

The same bound holds for all mixtures by linearity. It can be strict. For policy P, write $T=J_P$ on Matched for the matched comparison, or $T=.95$ for the target comparison. Against adaptive cost law j the paired contrast is $Q_h+pT-W_{jP}$. The minimum expectation over j and h lower-bounds the minimax gap by the [dual argument](../dual/README.md). This bound even relaxes the comparator's LN reliability constraint and ignores its LN width. Thus a positive limit cannot be explained by the cost of satisfying additional LN requirements. We still check adaptive reliability on both laws.

To evaluate a closed bin, order the exact profile changes by internal budget. At each boundary take the last change at or below it. Every fit between the two resulting indices occurs in the closed bin, and every fit in the bin is present. Width decreases with the allowance, so the last fit and last successful fit suffice. Success itself need not be monotone. If L=U every bin contains the same fit. Exact rational comparisons use binary floating-point L and U as given, without rounding the continuum of intermediate budgets. The named numerical controls are included separately. Results cover this mathematical interpolation. Different finite-precision implementations that select outside a bin need separate verification.

## Inference

Use the paired one-sided betting lower limits of [the finite-menu supplement](../dual/README.md). The only possible negative tail requiring a correction arises from the subtracted adaptive width. Taking the smallest of the 536 lower limits at error .01 gives a single valid lower limit at error .01 for each gap, since coverage at its fixed true minimizing contrast suffices. The computed bin attaining the smallest bound is descriptive. The implementation skips full inversion when the current smallest adjusted lower limit still rejects the null for another contrast. Monotonicity ensures that contrast cannot reduce the minimum. The other four statements are the individual lower limits on policy reliabilities, each at error .0025 by bounded-mean KL inversion. All calculations integrate out the final deployment randomization. The four gaps and four reliability limits together spend at most .05.

Prices [30,28,21] for C matched, E matched and either .95 comparison came from [validation](prices.json). Rounding or suboptimality in setting these nonnegative prices can reduce power. It cannot invalidate an independent evaluation.

## Supplemental results

| Policy | LN reliability (lower limit) | Matched reliability (lower limit) | Mean widths, LN and Matched | Matched gap lower limit | Gap lower limit at .95 |
|---|---:|---:|---:|---:|---:|
| C | .96886 (.96576) | .97153 (.96856) | 7.498, 10.709 | .63815 | .08655 |
| E | .96773 (.96457) | .97025 (.96721) | 7.071, 10.321 | .99805 | .47514 |

Values in the lower-limit columns are rounded down. [Costs and rates](rates.csv) and [contrasts](gaps.csv) give more precision. Positive lower limits mean that every feasible fixed mixture in this family has larger worst-law expected standardized width than the specified adaptive policy. These limits concern the maximum across the two laws. They do not compare the policies to each other. They also do not certify the existence of a feasible population comparator, and the observed gap under the lower relaxation is not the exact efficiency gain.

In the target-.95 comparison, the largest number of clipped LN draws in a contrast was one. The stated deduction was applied in every LN bound. No replication was dropped. The conclusions concern the two specified simulation laws and single design with the policies already selected on independent data. They give no distribution-free guarantee.

## Verification

From stage5-implementation after the shared library build use

    python continuum/compare.py test
    python continuum/checks.py
    python continuum/compare.py lock --jobs 4
    python continuum/compare.py evaluate --jobs 4

The lock regenerates validation prices from stream 503. For independent comparisons use --out pointing to an existing empty directory on the last two commands and --prices pointing to that directory's prices.json on the last. Checks include synthetic rational knot sets, coincident bounds and threshold equality. On stream 501 we independently recover 25 matched sets of named actions and policy outcomes and check the pricing inequality at named grid actions against the neighboring bins. Ten synthetic studies compare the fast minimum inversion with exhaustive inversion. The first 32 Matched samples in stream 507 additionally compare each bin minimum against an exhaustive scan of its successful fits. The hashes in rates.csv apply SHA256 to raw sample bytes per draw, then to concatenated binary digests in blocks of 250 and finally across blocks per law.
