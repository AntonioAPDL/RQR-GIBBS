"""Summarize timing distributions and verify matched outputs. Run via run.sh."""
from pathlib import Path
import hashlib
import sys
import numpy as np
import pandas as pd

RAW,OUT = map(Path,sys.argv[1:3])
frames = [RAW / "reference.csv",RAW / "fast.csv"]
data = pd.concat(pd.read_csv(p) for p in frames)
alloc = pd.concat(pd.read_csv(str(p)+".alloc") for p in frames)
keys = ["task","n","k","rep","seed"]
assert data.groupby(["backend"]+keys).size().max()==1
assert data.elapsed_ms.min()>0 and data.window_s.min()>=.044
f = data[data.backend=="fast"].set_index(keys)
r = data[data.backend=="reference"].set_index(keys)
compare = f.join(r,lsuffix="_fast",rsuffix="_ref",how="inner")
assert len(compare)==6*7*5 and len(f)==len(compare)+5
assert (compare.sha_input_fast==compare.sha_input_ref).all()
diff = compare[compare.sha_fit_fast!=compare.sha_fit_ref]
if len(diff):
    print(diff.index.tolist())
    raise ValueError("Different fit or membership")
def digest(x):
    return hashlib.sha256("".join(x).encode()).hexdigest()
matches = compare.sort_index()
print("Matched input and result hashes",len(matches))
print("Combined input",digest(matches.sha_input_fast))
print("Combined output",digest(matches.sha_fit_fast))
for name,batch in data.groupby("backend"):
    print(name,"peak RSS before profiling in MiB",batch.peak_mib.max(),
          "minimum window (s)",batch.window_s.min(),"calls",batch.calls.sum())

def p90(x):
    return np.quantile(x,.90)
tab = data.groupby(["n","k","task","backend"],as_index=False).agg(
    samples=("rep","size"),calls=("calls","sum"),median_ms=("elapsed_ms","median"),
    p90_ms=("elapsed_ms",p90),max_ms=("elapsed_ms","max"),median_cpu_ms=("cpu_ms","median"),
    shortest_window_s=("window_s","min"))
assert (tab.samples==5).all()
tab.to_csv(OUT/"timings.csv",index=False,float_format="%.7g")
alloc.sort_values(["n","task","backend"]).to_csv(OUT/"allocations.csv",index=False,float_format="%.7g")
print(tab.pivot(index=["n","task"],values="median_ms",columns="backend").round(4))
