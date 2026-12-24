"""Reachable floor and safety net from a dump of the built mockup (all gates shut). Colliders only.
blender -b --factory-startup --python-exit-code 1 --python net.py -- <dump>      writes ../data/safety_net.txt
Each preset is a capsule moved over a 0.025 m grid from the start pose. Its radius is 1.5 cm smaller than the real one, because Unity
lets the capsule press into narrow slots; so the result is never smaller than what the player reaches. The step is 0.255 / 0.38 m, not 0.20 / 0.30: the round
bottom of the capsule slides over edges a little higher than its step offset. Stored on a 0.1 m grid; net = child cells grown by 1.0 m."""
import sys,os,json,math,heapq,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
from mathutils.bvhtree import BVHTree
from geo import Geo
D=sys.argv[-1]; L=json.load(open(H+'/../data/mockup_layout.json')); S=.1; N=620
g=Geo(D,box=(2,8,56,58),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180'),colliders_only=True)
print('colliders whose shape is not their visible mesh:',[(o['name'],o['col']) for i,o in enumerate(g.obj) if o['active'] and o['col'] and i in set(g.own) and o['col']!='MeshCollider'][:20])
T=g.T.astype(float); B=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
def flood(r,hts,step,adult):
    f=.025; s=L['spawn']['position']; k0=(round(s[0]/f),round(s[1]/f)); seen={k0:s[2]}; q=collections.deque([k0]); esc=0; ray=B.ray_cast; near=B.find_nearest
    while q:
        k=q.popleft(); z0=seen[k]
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            m=(k[0]+a,k[1]+b)
            if m in seen: continue
            x,y=m[0]*f,m[1]*f
            if not(4.6<x<54 and 9<y<57): esc+=1; continue
            if adult and 20<x<30 and y<14.85: continue        # S1RouteLimit holds the adult on the curb
            h=ray((x,y,z0+step+.05),(0,0,-1),3)[0]
            if h is None: continue
            z=h[2]
            if z-z0>step or z0-z>1 or any(near((x,y,z+c),r)[0] is not None for c in hts): continue
            seen[m]=z; q.append(m)
    out={}
    for (a,b),z in seen.items():
        k=(round(a*f/S),round(b*f/S)); d=(a*f-k[0]*S)**2+(b*f-k[1]*S)**2
        if k not in out or d<out[k][0]: out[k]=(d,z,a*f,b*f)
    return {k:v[1] for k,v in out.items()},{k:v[2:] for k,v in out.items()},esc,len(seen)*f*f
o=[]; C={}
for p,(r,hts,step) in{1:(.165,(.45,.60,.77),.255),2:(.285,(.72,1.05,1.49),.38)}.items():
    seen,pos,esc,area=flood(r,hts,step,p==2); C[p]=seen; M=np.zeros((N,N),bool); 
    for x,y in seen: M[y,x]=1
    print('preset %d: %d cells, %.0f m2 for the body centre, cells that leave the map: %d, x %.1f-%.1f y %.1f-%.1f'%(p,len(seen),area,esc,*[f(k[i] for k in seen)*S for i in(0,1) for f in(min,max)]))
    for y in range(N):
        xs=sorted(x for x in np.where(M[y])[0]); run=[]
        for x in xs+[10**6]:
            if run and x!=run[-1]+1: o.append('\t'.join(['reach%d'%p,str(y),str(run[0])]+[str(round(seen[(v,y)]*100)) for v in run])); run=[]
            run.append(x)
    # outward pushes: one point every metre along the whole edge, direction = away from the reachable cells
    F=M.astype(float)
    for _ in range(3): F=(F+np.roll(F,1,0)+np.roll(F,-1,0)+np.roll(F,1,1)+np.roll(F,-1,1))/5
    gy,gx=np.gradient(F); edge=[k for k in seen if any((k[0]+a,k[1]+b) not in seen for a,b in((1,0),(-1,0),(0,1),(0,-1)))]; picked=[]
    es=set(edge); done=set()
    for st in sorted(edge):
        if st in done: continue
        q=collections.deque([st]); done.add(st)
        while q:
            k=q.popleft(); n=np.array([-gx[k[1],k[0]],-gy[k[1],k[0]]]); l=np.linalg.norm(n)
            if l>1e-6:
                n/=l
                if not any((k[0]-a)**2+(k[1]-b)**2<100-1e-6 and n@m>.5 for a,b,m in picked): picked.append((*k,n))
            for a in(-1,0,1):
                for b in(-1,0,1):
                    m=(k[0]+a,k[1]+b)
                    if m in es and m not in done: done.add(m); q.append(m)
    for i,(x,y,n) in enumerate(picked):
        c=(x,y)
        for t in range(1,5):
            m=(round(x-n[0]*t),round(y-n[1]*t))
            if m not in seen: break
            c=m
        o.append('push%d\t%d\t%.2f\t%.2f\t%.3f\t%.4f\t%.4f'%(p,i+1,*pos[c],seen[c],*n))
    print('   edge cells %d, push points %d'%(len(edge),len(picked)))
# net
M=np.zeros((N,N),bool)
for x,y in C[1]: M[y,x]=1
R=10; net=np.zeros((N,N),bool)
for a in range(-R,R+1):
    for b in range(-R,R+1):
        if a*a+b*b<=R*R: net|=np.roll(np.roll(M,a,0),b,1)
for y in range(N):
    xs=np.where(net[y])[0]
    if len(xs): cut=np.where(np.diff(xs)>1)[0]; o.append('\t'.join(['net',str(y)]+[str(v) for a,b in zip(np.r_[0,cut+1],np.r_[cut,len(xs)-1]) for v in(xs[a],xs[b])]))
# walking paths from the route to the reach points, away from walls where possible
rt=[p for k in('route_out','route_into_lot') for a,b in zip(L[k],L[k][1:]) for t in np.linspace(0,1,12) for p in[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)]]
near={k:min(10,min((abs(a)+abs(b)) for a in range(-4,5) for b in range(-4,5) if (k[0]+a,k[1]+b) not in C[1]) if any((k[0]+a,k[1]+b) not in C[1] for a in range(-4,5) for b in range(-4,5)) else 10) for k in C[1]}
for i,p in enumerate(L['reach_points']):
    tgt=min(C[1],key=lambda k:math.dist((k[0]*S,k[1]*S),p)); src={(round(x/S),round(y/S)) for x,y in rt}&set(C[1]); dist={tgt:0}; prv={}; h=[(0,tgt)]; e=None
    while h:
        d,k=heapq.heappop(h)
        if d>dist[k]: continue
        if k in src: e=k; break
        for a in(-1,0,1):
            for b in(-1,0,1):
                m=(k[0]+a,k[1]+b)
                if m==k or m not in C[1] or (a and b and ((k[0]+a,k[1]) not in C[1] or (k[0],k[1]+b) not in C[1])): continue
                nd=d+math.hypot(a,b)*(1+(2 if near[m]<=2 else .6 if near[m]<=4 else 0))
                if nd<dist.get(m,1e9): dist[m]=nd; prv[m]=k; heapq.heappush(h,(nd,m))
    print('reach point',p,'nearest reachable cell %.2f m away,'%math.dist((tgt[0]*S,tgt[1]*S),p),'no path' if e is None else 'path %.1f m'%0 if e==tgt else 'path from (%.1f,%.1f)'%(e[0]*S,e[1]*S))
    if e is None: continue
    P=[e]
    while P[-1]!=tgt: P.append(prv[P[-1]])
    P=P[::3]+([tgt] if P[::3][-1]!=tgt else []); o.append('\t'.join(['path',str(i+1)]+['%.3f'%v for k in P for v in(k[0]*S,k[1]*S,C[1][k])]))
# camera loop around the open ground, 0.5 m from the houses and gates
lp=[(31.65,29.6),(31.65,37.9),(33.0,38.2),(33.0,38.9),(35.4,38.9),(35.4,40.0),(42.1,40.0),(42.1,43.1),(46.3,43.1),(46.3,41.9),(47.7,41.9),(47.7,39.1),(45.9,39.1),(45.9,34.6),(45.5,32.1),(41.3,32.1),(41.3,28.8),(40.6,28.95),(36.95,29.1),(36.5,29.35),(32.0,29.6),(31.65,29.6)]
for a,b in zip(lp,lp[1:]):
    bad=[(round(float(x),2),round(float(y),2)) for t in np.linspace(0,1,40) for x,y in[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)] if (round(x/S),round(y/S)) not in C[1]]
    if bad: print('   loop leg',a,b,'not free at',bad[0],bad[-1])
o.append('\t'.join(['loop','-']+['%.3f'%v for x,y in lp for v in(x,y,3.2+.35*min(1,max(0,(y-38)/5.6)))]))
open(H+'/../data/safety_net.txt','w',newline='\n').write('\n'.join(o)+'\n'); print('written',len(o),'rows')
