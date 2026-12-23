"""Recreate the ten vector figures after running reproduce.py."""
from pathlib import Path
import csv, json, math, os
from fractions import Fraction as F
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent
report = json.loads((ROOT/'results/summary.json').read_text(encoding='ascii'))
OUT = ROOT/'figures'
OUT.mkdir(exist_ok=True)
candidates = [Path(os.getenv('LIBERATION_DIR', ROOT/'fonts')),
              Path('/usr/share/fonts/truetype/liberation2'),
              Path('/usr/share/fonts/truetype/liberation'),
              Path('/usr/share/fonts/liberation-serif'),
              Path('/Applications/LibreOffice.app/Contents/Resources/fonts/truetype'),
              Path.home()/'Library/Fonts', Path('/Library/Fonts')]
styles = {'R':'Regular', 'I':'Italic', 'B':'Bold', 'BI':'BoldItalic'}
for fontbase in candidates:
    if all((fontbase/('LiberationSerif-'+sub+'.ttf')).is_file() for sub in styles.values()):
        break
else:
    raise SystemExit('Set LIBERATION_DIR to the folder containing the four Liberation Serif TTF files.')
for nm, sub in styles.items():
    fm.registerFont(TTFont(nm, str(fontbase/('LiberationSerif-'+sub+'.ttf'))))

black='#15191f';blue='#214e77';clay='#92421e';gray='#505864';grid='#d4d9df';light='#f1f4f8';white='#ffffff'
w=456
def begin(n,height):
 global c,h,path,boxes
 h=height;path=OUT/('fig-'+n+'.pdf');boxes=[]
 c=Canvas(str(path),pagesize=(w,h),invariant=1,pageCompression=1,initialFontName='R',initialFontSize=9)
 c.setTitle(n);c.setAuthor('William Xu')
 c.setLineJoin(1)
def end():
 c.save()
 print(path.name)

def text(x,y,t,size=9.5,face='R',col=black,a='c',rot=0):
 c.saveState();c.translate(x,y);c.rotate(rot);c.setFillColor(HexColor(col));c.setFont(face,size)
 wid=fm.stringWidth(str(t),face,size)
 offset={'c':-wid/2,'r':-wid,'l':0}[a]
 if '√' in str(t):
  i0=offset+fm.stringWidth(t[:t.index('√')+1],face,size)
  ln(i0-.10,7.18,i0+5.5,7.18,col,.44)
 c.drawString(offset,0,str(t));c.restoreState()
 if not rot:
  rect=(x+offset,y-size*.2,x+offset+wid,y+size*.72)
  if rect[0]<-.25 or rect[1]<-.3 or rect[2]>w+.25 or rect[3]>h+.3:print('outside',path,t,rect)
  for (x0,y0,x1,y1),u in boxes:
   if min(rect[2],x1)-max(rect[0],x0)>.65 and min(rect[3],y1)-max(rect[1],y0)>1.1:print('text overlap',t,u)
  boxes.append((rect,t))
def curve(pts,col=black,sw=.6,dash=None):
 c.setLineWidth(sw);c.setStrokeColor(HexColor(col));c.setDash(dash or [])
 p=c.beginPath();p.moveTo(*pts[0])
 for x,y in pts[1:]:p.lineTo(x,y)
 c.drawPath(p);c.setDash([])
def ln(x,y,x1,y1,col=black,sw=.6,dash=None):curve([(x,y),(x1,y1)],col,sw,dash)
def rect(x,y,dx,dy,fill=white,col=black,sw=.7):
 c.setLineWidth(sw);c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(col or fill))
 c.rect(x,y,dx,dy,fill=1,stroke=int(bool(col)))
def dot(x,y,r=2.3,co=blue,fill=None,square=False,sw=.6):
 c.setLineWidth(sw);c.setFillColor(HexColor(fill or co));c.setStrokeColor(HexColor(co))
 if square:c.rect(x-r,y-r,2*r,2*r,fill=1,stroke=1)
 else:c.circle(x,y,r,fill=1,stroke=1)
def arrow(pts,col=black,sw=.8,dash=None,k=5):
 x,y=pts[-1];xa,ya=pts[-2];theta=math.atan2(y-ya,x-xa)
 curve(pts,col,sw,dash)
 c.saveState();c.translate(x,y);c.rotate(theta*180/math.pi)
 p=c.beginPath();p.moveTo(.2,0);p.lineTo(-k,.43*k);p.lineTo(-.84*k,0);p.lineTo(-k,-.43*k);p.close()
 c.setFillColor(HexColor(col));c.drawPath(p,stroke=0,fill=1);c.restoreState()
