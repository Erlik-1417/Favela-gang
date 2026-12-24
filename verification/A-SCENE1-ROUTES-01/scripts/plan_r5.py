# Revision 5 proposal: roadworks instead of gate k, a later short cut, and three places where the father calls the child back.
# Reads the geometry dump of A-SCENE1-MOCKUP-03 (outside the repository, read-only). Usage: blender -b --factory-startup --python-exit-code 1 --python plan_r5.py -- <out_dir> check|map|render
import bpy,numpy as np,csv,json,math,collections,sys,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Quaternion
OUT,MODE=sys.argv[-2:]; HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
L=json.load(open(HERE+'/../../A-SCENE1-MOCKUP-03/data/mockup_layout.json',encoding='utf8'))
D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-03/work/mockup/'
# ---- proposal, Blender metres
TRENCH=[[(30.75,12.2),(31.75,12.2),(31.95,18.0),(30.95,18.0)],[(31.25,18.0),(32.15,18.0),(32.15,23.4),(31.25,23.4)],[(30.6,23.4),(31.6,23.4),(31.5,28.2),(30.6,28.2)]]
FENCE=[[(29.9,17.6),(30.1,14.9),(30.1,12.2)],[(30.85,29.16),(32.0,28.8)]]      # orange mesh and planks, home side and lot side
CURB=[[(20.2,14.9),(24.4,14.9)],[(26.8,14.9),(30.1,14.9)]]                       # opening of 2.4 m in front of the door
FATHER={'cadde':[(20.2,12.8),(30.1,12.8)],'ust':[(22.25,56.0),(26.85,56.0)],'dogu':[(51.5,34.5),(51.5,43.2)]}  # the child turns round here
ZONES={'cadde':[(20.2,12.8),(30.1,12.8),(30.1,14.8),(20.2,14.8)],'ust':[(22.75,53.0),(26.1,53.0),(26.85,56.0),(22.25,56.0)],'dogu':[(48.2,38.6),(50.3,38.6),(50.3,35.3),(51.5,36.1),(51.5,42.4),(48.2,42.4)]}
GONE=('S1_Closure_k','S1_Closure_c','S1_Closure_f','S1_N1','S1_Joint_mkt_N1','S1_Joint_N1','S1_TerraceCurb')
PLAYER=next(r[0].split('/')[0] for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE) if 'Abdomen' in r[0] and 'S1_' not in r[0])
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); O=[]
for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    if r[1]=='1' and int(r[4]) and not r[0].split('/')[-1].startswith(GONE) and 'Abdomen' not in r[0] and not r[0].startswith(PLAYER): O.append((r[0].split('/')[-1],int(r[3]),int(r[4]),'Collider' in r[5],r[6]))
MARKET_SHIFT=-.3   # the market moves 0.3 m west, same size, so that a grown player fits through the end of the short cut
for n,o,c,k,m in O:
    if n.startswith('S1_mkt'): T[o:o+c,:,0]+=MARKET_SHIFT
def box(q,z0,z1):
    n=len(q); t=[]
    for i in range(n): a,b=q[i],q[(i+1)%n]; t+=[[(*a,z0),(*b,z0),(*b,z1)],[(*a,z0),(*b,z1),(*a,z1)]]
    for i in range(1,n-1): t.append([(*q[0],z1),(*q[i],z1),(*q[i+1],z1)])
    return np.array(t,'f4')
def bar(a,b,w):
    d=math.dist(a,b); u=(-(b[1]-a[1])/d*w/2,(b[0]-a[0])/d*w/2); return [(a[0]+u[0],a[1]+u[1]),(b[0]+u[0],b[1]+u[1]),(b[0]-u[0],b[1]-u[1]),(a[0]-u[0],a[1]-u[1])]
