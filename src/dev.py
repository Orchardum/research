from prepare import *
import subprocess
def split(key,role):
 return [a for a in json.loads((D/'split.json').read_text())[key] if a["role"]==role]
def solver(key,role,cap,reps,label):
 src=(raw/('top.data' if key=='top' else 's17.txt')).read_text().splitlines()
 records=split(key,role)
 s=''.join('%s %d %d %d\n'%(src[r['id']],seed('%s.%s.%s.%d'%(key,role,label,r['id'])),reps,cap) for r in records)
 p=subprocess.run([str(D/'solver')],input=s,capture_output=True,text=True,check=True)
 return np.fromstring(p.stdout,dtype=int,sep=' ').reshape(len(records),reps)
def digits(role):
 rows=gzip.decompress((raw/'digits.csv.gz').read_bytes()).decode().splitlines()
 A=np.array([list(map(int,rows[r['id']].split(','))) for r in split("digits",role)])
 return A[:,:64],A[:,64]
def digpred(role,num,reps,label):
 tr,y=digits('train')
 x,_=digits(role)
 rng=np.random.Generator(np.random.PCG64(seed('digits.'+role+'.'+label)))
 res=[]
 for c in range(10):
    b=tr[y==c]
    # Quantities are integer squared distances.
    dist=(x*x).sum(1)[:,None]+(b*b).sum(1)[None,:]-2*x@b.T
    idx=rng.integers(len(b),size=(len(x),reps,num))
    res.append(dist[np.arange(len(x))[:,None,None],idx].min(2))
 return np.argmin(np.stack(res,axis=2),axis=2)
if __name__=="__main__":
 r=solver('top','dev',4096,40,'grid')
 np.save(D/'grid.npy',r)
 print('dev sudoku',[(k, round(((r>0)&(r<=k)).mean(),4)) for k in [64,80,96,128,192,256,384,512,768,1024,1536,2048,3072,4096]])
 print('success quantiles',np.quantile(np.where(r<0,np.inf,r),[.1,.2,.3,.4,.5,.6,.7,.8]))
 x,y=digits("dev")
 for n in [1,2,4,8,16,32]:
    a=digpred('dev',n,48,'grid'+str(n))
    print(n,(a==y[:,None]).mean())
