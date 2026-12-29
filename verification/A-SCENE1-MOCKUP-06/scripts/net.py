"""Reachable floor and safety net from a dump of the built mockup (all gates shut), for both states. Colliders only.
blender -b --factory-startup --python-exit-code 1 --python net.py -- <dump> <work> flood <state 0|1> <preset 1|2>     one flood fill, written to <work>
                                                                    -- <dump> <work> merge                            writes ../data/safety_net.txt
Each preset is a capsule moved over a 0.025 m grid from the start pose. Its radius is 1.5 cm smaller than the real one, because Unity
lets the capsule press into narrow slots; so the result is never smaller than what the player reaches. The step is 0.255 / 0.38 m, not 0.20 / 0.30: the round
bottom of the capsule slides over edges a little higher than its step offset. Stored on a 0.1 m grid.
The fill goes 0.35 m past the father's turn line and no further (the call may overshoot by 0.3 m at most; Play Mode measures the real value). net = cells of both presets grown by 1.0 m."""
import sys,os,json,math,heapq,collections,pickle; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
A=sys.argv[sys.argv.index('--')+1:]; D,WK,MODE=A[:3]; L=json.load(open(H+'/../data/mockup_layout.json',encoding='utf8')); S=.1; N=620; PAST=.35
FC=L['father_call']; PC=[p for p in L['terrace']['edge_pieces'][:11] if p['end'][0]>p['start'][0]+.01]
def lines(state): return [(n,FC[n]['first_line'],FC[n]['turn_line']) for n in('cadde','ust','dogu')]
def on_terrace(x,y): return any(p['start'][0]<=x<p['end'][0] and y>=p['start'][1]+(p['end'][1]-p['start'][1])*(x-p['start'][0])/(p['end'][0]-p['start'][0]) for p in PC)   # same rule as S1Data.OnTerrace
def beyond(P,x,y):
    """same rule as S1FatherCall.Depth: metres past the turn line, None when far from it"""
    _,f,t=P; q=f+t
    if not(min(p[0] for p in q)-1.2<x<max(p[0] for p in q)+1.2 and min(p[1] for p in q)-1.2<y<max(p[1] for p in q)+1.2): return None
    if P[0]=='cadde' and on_terrace(x,y): return None
    mx,my=(f[0][0]+f[1][0])/2,(f[0][1]+f[1][1])/2; m=-9
    for a,b in zip(t,t[1:]):
        l=math.dist(a,b); n=(-(b[1]-a[1])/l,(b[0]-a[0])/l)
        if (mx-a[0])*n[0]+(my-a[1])*n[1]>0: n=(-n[0],-n[1])
        m=max(m,(x-a[0])*n[0]+(y-a[1])*n[1])
    return m
