"""Recreate matched samples and check the R API on binary data."""
from pathlib import Path
import subprocess
import tempfile
import argparse
import numpy as np
from model import D, FOCUS, C, T0, ORACLE, DISTS, Scan, draw, fits, evaluate, required


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine",type=Path,default=D.parent/'engine/mti.R')
    parser.add_argument("--full",action="store_true",help="Compare all 2,000 replicates per cell")
    parser.add_argument("--key",choices=FOCUS,help="Optional one-law shard of full replay")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    with tempfile.TemporaryDirectory() as td:
        path = Path(td)/"data.bin"
        total = 0
        with path.open('wb') as out:
            for key in ([args.key] if args.key else FOCUS):
                law = DISTS[key]
                for n in (500,5000):
                    k = required(n,".90")
                    found = False
                    for i in range(2000 if args.full else 101):
                        x,u = draw(key,n,i)
                        scan = Scan(x,k)
                        result = fits(scan,law.e,C,T0,ORACLE[key])
                        # Two initial replicates plus first clipped case within 101, if present.
                        clipped = result["common_A"][1]==0
                        if args.full or i<2 or (clipped and not found):
                            found |= clipped
                            expected = evaluate(law,scan,result,np.sort(u),check=i<2)
                            np.array([n,k,law.e,law.h,law.t,law.mu,law.sd,ORACLE[key]],'<f8').tofile(out)
                            x.astype('<f8').tofile(out)
                            for values in expected:
                                a,b = values['i'],values['j']
                                fields = [scan.x[a],scan.x[b],values['count'],values['empirical'],
                                          values['tilt'],values['p'],values['D'],values['joint'],
                                          values['clip'],values['influence'],values['multiplier'],
                                          result[values['method']][1]]
                                np.asarray(fields,dtype='<f8').tofile(out)
                                total += 1
                        if not args.full and i>=1 and (found or n==5000 or key in ("EXP","LNlight")):
                            break
        subprocess.run(['Rscript','--vanilla',str(D/'parity.R'),str(args.engine.resolve()),
                        str(path),str(total)], check=True, cwd=D.parent)

if __name__=='__main__':
    main()
