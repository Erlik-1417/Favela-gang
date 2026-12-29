# Revision 6 proposal: retaining wall, stair and railing in front of the home, joined wall beside the market, roadworks props on the lot side.
# Reads the geometry dump of A-SCENE1-MOCKUP-04 (outside the repository, read-only). Nothing here is built.
# Usage: blender -b --factory-startup --python-exit-code 1 --python plan_r6.py -- <out_dir> <part>
# parts: check_child_age3 check_child_later check_adult_age3 check_adult_later street views map render_<view>
import bpy,numpy as np,csv,json,math,collections,sys,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Quaternion
OUT,MODE=sys.argv[-2:]; HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
L=json.load(open(HERE+'/../../A-SCENE1-MOCKUP-04/data/mockup_layout.json',encoding='utf8')); D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-04/work/mockup/'
LATER=MODE.endswith('_later')
# ---- proposal, Blender metres
WALL_Y=12.6; TX=(20.2,37.2); TERR=2.40                    # retaining wall line, terrace from S1_A1 to the east end, terrace height
STAIR=dict(x=(24.5,26.4),y=(12.4,14.8),risers=9)          # from the terrace down to the street, in front of the door
RAIL_H=1.0; RAILS=[[(20.2,WALL_Y),(24.4,WALL_Y),(24.4,14.8)],[(26.5,14.8),(26.5,WALL_Y),(37.2,WALL_Y),(37.2,17.7),(36.8,17.7)]]
WALL_END=[(37.2,38.0,2.25),(38.0,38.7,1.75)]              # stepped east end that holds the bank beside the old market: x0, x1, top z
CADDE=dict(first=[(24.5,13.8),(26.4,13.8)],turn=[(21.5,12.5),(21.5,10.4),(29.4,10.4),(29.4,12.5)])
TRENCH0=[(30.78,13.2),(31.78,13.2),(31.84,14.8),(30.84,14.8)]   # the trench now stops 0.5 m before the wall
FENCE_HOME2=[(30.1,14.9),(30.1,WALL_Y)]; HEAPS=[(29.3,13.7,.65,.65,.55),(31.6,29.85,.62,.5,.5)]; LOT_PIPES=[((32.2,29.27),(33.4,29.27),.15),((32.2,29.57),(33.4,29.57),.15),((32.2,29.42),(33.4,29.42),.41)]
YARD=[(28.15,39.42),(31.42,39.45)]                        # replaces the old yard wall: joins the corner of CL08_D04 to S1_F1
GONE=('CL08_Quintal_D03_D04_Wall','S1_TerraceCurb','S1_Fence_home_2','S1_EarthHeap_2','S1_PipeInTrench','S1_Figure180_1')
AREA=(16.0,39.4,8.0,14.8)                                 # ground rebuilt here
# ---- geometry
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); R=list(csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE))
def objects(later,gone=GONE):
    for r in R:
        p,n=r[0],int(r[4]); act=r[1]=='1'
        if '/S1_Age3/' in p: act=not later
        if '/S1_Later/' in p: act=later
        if act and n and 'Player/' not in p and 'StageB3_Foliage' not in p and not any(('/'+g) in '/'+p for g in gone): yield p.split('/')[-1],int(r[3]),n,bool(r[5]),r[6]
