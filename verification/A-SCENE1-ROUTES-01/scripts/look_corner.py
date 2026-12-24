# Approved look of the test corner of Scene 1 (Owner, 2026-12-25). Reads the geometry dump of mockup 09 (read-only), gives the existing houses their own materials,
# dresses S1_E1, S1_E2, S1_E3 and S1_C3, and lays the worn lane surface of look_corner_road.py. A drawing, not a production asset.
# blender -b --factory-startup --python look_corner.py -- <outdir> road,lane,back,stair,top,over2 [fast] [grey]      renders
# blender -b --factory-startup --python look_corner.py -- <outdir> export                                          writes corner_layout.json and c02_door_materials.obj
import bpy,sys,csv,math,json,collections,numpy as np
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; OUT,VIEWS=a[0],a[1].split(','); GREY='grey' in a; FAST='fast' in a
import os; S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; EXPORT=VIEWS==['export']; REC=[]; HN=[None]; C02=collections.defaultdict(list); D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-09/work/mockup/'; TX='C:/Users/erlik/Desktop/Favela-gang/blend/approved/textures/'
# the approved door move, exactly as drawn for revision 10
src=open(S+'plan_r10.py',encoding='utf8').read(); ns=dict(np=np,ST='after'); T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); ns['T']=T
exec(src[src.index("N=np.array([.543"):src.index("# the dump lists its triangles")],ns)
by=collections.defaultdict(list)
def add(m,t):
    t=np.asarray(t,float).reshape(-1,3,3)
    if len(t): by[m].append(t)
class F:                                   # wall frame: s along the wall, n outward, z up
    def __init__(f,p,q):
        f.p=np.array([*p,0.]); d=np.array([q[0]-p[0],q[1]-p[1],0.]); f.L=np.linalg.norm(d); f.a=d/f.L; f.n=np.array([f.a[1],-f.a[0],0.])
    def w(f,s,n,z): return f.p+f.a*s+f.n*n+np.array([0,0,z])
    def quad(f,m,s0,s1,z0,z1,n=0.):
        a,b,c,d=f.w(s0,n,z0),f.w(s1,n,z0),f.w(s1,n,z1),f.w(s0,n,z1); add(m,[(a,b,c),(a,c,d)])
    def box(f,m,s0,s1,n0,n1,z0,z1):
        c=[f.w(s,n,z) for s in(s0,s1) for n in(n0,n1) for z in(z0,z1)]
        for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): add(m,[(c[q[0]],c[q[1]],c[q[2]]),(c[q[0]],c[q[2]],c[q[3]])])
def wall(f,bands,ops,inset=0.,s0=0.,s1=None):
    """bands: [(z0,z1,mat)], ops: [dict(s0,s1,z0,z1,...)]"""
    s1=f.L if s1 is None else s1
    REC.append(dict(house=HN[0],wall_from=f.p[:2].round(3).tolist(),wall_to=(f.p+f.a*f.L)[:2].round(3).tolist(),s_range=[round(s0,3),round(s1,3)],inset_m=inset,bands=[dict(z0=round(a,3),z1=round(b,3),look=m) for a,b,m in bands],openings=[{k:(round(float(v),3) if k in('s0','s1','z0','z1') else v) for k,v in o.items()} for o in ops]))
    for z0,z1,m in bands:
        ss=sorted({s0,s1,*[v for o in ops for v in(o['s0'],o['s1']) if s0<v<s1]}); zs=sorted({z0,z1,*[v for o in ops for v in(o['z0'],o['z1']) if z0<v<z1]})
        for a,b in zip(ss,ss[1:]):
            for c,d in zip(zs,zs[1:]):
                x,y=(a+b)/2,(c+d)/2
                if not any(o['s0']<x<o['s1'] and o['z0']<y<o['z1'] for o in ops): f.quad(m,a,b,c,d,-inset)
    for o in ops: opening(f,o,inset,next((m for z0,z1,m in bands if z0<=(o['z0']+o['z1'])/2<z1),bands[0][2]))
