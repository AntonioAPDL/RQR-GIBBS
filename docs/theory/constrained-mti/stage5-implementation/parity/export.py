"""Create a dependency-free R policy table from the exact Python policy JSON."""
import argparse,csv,json,math
from pathlib import Path
BASE=Path(__file__).resolve().parent
STUDY=BASE.parent/'study'
# Keep policy export independent of the compiled resampling kernel.
POLICIES=['fixed','adaptive','dense_fixed','dense_adaptive']
ACTIONS=['common','midC','project','midL','lower']+[f'grid{i}' for i in range(1,8)]

def export(config,out):
    with Path(out).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['policy','cell','price','leverage',*ACTIONS])
        for name in POLICIES:
            p=config[name]
            assert set(p['rows'])=={format(i,'03b') for i in range(8)}
            for code,row in sorted(p['rows'].items()):
                assert all(k in ACTIONS or v==0 for k,v in row.items())
                vals=[float(row.get(k,0)) for k in ACTIONS]
                assert all(0<=v<=1 and math.isfinite(v) for v in vals)
                assert abs(sum(vals)-1)<1.e-10
                writer.writerow([name,code,float(p['price']),float(p['leverage']),*vals])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--config',type=Path,default=STUDY/'locked.json')
    parser.add_argument('--out',type=Path,default=BASE/'policies.csv')
    args=parser.parse_args()
    export(json.loads(args.config.read_text()),args.out)
