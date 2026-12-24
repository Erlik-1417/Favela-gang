"""Offline checks 4-9 on a dump of the finished mockup scene (all visible meshes, not only colliders). python check_geometry.py -- <dump> """
import json,math,sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from geo import *
from survey_walk import walk
L=json.load(open(H+'/../data/mockup_layout.json')); D=sys.argv[sys.argv.index('--')+1]
g=Geo(D,box=(-2,-2,62,62),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_LotSurface','S1_Spot')); R={}
def top(x,y,z): return next((s for s in g.down(x,y,z+1.2) if s[0]<z+1.2),(None,None))
print('4 plan length %.2f m'%sum(math.dist(a[:2],b[:2]) for a,b in zip(L['route_out'],L['route_out'][1:])))
print('5 widths, 1.1 m above ground')
for i,s in enumerate(L['width_stations']):
    x,y,z=s['point']; z0=top(x,y,z)[0]; a=math.radians(s['travel_azimuth_deg']); r=[g.ray((x,y,z0+1.1),(-math.sin(a)*k,math.cos(a)*k,0),25) for k in(1,-1)]
    w=sum(q[0] for q in r) if all(r) else None; ok=w and abs(w-s['wall_to_wall_m'])<=.2
    print('  %d (%.2f,%.2f) plan %.2f measured %s %s | L %.2f %s | R %.2f %s'%(i+1,x,y,s['wall_to_wall_m'],'%.2f'%w if w else None,'PASS' if ok else 'FAIL',r[0][0],r[0][1],r[1][0],r[1][1]))
    if not ok: print('     width by height above ground:',[(h,round(sum(q[0] for q in rr),2)) for h in(.5,1.1,1.5,2,2.5,3,3.5,4,5,6) for rr in[[g.ray((x,y,z0+h),(-math.sin(a)*k,math.cos(a)*k,0),25) for k in(1,-1)]] if all(rr)])
print('6 risers')
for s in L['stairs']:
    a,b=np.array(s['start']),np.array(s['end']); n=int(np.linalg.norm((b-a)[:2])/.01); zs=[top(*(a+(b-a)*t)[:2],(a+(b-a)*t)[2])[0] for t in np.linspace(-.03,1.03,n)]; d=np.diff(zs); st=d[abs(d)>.05]
    print('  ',s['id'],'risers',len(st),'min %.4f max %.4f'%(abs(st).min(),abs(st).max()),'PASS' if len(st)==s['risers'] and abs(st).min()>=.15 and abs(st).max()<=.17 else 'FAIL')
print('7 level: lot, apron, market floor (terrain under the block)')
lc=np.array(L['lot']['corners']); P=[('lot',*(lc[0]*(1-u)*(1-v)+lc[1]*u*(1-v)+lc[2]*u*v+lc[3]*(1-u)*v)) for u in(.03,.35,.65,.97) for v in(.03,.5,.97)]
q=L['apron']['rect']; P+=[('apron',q[0]+(q[2]-q[0])*u,q[1]+(q[3]-q[1])*v) for u in(.05,.95) for v in(.03,.5,.97)]; P+=[('market',21.45+9.7*u,29.16+7.76*v) for u in(.05,.5,.95) for v in(.05,.5,.95)]
Z=[(n,x,y,next(z for z,o in g.down(x,y,20) if o=='TERRAIN_District_Zones')) for n,x,y in P]; bad=[t for t in Z if abs(t[3]-3.2)>.02]
print('  %d points, z %.3f-%.3f'%(len(Z),min(t[3] for t in Z),max(t[3] for t in Z)),'PASS' if not bad else 'FAIL %s'%bad)
print('8 downhill glimpse'); m=L['view_moments'][0]['position']; o=(m[0],m[1],m[2]+1); bad=[]
for a in np.arange(271,281.01,.5):
    e,c=math.radians(-5),math.radians(a); d=(math.cos(c)*math.cos(e),math.sin(c)*math.cos(e),math.sin(e)); h=g.ray(o,d,m[1]/-d[1]); 
    if h: bad.append((round(float(a),1),round(h[0],1),h[1]))
print('  21 rays, blocked',bad,'FAIL' if bad else 'PASS')
print('9 hillside reveal'); G2=Geo(D,box=(-200,-200,300,300),skip=('StageB3_Foliage','Player/')); m=L['view_moments'][3]['position']; o=(m[0],m[1],m[2]+1); bad=[]
for a in np.arange(25,60.01,1):
    e,c=math.radians(14),math.radians(a); h=G2.ray(o,(math.cos(c)*math.cos(e),math.sin(c)*math.cos(e),math.sin(e)),60)
    if h: bad.append((float(a),round(h[0],1),h[1]))
print('  36 rays, blocked',bad,'FAIL' if bad else 'PASS')
print('lips 0.05-0.25 m on the walking surface (5 cm steps, stairs excluded), lanes to 0.9 m off the line; taller objects are obstacles'); lips={}; obst={}
for nm in('route_out','route_into_lot','passage'):
    for off in((-.6,-.3,0,.3,.6) if nm=='passage' else(-.9,-.6,-.3,0,.3,.6,.9)):
        prev=None
        for s,p,h in walk(L[nm],.05):
            x,y=p[0]-math.sin(h)*off,p[1]+math.cos(h)*off
            if any(math.dist((x,y),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))<1.0 for st in L['stairs'] for a,b in[(st['start'],st['end'])] for t in np.linspace(-.05,1.05,12)): prev=None; continue
            z,ob=top(x,y,p[2])
            if z is None: prev=None; continue
            if prev and math.dist((x,y),prev[1])<.12:
                dz=abs(z-prev[0]); q=ob if z>prev[0] else prev[2]
                if dz>.05: (lips if dz<=.25 else obst).setdefault((nm,q),[]).append((round(s,1),off,round(dz,2)))
            prev=(z,(x,y),ob)