def bvh(l): V=np.concatenate([t for t,_ in l]); N=[n for t,n in l for _ in range(len(t))]; return BVHTree.FromPolygons(V.reshape(-1,3).tolist(),np.arange(len(V)*3).reshape(-1,3).tolist()),N
E,_=bvh([(T[o:o+n],k) for k,o,n,c,m in objects(True,()) if k.startswith('TERRAIN')])   # today's ground with the trench filled
def eg(x,y): h=E.ray_cast((x,y,3.4),(0,0,-1),9); return h[0][2] if h[0] else 1.
def inside(p,q): return all((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])>=0 for a,b in zip(q,q[1:]+q[:1]))
def ground(x,y,later=LATER):
    if STAIR['x'][0]-.1<x<STAIR['x'][1]+.1 and WALL_Y<=y<14.75: return .9
    if TX[0]<=x<=TX[1] and y>=WALL_Y: return 1.25 if not later and inside((x,y),TRENCH0) else min(TERR,eg(x,14.75))
    if x<TX[0] and y>=WALL_Y: return .9   # under S1_A1
    e=eg(x,y)
    if y>=WALL_Y or y<10: return e
    w=min(1,x-16) if x<=TX[1] else max(0,(39.4-x)/2.2); return e+(min(e,.65+.115*(y-10))-e)*w
def box(q,z0,z1):
    n=len(q); t=[]
    for i in range(n): a,b=q[i],q[(i+1)%n]; t+=[[(*a,z0),(*b,z0),(*b,z1)],[(*a,z0),(*b,z1),(*a,z1)]]
    for i in range(1,n-1): t.append([(*q[0],z1),(*q[i],z1),(*q[i+1],z1)])
    return np.array(t,'f4')
def bar(a,b,w): d=math.dist(a,b); u=(-(b[1]-a[1])/d*w/2,(b[0]-a[0])/d*w/2); return [(a[0]+u[0],a[1]+u[1]),(a[0]-u[0],a[1]-u[1]),(b[0]-u[0],b[1]-u[1]),(b[0]+u[0],b[1]+u[1])]
rect=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def field(later):
    x0,x1,y0,y1=AREA; s=.1; xs=np.arange(x0,x1+.01,s); ys=np.arange(y0,y1+.01,s); ys[-1]+=.004; Z=[[ground(x+1e-4,y+1e-4,later) for x in xs] for y in ys]; g=[];pit=[]
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            a,b,c,d=[(xs[i+u],ys[j+v],Z[j+v][i+u]) for u,v in((0,0),(1,0),(1,1),(0,1))]; (pit if not later and inside((a[0]+.05,a[1]+.05),TRENCH0) else g).extend(((a,b,c),(a,c,d)))
    return np.array(g,'f4'),np.array(pit if pit else [[(0,0,-50)]*3],'f4')
def clip(t,q):   # part of the triangles outside the convex polygon q (counter-clockwise)
    out=[]
    for tri in t:
        P=[tuple(map(float,p)) for p in tri]
        for a,b in zip(q,q[1:]+q[:1]):
            sd=lambda p:(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]); IN=[];EX=[]
            for c,e in zip(P,P[1:]+P[:1]):
                u,v=sd(c),sd(e); (IN if u>=0 else EX).append(c)
                if (u>=0)!=(v>=0): f=u/(u-v); m=tuple(c[k]+(e[k]-c[k])*f for k in range(3)); IN.append(m); EX.append(m)
            out+=[(EX[0],EX[k],EX[k+1]) for k in range(1,len(EX)-1)]; P=IN
            if len(P)<3: break
    return np.array(out,'f4').reshape(-1,3,3)
def cut(t,k):
    if not k.startswith(('TERRAIN','S1_TerraceStrip')) and k!='S1_Trench': return t
    x0,x1,y0,y1=AREA; lo,hi=t.min(1),t.max(1); q=(lo[:,0]<x1)&(hi[:,0]>x0)&(lo[:,1]<y1)&(hi[:,1]>y0); full=(lo[:,0]>=x0)&(hi[:,0]<=x1)&(lo[:,1]>=y0)&(hi[:,1]<=y1)
    return np.concatenate([t[~q],clip(t[q&~full],rect(x0,y0,x1,y1))])
def pipe(a,b,r):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); q=[u*math.cos(i*math.pi/6)*r+v*math.sin(i*math.pi/6)*r for i in range(12)]
    return np.array([t for i in range(12) for t in(((a+q[i])[:],(b+q[i])[:],(b+q[(i+1)%12])[:]),((a+q[i])[:],(b+q[(i+1)%12])[:],(a+q[(i+1)%12])[:]))],'f4')
