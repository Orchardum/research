from dev import *
import time
A=['early','late','image','external']
def info(s):
 # L, M, verifier, decision cost, domain
 return {'early':(512,1536,16,8,'top'),'late':(2048,4096,16,8,'top'),
     'image':(10,40,10,1,'digits'),'external':(512,1536,16,8,'s17')}[s]
def fields(key,role):
 tasks=split(key,role)
 if key=='digits':
    X,_=digits(role)
    x=X.reshape(-1,8,8)/16.0
    parts=[x.mean(axis=1),x.mean(axis=2),x.reshape(-1,4,2,4,2).mean((2,4)).reshape(-1,16),x.std(axis=(1,2))[:,None]]
    return np.column_stack(parts)
 src=(raw/('top.data' if key=='top' else 's17.txt')).read_text().splitlines()
 out=[]
 for r in tasks:
    p=src[r['id']]
    sets=[p[j*9:j*9+9] for j in range(9)]+[p[j::9] for j in range(9)]+[''.join(p[k] for k in range(81) if k//27*3+(k%9)//3==j) for j in range(9)]
    counts=[9-u.count('.') for u in sets];dc=[p.count(str(j)) for j in range(1,10)]
    left=[len(set('123456789')-set(sets[j//9]+sets[j%9+9]+sets[18+(j//27)*3+(j%9)//3])) for j,c in enumerate(p) if c=='.']
    out.append([len(left),np.mean(left),np.std(left),*np.bincount(left,minlength=10)[1:7],np.std(dc),min(dc),max(dc)]+[w for a in (counts[:9],counts[9:18],counts[18:]) for w in (np.std(a),min(a),max(a))])
 return np.array(out)
def gen(s,role):
 L,M,F,A,key=info(s)
 dest=D/(role+'_'+s+'.npz')
 assert not dest.exists()
 reps=64 if role=='dev' else 128
 st=time.monotonic()
 labels={'L':L,'M':M,'H1':M,'H2':2*M,'H4':4*M}
 # Full trace repeated with independent seeds per effort, including the M-cost replacement.
 results={}
 for k,n in labels.items():
    if key!='digits':
       t=solver(key,role,n,reps,s+'.'+k)
       results[k]=np.array(t>0,dtype=np.uint8)
       results[k+'nodes']=np.abs(t).astype('uint16')
       if k=='L':results['alarm']=np.array(t<=0,dtype=np.uint8)
    else:
       y=digpred(role,n//10,reps,s+'.'+k)
       X,lab=digits(role)
       results[k]=(y==lab[:,None]).astype('uint8')
       if k=='L':
         tx,ty=digits('train')
         means=np.array([tx[ty==z].mean(0) for z in range(10)])
         verifier=((X[:,None,:]-means)**2).sum(2).argmin(axis=1)
         results['alarm']=(y!=verifier[:,None]).astype('uint8')
    print(role,s,k,'generated',results[k].shape,round(time.monotonic()-st,1),flush=True)
 np.savez_compressed(dest,**results)
if __name__=='__main__':
 role=sys.argv[1];s=sys.argv[2];assert s in A
 if role=='test':
    import freeze
    freeze.check()
 else: assert role=='dev' and s!='external'
 gen(s,role)
