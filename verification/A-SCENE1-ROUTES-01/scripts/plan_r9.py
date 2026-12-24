# Revision 9 proposal: barred gates a and g with an iron door that never opens, the door of S1_E3 away from the corner, sidewalk pieces that meet without dark gaps. BEFORE=1 draws the state of mockup 07.
# Reads the geometry dump of A-SCENE1-MOCKUP-05 (outside the repository, read-only). Nothing here is built.
# Usage: blender -b --factory-startup --python-exit-code 1 --python plan_r9.py -- <out_dir> <part>
# parts: check_child_age3 check_child_later check_adult_age3 check_adult_later street views map render_<view>
import bpy,numpy as np,csv,json,math,collections,sys,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Quaternion
OUT,MODE=sys.argv[-2:]; HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
L=json.load(open(HERE+'/../../A-SCENE1-MOCKUP-05/data/mockup_layout.json',encoding='utf8')); D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-05/work/mockup/'; LATER=MODE.endswith('_later')
# ---- proposal, Blender metres
ROAD=float(os.environ.get('ROAD','3.3')); NORTH=12.45; KERB_N=11.68; KERB_S=round(KERB_N-ROAD,2)   # wall line, north kerb, south kerb
FRONT_NOW={'NEW_S1':7.0,'NEW_S2':7.6,'NEW_S3':7.68,'NEW_S4':6.9,'S5C_A04':6.4,'S5A_B03':6.12,'S5A_Gap':6.12,'S5A_B04':6.05,'S5B_F01':7.45}   # house fronts across today
DEPTH={'NEW_S1':.68,'NEW_S2':.85,'NEW_S3':.8,'NEW_S4':.62,'S5C_A04':.78,'S5A_B03':1.0,'S5A_Gap':1.0,'S5A_B04':1.0,'S5B_F01':.85}   # sidewalk depth wanted in front of each
SOUTH=KERB_S-1.25   # back edge of the sidewalk across, under the houses
KERB_H=.15; CROSSFALL=.03; WALK_FALL=.02; YARD_END=-4.0   # kerb height, slope of road and sidewalk toward the south, where the new ground meets the old
# houses across: name prefix -> how far they move south (fronts end up between y 4.75 and 5.15, not in one line)
MOVE={k:round(FRONT_NOW[k]-(KERB_S-DEPTH[k]),2) for k in FRONT_NOW}; MOVE={k:0. if 0<abs(v)<.16 else v for k,v in MOVE.items()}
EDGE={'S5C_Edge_A04':'S5C_A04','S5C_Edge_B03':'S5A_B03','S5C_Edge_B04':'S5A_B04','S5C_Edge_F01':'S5B_F01'}; POLES=((14.9,26.0,47.5,57.5),tuple(round(y-(KERB_S-.2),2) for y in(8.46,7.88,7.0,8.54)))  # poles on the south side: x, move south; each ends up 0.2 m behind the kerb, cables follow
MOTO=(30.2,KERB_S-.4)   # rear of the street side; parked on the sidewalk across
CALL=dict(cadde=dict(first=[(24.5,13.4),(26.4,13.4)],turn=[(23.4,12.95),(23.4,11.85),(27.2,11.85),(27.2,12.95)],back=.4),ust=None,dogu=dict(first=[(47.4,38.6),(47.4,42.4)],turn=[(49.0,38.55),(49.0,42.45)],back=.8))
REACH_OFF=[[50.6,40.5],[50.9,37.4],[25.4,11.2],[23.0,11.2],[28.8,11.2]]; REACH_NEW=[[25.4,12.05],[23.8,12.05],[26.8,12.05],[48.5,40.5]]
BEFORE=bool(os.environ.get('BEFORE'))
GATES=dict(a=dict(ends=[(14.3,15.4),(15.9,15.4)],ground=1.15,h=2.2,leaf=(14.42,15.32)),g=dict(ends=[(41.6,43.6),(43.2,43.6)],ground=3.55,h=2.2,leaf=(41.95,42.85)))   # leaf = x range of the iron door
E3=dict(door_y=(42.07,42.87),door_z0=5.04,window_dy=-2.23,window_dz=-.23)   # east wall x 9.2; the window that was there takes the place at the corner
# ---- geometry
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); R=list(csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE))
def objects(later):
    for r in R:
        p,n=r[0],int(r[4]); a=r[1]=='1'
        if '/S1_Age3/' in p: a=not later
        if '/S1_Later/' in p: a=later
        if a and n and 'Player/' not in p and 'Foliage' not in p: 
            k=p.split('/')[-1]
            if not BEFORE and (k.startswith('S1_Closure_g') and not r[5] or k=='S1_Closure_a' and MODE.startswith('render')): continue
            yield k,int(r[3]),n,bool(r[5]),r[6]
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
    # sidewalks: every neighbour poured a piece of concrete, at another time, height, and tone; edges crumble, patches and cracks everywhere, earth where it broke out
    C=.16
    for side,(kerb,sg) in enumerate(((KERB_S,-1),(KERB_N,1))):
        x=0.
        while x<60:
            w=float(rng.uniform(1.6,4.6)); w=60-x if 60-x<w+1 else w
            if side:
                for lim in(16.,39.4):
                    if x<lim<x+w: w=lim-x
            back=SOUTH if side==0 else (13. if 16<=x+.01<39.4 else YS[1]); depth=abs(back-kerb); nx,ny=max(2,round(w/C)),max(3,round(depth/C)); off=float(rng.uniform(-.03,.035)); tone='cement%d'%rng.integers(0,4)
            tilt=rng.uniform(-.012,.012,2); holes=[(rng.uniform(x,x+w),rng.uniform(0,.55)**1.4*depth,rng.uniform(.1,.34)) for _ in range(rng.poisson(w*.42))]
            jx,jy,jz=rng.uniform(-.06,.06,(nx+1,ny+1)),rng.uniform(-.055,.055,(nx+1,ny+1)),rng.uniform(-.005,.005,(nx+1,ny+1)); jx[[0,-1]]*=.35 if BEFORE else 0; jy[:,-1]=0; jy[:,0]=rng.uniform(0,.075,nx+1); flat=np.ones(nx+1)
            if not BEFORE: jy[[0,-1]]=0; jy[[0,-1],0]=.035; jz[[0,-1]]=0; flat[[0,-1]]=0   # neighbours share one edge: no gap and no step, only the tone changes
            G=lambda u,t:ground(u,kerb+sg*max(t,2e-4)); P={}
            for i in range(nx+1):
                for j in range(ny+1):
                    u=min(max(x+w*i/nx+float(jx[i,j]),0),60); t=max(0,depth*j/ny+float(jy[i,j])); P[i,j]=(u,kerb+sg*t,G(u,t)+float(flat[i])*(off+float(tilt[0])*(2*i/nx-1)+float(tilt[1])*(1-j/ny))+float(jz[i,j]))
            gone=lambda q:any(math.dist((sum(p[0] for p in q)/3,abs(sum(p[1] for p in q)/3-kerb)),(h[0],h[1]))<h[2] for h in holes)
            kept=[]
            for i in range(nx):
                for j in range(ny):
                    a_,b_,c_,d_=P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]
                    for q in(((a_,b_,c_),(a_,c_,d_)) if rng.random()<.5 else ((a_,b_,d_),(b_,c_,d_))):
                        if not gone(q): o[tone].append(q); kept.append(q)
                a_,b_=P[i,0],P[i+1,0]; lo=lambda p:(p[0],kerb-sg*.004,ground(p[0],kerb-sg*2e-4)-.05); m_=((a_[0]+b_[0])/2,abs((a_[1]+b_[1])/2-kerb)+.03); br=any(math.dist(m_,(h[0],h[1]))<h[2] for h in holes)
                A_,B_=((p[0],p[1],G(p[0],0)-.075) if br else p for p in(a_,b_)); o['dirt' if br else tone]+=[(lo(a_),lo(b_),B_),(lo(a_),B_,A_)]
            ed=collections.Counter(tuple(sorted((q[m],q[(m+1)%3]))) for q in kept for m in range(3))   # broken concrete has a thickness
            for (e0,e1),n_ in ed.items():
                if n_==1 and holes and min(math.dist(((e0[0]+e1[0])/2,abs((e0[1]+e1[1])/2-kerb)),h[:2])-h[2] for h in holes)<.16: l0,l1=((q[0],q[1],q[2]-.09) for q in(e0,e1)); o[tone]+=[(e0,e1,l1),(e0,l1,l0)]
            xs_=np.linspace(x,x+w,max(2,int(w/.5)+1))
            if not BEFORE:
                for i in range(nx):
                    a_,b_=P[i,0],P[i+1,0]; f=[(p[0],p[1],G(p[0],0)-.075) for p in(a_,b_)]; g_=[(p[0],kerb+sg*.08,G(p[0],.08)-.065) for p in(a_,b_)]; o['dirt']+=[(f[0],f[1],g_[1]),(f[0],g_[1],g_[0])]
                for i in(0,nx):
                    for j in range(ny): p,q=P[i,j],P[i,j+1]; l=[(v[0],v[1],v[2]-.1) for v in(p,q)]; o[tone]+=[(p,q,l[1]),(p,l[1],l[0])]
            if not BEFORE:   # closed bed 5.5 cm under the road edge, so no slit shows the sky
                for u0,u1 in zip(xs_,xs_[1:]): y0,y1=sorted((kerb-sg*.06,back)); quad('dirt',float(u0),float(u1),y0,y1,lambda u,v:ground(u,kerb-sg*2e-4)-.055)
            for u0,u1 in zip(xs_,xs_[1:]): y0,y1=sorted((kerb if BEFORE else kerb+sg*.08,back)); quad('dirt',float(u0),float(u1),y0,y1,lambda u,v:G(u,abs(v-kerb))-.065)
            top=lambda u,t:G(u,t)+off+float(tilt[0])*(2*(u-x)/w-1)+float(tilt[1])*(1-t/depth)
            ok=lambda u,t:x+.03<u<x+w-.03 and .1<t<depth and all(math.dist((u,t),h[:2])>h[2]+.03 for h in holes)
            for _ in range(rng.poisson(w*.55)):   # drawn numbers only: the Owner wants no patches
                cu,ct,R_=rng.uniform(x+.2,x+w-.2),rng.uniform(.2,depth),rng.uniform(.12,.42); n_=9; ring=[(cu+R_*rng.uniform(.6,1.1)*math.cos(2*math.pi*q/n_)*1.4,ct+R_*rng.uniform(.6,1.1)*math.sin(2*math.pi*q/n_)) for q in range(n_)]
                if all(ok(*q) for q in ring+[(cu,ct)]): k_='patch%d'%rng.integers(0,2); V_=[(u,kerb+sg*t,top(u,t)+.009) for u,t in ring]; c_=(cu,kerb+sg*ct,top(cu,ct)+.011)
            for _ in range(1+rng.poisson(w*.5)):   # drawn numbers only: the Owner wants no crack lines
                u,t=rng.uniform(x+.1,x+w-.1),0.12; an=rng.uniform(.9,2.2); pts=[(u,t)]
                for _ in range(rng.integers(5,14)): an+=rng.uniform(-.55,.55); an=min(max(an,.25),2.9); u+=.11*math.cos(an); t+=.11*math.sin(an); pts.append((u,t))
            x+=w
    u0,u1=MOTO[0]-1.15,MOTO[0]-.35; e_=KERB_S+.38   # home-made cement ramp for the motorcycle, on the road beside the kerb
    p_=[(u0+.1,KERB_S,ground(u0,KERB_S-.01)-.01),(u1-.05,KERB_S,ground(u1,KERB_S-.01)-.01),(u1,e_,ground(u1,e_)+.004),(u0,e_-.05,ground(u0,e_)+.004)]; f_=[(p_[0][0]-.06,KERB_S,ground(u0,KERB_S+.01)),(p_[1][0]+.06,KERB_S,ground(u1,KERB_S+.01))]
    o['patch1']+=[(p_[0],p_[1],p_[2]),(p_[0],p_[2],p_[3]),(f_[0],p_[0],p_[3]),(p_[1],f_[1],p_[2])]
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
def bx(l,x0,x1,y0,y1,z0,z1):
    c=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; l+=[(c[a],c[b],c[d]) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)) for a,b,d in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]
