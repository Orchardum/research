"""Independent arithmetic replay of the locked trial arrays. No solver imports or runs.
Run audit/replay.py from anywhere in the archive. Third-party dependencies: NumPy.
"""
from pathlib import Path
from fractions import Fraction as R
from functools import lru_cache
from collections import defaultdict
import hashlib, gzip, json, sys
import numpy as np

root=Path(__file__).resolve().parents[1]
w=root/'work'
for row in (root/'LOCK.sha256').read_text().splitlines():
    sha,name = row.split()
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha
fcast=json.loads((w/'forecast.json').read_text())
split=json.loads((w/'split.json').read_text())
early=('top','early',512,1536,16,8)
arm={'early': early,'late':('top','late',2048,4096,16,8),'image':('digits','image',10,40,10,1),'external':('s17','early',512,1536,16,8)}
windows={'image-1':(22,R(3,4)),'late-2':(720,R(7,10))}
samps={k:[x for x in rows if x['role']=='test'] for k,rows in split.items()}
for k,rows in split.items():
    assert not {x['group'] for x in rows if x['role']!='test'} & {x['group'] for x in samps[k]}

# Primal: group offers by 64 possible positive gain ticks, with masses in 1/64 units.
def offers(d,lev,j,F=None):
    _,_,l,m,f,a=arm[lev]
    if F is not None:f=F
    low,med,h=(d[x][:,64:].sum(axis=1,dtype=int) for x in ('L','M','H'+str(j)))
    n=len(low)
    gross=int(med.sum()-low.sum())*64
    uni=[int(64*np.sum(h-low==g)) for g in range(65)]
    fail=[int((64-low[h==g]).sum()) for g in range(65)]
    def capacity(z,free=False):
        rem=m-l if free else m-l-a-f*z
        return R(64*n*rem,m*j)
    def gain(z,free=False):
        b=capacity(z,free)
        assert b>=0
        net=-gross
        for g in range(64,0,-1):
            avail=uni[g]*(1-z)+fail[g]*z
            take=min(avail,b)
            net+=g*take
            b-=take
            if not b: break
        return net/R(64*64*n)
    def price(g):
        return (sum(fail[i]*(i-g) for i in range(g+1,65))+g*capacity(1)-gross)/R(64*64*n)
    def cover():
        # At every change of fractional cutoff, candidate mass above it equals
        # available attempts. Find these crossings without forming any dual prices.
        last=min(R(m-l-a,f),R(1))
        knots={R(0),last}
        rem0,rem1=capacity(0),capacity(1)
        for g in range(64,0,-1):
            rem0-=uni[g];rem1-=fail[g]
            if rem1!=rem0:
                z=rem0/(rem0-rem1)
                if 0<z<last:knots.add(z)
        corners=[(z,gain(z)) for z in sorted(knots)]
        ok=[z for z,net in corners if net>=0]
        for (x,y),(xx,yy) in zip(corners,corners[1:]):
            if yy*y<0: ok.append(x-y*(xx-x)/(yy-y))
        return [float(min(ok)),float(max(ok))] if ok else []
    return gain,price,cover

