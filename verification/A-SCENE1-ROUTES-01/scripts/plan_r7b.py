# Revision 7b proposal: narrower than plan_r7.py. Two-way road 5.5 m, home sidewalk 1.2 m, sidewalk across 0.6 to 1.0 m and uneven, nearer turn lines for the father's call.
# Reads the geometry dump of A-SCENE1-MOCKUP-05 (outside the repository, read-only). Nothing here is built.
# Usage: blender -b --factory-startup --python-exit-code 1 --python plan_r7b.py -- <out_dir> <part>
# parts: check_child_age3 check_child_later check_adult_age3 check_adult_later street views map render_<view>
import bpy,numpy as np,csv,json,math,collections,sys,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Quaternion
OUT,MODE=sys.argv[-2:]; HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
L=json.load(open(HERE+'/../../A-SCENE1-MOCKUP-05/data/mockup_layout.json',encoding='utf8')); D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-05/work/mockup/'; LATER=MODE.endswith('_later')
# ---- proposal, Blender metres
NORTH=12.45; KERB_N=11.25; KERB_S=5.75; SOUTH=4.7        # wall line, north kerb, south kerb, back edge of the sidewalk across (under the houses): sidewalk 1.2, road 5.5, sidewalk 0.6 to 1.0
KERB_H=.15; CROSSFALL=.03; WALK_FALL=.02; YARD_END=-4.0   # kerb height, slope of road and sidewalk toward the south, where the new ground meets the old
# houses across: name prefix -> how far they move south (fronts end up between y 4.75 and 5.15, not in one line)
MOVE={'NEW_S1':1.9,'NEW_S2':2.8,'NEW_S3':2.8,'NEW_S4':1.75,'S5C_A04':1.5,'S5A_B03':1.1,'S5A_Gap':1.1,'S5A_B04':1.15,'S5B_F01':2.6}
EDGE={'S5C_Edge_A04':'S5C_A04','S5C_Edge_B03':'S5A_B03','S5C_Edge_B04':'S5A_B04','S5C_Edge_F01':'S5B_F01'}; POLES=((14.9,26.0,47.5,57.5),(2.91,2.33,1.45,2.99))  # poles on the south side: x, move south; each ends up at y 5.55, cables follow
MOTO=(30.2,5.35)   # rear of the street side; parked on the sidewalk across
CALL=dict(cadde=dict(first=[(24.5,13.4),(26.4,13.4)],turn=[(23.4,12.95),(23.4,11.4),(27.2,11.4),(27.2,12.95)],back=.7),ust=None,dogu=dict(first=[(47.4,38.6),(47.4,42.4)],turn=[(49.0,38.55),(49.0,42.45)],back=.8))
REACH_OFF=[[50.6,40.5],[50.9,37.4],[25.4,11.2],[23.0,11.2],[28.8,11.2]]; REACH_NEW=[[25.4,11.6],[23.8,11.8],[26.8,11.8],[48.5,40.5]]
# ---- geometry
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); R=list(csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE))
def objects(later):
    for r in R:
        p,n=r[0],int(r[4]); a=r[1]=='1'
        if '/S1_Age3/' in p: a=not later
        if '/S1_Later/' in p: a=later
        if a and n and 'Player/' not in p and 'Foliage' not in p: yield p.split('/')[-1],int(r[3]),n,bool(r[5]),r[6]
def bvh(l): l=[x for x in l if len(x[0])]; V=np.concatenate([t for t,_ in l]); N=[n for t,n in l for _ in range(len(t))]; return BVHTree.FromPolygons(V.reshape(-1,3).tolist(),np.arange(len(V)*3).reshape(-1,3).tolist()),N
E,_=bvh([(T[o:o+n],k) for k,o,n,c,m in objects(True) if k.startswith('TERRAIN')])
G_,_=bvh([(T[o:o+n],k) for k,o,n,c,m in objects(True) if k.startswith('BKD')])
def eg(x,y):   # height of the ground today; south of y 0 the neighborhood terrain ends and the backdrop ground begins
    for t in(E,G_):
        h=t.ray_cast((min(max(x,.05),59.9),y,3.3),(0,0,-1),12)
        if h[0]: return h[0][2]
    return 0.
