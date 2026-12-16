from engine9 import solve
from pathlib import Path
import numpy as np, csv
def fixtures():
    diff=[]
    rows=list(csv.DictReader((Path(__file__).resolve().parents[1]/'validation/fixtures.tsv').open(),delimiter='\t'))
    for r in rows:
        y=solve([r['x'].split(',')],int(r['k']),[[float(r['b'])]],float(r['e']))
        result=np.concatenate([y[f].ravel() for f in ('C','dm','dp','T','T1')])
        true=np.array([float(r[f]) for f in 'L U dm dp TL TU T1L T1U'.split()])
        if np.max(abs(result-true))>1.e-11:diff.append((r,result))
    print(len(rows),len(diff),diff[:1])
    assert not diff and len(rows)>900
if __name__=='__main__':fixtures()
