"""Exploratory checks after the experiment, not part of the locked protocol.
Usage: python3 -IB audit/extras.py
No retraining, solver runs, network, raw benchmark files or label-dependent splits.
"""
from pathlib import Path
from fractions import Fraction
import sys,json
sys.dont_write_bytecode=True
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import plan
work=root/'work'
out=Path(__file__).resolve().parent/'extras.json'
# Zero-based s17 sample rows matched to Top1465 development or test at mask
# Hamming distance <=6 (including exact duplicate inputs). See overlap audit.
overlap={328,336,964,1059,1118,1131,1135,1182}
draws=20000

def weights(n,domain):
    # Whole batches. One set of draws shared by routes on the same panel.
    g=np.random.Generator(np.random.PCG64(plan.seed('resample.'+domain+'.blocks')))
    w=g.multinomial(len(n),[1/len(n)]*len(n),size=draws).astype(float)
    return w/(w@n)[:,None]

def interval(x):
    return [float(t) for t in np.quantile(x,[.025,.975])]

def shuffled(ids,counts,values,d,arm,w):
    """Condition on each actual alarm count and its selected retry count.
    For b alarmed items and k purchases, each has inclusion probability k/b.
    Conditional expectation only. There is no simulated random comparator noise.
    """
    lo=d['L'][:,:64].astype(int)
    alt=d['H'+str(arm)][:,:64].astype(int)
    alarm=d['alarm'][:,:64].astype(bool)
    group=[]
    selectable=0
    for i,ix in enumerate(ids):
        p=alarm[ix]
        b=p.sum(0)
        gain=((alt[ix]-lo[ix])*p).sum(0)
        k=values['calls'][i].astype(int)
        assert np.all((k>=0)&(k<=b))
        selectable+=int(np.count_nonzero((k>0)&(k<b)))
        total=Fraction(int(lo[ix].sum()))
        for a,g,r in zip(b,gain,k):
            if r: total+=Fraction(int(g)*int(r),int(a))
        group.append(total/64)
    uniform=np.array([float(rate) for rate in group])
    delivered=values['policy'].mean(axis=1)
    reference=values['direct'].mean(axis=1)
    delta=delivered-uniform
    N=int(sum(counts))
    return dict(N=N,blocks=len(ids),batch_columns=len(ids)*64,nontrivial_allocations=selectable,
                actual=float(delivered.sum()/N),uniform=float(sum(group)/N),direct=float(reference.sum()/N),
                common_bill=float(values['bill'].sum()/(N*64)),common_total_calls=int(values['calls'].sum()),
                actual_minus_uniform=float(delta.sum()/N),
                paired_block95=interval(w@delta))

def removed(ids,n,values,d,s,arm):
    """Drop whole original batches, without repacking or training anew."""
    rem=[i for i,a in enumerate(ids) if overlap.intersection(a)]
    assert rem==[8,32,43,114]
    use=[i for i in range(len(ids)) if i not in rem]
    n=n[use]
    N=int(n.sum())
    assert N==1982 and len(use)==120
    ix=np.hstack([ids[i] for i in use])
    low,med,check,controller,hi,domain=plan.params(s,arm)
    w=weights(n,domain+'.screened')
    v={k:x[use].mean(1) for k,x in values.items()}
    margins={'vs_medium':v['policy']-v['direct'],'vs_upfront':v['policy']-v['upfront']}
    gaps={k:dict(estimate=float(diff.sum()/N),block95=interval(w@diff)) for k,diff in margins.items()}
    # Empirical perfect-check frontier, pooling the retained slots and reoptimizing.
    q,m,h=[d[key][:,64:].mean(1) for key in ['L','M','H'+str(arm)]]
    b=(med-low-check-controller)/hi
    mass=(1-q[ix]); ranked=np.argsort(-h[ix])
    consumed=np.minimum(np.cumsum(mass[ranked]),b*N)
    best=(np.diff(np.r_[0.,consumed])@h[ix][ranked]+(q[ix]-m[ix]).sum())/N
    p=np.arange(65)/64
    dual=np.vstack([((q[g]-m[g])[:,None]+(1-q[g])[:,None]*np.maximum(h[g,None]-p,0)).sum(0) for g in (ids[i] for i in use)])
    assert abs((dual.sum(0)/N+p*b).min()-best)<1e-12
    front=(w@dual+p*b).min(1)
    return dict(N=N,blocks=len(use),removed_blocks=rem,removed_N=int(sum(map(len,ids)))-N,
                medium_bill=med,means={k:float(x.sum()/N) for k,x in v.items()},
                frontier=float(best),frontier_block95=interval(front),**gaps)

def main():
    with np.load(work/'scores.npz') as saved:
        scores={k:saved[k] for k in saved.files}
    plan.train=lambda s,j,role:scores[f'{s}-{j}-{role}']
    response=dict(design='Exploratory post-lock analyses, no multiplicity adjustment.',
        units='Per task. Multiply success differences by 100 for percentage points. Bills are reserved work units.',
        bootstrap='20,000 paired draws of whole scheduling batches. Counts stay paired. Ratio of sums. Percentile intervals.',
        uniform_rule='Same retries in each batch and replicate. Draw uniformly without replacement from all observed alarms. Exact conditional expectation.',
        transfer_screen='Drop whole batches of any mask within Hamming distance six of a Top1465 mask. Retain all other assignments and scores.',
        overlap_test_rows=sorted(overlap),uniform={},screened_transfer={})
    for s in plan.SC:
        with np.load(work/('test_'+s+'.npz')) as raw:
            d={k:raw[k] for k in raw.files}
        for arm in (1,2,4):
            route=f'{s}-{arm}'
            ids,n,x=plan.evaluate(s,arm,d,'test')
            L,M,F,A,H,domain=plan.params(s,arm)
            assert np.array_equal(x['bill'],n[:,None]*(L+F+A)+H*x['calls'])
            assert np.all(x['bill']<=M*n[:,None])
            if arm==1: w=weights(n,domain)
            r=shuffled(ids,n,x,d,arm,w)
            response['uniform'][route]=r
            print(route,'actual vs uniform (pp)',[round(k*100,5) for k in [r['actual_minus_uniform'],*r['paired_block95']]])
            if s=='external':
                c=removed(ids,n,x,d,s,arm)
                response['screened_transfer'][route]=c
                print('screened',route,'frontier / policy vs M / vs up (pp)',[round(k*100,5) for k in [c['frontier'],c['vs_medium']['estimate'],c['vs_upfront']['estimate']]],'bill and upfront cost',c['means']['bill'],c['means']['upbill'])
    out.write_text(json.dumps(response,sort_keys=True,indent=2)+'\n')
if __name__=='__main__': main()