for t,dd in(('lip',lips),('obstacle',obst)):
    for k,v in dd.items(): print('  ',t,*k,'(s, side offset, height):',v[:8])
print('   lips within 0.6 m of the line on ground surfaces:',sum(1 for k,v in lips.items() for q in v if abs(q[1])<=.6 and k[1].startswith(('TERRAIN','S1_'))))
print('ground against plan, max |d| off the stairs: %.3f'%max(abs(top(*p[:2],p[2])[0]-p[2]) for nm in('route_out','passage') for s,p,h in walk(L[nm],.4) if not any(math.dist(p[:2],(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))<.45 for st in L['stairs'] for a,b in[(st['start'],st['end'])] for t in np.linspace(0,1,12))))
print('clear width between stair 2 and the passage wall / passage'); 
for s,p,h in walk(L['passage'],.7):
    z=top(*p[:2],p[2])[0]; r=[g.ray((p[0],p[1],z+.6),(-math.sin(h)*k,math.cos(h)*k,0),9) for k in(1,-1)]; print('   s=%.1f (%.2f,%.2f) L %s R %s'%(s,p[0],p[1],*['%.2f %s'%q if q else '-' for q in r]))
a,b=[np.array(v[:2]) for v in(L['stairs'][1]['start'],L['stairs'][1]['end'])]; d=(b-a)/np.linalg.norm(b-a)
for t in(0,.25,.5,.75,1):
    p=a+(b-a)*t; z=2.5+1.8*t; r=[g.ray((*p,z+.7),(-d[1]*k,d[0]*k,0),9) for k in(1,-1)]; print('   stair 2 t=%.2f'%t,['%.2f %s'%q if q else '-' for q in r])
print('things in new buildings / over the route')
for b in L['new_buildings']:
    P=np.array(b['polygon_xy']); lo=[*(P.min(0)+.03),b['base_z']+.1]; hi=[*(P.max(0)-.03),b['base_z']+b['height_m']-.05]; mm=((g.hi>lo)&(g.lo<hi)).all(1); import collections
    print('  ',b['id'],{k:v for k,v in collections.Counter(g.name(i) for i in g.own[mm]).items() if not k.startswith(('S1_','TERRAIN'))})
print('neighbours within 0.3 m of the hidden CL08_D03')
A=Geo(D,active_only=False); ids=[i for i,o in enumerate(A.obj) if o['name'].startswith('CL08_D03')]; mm=np.isin(A.own,ids); lo,hi=A.T[mm].reshape(-1,3).min(0)-.3,A.T[mm].reshape(-1,3).max(0)+.3
print('   D03 box',lo.round(1),hi.round(1),sorted({A.name(i) for i in A.own[((A.hi>lo)&(A.lo<hi)).all(1)] if A.obj[i]['active'] and not A.name(i).startswith(('CL08_D03','TERRAIN','S1_'))}))
print('stair 1 clear half width at 0.5 m above the treads, left side (S1_A1) and right side')
s=L['stairs'][0]; a,b=np.array(s['start']),np.array(s['end']); d=(b-a)[:2]/np.linalg.norm((b-a)[:2])
for t in np.linspace(0,1,9):
    p=a+(b-a)*t; r=[g.ray((p[0],p[1],p[2]+.5),(-d[1]*k,d[0]*k,0),9) for k in(1,-1)]; print('   t=%.2f'%t,['%.2f %s'%q if q else '-' for q in r])
