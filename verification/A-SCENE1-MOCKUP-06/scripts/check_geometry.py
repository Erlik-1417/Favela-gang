"""Offline checks for criteria 5, 10, 11, 12 and the unchanged checks of the third mockup, on a dump of the finished scene (all visible meshes, not only colliders).
python check_geometry.py -- <dump> <part>    parts are independent and can run side by side: plan ground views closures lips clear flicker slits shortcut horizon"""
import json,math,sys,os,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from geo import *
from survey_walk import walk
L=json.load(open(H+'/../data/mockup_layout.json',encoding='utf8')); D=sys.argv[sys.argv.index('--')+1]
part=sys.argv[-1]; LATER=part=='shortcut' or part.endswith('_later'); part=part.replace('_later','')
g=Geo(D,box=(-2,-2,62,72),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_Spot'),later=LATER); R={}
def top(x,y,z): return next((s for s in g.down(x,y,z+1.2) if s[0]<z+1.2),(None,None))
if part=='plan':
    print('2 plan length %.2f m'%sum(math.dist(a[:2],b[:2]) for a,b in zip(L['route_out'],L['route_out'][1:])))
    print('10 widths, 1.1 m above ground, wall to wall (window cards and the leaf of gate d left out)'); full=g; g=Geo(D,box=(-2,-2,62,62),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_Spot','_Openings','S1_GateLeaf')) if True else g
    for i,s in enumerate(L['width_stations']):
        x,y,z=s['point']; z0=top(x,y,z)[0]; a=math.radians(s['travel_azimuth_deg']); r=[g.ray((x,y,z0+1.1),(-math.sin(a)*k,math.cos(a)*k,0),25) for k in(1,-1)]
        w=sum(q[0] for q in r) if all(r) else None; ok=w and abs(w-s['wall_to_wall_m'])<=.1
        print('  %d (%.2f,%.2f) plan %.2f measured %s %s | L %.2f %s | R %.2f %s'%(i+1,x,y,s['wall_to_wall_m'],'%.2f'%w if w else None,'PASS' if ok else 'FAIL',r[0][0],r[0][1],r[1][0],r[1][1]))
        if not ok: print('     width by height above ground:',[(h,round(sum(q[0] for q in rr),2)) for h in(.5,1.1,1.5,2,2.5,3,3.5,4,5,6) for rr in[[g.ray((x,y,z0+h),(-math.sin(a)*k,math.cos(a)*k,0),25) for k in(1,-1)]] if all(rr)])
    r=[full.ray((17.6,35.65,2.82+1.1),(-math.sin(math.radians(53))*k,math.cos(math.radians(53))*k,0),25) for k in(1,-1)]; print('     station 9 with the leaf of the closed gate in the way:',r)
    print('stairs, risers')
    for s in L['stairs']:
        a,b=np.array(s['start']),np.array(s['end']); n=int(np.linalg.norm((b-a)[:2])/.01); zs=[top(*(a+(b-a)*t)[:2],(a+(b-a)*t)[2])[0] for t in np.linspace(-.03,1.03,n)]; d=np.diff(zs); st=d[abs(d)>.05]
        print('  ',s['id'],'risers',len(st),'min %.4f max %.4f'%(abs(st).min(),abs(st).max()),'PASS' if len(st)==s['risers'] and abs(st).min()>=.15 and abs(st).max()<=.17 else 'FAIL')
if part=='ground':
    def inside(p,q):
        c=False
        for a,b in zip(q,q[1:]+q[:1]):
            if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
        return c
    rule=lambda y:3.2+.35*min(1,max(0,(y-38)/5.6)); O=L['open_ground']['polygon_xy']; lot=L['lot']['polygon_xy']; ap=L['apron']['rect']
    ter=lambda x,y:max(z for z,o in g.down(x,y,20) if o.startswith('TERRAIN_District_Zones'))
    P=[(float(x),float(y)) for x in np.arange(31.3,48.3,.5) for y in np.arange(28.5,43.7,.5) if inside((x,y),O)]
    d=[(ter(*p)-rule(p[1]),p) for p in P]; w=max(d,key=lambda t:abs(t[0])); print('open ground against the height rule: %d points, largest difference %.3f m at %s'%(len(P),*w),'PASS' if abs(w[0])<=.03 else 'FAIL')
    first=collections.Counter(); hi=[]
    for p in P:
        z,o=next(((z,o) for z,o in g.down(*p,rule(p[1])+.5) if o!='S1_LotSurface'),(None,None)); first[o]+=1
        if not o.startswith('TERRAIN_District_Zones'): hi.append((p,o,round(z-rule(p[1]),3)))
    print('  first surface below 0.5 m above the rule:',dict(first),'others:',hi)
    Q=[(float(x),float(y)) for x in np.arange(33.3,41.5,.4) for y in np.arange(28.8,34.4,.4) if inside((x,y),lot)]+[(x,y) for x in np.linspace(ap[0]+.05,ap[2]-.05,4) for y in np.linspace(ap[1]+.05,ap[3]-.05,6)]+[(21.15+9.7*u,29.16+7.76*v) for u in(.05,.5,.95) for v in(.05,.5,.95)]
    z=[ter(*p) for p in Q]; print('  lot, apron, market floor: %d points, z %.3f-%.3f'%(len(Q),min(z),max(z)),'PASS' if max(abs(v-3.2) for v in z)<=.02 else 'FAIL')
    G5=[(float(x),float(y)) for x in np.arange(31.2,48.2,.05) for y in(29.5,31,33,35.5,37.5,38,38.4,39.2,40.2,41.5,42.5,43.3) if inside((x,y),O)]; G5y=[(x,float(y)) for x in(31.4,33,35.2,38,41,42.4,44,45.7,46.6,47.6) for y in np.arange(28.5,43.6,.05) if inside((x,y),O)]
    lips=[]
    for A in(G5,G5y):
        pv=None
        for p in A:
            t=next(((z,o) for z,o in g.down(*p,rule(p[1])+.25)),None)
            if pv and t and math.dist(p,pv[0])<.08 and abs(t[0]-pv[1][0])>.05: lips.append((tuple(round(v,2) for v in p),round(t[0]-pv[1][0],3),t[1] if t[0]>pv[1][0] else pv[1][1]))
            pv=(p,t) if t else None
    print('  lips above 0.05 m on %d samples 5 cm apart:'%(len(G5)+len(G5y)),lips or 'none')
    ar=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(lot,lot[1:]+lot[:1])))/2; i=[i for i,o in enumerate(g.obj) if o['name']=='S1_LotSurface'][0]; t=g.all[g.obj[i]['off']:g.obj[i]['off']+g.obj[i]['n']]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); m=(t[:,:,2].min(1)>t[:,:,2].max()-1e-3); A=np.linalg.norm(n[m],axis=1).sum()/2
    print('lot area: plan %.2f, built top face %.2f m2, top z %.3f'%(ar,A,t[:,:,2].max()),'PASS' if abs(A-38)<=1 else 'FAIL'); print('  materials on S1 objects:',sorted({q.split(':')[1] for o in g.obj if o['name'].startswith('S1_') for q in o['subs'].split(';') if ':' in q}))