def tree(extra=(),drop=(),col=True):
    V=[];N=[]
    for n,o,c,k,m in O:
        if (k or not col) and not n.startswith(('S1_Figure',)+tuple(drop)): V.append(T[o:o+c]); N+=[n]*c
    for t,n in extra: V.append(t); N+=[n]*len(t)
    V=np.concatenate(V); return BVHTree.FromPolygons(V.reshape(-1,3).tolist(),np.arange(len(V)*3).reshape(-1,3).tolist()),N
def flood(F,start,r,step,S=.1,hs=(.45,.77)):   # hs: heights of the body test; for the adult they lie above the next step
    k0=(round(start[0]/S),round(start[1]/S)); seen={k0:start[2]}; par={}; Q=collections.deque([k0]); edge=0
    while Q:
        k=Q.popleft(); g=seen[k]; x,y=k[0]*S,k[1]*S
        if not(3<x<54 and 6<y<59.5): edge+=1; continue
        for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            m=(k[0]+a,k[1]+b)
            if m in seen: continue
            u,v=m[0]*S,m[1]*S; h=F.ray_cast((u,v,g+.6),(0,0,-1),3)
            if h[2] is None or h[0][2]-g>step or g-h[0][2]>.6: continue
            if any((lambda q:q[3] is not None and q[3]<r)(F.find_nearest((u,v,h[0][2]+t),.6)) for t in hs): continue
            seen[m]=h[0][2]; par[m]=k; Q.append(m)
    return seen,par,edge
def length(seen,par,goal,S=.1):
    k=min(seen,key=lambda q:math.hypot(q[0]*S-goal[0],q[1]*S-goal[1])); miss=math.hypot(k[0]*S-goal[0],k[1]*S-goal[1]); p=[k]
    while p[-1] in par: p.append(par[p[-1]])
    q=[(a*S,b*S) for a,b in p[::8]]+[(p[-1][0]*S,p[-1][1]*S)]; return miss,sum(math.dist(a,b) for a,b in zip(q,q[1:])),q
fences=[(box(bar(a,b,.08),0,6),'fence') for f in FENCE for a,b in zip(f,f[1:])]; PATCH=[(22.0,14.5),(37.0,14.5),(37.0,15.65),(22.0,15.65)]; curbs=[(box(bar(a,b,.2),1.4,2.71),'curb') for a,b in CURB]+[(box(PATCH,1.4,2.425),'ground where the old curb stood')]
call=[(box(bar(a,b,.1),0,9),'father') for a,b in FATHER.values()]
s=L['spawn']['position']
if MODE in('check','map'):
    age3,_,e3=flood(tree(fences+curbs+call)[0],s,.17,.2)
if MODE=='check':
    print('age 3, roadworks fenced, father calls at three lines: reachable %.0f m2, cells at the map edge %d'%(len(age3)*.01,e3))
    for z,q in ZONES.items():
        c=(sum(p[0] for p in q)/len(q),sum(p[1] for p in q)/len(q)); print('  zone',z,'reached:',any(math.hypot(k[0]*.1-c[0],k[1]*.1-c[1])<.4 for k in age3))
    for z in FATHER:
        a,b=FATHER[z]; w=[(box(bar(p,q,.1),0,9),'x') for n,(p,q) in FATHER.items() if n!=z]; sn,_,e=flood(tree(fences+curbs+w)[0],s,.17,.2); print('  without the call at',z,': reachable %.0f m2'%(len(sn)*.01),'map edge',e)
    done=[(box([(30.0,26.2+.58*i),(32.0,26.2+.58*i),(32.0,29.1),(30.0,29.1)],1,2.42+.156*(i+1)),'steps') for i in range(5)]
    for lab,r,st,hs in(('child',.17,.2,(.45,.77)),('adult',.3,.3,(.7,1.1,1.5))):
        F=tree(curbs+call+done+[(box(bar((30,25.05),(30,26.4),.1),0,6),'later wall'),(box(bar((30,28.55),(30,29.2),.1),0,6),'later wall'),(box(bar((32.3,23.2),(32.0,24.7),.1),0,6),'later wall')])[0]
        sn,pr,e=flood(F,s,r,st,hs=hs); m,l,_=length(sn,pr,(33.2,31.0)); print('later age, lane finished,',lab,': door to lot %.1f m, ends %.1f m from the goal'%(l,m),'map edge',e)
    B=tree()[0]
    for y in(18.5,20.5,22.5,24,26.8,28): print('  lane width at y',y,'%.2f m'%sum(min(B.ray_cast((31.6,y,2.42+h),(d,0,0),9)[3] or 9 for h in(.5,.9,1.4)) for d in(1,-1)))
    q=min((math.dist((30.85,29.16),(x,y)),x,y) for x in np.arange(31.8,32.3,.02) for y in np.arange(27.5,29.1,.02) if B.ray_cast((x,y,6.0),(0,0,-1),2.2)[2] is not None); print('narrowest point of the short cut, market corner to house corner: %.2f m at (%.2f, %.2f)'%q)
