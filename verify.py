"""Offline verification for the prospective study. Run from this package root."""
from pathlib import Path as P
import hashlib,shutil,subprocess as sp,sys,json,math,tempfile,zipfile
root=P(__file__).resolve().parent
def check(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:check(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):check(x,y)
    elif isinstance(a,float):assert abs(a-b)<1.e-8
    else: assert a==b
def main():
    assert __debug__
    for line in (root/'SHA256SUMS').read_text().splitlines():
        want,key=line.split('  ',1)
        assert hashlib.sha256((root/key).read_bytes()).hexdigest()==want,key
    with zipfile.ZipFile(root/'P004-Prospective-Protocol-20261224.zip') as z:
        for k in z.namelist():assert (root/k).read_bytes()==z.read(k),k
    print('PASS file integrity and all original protocol entries',flush=True)
    with tempfile.TemporaryDirectory() as t:
        d=P(t)
        for item in ('work','src','results','audit'):shutil.copytree(root/item,d/item)
        for item in ('LOCK.sha256','PROTOCOL.md'):shutil.copyfile(root/item,d/item)
        def run(*args):sp.run([sys.executable,'-B',*args],cwd=d,check=True)
        run('src/offline.py')
        run('audit/extras.py')
        check(json.loads((d/'audit/extras.json').read_text()),json.loads((root/'audit/extras.json').read_text()))
        run('src/diagnostic.py')
        run('audit/boundary.py','replayed/boundary.json')
        check(json.loads((d/'replayed/boundary.json').read_text()),json.loads((root/'audit/boundary.json').read_text()))
        print('PASS post hoc boundary check')
        run('src/tables.py','replayed')
        for i in ('table1.txt','table2.txt'):
            assert (d/'replayed'/i).read_text()==(d/'results'/i).read_text()
            if '--tex' in sys.argv:
                tex=P(sys.argv[sys.argv.index('--tex')+1]).resolve()
                assert (d/'results'/i).read_text().strip() in tex.read_text()
        print('PASS both table bodies and exploratory analyses')
        if '--figure' in sys.argv:
            run('src/figure.py','replayed/coverage.pdf')
            assert (d/'replayed/coverage.pdf').read_bytes()==(root/'results/coverage.pdf').read_bytes()
            print('PASS vector figure byte comparison')
if __name__=='__main__': main()