if part=='views':
    c=L['downhill_view_check']; G2=Geo(D,box=(-400,-400,500,500),skip=('StageB3_Foliage','Player/')); bad=[]; hit=collections.Counter()
    for az in c['azimuths_deg']:
        e,q=math.radians(c['ray_elevation_deg']),math.radians(az); h=G2.ray(c['eye'],(math.cos(q)*math.cos(e),math.sin(q)*math.cos(e),math.sin(e)),900); hit[h[1] if h else 'sky']+=1
        if h and not any(h[1].startswith(m[:-1]) if m.endswith('*') else h[1]==m for m in c['may_hit']): bad.append((az,round(h[0],1),h[1]))
    print('16 downhill view from the door, azimuth %d-%d:'%(c['azimuths_deg'][0],c['azimuths_deg'][-1]),dict(hit),'FAIL %s'%bad if bad else 'PASS')
    print('12 hillside above the near houses, 14.5 deg upward, 60 m'); G2=Geo(D,box=(-200,-200,300,300),skip=('StageB3_Foliage','Player/'))
    for mi,a0,a1 in[(v['moment']-1,v['azimuth_from'],v['azimuth_to']) for v in L['hill_view_checks']]:
        m=L['view_moments'][mi]['position']; o=(m[0],m[1],m[2]+1); near=[]; far=[]; n=0
        for a in np.arange(a0,a1+.01,1):
            n+=1; e,c=math.radians(14.5),math.radians(a); d=(math.cos(c)*math.cos(e),math.sin(c)*math.cos(e),math.sin(e)); h=g.ray(o,d,60); b=G2.ray(o,d,60)
            if h: near.append((float(a),round(h[0],1),h[1]))
            if b and b[1].startswith('BKD_'): far.append((float(a),round(b[0],1),b[1]))
        print('  moment %d az %d-%d: %d rays, neighborhood hits'%(mi+1,a0,a1,n),near,'FAIL' if near else 'PASS'); print('     allowed backdrop hits',far)
        print('     highest neighborhood angle per 5 deg:',[(int(a),next((t for t in np.arange(16,0,-.5) if g.ray(o,(math.cos(math.radians(a)),math.sin(math.radians(a)),math.tan(math.radians(t))),60)),0)) for a in range(a0,a1+1,5)])