def tick(v):return str(v).replace('-','−')
def axes(x1,x2,y1,y2,xs,ys,xlabel,ylabel,dx=0,dy=0):
 pad=0.85 if xlabel=="Block rank by difference" else 0
 fx=lambda v:x1+(v-xs[0]+pad)/(xs[-1]-xs[0]+2*pad)*(x2-x1)
 fy=lambda v:y1+(v-ys[0])/(ys[-1]-ys[0])*(y2-y1)
 for v in (xs if xlabel!='First pupil’s score' else []):
  x=fx(v);ln(x,y1,x,y1-3);text(x,y1-13,tick(v),9)
 for v in ys:
  y=fy(v);ln(x1-3,y,x1,y);text(x1-6,y-3,tick(v),9,'R',black,'r')
  if y>y1:ln(x1,y,x2,y,grid,.4)
 ln(x1,y1,x2,y1);ln(x1,y1,x1,y2)
 text((x1+x2)/2,y1-26,xlabel,10)
 text(x1-25+dx,(y1+y2)/2+ylabel.count(' ')*.3+dy,ylabel,10,'R',black,'c',90)
 return fx,fy
def err(x,y,l,u,col=black):
 ln(x(l),y,x(u),y,col,1);ln(x(l),y-3.2,x(l),y+3.2,col,.8);ln(x(u),y-3.2,x(u),y+3.2,col,.8)
def hz(left,right,bottom,top,lo,hi,ticks,label,zero=False):
 fx=lambda v:left+(v-lo)/(hi-lo)*(right-left)
 for v in ticks:
  x=fx(v)
  ln(x,bottom,x,top,gray if zero and v==0 else grid,.75 if zero and v==0 else .45,[2,2] if zero and v==0 else None)
  ln(x,bottom,x,bottom-3);text(x,bottom-13,tick(v),9)
 ln(left,bottom,right,bottom)
 text((left+right)/2,bottom-26,label,10)
 return fx
def tleft(x,y,t,z=10,face='R',col=black):text(x,y,t,z,face,col,'l')
def tright(x,y,t,z=10,face='R',col=black):text(x,y,t,z,face,col,'r')

# Figure 1. Direct analytical plots of the normalized falling-time laws.
begin('apple',156)
for i in range(2):
 dx=i*231
 tleft(7+dx,144,['(a)  Predicted fall time','(b)  Difference between predictions'][i],10.6,'B')
 x,y=axes(dx+38,dx+215,31,130,[0,1,2,3,4],([0,1,2,3,4] if i==0 else [-0.5,0,0.5,1,1.5,2]),'Release height, h',['Time, t','Time difference'][i],dx=(-2 if i==0 else -4))
 if i==0:
  ln(x(1),y(0),x(1),y(1),gray,.65,[2,2]);ln(x(0),y(0),x(4),y(4),blue,1.35)
  curve([(x((i/80)**2),y(i/80)) for i in range(161)],black,1.2,[4,2])
  dot(x(4),y(4),2.25,blue);dot(x(4),y(2),2.25,black,white,True);dot(x(1),y(1),2.25,black)
  tleft(x(.3),y(3.43),'Constant speed',9.4,'R',blue)
  rect(x(.3)-1,y(2.98)-.5,23,8.5,white,None);tleft(x(.3),y(2.98),'t = h',10,'I',blue)
  ln(x(1.65),y(3.43),x(3.27),y(3.25),blue,.55)
  rect(x(2.9)-44,y(.85)-.8,88,8.5,white,None);text(x(2.9),y(.85),'Constant acceleration',9.4)
  text(x(2.9),y(.38),'t = √h',10,'I')
  ln(x(2.94),y(1.22),x(3.05),y(1.68),black,.5)
 else:
  ln(x(0),y(0),x(4),y(0),gray,.75,[2.5,2]);ln(x(4),y(0),x(4),y(2),gray,.65,[2,2])
  curve([(x((t/80)**2),y((t/80)**2-t/80)) for t in range(161)],blue,1.45)
  dot(x(1),y(0),2.5,black);dot(x(4),y(2),2.5,blue)
  rect(x(.28)-1,y(1.58)-2.2,54,10.5,white,None);tleft(x(.28),y(1.58),'Δt = h − √h',10,'I',blue)
  tleft(x(.35),y(.50),'(1, 0)',9.5)
  ln(x(.84),y(.43),x(1),y(.09),gray,.6)
  tright(x(3.57),y(1.77),'(4, 2)',9.5,'R',blue)
