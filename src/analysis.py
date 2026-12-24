"""Post-lock evaluation. The split, estimands, counts, rules and signs are defined in PROTOCOL.md."""
from plan import *
import freeze, csv
PGRID=np.arange(65)/64
BC=20000
REPS=1000
tail=.05/24
out=root/'results'
def normdraws(k,r,s):
    return np.random.Generator(np.random.PCG64(seed('resample.'+s))).multinomial(k,[1/k]*k,r)
def boot_summ(point,v,w):
    def show(x):return float(x)
    lower,upper=np.quantile(v,[tail,1-tail])
    return dict(point=show(point),block95=list(map(show,np.quantile(v,[.025,.975]))),within95=list(map(show,np.quantile(w,[.025,.975]))),bonf=[show(lower),show(upper)])
def frontier_diffs(comp,nu,rn,s,j,fore):
    l,m,f,a,h,key=params(s,j)
    base,t,v=comp
    def val(f,z,a):
        return base+(1-z)*t+z*v+PGRID*((m-l-a-z*f)/h)
    x=val(f,1,a);costless=val(0,1,0)
    y={'frontier':x.min(1),'bound':x[:,fore['knot']],'free_bound':costless[:,fore['free_knot']],'free':costless.min(1)}
    if 'window' in fore:
        w=fore['window']
        for ix,z in enumerate([0,w['z'],1]):
            arr=val(w['fee'],z,a)
            y['W'+str(ix)]=arr.min(1)
    return y
def within(d,s,j,fw):
    # Bootstrap paired replicate columns on the frontier half. Count pass bins to
    # compute all price duals without allocating a task x price x draw tensor.
    key=info(s)[-1]; draws=normdraws(64,REPS,key+'.frontier')
    n=len(d['L'])
    vals=[]
    for step in range(0,REPS,100):
        z=draws[step:step+100].astype(float)
        q,m,h=[(z@d[k][:,64:].astype(float).T).round().astype(int) for k in ['L','M','H'+str(j)]]
        base=(q-m).mean(1)[:,None]/64
        def surplus(counts,weights=None):
            idx=counts+65*np.arange(len(z))[:,None]
            w=None if weights is None else weights.ravel()
            freq=np.bincount(idx.ravel(),weights=w,minlength=65*len(z)).reshape(-1,65)/n
            return freq@np.maximum(PGRID[:,None]-PGRID,0)
        t=surplus(np.maximum(h-q,0))
        v=surplus(h,1-q/64)
        vals.append(frontier_diffs((base,t,v),None,None,s,j,fw))
    return {k:np.concatenate([i[k] for i in vals]) for k in vals[0]}
def one(s,j,d,fore):
    l,m,f,a,h,key=params(s,j)
    blocks,n,c=evaluate(s,j,d,'test')
    nT=n.sum()
    mult=normdraws(len(n),BC,key+'.blocks').astype(float)
    norm=np.vstack((np.ones((1,len(n))),mult))
    norm/= (norm@n)[:,None]
    cols=normdraws(64,REPS,key+'.real')/64
    sums={}
    c['contrast']=c['policy']-c['direct'];c['vs_up']=c['policy']-c['upfront']
    c['billgap']=c['bill']-m*n[:,None];c['vs_up_cost']=c['bill']-c['upbill']
    for k,w in c.items():
        vals=norm@w.mean(1)
        sums[k]=boot_summ(vals[0],vals[1:],cols@w.sum(0)/nT)
    below=lambda a: a['point']<0
    a,b,v=lines(s,j,d,slice(64,128))
    arr=[norm@np.array([x[I].sum(0) for I in blocks]) for x in (a,b,v)]
    front=frontier_diffs(arr,None,None,s,j,fore)
    withinrep=within(d,s,j,fore)
    for k,x in front.items():
        sums[k]=boot_summ(x[0],x[1:],withinrep[k])
    seq=fore['oracle']>0
    verdict='gain' if sums['contrast']['bonf'][0]>0 else 'exclude' if sums['bound']['bonf'][1]<0 else 'open'
    assert not (sums['contrast']['bonf'][0]>0 and sums['bound']['bonf'][1]<0)
    meta=dict(scenario=s,ratio=j,N=int(nT),blocks=len(n),budget=m,charge=l+f+info(s)[3],
       ceiling_match=bool((sums['frontier']['point']>0)==seq),policy_match=bool((sums['contrast']['point']>0)==(fore['margin']>0)),
       verdict=verdict,free_sign=bool(sums['free_bound']['point']<0))
    if 'window' in fore:
        w=fore['window']
        v=windows(s,j,w['fee'],w['z'],d,slice(64,128))
        assert np.allclose(v['deltas'],[sums['W'+str(i)]['point'] for i in range(3)])
        meta['window']=v
    return {'meta':meta,'stats':sums,'prediction':fore}
def run():
    freeze.check();out.mkdir(exist_ok=True)
    pre=json.loads((D/'forecast.json').read_text())
    results={}
    for s in SC:
        with np.load(D/('test_'+s+'.npz')) as fp:d={k:fp[k] for k in fp.files}
        assert all(a.shape==(len(split(info(s)[-1],'test')),128) for a in d.values())
        for j in ROUTES:
            key=name(s,j)
            v=one(s,j,d,pre[key])
            u=v['stats'];a=v['meta']
            print(key,'nblocks',a['blocks'],'forecast %.2f, observed %.2f, direct %.2f, policy %.2f, upfront %.2f; upper %.2f; gain L %.2f; outcome'%tuple(100*x for x in [pre[key]['oracle'],u['frontier']['point'],u['direct']['point'],u['policy']['point'],u['upfront']['point'],u['bound']['bonf'][1],u['contrast']['bonf'][0]]),a['verdict'],flush=True)
            if 'window' in a:print(a['window'],[np.round(u['W'+str(i)]['block95'],4).tolist() for i in range(3)],flush=True)
            results[key]=v
    (out/'results.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
    with (out/'estimates.csv').open('w') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['route','metric','point','block_lo','block_hi','repeat_lo','repeat_hi','adjusted_lo','adjusted_hi'])
        for key,v in results.items():
            for k,r in v['stats'].items():wr.writerow([key,k,r['point'],*r['block95'],*r['within95'],*r['bonf']])
    print('forecast agreement',sum(v['meta']['ceiling_match'] for v in results.values()),sum(v['meta']['policy_match'] for v in results.values()))
if __name__=='__main__':run()