if part=='closures':
    print('10 closures, lane side walls and fences: gap between each end and the nearest wall, along the closure line')
    W=Geo(D,box=(3,10,54,57),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_Closure','S1_Gate','S1_LaneWall','S1_Fence','S1_Tape','S1_Sign','S1_PipeStack','_Openings'))
    X=[dict(id=c['id'],ends_xy=c['ends_xy'],obj='S1_GateLeaf' if c['id']=='d' else 'S1_Closure_'+c['id']) for c in L['closures']]+[dict(id='lane wall %d'%(i+1),ends_xy=w['ends_xy'],obj='S1_LaneWall_%d'%(i+1)) for i,w in enumerate(L['lane_side_walls'])]+[dict(id='tape',ends_xy=L['roadworks']['tape_lot']['ends_xy'],obj='S1_Tape')]
    for c in X:
        a,b=np.array(c['ends_xy'][0]),np.array(c['ends_xy'][1]); m=(a+b)/2; d=(b-a)/np.linalg.norm(b-a); gz=next(z for z,o in W.down(*m,m[1]*0+12) if o.startswith('TERRAIN'))
        ids=[i for i,o in enumerate(g.obj) if o['name']==c['obj'] and o['active']]; T=g.T[np.isin(g.own,ids)]; pr=(T.reshape(-1,3)[:,:2]-m)@d
        vis=[i for i,o in enumerate(g.obj) if o['name'].startswith(c['obj']) and o['active']]; V=(g.T[np.isin(g.own,vis)].reshape(-1,3)[:,:2]-m)@d if c['id']!='d' else pr
        out=[]
        for h in(.3,1.0):
            for sg in(-1,1):
                # ground under the end, so that the height is measured where the wall is
                e=m+d*(pr.min()+.1 if sg<0 else pr.max()-.1); ge=next(z for z,o in W.down(*e,12) if o.startswith('TERRAIN')); r=W.ray((*m,ge+h) if ge+h>gz+.05 else (*e,ge+h),(d[0]*sg,d[1]*sg,0),6); base=0 if ge+h>gz+.05 else abs((e-m)@d)
                out.append((h,'end 1' if sg<0 else 'end 2',round(r[0]+base-abs(pr.min() if sg<0 else pr.max()),3) if r else None,r and r[1]))
        vg=round(max(pr.max()-V.max(),V.min()-pr.min()),3)
        print('  ',c['id'],'PASS' if all(o[2] is not None and o[2]<=.05 for o in out) else 'FAIL',out,'| visible part ends within %.3f m of the collider'%vg)
if part=='lips':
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
if part=='clear':
    print('clear width between stair 2 and the passage wall / passage'); 
    for s,p,h in walk(L['passage'],.7):
        z=top(*p[:2],p[2])[0]; r=[g.ray((p[0],p[1],z+.6),(-math.sin(h)*k,math.cos(h)*k,0),9) for k in(1,-1)]; print('   s=%.1f (%.2f,%.2f) L %s R %s'%(s,p[0],p[1],*['%.2f %s'%q if q else '-' for q in r]))
    a,b=[np.array(v[:2]) for v in(L['stairs'][1]['start'],L['stairs'][1]['end'])]; d=(b-a)/np.linalg.norm(b-a)
    for t in(0,.25,.5,.75,1):
        p=a+(b-a)*t; z=2.5+1.8*t; r=[g.ray((*p,z+.7),(-d[1]*k,d[0]*k,0),9) for k in(1,-1)]; print('   stair 2 t=%.2f'%t,['%.2f %s'%q if q else '-' for q in r])
    print('stair 1 clear half width at 0.5 m above the treads, left side (S1_A1) and right side')
    s=L['stairs'][0]; a,b=np.array(s['start']),np.array(s['end']); d=(b-a)[:2]/np.linalg.norm((b-a)[:2])
    for t in np.linspace(0,1,9):
        p=a+(b-a)*t; r=[g.ray((p[0],p[1],p[2]+.5),(-d[1]*k,d[0]*k,0),9) for k in(1,-1)]; print('   t=%.2f'%t,['%.2f %s'%q if q else '-' for q in r])
if part=='flicker':
    print('flicker: two front faces within 4 mm of each other on the new houses, projections and closures (0.25 m grid)')
    import collections
    n=np.cross(g.T[:,1]-g.T[:,0],g.T[:,2]-g.T[:,0]); ln=np.linalg.norm(n,axis=1); ln[ln==0]=1; n/=ln[:,None]
    hits=collections.defaultdict(list); tot=0; inew=[i for i,o in enumerate(g.obj) if o['name'].startswith(('S1_','TERRAIN_S1_')) and o['name']!='S1_LotSurface' and 'MeshRenderer' in o['comps']]; isn=np.isin(g.own,inew)
    vis=np.array(['MeshRenderer' in o['comps'] for o in g.obj])[g.own]; cache={}
    for ti in np.where(isn)[0]:
        # candidates: parallel, same facing, same plane within 4 mm, other object, overlapping boxes
        t=g.T[ti]; key=tuple(n[ti].round(5)); par=cache.get(key); par=cache.setdefault(key,np.where(vis&(n@n[ti]>.9999))[0]) if par is None else par; k=par[(g.hi[par]>=g.lo[ti]-.004).all(1)&(g.lo[par]<=g.hi[ti]+.004).all(1)&(g.own[par]!=g.own[ti])]
        if not len(k): continue
        k=k[(n[k]@n[ti]>.9999)&(abs((g.T[k][:,0]-t[0])@n[ti])<.004)]
        if not len(k): continue
        e1,e2=t[1]-t[0],t[2]-t[0]; N=max(4,int(max(np.linalg.norm(e1),np.linalg.norm(e2))/.25)); N=min(N,40)
        u,v=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N); q=u+v<1; pts=t[0]+u[q][:,None]*e1+v[q][:,None]*e2; area=ln[ti]/2/len(pts)
        for j in k:
            a,b,c=g.T[j]; v0,v1,v2=b-a,c-a,pts-a; d00,d01,d11=v0@v0,v0@v1,v1@v1; d20,d21=v2@v0,v2@v1; den=d00*d11-d01*d01
            if abs(den)<1e-12: continue
            x=(d11*d20-d01*d21)/den; y=(d00*d21-d01*d20)/den; m=(x>=0)&(y>=0)&(x+y<=1)
            if m.any(): hits[tuple(sorted((g.name(g.own[ti]),g.name(g.own[j]))))].append((area*m.sum(),pts[m].mean(0)))
    for k,v in sorted(hits.items(),key=lambda kv:-sum(a for a,_ in kv[1])):
        A=sum(a for a,_ in v); c=sum(a*p for a,p in v)/A
        if A>.002: print('   %-70s about %.3f m2 near (%.2f,%.2f,%.2f)'%(' + '.join(k),A,*c))
    print('   pairs:',sum(1 for v in hits.values() if sum(a for a,_ in v)>.002))
