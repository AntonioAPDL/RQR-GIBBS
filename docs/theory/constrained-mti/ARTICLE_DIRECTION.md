# The role of constrained mean tilt in the tolerance paper

Research note based on RQR-GIBBS at 150a7b7d8da2ebba61fed66674c8a044e550c33d.
This directory is independent of the manuscript and its validation pipeline.

## Recommendation

Keep the existing estimator and validation as the primary analysis for the
current article. Use the width cost of preserving a mean to explain why tilt
is interesting before introducing the computation. Treat the two-criterion
confidence procedure as a companion study until it has been evaluated on
the same laws and designs with scientifically justified tail information.

The article asks how to place a short interval when the mass is specified.
The companion asks what it costs to make the retained mean representative
as well. The second question is relevant only when the retained average
affects a decision. If both exclusion probabilities are the concern, a
separate-tail rule is a more direct comparator.

## Three different recovery statements

1. At the population level, let I* be a shortest interval of exact content c.
   If eps >= |E(Y given Y in I*) - E(Y)|, it remains optimal with the mean
   constraint. If several shortest intervals exist, it suffices that one
   meet the bound. A higher-mass interval can be trimmed to c while keeping
   its retained mean under the assumptions of the population note.
2. For a known range [A,B], the identity D=(1-p)(m_inside-m_outside)
   gives |D| <= (1-c)(B-A) whenever p>=c. This is sufficient without knowing
   F. For such a prespecified allowance there is no need to divide the
   failure probability. The full-budget scan recovers the shortest block
   for the simultaneous count rule. The same content-only scan works on
   unbounded observations if the mean requirement is dropped entirely.
3. The current manuscript uses a scan to initialise a fitted-content and
   tilt menu, then minimises width over finite ECM candidates passing a DP
   screen. It records nonproduction when none qualify. Neither of the above
   identities implies equality to that procedure, global optimality among
   all tolerance rules, or distribution-free validity of the existing ECM
   output. Adding a count gate and fallback changes the reported procedure.

See bridge.py and manuscript_counts.csv. At n=500 and c=.90 the full-budget
scan needs 467 observations versus 469 under the original joint allocation.
For (50,.90), (100,.95) and (500,.99), only the full sample range qualifies
at the full budget and no count qualifies under half the budget. The full
sample range and the known support are different objects.

The new shortcut uses a prespecified allowance. It never searches across
confidence allocations using observed widths. It is separate from the
frozen simulation procedures. The count table uses no response data.

## What would justify a larger change?

- Add a population frontier figure for representative symmetric, monotone,
  and asymmetric interior-mode laws already in the article. Report relative
  width against MPI and mark the shortest tilt. A population SD is fine for
  this descriptive comparison. Plugging a sample SD into a fixed-target
  confidence claim requires a separate argument.
- On the same validation samples compare the article ECM rule, full-budget
  scan, and an ECM menu with the final count enforced. Report nonproduction,
  fallback, width, actual population content and mean shift separately.
  For the scan and count-gated versions, state exactly which output is protected.
- For the joint study, start with Beta(1,8), the only bounded law among the
  twelve in main.tex. For the others predeclare defensible tail bounds, or
  explicitly treat population mean displacement as an evaluation metric.
  Finite variance alone cannot justify uniform absolute mean control.
- Report the fraction covering >95% of known support alongside literal
  fallback and median width. A joint success rate near one can mask an
  interval with almost no selectivity. Stress-test skewed and rare-tail laws.
- Choose one rule before examining target data. Nested protects the previous
  bounded joint rule's width, not the article ECM width. Guard often improved
  average width but occasionally lost. A stronger result would compare width
  to lower bounds on what uniform inference can achieve.

A possible framing for the current article is “How much does preserving the
mean cost when choosing a short interval?” An extension would ask how to
guarantee both population content and a specified tolerance for mean shift.
