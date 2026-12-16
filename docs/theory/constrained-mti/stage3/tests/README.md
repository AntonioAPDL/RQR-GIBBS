# Stage 3 validation

Run from the directory containing `engine` and `tests` with `bash tests/run.sh`. The command verifies frozen input hashes, regenerates fixtures in a temporary directory, builds the shared library when absent or older than the kernel source, and checks the original estimator and both new backends. Use a fresh build when changing toolchains. The test runtime requires the engine build dependencies, R with gmp, Python with NumPy, SciPy and pandas, and GNU sha256sum. Run Python without optimization so assertions remain enabled.

The original suite ran successfully first on an archive of 9ae4509. The tests here use the frozen Stage 1 and 2 files directly. The preparation host had R 4.5.0, gmp 0.7.5, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. See [the hash manifest](baseline.sha256) for exact inputs.

## Coverage and outcome

| Check | Result on the development host |
|---|---|
| Original Python rational and penalty checks | 5,252 fixed-mass cases and 1,932 Gaussian-mode cases passed |
| Original Python atomic audit | 8,512 designs, 45,320 allocation checks and 74,932 band comparisons passed |
| Original scan audit | 6,027 exact CDF comparisons, 1,148 threshold checks and six larger critical pairs passed |
| Frozen R assertions, first on Stage 2 and then on each Stage 3 backend | 3,648 exact fits, 1,000 ordinary comparisons, 180 count checks, 15 Gaussian roots and 72 paired fits passed per run |
| Additional independent endpoint enumeration, per Stage 3 backend | 5,899 rows across 177 designs passed |
| Scale regressions and fitted-budget checks | 56 extreme transformations and 72 paired inference configurations passed |

The rows describe different tests. They share inputs and intermediate quantities, and their counts should not be added as independent trials. The hash check and `check_tables.py` verify earlier evidence without regenerating the earlier full simulation campaigns. The Gaussian-mode tests apply to the earlier Python penalty solver. They do not certify any ECM selection menu. The new reference backend uses Stage 2 exact hull routines but shares the Stage 3 numerical inference wrapper and count design with the fast backend. The separate original Stage 2 run preserves a comparison without that wrapper.

## How the independent tests work

[oracle.py](oracle.py) enumerates every pair of distinct support points, also allowing one-point hulls. A proposed pair must fully allocate all interior observations. Let the remaining mass be r and the endpoint capacities be A and B. The left allocation can range from max(0,r−B) to min(r,A). Since the moment is affine on this range, the attainable tilt interval follows from the two end allocations. Each candidate is checked at the nearest feasible tilt to zero or at the prescribed fixed tilt. Exact fractions determine the winner and its primal–dual identity. A singleton uses the coincident-root convention for the width infimum. A separate closed-membership search enumerates all ordinary intervals.

[hulls.R](hulls.R) compares exact endpoints, width, fractional start, tilt, closed count, ordinary displacement and mass. The 5,899 rows consist of 2,314 band checks, 368 frontier changes, 664 fixed tilts, 1,095 ordinary at-least and 1,095 ordinary exact-count checks, and 363 binary64 stress cases. The latter include nearest floating neighbors on both sides of a threshold, with zero left unchanged where a smaller nonnegative value does not exist. The complete frontier is evaluated at all distinct endpoint-box thresholds, intervening midpoints and infinity for each design. Tests include ties, fractional masses, near-collisions, subnormal observations and huge dynamic ranges. For the exact-start outputs the test also reconstructs positive weights and verifies mass, moment and the reported hull.

[legacy.R](legacy.R) evaluates the original R test file in a separate environment, replacing only its source command and dispatching four model calls to the requested backend. [inference.R](inference.R) independently recalculates influence scales on moderate inputs, integrates the conditional Gaussian probability, checks the supplied budget using exact membership, and repeats pilot and refit comparisons on transformed observations. It also checks the local threshold at equality, invalid requests, ranged and full-line returns, permutation invariance, a reflection with width ties, stale prepared handles and cache identity. At n=2 and confidence 0.01, the decimal content 9/10 permits the range while binary64 0.9 is slightly larger and fails eligibility.

For the original scale regression the data are the squares of i/500 with allowance .01. Multiplication of both data and allowance by 1e−180 and 1e170 reproduces the Stage 2 count-only response. Both new backends preserve membership and adjustment in the tested extreme transformations, including reflection. These checks do not guarantee binary64 inference in every dynamic range. Exact threshold tests do not establish the finite-sample success of a population displacement procedure.
