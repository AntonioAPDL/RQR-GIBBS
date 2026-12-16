"""Independent deterministic tests for Stage 5. No fitted-policy files are required."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from math import sqrt, exp, pi
import sys
import csv
import json

import numpy as np
from scipy.optimize import brentq, linprog
from scipy.special import ndtr

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'stage4-implementation/theory'))
from limits import DISTS, T0, Z, GAMMA, scale, orthant, integrate


def increments():
    # All two-action, three-state worlds on these costs and labels. Include
    # tied cheapest actions, no successes, successes on both and one costly success.
    options=list(product((0,1,3),product((0,1),repeat=2)))
    A=np.kron(np.eye(3),np.ones(2))
    ones=np.ones(3)
    tested=feasible=0
    for scenario in product(options,repeat=3):
        J=np.array([cell[1] for cell in scenario])
        W=np.array([[i+1,i+1+cell[0]] for i,cell in enumerate(scenario)])
        d=sorted(int(w[j>0].min()-w.min()) for w,j in zip(W,J) if j.any())
        w0=Q(int(W.min(axis=1).sum()),3)
        # The direct LP is redundant across permutations. Compare it on
        # canonical orderings, check the exact discrete dual on all worlds.
        for units in range(7):
            needed=Q(units,2)
            tested+=1
            ok=needed<=len(d)
            if ok:
                feasible+=1
                value=w0+sum((min(1,max(0,needed-i))*Q(z,3) for i,z in enumerate(d)),Q(0))
                dual=w0+max((price*needed-sum(max(0,price-z) for z in d))/3
                            for price in map(Q,(0,1,3)))
                assert value==dual
            if tuple(sorted(scenario))==scenario:
                res=linprog(W.ravel()/3,A_ub=-J.reshape(1,-1),b_ub=[-float(needed)],
                            A_eq=A,b_eq=ones,method='highs')
                if ok:
                    assert res.success and abs(res.fun-float(value))<1e-9
                else:
                    assert res.status==2
    print('oracle',tested,'feasible',feasible,'LP comparisons',7*364)


def conflict():
    # Two states, two actions, two laws. Every possible binary success table.
    p=np.array([[.75,.25],[.5,.5]])
    count=0
    for cells in product((0,1),repeat=8):
        J=np.asarray(cells).reshape(2,2,2)
        loss=p[:,:,None]*(1-J)
        empty=~J.any(axis=2)
        disjoint=~(J[0]*J[1]).any(axis=1)
        ix=disjoint & ~empty.any(axis=0)
        def bound(a):
            b=1-a
            sep=(p*empty).sum(axis=1)
            return a*sep[0]+b*sep[1]+np.minimum(a*p[0],b*p[1])[ix].sum()
        def actual(a):
            return min(sum(a*loss[0,i,t]+(1-a)*loss[1,i,t] for i,t in enumerate(actions))
                       for actions in product((0,1),repeat=2))
        knots=[0.,1.,.5,*list(p[1]/p.sum(axis=0))]
        for a in knots: assert abs(bound(a)-actual(a))<1.e-12
        # Independent minimax LP, compare with analytic max over all density kinks.
        r=linprog([0,0,0,0,1],A_ub=np.c_[loss.reshape(2,4),-np.ones(2)],b_ub=[0,0],
                  A_eq=[[1,1,0,0,0],[0,0,1,1,0]],b_eq=[1,1],method='highs')
        assert r.success and abs(r.fun-max(map(bound,knots)))<1e-10
        count+=1
    print('two-law minimax tables',count)


def duality():
    # Two laws, two decision cells and two actions. Directly enumerate candidate
    # vertices of the 3-dimensional primal, independently solve explicit dual.
    p=np.array([[.5,.5],[.25,.75]])
    costs=np.array([[[1.,3.],[5.,2.]],[[2.,1.],[3.,6.]]])*p[:,:,None]
    # Variables x0,x1,t. xg is probability of action 1 in cell g.
    count=feas=0
    for cells in product((0,1),repeat=8):
        q=np.asarray(cells).reshape(2,2,2)*p[:,:,None]
        for r in (np.array([.5,.5]),np.array([.225,.7])):
            count+=1
            M=np.vstack((np.c_[q[:,:,0]-q[:,:,1],np.zeros(2)],
                         np.c_[costs[:,:,1]-costs[:,:,0],-np.ones(2)],
                         np.c_[np.eye(2),np.zeros(2)],np.c_[-np.eye(2),np.zeros(2)]))
            rhs=np.r_[q[:,:,0].sum(axis=1)-r,-costs[:,:,0].sum(axis=1),1.,1.,0.,0.]
            from itertools import combinations
            rows=np.asarray(list(combinations(range(8),3)))
            rows=rows[abs(np.linalg.det(M[rows]))>1.e-10]
            vertices=np.linalg.solve(M[rows],rhs[rows][...,None])[...,0]
            vertices=vertices[(vertices@M.T<=rhs+1.e-10).all(axis=1)]
            # Dual variables alpha[2], lambda[2], cell lower envelopes[2].
            lhs=[]
            for g,a in product(range(2),repeat=2):
                lhs.append(np.r_[-costs[:,g,a],q[:,g,a],np.eye(2)[g]])
            d=linprog(np.r_[0,0,-r,-1,-1],A_ub=lhs,b_ub=np.zeros(4),
                      A_eq=[[1,1,0,0,0,0]],b_eq=[1],
                      bounds=[(0,None)]*4+[(None,None)]*2,method='highs',
                      options={'presolve':False})
            if len(vertices):
                feas+=1
                optimum=vertices[np.argmin(vertices[:,2])]
                assert d.success and abs(optimum[2]+d.fun)<1.e-9
                u=rhs-M@optimum
                alpha,lam=d.x[:2],d.x[2:4]
                assert abs(u[:2]@lam)+abs(u[2:4]@alpha)<1.e-8
                residual=-(np.asarray(lhs)@d.x).reshape(2,2)
                assert np.max(abs(np.c_[1-optimum[:2],optimum[:2]]*residual))<1.e-8
            else:
                assert d.status==3,d.message
    print('partition LPs',count,'feasible',feas)


def local():
    # Numerical integrations over Z and X in opposite orders. Do not invert
    # the Gaussian CDF through a noisy Monte Carlo quantile.
    lines=['law,menu,target,initial,ceiling,A_over_sigma,increment_sqrt_n_over_sigma']
    for label,law in DISTS.items():
        v,rho,wd=scale(law)
        A=wd*v/law.sd
        for tag,start in [('full',0.),('guard',T0)]:
            initial=orthant(start,rho)
            for target in (GAMMA,.97,.99):
                assert target<ndtr(Z)
                top=start if initial>=target else brentq(lambda t:orthant(t,rho)-target,start,8.)
                direct=A*integrate(lambda t:(t-start)*exp(-t*t/2)/sqrt(2*pi)*
                                   ndtr((Z-rho*t)/sqrt(1-rho*rho)),start,top)
                dual=A*((top-start)*target-integrate(lambda t:orthant(t,rho),start,top))
                assert abs(direct-dual)<1.e-9
                assert (direct==0)==(tag=='guard' and target==GAMMA)
                if tag=='full' and target==GAMMA:
                    assert A*T0>direct
                    print(label,'oracle cost of guard at .95, root-n SD coefficient',round(A*T0-direct,7))
                lines.append(','.join([label,tag]+[f'{a:.10f}' for a in
                                             (target,initial,ndtr(Z),A,direct)]))
    return '\n'.join(lines)+'\n'



def frozen(data):
    # The final row probabilities are fixed before evaluation. This check
    # only requires the lock and the deterministic local coefficients.
    lock = json.loads((HERE.parent/'study'/'locked.json').read_text())
    for key in ('adaptive','fixed'):
        settings=lock[key]
        assert settings['price']>0 and settings['leverage']>0
        row=settings['rows']['000']
        h=row['midL']
        assert h>0 and abs(row['common']+h-1)<1.e-12
        for r in csv.DictReader(data.splitlines()):
            if r['menu']!='guard' or float(r['target'])!=GAMMA: continue
            joint=(1-h)*float(r['initial'])+h*float(r['ceiling'])
            excess=h*float(r['A_over_sigma'])*T0/2
            print(key,r['law'],'joint limit',round(joint,7),
                  'n^(1/4) mean width coefficient in SDs',round(excess,7))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Keep assertions enabled')
    p=ArgumentParser()
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    increments()
    conflict()
    duality()
    data=local()
    path=HERE/'local.csv'
    if args.write: path.write_text(data)
    assert data==path.read_text()
    print('16 local comparisons passed')
    frozen(data)
