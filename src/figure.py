"""Rebuild the held-out coverage curves from the second half of each trial array."""
from plan import *
import os
os.environ['SOURCE_DATE_EPOCH']='1797980400'
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
for k,f in [('r','Regular'),('b','Bold')]:
    fm.registerFont(TTFont(k,str(root/'src/fonts'/('LiberationSerif-'+f+'.ttf'))))
dark='#15191F';mut='#465260';grid='#D4D9DF';blue='#214E77';rust='#92421E'
def draw(to):
    ht=181
    c=Canvas(str(to),pagesize=(454,ht),invariant=True,initialFontName='r')
    c.setTitle('Coverage and delivery on held-out tasks'); c.setAuthor('Orchardum')
    def text(x,y,s,size=8.8,f='r',ink=dark,a='l'):
        c.setFont(f,size);c.setFillColor(col(ink))
        {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[a](x,ht-y,str(s))
    def line(x,y,xx,yy,color=grid,sw=.45):
        c.setStrokeColor(col(color));c.setLineWidth(sw);c.line(x,ht-y,xx,ht-yy)
    report=json.loads((root/'results/results.json').read_text())
    text(0,9,'Expected success relative to direct Medium (percentage points)',9.5,'b')
    for i,(s,j,fee,zstar) in enumerate(WINDOW):
        v=report[name(s,j)]; win=v['meta']['window']
        assert win['fee']==fee and win['z']==zstar
        left=22+229*i;right=left+192
        t=35;b=146
        x=lambda a:left+(right-left)*a
        y=lambda w:t+(b-t)*(3-w)/7.5
        lo,hi=win['interval']
        c.setFillColor(col('#E3EDF5'));c.rect(x(lo),ht-b,x(hi)-x(lo),b-t,fill=1,stroke=0)
        text(left,25,['(a) Digits, D1','(b) Longer search, L2'][i],9.6,'b')
        text(right,25,'Check fee '+str(fee),8.8,ink=mut,a='r')
        for g in [-4,-2,0,2]:
            line(left,y(g),right,y(g),mut if g==0 else grid,.8 if g==0 else .45)
            text(left-5,y(g)+2.8,str(g).replace('-','−'),8.6,ink=mut,a='r')
        for g in np.linspace(0,1,5):
            line(x(g),b,x(g),b+2,mut,.5)
            text(x(g),b+12,str(round(g*100))+'%',8.6,ink=mut,a='c')
        line(left,b,right,b,mut,.5)
        with np.load(D/f'test_{s}.npz') as d:
            q,t0,v0=lines(s,j,d,slice(64,128))
        L,M,F,A,H,key=params(s,j)
        p=np.arange(65)/64
        intercept=(q+t0).mean(0)+p*(M-L-A)/H
        slope=(v0-t0).mean(0)-p*fee/H
        rate=lambda z:100*np.min(intercept+z*slope)
        path=c.beginPath()
        for k,z in enumerate(sorted(set([*np.linspace(0,1,1001),lo,hi,zstar]))):
            (path.lineTo if k else path.moveTo)(x(z),ht-y(rate(z)))
        c.setStrokeColor(col(blue));c.setLineWidth(1.4);c.drawPath(path)
        for k,z in enumerate([0,zstar,1]):
            rec=v['stats']['W'+str(k)]
            assert abs(rate(z)-rec['point']*100)<1e-8
            bot,top=[y(a*100) for a in rec['block95']]
            line(x(z),bot,x(z),top,rust,1.25)
            for yv in [bot,top]:line(x(z)-2.1,yv,x(z)+2.1,yv,rust,.9)
            c.setFillColor(col(rust));c.circle(x(z),ht-y(rate(z)),2.1,fill=1,stroke=0)
        text((left+right)/2,174,'Share of first answers checked',9.2,a='c')
    c.showPage();c.save()
if __name__=='__main__':draw(P(sys.argv[1]) if len(sys.argv)>1 else root/'results'/'coverage.pdf')