end()

# Figure 2. Distinguish teaching transfers from the three sets of outcome evaluations.
begin('lineage',109)
for i,(x,role,score) in enumerate([(57,'Initial teacher','W'),(228,'First successor','S'),(399,'Second successor','T')]):
 letter='ABC'[i]
 text(x,94,'Teacher '+letter,11,'B')
 text(x,80,role,9.6)
 ln(x-45,73,x+45,73,gray,.6)
 arrow([(x,72),(x,34)],black,.85)
 tleft(x+6,50,'teaches',9.1,'I',gray)
 text(x,22,'Pupils of '+letter,10.1)
 text(x,7,score,11,'BI',blue)
for x,label in [(57,'With trained aid'),(228,'Without aid')]:
 arrow([(x+45,88),(x+126,88)],blue,1.1)
 text(x+85.5,95,label,9.15,'R',blue)
end()

# Figure 3. Recover both T gains from the archived block records before reordering.
with (ROOT/'data/study_o.csv').open(encoding='ascii', newline='') as source:
 pairs = [[(F(row[arm+'_T'])-F(row['cold_T']))*10000 for arm in ('full','restricted')]
          for row in csv.DictReader(source)]
diff=sorted(a-b for a,b in pairs)
assert sum(q>0 for q in diff)==23 and sum(q<0 for q in diff)==25
assert sum(x>1 and y>1 for x,y in pairs)==44 and sum(x<=1 and y<=1 for x,y in pairs)==4
assert sum(diff)/48==F('-.0084060850779375')
begin('paired',218)
tleft(4,205,'(a)  Terminal gains over baseline',10.5,'B')
tleft(238,205,'(b)  Within-block differences',10.5,'B')
x,y=axes(39,201,32,194,[-2,0,1,3,5,7,9],[-2,0,1,3,5,7,9],'Full rule','Restricted rule',dx=-2)
ln(x(-2),y(-2),x(9),y(9),black,.72)
ln(x(1),32,x(1),194,clay,.8,[3,2]);ln(39,y(1),201,y(1),clay,.8,[3,2])
for a,b in pairs:
 dot(x(float(a)),y(float(b)),2.15,blue if a>1 else clay,white if a>1 else clay,a<=1,.87)
rect(98,154,64,28,white,None);text(130,171,'44 joint passes',9.3,'R',blue);text(130,159,'4 joint failures',9.3,'R',clay)
x,y=axes(271,448,32,194,[1,8,16,24,32,40,48],[-1.5,-1,-0.5,0,0.5,1,1.5],'Block rank by difference','Full minus restricted',dx=-5)
ln(271,y(0),448,y(0),black,.75)
for k,v in enumerate(diff):
 xx=x(k+1); yy=y(float(v))
 rect(xx-1.26,min(y(0),yy),2.52,abs(y(0)-yy),blue if v>0 else gray,None)
tleft(280,173,'Full rule higher in 23 blocks',9.2,'R',blue)
rect(304,50,137,10,white,None);tright(440,52,'Restricted rule higher in 25 blocks',9.15,'R',gray)
end()

# Figure 5. Study Y. Intervals describe contrasts only, not individual means.
begin('gains',123)
tleft(2,111,'(a)  Pupil scores',10.5,'B')
tleft(229,111,'(b)  Paired differences in pupil scores',10.5,'B')
x=hz(55,182,32,101,.887,.903,[.888,.895,.902],'Mean score')
for j,(name,m) in enumerate([('Birth',.8889136940),('Mature',.8948796411),('Fixed',.9011729878)]):
 y=90-23*j
 tleft(3,y-3,name,9.5);dot(x(m),y,2.35,blue)
 tright(219,y-3,f'{m:.6f}',8.7)
