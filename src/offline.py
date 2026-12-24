"""Replay from potential trial outcomes and fixed, outcome-blind decision scores."""
import plan,analysis,sys,json
from plan import D,root
import numpy as np
import freeze
import argparse
def reproduce(folder):
    freeze.check()
    with np.load(D/'scores.npz') as fp:
        cached={n:fp[n] for n in fp.files}
    plan.train=lambda s,j,role: cached[plan.name(s,j)+'-'+role]
    assert json.loads((D/'forecast.json').read_text())==plan.forecast()
    analysis.out=folder
    analysis.run()
    expected=json.loads((root/'results/results.json').read_text())
    actual=json.loads((folder/'results.json').read_text())
    def check(a,b):
        if isinstance(a,dict):
            assert a.keys()==b.keys()
            for k in a:check(a[k],b[k])
        elif isinstance(a,list):
            assert len(a)==len(b)
            for v,u in zip(a,b):check(v,u)
        elif isinstance(a,float): assert abs(a-b)<1.e-8,(a,b)
        else:assert a==b,(a,b)
    check(expected,actual)
    print("PASS forecasts and all reported estimates")
if __name__=='__main__':
    reproduce(root/'replayed')
