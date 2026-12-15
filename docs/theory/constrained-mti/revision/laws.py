import numpy as np
from scipy.stats import beta,lognorm,expon
from scipy.special import ndtr,betainc
def law(key):
    if key.startswith('B'):
        a,b=map(int,key[1:])
        f=beta(a,b)
        def M(x):return a/(a+b)*betainc(a+1,b,x)
    if key=='EXP':
        f=expon()
        def M(x):return 1-(1+x)*np.exp(-x)
    if key=='LN':
        f=lognorm(1.25)
        def M(x):return np.exp(1.25**2/2)*ndtr(np.log(x)/1.25-1.25)
    return f,f.cdf,M,f.mean(),f.std()