x=hz(305,447,32,101,0,.0075,[0,.002,.004,.006],'Mean difference')
for j,(name,v,l,u) in enumerate([('Mature − birth',.005966,.005514,.006406),('Fixed − mature',.006293,.005867,.006736)]):
 y=82-33*j
 tleft(230,y-3,name,9.45)
 err(x,y,l,u,black);dot(x(v),y,2.5,blue)
 rect(x(l)-51,y-4,45,9,white,None);tright(x(l)-8,y-3,'+'+f'{v:.6f}',9)
end()

# Figure 6. Two teachers agree in the whole distribution at the first transfer.
begin('votes',148)
tleft(4,136,'(a)  First pupil, both teachers',10.6,'B')
tleft(236,136,'(b)  Second pupil, by parent rule',10.6,'B')
x,y=axes(39,207,31,123,[0,1,2,3,4],[0,8,16,24],'First pupil’s score','Count out of 64')
# replace the index with fractional score labels

for i,num in enumerate([1,8,22,24,9]):
 xx=54+i*34.5
 rect(xx-10,31,20,(y(num)-31),blue,None)
 text(xx,18,['1/4','3/8','1/2','5/8','3/4'][i],9.2)
 text(xx,y(num)+3.5 if num<22 else y(num)-10,str(num),9.25,'R',black if num<22 else white)
x=hz(296,436,31,118,.49,.635,[.50,.55,.60],'Expected score')
ln(x(.625),31,x(.625),119,gray,.8,[3,2])
rect(x(.625)-77,105,74,10,white,None);tright(x(.625)-4,108,'Parent score  5/8',9.25)
for i,(name,m,st) in enumerate([('Vote 2',35/64,'35/64'),('Vote 3',33/64,'33/64')]):
 yy=85-i*32
 tleft(238,yy-3,name)
 dot(x(m),yy,2.6,blue);tleft(x(m)+7,yy-3,st,9.7)
end()

# Figure 7. Common row/column orientation, raw counts, a common sequential shading scale.
begin('overlap',132)
for i,(name,mat) in enumerate([('(a)  Active measurements',[[3,10,4],[9,5,14],[1,7,11]]),('(b)  Fixed evidence (tape)',[[2,7,3],[9,9,15],[1,8,10]])]):
 assert sum(sum(row) for row in mat)==64
 dx=i*229
 tleft(5+dx,120,name,10.5,'B')
 text(dx+134,103,'Effect of C’s template',9.8,'I')
 text(dx+11,46,'Effect of B’s template',9.8,'I',black,'c',90)
 for k,sgn in enumerate(['Positive','Zero','Negative']):
  text(dx+80+k*54,89,sgn,9.2);tright(dx+50,67-25*k,sgn,9.2)
  for j,n in enumerate(mat[k]):
   cx=dx+80+j*54;cy=70-25*k
   rgb=tuple(round(a+(b-a)*n/15) for a,b in zip((249,250,251),(25,64,104)))
   rect(cx-26.6,cy-12.1,53.2,24.2,'#%02x%02x%02x'%rgb,None)
   text(cx,cy-3.5,n,10.5,'R',white if n>8 else black)
end()

# Figure 8. Exact break-even horizons for the three policies.
begin('price',116)
x=hz(134,442,31,104,0,1200,[0,200,400,600,800,1000,1200],'Minimum number of future services')
for j,(lab,v) in enumerate([('Full records, fixed batch',report['inquiry']['complete']['first']),('Selective reads, fixed batch',report['inquiry']['selective']['first']),('Adaptive stopping',report['inquiry']['adaptive']['first'])]):
 y=93-j*25
 tleft(3,y-3,lab,9.7);ln(x(0),y,x(v),y,blue,1.1);dot(x(v),y,2.6,blue)
 tleft(x(v)+7,y-3,f'{v:,}',9.8)
end()

# Figure 10. Reported paired intervals and means.
begin('paid',140)
x=hz(153,393,31,131,-.024,.010,[-.02,-.01,0,.01],'Reduction in squared loss, net of fees',True)
paid=[('Choose route and count',.0046678840,.0030865800,.0062491881),('Target route, choose count',.0022906158,.0008386524,.0037425791),('Choose route, 32 exposures',-.0187955575,-.0211517936,-.0164393213),('Route and count, target reset',-.0148207944,-.0169529500,-.0126886388)]
for j,(lab,m,l,u) in enumerate(paid):
 y=119-25*j
 tleft(3,y-3,lab,9.65)
 err(x,y,l,u);dot(x(m),y,2.45,blue if m>0 else black,None if m>0 else white,m<0,.9)
 tright(451,y-3,tick(f'{m:+.5f}'),9.5)