if MODE=='map':
    H,HN=tree(col=False); px=20; x0,x1,y0,y1=3,54,8,60; w,h=(x1-x0)*px,(y1-y0)*px; im=np.ones((h,w,4),'f4'); im[:,:,:3]=(.80,.79,.77)
    for j in range(0,h,2):
        for i in range(0,w,2):
            q=H.ray_cast((x0+(i+1)/px,y0+(j+1)/px,60),(0,0,-1),70)
            if q[2] is None: continue
            n=HN[q[2]]
            if n.startswith(('TERRAIN','STAIR','S1_STAIR','PROP','CABLE','UTIL','S5C_Edge','WALL','S1_Lot','S1_Spot','S1_Disc','BKD','S1_Closure')): continue
            im[j:j+2,i:i+2,:3]=(.45,.62,.80) if n.startswith('S1_mkt') else (.60,.58,.56) if n.startswith('S1_') else (.68,.66,.64)
    for (i,j),z in age3.items():
        a,b=int((i*.1-x0-.05)*px),int((j*.1-y0-.05)*px)
        if a<0 or b<0: continue
        m=im[b:b+2,a:a+2,:3]
        if m.size and abs(m[0,0]-np.array((.80,.79,.77))).sum()<.05: c3=im[b:b+3,a:a+3,:3]; c3[abs(c3-np.array((.80,.79,.77))).sum(2)<.05]=(.72,.86,.66)
    I=bpy.data.images.new('i',w,h,alpha=True); I.pixels=im.ravel(); I.filepath_raw=OUT+'/map5.png'; I.file_format='PNG'; I.save()