def heap(cx,cy,rx,ry,h,z):
    rng=np.random.default_rng(4); n,mz=28,6; P=[[(cx+math.cos(2*math.pi*i/n)*rx*(1-j/mz)*(1+.10*rng.random()),cy+math.sin(2*math.pi*i/n)*ry*(1-j/mz)*(1+.10*rng.random()),z-.05+h*(1-(1-j/mz)**1.5)) for i in range(n)] for j in range(mz+1)]
    return np.array([t for j in range(mz) for i in range(n) for t in((P[j][i],P[j][(i+1)%n],P[j+1][(i+1)%n]),(P[j][i],P[j+1][(i+1)%n],P[j+1][i]))],'f4')
def walls():
    n=STAIR['risers']; y0,y1=STAIR['y']; x0,x1=STAIR['x']; lo=ground((x0+x1)/2,y0-.02); rise=(TERR-lo)/n; tr=(y1-y0)/(n-1); o=[]
    o+=[(box(rect(TX[0],WALL_Y-.1,x0-.1,WALL_Y+.1),0,TERR),'S1_RetainingWall'),(box(rect(x1+.1,WALL_Y-.1,TX[1],WALL_Y+.1),0,TERR),'S1_RetainingWall')]
    o+=[(box(rect(a,WALL_Y,b,14.8),0,TERR),'S1_RetainingWall') for a,b in((x0-.2,x0),(x1,x1+.2))]+[(box(rect(a,WALL_Y-.1,b,WALL_Y+.1),0,z),'S1_RetainingWall') for a,b,z in WALL_END]+[(box(rect(TX[1]-.1,WALL_Y,TX[1]+.1,17.8),0,TERR+.03),'S1_RetainingWall'),(box(rect(36.8,17.6,TX[1],17.8),0,TERR+.03),'S1_RetainingWall')]
    o+=[(box(rect(x0,y0+tr*i,x1,y1),0,lo+rise*(i+1)),'S1_STAIR_home') for i in range(n-1)]; return o,rise,tr
W,RISE,TREAD=walls()
top=lambda x,y:min(TERR,eg(x,14.75)) if y<14.8 else TERR
railbox=[(box(bar(a,b,.06),1.6,max(top(*a),top(*b))+RAIL_H),'S1_Railing') for l in RAILS for a,b in zip(l,l[1:])]
def extra(later):   # solid parts with collision
    o=W+railbox+[(box(bar(*YARD,.12),2.5,5.45),'S1_YardWall')]
    if not later:
        o+=[(heap(*h,TERR if h[1]<20 else 3.2),'S1_EarthHeap') for h in HEAPS]+[(pipe((*a,3.2+z),(*b,3.2+z),.15),'S1_LotPipes') for a,b,z in LOT_PIPES]+[(box(bar(*FENCE_HOME2,.06),1.6,TERR+1.1),'S1_Fence_home_2')]
    return o
