"""Compare local audit records with freshly generated, trusted study caches only."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import pickle

import numpy as np
import pandas as pd

from run import MASTER, DISTS, FOCUS, LAWS, REPS

NAMES={"common":"fit","oracle":"true","anchor":"known","ref_same":"independent"}


def run(path,raw,stream):
    reps=REPS[stream]
    assert __debug__
    assert len(list(path.glob(f"{stream}_*.pkl")))==8*reps//25
    total=0
    largest_shift=0.
    largest_budget=0.
    sign=(path/"config").read_text()
    for law in FOCUS:
        h=LAWS[law]
        for n in (500,5000):
            audit=pd.read_csv(raw/f"{stream}_{law}_{n}.csv",float_precision="round_trip")
            audit=audit[audit.method.isin(NAMES.values())].set_index(["rep","method"])
            assert audit.index.is_unique and len(audit)==4*reps
            rows=[]
            for i in range(0,reps,25):
                file=path/f"{stream}_{h}_{n}_{i}_{i+25}.pkl"
                payload=file.read_bytes()
                assert sha256(payload).hexdigest()==file.with_suffix(".sha").read_text()
                fingerprint,job,chunk=pickle.loads(payload)
                assert fingerprint==sign and job==(stream,h,n,i,i+25)
                for row in chunk:
                    if row["budget"]==10 and row["method"] in NAMES:
                        assert i<=row["rep"]<i+25
                        row["method"]=NAMES[row["method"]]
                        rows.append(row)
            study=pd.DataFrame(rows).set_index(["rep","method"])
            assert study.index.is_unique and len(study)==len(audit)
            assert study.index.difference(audit.index).empty
            audit=audit.reindex(study.index)
            for col in ("mass","low","high","joint","k"):
                assert np.array_equal(audit[col],study[col]),(law,n,col)
            assert np.array_equal(audit["count"],study["closed"])
            def endpoint(ind):
                return DISTS[law].q(np.sort(np.random.default_rng([MASTER,stream,h,n,ind]).random(n)))
            # Recover the two endpoint values independently for every reported rank.
            blocks=study.reset_index().sort_values(["rep","method"])
            expected=audit.sort_index()
            first=blocks["first"].to_numpy().reshape(reps,4)
            last=blocks["last"].to_numpy().reshape(reps,4)
            assert np.all(first>=0) and np.all(last<n)
            assert np.array_equal((last-first+1).ravel(),expected["count"])
            pairs=np.asarray([endpoint(i)[[first[i],last[i]]] for i in range(reps)])
            assert np.array_equal(pairs[:,0,:].ravel(),expected.lower)
            assert np.array_equal(pairs[:,1,:].ravel(),expected.upper)
            largest_shift=max(largest_shift,abs(study["shift"]-audit.displacement).max())
            largest_budget=max(largest_budget,abs(study.b-audit.budget).max())
            total+=len(audit)
    assert max(largest_shift,largest_budget)<1e-10
    print(total, "matching endpoints, closed counts and population decisions")
    print("Largest shift and budget differences in SD units",largest_shift,largest_budget)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("raw",type=Path)
    parser.add_argument("--stream",type=int,required=True,choices=(411,412))
    args=parser.parse_args()
    run(args.cache,args.raw,args.stream)