_n={}
def nz(x):   # height of the street along the north walls today, smoothed over 2 m
    k=round(x,1)
    if k not in _n: _n[k]=float(np.mean([eg(k+d,12.35) for d in(-1,-.5,0,.5,1)]))
    return _n[k]
def ground(x,y):
    t=nz(x)-.03
    if y>=KERB_N: return t+.03*(y-KERB_N)/(NORTH-KERB_N)
    if y>=KERB_S: return t-KERB_H-CROSSFALL*(KERB_N-y)
    s=t-CROSSFALL*(KERB_N-KERB_S)
    if y>=SOUTH: return s-WALK_FALL*(KERB_S-y)
    f=s-WALK_FALL*(KERB_S-SOUTH); return eg(x,y)+(f-eg(x,SOUTH))*max(0,(y-YARD_END)/(SOUTH-YARD_END))
def shift(k):
    b=next((v for p,v in EDGE.items() if k.startswith(p)),None) or next((p for p in MOVE if k.startswith(p)),None)
    return b
_dz={}
FRONT={'NEW_S1':(22,7.0),'NEW_S2':(16,7.6),'NEW_S3':(32,7.65),'NEW_S4':(39.5,6.9),'S5C_A04':(45.3,6.6),'S5A_B03':(10,6.1),'S5A_Gap':(12.7,6.1),'S5A_B04':(4,6.0),'S5B_F01':(54,7.6)}
def lift(b):
    if b not in _dz: x,y=FRONT[b]; _dz[b]=ground(x,y-MOVE[b])-eg(x,y)
    return _dz[b]
def moved(t,k):
    b=shift(k)
    if b: return t+np.array([0,-MOVE[b],lift(b)],'f4')
    if k.startswith(('CABLE_Pole','CABLE_S','UTIL_District')):
        t=t.copy(); m=t.mean(1)[:,1]<9.5; t[m]+=np.stack([0*t[m][:,:,0],-np.interp(t[m][:,:,0],*POLES),0*t[m][:,:,0]+.2],-1).astype('f4')
    return t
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
YS=(YARD_END,12.35)
def cut(t,k):
    if k.startswith('TERRAIN_S1_Street'): return t[:0]
    if not k.startswith('TERRAIN'): return moved(t,k)
    lo,hi=t.min(1),t.max(1); q=(lo[:,1]<YS[1])&(hi[:,1]>YS[0]); full=(lo[:,1]>=YS[0])&(hi[:,1]<=YS[1]); return np.concatenate([t[~q],clip(t[q&~full],[(-5,YS[0]),(65,YS[0]),(65,YS[1]),(-5,YS[1])])])
