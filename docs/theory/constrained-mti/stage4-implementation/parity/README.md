# R interface and cross-implementation checks

Run from `stage4-implementation`. Build the two shared libraries first. Dependencies are those of [Stage 3](../../stage3/RESULTS.md), including R gmp and GNU MP headers and libraries.

    bash ../stage3/engine/build.sh
    bash study/build.sh
    python parity/kernel_check.py
    Rscript --vanilla parity/wrapper_check.R
    python parity/check.py

## R usage

[mti4.R](mti4.R) supports univariate, absolute, fixed positive allowances and fractional hulls. This research interface is a thin extension of [mti_infer](../../stage3/engine/README.md). Source it once in a fresh R session. A deterministic example follows. The external variance below corresponds to a uniform variable squared and is supplied only as an illustration.

    source("parity/mti4.R")
    p <- mti_prepare((seq_len(500)/500)^2)
    a <- mti4_infer(p, "0.01", seed=c(12345,0))
    b <- mti4_infer(p, "0.01", method="anchor", variance=4/45)
    a[c("status","joint","k","bootstrap","budget","fit")]
    b[c("status","joint","k","anchor","applied_scale","fit")]

The exact census and adjusted hull selection follow Stage 3. A common pilot fit provides closed membership and oriented influence values at a power-of-two normalization. The score bootstrap sorts those values first, so a matched seed under reflection samples the same oriented score ranks when the sign reverses. The seed consists of two integers in [0, 2^31), low word first. It represents low + 2^31 times high. Changing the seed changes computational randomness. A repeated seed and sample with larger B reuse the original draws as a prefix.

The probability is the confidence divided by the standard normal CDF at the scan-limit critical value. The bootstrap uses ascending rank ceil((B+1) times this probability). At the main design, B=399 gives rank 382. The raw quantile is infinite if the rank exceeds B. The applied critical value is at least the common critical value. An infinite critical value fits at zero. Report infinite roots and the active floor separately. The variance alternative uses a supplied positive variance in squared response units, subtracting the within-pilot conditional variance multiplied by 2−1/c, with c the nominal content. The returned normalized radicand must be multiplied by the square of the recorded unit for the response scale. A negative radicand is logged and truncated at zero. It then leaves the pilot allowance unchanged.

Read status, reason and fallback first. For an adjusted fit, influence_sd is the original pilot SD, applied_scale is the SD used at the second pass, and common_fit and common_budget retain the baseline. The rho field always refers to the baseline. This wrapper leaves the Stage 3 count-only and full-support fallbacks intact. The content statement requires its original sampling assumptions. Neither wrapper supplies a finite-sample joint claim. An estimated SD-based allowance calls for a different score and procedure.

## Verification

[kernel_check.py](kernel_check.py) implements SplitMix64 with Python integer arithmetic, uses division with remainder for bounded indices, and computes a two-pass long-double Studentized root from the resampled scores directly. Tests cover maximum and zero seeds, constant or repeated scores, a larger sample forcing rejections and several order ranks. All 2,809 roots agreed within 1e−10 absolute and relative tolerances. There were 195 positive infinite roots and two rejected index draws. Prefixes were bit-identical when B increased by 17. [wrapper_check.R](wrapper_check.R) adds malformed inputs, fallbacks, critical rank overflow, negative variance radicands and sign and scale checks at factors of 2^500 and 2^−500.

[check.py](check.py) regenerates the first 32 stream-411 samples at each of the eight primary cells and compares actual study outputs with diagnostic calls, including external data, known scales and pooled counts. For each sample it also negates both the primary and reference observations, reverses the reference cap, and checks reflected endpoints and opposite directional events. The reflected samples are checks, not independent draws. The first two samples per cell also exercise 1,999 resamples. The little-endian binary inputs are temporary.

[check.R](check.R) independently selects endpoints with the Stage 3 GMP implementation. It first applies each supplied Python budget, then computes R's own pilot, critical values and refits. It requires exact endpoints, closed counts and population pass/fail decisions while evaluating population CDFs and partial moments in R. It checks the closed-mass variance identity against the raw influence scores, and verifies the nominal-c empirical substitution separately. Continuous differences are checked in standardized or dimensionless units to an absolute tolerance of 1e−9. The R and Python runs share the bootstrap C++ kernel and supplied oracle constants. The separate slow root test addresses part of this shared dependency. Agreement on this subset cannot guarantee equality for unseen inputs near discontinuous decision boundaries.

**Results.** All 10,784 computed decisions and 10,784 fixed-budget hull checks passed across 256 samples and their 256 reflections. The count comprises 21 rules for every case and 32 additional nested comparisons at B=1,999. Across adjusted calls there were 164 zero-budget clips counting reflections. The largest absolute discrepancy among monitored continuous quantities was 1.43×10⁻¹⁴ or less. The cross-language check took about 62 seconds on the development host.
