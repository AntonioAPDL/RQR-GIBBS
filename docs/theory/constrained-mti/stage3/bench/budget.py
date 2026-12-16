"""Forecast six-method campaign cost from an actual 108-cell dry run.

From stage3, run python smoke/run.py --keep "$dest" > "$log"
then python bench/budget.py "$dest" "$log" "$outdir".
"""
from pathlib import Path
import sys
import pandas as pd
import numpy as np

raw,log,out = map(Path, sys.argv[1:])
d = pd.read_csv(raw/"design.csv")
d["seconds"] = np.loadtxt(raw/"elapsed.txt")
assert len(d)==108 and (d.draws==32).all() and (d.seconds>0).all()
lines = log.read_text().splitlines()
stats = next(v for v in lines if v.startswith("Preparation, fits,"))
pre, fit, analysis, total = map(float, stats.split()[-4:])
assert fit >= d.seconds.sum() and abs(pre+fit+analysis-total)<.05
print("R seconds and aggregate", d.seconds.sum(), total)
columns=["n","content","k"]
table=d.groupby(columns).agg(cells=("seconds","count"),
                             seconds=("seconds","sum"),max_cell_s=("seconds","max"))
table["base8_s"] = d[d.panel=="original"].groupby(columns).seconds.sum()
assert len(table)==9 and (table.cells==12).all()
table.to_csv(out/"cost_by_design.csv",float_format="%.5f")
print(table)
print("Slowest 3 cells")
print(d.nlargest(3,"seconds")[["n","content","law_id","seconds"]])
for reps in [1000,7300,10000]:
    print("design, reps, all fits, R seconds, total minutes including checks, raw CSV MiB")
    for label,count,time in [("base",72,table.base8_s.sum()),("all",108,table.seconds.sum())]:
        # Approximate unmeasured overhead on the subset via cell-count allocation.
        multiplier = reps/32
        overhead = (total-d.seconds.sum())*(count/108)
        disk = (raw/"replicates.csv").stat().st_size*multiplier*(count/108)/2**20
        print(label,reps,6*count*reps,round(time*multiplier,2),
              round((time+overhead)*multiplier/60,2),round(disk,2))
