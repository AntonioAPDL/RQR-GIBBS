from scan import *
from itertools import product
import numpy as np
from scipy.stats import beta
from pathlib import Path
import csv
for n in range(2,10):
    for c in [Q(1,2),Q(2,3),Q(9,10)]:
        w=0
        for k in range(2,n+1):
            cnt=Q(0)
            for m in range(n+1):
                safe=0
                for steps in product([-1,1],repeat=m):
                    o=steps.count(-1);v=o
                    for step in steps:
                        o+=step;v=min(o,v)
                    safe+=int(v>=n-k+1)
                cnt+=comb(n,m)*(1-c)**m*(2*c-1)**(n-m)*safe
            assert cnt==confidence(n,k,c)
        assert confidence(n,n,c)==1-n*c**(n-1)+(n-1)*c**n
print('enumeration passed',flush=True)