def street():   # road, sidewalk slabs and kerbs as {surface: triangles}; slabs differ a little in tone and height, as patched over the years
    rng=np.random.default_rng(7); o=collections.defaultdict(list)
    def quad(k,x0,x1,y0,y1,h): a,b,c,d=[(x,y,h(x,y)) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; o[k]+=[(a,b,c),(a,c,d)]
    xs=np.arange(0,60.01,.5)
    for i in range(len(xs)-1):
        for ya,yb,n in((YARD_END,SOUTH,8),(KERB_S,KERB_N,6)):
            e=1e-4; ys=np.linspace(ya,yb,n+1)
            for y0,y1 in zip(ys,ys[1:]): quad('yard' if ya<0 else 'road',xs[i],xs[i+1],y0,y1,lambda x,y:ground(x,min(max(y,ya+e),yb-e)))
    for y,s in((KERB_N,1),(KERB_S,-1)):   # kerb stones about 1 m long; some sunken, some broken off
        x=0.
        while x<60:
            w=min(60-x,float(rng.uniform(.8,1.2))); u=rng.random(); d=.012 if u<.7 else -float(rng.uniform(.02,.05)) if u<.92 else -.09; x1=x+w; e=y+s*.13
            hi=lambda a,d=d:ground(a,y+s*1e-4)+d; lo=lambda a:ground(a,y-s*1e-4)-.05; o['kerb']+=[((x,y,lo(x)),(x1,y,lo(x1)),(x1,y,hi(x1))),((x,y,lo(x)),(x1,y,hi(x1)),(x,y,hi(x)))]; quad('kerb',x+.006,x1-.006,min(y,e),max(y,e),lambda a,b:hi(a)); x=x1
    for ya,yb,side in((SOUTH,KERB_S-.13,0),(KERB_N+.13,None,1)):   # slabs of uneven size, tilt and tone; some cracked across, some gone down to earth
        x=0.
        while x<60:
            w=min(60-x,float(rng.uniform(.7,1.7))); yb_=yb if yb else (13. if x>=16 and x+w<=39.4 else YS[1])
            if yb is None and x<16<x+w: w=16-x; yb_=YS[1]
            if yb is None and x<39.4<x+w: w=39.4-x; yb_=13.
            m=ya+(min(yb_,12.4)-ya)*float(rng.uniform(.4,.7)); rows=[(ya,yb_)] if rng.random()<.35 else [(ya,m),(m,yb_)]
            for y0,y1 in rows:
                G=lambda u,v:ground(u,min(max(v,ya+1e-4),KERB_S-1e-4) if side==0 else v); quad('joint',x,x+w,y0,y1,lambda u,v:G(u,v)-.02); u=rng.random(); g=.01
                if u<.10: quad('dirt',x+g,x+w-g,y0+g,y1-g,lambda u,v:G(u,v)-.012); continue
                k='slab%d'%rng.integers(0,4); X0,X1,Y0,Y1=x+g,x+w-g,y0+g,y1-g; P=[(a,b,G(a,b)+float(rng.uniform(-.008,.014))) for a,b in((X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1))]
                if u<.38:   # cracked: a corner piece, sometimes missing
                    f,h=rng.uniform(.3,.7,2); A,Bq,C,Dq=P; mix=lambda p,q,t:tuple(p[i]+(q[i]-p[i])*t for i in range(3)); m1,m2=mix(A,Bq,f-.02),mix(A,Dq,h-.02); n1,n2=mix(A,Bq,f),mix(A,Dq,h)
                    o[k]+=[(n1,Bq,C),(n1,C,n2),(n2,C,Dq)]
                    if u<.28: o['slab%d'%rng.integers(0,4)]+=[tuple((q[0],q[1],q[2]-.008) for q in(A,m1,m2))]
                    else: o['dirt']+=[tuple((q[0],q[1],q[2]-.016) for q in(A,m1,m2))]
                else: o[k]+=[(P[0],P[1],P[2]),(P[0],P[2],P[3])]
            x+=w
    def box(k,x0,x1,y0,y1,z0,z1):
        c=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; o[k]+=[(c[a],c[b],c[d]) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)) for a,b,d in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]
    mx,my=MOTO; g=ground(mx,my)
    for wx in(mx,mx+1.22):
        for i in range(16):
            a,b=(2*math.pi*j/16 for j in(i,i+1)); f=lambda t,y,r:(wx+r*math.cos(t),y,g+.29+r*math.sin(t))
            for y in(my-.05,my+.05): o['moto_tyre']+=[(f(a,y,.29),f(b,y,.29),f(b,y,.17)),(f(a,y,.29),f(b,y,.17),f(a,y,.17))]
            o['moto_tyre']+=[(f(a,my-.05,.29),f(b,my-.05,.29),f(b,my+.05,.29)),(f(a,my-.05,.29),f(b,my+.05,.29),f(a,my+.05,.29))]
    box('moto_tyre',mx+.4,mx+.85,my-.12,my+.12,g+.22,g+.5); box('moto_red',mx+.35,mx+.8,my-.11,my+.11,g+.6,g+.86); box('moto_tyre',mx+.8,mx+1.5,my-.11,my+.11,g+.7,g+.8); box('moto_tyre',mx+.1,mx+.2,my-.03,my+.03,g+.3,g+.98); box('moto_tyre',mx+.14,mx+.2,my-.33,my+.33,g+.96,g+1.0); box('moto_red',mx+1.2,mx+1.62,my-.07,my+.07,g+.6,g+.68)
    return {k:np.array(v,'f4') for k,v in o.items()}
