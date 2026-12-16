from experiment import *
def test():
    cases=list(csv.DictReader((D.parent/'validation/fixtures.tsv').open(),delimiter='\t'))
    errors=[]
    for row in cases:
        x=np.array([row['x'].split(',')],float)
        y=fit(x,int(row['k']),float(row['b']),row['method'])[0,:2]
        target=np.array([row['L'],row['U']],float)
        if not np.allclose(y,target,rtol=0,atol=1.e-12): errors.append((row,y))
    print(len(cases),'rational fixture comparisons. Mismatches',len(errors),errors[:3])
    assert not errors and len(cases)>500
if __name__=='__main__': test()