def scene(later,col): f,p=field(later); return [(cut(T[o:o+n],k),k) for k,o,n,c,m in objects(later) if (c or not col) and not(col and k.startswith('S1_Figure'))]+[(f,'ground'),(p,'trench')]+extra(later)
def turns(): return [('cadde',CADDE['turn'])]+[(k,[tuple(p) for p in L['father_call'][k]['turn_line']]) for k in('ust','dogu')]
if MODE.startswith('check'):
    B,N=bvh([x for x in scene(LATER,True) if len(x[0])]); ad='adult' in MODE; r,st,hs=(.285,.36,(.70,1.05,1.49)) if ad else (.165,.24,(.45,.60,.77)); S=.05
    o_=lambda u,v,w:(v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0]); segs=[(n,(a[0]+.007,a[1]+.007),(b[0]+.007,b[1]+.007)) for n,l in turns() for a,b in zip(l,l[1:])]
    s=L['spawn']['position']; k0=(round(s[0]/S),round(s[1]/S)); seen={k0:s[2]}; Q=collections.deque([k0]); out=0; hit=collections.Counter(); drops=[]; stop=collections.Counter()
    while Q:
        k=Q.popleft(); g=seen[k]; x,y=k[0]*S,k[1]*S
        if not(3<x<56 and 6<y<62): out+=1; continue
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            m=(k[0]+a,k[1]+b); u,v=m[0]*S,m[1]*S
            if m in seen: continue
            w=next((n for n,p,q in segs if o_(p,q,(x,y))*o_(p,q,(u,v))<0 and o_((x,y),(u,v),p)*o_((x,y),(u,v),q)<0),None)
            if w: hit[w]+=1; continue
            h=B.ray_cast((u,v,g+st+.03),(0,0,-1),5)
            if h[2] is None or h[0][2]-g>st: continue
            z=h[0][2]; c=next((q for t in hs for q in[B.find_nearest((u,v,z+t),r)] if q[0] is not None),None)
            if c:
                if y<17 and 20<x<38: stop[N[c[2]]]+=1
                continue
            if g-z>.6: drops.append((round(x,1),round(y,1),round(g-z,2)))
            seen[m]=z; Q.append(m)
    z=lambda p:min((math.dist((k[0]*S,k[1]*S),p) for k in seen))
    print(MODE,'reach %.0f m2, cells at the map edge %d, stopped at call lines %s, drops > 0.6 m: %d %s'%(len(seen)*S*S,out,dict(hit),len(drops),drops[:3]))
    print('  street reached at (25.4,11.2): %.2f m away | terrace west (21.5,13.8): %.2f | terrace east (35,14): %.2f | lot (37,31.5): %.2f | in the trench: %d cells'%(z((25.4,11.2)),z((21.5,13.8)),z((35,14)),z((37,31.5)),sum(1 for q in seen if inside((q[0]*S,q[1]*S),TRENCH0) and seen[q]<1.6)))
    print('  reach points missed',[p for p in L['reach_points'] if z(p)>.2],'| what stops the player at the home front:',dict(stop.most_common(9)))
if MODE=='street':
    print('stair: %d risers of %.3f m, treads %.3f m, width %.1f m'%(STAIR['risers'],RISE,TREAD,STAIR['x'][1]-STAIR['x'][0]))
    print('street height along the road, before -> after');
    for y in(9,10,11,12,12.4): print('  y %4.1f'%y,' '.join('%d: %.2f>%.2f'%(x,eg(x,y),ground(x,y)) for x in range(16,45,3)))
    B,N=bvh([x for x in scene(False,False) if len(x[0])]);
    for x in range(20,39,3): h=B.ray_cast((x,11,ground(x,11)+1),(0,-1,0),12); u=B.ray_cast((x,11,ground(x,11)+1),(0,1,0),12); print('  street width at x %d: %.2f m'%(x,(h[3] or 99)+(u[3] or 99)),h[2] is not None and N[h[2]],u[2] is not None and N[u[2]])
    p=L['width_stations'][7]; print('  width between market and new wall at x 29.3: %.2f m (plan 5: %.2f)'%(sum(B.ray_cast((29.3,37.68,4.3),(0,d,0),9)[3] or 99 for d in(1,-1)),p['wall_to_wall_m']))
    for q in YARD: h=[B.find_nearest((q[0],q[1],z)) for z in(3.6,4.5,5.2)]; print('  yard wall end',q,[N[i[2]] for i in h])
    B2,N2=bvh([(t,n) for t,n in scene(False,False) if len(t) and n!='S1_YardWall']); print('  gap from the wall ends to a house:',[(round(h[3],2),N2[h[2]]) for q in YARD for z in(3.7,4.6) for h in[B2.find_nearest((q[0],q[1],z))]])