def scene(later,col): return [(cut(T[o:o+n],k),k) for k,o,n,c,m in objects(later) if (c or not col) and not(col and k.startswith('S1_Figure'))]+[(t,'ST_'+k) for k,t in street().items() ]
def lines(k): return CALL[k] or dict(first=[tuple(p) for p in L['father_call'][k]['first_line']],turn=[tuple(p) for p in L['father_call'][k]['turn_line']],back=1.5)
if MODE.startswith('check'):
    B,N=bvh(scene(LATER,True)); ad='adult' in MODE; r,st,hs=(.285,.36,(.70,1.05,1.49)) if ad else (.165,.24,(.45,.60,.77)); S=.05
    o_=lambda u,v,w:(v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0]); segs=[(k,(a[0]+.007,a[1]+.007),(b[0]+.007,b[1]+.007)) for k in CALL for a,b in zip(lines(k)['turn'],lines(k)['turn'][1:])]
    s=L['spawn']['position']; k0=(round(s[0]/S),round(s[1]/S)); seen={k0:s[2]}; Q=collections.deque([k0]); out=0; hit=collections.Counter()
    while Q:
        k=Q.popleft(); g=seen[k]; x,y=k[0]*S,k[1]*S
        if not(3<x<56 and 2<y<62): out+=1; continue
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            m=(k[0]+a,k[1]+b); u,v=m[0]*S,m[1]*S
            if m in seen: continue
            w=next((n for n,p,q in segs if o_(p,q,(x,y))*o_(p,q,(u,v))<0 and o_((x,y),(u,v),p)*o_((x,y),(u,v),q)<0),None)
            if w: hit[w]+=1; continue
            h=B.ray_cast((u,v,g+st+.03),(0,0,-1),5)
            if h[2] is None or h[0][2]-g>st: continue
            z=h[0][2]
            if any(B.find_nearest((u,v,z+t),r)[0] is not None for t in hs): continue
            seen[m]=z; Q.append(m)
    z=lambda p:min(math.dist((k[0]*S,k[1]*S),p) for k in seen); pts=[p for p in L['reach_points'] if p not in REACH_OFF]+REACH_NEW+(L['reach_points_later'] if LATER else [])
    print(MODE,'reach %.0f m2, cells at the map edge %d, stopped at call lines %s, reach points missed %s'%(len(seen)*S*S,out,dict(hit),[p for p in pts if z(p)>.2]))
    st_=[k for k in seen if k[1]*S<12.3 and 20<k[0]*S<32]; print('  furthest onto the street: y %.2f (kerb %.2f), x %.2f to %.2f | furthest east of the lot: x %.2f'%(min(k[1] for k in st_)*S,KERB_N,min(k[0] for k in st_)*S,max(k[0] for k in st_)*S,max(k[0]*S for k in seen if 34<k[1]*S<43)))
    for c in('cadde','dogu'):
        F=lines(c); w=F['back']; mid=((F['first'][0][0]+F['first'][1][0])/2,(F['first'][0][1]+F['first'][1][1])/2); tot=bad=0; worst=9; short=set()
        for (a,b) in list(seen):
            x,y=a*S,b*S
            for p,q in zip(F['turn'],F['turn'][1:]):
                d=math.dist(p,q); u=((q[0]-p[0])/d,(q[1]-p[1])/d); f=(x-p[0])*u[0]+(y-p[1])*u[1]; o=(x-p[0])*u[1]-(y-p[1])*u[0]
                if not(.2<f<d-.2) or abs(o)>.07: continue
                sg=1 if (mid[0]-p[0])*u[1]-(mid[1]-p[1])*u[0]>0 else -1; tot+=1; free=0; at=(round(x,1),round(y,1))
                for m in range(1,int(round(w/S))+1):
                    if (round((x+u[1]*sg*m*S)/S),round((y-u[0]*sg*m*S)/S)) not in seen: break
                    free=m*S
                bad+=free<w-.051; worst=min(worst,free); short|={at} if free<w-.051 else set()
        print('  walk back %s: %d spots, needed %.1f m, shortest free %.2f m, too short at %d'%(c,tot,w,worst,bad),sorted(short)[:12])
