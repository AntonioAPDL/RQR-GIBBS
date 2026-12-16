"""Compile with bash study/build.sh. Input seeds use two nonnegative 31-bit words."""
from pathlib import Path
import ctypes as ct
from math import ceil
import numpy as np
_lib=ct.CDLL(str(Path(__file__).with_name("roots4.so")))
_run=_lib.roots4
_run.argtypes=[np.ctypeslib.ndpointer(np.float64,1,flags="C_CONTIGUOUS")]+[ct.POINTER(ct.c_int)]*4+[np.ctypeslib.ndpointer(np.float64,1,flags="C_CONTIGUOUS")]
_run.restype=None

def roots(phi,seed,B):
    x=np.ascontiguousarray(phi,dtype=np.float64)
    if not(2<=len(x)<2**31 and 1<=B<2**31 and np.isfinite(x).all() and 0<=seed<2**62):
        raise ValueError("invalid sample or seed")
    y=np.empty(B)
    _run(x,*(ct.byref(ct.c_int(int(i))) for i in (len(x),B,int(seed)%2**31,int(seed)//2**31)),y)
    return y

def quantile(y,prob):
    j=ceil((len(y)+1)*prob)
    if not 0<prob<1: raise ValueError("invalid probability")
    return np.partition(y,j-1)[j-1] if j<=len(y) else np.inf

def boot(phi,seed,B,prob):
    return float(quantile(roots(phi,seed,B),prob))
