# Option A, revision 6, approved by the Owner on 2026-12-24: flat main street, a terrace edge built in pieces with a stair, tape and an orange roadworks sign on the lot side, a joined wall beside the market.
# Reads the geometry dump of A-SCENE1-MOCKUP-04 (outside the repository, read-only). Nothing here is built.
# Usage: blender -b --factory-startup --python-exit-code 1 --python plan_r6d.py -- <out_dir> <part>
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
# pieces of the terrace edge: start, end, wall colour, what stands on it, its height. They were built at different times, so nothing lines up exactly.
PIECES=[((20.2,13.1),(22.3,12.95),'r6Plaster','brick',.85),((22.3,12.95),(22.3,12.65),'r6Block','brick',.85),((22.3,12.65),(24.4,12.6),'r6Block','bars',1.0),((24.4,12.6),(24.4,14.8),'r6Block','brick',.8),
 ((26.5,14.8),(26.5,12.75),'r6Cement','pipe',.95),((26.5,12.75),(29.2,12.85),'r6Cement','cobogo',.9),((29.2,12.85),(29.2,12.5),'r6Stone','pipe',1.0),((29.2,12.5),(32.9,12.45),'r6Stone','pipe',1.0),
 ((32.9,12.45),(32.9,13.15),'r6Block','sheet',1.05),((32.9,13.15),(34.7,12.95),'r6Block','sheet',1.05),((34.7,12.95),(37.2,12.6),'r6Block','bars',.95),((37.2,12.6),(37.2,17.7),'r6Plaster','bars',.95),((37.2,17.7),(36.8,17.7),'r6Plaster','bars',.95)]
PILLARS=[(22.3,12.8,1.35),(26.5,12.75,1.15),(29.2,12.68,1.5),(32.9,12.8,1.3)]          # unfinished columns with rebar: x, y, height above the terrace
TANK=(36.2,13.55); BRICKS=[(22.75,13.15,23.45,13.55,.42),(22.76,13.17,23.15,13.54,.62)]; LINE=[(26.85,13.35),(29.0,13.45)]   # water tank, stacked bricks, washing line
PATCH=[([(20.4,14.6),(23.1,14.3),(23.4,15.9),(20.6,15.7)],'r6Cement'),([(24.3,14.85),(27.0,14.82),(26.7,16.0),(24.0,15.8)],'r6Plaster'),([(27.2,14.2),(28.6,13.95),(28.9,15.3),(27.4,15.5)],'r6Stone'),([(33.4,14.0),(35.6,13.8),(35.3,15.4),(33.1,15.2)],'r6Cement')]
_x=[p[0] for a,b,*_ in PIECES[:11] for p in(a,b)]; _y=[p[1] for a,b,*_ in PIECES[:11] for p in(a,b)]
def wy(x):   # front line of the terrace at x
    for a,b,*_ in PIECES[:11]:
        if a[0]<=x<b[0]: return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
    return 12.6