if MODE=='street':
    print('houses across: move south / lift',{k:(MOVE[k],round(lift(k),2)) for k in MOVE}); B,N=bvh(scene(False,False))
    print('x: height at north wall, road north, road south, south wall | wall to wall at 1.3 m')
    for x in range(1,60,3):
        q=[]
        for d in(-1,1): h=B.ray_cast((x+.03,8,ground(x,8)+1.3),(0,d,0),30); q.append((round(8+d*h[3],2),N[h[2]][:24]) if h[2] is not None else (None,''))
        print('  %2d: %.2f %.2f %.2f %.2f |'%(x,ground(x,12.3),ground(x,10.9),ground(x,5),ground(x,3.5)),*q)
    lo=[]; 
    for k,o,n,c,m in objects(False):
        if shift(k) and k.endswith(('Structure','Walls')): t=moved(T[o:o+n],k).reshape(-1,3); lo.append((k,round(float(t[:,2].min()),2),round(float(t[:,1].min()),2),round(min(ground(x,max(YARD_END,t[:,1].min())) for x in(t[:,0].min(),t[:,0].max())),2)))
    print('parts of the moved houses past the south kerb, below 2.2 m:')
    for k,o,n,c,m in objects(False):
        if shift(k):
            t=moved(T[o:o+n],k); ct=t.mean(1); q=(t[:,:,1].max(1)>KERB_S+.02)&(ct[:,2]<ground(30,6)+2.2)
            if q.any(): print('   ',k,'x %.1f..%.1f reaches y %.2f, z from %.2f'%(t[q][:,:,0].min(),t[q][:,:,0].max(),t[q][:,:,1].max(),t[q][:,:,2].min()))
    print('poles 1.5 m above the ground (x, y south, y north):'); P=[]
    for k,o,n,c,m in objects(False):
        if k.startswith(('UTIL_District','CABLE_Pole')):
            t=moved(T[o:o+n],k); q=(t[:,:,2].min(1)<2.0)&(t[:,:,2].max(1)>2.4)&(t[:,:,1].max(1)<14); P+=[p for p in t[q].reshape(-1,3)]
    P=np.array(P); X=sorted(set(np.round(P[:,0]).tolist()))
    for x in X: q=abs(P[:,0]-x)<.8; hh=B.find_nearest((float(P[q,0].mean()),float(P[q,1].mean()),1.9),1.0); print('   %.1f %.2f %.2f'%(P[q,0].mean(),P[q,1].min(),P[q,1].max()))
    print('moved houses: lowest point / rear y / ground there'); [print('   ',*q) for q in lo]
    BK,_=bvh([(T[o:o+n],k) for k,o,n,c,m in objects(False) if k.startswith('BKD_Favela')]); print('nearest backdrop house to the moved houses: %.1f m'%min(BK.find_nearest((x,-3.8,1))[3] for x in range(0,58,2)))
