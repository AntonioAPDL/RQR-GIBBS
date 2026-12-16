# Sensitivity to internal precision

This diagnostic compares the Stage 9 solver in its study configuration with the same solver compiled for binary128. The nominal allowances, observations and inputs to the scientific scoring functions have the original binary64 interface. Only internal C++ arithmetic changes. All calculations are conditional on the same menus and use the original analytical scoring code. No policy is fitted here. A discrepancy therefore measures sensitivity of a reported interval to precision. Agreement cannot detect an error common to the algorithm or the scoring code.

Run from this directory with the study's Python environment and GNU C++ with `__float128` support. Both builds and the transformed source live in a temporary directory.

```bash
python3 -B replay.py > replay.txt
python3 -B replay.py --full > full-replay.txt
```

The [saved run](summary.txt) uses the first batch of 200 from each consecutive group of 10,000 evaluation samples in each primary law, including the batch starting at zero. The optional full run checks the sample hashes against the study files. These are sensitivity checks on stream 903. They supply no additional independent evaluation samples.

## A small input with a different empirical optimum

Set $a=2^{-80}$, $x=(-1,a,1/2,3/2)$, $k=2$, and $b=e=0$. The second knot has displacement $a/4$, strictly positive. Zero lies in the preceding open segment. Thus the empirical optimum and both capped corrections are $[-1,1/2]$. At the second knot the tight pair is $[a,1/2]$ and its centered score in equation (1) of [exact.md](../../theory/exact.md) is
$$
 k(a/4)+(5/8)(a+1/2-2\bar x)=13a/16 .
$$
The centered fit reduces its lower endpoint by $13a/10$, giving $[-3a/10,1/2]$. The zero-center fit reduces it by an additional $\bar x/(5/8)$, giving $[-2/5-7a/10,1/2]$. Both extensions end strictly inside the preceding gap. The signed edge equals $a/4$, so the scientific cap binds while the uncapped empirical fit retains the tight pair. The script uses the [fractional reference](../../theory/exact_examples.py) and these identities to check the full output.

With 64 significand bits, subtracting the middle order statistic $1/2$ loses $a$ in the internal coordinates. This changes the second knot's computed displacement to zero. The order is still strict and the resulting hull $[a,1/2]$ still passes the count check. Restoring a pinned observation to its input value preserves the wrong decision. The capped width falls from $3/2$ to $1/2$, and both clipping and width equality indicators reverse. Binary128 recovers the exact knot decisions. Even then, rounding when computing and restoring the small free lower endpoint of the centered fit leaves a $3.85\times10^{-35}$ absolute difference from its rational value.

A general implementation needing exact decisions should compare thresholds, widths and ties in exact arithmetic, or use proved error bounds with exact fallback for ambiguous comparisons. The count check and an increase in working precision alone cannot provide that guarantee.

## Reading the replay

Each method row counts individual unequal binary64 endpoint values across both ends. The four subsequent rows count unequal signed edges and radii. Errors are absolute differences between the two builds, shown in original units and divided by the generating standard deviation. Mechanism indicators are compared once per sample and nominal action. The seven study fits are scored separately at all 18 actions, including actions carrying zero policy weight. The uncapped fit appears only in the endpoint comparison. A strict inequality of reported values counts as a difference even when its size is one rounding step.

Across the 20,000 replayed samples, none of the 2,520,000 scored method-actions changed its joint success indicator, component failures, retained count or off-path indicator. None of the mechanism decisions changed. The only endpoint differences were 278 values for $C_0$ and 205 for $C$. The largest absolute endpoint difference was $5.69\times10^{-14}$ or less on Matched and $1.43\times10^{-14}$ or less on LN. The largest width difference was below $3.56\times10^{-15}$ generating standard deviations. These figures describe this subset and these builds. They do not certify the remaining samples.