def opening(f,o,ins,wm):
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; k=o.get('k','win'); fr=o.get('fr','Frame_Alu'); R=-.12-ins
    rm=o.get('rev','Concrete_Sill' if wm=='Brick' else wm)
    for s,t in((a-.001,a+.001),(b-.001,b+.001)): f.box(rm,s,t,R,-ins,c,d)
    f.box(rm,a,b,R,-ins,d-.001,d+.001); f.box(rm,a,b,R,-ins,c-.001,c+.001)
    if o.get('surr'):                       # painted surround
        w=.09; m=o['surr']
        for q in((a-w,a,c-(0 if k=='door' else w),d+w),(b,b+w,c-(0 if k=='door' else w),d+w),(a,b,d,d+w)): f.box(m,q[0],q[1],-ins-.01,-ins+.012,q[2],q[3])
    if k=='win':
        if wm=='Brick': f.box('Concrete',a-.15,b+.15,-.1,.003,d,d+.12)
        f.quad('Glass',a,b,c,d,R+.02); e=.045
        for q in((a,a+e,c,d),(b-e,b,c,d),(a,b,c,c+e),(a,b,d-e,d),((a+b)/2-.025,(a+b)/2+.025,c,d)): f.box(fr,q[0],q[1],R,R+.05,q[2],q[3])
        f.box('Concrete_Sill',a-.06,b+.06,-ins-.1,-ins+.05,c-.05,c)
        if o.get('sh'):                      # louvred shutters, half open
            w=(b-a)/2
            for x0,x1 in((a-w,a),(b,b+w)):
                f.box(o['sh'],x0,x1,-ins+.015,-ins+.03,c,d)
                for i in range(int((d-c)/.055)): f.box(o['sh'],x0+.04,x1-.04,-ins+.03,-ins+.042,c+.03+i*.055,c+.06+i*.055)
        if o.get('gr'):
            n=max(4,round((b-a)/.115)); 
            for i in range(n+1): x=a+(b-a)*i/n; f.box('Grille',x-.007,x+.007,-ins+.01,-ins+.024,c-.02,d+.02)
            for z in(c+.06,(c+d)/2,d-.06): f.box('Grille',a-.02,b+.02,-ins+.004,-ins+.014,z-.01,z+.01)
    else:
        m=o['m']; f.box(m,a,b,R,R+.03,c,d); e=.05
        for q in((a,a+e,c,d),(b-e,b,c,d),(a,b,d-e,d)): f.box(fr,q[0],q[1],R,R+.07,q[2],q[3])
        if 'Wood' in m:
            for i in range(1,6): x=a+e+(b-a-2*e)*i/6; f.box('Grille',x-.004,x+.004,R+.03,R+.032,c,d-e)
            f.box(m,a+e,b-e,R+.03,R+.05,c+.25,c+.37); f.box(m,a+e,b-e,R+.03,R+.05,c+1.45,c+1.57)
        else:
            for z0,z1 in((c+.12,c+.95),(c+1.05,c+1.35)): 
                for q in((a+.12,b-.12,z0,z0+.02),(a+.12,b-.12,z1-.02,z1),(a+.12,a+.14,z0,z1),(b-.14,b-.12,z0,z1)): f.box(m,q[0],q[1],R+.03,R+.042,q[2],q[3])
            f.quad('Glass',a+.14,b-.14,c+1.45,d-.14,R+.034)
            for i in range(1,5): x=a+.14+(b-a-.28)*i/5; f.box(m,x-.008,x+.008,R+.034,R+.05,c+1.45,d-.14)
        f.box('Frame_Alu',b-.16,b-.13,R+.03,R+.09,c+.98,c+1.03)
        f.box('Concrete_Sill',a-.04,b+.04,-ins-.12,-ins+.04,c-.04,c+.005)
        if o.get('aw'):
            import itertools
            A,B=a-.3,b+.3; z=d+.28
            p=[f.w(A,-ins,z+.16),f.w(B,-ins,z+.16),f.w(B,.75,z),f.w(A,.75,z)]; add('Corrugated',[(p[0],p[3],p[2]),(p[0],p[2],p[1])]); add('Corrugated',[(p[0]-[0,0,.02],p[1]-[0,0,.02],p[2]-[0,0,.02]),(p[0]-[0,0,.02],p[2]-[0,0,.02],p[3]-[0,0,.02])])
            x=A
            while x<B: 
                q=[f.w(x,-ins,z+.175),f.w(x+.05,-ins,z+.175),f.w(x+.05,.76,z+.015),f.w(x,.76,z+.015)]; add('Corrugated',[(q[0],q[3],q[2]),(q[0],q[2],q[1])]); x+=.1
            for x in(A+.06,B-.09): f.box('Metal_Dark',x,x+.03,0,.7,z-.05,z-.02)
def prism(m,P,z0,z1):
    P=[np.array(p,float) for p in P]; A=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    if A<0: P=P[::-1]
    from mathutils.geometry import tessellate_polygon
    for t in tessellate_polygon([[Vector((*p,0)) for p in P]]):
        t=list(t); q=[P[i] for i in t]; 
        if (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(q[1][1]-q[0][1])<0: q=q[::-1]
        add(m,[[(*v,z1) for v in q],[(*v,z0) for v in q[::-1]]])
    for i in range(len(P)): F(P[i],P[(i+1)%len(P)]).quad(m,0,np.linalg.norm(P[(i+1)%len(P)]-P[i]),z0,z1)
def off(P,d):                             # grow a counter-clockwise polygon outward by d
    P=[np.array(p,float) for p in P]; n=len(P); R=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u=(b-a)/np.linalg.norm(b-a); v=(c-b)/np.linalg.norm(c-b); n1,n2=np.array([u[1],-u[0]]),np.array([v[1],-v[0]]); k=(n1+n2)/(1+n1@n2); R.append(b+k*d)
    return R
def cyl(m,x,y,z0,z1,r0,r1=None,n=20,ax='z'):
    r1=r1 or r0; c=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)]
    for i in range(n):
        p,q=c[i],c[(i+1)%n]; A=(x+p[0]*r0,y+p[1]*r0,z0);B=(x+q[0]*r0,y+q[1]*r0,z0);C=(x+q[0]*r1,y+q[1]*r1,z1);E=(x+p[0]*r1,y+p[1]*r1,z1); add(m,[(A,B,C),(A,C,E),((x,y,z1),E,C)])
def tank(x,y,z): 
    F((x-.6,y-.6),(x+.6,y-.6)).box('Concrete',0,1.2,-1.2,0,z,z+.35); cyl('Tank_Blue',x,y,z+.35,z+1.2,.46,.56); cyl('Tank_Blue',x,y,z+1.2,z+1.33,.6,.3)