if MODE=='views':
    B,N=bvh(scene(False,False)); c=collections.Counter(); 
    for i in range(41):
        a=math.radians(266+i*.5); h=B.ray_cast((25.45,16.2,3.43),(math.cos(a),math.sin(a),-.0175),400); c[('sky' if h[2] is None else N[h[2]][:18],)]+=1
    print('from the door, azimuth 266 to 286:',dict(c))
    for v in L['hill_view_checks']:
        p=[q for q in L['view_moments'] if q['n']==v['moment']][0]['position']; b=[]
        for a in range(v['azimuth_from'],v['azimuth_to']+1):
            t=math.radians(a); h=B.ray_cast((p[0],p[1],p[2]+1),Vector((math.cos(t),math.sin(t),math.tan(math.radians(14.5)))).normalized(),60)
            if h[2] is not None and not N[h[2]].startswith('BKD'): b.append((a,N[h[2]]))
        print('hillside moment',v['moment'],'blocked:',b or 'none')
if MODE=='map':
    B,N=bvh(scene(False,False)); px=20; x0,x1,y0,y1=3,57,-4,60; w,h=(x1-x0)*px,(y1-y0)*px; im=np.ones((h,w,4),'f4'); im[:,:,:3]=(.80,.79,.77)
    for j in range(0,h,2):
        for i in range(0,w,2):
            q=B.ray_cast((x0+(i+1)/px,y0+(j+1)/px,60),(0,0,-1),80)
            if q[2] is None: continue
            n=N[q[2]]
            if n.startswith('ST_'): c=(.42,.43,.45) if n=='ST_road' else (.80,.79,.77) if n=='ST_yard' else (.90,.86,.76)
            elif n.startswith(('TERRAIN','STAIR','S1_STAIR','S1_Home','PROP','CABLE','UTIL','S5C_Edge','WALL','S1_Lot','S1_Spot','S1_Fig','BKD','S1_Closure','S1_Edge','S1_East','S1_Pillar','S1_Tank','S1_Water','S1_Wash','S1_Stack','S1_Brick','S1_Patch','S1_Earth','S1_Fence','S1_Tren','S1_Pipe','S1_Plank','S1_Terr','S1_Upper','S1_Yard','S1_Tape','S1_Sign','S1_Lane')): continue
            else: c=(.45,.62,.80) if n.startswith('S1_mkt') else (.68,.66,.64) if not shift(n) else (.72,.60,.52)
            im[j:j+2,i:i+2,:3]=c
    I=bpy.data.images.new('i',w,h,alpha=True); I.pixels=im.ravel(); I.filepath_raw=OUT+'/map7.png'; I.file_format='PNG'; I.save()