if part=='slits':
    print('slits: gaps of 0.5-30 cm between a new house and its neighbour (samples every 0.1 m, 1.1 m above base and 1 m under the roof)')
    import collections
    G=Geo(D,box=(3,10,54,57),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','_Openings','S1_Closure','S1_Gate','S1_LotSurface','S1_Spot','S1_mkt_','TERRAIN','S1_Terrace','S1_Climb','S1_STAIR','CABLE')); out=collections.defaultdict(list)
    for b in L['new_buildings']:
        P=np.array(b['polygon_xy']); A=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,np.roll(P,-1,0))); P=P if A>0 else P[::-1]
        for p,q in zip(P,np.roll(P,-1,0)):
            l=np.linalg.norm(q-p); d=(q-p)/l; n=np.array([d[1],-d[0]])
            for s in np.arange(.05,l,.1):
                for z in(b['base_z']+1.1,b['base_z']+b['height_m']-1):
                    o=p+d*s+n*.001; r=G.ray((*o,z),(*n,0),.3)
                    if r and r[0]>.005 and r[1]!=b['id']: out[(b['id'],r[1],'low' if z<b['base_z']+1.2 else 'high')].append((r[0],*(p+d*s)))
    for k,v in out.items(): v=np.array(v); print('   %-8s %-34s %-4s %.3f-%.3f m wide along %.1f m, x %.2f-%.2f y %.2f-%.2f'%(*k,v[:,0].min(),v[:,0].max(),len(v)*.1,v[:,1].min(),v[:,1].max(),v[:,2].min(),v[:,2].max()))