STEP_H=[0,.009,-.006,.007,-.008,.004,.008,-.006,0]; STEP_Y=[0,.015,-.01,.02,-.015,.01,-.02,.01]; SKEW=[.05,-.03,.04,-.05,.02,.05,-.02,0]   # small irregularities of the hand-made stair
WALL_END=[(37.2,38.0,2.25),(38.0,38.7,1.75)]              # stepped east end that holds the bank beside the old market: x0, x1, top z
CADDE=dict(first=[(24.5,13.8),(26.4,13.8)],turn=[(22.5,12.7),(22.5,10.4),(29.4,10.4),(29.4,12.6)])
TRENCH0=[(30.78,13.2),(31.78,13.2),(31.84,14.8),(30.84,14.8)]   # the trench now stops 0.5 m before the wall
FENCE_HOME2=[(30.1,14.9),(30.1,12.5)]; HEAPS=[(29.35,14.1,.62,.62,.5)]; TAPE=[(30.87,29.14),(31.98,28.8)]; SIGN=dict(at=(31.56,29.42),diagonal=.92,base=.35)   # diamond sign: centre on the ground, diagonal, height of its lowest corner
YARD=[(28.15,39.42),(31.42,39.45)]                        # replaces the old yard wall: joins the corner of CL08_D04 to S1_F1
GONE=('CL08_Quintal_D03_D04_Wall','S1_TerraceCurb','S1_Fence_home_2','S1_EarthHeap_2','S1_PipeInTrench','S1_Figure180_1','S1_TerraceStrip','S1_Fence_lot')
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
    if TX[0]<=x<=TX[1] and y>=wy(x): return 1.25 if not later and inside((x,y),TRENCH0) else min(TERR,eg(x,14.75))
    if x<TX[0] and y>=WALL_Y: return .9   # under S1_A1
    e=eg(x,y)
    if x>TX[1] and y>=WALL_Y or y<10: return e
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
    n=STAIR['risers']; y0,y1=STAIR['y']; x0,x1=STAIR['x']; lo=ground((x0+x1)/2,y0-.02); rise=(TERR-lo)/n; tr=(y1-y0)/(n-1)
    o=[(box(bar(a,b,.24 if a[1]<14.7 and b[1]<14.7 else .2),0,TERR+.004*(i%3)),'S1_Wall_'+m) for i,(a,b,m,_,_) in enumerate(PIECES)]+[(box(rect(a,WALL_Y-.1,b,WALL_Y+.1),0,z),'S1_Wall_r6Stone') for a,b,z in WALL_END]
    ry=[y0+tr*i+STEP_Y[i] for i in range(n-1)]+[y1]; rz=[lo+rise*(i+1)+STEP_H[i+1] for i in range(n-1)]
    o+=[(box([(x0,ry[i]+SKEW[i]),(x1,ry[i]-SKEW[i]),(x1,y1),(x0,y1)],0,rz[i]),'S1_STAIR_home') for i in range(n-1)]
    d=[b-a for a,b in zip([lo]+rz,rz+[TERR])]; t=[b-a for a,b in zip(ry,ry[1:])]; return o,d,t
W,RISE,TREAD=walls()
def cyl(x,y,r,z0,z1): return box([(x+r*math.cos(i*math.pi/8),y+r*math.sin(i*math.pi/8)) for i in range(16)],z0,z1)
railbox=[(box(bar(a,b,.12 if k in('brick','cobogo') else .06),1.6,TERR+h),'S1_Railing') for a,b,m,k,h in PIECES]
def props(): return [(box(rect(x-.12,y-.12,x+.12,y+.12),TERR,TERR+h),'S1_Pillar') for x,y,h in PILLARS]+[(box(rect(TANK[0]-.5,TANK[1]-.5,TANK[0]+.5,TANK[1]+.5),TERR,TERR+.5),'S1_TankBase'),(cyl(*TANK,.52,TERR+.5,TERR+1.3),'S1_Tank')]+[(box(rect(a,b,c,e),TERR,TERR+z),'S1_Bricks') for a,b,c,e,z in BRICKS]+[(cyl(*p,.03,TERR,TERR+1.9),'S1_LinePost') for p in LINE]
def extra(later):   # solid parts with collision
    o=W+railbox+props()+[(box(bar(*YARD,.12),2.5,5.45),'S1_YardWall')]
    if not later: o+=[(heap(*h,TERR),'S1_EarthHeap') for h in HEAPS]+[(box(bar(*TAPE,.06),3.0,4.3),'S1_Tape'),(box(bar((SIGN['at'][0]-.43,SIGN['at'][1]+.13),(SIGN['at'][0]+.43,SIGN['at'][1]-.13),.3),3.0,4.4),'S1_Sign'),(box(bar(*FENCE_HOME2,.06),1.6,TERR+1.1),'S1_Fence_home_2')]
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
    print('stair: %d risers of %.3f to %.3f m, treads %.3f to %.3f m, width %.1f m'%(STAIR['risers'],min(RISE),max(RISE),min(TREAD),max(TREAD),STAIR['x'][1]-STAIR['x'][0]))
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
            if n.startswith(('TERRAIN','STAIR','S1_STAIR','PROP','CABLE','UTIL','S5C_Edge','WALL','S1_Lot','S1_Spot','S1_Fig','BKD','S1_Closure','ground','trench','S1_Rail','S1_Ret','S1_Earth','S1_Fence','S1_Tren','S1_Pipe','S1_Plank','S1_Terr','S1_Upper','S1_Yard','S1_Wall','S1_Pillar','S1_Tank','S1_Brick','S1_Line','S1_Tape','S1_Sign')): continue
            im[j:j+2,i:i+2,:3]=(.45,.62,.80) if n.startswith('S1_mkt') else (.68,.66,.64)
    I=bpy.data.images.new('i',w,h,alpha=True); I.pixels=im.ravel(); I.filepath_raw=OUT+'/map6d.png'; I.file_format='PNG'; I.save()