def bars(x,y,z,h=.7):
    F((x-.1,y-.1),(x+.1,y-.1)).box('Concrete',0,.2,-.2,0,z,z+.3)
    for i in(-.06,.06):
        for j in(-.06,.06): cyl('Rebar',x+i,y+j,z+.3,z+h+.05*(i>0),.007,n=5)
def cable(p,q,sag=.35,r=.009,m='Cable'):
    p,q=np.array(p,float),np.array(q,float); n=22; P=[p+(q-p)*i/n-np.array([0,0,4*sag*(i/n)*(1-i/n)]) for i in range(n+1)]
    d=(q-p)/np.linalg.norm(q-p); u=np.cross(d,[0,0,1]); u/=np.linalg.norm(u); v=np.array([0,0,1.])
    c=[(math.cos(2*math.pi*i/5)*u+math.sin(2*math.pi*i/5)*v)*r for i in range(5)]
    for A,B in zip(P,P[1:]):
        for i in range(5): add(m,[(A+c[i],B+c[i],B+c[(i+1)%5]),(A+c[i],B+c[(i+1)%5],A+c[(i+1)%5])])
def meter(f,s,z,top):
    f.box('Meter',s,s+.34,0,.12,z,z+.46); f.box('Glass',s+.06,s+.2,.12,.125,z+.24,z+.36); f.box('PVC',s+.15,s+.19,.0,.04,z+.46,top)
def pipe(f,s,z0,z1): f.box('PVC',s,s+.08,.01,.09,z0,z1); [f.box('Metal_Dark',s-.02,s+.1,0,.1,z,z+.03) for z in np.arange(z0+.6,z1,1.5)]
def clothes(p,q,z,seed=0):
    cable((*p,z),(*q,z),.06,.004); p,q=np.array(p),np.array(q); L=np.linalg.norm(q-p); f=F(p,q); s=.25; C=['Cloth_White','Cloth_Red','Cloth_Blue','Cloth_Yellow','Cloth_White','Cloth_Blue']; k=seed
    while s<L-.5: w=[.42,.55,.36][k%3]; f.box(C[k%6],s,s+w,-.004,.004,z-.05-[.55,.75,.4,.65][k%4],z-.04); s+=w+.1; k+=1
