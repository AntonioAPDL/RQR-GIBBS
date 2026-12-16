"""Directed enclosures of the two tail deductions, using Stage 4 primitives."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'stage4-implementation/feasibility'))
from enclose import frac, exp, log, sqrt, Phi, S, phi

def check(h_matched):
    h = frac(5,4)
    mu = exp(h*h/2)
    sd = sqrt(exp(2*h*h)-mu*mu)
    z = log(150*sd)/h
    penalty = 500*(mu*Phi(h-z)/sd-150*Phi(-z))
    assert penalty.l>0 and penalty.h*1000<3*S
    y = z-h
    mills = 75000*phi(z)*((y*y+2)/(y*y*y+3*y)-z/(1+z*z))
    assert penalty.h<mills.l and mills.h*1000<3*S
    m = frac(*float(h_matched).as_integer_ratio())
    t = frac(7,2)
    mean = exp(m*m/2)*Phi(t-m)/Phi(t)
    sd2 = exp(2*m*m)*Phi(t-2*m)/Phi(t)-mean*mean
    cap = exp(t*m)/sqrt(sd2)
    assert cap.h<34*S
    print('LN excess upper integer / 10^40', penalty.h)
    print('Matched support upper integer / 10^40',cap.h)

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'stage3/pilot'))
    from model import DISTS
    check(DISTS['Matched'].h)
