"""Render summary tables and an exploratory unit-gain and 1x screen."""
from plan import *
import csv,sys
import freeze
def run(dest):
    freeze.check()
    dest.mkdir(parents=True,exist_ok=True)
    data=json.loads((root/'results/results.json').read_text())
    diag=json.loads((root/'audit/extras.json').read_text())
    ctr=0
    with (dest/'report.csv').open('w') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['id','N','k','front_dev','front_test','policy_dev','policy_test','policy_bonf_lower','price_bonf_upper','verdict','direct','routed','upfront','bill_direct','bill_routed','bill_upfront','uniform_gap','unit_upper_dev','unit_upper_test','predict_policy_by_ratio','rows_x_trials'])
        t1=[];t2=[]
        for i,s in enumerate(SC):
            ds='early' if s=='external' else s
            for j in ROUTES:
                nm=name(s,j);l,m,f,a,h,key=params(s,j)
                item=data[nm];u=item['stats'];p=item['prediction'];meta=item['meta']
                def simple(role,source,sl):
                    with np.load(D/f'{role}_{source}.npz') as v:
                        return v['L'][:,sl].mean()-v['M'][:,sl].mean()+(m-l-f-a)/h
                simp=[simple('dev',ds,slice(64)),simple('test',s,slice(64,128))]
                def pt(k): return u[k]['point']
                fields=[p['oracle'],pt('frontier'),p['margin'],pt('contrast'),u['contrast']['bonf'][0],u['bound']['bonf'][1]]
                score=[pt('direct'),pt('policy'),pt('upfront')]
                costs=[m,pt('bill'),pt('upbill')]
                gap=diag['uniform'][nm]['actual_minus_uniform']
                wr.writerow([nm,meta['N'],meta['blocks'],*fields,meta['verdict'],*score,*costs,gap,*simp,'+' if j==1 else '-',meta['N']*64])
                route=['S','L','D','T'][i]+str(j)
                if i and j==1:
                    t1.append(r'\addlinespace[2.8pt]');t2.append(r'\addlinespace[2.8pt]')
                def math(x,n=2):return '$'+format(x,'+.'+str(n)+'f')+'$'
                t1.append(' & '.join([route]+[math(x*100,3 if nm=='late-2' and a0==2 else 2) for a0,x in enumerate(fields)]+[('Below$^{*}$' if nm=='early-2' else dict(gain='Gain',exclude='Below',open='Open')[meta['verdict']])])+r' \\')
                t2.append(' & '.join([route]+['%.2f'%(x*100) for x in score]+[math(pt('vs_up')*100)]+[str(m)]+['%.2f'%x for x in costs[1:]]+[math(gap*100)])+r' \\')
                print(nm,'simple',np.round(np.array(simp)*100,3),'knot',p['knot'],'front CI',np.round(np.array(u['frontier']['block95'])*100,3))
                if j==1:ctr+=meta['N']*5*128
    for i,lines in enumerate([t1,t2],1):
        (dest/f'table{i}.txt').write_text('\n'.join(lines)+'\n')
    print('attempts',ctr)
if __name__=='__main__':run(root/'results' if len(sys.argv)==1 else P(sys.argv[1]))
