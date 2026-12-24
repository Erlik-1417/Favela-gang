"""Offline checks 4-10 on a dump of the finished mockup scene (all visible meshes, not only colliders).
python check_geometry.py -- <dump> <part>    parts are independent and can run side by side: plan views closures lips clear flicker slits"""
import json,math,sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from geo import *
from survey_walk import walk
L=json.load(open(H+'/../data/mockup_layout.json')); D=sys.argv[sys.argv.index('--')+1]
g=Geo(D,box=(-2,-2,62,62),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_LotSurface','S1_Spot')); R={}
def top(x,y,z): return next((s for s in g.down(x,y,z+1.2) if s[0]<z+1.2),(None,None))
part=sys.argv[-1]
if part=='plan':
    print('4 plan length %.2f m'%sum(math.dist(a[:2],b[:2]) for a,b in zip(L['route_out'],L['route_out'][1:])))
    print('5 widths, 1.1 m above ground, wall to wall (window cards and the leaf of gate d left out)'); full=g; g=Geo(D,box=(-2,-2,62,62),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_LotSurface','S1_Spot','_Openings','S1_GateLeaf')) if True else g
    for i,s in enumerate(L['width_stations']):
        x,y,z=s['point']; z0=top(x,y,z)[0]; a=math.radians(s['travel_azimuth_deg']); r=[g.ray((x,y,z0+1.1),(-math.sin(a)*k,math.cos(a)*k,0),25) for k in(1,-1)]
        w=sum(q[0] for q in r) if all(r) else None; ok=w and abs(w-s['wall_to_wall_m'])<=.1
        print('  %d (%.2f,%.2f) plan %.2f measured %s %s | L %.2f %s | R %.2f %s'%(i+1,x,y,s['wall_to_wall_m'],'%.2f'%w if w else None,'PASS' if ok else 'FAIL',r[0][0],r[0][1],r[1][0],r[1][1]))
        if not ok: print('     width by height above ground:',[(h,round(sum(q[0] for q in rr),2)) for h in(.5,1.1,1.5,2,2.5,3,3.5,4,5,6) for rr in[[g.ray((x,y,z0+h),(-math.sin(a)*k,math.cos(a)*k,0),25) for k in(1,-1)]] if all(rr)])
    r=[full.ray((17.6,35.65,2.82+1.1),(-math.sin(math.radians(53))*k,math.cos(math.radians(53))*k,0),25) for k in(1,-1)]; print('     station 9 with the leaf of the closed gate in the way:',r)
    print('6 risers')
    for s in L['stairs']:
        a,b=np.array(s['start']),np.array(s['end']); n=int(np.linalg.norm((b-a)[:2])/.01); zs=[top(*(a+(b-a)*t)[:2],(a+(b-a)*t)[2])[0] for t in np.linspace(-.03,1.03,n)]; d=np.diff(zs); st=d[abs(d)>.05]
        print('  ',s['id'],'risers',len(st),'min %.4f max %.4f'%(abs(st).min(),abs(st).max()),'PASS' if len(st)==s['risers'] and abs(st).min()>=.15 and abs(st).max()<=.17 else 'FAIL')
    print('7 level: lot, apron, market floor (terrain under the block)')
    lc=np.array(L['lot']['corners']); P=[('lot',*(lc[0]*(1-u)*(1-v)+lc[1]*u*(1-v)+lc[2]*u*v+lc[3]*(1-u)*v)) for u in(.03,.35,.65,.97) for v in(.03,.5,.97)]
    q=L['apron']['rect']; P+=[('apron',q[0]+(q[2]-q[0])*u,q[1]+(q[3]-q[1])*v) for u in(.05,.95) for v in(.03,.5,.97)]; P+=[('market',21.45+9.7*u,29.16+7.76*v) for u in(.05,.5,.95) for v in(.05,.5,.95)]
    Z=[(n,x,y,next(z for z,o in g.down(x,y,20) if o=='TERRAIN_District_Zones')) for n,x,y in P]; bad=[t for t in Z if abs(t[3]-3.2)>.02]
    print('  %d points, z %.3f-%.3f'%(len(Z),min(t[3] for t in Z),max(t[3] for t in Z)),'PASS' if not bad else 'FAIL %s'%bad)
if part=='views':
    print('8 downhill glimpse'); m=L['view_moments'][0]['position']; o=(m[0],m[1],m[2]+1); bad=[]
    for a in np.arange(271,281.01,.5):
        e,c=math.radians(-5),math.radians(a); d=(math.cos(c)*math.cos(e),math.sin(c)*math.cos(e),math.sin(e)); h=g.ray(o,d,m[1]/-d[1]); 
        if h: bad.append((round(float(a),1),round(h[0],1),h[1]))
    print('  21 rays, blocked',bad,'FAIL' if bad else 'PASS')
    print('9 hillside above the near houses, 14.5 deg upward, 60 m'); G2=Geo(D,box=(-200,-200,300,300),skip=('StageB3_Foliage','Player/'))
    for mi,a0,a1 in((3,25,48),(4,30,80)):
        m=L['view_moments'][mi]['position']; o=(m[0],m[1],m[2]+1); near=[]; far=[]; n=0
        for a in np.arange(a0,a1+.01,1):
            n+=1; e,c=math.radians(14.5),math.radians(a); d=(math.cos(c)*math.cos(e),math.sin(c)*math.cos(e),math.sin(e)); h=g.ray(o,d,60); b=G2.ray(o,d,60)
            if h: near.append((float(a),round(h[0],1),h[1]))
            if b and b[1].startswith('BKD_'): far.append((float(a),round(b[0],1),b[1]))
        print('  moment %d az %d-%d: %d rays, neighborhood hits'%(mi+1,a0,a1,n),near,'FAIL' if near else 'PASS'); print('     allowed backdrop hits',far)
        print('     highest neighborhood angle per 5 deg:',[(int(a),next((t for t in np.arange(16,0,-.5) if g.ray(o,(math.cos(math.radians(a)),math.sin(math.radians(a)),math.tan(math.radians(t))),60)),0)) for a in range(a0,a1+1,5)])
if part=='closures':
    print('10 closures: gap between each end and the nearest wall, along the closure line')
    W=Geo(D,box=(8,10,54,57),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_Closure','S1_Gate','_Openings'))
    for c in L['closures']:
        a,b=np.array(c['ends_xy'][0]),np.array(c['ends_xy'][1]); m=(a+b)/2; d=(b-a)/np.linalg.norm(b-a); gz=next(z for z,o in W.down(*m,m[1]*0+12) if o.startswith('TERRAIN'))
        ids=[i for i,o in enumerate(g.obj) if (o['name']=='S1_GateLeaf' if c['id']=='d' else o['name']=='S1_Closure_'+c['id'])]; T=g.T[np.isin(g.own,ids)]; pr=(T.reshape(-1,3)[:,:2]-m)@d
        vis=[i for i,o in enumerate(g.obj) if o['name'].startswith('S1_Closure_'+c['id'])]; V=(g.T[np.isin(g.own,vis)].reshape(-1,3)[:,:2]-m)@d if c['id']!='d' else pr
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
    hits=collections.defaultdict(list); tot=0; inew=[i for i,o in enumerate(g.obj) if o['name'].startswith(('S1_',)) and o['name']!='S1_LotSurface' and 'MeshRenderer' in o['comps']]; isn=np.isin(g.own,inew)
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