if MODE=='views':
    B,N=bvh([(t,n) for t,n in scene(False,False) if len(t) and n!='S1_Railing'])
    c=collections.Counter(); bad=[]
    for i in range(21):
        a=math.radians(271+i*.5); h=B.ray_cast((25.45,16.2,3.43),(math.cos(a),math.sin(a),-.02),60); n=N[h[2]] if h[2] is not None else 'sky'; c[n]+=1
        if n!='sky' and not n.startswith('BKD'): bad.append((271+i*.5,n,round(h[3],1)))
    print('downhill glimpse from the door:',dict(c),bad)
    for v in L['hill_view_checks']:
        p=[q for q in L['view_moments'] if q['n']==v['moment']][0]['position']; b=[]
        for a in range(v['azimuth_from'],v['azimuth_to']+1):
            t=math.radians(a); h=B.ray_cast((p[0],p[1],p[2]+1),Vector((math.cos(t),math.sin(t),math.tan(math.radians(14.5)))).normalized(),60)
            if h[2] is not None and not N[h[2]].startswith('BKD'): b.append((a,N[h[2]]))
        print('hillside moment',v['moment'],'blocked:',b or 'none')
if MODE=='map':
    B,N=bvh([(t,n) for t,n in scene(False,False) if len(t)]); px=20; x0,x1,y0,y1=3,54,8,60; w,h=(x1-x0)*px,(y1-y0)*px; im=np.ones((h,w,4),'f4'); im[:,:,:3]=(.80,.79,.77)
    for j in range(0,h,2):
        for i in range(0,w,2):
            q=B.ray_cast((x0+(i+1)/px,y0+(j+1)/px,60),(0,0,-1),70)
            if q[2] is None: continue
            n=N[q[2]]
            if n.startswith(('TERRAIN','STAIR','S1_STAIR','PROP','CABLE','UTIL','S5C_Edge','WALL','S1_Lot','S1_Spot','S1_Fig','BKD','S1_Closure','ground','trench','S1_Rail','S1_Ret','S1_Earth','S1_Fence','S1_Tren','S1_Pipe','S1_Plank','S1_Terr','S1_Upper','S1_Yard')): continue
            im[j:j+2,i:i+2,:3]=(.45,.62,.80) if n.startswith('S1_mkt') else (.68,.66,.64)
    I=bpy.data.images.new('i',w,h,alpha=True); I.pixels=im.ravel(); I.filepath_raw=OUT+'/map6.png'; I.file_format='PNG'; I.save()