if MODE=='side':
    # criterion 8: paths along both sidewalks and across the street for one preset, without call lines. A sidewalk path takes the sidewalk and leaves it for the road only where it is blocked.
    from mathutils.bvhtree import BVHTree
    from geo import Geo
    p=int(A[3]); g=Geo(D,box=(-2,-6,62,16),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180'),colliders_only=True); T=g.T.astype(float); B=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
    r,hts={1:(.20,(.45,.60,.75)),2:(.32,(.72,1.05,1.49))}[p]; f=.05; Z={}
    def free(i,j):
        if (i,j) not in Z:
            x,y=i*f+.003,j*f+.003; h=B.ray_cast((x,y,1.35),(0,0,-1),3); z=h[0][2] if h[0] is not None else None
            if z is not None and (g.name(g.own[h[2]]) .startswith('S1_Street_')==False or any(B.find_nearest((x,y,z+c),r)[0] is not None for c in hts)): z=None
            Z[i,j]=z
        return Z[i,j]
    KN,KS=L['street_surface']['kerb_y_north'],L['street_surface']['kerb_y_south']; o=[]
    def path(src,goal,cost):
        dist={}; prv={}; h=[]
        for s in src:
            if free(*s) is not None: dist[s]=0; h.append((0,s))
        heapq.heapify(h)
        while h:
            d,k=heapq.heappop(h)
            if d>dist[k]: continue
            if goal(k):
                q=[k]
                while q[-1] in prv: q.append(prv[q[-1]])
                return q[::-1]
            for a in(-1,0,1):
                for b in(-1,0,1):
                    m=(k[0]+a,k[1]+b)
                    if m==k or not(.6/f<=m[0]<=59.4/f and 4/f<=m[1]<=13/f) or free(*m) is None or a and b and (free(k[0]+a,k[1]) is None or free(k[0],k[1]+b) is None) or abs(Z[m]-Z[k])>.26: continue
                    nd=d+math.hypot(a,b)*cost(m)
                    if nd<dist.get(m,1e9): dist[m]=nd; prv[m]=k; heapq.heappush(h,(nd,m))
    def out(name,q,extra=''):
        if q is None: print('preset',p,name,'NO PATH FAIL'); return
        s=[q[0]]+[c for a,c,b in zip(q,q[1:],q[2:]) if (c[0]-a[0],c[1]-a[1])!=(b[0]-c[0],b[1]-c[1])]+[q[-1]]; o.append('\t'.join(['side%d'%p,name]+['%.3f'%v for k in s for v in(k[0]*f+.003,k[1]*f+.003,Z[k])])); y=[k[1]*f for k in q]; road=[k[0]*f for k in q if KS<k[1]*f<KN]; run=[]
        for x in sorted(set(round(v,2) for v in road)):
            if run and x-run[-1][1]<.11: run[-1][1]=x
            else: run.append([x,x])
        print('preset %d %s: %d points, y %.2f-%.2f%s'%(p,name,len(s),min(y),max(y),extra+(', on the road at x '+', '.join('%.1f-%.1f'%tuple(v) for v in run) if name.startswith('sidewalk') else '')))
    for name,on,y0,y1 in(('sidewalk_home',lambda y:y>KN+.13,KN+.15,12.6),('sidewalk_across',lambda y:y<KS-.13,4.6,KS-.13)):
        out(name,path([(round(.8/f),j) for j in range(round(y0/f),round(y1/f)+1)],lambda k:k[0]*f>=59.2 and on(k[1]*f),lambda k:1 if on(k[1]*f) else 8))
    for i in range(10):
        x=3+6*i; c=round(x/f); ok=lambda q:q
        # the nearest x where both sidewalks have room
        for w in sorted(range(-60,61),key=abs):
            a=[j for j in range(round(11.45/f),round(12.4/f)) if free(c+w,j) is not None]; b=[j for j in range(round(4.7/f),round(5.6/f)) if free(c+w,j) is not None]
            if a and b and all(free(c+w,j) is not None for j in range(b[-1],a[0]+1)): break
        else: print('preset',p,'crossing near',x,'NO PLACE FAIL'); continue
        k=[(c+w,j) for j in range(b[len(b)//2],a[len(a)//2]+1)]; o.append('\t'.join(['side%d'%p,'crossing_%02d'%(i+1)]+['%.3f'%v for q in(k[0],k[-1]) for v in(q[0]*f+.003,q[1]*f+.003,Z[q])])); print('preset %d crossing %d at x %.2f, y %.2f-%.2f'%(p,i+1,(c+w)*f,k[0][1]*f,k[-1][1]*f))
    open('%s/side_%d.txt'%(WK,p),'w',newline='\n').write('\n'.join(o)+'\n'); sys.exit(0)
if MODE=='flood':
    from mathutils.bvhtree import BVHTree
    from geo import Geo
    state,preset=int(A[3]),int(A[4]); g=Geo(D,box=(2,8,60,62),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180'),colliders_only=True,later=state==1)
    odd=[(o['name'],o['col']) for i,o in enumerate(g.obj) if o['active'] and o['col'] and i in set(g.own) and o['col']!='MeshCollider'][:20]
    T=g.T.astype(float); B=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist()); PL=lines(state)
    r,hts,step={1:(.165,(.45,.60,.77),.255),2:(.285,(.72,1.05,1.49),.38)}[preset]
    f=.025; s=L['spawn']['position']; k0=(round(s[0]/f),round(s[1]/f)); seen={k0:s[2]}; q=collections.deque([k0]); esc=0; ray=B.ray_cast; near=B.find_nearest; stopped=collections.Counter()
    boxes=[(min(p[0] for p in a+b)-1.2,min(p[1] for p in a+b)-1.2,max(p[0] for p in a+b)+1.2,max(p[1] for p in a+b)+1.2,(n,a,b)) for n,a,b in PL]
    while q:
        k=q.popleft(); z0=seen[k]
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            m=(k[0]+a,k[1]+b)
            if m in seen: continue
            x,y=m[0]*f,m[1]*f
            if not(4.6<x<58 and 9<y<60): esc+=1; continue
            c=next((c for c in boxes if c[0]<x<c[2] and c[1]<y<c[3]),None)
            if c and (beyond(c[4],x,y) or -9)>PAST: stopped[c[4][0]]+=1; continue
            h=ray((x,y,z0+step+.05),(0,0,-1),3)[0]
            if h is None: continue
            z=h[2]
            if z-z0>step or z0-z>1 or any(near((x,y,z+c),r)[0] is not None for c in hts): continue
            seen[m]=z; q.append(m)
    out={}
    for (a,b),z in seen.items():
        k=(round(a*f/S),round(b*f/S)); d=(a*f-k[0]*S)**2+(b*f-k[1]*S)**2
        if k not in out or d<out[k][0]: out[k]=(d,z,a*f,b*f)
    pickle.dump(({k:v[1] for k,v in out.items()},{k:v[2:] for k,v in out.items()}),open('%s/flood_%d_%d.pkl'%(WK,state,preset),'wb'))
    print('state %d preset %d: %d cells, %.0f m2 for the body centre, cells that leave the map: %d, x %.1f-%.1f y %.1f-%.1f, cut at the call lines %s, colliders whose shape is not their visible mesh %s'%(state,preset,len(out),len(seen)*f*f,esc,*[h(k[i] for k in out)*S for i in(0,1) for h in(min,max)],dict(stopped),odd)); sys.exit(0)
o=[]
for state in(0,1):
    net=np.zeros((N,N),bool); C={}
    for p in(1,2):
        seen,pos=pickle.load(open('%s/flood_%d_%d.pkl'%(WK,state,p),'rb')); C[p]=seen; M=np.zeros((N,N),bool)
        for x,y in seen: M[y,x]=1
        for y in range(N):
            xs=sorted(x for x in np.where(M[y])[0]); run=[]
            for x in xs+[10**6]:
                if run and x!=run[-1]+1: o.append('\t'.join(['reach%d_%d'%(state,p),str(y),str(run[0])]+[str(round(seen[(v,y)]*100)) for v in run])); run=[]
                run.append(x)
        # outward pushes: one point every metre along the whole edge, direction = away from the reachable cells
        F=M.astype(float)
        for _ in range(3): F=(F+np.roll(F,1,0)+np.roll(F,-1,0)+np.roll(F,1,1)+np.roll(F,-1,1))/5
        gy,gx=np.gradient(F); edge=[k for k in seen if any((k[0]+a,k[1]+b) not in seen for a,b in((1,0),(-1,0),(0,1),(0,-1)))]; picked=[]; es=set(edge); done=set()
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
            o.append('push%d_%d\t%d\t%.2f\t%.2f\t%.3f\t%.4f\t%.4f'%(state,p,i+1,*pos[c],seen[c],*n))
        print('state %d preset %d: edge cells %d, push points %d'%(state,p,len(edge),len(picked)))
        for a in range(-10,11):
            for b in range(-10,11):
                if a*a+b*b<=100: net|=np.roll(np.roll(M,a,0),b,1)
    for y in range(N):
        xs=np.where(net[y])[0]
        if len(xs): cut=np.where(np.diff(xs)>1)[0]; o.append('\t'.join(['net%d'%state,str(y)]+[str(v) for a,b in zip(np.r_[0,cut+1],np.r_[cut,len(xs)-1]) for v in(xs[a],xs[b])]))
    for P in lines(state):   # criterion: the net lies at least 0.5 m beyond every turn line
        t=P[2]; bad=0
        for a,b in zip(t,t[1:]):
            for u in np.linspace(0,1,60):
                x,y=a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u
                if (round(x/S),round(y/S)) in C[1]:
                    for w in range(24):
                        X,Y=x+.5*math.cos(w*math.pi/12),y+.5*math.sin(w*math.pi/12)
                        if not net[round(Y/S),round(X/S)]: bad+=1
        print('state %d, %s: net points closer than 0.5 m to the turn line: %d'%(state,P[0],bad))
    # walking paths from the route to the reach points, away from walls where possible
    G=C[1]; rt=[p for k in('route_out','route_into_lot') for a,b in zip(L[k],L[k][1:]) for t in np.linspace(0,1,12) for p in[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)]]
    M=np.ones((N,N),bool); 
    for x,y in G: M[y,x]=0
    nr=np.full((N,N),10); 
    for a in range(-4,5):
        for b in range(-4,5): nr=np.where(np.roll(np.roll(M,a,0),b,1),np.minimum(nr,abs(a)+abs(b)),nr)
    for i,p in enumerate(L['reach_points']+(L['reach_points_later'] if state else [])):
        tgt=min(G,key=lambda k:math.dist((k[0]*S,k[1]*S),p)); src={(round(x/S),round(y/S)) for x,y in rt}&set(G); dist={tgt:0}; prv={}; h=[(0,tgt)]; e=None
        while h:
            d,k=heapq.heappop(h)
            if d>dist[k]: continue
            if k in src: e=k; break
            for a in(-1,0,1):
                for b in(-1,0,1):
                    m=(k[0]+a,k[1]+b)
                    if m==k or m not in G or (a and b and ((k[0]+a,k[1]) not in G or (k[0],k[1]+b) not in G)): continue
                    v=nr[m[1],m[0]]; nd=d+math.hypot(a,b)*(1+(2 if v<=2 else .6 if v<=4 else 0))
                    if nd<dist.get(m,1e9): dist[m]=nd; prv[m]=k; heapq.heappush(h,(nd,m))
        print('state',state,'reach point',p,'nearest reachable cell %.2f m away,'%math.dist((tgt[0]*S,tgt[1]*S),p),'no path' if e is None else 'path from (%.1f,%.1f)'%(e[0]*S,e[1]*S))
        if e is None: continue
        Q=[e]
        while Q[-1]!=tgt: Q.append(prv[Q[-1]])
        Q=Q[::3]+([tgt] if Q[::3][-1]!=tgt else []); o.append('\t'.join(['path_later' if state else 'path',str(i+1)]+['%.3f'%v for k in Q for v in(k[0]*S,k[1]*S,G[k])]))
for p in(1,2): o+=open('%s/side_%d.txt'%(WK,p),encoding='utf8').read().strip().split('\n')
open(H+'/../data/safety_net.txt','w',newline='\n').write('\n'.join(o)+'\n'); print('written',len(o),'rows')
