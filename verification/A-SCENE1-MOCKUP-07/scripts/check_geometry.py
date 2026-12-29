"""Offline checks on a dump of the finished scene, criteria 2, 3 and 8. Shortened from A-SCENE1-MOCKUP-06.
python check_geometry.py -- <dump> <part>    parts are independent and run side by side: street through views gaps1 gaps2 gaps3 (+ _later for the finished street)"""
import json,math,sys,os,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from geo import *
L=json.load(open(H+'/../data/mockup_layout.json',encoding='utf8')); D=sys.argv[sys.argv.index('--')+1]
part=sys.argv[-1]; LATER=part=='shortcut' or part.endswith('_later'); part=part.replace('_later','')
g=Geo(D,box=(-2,-2,62,72),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_Spot'),later=LATER); R={}
def top(x,y,z): return next((s for s in g.down(x,y,z+1.2) if s[0]<z+1.2),(None,None))
if part=='views':
    c=L['downhill_view_check']; G2=Geo(D,box=(-400,-400,500,500),skip=('StageB3_Foliage','Player/')); bad=[]; hit=collections.Counter()
    for az in c['azimuths_deg']:
        e,q=math.radians(c['ray_elevation_deg']),math.radians(az); h=G2.ray(c['eye'],(math.cos(q)*math.cos(e),math.sin(q)*math.cos(e),math.sin(e)),900); hit[h[1] if h else 'sky']+=1
        if h and not any(h[1].startswith(m[:-1]) if m.endswith('*') else h[1]==m for m in c['may_hit']): bad.append((az,round(h[0],1),h[1]))
    print('8 downhill view from the door, azimuth %d-%d:'%(c['azimuths_deg'][0],c['azimuths_deg'][-1]),dict(hit),'FAIL %s'%bad if bad else 'PASS')
    print('8 hillside above the near houses, 14.5 deg upward, 60 m'); G2=Geo(D,box=(-200,-200,300,300),skip=('StageB3_Foliage','Player/'))
    for mi,a0,a1 in[(v['moment']-1,v['azimuth_from'],v['azimuth_to']) for v in L['hill_view_checks']]:
        m=L['view_moments'][mi]['position']; o=(m[0],m[1],m[2]+1); near=[]; far=[]; n=0
        for a in np.arange(a0,a1+.01,1):
            n+=1; e,c=math.radians(14.5),math.radians(a); d=(math.cos(c)*math.cos(e),math.sin(c)*math.cos(e),math.sin(e)); h=g.ray(o,d,60); b=G2.ray(o,d,60)
            if h: near.append((float(a),round(h[0],1),h[1]))
            if b and b[1].startswith('BKD_'): far.append((float(a),round(b[0],1),b[1]))
        print('  moment %d az %d-%d: %d rays, neighborhood hits'%(mi+1,a0,a1,n),near,'FAIL' if near else 'PASS'); print('     allowed backdrop hits',far)
        print('     highest neighborhood angle per 5 deg:',[(int(a),next((t for t in np.arange(16,0,-.5) if g.ray(o,(math.cos(math.radians(a)),math.sin(math.radians(a)),math.tan(math.radians(t))),60)),0)) for a in range(a0,a1+1,5)])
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
    print('2 main street, state',int(LATER)); W=[]; bad=[]; w=(0,); n=collections.Counter()
    for x in range(2,59,4):
        X=x+.0007; r=[]
        for y0,d in((KN,1),(KS,-1)):   # from the road outward: the first place where the surface stands 5 cm above the road beside the kerb line
            zr=g.down(X,y0-d*.3,2.0)[0][0]; r.append(next((y0+d*s for s in np.arange(-.25,.4,.01) if g.down(X,y0+d*s,2.0)[0][0]>zr+.05),None))
        e=[next((y for y in np.arange(10,10+d*3,d*.01) if g.down(X,float(y),2.0)[0][1]!='S1_Street_road'),None) for d in(1,-1)]; W.append(e[0]-e[1])
        print('   x %2d: road surface y %.2f to %.2f = %.2f m; raised edge at y %s and %s'%(x,e[1],e[0],W[-1],*['%.2f'%v if v else None for v in r[::-1]]))
    print('  road width: %d stations, %.2f-%.2f m'%(len(W),min(W),max(W)),'PASS' if all(abs(v-3.3)<=.1 for v in W) else 'FAIL')
    for x in np.arange(2,58.01,4):
        for y in np.r_[np.arange(7.2,12.35,.05)]:
            X,Y=float(x)+.0007,float(y)+.0007; e=O.down(X,Y,3); a=g.down(X,Y,2.0); t=[q for q in a if q[1].startswith(('S1_Street_','TERRAIN')) and 'moto' not in q[1]]; e=[q for q in e if 'moto' not in q[1]]
            if not e or not t: bad.append((round(X,2),round(Y,2),'no surface',bool(e),bool(t))); continue
            n[a[0][1]]+=1; d=t[0][0]-e[0][0]; w=max(w,(abs(round(d,4)),round(X,2),round(Y,2),t[0][1]))
            if abs(d)>.03 or t[0][1].startswith('TERRAIN'): bad.append((round(X,2),round(Y,2),round(d,3),t[0][1],e[0][1]))
    print('  heights against street_surface.obj: %d samples, largest difference'%sum(n.values()),w,'PASS' if not bad else 'FAIL %d %s'%(len(bad),bad[:8])); print('  first thing below z 2.0 there:',dict(n))
if part=='through':
    print('2 rays from above, 0.25 m grid, y 4.7 to 12.35, x 0 to 60, every surface on the way, state',int(LATER)); hit=collections.defaultdict(list); none=[]; n=0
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
if part.startswith('gaps'):
    G=Geo(D,box=(-60,-60,120,120),skip=('StageB3_Foliage','Player/','Figure180')); pick=lambda G,k:G.all[[o for o in G.obj if o['name']==k][0]['off']:][:[o for o in G.obj if o['name']==k][0]['n']]
    def hull(P):
        P=sorted(set(map(tuple,np.round(P,3)))); H2=[]
        for Q in(P,P[::-1]):
            k0=len(H2)
            for p in Q:
                while len(H2)>=k0+2 and (H2[-1][0]-H2[-2][0])*(p[1]-H2[-1][1])-(H2[-1][1]-H2[-2][1])*(p[0]-H2[-1][0])<=1e-9: H2.pop()
                H2.append(p)
            H2.pop()
        return np.array(H2)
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
    print('3 gaps under the moved houses'); gaps=[]; n=0; inside=0; under=0; joint=0; shard=int(part[4:] or 0)   # gaps1..gaps3: a third of the objects each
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
                            if (not r or r[0]>.21) and all(q and q[0]<=.21 for q in(g.ray((*p,zz+k),(*-nn,0),.6) for k in(-.005,.005))): joint+=1; continue   # the ray hit a joint of a few mm inside the building itself (source model), closed 5 mm above and below
                            if not r or r[0]>.21: gaps.append((k,round(float(p[0]),2),round(float(p[1]),2),round(float(zz),2),r))
    print('  %d rays, %d of them start inside a wall or slab and do not count, %d pass over a step that reaches below the street, %d meet a joint under 1 cm inside the building model, open'%(n,inside,under,joint),len(gaps),gaps[:8],'PASS' if not gaps else 'FAIL'); 
