# Exact audit of the reachable allowance

Run `bash run.sh` with a C++17 compiler and GMP C++ headers. The script compiles one single-threaded program in a temporary directory and compares both stored outputs byte for byte. The `--write` switch regenerates the tables. The `--fixtures` switch regenerates only the TSV. The [solver definitions from Stage 8](../../stage8-implementation/validation/audit.cpp) are included up to the first fixture routine. No production or Monte Carlo code is called.

[Counts](results.txt) refer to a deterministic test grid. They say nothing about how often a population will produce a given configuration.

## Inputs

We use all 381 subsets of four to eight distinct elements from the integers −4 through 4. With each admissible integer weight from 2 through n−1 there are 1,200 sample and weight combinations. Four extra combinations test duplicates of multiplicity below k, nearly coincident observations with separation 1e−9 and very large spacings. The distinct-root problem at multiplicity reaching k is outside this grid.

For each sample and k the grid includes zero, empirical knots, centered rank transitions, tight-block entry values and the onset of each absolute displacement, plus unit and large allowances. The three interior quarter points of each resulting interval probe open cells as well. We use as caps the distinct values among b, b+1/8 and the larger of b and the maximum absolute empirical displacement. The centered penalty uses t=1/4, H=5/8.

## Independent computations

At fixed root sum the empirical loss in the product coordinate reduces to sorting affine functions of the sum. Enumerating intersections of those functions gives a chart optimizer independent of the rank-slice geometry. At a fixed nominal tilt the centered penalty fixes the sum for all modes. Recover the effective displacement from this sum. A second calculation inverts the graph of empirical moments on pinned open segments and variable-sum knots, with the outer two gaps treated as unbounded. Both methods gave the same 117,840 signed edges.

For 58,920 nominal bands the chart and rank algorithms agreed. A third calculation projected each of the two cut sums and admitted each strictly interior whole block. It reproduced the same set of narrowest modes, retaining all width ties. The signed-band minimum without the restriction on sums splits the difference between the outer symmetric width and the centered width into two nonnegative costs. The first was positive 2,888 times, the second 16,280 times and both were positive together 8 times. Equality of the outer and centered widths occurred 39,760 times. In every equality case the centered optimal set was precisely the outer optimal pairs with a feasible witness in the nominal band.

We checked both clipped increment bounds and monotonicity with the slope bound on adjacent grid points. Independent comparisons against first entry of the signed reach verified 250,618 absolute threshold decisions. In 10,450 cases with 11k at least 6n and positive increment, at most one new whole-window knot per direction entered the symmetric band. On each new knot, k times the positive increment was strictly less than H times its neighboring block moment gap in the inward direction. Two additional exact examples outside the totals exercise low mass and an inward move. The [theory](../theory/exact.md) explains why the high-mass outward result needs qualifications.

Of 155,781 capped allowance trials, 22,529 clipped the outer reach. For each trial we checked the direct and approximate empirical pairs against the chart search and verified that nearest-width projection has no larger absolute width error than the direct rule. The error bound used the two projected edge widths and the symmetric lower bound. The direct and one-evaluation rules chose different leftmost pairs in 20,100 trials. A positive allowance need not increase after correction. In 21,968 bands the reach was smaller than b even with b at most the outer empirical radius.

## Coordinate checks

Under positive scaling or reflection with translation by 100,000,000, all 2,860 transformed checks reproduced the corresponding optimal sets, including the signs and order of the two edges. Keeping the prior center at zero reproduced the translated nominal-band calculation and changed the optimizer from the translated original in every such stress case. This is an intentionally extreme coordinate shift.

For the approximate rule the baseline pair must transform with the observations. Using the leftmost baseline on both a sample and its reflection can change the *width*. With sample (−4,−3,−2,1,2), k=3, b=23/15 and e=9/5, the tied baselines [−3,1] and [−2,2] lead to final widths 4 and 2. The [test record](results.txt) reports 296 cap trials with this behavior. Exact reflection after the tie decision requires exchanging left and right conventions.

## External checks

The [fixtures](fixtures.tsv) contain one pair of dyadic allowances per distinct sample and k. The observations are sorted, comma delimited. L and U are the leftmost narrowest centered mode. dm and dp are signed effective edges. TL and TU are the direct empirical fit. T1L and T1U use the one-evaluation approximation. Only this export rounds rational outputs to floating point. Read the TSV with a tolerance of 1e−12 when comparing the endpoints and edges with the compiled simulation implementation.