if MODE.startswith('render'):
    COL={'Brick':(.42,.13,.06),'Coral':(.55,.2,.1),'Ochre':(.58,.33,.1),'OffWhite':(.6,.48,.32),'Turquoise':(.2,.3,.26),'Hill_Earth':(.3,.19,.12),'Hill_Green':(.12,.16,.06),'Skirt':(.3,.2,.13),'FarRidge':(.5,.45,.38),'MidGrey':(.3,.27,.25),'New_Light':(.6,.52,.44),'Stair':(.75,.7,.65),'Ground':(.16,.145,.14),'PaleBlue':(.35,.5,.62),'Orange':(.8,.25,.05),'Cyan':(.02,.45,.5),'DarkMetal':(.06,.06,.07),'Brown':(.27,.09,.05),'BareEarth':(.36,.17,.085),'Bars':(.02,.02,.025),'Opening':(.012,.012,.016),'Pit':(.16,.075,.04),'Fence_O':(.95,.22,.02),'Wood':(.5,.32,.15),'Pipe':(.75,.3,.12),'Earth_Brown':(.33,.16,.08),'Concrete':(.45,.42,.39)}
    key=lambda m:next((k for k in('BareEarth','DarkMetal','New_Light','PaleBlue','Earth_Brown','Pipe','Fence_O')+tuple(COL) if k in m),'MidGrey'); by=collections.defaultdict(list)
    for n,o,c,k,m in objects(False):
        for z in m.split(';'):
            if ':' not in z: continue
            a,b=z.split(':',1); a=int(a); t=cut(T[o:o+a],n).copy(); t[:,:,2]+=.004*('Pavement_Worn' in n); by[key(b)].append(t); o+=a   # lifted 4 mm: coplanar grounds render black
    A=lambda k,t:by[k].append(np.asarray(t,'f4').reshape(-1,3,3)); f,p=field(False); A('Ground',f); A('Pit',p)
    for t,n in extra(False):
        if n in('S1_Railing','S1_Fence_home_2'): continue
        A({'S1_RetainingWall':'New_Light','S1_STAIR_home':'Stair','S1_YardWall':'New_Light','S1_EarthHeap':'Earth_Brown','S1_LotPipes':'Pipe'}[n],t)
    A('Pipe',pipe((31.35,13.3,1.42),(31.5,17.6,1.42),.15))
    for l in RAILS:
        for a,b in zip(l,l[1:]):
            d=math.dist(a,b); n=max(1,round(d/.12)); P=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
            for i,q in enumerate(P): z=top(*q); e=.025 if i%10==0 or i==n else .009; A('Bars',box(rect(q[0]-e,q[1]-e,q[0]+e,q[1]+e),z,z+RAIL_H))
            for u,v in zip(P,P[1:]):
                for h in(.08,RAIL_H-.03): z=(top(*u)+top(*v))/2; A('Bars',box(bar(u,v,.045),z+h-.02,z+h+.02))
    a,b=FENCE_HOME2; n=2
    for i in range(n+1): y=a[1]+(b[1]-a[1])*i/n; A('Wood',box(rect(30.065,y-.035,30.135,y+.035),TERR,TERR+1.18))
    for i in range(9): A('Fence_O',box(rect(30.095,b[1],30.105,a[1]),TERR+.16+i*.1,TERR+.19+i*.1))
    for i in range(25): y=b[1]+(a[1]-b[1])*i/24; A('Fence_O',box(rect(30.095,y-.012,30.105,y+.012),TERR+.16,TERR+.99))
    sc=bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for k,l in by.items():
        t=np.concatenate(l); me=bpy.data.meshes.new(k); me.vertices.add(len(t)*3); me.vertices.foreach_set('co',t.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',np.arange(len(t)*3)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(len(t))*3); me.polygons.foreach_set('loop_total',np.full(len(t),3)); me.update()
        m=bpy.data.materials.new(k); m.use_nodes=True; s=m.node_tree.nodes['Principled BSDF']; s.inputs['Base Color'].default_value=(*COL[k],1); s.inputs['Roughness'].default_value=1; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(k,me))
    q=Quaternion((.51108074,.10863355,-.834008,.17727387)); f=q@Vector((0,0,1)); f=Vector((-f.x,-f.z,f.y)); l=bpy.data.lights.new('s','SUN'); l.energy=5; l.color=(1,.8,.6); l.angle=.01; so=bpy.data.objects.new('s',l); so.rotation_mode='QUATERNION'; so.rotation_quaternion=f.to_track_quat('-Z','Y'); sc.collection.objects.link(so)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.42,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.7
    sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1100; sc.render.resolution_y=540; sc.render.threads_mode='FIXED'; sc.render.threads=4
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.angle=math.radians(60); c.clip_start=.05
    e,t=dict(street=((17.6,9.0,2.7),(27.5,13.6,1.9)),door=((25.6,18.0-.9,4.3),(25.4,11.5,1.6)),lot=((34.6,32.6,4.7),(31.6,29.2,3.4)),yard=((34.2,36.6,4.6),(29.6,38.9,4.0)))[MODE.split('_')[1]]
    co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.render.filepath=OUT+'/r6_%s.png'%MODE.split('_')[1]; bpy.ops.render.render(write_still=True)
