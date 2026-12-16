# Stage 3 performance and restart checks

## What was timed

This is a sizing experiment on the development host, R 4.5.0 with gmp 0.7.5 on Debian 13 x86-64. The host reports AMD EPYC 9V74 and nine available virtual processors. Other processes shared the machine. Use within-host comparisons. Run from stage3 after building the engine.

    bash bench/run.sh /tmp/mti-bench

The argument redirects the timing tables. The script randomizes backend order and uses separate R processes with independently shuffled task order. For each size the two backends receive the same five unsorted lognormal samples, log SD 1.25, from deterministic size and replicate seeds. Each sample has its own repeated-call timing window of at least 45 ms. Counts at c=.90 and .95 confidence are 50, 98, 467, 924, 1835 and 4555 in increasing order of size. The allowance is .10 times the known population SD in raw units. The 20,000-point scaling check uses an arbitrary fixed k=18,200 and no confidence procedure. All comparisons here include R object creation, sorting, and dispatch. Calibration cache priming, explicit collection before each timing window, checksumming and allocation tracing are outside measured windows.

- *fit* computes one constrained hull, with the count supplied. *frontier* materializes the list of changes for the entire empirical curve.
- *common*, *ordinary* and *plugin* use a warm design cache and include calibration and refit as applicable. *ordinary* uses the common adjustment. Only the design constants are cached for the fitted-correlation rule.
- *cold* clears the design cache at each invocation of common inference. *tied* reruns the warm common interface after rounding inputs to one decimal place so the result has count-only status. The tied case still uses exact allocations. At n=50 the design itself forces the full range, so all inference paths bypass the adjustment.

[All timings](timings.csv) include medians, empirical 90th percentiles of the five sample-level times, maxima, repetitions and CPU times. These upper quantiles are descriptive and noisy. Reference here means the Stage 3 interface backed by the legacy rational optimizer. It shares the design cache and normalized numerical inference, including native centering. The benchmark measures the cost of the two implementation paths. It cannot independently validate their shared inferential formulas.

## Results

Times are median milliseconds per call, with the empirical 90th percentile in parentheses.

| n | Fit, reference | Fit, fast | Common, reference | Common, fast | Frontier, reference | Frontier, fast |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | 1.93 (3.55) | 0.225 (0.233) | 3.21 (3.29) | 0.331 (0.405) | 3.11 (8.1) | 0.213 (0.217) |
| 100 | 4.14 (5.98) | 0.261 (0.268) | 8.9 (9.17) | 0.789 (0.957) | 7.57 (9.4) | 0.679 (0.743) |
| 500 | 16.8 (26.9) | 0.335 (0.337) | 26 (39) | 1.04 (1.18) | 73 (102) | 5.25 (5.58) |
| 1000 | 50 (53.4) | 0.462 (0.468) | 48 (81.6) | 1.31 (1.46) | 246 (389) | 9.33 (12.3) |
| 2000 | 74 (94.6) | 0.682 (0.7) | 94 (128) | 1.87 (1.92) | 1,189 (1,398) | 26 (26.9) |
| 5000 | 227 (284) | 1.4 (1.43) | 290 (310) | 3.05 (3.63) | 7,862 (10,014) | 68 (71.2) |

At 5,000 observations the compiled backend took 1.40 ms to fit a single hull, 3.05 ms for common inference and 68 ms to construct the full frontier. Ratios of reference to compiled medians were 162, 95 and 116 respectively. Clearing the design cache before each common call raised the compiled median to 180 ms. The 20,000-observation fit took 4.50 ms (4.79 ms at the 90th percentile). These sample timings do not determine worst-case complexity.

All 210 paired input and result hashes agreed. Comparisons included endpoints and closed counts, inference status and pilot endpoints and counts where returned, and the allowance, start and tilt at each frontier change. Combining the individual SHA-256 strings in sorted design order gives the following result hash.

    ad059b22fc5ee5732448b325b372d84fcfabac6890c26b99fd84b848b5f30873

[Allocation profiles](allocations.csv) trace one warm call on the first sample at each of four sizes. At n=2,000 common inference generated 46 R allocations totaling 0.28 MiB for the compiled path and 239 totaling 1.46 MiB for the reference. Rprofmem omits native heap allocations, including those made by GMP. Whole-process peak RSS before profiling was 106.9 MiB for the compiled run and 87.3 MiB for the reference. These include hashing, other tasks, R memory management and different repetition counts, plus the largest scaling check for the compiled backend alone.

