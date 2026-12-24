"""Post hoc decision sensitivity. Uses original arrays and shared bootstrap draws only."""
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import plan,analysis,freeze

def audit():
    freeze.check()
    ref=json.loads((ROOT/'results/results.json').read_text())
    ans={}
    for nm,v in ref.items():
        if v['meta']['verdict']!='exclude': continue
        s,j=nm.split('-')
        l,b,f,a,h,key=plan.params(s,int(j))
        blocks=plan.order(key,'test')
        sizes=np.array([len(g) for g in blocks])
        p=v['prediction']['knot']/64
        with np.load(ROOT/'work'/('test_'+s+'.npz')) as d:
            L,M,H=(d[u][:,64:].astype(float) for u in ('L','M','H'+j))
        draws=analysis.normdraws(64,1000,key+'.frontier')/64
        draws=np.vstack((np.full((1,64),1/64),draws))
        q,m,r=[x@draws.T for x in (L,M,H)]
        u=q-m+p*(b-l-f-a)/h+(1-q)*np.maximum(r-p,0)
        bygroup=np.array([u[g].sum(axis=0) for g in blocks])
        w=analysis.normdraws(len(sizes),20000,key+'.blocks').astype(float)
        w/=(w@sizes)[:,None]
        # Hold the original paired schedule of batch resamples fixed across columns.
        upper=np.concatenate([np.quantile(w@bygroup[:,k:k+40],1-analysis.tail,axis=0)
                              for k in range(0,1001,40)])
        assert abs(upper[0]-v['stats']['bound']['bonf'][1])<1e-10
        assert abs(u[:,0].mean()-v['stats']['bound']['point'])<1e-10
        a=upper[1:]
        ans[nm]=dict(original_upper=float(upper[0]),draws=int(a.size),
                     below_zero=int((a<0).sum()),at_or_above_zero=int((a>=0).sum()),
                     endpoint_quantiles=np.quantile(a,[.025,.5,.975]).tolist())
    return ans

if __name__=='__main__':
    results=audit()
    print(json.dumps(results,indent=2))
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
