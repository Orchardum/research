from generate import *
from math import gcd
from functools import reduce
SC=['early','late','image','external']
ROUTES=[1,2,4]
WINDOW=[('image',1,22,0.75),('late',2,720,0.70)]
K=32
def params(s,j):
 L,M,F,A,k=info(s)
 return L,M,F,A,j*M,k
def name(s,j):return s+'-'+str(j)
def order(key,role):
 rs=split(key,role)
 fam={}
 for i,r in enumerate(rs):fam.setdefault(r['group'],[]).append(i)
 ids=sorted(fam,key=lambda h:seed('block|'+key+'|'+h))
 blocks=[];cur=[]
 for g in ids:
    if len(cur)>=16:blocks.append(np.array(cur));cur=[]
    cur+=fam[g]
 if len(cur)<8 and blocks: blocks[-1]=np.r_[blocks[-1],cur].astype(int)
 elif cur:blocks.append(np.array(cur))
 return blocks
def train(s,j,role):
 L,M,F,A,H,key=params(s,j)
 sref='early' if s=='external' else s
 dk=info(sref)[-1];d=np.load(D/f'dev_{sref}.npz')
 adm=split(dk,'dev')
 xx=fields(dk,'dev');mu=xx.mean(0);sd=xx.std(0);sd[sd<1e-9]=1
 tar=fields(key,role)
 dist=((tar[:,None,:]-xx[None,:,:])/sd)**2
 dist=dist.sum(2)
 if role=='dev':
    a=np.array([r['group'] for r in adm])
    dist[a[:,None]==a[None,:]]=np.inf
 knn=np.argsort(dist,axis=1,kind='stable')[:,:K]
 means=[d[k].mean(1)[knn].mean(1) for k in ['L','M','H'+str(j)]]
 incid=(d['alarm']*d['L']).sum(1)[knn].sum(1)
 alarm=d['alarm'].sum(1)[knn].sum(1)
 signed=means[2]-incid/np.maximum(alarm,1)
 return np.array(means+[signed]).round(10)
def upfront(scores,L,M,A,H):
 # Shared policy features. Choose any mix of Low, Medium or H before outcomes.
 est=np.rint(1e8*scores[:3]).astype(np.int64)
 n=est.shape[1];g=gcd(M-L,H-L);budget=n*(M-L-A)//g
 best=np.zeros(budget+1,dtype=np.int64)
 costs=[0,(M-L)//g,(H-L)//g]
 steps=[]
 for i in range(n):
    v=np.full((3,budget+1),-2**50,dtype=np.int64)
    for t,c in enumerate(costs):
        if c<=budget:v[t,c:]=best[:budget+1-c]+est[t,i]
    steps.append(v.argmax(0))
    best=v.max(0)
 acts=[]
 for a in steps[::-1]:
    t=a[budget];acts.append(t);budget-=costs[t]
 return np.array(acts[::-1])
def evaluate(s,j,d,role):
 L,M,F,A,H,key=params(s,j)
 score=train(s,j,role);blocks=order(key,role)
 passed=d['L'],d['M'],d['H'+str(j)]
 # Compare on the first 64 independent streams. Ties by fixed input order.
 k=64; res={k:np.zeros((len(blocks),64)) for k in ['direct','upfront','policy','bill','upbill','calls','repairs','damage']}
 counts=[]
 for a,ids in enumerate(blocks):
    n=len(ids);counts.append(n)
    lo,med,hi=[x[ids,:k].astype(int) for x in passed]
    up=upfront(score[:,ids],L,M,A,H)
    upr=np.where(up[:,None]==0,lo,np.where(up[:,None]==1,med,hi))
    order_i=np.argsort(-score[3,ids],kind='stable')
    eligible=(d['alarm'][ids,:k]>0)&(score[3,ids,None]>0)
    buy=np.zeros_like(eligible)
    buy[order_i]=eligible[order_i]&(eligible[order_i].cumsum(0)<=n*(M-L-F-A)//H)
    fin=np.where(buy,hi,lo)
    res['direct'][a]=med.sum(0)
    res['upfront'][a]=upr.sum(0)
    res['upbill'][a]=n*A+np.array([L,M,H])[up].sum()
    res['policy'][a]=fin.sum(0)
    res['bill'][a]=n*(A+L+F)+buy.sum(0)*H
    res['calls'][a]=buy.sum(0)
    res['repairs'][a]=(fin>lo).sum(0)
    res['damage'][a]=(fin<lo).sum(0)
    assert np.max(res['bill'][a])<=n*M and np.max(res['upbill'][a])<=n*M
 return blocks,np.array(counts),res
def terms(q,m,h):
 # Prices are in units of a full retry. Grid exact for 64 observations per effort.
 grid=np.arange(65)/64
 return q[:,None]-m[:,None],np.maximum(h[:,None]-q[:,None]-grid,0), (1-q[:,None])*np.maximum(h[:,None]-grid,0)
def lines(s,j,d,part):
 L,M,F,A,H,key=params(s,j)
 q,m,h=[d[k][:,part].mean(1) for k in ['L','M','H'+str(j)]]
 return terms(q,m,h)
def lines_at(tup,b,z):
 q,t,v=tup
 return q+(1-z)*t+z*v+np.arange(65)[None,:]/64*b
def pred(s,j,d):
 l,m,f,a,h,key=params(s,j)
 tup=lines(s,j,d,slice(64))
 b=(m-l-f-a)/h
 x=lines_at(tup,b,1).mean(0)
 y=lines_at(tup,(m-l)/h,1).mean(0)
 # Actual policy forecast: leave the task's mask group out of its neighbors.
 _,n,z=evaluate(s,j,d,'dev')
 delivery={k:float(v.mean(1).sum()/n.sum()) for k,v in z.items()}
 return dict(oracle=float(x.min()),knot=int(x.argmin()),free_knot=int(y.argmin()),margin=delivery['policy']-delivery['direct'],vs_up=delivery['policy']-delivery['upfront'],dev=delivery)
def windows(s,j,f,z,d,part):
 l,m,_,a,h,k=params(s,j)
 q,t,v=lines(s,j,d,part)
 p=np.arange(65)/64
 intercept=(q+t).mean(0)+p*(m-l-a)/h
 slope=(v-t).mean(0)-p*f/h
 lo=max([0.]+[-x/r for x,r in zip(intercept,slope) if r>1e-12])
 hi=min([1.,(m-l-a)/f]+[-x/r for x,r in zip(intercept,slope) if r< -1e-12])
 if np.any((abs(slope)<=1e-12)&(intercept< -1e-12)):hi=-1.
 return dict(z=z,fee=f,interval=[float(lo),float(hi)] if lo<=hi else [],deltas=[float((intercept+r*slope).min()) for r in [0,z,1]],knots=[int((intercept+r*slope).argmin()) for r in [0,z,1]])
def forecast():
 out={}
 for s in SC:
    for j in ROUTES:
        if s=='external':
            out[name(s,j)]=out[name('early',j)].copy()
            continue
        d=np.load(D/f'dev_{s}.npz')
        out[name(s,j)]=pred(s,j,d)
 for s,j,f,z in WINDOW:
    out[name(s,j)]['window']=windows(s,j,f,z,np.load(D/f'dev_{s}.npz'),slice(64))
 return out
if __name__=='__main__':
 out=forecast()
 for nm,v in out.items():
    print(nm,'ideal %.3f policy %.3f vs upfront %.3f'%(v['oracle'],v['margin'],v['vs_up']),v.get('window',''))
 (D/'forecast.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