def gate(g):   # {colour: triangles}: fixed bars on both sides, one iron door with frame, sheet panel, hinges, lock box and chain
    (x0,y),(x1,_)=g['ends']; z,h=g['ground'],g['h']; u0,u1=g['leaf']; B_=[];D_=[]; t=.02
    for x in(x0,u0-.05,u1,x1-.05): bx(B_,x,x+.05,y-.025,y+.025,z-.1,z+h)
    bx(B_,x0,x1,y-.025,y+.025,z+h-.05,z+h)
    for a,b in((x0+.05,u0-.05),(u1+.05,x1-.05)):
        if b-a<.03: continue
        for q in(z+.12,z+1.1): bx(B_,a,b,y-.02,y+.02,q,q+.04)
        n=max(1,round((b-a)/.13)); [bx(B_,a+(b-a)*k/n-.0125,a+(b-a)*k/n+.0125,y-.0125,y+.0125,z,z+h) for k in range(1,n)]
    a,b=u0+.01,u1-.01; top=z+h-.07
    for p in((a,a+.05),(b-.05,b)): bx(D_,*p,y-t,y+t,z+.05,top)
    for q in(z+.05,z+.5,z+1.12,top-.05): bx(D_,a,b,y-t,y+t,q,q+.05)
    bx(D_,a+.05,b-.05,y-.006,y+.006,z+.1,z+.5); n=6; [bx(D_,a+(b-a)*k/n-.0125,a+(b-a)*k/n+.0125,y-.0125,y+.0125,z+.5,top) for k in range(1,n)]
    bx(D_,b-.17,b-.03,y-.035,y+.035,z+.98,z+1.16); [bx(B_,u0-.03,u0+.04,y-.04,y+.04,z+q,z+q+.1) for q in(.3,1.0,1.75)]
    for k in range(5): w=.03*(k%2); bx(B_,u1-.05+.03*k,u1-.015+.03*k,y-.05,y+.05,z+1.2-.02*(2-abs(k-2)),z+1.235-.02*(2-abs(k-2)))
    return {'Bars':np.array(B_,'f4'),'Iron_Rust':np.array(D_,'f4')}
