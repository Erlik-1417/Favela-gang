import json,math,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geo import *
L=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../data/mockup_layout.json')))
D=sys.argv[sys.argv.index('--')+1]
hide=[n for v in L['hidden_objects'].values() for n in v]
g=Geo(D,hide=hide); print('tris',len(g.T))
def walk(pts,step=.8):
    s=0
    for a,b in zip(pts,pts[1:]):
        l=math.dist(a[:2],b[:2]); n=max(1,round(l/step))
        for i in range(n):
            t=i/n; yield s+l*t,[a[k]+(b[k]-a[k])*t for k in range(3)],math.atan2(b[1]-a[1],b[0]-a[0])
        s+=l
    yield s,pts[-1],math.atan2(b[1]-a[1],b[0]-a[0])
for nm in('route_out','route_into_lot','passage'):
    print('==',nm)
    for s,p,h in walk(L[nm]):
        surf=[(z,n) for z,n in g.down(*p[:2],z=20) if z<p[2]+2.2]
        sd=[]
        for sg in(1,-1):
            r=g.ray((p[0],p[1],p[2]+.6),(-math.sin(h)*sg,math.cos(h)*sg,0),12); sd.append('%.2f %s'%r if r else '-')
        print('s%5.1f (%.2f,%.2f) plan %.2f d%+.2f'%(s,*p,surf[0][0]-p[2] if surf else 9),[(z,n) for z,n in surf[:3]],'| L',sd[0],'| R',sd[1])
print('== inside new buildings / walls')
for b in L['new_buildings']:
    P=np.array(b['polygon_xy']); lo=[*P.min(0),b['base_z']+.15]; hi=[*P.max(0),b['base_z']+b['height_m']]
    m=((g.hi>lo)&(g.lo<hi)).all(1); import collections
    print(b['id'],collections.Counter(g.name(i) for i in g.own[m]).most_common(12)); 
    zs=[g.down(x,y,z=20)[-1][0] if g.down(x,y,z=20) else None for x in np.linspace(lo[0],hi[0],4) for y in np.linspace(lo[1],hi[1],4)]; print('   lowest ground',zs)