if part=='shortcut':
    print('5 short cut in the finished street'); P=[(x,y,0) for x,y in L['short_cut']]; print('  plan length %.2f m'%sum(math.dist(a[:2],b[:2]) for a,b in zip(P,P[1:])))
    s=L['roadworks']['steps']; x=31.45; zs=[g.down(x,y,3.9)[0] for y in np.arange(26.0,29.6,.01)]; d=np.diff([z for z,_ in zs]); st=d[abs(d)>.05]; print('  steps at x %.2f: %d risers, min %.4f max %.4f, surface z %.3f-%.3f'%(x,len(st),st.min(),st.max(),zs[0][0],zs[-1][0]),'PASS' if len(st)==5 and st.min()>=.15 and st.max()<=.17 else 'FAIL')
    prev=None; lip=[]; W9=[]
    for q,p,h in walk(P,.05):
        z,o=next(((z,o) for z,o in g.down(p[0],p[1],4.0) if z<3.9),(None,None))
        if prev and abs(z-prev[0])>.05 and not 26.1<p[1]<29.2: lip.append((round(p[0],2),round(p[1],2),round(z-prev[0],3),o))
        prev=(z,o); r=[]
        for hh in(.25,.5,.9,1.3): r+=[(sum(k[0] for k in e),hh,e[0][1],e[1][1]) for e in[[g.ray((p[0],p[1],z+hh),(-math.sin(h)*k,math.cos(h)*k,0),30) or (30,'-') for k in(1,-1)]]]
        W9.append((min(r),round(p[0],2),round(p[1],2)))
    m=min(W9); print('  narrowest place across the path: %.2f m at (%.2f,%.2f), %.2f m above the ground, between %s and %s'%(m[0][0],m[1],m[2],*m[0][1:]),'PASS' if m[0][0]>=1 else 'FAIL'); print('  steps above 0.05 m off the stairs:',lip or 'none')
    # nearest obstacle in any direction: the path line itself must leave room
    tr=[f for q in L['roadworks']['trench'] for f in q]; A=Geo(D,box=(28,11,34,28),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180'),later=False); bad=[]; n=0
    import itertools
    def inq(p,q):
        c=False
        for a,b in zip(q,q[1:]+q[:1]):
            if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
        return c
    low=lambda G,x,y:next((z for z,o in G.down(x,y,2.6) if not o.startswith(('S1_Terrace','BLD','PROP','S1_LotSteps','S1_Plank','S1_Fence'))),None)
    for x,y in itertools.product(np.arange(30.563,32.2,.07),np.arange(12.263,26.19,.13)):
        if not any(inq((x,y),q) for q in L['roadworks']['trench']): continue
        n+=1; a=low(A,x,y); b=low(g,x,y); d=min((abs((low(g,x2,y) or -9)-b) for x2 in(30.45,32.25)),default=0)
        if a is None or abs(a-1.25)>.33 or b is None or b<1.88: bad.append((round(x,2),round(y,2),a,b))
    print('  trench: %d points, age 3 floor z 1.25 (pipe up to 0.32 above it), finished street filled to the old ground:'%n,'PASS' if not bad else 'FAIL %d %s'%(len(bad),bad[:6]))
if part=='horizon':
    from mathutils.bvhtree import BVHTree
    print('11 bare hillside behind the open places: 1.0 m eye height, 25 degrees downward to the horizon (0), 1 degree steps'); G2=Geo(D,box=(-400,-400,500,500),skip=('StageB3_Foliage','Player/')); T=G2.T.astype(float); B=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
    for nm,pts,az in(('upper street',[(24.3,52.5),(24.4,55.8),(22.8,55.8),(26.2,55.8)],range(30,151)),('east of the lot',[(47.5,40.5),(51.3,40.5),(51.3,37.0)],range(-60,61))):
        c=collections.Counter(); ex=[]
        for x,y in pts:
            z=next(z for z,o in g.down(x,y,6) if o.startswith('TERRAIN'))
            for a in az:
                for e in range(-25,1):
                    A,E=math.radians(a),math.radians(e); h=B.ray_cast((x,y,z+1),(math.cos(A)*math.cos(E),math.sin(A)*math.cos(E),math.sin(E)),900); k='nothing' if h[2] is None else 'BKD' if G2.name(G2.own[h[2]]).startswith('BKD_') else 'neighborhood'; c[k]+=1
                    if k!='neighborhood' and len(ex)<12: ex.append(((x,y),a,e,k if h[2] is None else G2.name(G2.own[h[2]]),h[3] and round(h[3],1)))
        print('  %s: %d points, %d rays'%(nm,len(pts),sum(c.values())),dict(c),'PASS' if set(c)=={'neighborhood'} else 'FAIL',ex or '')

if part in('street','through'):
    # the plan file itself, read here a second time and independently of the builder
    V=[]; F=[]; N=[]; q=None
    for l in open(H+'/../data/street_surface.obj'):
        a=l.split()
        if a[0]=='v': V.append([float(v) for v in a[1:]])
        elif a[0]=='g': q=a[1]
        elif a[0]=='f': F.append([int(v)-1 for v in a[1:]]); N.append(q)
    O=Geo.__new__(Geo); O.obj=[dict(name=n) for n in dict.fromkeys(N)]; ix={o['name']:k for k,o in enumerate(O.obj)}; O.T=np.array(V,'f4')[np.array(F)]; O.own=np.array([ix[n] for n in N]); O.lo,O.hi=O.T.min(1),O.T.max(1)
    print('groups of street_surface.obj',{n:N.count(n) for n in ix},'PASS' if {n:N.count(n) for n in ix}==L['street_surface']['groups'] else 'FAIL'); KN,KS=L['street_surface']['kerb_y_north'],L['street_surface']['kerb_y_south']; NS=lambda G:[z for z,o in G]
if part=='street':
    print('4 main street, state',int(LATER)); bad=[]; w=(0,); W=[]; rows=[]
    for x in range(2,60,2):
        x+=.0007; zc=g.down(x,8.5,2.0)[0]; r=[]
        for d in(1,-1):   # first kerb stone face, on a second try beside a joint between two stones
            y0=(KN if d>0 else KS)-d*.15; h=next((h for dx in(0,.05,-.05) for h in[g.ray((x+dx,y0,g.down(x+dx,y0,2.0)[0][0]+.02),(0,d,0),1)] if h and h[1]=='S1_Street_kerb'),None); r.append(h and (abs(y0+d*h[0]-8.5),h[1]))
        width=r[0][0]+r[1][0] if all(r) else None; W.append(width); side=[]
        for d,k in((1,KN),(-1,KS)):   # clear sidewalk: kerb face to the first thing in the way, 0.25 to 1.6 m above it
            z=g.down(x,k+d*.3,2.0)[0][0]; hs=[g.ray((x,k+d*.005,z+h),(0,d,0),12) for h in(.25,.5,.9,1.3,1.6)]; hs=[h for h in hs if h]; b=min(hs) if hs else (99,'nothing'); side.append((round(b[0],2),b[1]))
        rows.append('   x %2d: road %s | home sidewalk %.2f to %s | sidewalk across %.2f to %s'%(x,'%.3f'%width if width else None,*side[0],*side[1]))
    print('\n'.join(rows)); print('  road width: %d stations, %.3f-%.3f m'%(len(W),min(W),max(W)) if all(W) else '  road width: no kerb found','PASS' if all(W) and all(abs(v-5.5)<=.05 for v in W) else 'FAIL')
    n=collections.Counter()
    for x in np.arange(2,58.01,2):
        for y in np.r_[np.arange(4.75,5.75,.1),5.70,5.80,np.arange(6,11.2,.4),11.2,11.31,np.arange(11.4,12.35,.1)]:
            X,Y=float(x)+.0007,float(y)+.0007; e=O.down(X,Y,3)
            if not e: bad.append((X,Y,'no plan surface')); continue
            t=[q for q in g.down(X,Y,2.0) if q[1].startswith(('S1_Street_','TERRAIN'))]; a=g.down(X,Y,2.0)[0]
            if not t: bad.append((X,Y,'no street')); continue
            n[a[1]]+=1; d=t[0][0]-e[0][0]; w=max(w,(abs(round(d,4)),round(X,2),round(Y,2),t[0][1]))
            if abs(d)>.03 or t[0][1]!='S1_Street_'+e[0][1]: bad.append((round(X,2),round(Y,2),round(d,3),t[0][1],e[0][1]))
    print('  heights against street_surface.obj: %d samples, largest difference'%sum(n.values()),w,'PASS' if not bad else 'FAIL %d %s'%(len(bad),bad[:8])); print('  first thing below z 2.0 there:',dict(n))
    print('  whole mesh: built triangles',{o['name']:o['n'] for o in g.obj if o['name'].startswith('S1_Street_')})
    J=[]
    for x in(.5,3,8,12,15.5,16.5,20,24,28,32,36,39,39.8,43,47,50,54,58.5):   # where the new street meets what lies north of it
        a=[q for q in g.down(x+.0007,12.33,2.0) if q[1].startswith(('TERRAIN','S1_Street'))][:1]; b=[q for q in g.down(x+.0007,12.37,2.0) if q[1].startswith(('TERRAIN','S1_Street'))][:1]; J.append((x,round(b[0][0]-a[0][0],3) if a and b else None,b and b[0][1]))
    print('  step at y 12.35 (north minus south):',J)
    print('stair'); z=[g.down(25.45,y,2.6)[0][0] for y in np.arange(12.0,14.9,.005)]; r=np.diff(z); print('  risers at x 25.45: %d, %s'%((r>.05).sum(),r[r>.05].round(3)),'largest other step %.3f'%max(abs(r[r<=.05])),'PASS' if (r>.05).sum()==9 and r.max()<=.20 else 'FAIL')
if part=='through':
    print('5 rays from above, 0.25 m grid, y 4.7 to 12.35, x 0 to 60, every surface on the way, state',int(LATER)); hit=collections.defaultdict(list); none=[]; n=0
    for x in np.arange(0,60.01,.25):
        for y in np.r_[np.arange(4.7,12.35,.25),12.349]:
            X,Y=min(max(float(x),.001),59.999),float(y); n+=1; d=g.down(X,Y,40,60)
            if not any(o.startswith('S1_Street_') for _,o in d): none.append((round(X,2),round(Y,2)))
            for z,o in d:
                if o.startswith('TERRAIN'): hit[o].append((round(X,2),round(Y,2),z))
    print('  %d rays, TERRAIN hits'%n,{k:(len(v),v[:4]) for k,v in hit.items()},'without any street surface',len(none),none[:5],'PASS' if not hit and not none else 'FAIL')
    P=[]; u=[k for k,o in enumerate(g.obj) if o['name']=='UTIL_District_Poles']; t=g.T[np.isin(g.own,u)]; q=t[(t[:,:,2].min(1)<2)&(t[:,:,2].max(1)>2.4)&(t[:,:,1].max(1)<14)].reshape(-1,3)
    for x in L['poles_south']['x']: v=q[abs(q[:,0]-x)<.6]; P.append((x,len(v) and (round(float(v[:,1].min()),2),round(float(v[:,1].max()),2),round(float(v[:,2].min()),2))))
    print('  poles across (x, south face y, north face y, foot z):',P,'kerb at y %.2f'%KS,'PASS' if all(p[1] and p[1][1]<=KS and abs((p[1][0]+p[1][1])/2-L['poles_south']['pole_y_after'])<=.02 for p in P) else 'FAIL'); print('  pole parts over the road below 2.2 m:',int(((q[:,1]>KS)&(q[:,1]<KN)&(q[:,2]<2.2)).sum()))
    NC=np.array([not o['name'].startswith('CABLE') for o in g.obj]); WAS=dict(CABLE_S1_Service=(.069,.116),CABLE_S2_Service=(.115,.034),CABLE_S3_Service=(.116,.062),CABLE_S4_Service=(.064,.116))   # the same distances in mockup 05
    for c in('CABLE_S1_Service','CABLE_S2_Service','CABLE_S3_Service','CABLE_S4_Service'):   # both ends of each cable: distance to the pole and to its house
        k=[i for i,o in enumerate(g.obj) if o['name']==c][0]; t=g.T[g.own==k].reshape(-1,3).astype(float); out=[]
        for e in(t[t[:,0]<t[:,0].min()+.03].mean(0),t[t[:,0]>t[:,0].max()-.03].mean(0)):
            best=(9,); mm=NC[g.own]&(g.lo<=e+.6).all(1)&(g.hi>=e-.6).all(1)
            for tri,ow in zip(g.T[mm].astype(float),g.own[mm]):
                a,b1,b2=tri[0],tri[1]-tri[0],tri[2]-tri[0]; uu,vv=np.meshgrid(np.linspace(0,1,41),np.linspace(0,1,41)); m=uu+vv<=1; pts=a+uu[m][:,None]*b1+vv[m][:,None]*b2; best=min(best,(round(float(np.linalg.norm(pts-e,axis=1).min()),3),g.name(ow)))
            out.append((tuple(e.round(2)),best))
        print('  %s ends:'%c,out,'mockup 05:',WAS[c],'PASS' if all(b[1][0]<=v+.01 for b,v in zip(out,WAS[c])) else 'FAIL')
if part=='houses' or part.startswith('gaps'):
    OLD=None if part.startswith('gaps') else Geo(D.replace('a-scene1-mockup-06','a-scene1-mockup-05'),box=(-9,-9,70,70)); G=Geo(D,box=(-60,-60,120,120),skip=('StageB3_Foliage','Player/','Figure180')); pick=lambda G,k:G.all[[o for o in G.obj if o['name']==k][0]['off']:][:[o for o in G.obj if o['name']==k][0]['n']]; w=0; nobj=0
    for h in L['houses_across']['moved'] if OLD else []:
        for k in h['objects']:
            a,b=pick(OLD,k),pick(G,k); e=float(abs(b-a-np.array([0,h['move_y_m'],h['lift_z_m']])).max()) if len(a)==len(b) else 9; w=max(w,e); nobj+=1
            if e>.005: print('   ',k,'off by',e)
    if OLD: print('6 houses across\n  %d objects, every vertex compared with mockup 05: largest error %.5f m'%(nobj,w),'PASS' if w<=.005 else 'FAIL')
    def hull(P):
        P=sorted(set(map(tuple,np.round(P,3)))); H2=[]
        for Q in(P,P[::-1]):
            k0=len(H2)
            for p in Q:
                while len(H2)>=k0+2 and (H2[-1][0]-H2[-2][0])*(p[1]-H2[-1][1])-(H2[-1][1]-H2[-2][1])*(p[0]-H2[-1][0])<=1e-9: H2.pop()
                H2.append(p)
            H2.pop()
        return np.array(H2)
    def depth(A,B):   # separating axis on two convex outlines: how far they go into each other, negative = apart
        m=9e9
        for P in(A,B):
            for a,b in zip(P,np.roll(P,-1,0)):
                n=np.array([b[1]-a[1],a[0]-b[0]]); n=n/np.linalg.norm(n); m=min(m,(A@n).max()-(B@n).min(),(B@n).max()-(A@n).min())
        return m
    import re
    stem=lambda k:re.sub(r'_(Walls|Structure)$','',k); mv={k:h['id'] for h in L['houses_across']['moved'] for k in h['objects']}
    def pieces(t):   # connected pieces, so that a step or an annex is not blown up into the outline of the whole house
        par=list(range(len(t))); key={}
        def f(i):
            while par[i]!=i: par[i]=par[par[i]]; i=par[i]
            return i
        for i,x in enumerate(np.round(t,3)):
            for p in map(tuple,x):
                if p in key: par[f(i)]=f(key[p])
                else: key[p]=i
        r=np.array([f(i) for i in range(len(t))]); return [t[r==v] for v in np.unique(r)]
    B=[]
    for o in G.obj if OLD else []:
        if not o['n'] or not o['active'] or not(o['name'].endswith(('_Walls','_Structure')) or o['name'].startswith('BLD_') and 'Shell' in o['name']) or o['path'].startswith('StageB1') or o['name'].startswith('S1_Base_'): continue
        for t in pieces(G.all[o['off']:o['off']+o['n']]):
            v=t.reshape(-1,3); H3=hull(v[:,:2]) if len(v)>3 else []
            if len(H3)>2: B.append((o['name'],mv.get(o['name'],stem(o['name'])),H3,v[:,2].min(),v[:,2].max()))
    pen={}
    for a in B:
        if a[0] not in mv: continue
        for b in B:
            if a[1]==b[1] or min(a[4],b[4])-max(a[3],b[3])<.02 or (a[2].max(0)<b[2].min(0)).any() or (b[2].max(0)<a[2].min(0)).any(): continue
            d=depth(a[2],b[2]); k=tuple(sorted((a[1],b[1])))
            if d>.001: pen[k]=max(pen.get(k,(0,)),(round(float(d),3),a[0],b[0]))
    if OLD: print('  outlines that cut into another building:',pen or 'none','PASS' if all(v[0]<=.15 for v in pen.values()) else 'FAIL'); old=lambda k:k
    bk=np.concatenate([G.all[o['off']:o['off']+o['n']] for o in G.obj if o['name'].startswith('BKD_') and o['n'] and 'House' in o['path'] or o['name'].startswith('BKD_Favela')]); lo,hi=bk.min(1),bk.max(1); mvT=np.concatenate([pick(G,k) for k in mv]); m0,m1=mvT.reshape(-1,3).min(0),mvT.reshape(-1,3).max(0)
    q=((lo<=m1+8)&(hi>=m0-8)).all(1); near=9e9
    for h in L['houses_across']['moved'] if OLD else []:
        t=np.concatenate([pick(G,k) for k in h['objects']]).reshape(-1,3); a0,a1=t.min(0),t.max(0); gap=np.maximum(np.maximum(lo[q]-a1,a0-hi[q]),0); near=min(near,float(np.linalg.norm(gap,axis=1).min()) if q.any() else 99)
    if OLD: print('  nearest backdrop house triangle (box distance, never more than the real one): %.2f m'%near,'PASS' if near>0 else 'FAIL')
    # nothing floats: horizontal rays from 3 cm outside every base outline into the house, from the ground up
    if OLD: sys.exit()
    print('5 gaps under the moved houses'); gaps=[]; n=0; inside=0; under=0; shard=int(part[4:] or 0)   # gaps1..gaps3: a third of the objects each
    def in_solid(x,y,z): c={}; [c.setdefault(o,set()).add(round(float(q),3)) for q,o in g.down(x,y,30) if q>z]; return any(len(q)%2 for o,q in c.items() if o.endswith(('_Structure','_Walls')))   # start inside a closed slab or wall: nobody can see it
    for no,(h,k) in enumerate((h,k) for h in L['houses_across']['moved'] for k in h['objects'] if k.endswith(('_Structure','_Walls'))):
        if shard and no%3!=shard-1: continue
        if 1:
            for t in pieces(pick(G,k)):
                v=t.reshape(-1,3); z0=float(v[:,2].min()); 
                H3=hull(v[v[:,2]<z0+.03][:,:2]); 
                if len(H3)<3 or z0>1.3: continue
                c=H3.mean(0)
                for a,b in zip(H3,np.roll(H3,-1,0)):
                    l=np.linalg.norm(b-a); e=(b-a)/l; nn=np.array([e[1],-e[0]])
                    for s in np.arange(.06,l-.03,.2):
                        p=a+e*s+nn*.03; st=[z for z,o in g.down(p[0],p[1],1.5) if o.startswith('S1_Street_')]
                        if not st or z0-st[0]>.6 or v[:,2].max()<st[0]+.03: continue   # hanging parts, and steps that are buried completely
                        for zz in np.arange(st[0]+.01,min(max(z0,st[0])+.06,v[:,2].max()-.005),.04):   # never above the top of a low step
                            n+=1; r=g.ray((*p,zz),(*-nn,0),.6)
                            if (not r or r[0]>.2) and in_solid(*p,zz): inside+=1; continue
                            if (not r or r[0]>.21) and z0<st[0]-.02: under+=1; continue   # the piece itself reaches below the street here; the ray went over its lower step
                            if not r or r[0]>.21: gaps.append((k,round(float(p[0]),2),round(float(p[1]),2),round(float(zz),2),r))
    print('  %d rays, %d of them start inside a wall or slab and do not count, %d pass over a step that reaches below the street, open'%(n,inside,under),len(gaps),gaps[:8],'PASS' if not gaps else 'FAIL'); 
    for o in g.obj:
        if o['name'].startswith('S1_Base_'): v=g.all[o['off']:o['off']+o['n']].reshape(-1,3); print('   ',o['name'],v.min(0).round(2),v.max(0).round(2))
if part=='yard':
    print('13 yard wall: gap at each end from the ground to its top'); W=Geo(D,box=(25,36,36,44),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_YardWall','_Openings')); q=L['yard_wall']; a,b=map(np.array,q['ends_xy']); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); m=(a+b)/2; l=np.linalg.norm(b-a)/2; worst=(-9,); V=g.T[np.isin(g.own,[i for i,o in enumerate(g.obj) if o['name']=='S1_YardWall'])].reshape(-1,3); print('  wall z %.2f-%.2f'%(V[:,2].min(),V[:,2].max()))
    for sg in(-1,1):
        gz=next(z for z,o in W.down(*(m+d*sg*(l-.4)),5.2) if o.startswith('TERRAIN')); R0=[]
        for z in np.arange(gz+.05,q['top_z'],.1):
            r=[W.ray((*(m+n*k),z),(*(d*sg),0),6) for k in(-.055,0,.055)]; R0.append((min((x[0] if x else 99)-l for x in r),max((x[0] if x else 99)-l for x in r),round(float(z),2),{x and x[1] for x in r}))
        e=max(R0,key=lambda t:t[0]); print('  end',tuple((m+d*sg*l).round(2)),'ground z %.2f, %d heights: gap (smallest over the wall thickness, negative = overlap) %.3f to %.3f m, worst at z %.2f against %s'%(gz,len(R0),min(t[0] for t in R0),e[0],e[2],e[3]),'PASS' if e[0]<=.05 else 'FAIL'); print('     largest gap at one face of the wall: %.3f m'%max(t[1] for t in R0))