def door_e3(t):   # cards of 12 triangles each
    t=t.copy()
    for i in range(0,len(t),12):
        q=t[i:i+12].reshape(-1,3); a,b=q.min(0),q.max(0)
        if abs(a[0]-9.18)>.03 or a[2]>6.5: continue
        if b[2]-a[2]>1.7: t[i:i+12]+=np.array([0,E3['door_y'][0]-a[1],E3['door_z0']-a[2]],'f4')
        elif abs(a[1]-42.1)<.05: t[i:i+12]+=np.array([0,E3['window_dy'],E3['window_dz']],'f4')
    return t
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
     'ST_road':(.105,.1,.1),'ST_yard':(.24,.2,.17),'ST_kerb':(.42,.39,.35),'ST_joint':(.12,.1,.08),'ST_slab0':(.40,.37,.33),'ST_slab1':(.34,.31,.28),'ST_slab2':(.45,.40,.34),'ST_slab3':(.29,.27,.25),'ST_dirt':(.17,.115,.075),'ST_cement0':(.25,.24,.225),'ST_cement1':(.205,.197,.187),'ST_cement2':(.285,.27,.248),'ST_cement3':(.235,.217,.195),'ST_patch1':(.31,.295,.27),'ST_crack':(.075,.07,.065),'ST_moto_tyre':(.02,.02,.022),'ST_moto_red':(.45,.03,.02),'Mark':(.95,.6,.02)}
    key=lambda m:next((k for k in('BareEarth','DarkMetal','New_Light','PaleBlue','Earth_Brown')+tuple(COL) if k in m),'MidGrey'); by=collections.defaultdict(list)
    for n,o,c,k,m in objects(False):
        for z in m.split(';'):
            if ':' not in z: continue
            a,b=z.split(':',1); a=int(a)
            if b!='-':
                t=cut(T[o:o+a],n).copy(); t=door_e3(t) if n=='S1_E3_Openings' and not BEFORE else t; t[:,:,2]+=.004*('Pavement_Worn' in n)+.008*('Stage1_Concrete' in n)-.006*('Stage1_Dirt' in n); by[key(b)].append(t)
            o+=a
    if not BEFORE:
        for g in GATES.values():
            for k,t in gate(g).items(): by[k].append(t)
        th=[]; bx(th,9.18,9.26,E3['door_y'][0]-.08,E3['door_y'][1]+.08,4.8,E3['door_z0']); by['Cement_Grey'].append(np.array(th,'f4'))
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
    e,t=dict(owner=((25.2,11.3,1.95),(36,10.6,1.5)),west=((13.5,(KERB_N+KERB_S)/2,2.3),(28,(KERB_N+KERB_S)/2+.2,1.5)),close=((21.2,11.45,1.9),(24.6,12.1,.75)),across=((27.6,11.9,1.95),(31.6,KERB_S-.3,.9)),door=((25.45,16.2,3.5),(26.2,7.0,1.7)),gatea=((15.75,19.4,2.45),(15.1,15.0,2.1)),gateg=((43.7,39.1,4.35),(42.4,43.8,4.5)),housee3=((11.2,37.2,5.75),(9.3,42.2,5.5)),joint=((25.2,11.5,1.95),(30.5,12.0,.7)))[v]
    co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.render.filepath=OUT+'/r7_%s.png'%v; bpy.ops.render.render(write_still=True)
