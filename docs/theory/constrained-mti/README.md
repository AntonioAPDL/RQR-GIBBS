# Joint finite-sample tolerance inference

Read [Article direction](ARTICLE_DIRECTION.md) for the relationship to the
current manuscript and [theorem notes](MTI_Theorem_Notes.txt) for a plain-text
summary. The standalone reports are MTI_Joint.tex and Constrained_MTI.tex.
Build each twice with pdflatex. Generated PDFs are ignored by this repository.

The main experiments use the previous procedure in joint.py as a baseline.
For the earlier companion study run population.py, joint.py, joint.py
--blocks-only and check.py in that order. Run python bridge.py to reproduce
manuscript_counts.csv and the large-allowance checks. bridge.tolerance_interval
implements the predeclared full-budget shortcut for one bounded sample.
It is separate from the experiments below.

## Fit one sample
Run Python in this directory after installing numpy and scipy. Tested with
NumPy 2.3.5 and SciPy 1.17.0.

    import numpy as np
    from methods import select, design
    x = np.random.default_rng(77).beta(2,5,200)
    lo,hi = select(x,0,1,.025,c=.90,alpha=.05,methods=('nested',))['nested']
    print(lo.item(), hi.item(), design(len(x),.90,.05))

Bounds 0 and 1 are known physical limits in this example. Never infer these
from the data. Supply the displacement allowance in original response units.
Inputs are one finite distinct iid sample or one sample per row with common n.
For continuous laws on a known finite range, 0.5 <= c < 1, 1e-6 < alpha < 1.
A result equal to the full known support is a valid fallback. design returns
(k, alpha minus scan failure) or None for insufficient observations. Keep the
actual returned endpoints. Rounding or enlarging can affect displacement.

Choose a single procedure before fitting. Methods are nested, guard, count,
edge, mix, blend, rank and integral. The 'content' option is an unprotected
comparator for mean displacement. The 'prior' label means the preceding
joint procedure, not a Bayesian prior. See joint.py. Do not take the shortest
across individually certified outputs. No distributed services or data needed.

Optional 'mc' requires mc=(100000,.0001,None) with independent randomisation.
For a reproducible deployment draw an independent seed once, log it and keep
it fixed across batches of a design. The code caches the calibration within
the process. Never reroll to obtain a better result. Page 11 gives the scope.
For a deterministic result use 'nested'. tail.py requires a scientifically
valid tail bound and can produce infinite endpoints.

## Reproduction
From the unpacked directory run:

    python verify.py
    for group in 0 1 2 3 4; do python compare.py "$group"; done
    python collect.py
    python table.py
    python overlap.py
    python test_mc.py
    python tail.py

The five compare jobs can run concurrently. collect.py requires all five.
compare.py overwrites part files, collect.py rebuilds results.csv, the other
study scripts overwrite their respective outputs. The evaluation seeds start
at 521016. Weights and method configurations were informed by exploratory
runs on separate seeds. The optional calibration study reused the final
evaluation samples. Each calibration is shared across settings with the same
n and c. Simulation errors conditional on a calibration omit variation
between independent calibrations. The deterministic comparison is primary.

results.csv contains all 46 settings and 11 rows per setting. success
requires both inequalities. miss_content and miss_shift can overlap.
fallback means the full support. near_full means width above .95.
change and se_change concern paired differences relative to the previous
rule. B labels give beta shapes. 'modes', 'rare', 'rare2', 'spike' and
'compressed' are specified in compare.py. See simulation_budget.csv for
the exploratory MC comparison and overlap.csv for its separate pilot.
tail.csv reports infinite widths as inf. All finite-sample statements
assume exact arithmetic. reserve.py and scan.py use integer arithmetic
for the key reserves; scipy beta quantiles, convolutions and log products
are numerical. This is a research reference implementation. For larger n,
batch rows: search memory grows with rows times (n-k+2)^2. Additional
work is needed for extreme numerical tails or regulated use.
