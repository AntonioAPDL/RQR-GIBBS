"""Batched solver. Input rows increasing, columns of b index nominal allowances."""
import numpy as np, ctypes as ct, os
lib=ct.CDLL(os.environ['MTI9_LIB'])
arr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
lib.solve9.argtypes=[ct.c_int]*4+[arr,arr,ct.c_double,ct.c_double,arr]
lib.solve9.restype=ct.c_int
def solve(x,k,b,e,center=0.):
    x,b=(np.ascontiguousarray(a,dtype=float) for a in (x,b))
    N,n=x.shape
    if not (2<=k<n and int(k)==k and b.ndim==2 and b.shape[0]==N and np.isfinite(x).all() and np.all(np.diff(x)>0) and np.isfinite([center,e]).all() and (b>=0).all() and (b<=e).all()):
        raise ValueError('distinct increasing finite observations, 2<=k<n, 0<=b<=e required')
    out=np.empty((*b.shape,22))
    status=lib.solve9(N,n,k,b.shape[1],x,b,e,center,out)
    if status or not np.isfinite(out).all():raise ArithmeticError(('solve9',status))
    return {**{name:out[:,:,2*i:2*i+2] for i,name in enumerate('E C0 C P0 P T T1 unc'.split())},
            **{name:out[:,:,16+i] for i,name in enumerate('dm dp R R1 cert clip'.split())}}