def O(s0,s1,z0,z1,**k): return dict(s0=s0,s1=s1,z0=z0,z1=z1,**k)
def ring(P): return [F(P[i],P[(i+1)%len(P)]) for i in range(len(P))]
B0=-1.5   # walls go down under the ground, as in the mockup
def houses():
    # ---- S1_E3: oldest house of the corner, both floors plastered, faded turquoise, white surrounds
    HN[0]='S1_E3'; P=[(5.4,39.2),(9.2,39.2),(9.2,45.9),(5.6,42.4)]; r=ring(P); b=4.8; zf=7.75; t=10.55; TQ='PlasterOld_Turq'; DK='Dado_Turq'
    band=[(1.8,5.75,DK),(5.75,zf,TQ),(zf+.15,t,TQ)]
    wall(r[0],band,[O(2.55,3.15,9.2,9.65,fr='Frame_White')])
    e=39.2; wall(r[1],band,[O(39.87-e,40.77-e,5.79,6.69,gr=1,surr='White_Trim',fr='Frame_White'),O(42.07-e,42.87-e,5.04,7.02,k='door',m='Door_Metal_Maroon',fr='Door_Metal_Maroon',surr='White_Trim',aw=1),O(44.33-e,45.23-e,6.29,7.19,gr=1,surr='White_Trim',fr='Frame_White'),
        O(39.87-e,40.77-e,8.47,9.37,surr='White_Trim',fr='Frame_White',sh='Shutter_White'),O(42.1-e,43-e,8.72,9.62,surr='White_Trim',fr='Frame_White'),O(44.33-e,45.23-e,8.99,9.89,surr='White_Trim',fr='Frame_White',sh='Shutter_White')])
    for f in r[2:]: wall(f,band,[])
    prism('Concrete',off(P,.03),zf,zf+.15); prism('Concrete',off(P,.06),t,10.7)
    for f,h in zip(r,(.75,.75,.75,.75)): f.box('PlasterOld_Turq',0,f.L-.121,-.12,0,10.7,10.7+h); f.box('Concrete_Sill',0,f.L-.121,-.14,.03,10.7+h,10.75+h)
    meter(r[1],1.85,5.95,7.7); pipe(r[1],6.5,5.1,10.6); tank(6.6,41.2,10.7); clothes((7.2,40),(8.9,43.6),12.4,1)
    for x,y in((7.2,40),(8.9,43.6)): cyl('Metal_Dark',x,y,10.7,12.45,.025,n=8)
    # ---- S1_C3: small old house, off-white with a blue dado; the later upper room is bare cement render
    HN[0]='S1_C3'; P=[(11.7,38.1),(15.6,38.1),(15.6,41.6),(11.7,41.6)]; r=ring(P); zf=7.4
    W='PlasterOld_White'; G='Render_Grey'; band=[(1.7,5.62,'Dado_Blue'),(5.62,zf,W),(zf+.18,10.45,G)]
    wall(r[0],band,[O(.1+.05,1.0,5.75,6.5,gr=1,fr='Frame_White'),O(.15,1.0,8.12,9.02,fr='Frame_Alu')]); wall(r[1],band,[]); wall(r[2],band,[])
    y=lambda v:41.6-v
    wall(r[3],band[:2],[O(y(40.1),y(39.3),4.71,6.69,k='door',m='Door_Wood',fr='Frame_Wood')]); wall(r[3],band[2:],[],s0=0,s1=.8); wall(r[3],band[2:],[],s0=3.,s1=3.5)
    Q=[(11.2,38.6),(11.75,38.6),(11.75,40.8),(11.2,40.8)]; q=ring(Q); wall(q[0],[band[2]],[]); wall(q[2],[band[2]],[]); wall(q[3],[band[2]],[O(40.8-40.15,40.8-39.25,8.39,9.29,fr='Frame_Alu',sh='Shutter_Green')])
    prism('Concrete',off(P,.02),zf,zf+.18); prism("Concrete",off(Q,.03),zf-.004,zf+.175); prism('Concrete',off(P,.05),10.45,10.6); prism("Concrete",off(Q,.05),10.452,10.585)
    for yy in(38.75,40.45): F((11.2,yy),(11.7,yy)).box('Concrete',0.05,.5,-.16,0,zf-.2,zf)
    for x,yy in((11.9,38.3),(15.4,38.3),(11.9,41.4),(15.4,41.4)): bars(x,yy,10.6)
    meter(r[3],2.55,5.7,7.4); tank(14.3,40.2,10.6)
    # ---- S1_E2: newest and unfinished, concrete frame with raw brick, cement splash coat at the foot along the stair
    HN[0]='S1_E2'; P=[(15.6,34.3),(18.9,38.6),(18.9,41.6),(15.6,41.6),(15.6,38.1),(12.9,38.1),(13.35,36.75)]; r=ring(P); z1=6.1; t=8.95
    def fit(f,*c):  # opening cards of the mockup -> s on this wall
        g=[(np.array([*v,0])-f.p)@f.a for v in c]; return min(g),max(g)
    for i,f in enumerate(r):
        ops=[]
        if i==6: s=fit(f,(13.98,36.06),(14.61,35.38)); c=(s[0]+s[1])/2; ops=[O(c-.45,c+.45,4.6,5.5,gr=1,fr='Frame_Alu'),O(c-.45,c+.45,7.3,8.2,fr='Frame_Wood')]
        if i==5: s=fit(f,(13.29,36.96),(12.98,37.82)); c=(s[0]+s[1])/2; ops=[O(c-.45,c+.45,5.4,5.98,gr=1),O(c-.45,c+.45,8.05,8.8,fr='Frame_Wood')]
        if i==0: s=fit(f,(15.95,34.77),(16.53,35.5)); c=(s[0]+s[1])/2; s=fit(f,(17.75,37.11),(18.26,37.76)); e=(s[0]+s[1])/2; ops=[O(c-.45,c+.45,3.68,4.58,gr=1),O(e-.4,e+.4,3.1,5.08,k='door',m='Door_Metal_Grey',fr='Door_Metal_Grey'),O(c-.45,c+.45,6.45,7.28,fr='Frame_Wood'),O(e-.45,e+.45,6.78,7.68,fr='Frame_Wood')]
        foot={6:4.15,5:5.15,0:3.9}.get(i,3.9)
        wall(f,[(.2,z1,'Brick'),(z1+.25,t-.12,'Brick')],ops,.02)
        g0,g1={6:(4.95,3.2),5:(5.05,4.95),0:(3.9,4.1)}.get(i,(3.9,3.9)); k=0; x=0.
        while x<f.L-1e-3:
            y=min(f.L,x+.33); za=g0+(g1-g0)*x/f.L+.05*math.sin(k*2.1); zb=g0+(g1-g0)*y/f.L+.05*math.sin((k+1)*2.1); p=[f.w(x,-.004,.2),f.w(y,-.004,.2),f.w(y,-.004,zb),f.w(x,-.004,za)]
            if not any(o.get('k')=='door' and o['s0']<(x+y)/2<o['s1'] for o in ops): add('Render_Splash',[(p[0],p[1],p[2]),(p[0],p[2],p[3])])
            x=y; k+=1
        for s0 in(0,f.L-.2): f.box('Concrete',s0,s0+.2,-.2,0,2,t)
        f.box('Concrete',0,f.L,-.2,.005,z1,z1+.25); f.box('Concrete',0,f.L,-.2,.005,t-.12,9.1)
    prism('Concrete',P,8.9,9.06)
    for x,y in((15.6,34.65),(18.6,38.65),(18.7,41.4),(13.15,37.9),(13.6,36.85),(15.8,41.4)): bars(x,y,9.1,.75)
    r[6].box('Brick',.3,1.9,-.14,0,9.1,9.67); r[6].box('Brick',1.9,2.5,-.14,0,9.1,9.29)
    # ---- S1_E1: low coral house at the foot of the stair, sheet roof
    HN[0]='S1_E1'; P=[(9.6,30.4),(12.7,30.4),(13.1,32.4),(11.3,34.6),(9.9,34.2)]; r=ring(P); zf=5.7; t=8.35; C='PlasterOld_Sage'
    for i,f in enumerate(r):
        ops=[]
        if i==1: s=fit(f,(12.82,31.08),(13.01,31.87)); w=fit(f,(12.81,31.03),(13.02,31.92)); ops=[O(s[0],s[1],2.4,4.38,k='door',m='Door_Metal_Grey',fr='Door_Metal_Grey'),O(w[0],w[1],6.08,6.98,fr='Frame_Wood',sh='Shutter_White')]
        if i==2: s=fit(f,(12.51,33.13),(11.92,33.84)); c=(s[0]+s[1])/2; ops=[O(c-.45,c+.45,4.59,5.49,gr=1,fr='Frame_Wood'),O(c-.45,c+.45,7.29,8.19,fr='Frame_Wood')]
        wall(f,[(-.3,zf,C),(zf+.15,t,'PlasterInc_Sage')],ops)
    prism('Concrete',off(P,.03),zf,zf+.15); R=off(P,.28); H=lambda p:t+.03+.07*(p[0]-9.3); [add('Corrugated',[[(*R[i],H(R[i])) for i in g],[(*R[i],H(R[i])-.03) for i in g[::-1]]]) for g in((0,1,2),(0,2,3),(0,3,4))]; [add(C,[[(*P[i],t),(*P[j],t),(*P[j],H(P[j])-.02)],[(*P[i],t),(*P[j],H(P[j])-.02),(*P[i],H(P[i])-.02)]]) for i,j in((0,1),(1,2),(2,3),(3,4),(4,0))]; pipe(r[2],.12,3.0,8.3)
    # ---- wires between the houses, high above the lane
    for p,q,s in(((9.25,41.2,7.72),(11.18,40.6,7.75),.12),((9.25,41.2,7.8),(8.43,37.14,8.05),.2),((9.25,45.4,7.9),(9.25,41.25,7.85),.12),((11.2,38.7,8.0),(12.0,33.85,6.2),.45),((11.2,38.7,8.08),(8.43,37.14,8.12),.2),((11.75,41.4,8.3),(9.25,45.4,8.0),.25),((13.35,36.8,8.7),(12.05,33.8,8.0),.3)): cable(p,q,s)