A separate process fitted 500 new 5,000-point samples with common inference without manual garbage collection between draws. Resident memory grew from 70.3 MiB after warm-up to 166.7 MiB at draw 150 and 167.8 MiB at draw 500. The peak was 167.8 MiB and explicit collection after the batch left RSS unchanged. Memory stabilized over this short test. Longer runs and large frontiers still need monitoring.

## Repeatability

From stage3, run python bench/restart.py. It constructs four chunks of 16 inputs, over four laws including reflection and rounding, four sizes, and four replicates, each evaluated with three settings. Worker seeds hash master seed 31071963, the bench3 namespace, law, size and replicate. Each worker is a fresh Rscript process. The same inputs appear across methods. We compare exact serialized CSV bytes of scientific results in fixed key order. Timing fields are excluded.

The serial, two-worker and recovered runs produced the same SHA-256 for all 192 fits.

    14b73b9b2481475ccfa31308384cbab5461fab2ed9b593d0d95c587337254f57

The recovery exercise precommits two chunks, corrupts one, forces a child process to exit partway through another temporary write and leaves a fourth job untouched. It rejects a modified run manifest, preserves one verified chunk and computes three. This tests committed-file recovery under a controlled interruption with one scheduler and a local filesystem. It does not establish durability against power failure, cross-platform reproducibility or concurrent writes by competing schedulers.

## Campaign costs

Timing only the scalar kernels misses several costs. The [article-design smoke test](../smoke/README.md) measures the actual data generation, six fitted procedures per sample, exact Python endpoint check, analytical evaluation, and export on 108 cells. Regenerate the cost table from a retained smoke run.

    dest=$(mktemp -d)
    python smoke/run.py --keep "$dest" --out "$dest" > "$dest/smoke.log"
    python bench/budget.py "$dest" "$dest/smoke.log" "$dest"

The 32-replicate test with one R worker took 20.75 seconds inside the Python runner. Preparation took 1.25 s, the R subprocess 14.27 s and validation, evaluation and output 5.23 s. Inside R, the nine [design totals](cost_by_design.csv) sum to 13.829 s. These include data transfer and the six fits sharing a prepared sample. The observed slowest 32-sample cell (0.284 s) was first in execution order. Startup can dominate a small block. No conclusion about that distribution's intrinsic cost follows.

| Replications per cell | 108-cell method evaluations | Timed R loops, min | Full workflow, min | Original 72 cells, min | Replicate CSV, GiB for 108 cells |
|---:|---:|---:|---:|---:|---:|
| 1,000 | 648,000 | 7.2 | 10.8 | 7.2 | .25 |
| 7,300 | 4,730,400 | 52.6 | 78.9 | 52.3 | 1.80 |
| 10,000 | 6,480,000 | 72.0 | 108.1 | 71.7 | 2.46 |

Linear projection multiplies measured time and raw CSV bytes by requested replications divided by 32. For the 72-cell subset the R component is the measured original eight-law subtotal. Non-loop overhead is allocated in proportion to the number of cells. Replicates are paired, with the same observations reused across content levels at each law and sample size. The table shows scenarios, not an adopted replication budget. The 7,300 scenario targets roughly .005 normal-approximation pointwise half-width near .95. A simultaneous criterion, paired width contrast or tail estimand requires its own precision calculation.

Separately, the [focused Python pilot](../pilot/) processed 16,000 samples with seven procedures and 160 on-disk chunks in 17.78 seconds on two workers, excluding startup, frozen stream replay and final aggregation. This timing includes generated draws, fitting, analytical scoring and chunk writes. The eight measured worker-time totals ranged from 1.41 to 7.97 seconds per 2,000 draws, with the heaviest at n=5,000. Extrapolation at unchanged throughput to 7,300 per cell gives about 65 seconds for this separate diagnostic workload. The methods, precision paths and law mix differ. Do not transfer this throughput to the historical design or count the diagnostic fits as an independent replication of it.

**Recommendation.** Use the compiled backend and reuse each design and prepared sample across methods, retaining rational checks on a fixed subset and on all unusual decisions. Avoid materializing the entire frontier for a single requested budget. Budget for a streaming writer and a bounded queue of chunks. At 7,300 runs per cell the projected CSV alone is much larger than a smoke-test worker. The unmodified smoke harness holds rows in memory and is inappropriate as a production scheduler. The projections omit extra archives, exports other than the replicate CSV in the storage estimate, heavy ECM and Gibbs, additional thresholds, multiple-node overhead and retries. Before scheduling a new campaign validate a production-sized chunk with its exact software, memory and persistence configuration. No confirmation run was launched.
