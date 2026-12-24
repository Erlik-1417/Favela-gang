"""What stands inside a new building (true polygon, not its box) or on the route corridor in R10. python survey_inside.py -- <dump>"""
import json,math,sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from geo import *
from survey_walk import walk
from sitemap import samples
import collections
L=json.load(open(H+'/../data/mockup_layout.json')); hide=[n for v in L['hidden_objects'].values() for n in v]
g=Geo(sys.argv[sys.argv.index('--')+1],box=(3,10,54,57),hide=hide)
nm=np.array([o['name'] for o in g.obj]); keep=np.array([not n.startswith('TERRAIN_District') and 'Decal' not in n for n in nm])[g.own]
keep&=(g.hi[:,2]>1)&(g.lo[:,2]<14)  # coarse 8 cm samples: fast, and nothing relevant is smaller than a rail post
P,O=samples(g.T[keep],g.own[keep],.08); print(len(P),'samples')
def inside(p,q):
    c=np.zeros(len(p),bool); q=np.array(q)
    for a,b in zip(q,np.roll(q,-1,0)):
        k=(a[1]>p[:,1])!=(b[1]>p[:,1])
        with np.errstate(all='ignore'): c^=k&(p[:,0]<(b[0]-a[0])*(p[:,1]-a[1])/(b[1]-a[1])+a[0])
    return c
def rep(t,m):
    if not m.any(): return
    print(t)
    for i in np.unique(O[m]):
        q=P[m&(O==i)]
        if len(q)>0: print('    %-42s %6d pts  x %.2f-%.2f y %.2f-%.2f z %.2f-%.2f'%(nm[i],len(q),q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()))
for b in L['new_buildings']: rep(b['id'],inside(P,b['polygon_xy'])&(P[:,2]>b['base_z']+.05)&(P[:,2]<b['base_z']+b['height_m']+.3))
for c in L['low_terraces']: rep('terrace %.1f'%c['top_z'],inside(P,c['polygon_xy'])&(P[:,2]>c['top_z']-.5))
a=L['climbing_alley']; rep('climbing alley',(P[:,0]>41.6)&(P[:,0]<43.2)&(P[:,1]>43.1)&(P[:,1]<49.4)&(P[:,2]>3.9)&(P[:,2]<9))
rep('ground between lot and terraces, above z 4.1',(P[:,0]>34)&(P[:,0]<46.4)&(P[:,1]>35.4)&(P[:,1]<43)&(P[:,2]>4.1))
rep('lot/apron',inside(P,L['lot']['corners'])&(P[:,2]>2.3)|(P[:,0]>31.15)&(P[:,0]<33.6)&(P[:,1]>29.6)&(P[:,1]<36.9)&(P[:,2]>2.3))
for k in('route_out','passage'):
    m=np.zeros(len(P),bool)
    for a,b in zip(L[k],L[k][1:]):
        a,b=np.array(a),np.array(b); d=b[:2]-a[:2]; t=np.clip(((P[:,:2]-a[:2])@d)/(d@d),0,1); z=a[2]+(b[2]-a[2])*t
        m|=(np.linalg.norm(P[:,:2]-a[:2]-t[:,None]*d,axis=1)<.95)&(P[:,2]>z+.06)&(P[:,2]<z+2.6)
    rep('within 0.95 m of '+k,m)