SKIP=('S1_E1','S1_E2','S1_E3','S1_C3','S1_Projection_S1_C3')
MB=json.load(open(S+'look_corner_materials.json')); allt=[]; unk=collections.Counter(); TER=[]
COL={'Weed':(.12,.19,.05),'Render_Ochre':(.5,.33,.17),'Cement_Grey':(.38,.35,.31),'Iron_Rust':(.2,.08,.04),'Hill_Earth':(.3,.19,.12),'Hill_Green':(.12,.16,.06),'FarRidge':(.5,.45,.38),'Skirt':(.3,.2,.13),'Coral':(.55,.2,.1),'Ochre':(.58,.33,.1),'OffWhite':(.6,.48,.32),'Turquoise':(.2,.3,.26),'Existing_MidGrey':(.36,.33,.3),'New_LightGrey':(.45,.43,.4),'Figure_Grey':(.4,.4,.42)}
def grab():
    for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
        p,o,n=r[0],int(r[3]),int(r[4]); k=p.split('/')[-1]
        c02=k.startswith(('S5B_C02_','S5C_Edge_C02')) and 'Annex' not in k
        if not n or '/S1_Later/' in p or 'Player/' in p or 'Foliage' in p or 'Spot' in k: continue
        if c02 and p.startswith('S1_Mockup'): continue
        if not c02 and r[1]!='1' and '/S1_Age3/' not in p: continue
        if not GREY and (k in SKIP or k.startswith(('S1_E1_Op','S1_E2_Op','S1_E3_Op','S1_C3_Op'))): continue
        sub=[(int(z.split(':',1)[0]),z.split(':',1)[1]) for z in r[6].split(';') if ':' in z]; names=MB.get(k)
        if names and len(names)==len(sub): sub=[(q,(m or 'x').replace('NEW_','')) for (q,_),m in zip(sub,names)]
        lab=np.concatenate([[m]*q for q,m in sub]) if sub else np.array(['Existing_MidGrey']*n); t=T[o:o+n].astype(float)
        if c02:
            t=t[:,::-1]; t2=ns['change'](k,t)      # counter-clockwise, as plan_r10.py expects
            if k=='S5B_C02_Walls':                 # the script drops the old wall face and appends six new pieces of the same plaster
                kept=[]; p_=0
                for q in t2[:-72]:
                    while not np.array_equal(t[p_],q): p_+=1
                    kept.append(p_); p_+=1
                lab=np.concatenate([lab[kept],[sub[0][1]]*72])
            else: lab=np.concatenate([lab,['Concrete']*(len(t2)-len(t))])
            t=t2
        if k.startswith('TERRAIN'): lab=np.array(['Ground']*n); TER.append(t)
        if k.startswith('S1_Figure'): lab=np.array(['Figure_Grey']*n)
        if c02:
            for m in np.unique(lab): C02[k,str(m)].append(t[lab==m])
        if GREY: lab=np.array(['GreyClay' if 'Opening' not in q else 'Glass' for q in lab]) if names is None or c02 or k.startswith('S5') else lab
        for m in np.unique(lab): add('GreyClay' if GREY and m!='Glass' else str(m),t[lab==m]); unk[str(m)]+=int((lab==m).sum())
        allt.append(t)
