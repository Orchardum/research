"""Fetch fixed upstream bytes only for an independent from-inputs rebuild."""
from prepare import raw,H
from urllib.request import Request,urlopen
from pathlib import Path
import hashlib
sources=[
("top.data","ralli/sudoku/7ebf82d4a1748797c4eeb610da35f2e5c4b7d36d/data/top1465.txt","5f6be1f215e18a4b89a5afd6c04a553b04657a88"),
("s17.txt","simonmar/parconc-examples/5797f67c2832efacd4fec91a366d537079f3a93b/sudoku17.49151.txt","45884a69be4e8d4a086f1df4c821bde7abcb9e48"),
("digits.csv.gz","scikit-learn/scikit-learn/d7914e80432c3d0ae44911ab67b4aeb0e3c2d391/sklearn/datasets/data/digits.csv.gz","e191a13019b607d4477d1031503ab46218e21040")]
def retrieve():
 raw.mkdir(parents=True,exist_ok=True)
 for key,path,digest in sources:
    url='https://raw.githubusercontent.com/'+path
    with urlopen(Request(url,headers={'User-Agent':'Orchardum-replay/1.0'}),timeout=60) as f: b=f.read()
    if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=digest: raise ValueError(key)
    if key=='s17.txt':
        t=b.splitlines()
        b=b'\n'.join(line for i in range(8) for line in t[6144*i:6144*i+256])+b'\n'
    (raw/key).write_bytes(b);print(key,H(b))
if __name__=='__main__':retrieve()