if MODE.startswith('render'):
    COL={'Render_Ochre':(.5,.33,.17),'Brick':(.4,.14,.07),'Cement_Grey':(.38,.35,.31),'Stone_Dark':(.2,.17,.15),'Iron_Rust':(.2,.08,.04),'Zinc':(.33,.36,.37),'Tank_Blue':(.05,.2,.5),'Cloth_white':(.8,.8,.76),'Cloth_red':(.6,.04,.03),'Cloth_blue':(.08,.22,.5),'Cloth_yellow':(.9,.6,.05),'Tape_Yellow':(.95,.62,.03),'Sign_Orange':(.95,.27,.015),'Black':(.01,.01,.01),'Coral':(.55,.2,.1),'Ochre':(.58,.33,.1),'OffWhite':(.6,.48,.32),'Turquoise':(.2,.3,.26),'Hill_Earth':(.3,.19,.12),'Hill_Green':(.12,.16,.06),'Skirt':(.3,.2,.13),'FarRidge':(.5,.45,.38),'MidGrey':(.36,.32,.29),'New_Light':(.6,.52,.44),'Stair':(.6,.56,.5),'Ground':(.2,.18,.165),'PaleBlue':(.35,.5,.62),'Orange':(.8,.25,.05),'Cyan':(.02,.45,.5),'DarkMetal':(.06,.06,.07),'Brown':(.27,.09,.05),'BareEarth':(.36,.17,.085),'Bars':(.02,.02,.025),'Opening':(.012,.012,.016),'Wood':(.5,.32,.15),'Pipe':(.75,.3,.12),'Earth_Brown':(.33,.16,.08),'Concrete':(.45,.42,.39),
     'ST_road':(.105,.1,.1),'ST_yard':(.24,.2,.17),'ST_kerb':(.42,.39,.35),'ST_joint':(.12,.1,.08),'ST_slab0':(.40,.37,.33),'ST_slab1':(.34,.31,.28),'ST_slab2':(.45,.40,.34),'ST_slab3':(.29,.27,.25),'ST_dirt':(.27,.17,.1),'ST_moto_tyre':(.02,.02,.022),'ST_moto_red':(.45,.03,.02),'Mark':(.95,.6,.02)}
    key=lambda m:next((k for k in('BareEarth','DarkMetal','New_Light','PaleBlue','Earth_Brown')+tuple(COL) if k in m),'MidGrey'); by=collections.defaultdict(list)
    for n,o,c,k,m in objects(False):
        for z in m.split(';'):
            if ':' not in z: continue
            a,b=z.split(':',1); a=int(a)
            if b!='-': t=cut(T[o:o+a],n).copy(); t[:,:,2]+=.004*('Pavement_Worn' in n)+.008*('Stage1_Concrete' in n)-.006*('Stage1_Dirt' in n); by[key(b)].append(t)
            o+=a
    for k,t in street().items(): by['ST_'+k].append(t)
    v=MODE.split('_')[1]; sc=bpy.context.scene
    if v=='east':
        for i in range(12): y=38.75+i*.31; by['Mark'].append(np.array([((48.97,y,3.45),(49.03,y,3.45),(49.03,y+.18,3.45)),((48.97,y,3.45),(49.03,y+.18,3.45),(48.97,y+.18,3.45))],'f4'))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for k,l in by.items():
        t=np.concatenate(l)
        if not len(t): continue
        me=bpy.data.meshes.new(k); me.vertices.add(len(t)*3); me.vertices.foreach_set('co',t.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',np.arange(len(t)*3)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(len(t))*3); me.polygons.foreach_set('loop_total',np.full(len(t),3)); me.update()
        m=bpy.data.materials.new(k); m.use_nodes=True; s=m.node_tree.nodes['Principled BSDF']; s.inputs['Base Color'].default_value=(*COL[k],1); s.inputs['Roughness'].default_value=1; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(k,me))
    q=Quaternion((.51108074,.10863355,-.834008,.17727387)); f=q@Vector((0,0,1)); f=Vector((-f.x,-f.z,f.y)); l=bpy.data.lights.new('s','SUN'); l.energy=5; l.color=(1,.8,.6); l.angle=.01; so=bpy.data.objects.new('s',l); so.rotation_mode='QUATERNION'; so.rotation_quaternion=f.to_track_quat('-Z','Y'); sc.collection.objects.link(so)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.42,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.7
    sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1100; sc.render.resolution_y=540; sc.render.threads_mode='FIXED'; sc.render.threads=4
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.angle=math.radians(60); c.clip_start=.05
    e,t=dict(owner=((25.2,11.0,1.95),(36,9.9,1.45)),west=((13.5,8.4,2.6),(28,8.6,1.5)),door=((25.45,16.2,3.5),(26.2,7.0,1.7)),east=((44.6,40.3,4.6),(50.5,40.6,3.7)))[v]
    co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.render.filepath=OUT+'/r7_%s.png'%v; bpy.ops.render.render(write_still=True)