grab(); add('Render_Grey',ns['box'](3.5,4.05,-.05,.14,4.3,10.7))
if not GREY: houses(); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; exec(open(S+'look_corner_road.py',encoding='utf8').read())
if EXPORT:
    json.dump(dict(walls=REC),open(OUT+'/_walls.json','w'))
    with open(OUT+'/c02_door_materials.obj','w',newline='\n') as fo:
        fo.write('# S5B_C02 with the approved door move (layout revision 10), one group per object, usemtl = material of the approved house. Blender metres, counter-clockwise from outside.\n'); i=1; last=None
        for (k,m),l in sorted(C02.items()):
            t=np.concatenate(l)
            if k!=last: fo.write('g %s\n'%k); last=k
            fo.write('usemtl %s\n'%m); u,inv=np.unique(t.reshape(-1,3).round(5),axis=0,return_inverse=True); inv=inv.reshape(-1,3)[:,::1]
            fo.write(''.join('v %.5f %.5f %.5f\n'%tuple(v) for v in u)+''.join('f %d %d %d\n'%tuple(q+i) for q in inv)); i+=len(u); print(k,m,len(t))
    np.savez(OUT+'/_road.npz',z=z,hh=hh,hx=hx,hy=hy,on=on,p=p_,near=near[::st,::st],tt=tt); sys.exit()
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
# ------------------------------------------------------------ materials
C={'PlasterOld_Sage':(.52,.55,.40),'PlasterOld_Ochre':(.74,.55,.28),'PlasterOld_Coral':(.68,.36,.26),'PlasterInc_Coral':(.68,.38,.29),'PlasterOld_Turq':(.40,.56,.52),'PlasterOld_Blue':(.42,.55,.64),'PlasterOld_White':(.8,.76,.67),'PlasterInc_Sage':(.5,.56,.42),'PlasterInc_Ochre':(.74,.55,.28),'PlasterInc_Blue':(.42,.55,.64),'PlasterInc_Turq':(.40,.56,.52),'PlasterInc_Pink':(.7,.5,.48),'PlasterInc_Grey':(.55,.54,.51),
 'Dado_Turq':(.19,.34,.33),'Dado_Blue':(.20,.30,.40),'White_Trim':(.82,.79,.71),'Render_Grey':(.5,.48,.44),'Render_Splash':(.44,.41,.37),'Shutter_White':(.72,.7,.63),'Shutter_Green':(.2,.34,.26),
 'Frame_White':(.74,.73,.7),'Frame_Alu':(.55,.56,.56),'Frame_Wood':(.26,.16,.09),'Door_Wood':(.8,.62,.45),'Door_Metal_Green':(.16,.3,.22),'Door_Metal_Grey':(.38,.39,.4),'Door_Metal_Maroon':(.36,.1,.08),'Door_Metal_Blue':(.13,.25,.42),
 'Grille':(.05,.05,.05),'Metal_Dark':(.06,.06,.06),'Rebar':(.25,.1,.05),'Tank_Blue':(.06,.2,.5),'PVC':(.68,.66,.6),'Meter':(.45,.46,.44),'Cable':(.02,.02,.02),'Glass':(.02,.025,.03),'Cloth_Red':(.6,.08,.06),'Cloth_Blue':(.1,.2,.48),'Cloth_Yellow':(.8,.6,.12),'Cloth_White':(.8,.8,.76),'GreyClay':(.42,.4,.38)}
IM={}
def img(f,nc=False):
    if f not in IM: IM[f]=bpy.data.images.load(TX+f+'.png'); IM[f].colorspace_settings.name='Non-Color' if nc else 'sRGB'
    return IM[f]