end()

# Figure 9. Directed hypotheses. Path IDs and grades refer to the same interventions as S1-S2.
begin('questions',223)
def node(cx,cy,name,descr,width=92):
 rect(cx-width/2,cy-15,width,30,white,gray,.65)
 text(cx,cy+3,name,10,'B');text(cx,cy-9,descr,8.9,'R',gray)
def route(n,coords,cx,cy,kind):
 co=[blue,black,gray][kind];lw=[1.22,.78,.78][kind]
 arrow(coords,co,lw,[3,2] if kind==2 else None,4.6)
 if kind==0:rect(cx-6,cy-6,12,12,blue,None)
 elif kind==1:dot(cx,cy,6,black,white,False,.7)
 else:rect(cx-5,cy-5,10,10,white,None)
 text(cx,cy-3.15,str(n),9.4,'B',white if kind==0 else co)
node(55,198,'Initial conditions','Beliefs and costs',100)
node(216,198,'Inquiry','Choice of test',96)
node(374,198,'Discovery','Validated revision',104)
node(374,126,'Range','Feasible questions',104)
node(216,126,'New question','Extended scope',96)
node(374,54,'Improver','Ability to improve',104)
node(216,54,'Method','Update procedure',96)
route(1,[(105,198),(168,198)],136,198,1)
route(2,[(264,198),(322,198)],293,198,0)
route(3,[(374,183),(374,141)],374,162,1)
route(4,[(426,198),(448,198),(448,54),(426,54)],448,126,0)
route(5,[(322,126),(264,126)],293,126,2)
route(6,[(322,54),(264,54)],293,54,2)
route(7,[(216,141),(216,183)],216,162,2)
route(8,[(168,54),(135,54),(135,162),(188,162),(188,183)],135,108,1)
route(9,[(216,39),(216,13),(374,13),(374,39)],293,13,2)
for i,lab in enumerate(['Local intervention','Functional analogue','Open hypothesis']):
 yy=133-i*32;co=[blue,black,gray][i];ln(5,yy,27,yy,co,1.2 if i==0 else .8,[3,2] if i==2 else None)
 if i==0:rect(12,yy-4,8,8,blue,None)
 if i==1:dot(16,yy,4,black,white,False,.75)
 tleft(34,yy-3,lab,9.3)
end()

# Figure 4. Exact optima for ordered partitions. Recover both curves by dynamic programming.
def compute_curves():
 a=sorted([(v,i,z) for i,p in enumerate(pairs) for z,v in enumerate(p)])
 assert len(set(x[0] for x in a))==96
 weights=[[],[]]
 for i in range(96):
  counts=[0,0]; blocks=set()
  q=[];r=[]
  for j in range(i,96):
   _,b,t=a[j];counts[t]+=1;blocks.add(b)
   q.append(len(blocks));r.append(max(counts))
  weights[0].append(q);weights[1].append(r)
 def dp(m):
  cur=[0]+[-1000]*96;out=[]
  for k in range(1,97):
   cur=[-1000]+[max(cur[i]+m[i][j-1-i] for i in range(j)) for j in range(1,97)]
   out.append(cur[-1])
   if cur[-1]==96:return out
 return [dp(m) for m in weights]
curves=compute_curves()
assert curves == [report['ordered'][key] for key in ('known','hidden')]
begin('archive',184)
x,y=axes(39,442,31,158,[1,5,10,15,20,25,30,35,40,45,50,56],[48,60,72,84,96],'Number of ordered categories','Correct assignments out of 96',dx=-2)
for j,z in enumerate(curves):
 co=[blue,black][j]
 pts=[(x(i+1),y(v)) for i,v in enumerate(z)]
 curve(pts,co,1.05,[3,2] if j else None)
 for xx,yy in pts:dot(xx,yy,1.68 if j==0 else 1.3,co,white if j else blue,bool(j),.69)
 xx,yy=pts[-1];dot(xx,yy,2.65,co,white if j else co,bool(j),.86)
text(x(20),y(96)+10,'Block known, 20 categories',9.7,'R',blue)
tright(x(56)+2,y(96)+10,'Block hidden, 56 categories',9.7)
end()
print('Verified ordered category counts',list(map(len,curves)))

