"""Independent serial, concurrent and restart checks on software-only stream 607."""
from data6 import *
import tempfile

def test():
    tag=signature(10.)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        args=[(d,607,h,0,10.,tag) for h in [1,2]]
        def run(parallel):
            if parallel:
                with ProcessPoolExecutor(max_workers=2) as pool: list(pool.map(piece,args))
            else:
                for arg in args: piece(arg)
            return [sha((d/f'607-{h}-0.npz').read_bytes()) for h in [1,2]]
        original=run(False)
        for f in d.glob('*.npz'): f.unlink()
        assert original==run(True)
        (d/'607-1-0.npz').write_bytes(b'corrupt')
        (d/'607-2-0.sha').unlink()
        (d/'607-2-0.part.npz').write_bytes(b'interrupted')
        assert original==run(True)
        piece((d,607,1,0,10.,'obsolete'))
        assert original==run(False)
    print("Serial, parallel, interrupted and outdated chunks matched.")


if __name__=='__main__': test()