def material(k):
    m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.9
    def nd(t,**i):
        n=N.new('ShaderNode'+t)
        for q,v in i.items(): n.inputs[q].default_value=v
        return n
    uv=N.new('ShaderNodeUVMap'); uv.uv_map='UV'
    def tex(f,sz,nc=False):
        mp=nd('Mapping'); mp.inputs['Scale'].default_value=(1/sz,1/sz,1); L(uv.outputs[0],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=img(f,nc); L(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    def mix(f,a,c,mode='MIX'):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for s,v in((0,f),(6,a),(7,c)):
            if isinstance(v,(tuple,float,int)): n.inputs[s].default_value=v if s==0 else (*v[:3],1)
            else: L(v,n.inputs[s])
        return n.outputs[2]
    def rng(v,a,c,lo=0.,hi=1.): n=N.new('ShaderNodeMapRange'); L(v,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=c; n.inputs[3].default_value=lo; n.inputs[4].default_value=hi; return n.outputs[0]
    geo=N.new('ShaderNodeNewGeometry')
    def noise(sc,det=6,ro=.6,st=(1,1,1)): mp=nd('Mapping'); mp.inputs['Scale'].default_value=st; L(geo.outputs['Position'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; L(mp.outputs[0],n.inputs[0]); return n.outputs[0]
    def nrm(f,sz,st): n=N.new('ShaderNodeNormalMap'); n.uv_map='UV'; n.inputs[0].default_value=st; L(tex(f,sz,True),n.inputs[1]); return n.outputs[0]
    def dirt(c,amt=.75,col=(.10,.075,.055),dist=.55):
        ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=dist; v=rng(ao.outputs['AO'],.95,.45); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L(v,q.inputs[0]); L(rng(noise(1.6),.3,.65,.25*amt,amt),q.inputs[1]); return mix(q.outputs[0],c,col)
    c=C.get(k); base=None
    pl=k.startswith(('PlasterOld','PlasterInc','Dado','Render_'))
    if k=='RoadWorn':
        def ti(n,): 
            t=N.new('ShaderNodeTexImage'); t.image=ROAD_IM[n]; t.extension='EXTEND'; mp=nd('Mapping'); mp.inputs['Location'].default_value=(-X0/(X1-X0),-Y0/(Y1-Y0),0); mp.inputs['Scale'].default_value=(1/(X1-X0),1/(Y1-Y0),1); L(geo.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); return t.outputs[0]
        base=mix(.35,ti('col'),tex('T_ConcreteCast_BaseColor',1.9),'OVERLAY'); base=dirt(base,.55,dist=.3); rr=ti('rough'); L(rr,b.inputs['Roughness']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.2; L(ti('h'),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    elif k in('Brick',) or k.startswith('M_Brick'):
        base=mix(.92,(.5,.5,.5),tex('T_BrickCeramic_BaseColor',1.2)); base=mix(rng(noise(.7),.42,.7,0,.45),base,(.17,.075,.045)); base=mix(rng(noise(5,3,.5,(1,1,.12)),.58,.75,0,.3),base,(.5,.44,.37)); base=dirt(base,.7); L(nrm('T_BrickCeramic_Normal',1.2,1.),b.inputs['Normal'])
    elif pl and c:
        base=mix(1.,c,tex('T_PlasterPaint_BaseColor',2.6),'MULTIPLY'); sun=tuple(min(1,x*.8+.17) for x in c); base=mix(rng(noise(.45),.4,.68,0,.55),base,sun)
        base=mix(rng(noise(3.2,5,.65,(1,1,.07)),.54,.78,0,.5),base,tuple(x*.42 for x in c))       # rain streaks
        if not k.startswith('Render'):
            lim=dict(PlasterInc=.57,Dado=.625).get(k.split('_')[0],.63); q=noise(.85,9,.62); base=mix(rng(q,lim-.012,lim-.006),base,tuple(x*.62+.06 for x in c)); base=mix(rng(q,lim,lim+.006),base,tex('T_BrickCeramic_BaseColor',1.2))
        elif k=='Render_Splash': base=mix(rng(noise(1.1,9,.65),.60,.61),base,tex('T_BrickCeramic_BaseColor',1.2))
        base=dirt(base); L(nrm('T_PlasterPaint_Normal',2.6,1.3),b.inputs['Normal'])
    elif k=='StairWorn': base=mix(1.,(.80,.74,.64),tex('T_ConcreteCast_BaseColor',1.9),'MULTIPLY'); base=mix(rng(noise(1.1,8,.6),.53,.56,0,.5),base,(.33,.31,.275)); base=mix(rng(noise(.8,8,.65),.50,.62,0,.75),base,(.10,.082,.062)); base=mix(rng(noise(38,3,.6),.55,.72,0,.35),base,(.07,.06,.05)); base=dirt(base,.95,dist=.3); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.02; L(noise(22,6,.7),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    elif k.startswith(('Concrete','Plinth','Stair','Cement','M_Concrete_Cast','Street_Kerb','Street_Cement')): base=mix(1.,(1.05,1,.92) if k!='Plinth' else (.7,.66,.6),tex('T_ConcreteCast_BaseColor',2.2),'MULTIPLY'); base=mix(rng(noise(1.3),.45,.72,0,.55),base,(.17,.15,.125)); base=dirt(base); L(nrm('T_ConcreteCast_Normal',2.2,1.),b.inputs['Normal'])
    elif k.startswith(('Ground','Paving','M_Concrete_Ground','Lane')): base=mix(1.,(.98,.95,.88),tex('T_ConcreteCast_BaseColor',3.1),'MULTIPLY'); base=mix(rng(noise(.9,8,.6),.56,.58,0,.4),base,(.40,.375,.33)); base=mix(rng(noise(.55,8,.6),.60,.615,0,.45),base,(.13,.12,.105)); base=mix(rng(noise(.6),.42,.66,0,.6),base,(.2,.165,.125)); base=dirt(base,.95,dist=.45); L(nrm('T_ConcreteCast_Normal',3.1,1.2),b.inputs['Normal'])
    elif k.startswith(('BareEarth','Earth','M_Dirt','Hill_Earth','Skirt','Street_Dirt')): base=tex('T_DirtGround_BaseColor',3.)
    elif k.startswith('Corrugated') or 'Galvan' in k: base=mix(rng(noise(1.7),.5,.68,0,.8),mix(1.,(.75,.75,.72),tex('T_MetalGalvanized_BaseColor',1.5),'MULTIPLY'),(.25,.1,.045)); wv=N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=2.2; L(uv.outputs[0],wv.inputs[0]); base=mix(rng(wv.outputs[1],0,1,.55,0),base,(.07,.065,.06)); b.inputs['Metallic'].default_value=.3; b.inputs['Roughness'].default_value=.6
    elif k in('Door_Wood',) or 'Wood_W' in k: base=mix(1.,c or (1,1,1),tex('T_WoodWeathered_BaseColor',1.3),'MULTIPLY')
    elif k.startswith(('Door_Metal','Shutter','Frame','Gate','Dark')): c=c or (.09,.09,.1); base=dirt(mix(rng(noise(6,8,.7),.62,.66,0,.85),mix(1.,c,tex('T_PlasterPaint_BaseColor',1.1),'MULTIPLY'),(.2,.085,.04)),.6,dist=.2); b.inputs['Roughness'].default_value=.6
    else:
        c=c or next((v for q,v in COL.items() if q in k),(.36,.33,.3)); b.inputs['Base Color'].default_value=(*c,1)
        if k=='Glass': b.inputs['Roughness'].default_value=.12
    if base is not None: L(base,b.inputs['Base Color'])
    return m
for k,l in by.items():
    t=np.concatenate(l).astype('f4')
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; r=np.round(n,2); h=np.stack([-r[:,1],r[:,0],np.zeros(len(r))],1); ln=np.linalg.norm(h,axis=1); ve=ln>.4; h=h/np.maximum(ln,1e-9)[:,None]
    U=np.where(ve[:,None],np.einsum('ijk,ik->ij',t,h),t[...,0]); V=np.where(ve[:,None],t[...,2],t[...,1]); uv=np.stack([U,V],-1).reshape(-1,2).astype('f4')
    me=bpy.data.meshes.new(k); me.vertices.add(len(t)*3); me.vertices.foreach_set('co',t.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',np.arange(len(t)*3)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(len(t))*3); me.polygons.foreach_set('loop_total',np.full(len(t),3)); me.update()
    me.uv_layers.new(name='UV').data.foreach_set('uv',uv.ravel()); me.materials.append(material(k)); sc.collection.objects.link(bpy.data.objects.new(k,me))
q=Quaternion((.51108074,.10863355,-.834008,.17727387)); f=q@Vector((0,0,1)); f=Vector((-f.x,-f.z,f.y)); print('sun direction',tuple(round(v,2) for v in f)); l=bpy.data.lights.new('s','SUN'); l.energy=5.5; l.color=(1,.79,.56); l.angle=.012; so=bpy.data.objects.new('s',l); so.rotation_mode='QUATERNION'; so.rotation_quaternion=f.to_track_quat('-Z','Y'); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.55,.74,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.25; NT=w.node_tree; lp=NT.nodes.new('ShaderNodeLightPath'); b2=NT.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(.30,.47,.72,1); b2.inputs[1].default_value=.42; ms=NT.nodes.new('ShaderNodeMixShader'); NT.links.new(lp.outputs['Is Camera Ray'],ms.inputs[0]); NT.links.new(NT.nodes['Background'].outputs[0],ms.inputs[1]); NT.links.new(b2.outputs[0],ms.inputs[2]); NT.links.new(ms.outputs[0],NT.nodes['World Output'].inputs[0])
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences
for ty in('OPTIX','CUDA','HIP','ONEAPI'):
    try:
        pr.compute_device_type=ty; pr.get_devices(); g=[d for d in pr.devices if d.type==ty]
        if g:
            for d in pr.devices: d.use=d.type==ty
            sc.cycles.device='GPU'; print('GPU',ty,g[0].name); break
    except Exception as e: pass
sc.cycles.samples=24 if FAST else 48; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=4; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x=1440; sc.render.resolution_y=810; sc.render.resolution_percentage=50 if FAST else 100
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.clip_start=.05; c.clip_end=600
V=dict(road=((10.75,36.9,5.55),(10.15,40.2,4.75),62,1.6),stair=((15.2,32.2,3.75),(11.6,37.2,5.6),58,1.2),top=((10.95,37.75,5.75),(7.0,38.75,5.75),72,1.7),lane=((10.35,36.6,5.9),(10.35,44,6.1),64,1.4),back=((10.35,45.2,6.5),(10.7,38.2,5.7),62,1.4),c3=((9.5,41.9,6.2),(12.0,38.6,6.0),66,1.5),over=((3.2,29.0,24.5),(11.8,38.2,5.6),40,.35),over2=((21.5,30.5,20.5),(10.6,39.0,6.5),38,.35))
from bpy_extras.object_utils import world_to_camera_view as wc
MK={1:(8.0,37.55,7.4),2:(9.2,40.4,7.3),3:(11.7,38.45,7.0),4:(14.2,35.8,6.6),5:(12.2,33.5,5.2)}; MO={1:(4.5,36.8,14),2:(7.4,40.8,10.8),3:(13.2,39.6,10.7),4:(17.2,40,9.2),5:(11.2,32.4,8.5)}; JS={}
for v in VIEWS:
    e,t,fov,ex=V[v]; c.angle=math.radians(fov); co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.view_settings.exposure=ex; bpy.context.view_layer.update(); JS[v]={k:[round(x,3) for x in wc(sc,co,Vector(p))] for k,p in(MO if v.startswith('over') else MK).items()}; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93; sc.render.filepath=OUT+'/%s%s.jpg'%(v,'_grey' if GREY else ''); bpy.ops.render.render(write_still=True)
print('materials without a look:',[k for k in by if k not in C and k not in COL][:60])

if not GREY: json.dump(JS,open(OUT+'/marks_%s.json'%VIEWS[0],'w'))