if MODE=='render':
    COL={'Brick':(.42,.13,.06),'Coral':(.55,.2,.1),'Ochre':(.58,.33,.1),'OffWhite':(.6,.48,.32),'Turquoise':(.2,.3,.26),'Hill_Earth':(.3,.19,.12),'Hill_Green':(.12,.16,.06),'Skirt':(.3,.2,.13),'FarRidge':(.5,.45,.38),'MidGrey':(.3,.27,.25),'New_Light':(.6,.52,.44),'Stair':(.75,.7,.65),'Ground':(.13,.12,.12),'PaleBlue':(.35,.5,.62),'Orange':(.8,.25,.05),'Cyan':(.02,.45,.5),'DarkMetal':(.06,.06,.07),'Brown':(.27,.09,.05),'BareEarth':(.36,.17,.085),'Bars':(.01,.01,.01),'Opening':(.012,.012,.016),'Dirt':(.33,.16,.08),'Pit':(.16,.075,.04),'Mesh':(.95,.22,.02),'Wood':(.5,.32,.15),'Pipe':(.75,.3,.12),'Curb':(.6,.52,.44)}
    key=lambda m:next((k for k in ('BareEarth','DarkMetal','New_Light','PaleBlue')+tuple(COL) if k in m),'MidGrey')
    by=collections.defaultdict(list)
    def clip(t,q):   # part of the triangles outside the convex polygon q (counter-clockwise)
        out=[]
        for tri in t:
            P=[tuple(map(float,p)) for p in tri]
            for i in range(len(q)):
                a,b=q[i],q[(i+1)%len(q)]; sd=lambda p:(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]); IN=[];EX=[]
                for j in range(len(P)):
                    c,e=P[j],P[(j+1)%len(P)]; u,v=sd(c),sd(e); (IN if u>=0 else EX).append(c)
                    if (u>=0)!=(v>=0): f=u/(u-v); m=tuple(c[k]+(e[k]-c[k])*f for k in range(3)); IN.append(m); EX.append(m)
                out+=[(EX[0],EX[k],EX[k+1]) for k in range(1,len(EX)-1)]; P=IN
                if len(P)<3: break
        return np.array(out,'f4').reshape(-1,3,3)
    for n,o,c,k,m in O:
        for z in m.split(';'):
            if ':' not in z: continue
            cc,mm=z.split(':',1); cc=int(cc); t=T[o:o+cc]; o+=cc
            if n.startswith('TERRAIN'):
                for q in TRENCH:
                    lo,hi=np.min(q,0),np.max(q,0); hit=(t[:,:,0].min(1)<hi[0])&(t[:,:,0].max(1)>lo[0])&(t[:,:,1].min(1)<hi[1])&(t[:,:,1].max(1)>lo[1]); t=np.concatenate([t[~hit],clip(t[hit],q)])
            by[key(mm)].append(t)
    A=lambda k,t:by[k].append(np.asarray(t,'f4').reshape(-1,3,3)); rng=np.random.default_rng(4)
    A('Ground',np.concatenate([clip(box(PATCH,1.4,2.425),TRENCH[0])])); G=tree(curbs[-1:])[0]; gz=lambda x,y:G.ray_cast((x,y,3.9),(0,0,-1),6)[0][2]
    for q in TRENCH:
        A('Pit',[[(*q[0],1.25),(*q[1],1.25),(*q[2],1.25)],[(*q[0],1.25),(*q[2],1.25),(*q[3],1.25)]])
        for i in (1,3): a,b=q[i],q[(i+1)%4]; ya,yb=[gz(p[0]+(.25 if i==1 else -.25),p[1]) for p in(a,b)]; A('Pit',[[(*a,1.25),(*b,1.25),(*b,yb)],[(*a,1.25),(*b,yb),(*a,ya)]])
    def pipe(a,b,r,k):
        a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); R=[u*math.cos(i*math.pi/6)*r+v*math.sin(i*math.pi/6)*r for i in range(12)]
        A(k,[t for i in range(12) for t in(((a+R[i])[:],(b+R[i])[:],(b+R[(i+1)%12])[:]),((a+R[i])[:],(b+R[(i+1)%12])[:],(a+R[(i+1)%12])[:]))])
    def heap(cx,cy,rx,ry,h):
        n,mz=28,6; P=[[(cx+math.cos(2*math.pi*i/n)*rx*(1-j/mz)*(1+.10*rng.random()),cy+math.sin(2*math.pi*i/n)*ry*(1-j/mz)*(1+.10*rng.random())) for i in range(n)] for j in range(mz+1)]; Z=[[gz(cx,cy)-.12+h*(1-(1-j/mz)**1.5)*(1+.10*rng.random()) for i in range(n)] for j in range(mz+1)]
        A('Dirt',[t for j in range(mz) for i in range(n) for t in(((*P[j][i],Z[j][i]),(*P[j][(i+1)%n],Z[j][(i+1)%n]),(*P[j+1][(i+1)%n],Z[j+1][(i+1)%n])),((*P[j][i],Z[j][i]),(*P[j+1][(i+1)%n],Z[j+1][(i+1)%n]),(*P[j+1][i],Z[j+1][i])))])
    heap(33.3,15.9,1.25,.95,.85); heap(29.4,13.3,.7,.8,.55)
    for i in range(3): pipe((33.0+i*.34,16.95,gz(33.5,16.95)+.16),(36.0+i*.2,17.25-i*.02,gz(36,17)+.16),.15,'Pipe')
    pipe((31.4,12.6,1.45),(31.5,17.6,1.45),.15,'Pipe'); pipe((31.7,18.4,1.45),(31.7,23.2,1.45),.15,'Pipe')
    for f in FENCE:
        for a,b in zip(f,f[1:]):
            n=max(1,round(math.dist(a,b)/1.35)); Pn=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
            for p in Pn[(a!=f[0]):]: z=gz(*p); A('Wood',box(bar((p[0]-.035,p[1]),(p[0]+.035,p[1]),.07),z-.2,z+1.18))
            for p,q in zip(Pn,Pn[1:]):
                zp,zq=gz(*p),gz(*q)
                def strip(u0,v0,u1,v1,k):
                    w=lambda u,v:(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u,zp+(zq-zp)*u+v-.05*math.sin(math.pi*u)*(v>.5)); A(k,[[w(u0,v0),w(u1,v0),w(u1,v1)],[w(u0,v0),w(u1,v1),w(u0,v1)]])
                for i in range(9):  strip(0,.16+i*.1,1,.19+i*.1,'Mesh') if False else [strip(j/6,.16+i*.1,(j+1)/6,.195+i*.1,'Mesh') for j in range(6)]
                for i in range(1,13): strip(i/13,.16,i/13+.022,.995,'Mesh')
    for x,y in((30.95,16.1),(31.1,16.42)): A('Wood',box(R:=[(x-.7,y),(x+1.1,y+.12),(x+1.08,y+.36),(x-.72,y+.24)],2.44,2.48))
    for a,b in CURB: A('Curb',box(bar(a,b,.2),1.4,2.71))
    for i in range(5): A('Stair',box([(30.0,26.2+.58*i),(32.0,26.2+.58*i),(32.0,29.1),(30.0,29.1)],2.2,2.42+.156*(i+1) if i<3 else 2.42+.156*3))
    sc=bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for k,l in by.items():
        t=np.concatenate(l); me=bpy.data.meshes.new(k); me.vertices.add(len(t)*3); me.vertices.foreach_set('co',t.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',np.arange(len(t)*3)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(len(t))*3); me.polygons.foreach_set('loop_total',np.full(len(t),3)); me.update()
        m=bpy.data.materials.new(k); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*COL[k],1); b.inputs['Roughness'].default_value=1; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(k,me))
    q=Quaternion((.51108074,.10863355,-.834008,.17727387)); f=q@Vector((0,0,1)); f=Vector((-f.x,-f.z,f.y)); l=bpy.data.lights.new('s','SUN'); l.energy=5.5; l.color=(1,.78,.55); l.angle=.01; so=bpy.data.objects.new('s',l); so.rotation_mode='QUATERNION'; so.rotation_quaternion=f.to_track_quat('-Z','Y'); sc.collection.objects.link(so)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.22,.36,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.1
    sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1200; sc.render.resolution_y=560
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.angle=math.radians(60); c.clip_start=.05
    for n,e,az,p in(('door',(27.5,16.0,4.95),4,-21),('lot',(33.1,31.3,4.75),240,-17)):
        co.location=e; d=Vector((math.cos(math.radians(az))*math.cos(math.radians(p)),math.sin(math.radians(az))*math.cos(math.radians(p)),math.sin(math.radians(p)))); co.rotation_mode='QUATERNION'; co.rotation_quaternion=d.to_track_quat('-Z','Y'); sc.render.filepath=OUT+'/r5_%s.png'%n; bpy.ops.render.render(write_still=True)
