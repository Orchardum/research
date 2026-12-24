"""Post hoc counterchecks from locked outcomes. No new solver trials."""
from plan import *
import freeze
def main():
    freeze.check()
    report={}
    # Extra work accounting for search. Count only attempted assignments,
    # not validation, controller time, propagation cost or queueing.
    with np.load(D/'scores.npz') as st:
        for s in SC:
            with np.load(D/f'test_{s}.npz') as d:
                for j in ROUTES:
                    L,M,F,A,H,key=params(s,j)
                    if key=='digits': continue
                    scores=st[name(s,j)+'-test']
                    b=np.zeros((len(scores[3]),64),dtype=bool)
                    for g in order(key,'test'):
                        ids=g[np.argsort(-scores[3,g],kind='stable')]
                        ok=(d['alarm'][ids,:64]>0)&(scores[3,ids,None]>0)
                        b[ids]=ok&(ok.cumsum(0)<=len(ids)*(M-L-F-A)//H)
                    direct=float(d['Mnodes'][:,:64].mean())
                    both=float((d['Lnodes'][:,:64]+b*d[f'H{j}nodes'][:,:64]).mean())
                    report[name(s,j)]={'placements_direct':direct,'placements_adaptive':both}
    a=D/'centroid.npz'
    if (raw/'digits.csv.gz').exists():
        x,y=digits('test')
        bank,lab=digits('train')
        centers=np.array([bank[lab==v].mean(0) for v in range(10)])
        good=((x[:,None,:]-centers)**2).sum(2).argmin(1)==y
        if a.exists():
            assert np.array_equal(good,np.load(a)['correct'])
        else:np.savez_compressed(a,correct=good)
    g=np.load(a)['correct']
    report['centroid']={'correct':int(g.sum()),'n':len(g),'rate':float(g.mean())}
    print(report)
    q=root/'results'/'diagnostic.json'
    if q.exists():assert json.loads(q.read_text())==report
    else:q.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
