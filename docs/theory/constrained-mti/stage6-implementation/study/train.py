"""Train once on 602, select once on 603, retaining the full candidate set."""
from learn import *


def train(cache,dest):
    X,Y = [datasets(cache,i) for i in [602,603]]
    scores,rows,chosen,allrules = [],[],{},{}
    for family in CLASSES:
        eligible = []
        for r in [*TARGETS,'max']:
            fallback = r=='max'
            result = solve(X,family,0 if fallback else r,fallback)
            if result is None:
                assert not fallback
                scores.append(dict(name=f'{family}_{r}',status='infeasible'))
                continue
            z,diag = result
            name = z['name']
            allrules[name]=z
            item = dict(name=name,status='ok',**diag)
            for label,x,y in zip(LAWS,X,Y):
                p,q = weights(x,z),weights(y,z)
                item[label+'_train_R']=avg(x,p,'J').mean()
                item[label+'_train_W']=avg(x,p,'W').mean()
                item[label+'_R']=avg(y,q,'J').mean()
                item[label+'_W']=avg(y,q,'W').mean()
                if not fallback:
                    item[label+'_L']=kl(item[label+'_R'],len(q),.05/48)
            ok = not fallback and min(item[l+'_L'] for l in LAWS)>=.95
            item.update(eligible=ok,worst=max(item[l+'_W'] for l in LAWS))
            scores.append(item)
            if ok: eligible.append((item['worst'],name))
        winner = min(eligible)[1] if eligible else family+'_max'
        z = chosen[family] = dict(allrules[winner],exploratory=not bool(eligible))
        print(family,winner)
        for leaf in ([''] if family.endswith('fixed') else LEAVES):
            for action,prob in z['rows'][leaf.ljust(3,'0')].items():
                if prob>0: rows.append(dict(name=winner,leaf=leaf or '*',action=action,prob=prob))
    dump(chosen,dest/'locked.json')
    dump(allrules,dest/'variants.json')
    save(scores,dest/'validation.csv')
    save(rows,dest/'policies.csv')


if __name__=='__main__':
    train(*map(Path,sys.argv[1:]))
