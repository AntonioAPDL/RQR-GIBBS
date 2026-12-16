# Numerical correction before fitting

Stream 902 stopped on the count assertion in the first Matched batch at zero-based row 101 and action 16 in C0. Subtracting the middle order statistic 1.0310282259145338 and adding it back in extended precision rounded the lower endpoint 0.000371575993478031198 up one binary64 step to 0.000371575993478031252. The returned hull lost that observation. No model was frozen and no 903 sample had been read.

The solver now maps every endpoint pinned at an observation back by its exact rank in the internal representation. Other endpoints are rounded as before. It rejects any collision of ranks after recentering. The count check still halts on failures. Reproduce the case using generate(902,0,0) in main9.py and inspect row 101, column 16. We retest the same training inputs from the beginning, with no substitutions. Replay the pilot and secondary stream to check the effect of the correction. Protocols, estimators and thresholds are unchanged.