@lru_cache(None)
def get_features(k,role):
    rows=[x['id'] for x in split[k] if x['role']==role]
    if k=='digits':
        x=np.loadtxt(w/'inputs/digits.csv.gz',delimiter=',')[rows,:64].reshape(-1,8,8)/16
        tiles=np.stack([x[:,r:r+2,c:c+2].mean((1,2)) for r in range(0,8,2) for c in range(0,8,2)],1)
        return np.column_stack([x.mean(1),x.mean(2),tiles,x.reshape(-1,64).std(1)])
    puzzles=(w/'inputs'/('s17.txt' if k=='s17' else 'top.data')).read_text().splitlines()
    ans=[]
    for index in rows:
        puzzle=np.array(list(puzzles[index])).reshape(9,9)
        views=(puzzle,puzzle.T,puzzle.reshape(3,3,3,3).transpose(0,2,1,3).reshape(9,9))
        counts=[(v!='.').sum(1) for v in views]
        dc=[int((puzzle==c).sum()) for c in '123456789']
        degrees=[]
        for r,c in zip(*np.where(puzzle=='.')):
            blocked=set(puzzle[r,:])|set(puzzle[:,c])|set(views[2][3*(r//3)+c//3])
            degrees.append(10-len(blocked))
        ans.append([len(degrees),np.mean(degrees),np.std(degrees)]+[degrees.count(g) for g in range(1,7)]+[np.std(dc),min(dc),max(dc)]+[y for v in counts for y in (np.std(v),min(v),max(v))])
    return np.array(ans)

@lru_cache(None)
def neighbors(k):
    dev_key='top' if k=='s17' else k
    x=get_features(dev_key,'dev')
    y=get_features(k,'test')
    sd=x.std(axis=0)
    sd[sd<1e-9]=1
    return np.stack([np.argsort(np.square((point-x)/sd).sum(1),kind='mergesort')[:32] for point in y])

def blocks(k):
    order=defaultdict(list)
    for i,r in enumerate(samps[k]):order[r['group']].append(i)
    def key(g):
        return hashlib.sha256(('orch004-p18-v1|block|'+k+'|'+g).encode()).digest()[:8]
    batch=[[]]
    for g in sorted(order,key=key):
        if len(batch[-1])>=16:batch.append([])
        batch[-1].extend(order[g])
    if len(batch[-1])<8:batch[-2].extend(batch.pop())
    return batch

def plan(est,bill,cap):
    # Sparse exact-spend states. Among equal predicted totals minimize reversed actions.
    found={0:(0,())}
    for row in est:
        nxt={}
        for cost,(val,hist) in found.items():
            for i,p in enumerate(bill):
                if cost+p<=cap:
                    option=(val-int(row[i]),(i,)+hist)
                    if cost+p not in nxt or option<nxt[cost+p]:nxt[cost+p]=option
        found=nxt
    return min(found.values())[1][::-1]

def policy(d,lev,j):
    k,dev,l,m,f,a=arm[lev];H=j*m
    train=np.load(w/('dev_'+dev+'.npz'))
    nbr=neighbors(k)
    arms=('L','M','H'+str(j))
    probs=np.column_stack([train[e].astype(int).sum(1)[nbr].sum(1) for e in arms])/2048
    alarms=train['alarm'].astype(int)
    on_alarm=(train['L']*alarms).sum(1)[nbr].sum(1)/np.maximum(alarms.sum(1)[nbr].sum(1),1)
    rank=np.round(probs[:,2]-on_alarm,10)
    est=np.rint(1e8*np.round(probs,10)).astype(int)
    true=[d[e][:,:64].astype(int) for e in arms]
    lo,med,hi=true; flag=d['alarm'].astype(bool)
    if k!='digits':
        assert np.array_equal(1-d['L'],d['alarm'])
        for label,amt in zip(arms,(l,m,H)):
            assert d[label+'nodes'].max()<=amt
    totals=defaultdict(int)
    B=blocks(k)
    assert sorted(sum(B,[]))==list(range(len(samps[k])))
    for ids in B:
        cap=len(ids)*m
        bill=(a+l,a+m,a+H)
        acts=plan(est[ids],bill,cap)
        reserved=sum(bill[mv] for mv in acts)
        assert reserved<=cap
        totals['upbill']+=64*reserved
        totals['upfront']+=sum(int(true[mv][item].sum()) for mv,item in zip(acts,ids))
        budget=len(ids)*(a+l+f);limit=(cap-budget)//H
        priority=sorted((i for i in ids if rank[i]>0),key=lambda i:-rank[i])
        for col in range(64):
            buys=[i for i in priority if flag[i,col]][:limit]
            charge=budget+H*len(buys)
            assert charge<=cap
            totals['bill']+=charge
            totals['calls']+=len(buys)
            diff=hi[buys,col]-lo[buys,col]
            totals['repairs']+=int((diff>0).sum());totals['damage']+=int((diff<0).sum())
    totals['direct']=int(med.sum())
    totals['policy']=int(lo.sum())+totals['repairs']-totals['damage']
    return len(B),totals,{k:v/lo.size for k,v in totals.items()}

def overlap():
    # Audit the transfer cohort against both halves of Top1465 without examining outcomes.
    top=(w/'inputs/top.data').read_text().splitlines()
    s17=(w/'inputs/s17.txt').read_text().splitlines()
    def bits(x):
        return sum(1<<i for i,c in enumerate(x) if c!='.')
    tt=[bits(row) for row in top]; B=blocks('s17')
    touched=set();pairs=[]
    for i,s in enumerate(s17):
        mask=bits(s)
        for j,other in enumerate(tt):
            gap=(mask^other).bit_count()
            if gap<=6:
                block=next(g for g,b in enumerate(B) if i in b)
                touched.add(block)
                pairs.append(dict(s17_id=i,top_id=j,role=split['top'][j]['role'],distance=gap,identical=top[j]==s,block=block))
    return dict(zero_based=True,mask_pairs=pairs,batches=sorted(touched),affected=sum(len(B[g]) for g in touched))

def compare(result):
    # This optional final cross-check does not enter any estimate.
    primary=root/'results'/'results.json'
    if not primary.is_file():return
    other=json.loads(primary.read_text())
    errors=[]
    for label,row in result.items():
        v=other[label]
        def check(k,val):
            errors.append((abs(v['stats'][k]['point']-val),k,label))
        for k,val in row['mean'].items():check(k,val)
        for k,m in [('frontier','frontier'),('free','free'),('fixed_price_bound','bound'),('policy_minus_direct','contrast'),('policy_minus_upfront','vs_up')]:
            check(m,row[k])
        assert row['batches']==v['meta']['blocks']
        if 'coverage' in row:
            for j,val in enumerate(row['coverage']['deltas']):check('W'+str(j),val)
            for our,reported in zip(row['coverage']['feasible'],v['meta']['window']['interval']):
                errors.append((abs(our-reported),'coverage bound',label))
    print('independently checked scalars',len(errors),'largest discrepancy',max(errors))
    assert max(errors)[0]<1e-9

def main():
    result={}
    for lev in arm:
        source=w/('test_'+lev+'.npz')
        if not source.is_file():continue
        d=np.load(source)
        for j in [1,2,4]:
            label=lev+'-'+str(j)
            gain,price,_=offers(d,lev,j)
            lam=fcast[label]['knot']
            cnt,sums,means=policy(d,lev,j)
            res=dict(frontier=float(gain(1)),free=float(gain(1,True)),fixed_price_bound=float(price(lam)),
                  batches=cnt,raw=dict(sums),mean=means,policy_minus_direct=means['policy']-means['direct'],
                  policy_minus_upfront=means['policy']-means['upfront'])
            assert res['fixed_price_bound']+1e-12>=res['frontier']
            if label in windows:
                fee,z=windows[label];calc,_,window=offers(d,lev,j,fee)
                res['coverage']={'deltas':[float(calc(r)) for r in [0,z,1]],'feasible':window()}
            print(label,*[round(res[k]*100,6) for k in ('frontier','fixed_price_bound','policy_minus_direct','policy_minus_upfront')],res.get('coverage',''),flush=True)
            result[label]=res
    print('routes',len(result))
    if len(result)==12:
        compare(result)
        report=dict(routes=result,overlap=overlap())
        (root/'audit'/'independent.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':main()
