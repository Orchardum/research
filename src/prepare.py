"""The split sees inputs only, no solver returns or digit labels. Python >=3.10."""
from pathlib import Path as P
import gzip, hashlib, json, collections, sys
import numpy as np
root=P(__file__).resolve().parent.parent
raw=root/'work/inputs'
D=root/'work'
def H(x):return hashlib.sha256(x).hexdigest()
def seed(s):return int(H(("orch004-p18-v1|"+s).encode())[:16],16)
def parse():
    out={}
    for key,path,ch in [('top','top.data','21d82f285082dc0db051f407cf23103af76bf077b368b04bd9e619f2bf6d2c1b'),('s17','s17.txt','3ec61dec6c0f1c9bfc8b559c3318106b54df51e2f895290544cef79005d88be2'),('digits','digits.csv.gz','09f66e6debdee2cd2b5ae59e0d6abbb73fc2b0e0185d2e1957e9ebb51e23aa22')]:
        b=(raw/path).read_bytes()
        assert H(b)==ch
        lines=(gzip.decompress(b) if key=='digits' else b).decode().splitlines()
        inputs=[s.rsplit(',',1)[0] if key=='digits' else s for s in lines]
        families=list(range(len(lines)))
        if key!='digits':
            masks=[sum((v!='.')<<j for j,v in enumerate(s)) for s in inputs]
            def find(i):
                while families[i]!=i:i=families[i]
                return i
            for i,m in enumerate(masks):
                for j in range(i):
                    if (masks[j]^m).bit_count()<=6:
                        u,v=find(i),find(j)
                        families[max(u,v)]=min(u,v)
            families=[find(i) for i in range(len(lines))]
        clusters=[H(inputs[j].encode()) for j in families]
        assert len(set(inputs))==len(lines)
        s=[]
        for i,t in enumerate(inputs):
            p=seed(key+'|split|'+clusters[i])%100
            role=('train' if p<35 else 'dev' if p<55 else 'test') if key=='digits' else ('test' if key=='s17' or p>=33 else 'dev')
            s.append(dict(dataset=key,id=i,group=clusters[i][:16],role=role))
        out[key]=s
    return out
if __name__=='__main__':
    out=parse()
    for k,rr in out.items():
        for role in ['train','dev','test']:
            g=collections.Counter(x['group'] for x in rr if x['role']==role)
            if g: print(k,role,sum(g.values()),len(g),max(g.values()))
    (D/'split.json').write_text(json.dumps(out,sort_keys=True,indent=1)+'\n')
    print('split',H((D/'split.json').read_bytes()))
