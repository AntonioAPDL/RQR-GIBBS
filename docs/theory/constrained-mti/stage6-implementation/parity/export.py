"""Export all eight frozen policy rows to a dependency-free R input."""
import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent/'study'
ACTIONS = ['common','midC','project','midL','lower'] + [
    f'grid{i}' for i in range(1,8)] + ['raw','boot','zero','plugin','rate','out']


def policies(z):
    return {k:v for k,v in sorted(z.items()) if isinstance(v,dict) and 'rows' in v}


def export(cfg,a,table):
    assert cfg and math.isfinite(a) and a>=0
    with table.open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['policy','cell','a','price','leverage',*ACTIONS])
        for key,policy in cfg.items():
            assert set(policy['rows'])=={f'{i:03b}' for i in range(8)}
            for group,row in sorted(policy['rows'].items()):
                assert not set(row)-set(ACTIONS)
                p = [float(row.get(k,0.)) for k in ACTIONS]
                assert all(0<=v<=1 for v in p) and abs(sum(p)-1)<1e-12
                assert p[12:15]==[0.]*3
                writer.writerow([key,group,a,policy['price'],policy['leverage'],*p])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--screen',type=Path,default=STUDY/'screen.json')
    parser.add_argument('--lock',type=Path,default=STUDY/'locked.json')
    parser.add_argument('--table',type=Path,default=HERE/'policies.csv')
    args = parser.parse_args()
    export(policies(json.loads(args.lock.read_text())),
           json.loads(args.screen.read_text())['a'],args.table)
