# Supplemental stream 507 protocol

Frozen before generation of 507. This is a separate study from the finite-menu comparison. Use the same laws, n=500, c=.90, γ=.95, fixed e=.10 generating SD in response units, seeds [31071963,507,h,500,i] with h=1 for LN and 2 for Matched, i=0,...,39999. Use suffix 1 as in study/loader.py for the bootstrap. No refitting of the frozen policies. No pooling with earlier experiments.

The fixed comparator can randomize by any distribution on t in [0,1], using b=L+t(C−L) with L and C the lower and common allowances of each sample. Add all twelve named actions of the dense guarded menu as further choices. Mixing weights cannot depend on the observations. Compare against locked policies C and E separately, at their own population reliability vectors and at the common target .95. The criterion is maximum of the two expected widths in the respective population SD units. Use the dual inequality even if the price on the LN reliability constraint is zero.

Use all cost weight and the only potentially nonzero reliability price on Matched. Preselect that price for each comparison on validation stream 503, maximizing over integers 0 through 100 the minimum sample average priced cost among 257 evenly spaced endpoints and twelve named actions, plus price times estimated target reliability on Matched. Choose the first maximizing price. The finite validation grid only sets the price. Its accuracy cannot invalidate the independent bound.

Partition t into 256 closed bins. Do all knot comparisons using the supplied real budgets represented by exact binary rationals, including both endpoints. For the named actions retain the numerical action used by the deployed menu. For each bin and replication take the minimum priced cost over all distinct guarded fits attainable in that bin. This lower relaxation allows the comparator to change t within its bin after seeing the sample and the population. It covers all real t. Include all named actions alongside the bins. Use the one-sided product test of ../dual/README.md, including the same shift and tail correction, on each paired contrast at level .01 with fixed betting fraction .12 when subtracting a Matched cost and .20 when subtracting an LN cost. Take the minimum lower limit among all bins, names and adaptive cost laws. The fixed true minimizer argument applies to the finite set of expected lower relaxations.

Allocate .01 per scalar lower width-gap result (two policies by two targets). Use one-sided bounded-mean KL inversion at level .0025 per policy and law for the four reliability checks. This gives .05 familywise error for this supplement alone, using analytically averaged final policy randomization and independent simulation replicates. No separate claim for any individual bin. Report all results, including negatives. No extension or optional stopping.

Policy and menu SHA256 fingerprints

    96140b321163bad8063f4ad7128b8a2e018772eb4bb037109c4fdda05ee450ad  ../study/locked.json
    507e7d7473a0a724b0e3c589c86fd0f98cd0d767ce63c236ddceed558ee43535  ../study/menu.py