if MODE.startswith('render'):
    COL={'r6Plaster':(.5,.36,.24),'r6Block':(.4,.15,.075),'r6Cement':(.36,.33,.3),'r6Stone':(.2,.17,.15),'r6Tank':(.05,.2,.5),'r6Rust':(.2,.08,.04),'r6Zinc':(.33,.36,.37),'r6Yellow':(.95,.62,.03),'r6Orange':(.95,.27,.015),'r6Black':(.01,.01,.01),'r6White':(.8,.8,.76),'r6Red':(.6,.04,.03),'r6Blue':(.08,.22,.5),'Brick':(.42,.13,.06),'Coral':(.55,.2,.1),'Ochre':(.58,.33,.1),'OffWhite':(.6,.48,.32),'Turquoise':(.2,.3,.26),'Hill_Earth':(.3,.19,.12),'Hill_Green':(.12,.16,.06),'Skirt':(.3,.2,.13),'FarRidge':(.5,.45,.38),'MidGrey':(.3,.27,.25),'New_Light':(.6,.52,.44),'Stair':(.75,.7,.65),'Ground':(.16,.145,.14),'PaleBlue':(.35,.5,.62),'Orange':(.8,.25,.05),'Cyan':(.02,.45,.5),'DarkMetal':(.06,.06,.07),'Brown':(.27,.09,.05),'BareEarth':(.36,.17,.085),'Bars':(.02,.02,.025),'Opening':(.012,.012,.016),'Pit':(.16,.075,.04),'Fence_O':(.95,.22,.02),'Wood':(.5,.32,.15),'Pipe':(.75,.3,.12),'Earth_Brown':(.33,.16,.08),'Concrete':(.45,.42,.39)}
    key=lambda m:next((k for k in('BareEarth','DarkMetal','New_Light','PaleBlue','Earth_Brown','Pipe','Fence_O')+tuple(COL) if k in m),'MidGrey'); by=collections.defaultdict(list)
    for n,o,c,k,m in objects(False):
        for z in m.split(';'):
            if ':' not in z: continue
            a,b=z.split(':',1); a=int(a); t=cut(T[o:o+a],n).copy(); t[:,:,2]+=.004*('Pavement_Worn' in n)+.008*('Stage1_Concrete' in n)-.006*('Stage1_Dirt' in n); by[key(b)].append(t); o+=a   # lifted 4 mm: coplanar grounds render black
    A=lambda k,t:by[k].append(np.asarray(t,'f4').reshape(-1,3,3)); f,p=field(False); A('Ground',f); A('Pit',p)
    for t,n in extra(False):
        if n in('S1_Railing','S1_Fence_home_2','S1_Tape','S1_Sign'): continue
        A(n[8:] if n.startswith('S1_Wall_') else {'S1_STAIR_home':'r6Cement','S1_YardWall':'New_Light','S1_EarthHeap':'Earth_Brown','S1_Pillar':'r6Cement','S1_TankBase':'r6Block','S1_Tank':'r6Tank','S1_Bricks':'r6Block','S1_LinePost':'r6Rust'}[n],t)
    A('Pipe',pipe((31.35,13.3,1.42),(31.5,17.6,1.42),.15)); Z=TERR
    for q,k in PATCH: A(k,box(q,Z-.05,Z+.045))
    for x,y,h in PILLARS:
        for u in(-.07,.07):
            for v in(-.07,.07): A('r6Rust',box(rect(x+u-.008,y+v-.008,x+u+.008,y+v+.008),Z+h,Z+h+.42+u))
    lerp=lambda a,b,f:(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
    for a,b,m,k,h in PIECES:
        d=math.dist(a,b)
        if k=='brick': A('r6Block',box(bar(a,b,.12),Z,Z+h))
        if k=='sheet':
            for i in range(n:=max(1,round(d/.6))): A(('r6Zinc','r6Rust')[i%2],box(bar(lerp(a,b,i/n),lerp(a,b,(i+1)/n),.03+.02*(i%2)),Z,Z+h-.07*(i%3)))
        if k=='cobogo':
            n=round(d/.22)
            for j in range(5): A('r6Plaster',box(bar(a,b,.1),Z+j*(h-.05)/4,Z+j*(h-.05)/4+.05))
            for i in range(n+1): p=lerp(a,b,i/n); A('r6Plaster',box(rect(p[0]-.02,p[1]-.05,p[0]+.02,p[1]+.05),Z,Z+h))
        if k in('bars','pipe'):
            c='Bars' if k=='bars' else 'r6Rust'; n=max(1,round(d/(.12 if k=='bars' else 1.1)))
            for i in range(n+1): p=lerp(a,b,i/n); e=.022 if k=='pipe' or i%10==0 or i==n else .008; A(c,box(rect(p[0]-e,p[1]-e,p[0]+e,p[1]+e),Z,Z+h))
            for q in((.08,h-.03) if k=='bars' else (.3,.62,h-.03)): A(c,box(bar(a,b,.04),Z+q-.02,Z+q+.02))
    a,b=LINE; A('r6White',box(bar(a,b,.012),Z+1.82,Z+1.832))
    for f,g,l,c in((.12,.3,.55,'r6White'),(.36,.5,.7,'r6Red'),(.56,.76,.5,'r6Blue'),(.8,.92,.6,'r6Yellow')): A(c,box(bar(lerp(a,b,f),lerp(a,b,g),.02),Z+1.82-l,Z+1.82))
    a,b=TAPE; G=3.2
    for f in(.03,.97): p=lerp(a,b,f); A('Wood',box(rect(p[0]-.035,p[1]-.035,p[0]+.035,p[1]+.035),G-.1,G+1.15))
    for z in(.3,.65,1.0):
        for i in range(14): A(('r6Yellow','r6Black')[i%2],box(bar(lerp(a,b,.03+.94*i/14),lerp(a,b,.03+.94*(i+1)/14),.012),G+z,G+z+.075))
    u=Vector((b[0]-a[0],b[1]-a[1],0)).normalized(); nrm=Vector((-u.y,u.x,0)); mid=Vector((*lerp(a,b,.5),0))+nrm*.05; s0,s1=mid-u*.4,mid+u*.4
    c0=Vector((*SIGN['at'],G+SIGN['base'])); ex=-u; ez=(Vector((0,0,1))-nrm*.12).normalized(); # x to the right for a viewer on the lot side, leaning back a little
    def flat(k,q,off): P=[c0+ex*x+ez*y+nrm*off for x,y in q]; A(k,[[P[0][:],P[m][:],P[m+1][:]] for m in range(1,len(q)-1)])
    def dia(m): h=SIGN['diagonal']/2; e=h-m; return [(0,h-e),(e,h),(0,h+e),(-e,h)]
    def stroke(k,l,w,off):
        for p,q in zip(l,l[1:]): flat(k,bar(p,q,w),off)
        for x,y in l: flat(k,[(x+w/2*math.cos(m*math.pi/6),y+w/2*math.sin(m*math.pi/6)) for m in range(12)],off)
    flat('r6Orange',dia(0),0); flat('r6Black',dia(.022),.004); flat('r6Orange',dia(.045),.008); g=lambda l:[(x*.98,.325+y*.98) for x,y in l]; F='r6Black'
    flat(F,g([(-.01+.036*math.cos(m*math.pi/8),.315+.036*math.sin(m*math.pi/8)) for m in range(16)]),.012)
    stroke(F,g([(-.055,.25),(-.115,.17)]),.075,.012); stroke(F,g([(-.115,.16),(-.07,.095),(-.09,.02),(-.065,.012)]),.036,.012); stroke(F,g([(-.125,.16),(-.155,.085),(-.215,.02),(-.19,.012)]),.036,.012)
    stroke(F,g([(-.04,.255),(.02,.2),(-.01,.145)]),.028,.012); stroke(F,g([(-.05,.18),(.1,.05)]),.013,.012); flat(F,g([(.055,.0),(.245,.0),(.19,.075),(.15,.1),(.12,.09)]),.012)
    for x,back,y in((-.2,0,.27),(.2,0,.27),(0,-.32,.4)):
        p=c0+ex*x+ez*y-nrm*.015; q=Vector((*(c0+ex*x*1.5+nrm*(back-.02))[:2],G)); A('r6Black',pipe(p[:],q[:],.014))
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
    e,t=dict(street=((17.6,9.0,2.7),(27.5,13.6,1.9)),door=((25.6,18.0-.9,4.3),(25.4,11.5,1.6)),lot=((32.75,31.75,4.5),(31.5,29.0,3.8)),yard=((34.2,36.6,4.6),(29.6,38.9,4.0)))[MODE.split('_')[1]]
    co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.render.filepath=OUT+'/r6d_%s.png'%MODE.split('_')[1]; bpy.ops.render.render(write_still=True)
