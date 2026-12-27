# Approved look of the lane corrections (Owner, 2026-12-27, A-SCENE1-LANE-02). Reads the geometry dump of the lower lane delivery (A-SCENE1-LANE-01, read-only), paints both floors of S1_D1,
# renders the brick of S5A_B02 grey, and replaces both stairs by worn ones that run from wall to wall. A drawing, not a production asset: only the numbers in worn() and broken_stairs() are meant for reuse.
# blender -b --factory-startup --python look_lane_stairs.py -- <out> <before|after> houses,stair1,stair2,stair2_near [fast]     renders
# blender -b --factory-startup --python look_lane_stairs.py -- <out> after export                                             writes lane_stairs.json
import bpy,sys,csv,math,json,collections,re,numpy as np
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; OUT,MODE,VIEWS=a[0],a[1],a[2].split(','); FAST='fast' in a; CHG=MODE!='before'; AFTER=True; GREY=False; REC=[]; HN=[None]
S='C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/'; D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-lane-01/work/corner/'; TX='C:/Users/erlik/Desktop/Favela-gang/blend/approved/textures/'
C4='C:/Users/erlik/Desktop/archer/Favela-gang-a-scene1-lane-01/unity/FavelaURPTest/Assets/Favela/Textures/Scene1/'; PH=C4+'painted_plaster_wall_'; LT=C4+'T_S1_Lane_BaseSmooth.png'; LT2=C4+'T_S1_LaneLow_BaseSmooth.png'; EXPORT=VIEWS==['export']
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3)[:,::-1]
src=open(S+'look_corner.py',encoding='utf8').read(); road=open(S+'look_corner_road.py',encoding='utf8').read()
def cut(s,a,b): i=s.index(a); return s[i:s.index(b,i)]
def rep(s,*pairs):
    for p,q in pairs: assert s.count(p)==1,(s.count(p),p[:60]); s=s.replace(p,q)
    return s
exec(cut(src,"by=collections.defaultdict(list)","def houses():"))
def sheet(P,H,m='Corrugated',o=.22):
    R=off(P,o)
    for g in [(0,i,i+1) for i in range(1,len(R)-1)]: add(m,[[(*R[i],H(R[i])) for i in g],[(*R[i],H(R[i])-.03) for i in g[::-1]]])
def upto(f,m,z,H):   # wall wedge between a level top and a sloping sheet
    p,q=f.p[:2],(f.p+f.a*f.L)[:2]; add(m,[[(*p,z),(*q,z),(*q,H(q)-.03)],[(*p,z),(*q,H(q)-.03),(*p,H(p)-.03)]])
def fit(f,*c): g=[(np.array([*v,0])-f.p)@f.a for v in c]; return min(g),max(g)
def houses():
    # S1_A1: low old house at the foot of the first stair, faded blue, rusty sheet roof
    HN[0]='S1_A1'; P=[(15.9,12.6),(20.2,12.6),(20.2,16.4),(15.9,16.4)]; r=ring(P); t=3.95; B='PlasterOld_BlueDeep'; K='Dado_Navy'; H=lambda p:t+.10+.09*(16.6-p[1])
    for i,f in enumerate(r):
        ops=[]
        if i==2: ops=[O(20.2-17.38,20.2-16.58,1.35,3.33,k='door',m='Door_Metal_Green',fr='Door_Metal_Green',surr='White_Trim')]
        wall(f,[(-1.5,2.25,K),(2.25,t,B)],ops); upto(f,B,t,H)
    sheet(P,H); pipe(r[2],.35,1.4,3.95); meter(r[2],2.1,2.35,3.9)
    # S1_D0: raw brick behind the iron gate
    HN[0]='S1_D0'; P=[(11.6,13.4),(14.3,13.4),(14.3,17.0),(11.6,17.0)]; r=ring(P); H0=lambda p:4.05+.08*(p[0]-11.6)
    for f in r: wall(f,[(-1.5,1.75,'Render_Splash'),(1.75,3.95,'Brick')],[],.0); upto(f,'Brick',3.95,H0)
    sheet(P,H0)
    # S1_D1: coral ground floor with cream surrounds; the brick room above was added later and leans over the lane
    HN[0]='S1_D1'; P=[(11.9,17.0),(14.5,17.0),(14.5,23.6),(12.8,23.6),(13.5,22.3)]; r=ring(P); zf=4.28; t=7.05; L_=[(-1.5,2.15,'Dado_Maroon'),(2.15,zf,'PlasterOld_Coral')]; U=[(zf+.18,t,'Brick')]; y=17.0
    for i,f in enumerate(r):
        if i!=1: wall(f,L_+U,[]); continue
        wall(f,L_,[O(.7,1.5,1.4,3.38,k='door',m='Door_Wood',fr='Frame_Wood',surr='White_Trim',aw=1),O(19.85-y,20.75-y,2.51,3.41,gr=1,surr='White_Trim',fr='Frame_White'),O(22.05-y,22.95-y,2.68,3.58,gr=1,surr='White_Trim',fr='Frame_White')]); wall(f,U,[],s0=0,s1=1.6); wall(f,U,[],s0=5.8,s1=f.L)
    Q=[(14.45,18.6),(15.0,18.6),(15.0,22.8),(14.45,22.8)]; q=ring(Q); wall(q[0],U,[]); wall(q[2],U,[]); wall(q[1],U,[O(19.85-18.6,20.75-18.6,5.21,6.11,fr='Frame_Wood',sh='Shutter_White')])
    for s0 in(0,2.1,4.0): q[1].box('Concrete',s0,s0+.2,-.2,.006,zf+.1,t)
    prism('Concrete',off(P,.02),zf,zf+.18); prism('Concrete',off(Q,.03),zf-.004,zf+.175); prism('Concrete',off(P,.05),t,7.2); prism('Concrete',off(Q,.05),t+.002,7.185)
    for yy in(18.95,20.8,22.6): F((14.5,yy),(15.0,yy)).box('Concrete',0,.45,-.16,0,zf-.2,zf)
    for x,yy in((14.3,17.2),(14.8,20.7),(14.3,23.4),(12.2,17.2)): bars(x,yy,7.2)
    meter(r[1],4.25,2.75,4.2); pipe(r[1],6.4,1.7,7.1)
    # S1_A2: cream house with a green dado, both floors painted, shutters, clothes on the roof
    HN[0]='S1_A2'; P=[(9.4,25.4),(14.2,25.4),(14.2,30.4),(9.4,30.4)]; r=ring(P); zf=4.73; t=7.75; y=25.4; W='PlasterOld_White'; L_=[(-1.,2.85,'Dado_Green'),(2.85,zf,W)]; U=[(zf+.18,t,W)]
    for i,f in enumerate(r):
        if i!=1: wall(f,L_+U,[]); continue
        wall(f,L_,[O(26.25-y,27.05-y,2.0,3.98,k='door',m='Door_Metal_Blue',fr='Door_Metal_Blue'),O(28.7-y,29.6-y,3.11,4.01,gr=1,fr='Frame_White')]); wall(f,U,[],s0=0,s1=.8); wall(f,U,[],s0=4.4,s1=f.L)
    Q=[(14.15,26.2),(14.7,26.2),(14.7,29.8),(14.15,29.8)]; q=ring(Q); wall(q[0],U,[]); wall(q[2],U,[]); wall(q[1],U,[O(28.7-26.2,29.6-26.2,5.81,6.71,fr='Frame_White',sh='Shutter_Green')])
    prism('Concrete',off(P,.02),zf,zf+.18); prism('Concrete',off(Q,.03),zf-.004,zf+.175); prism('Concrete',off(P,.05),t,7.9); prism('Concrete',off(Q,.05),t+.002,7.885)
    for yy in(26.4,29.7): F((14.2,yy),(14.7,yy)).box('Concrete',0,.45,-.16,0,zf-.2,zf)
    for i,f in enumerate(r): h=.35 if i==2 else .65; f.box(W,0,f.L-.121,-.12,0,7.9,7.9+h); f.box('Concrete_Sill',0,f.L-.121,-.14,.03,7.9+h,7.95+h)   # lower on the north side, under the roof edge of S1_E1
    meter(r[1],2.35,3.1,4.7); pipe(r[1],.15,2.0,7.8); tank(11,29,7.9); clothes((13.9,25.9),(13.9,30.0),9.7,2)
    for yy in(25.9,30.0): cyl('Metal_Dark',13.9,yy,7.9,9.75,.025,n=8)
    # S1_C4: narrow end of the block beside the passage gate, faded pink, unfinished roof
    HN[0]='S1_C4'; P=[(16.7,31.1),(21.15,31.1),(21.15,36.92),(19.5,36.92),(16.7,33.3)]; r=ring(P); zf=5.3; t=8.25; K='PlasterInc_Pink'
    for i,f in enumerate(r):
        ops=[]
        if i==4: ops=[O(33.3-32.7,33.3-31.8,3.41,4.31,gr=1,fr='Frame_White'),O(33.3-32.7,33.3-31.8,6.11,7.01,fr='Frame_White',sh='Shutter_White')]
        if i==3: s=fit(f,(17.04,33.75),(17.62,34.48)); c=sum(s)/2; e=sum(fit(f,(18.57,35.72),(19.08,36.38)))/2; ops=[O(c-.45,c+.45,3.66,4.56,gr=1,fr='Frame_White'),O(c-.45,c+.45,6.36,7.26,fr='Frame_White'),O(e-.4,e+.4,3.01,4.99,k='door',m='Door_Metal_Grey',fr='Door_Metal_Grey'),O(e-.45,e+.45,6.69,7.59,fr='Frame_White')]
        if i==2: ops=[O(21.15-20.8,21.15-19.9,4.2,5.1,gr=1),O(21.15-20.8,21.15-19.9,6.9,7.8)]
        if i==1: ops=[O(v-31.1,v+.9-31.1,6.9,7.8) for v in(31.75,33.55,35.35)]
        wall(f,[(-.5,3.25,'Render_Splash'),(3.25,zf,K),(zf+.15,t,K)],ops)
    prism('Concrete',off(P,.03),zf,zf+.15); prism('Concrete',off(P,.06),t,8.4); pipe(r[4],1.95,2.6,8.3); tank(19.9,33.2,8.4)
    for x,yy in((16.95,31.35),(16.95,33.2),(19.4,36.5),(20.9,36.6)): bars(x,yy,8.4)
    # wires, high above the lane
    for p,q,s in(((16.9,19.4,6.9),(14.98,18.8,6.9),.12),((16.85,23.0,7.2),(15.0,22.5,6.8),.15),((15.0,22.6,6.9),(14.68,26.4,7.4),.2),((14.7,29.6,7.5),(16.72,32.9,7.9),.25),((16.8,30.6,7.9),(14.7,28.0,7.4),.2)): cable(p,q,s)
NEW=re.compile(r'S1_(A1|A2|D0|D1|C4)(_Openings)?$|S1_Projection_S1_(A2|D1)$'); TER=[]
MP={'ConcreteSill':'Concrete_Sill','DoorWood':'Door_Wood','SheetRust':'Corrugated','Lane_Corner':'LaneDone','Lane_Low':'LaneLowDone','PlasterCrack':'Grille','Lane_Wedge':'Ground','C02_Plinth':'Plinth','C02_PlasterOld_Ochre':'PlasterOld_Ochre','Wall_DullBrownBrick':'Brick','Stair_NearWhite':'StairWorn','Iron_Rust':'Iron_Rust','Bars_NearBlack':'Grille'}
def name(m): m=re.sub(r'^(M_B2_|M_S1_|NEW_)','',m); m=re.sub('_Low$','',m) if m!='Lane_Low' else m; m=MP.get(m,m); return m.replace('DoorMetal','Door_Metal')
def grab():
    for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
        p,o,n=r[0],int(r[3]),int(r[4]); k=p.split('/')[-1]
        if not n or r[1]!='1' or r[8]!='1' or re.search('S1_Later|Player|Mannequin|Figure|Foliage|S1_Age3|Spot|Mannequin',p): continue
        t=T[o:o+n].astype(float); lab=np.concatenate([[name(z.split(':',1)[1])]*int(z.split(':',1)[0]) for z in r[6].split(';') if ':' in z])
        if k.startswith('TERRAIN'): lab=np.array(['Ground']*n); TER.append(t)
        if k.startswith('S1_LaneWall') or k.startswith('S1_Joint') and lab[0]=='LightGrey': lab=np.array(['Concrete']*n) if AFTER else lab
        if k.startswith(('NEW_W1_','NEW_W2_')) and not AFTER: lab=np.array([str(q)+('_was' if str(q).startswith('Plaster') else '') for q in lab])
        if k in('S1_Lane_Stair','S1_LaneLow_Stair'):
            if CHG: continue
            lab=np.array(['StairWorn']*n)
        if CHG:
            if k in('S5A_B02_Walls','S5A_B02_Roof'): lab=np.array(['Render_Grey' if q=='Brick' else q for q in lab])
            if k=='S1_D1_Walls': lab=np.array(['PlasterOld_Coral' if q=='Brick' else q for q in lab])
            if k.startswith(('TERRAIN','S1_Lane','S1_LaneLow')) and 'Weeds' not in k and 'Wires' not in k:
                q=t.reshape(-1,3).copy(); a=in1(q)|in2(q); q[a,2]-=.35; t=q.reshape(-1,3,3)
        for m in np.unique(lab): add(str(m),t[lab==m])
FT,HD=np.array([14.8,33.3]),np.array([12.3,36.0]); RN=np.linalg.norm(HD-FT); DR=(HD-FT)/RN; SD=np.array([DR[1],-DR[0]])
WL=lambda t:np.interp(t,[.494,3.33],[-1.86,-1.686]); WR=1.27     # the two house walls, measured across the stair
def in2(q): d=q[:,:2]-FT; t,p=d@DR,d@SD; return (t>.06)&(t<RN+.35)&(p>np.where(t<.5,-1.80,WL(t)-.25))&(p<np.where(t<.25,1.2,WR+.25))&(q[:,2]<4.6)
X0_,TR_=19.15,.32; HX=X0_+6*TR_
def in1(q): x,y,z_=q.T; return (x>X0_+.05)&(x<22.5)&(y<19.2)&(y>np.where(x<20.2,16.3,15.68))&(z_<2.6)&(z_>.5)
def upper():    # white surround for the window of the painted upper floor, like the ones below
    f=F((15.0,18.6),(15.0,22.8)); a,b,c,d=1.25,2.15,5.21,6.11; w=.09
    for q in((a-w,a,c-w,d+w),(b,b+w,c-w,d+w),(a,b,d,d+w)): f.box('White_Trim',q[0],q[1],-.01,.012,q[2],q[3])
grab(); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]

def sm(a,b,x): v=np.clip((x-a)/(b-a),0,1); return v*v*(3-2*v)
def n1(x,seed,f=1.):    # smooth 1-D noise, about -1..1
    r=np.random.default_rng(seed).uniform(-1,1,4096); x=np.asarray(x)*f+777.3; i=np.floor(x).astype(int); u=x-i; u=u*u*(3-2*u); return r[i%4096]*(1-u)+r[(i+1)%4096]*u
def fb(x,seed,f): return n1(x,seed,f)*.55+n1(x,seed+1,f*2.3)*.3+n1(x,seed+2,f*5.1)*.15
def tuft(P,seed,n=16,h=.16):
    r=np.random.default_rng(seed)
    for _ in range(n):
        a=r.uniform(0,6.28); d=np.array([math.cos(a),math.sin(a),0]); q=np.array(P)+d*r.uniform(0,.045); L=h*r.uniform(.45,1.2); w=np.array([-d[1],d[0],0])*r.uniform(.003,.007); m=q+d*L*.25+[0,0,L*.65]; e=q+d*L*.7+[0,0,L*.8]
        add('Weed',[(q-w,q+w,m+w*.8),(q-w,m+w*.8,m-w*.8),(m-w*.8,m+w*.8,e)])
def worn(at,lo,hi,noses,end,z0,rise,seed,chips,big,foot):
    """at(t,p)->xy; lo/hi(t): the walls; noses: t of every riser; one strip of points per step"""
    rg=np.random.default_rng(seed); K=np.r_[0,.004,.012,.024,.038,.055,.075,.10,.13,.17,.22,.28,.36,.46,.58,.70,.82,.92,1.]; N=len(noses); U=np.linspace(0,1,270); G=[]
    nose=lambda i,p:noses[i]+.012*fb(p,seed+i*7,1.7)+.004*n1(p,seed+i*7+5,14)
    for i in range(N):
        t0=noses[i]; t1=noses[i+1] if i+1<N else end; a,b=lo(t0),hi(t0); p=a+(b-a)*U; w=b-a; base=z0+rise*i; top=base+rise
        D=np.full(p.shape,.012+.0)+.010*np.abs(fb(p,seed+i+90,6)); H=.010+.012*np.abs(fb(p,seed+i+120,5)); C=np.zeros(p.shape)
        L=[(rg.uniform(a,b),rg.uniform(.05,.20),rg.uniform(.04,.10),rg.uniform(.03,.075)) for _ in range(chips+rg.integers(0,3))]+[(a+w*c,wd,d,h) for j,c,wd,d,h in big if j==i]; BRK.extend((NAME[0],i,*q) for q in L)
        for c,wd,d,h in L:
            x=(p-c)/wd+.18*fb(p,int(c*1000)%900+seed,9); e=1-sm(.62,1.0,np.abs(x)); j=1+.35*fb(p,seed+int(c*777)%800,12); D=np.maximum(D,d*e*j); H=np.maximum(H,h*e*j); C=np.maximum(C,e)
        n0=nose(i,p); n2=nose(i+1,p) if i+1<N else np.full(p.shape,t1); tilt=rg.uniform(-.008,.008)*(U-.5)*2; dip=-.014*np.exp(-((U-.5)/.22)**2); rows=[]; ch=[]
        sg=[(0,-.12 if i==0 else -.012)]+[(q,None) for q in(.0,.2,.4,.6,.8)]        # riser, a little uneven
        z_nose=top+tilt-H+.0
        for q,off_ in sg:
            z=base+off_+0*p if off_ is not None else base+(z_nose-base)*q; rows.append((n0+.006*fb(p*1.3+q*3.1,seed+i+300,7)*(q>0)+.01*C*q*n1(p+q*9,seed+i+320,16),z)); ch.append(C*0)
        for k in K:
            t=n0+(n2-n0)*k; dt=t-n0; f=np.clip(1-dt/np.maximum(D,1e-4),0,1); f=np.where(C>.02,f**.45,f); cr=np.zeros(p.shape)
            z=top+tilt+dip*(1-k*.7)-H*f+.0025*n1(p+t*3.3,seed+i+400,22)+C*sm(0,.25,f)*(.011*n1(p+.05*n1(t+p,seed+i+431,31),seed+i+430,27)*n1(t+.04*n1(p,seed+i+432,23),seed+i+433,33)+.006*n1(p*1.7+t*2.1,seed+i+434,61))
            for c in CR[i%len(CR)] if CR else (): cr=np.maximum(cr,1-sm(.003,.010,np.abs(p-(a+w*c)-.05*fb(t*1.+i,seed+int(c*99),6)-.05*k)))
            z=z-.016*cr
            if k==1. and i+1<N: z=z+.012*np.maximum(0,n1(p,seed+i+500,3))    # dirt gathered at the back
            rows.append((t,z)); ch.append(np.where((f>.05)&(C>.25),1.,0.))
        X=np.array([[(*at(tt,pp),zz) for tt,pp,zz in zip(np.broadcast_to(t,p.shape),lo_hi(lo,hi,t,U),z)] for t,z in rows]); m=np.array(ch)
        q0,q1,q2,q3=X[:-1,:-1],X[:-1,1:],X[1:,1:],X[1:,:-1]; Q=np.concatenate([np.stack([q0,q1,q2],-2).reshape(-1,3,3),np.stack([q0,q2,q3],-2).reshape(-1,3,3)]); mk=np.tile(((m[:-1,:-1]+m[1:,1:])>.5).reshape(-1),2)
        nz=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); bad=(nz[:,2]<0); Q[bad]=Q[bad][:,::-1]
        add('StairBroken',Q[~mk]); add('StairChip',Q[mk])
        for s_ in(0,-1):                                                  # closed ends
            e=X[:,s_]; e2=e.copy(); e2[:,2]=base-.35; add('StairBroken',[x for a_,b_,c_,d_ in zip(e[:-1],e[1:],e2[1:],e2[:-1]) for x in((a_,b_,c_),(a_,c_,d_))])
        # crumbs below the broken places, grass where step meets riser and wall
        for c,wd,d,h in L:
            for _ in range(int(3+wd*30)):
                pp=c+rg.normal(0,wd*.8); tt=t0-abs(rg.normal(.03,.05)) if i else t0-abs(rg.normal(.05,.07)); pp=min(max(pp,a+.03),b-.03); r_=rg.uniform(.005,.019); o=np.array([*at(tt,pp),(base if i else foot)+r_*.4]); v=rg.normal(0,1,(4,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v=o+v*r_; add('StairChip',[(v[0],v[1],v[2]),(v[0],v[2],v[3]),(v[0],v[3],v[1]),(v[1],v[3],v[2])])
        if i+1<N:
            for side,n in((a+.05,5),(b-.05,4)):
                for _ in range(n):
                    if rg.random()<.62: tuft((*at(t0+(t1-t0)*rg.uniform(.35,.97),side+(rg.uniform(0,.13) if side<(a+b)/2 else -rg.uniform(0,.13))),top-.004),int(rg.integers(1e6)),int(rg.integers(10,26)),rg.uniform(.08,.26))
            for _ in range(2):
                if rg.random()<.45: tuft((*at(t1-.02,rg.uniform(a,b)),top-.004),int(rg.integers(1e6)),9,rg.uniform(.05,.12))
def lo_hi(lo,hi,t,U): a,b=lo(t),hi(t); return a+(b-a)*U
CR=[(.31,),(),(.72,),(.18,),(),(.55,.86),(),(.42,)]
BRK=[]; NAME=['']
def broken_stairs():
    NAME[0]='S1_STAIR_2'
    tr=RN/10; at=lambda t,p:(FT[0]+DR[0]*t+SD[0]*p,FT[1]+DR[1]*t+SD[1]*p)
    worn(at,lambda t:WL(t)-np.where(np.asarray(t)<.494,0,.03),lambda t:WR+0*np.asarray(t),[tr*i for i in range(11)],RN+.55,2.5,(4.3-2.5)/11,11,3,[(0,.84,.36,.21,.125),(0,.12,.17,.13,.09),(1,.40,.20,.15,.10),(2,.93,.26,.20,.13),(3,.22,.34,.22,.13),(5,.66,.28,.19,.12),(6,.10,.22,.18,.12),(8,.40,.36,.18,.12)],2.44)
    NAME[0]='S1_STAIR_1'; worn(lambda t,p:(X0_+t,p),lambda t:np.where(X0_+np.asarray(t)<20.2,16.38,15.65),lambda t:19.0+0*np.asarray(t),[TR_*i for i in range(7)],22.55-X0_,1.35,(2.436-1.35)/7,47,3,[(0,.30,.22,.16,.10),(1,.72,.38,.20,.13),(2,.12,.24,.19,.125),(3,.88,.20,.16,.11),(4,.50,.38,.21,.13),(6,.84,.28,.17,.11)],1.35)
V_=dict(houses=((22.25,17.35,3.45),(14.6,19.1,3.95),64,1.15),stair1=((17.7,17.75,2.4),(22.0,17.15,2.35),62,1.2),stair2=((16.1,30.9,3.4),(13.0,35.3,3.65),66,1.9),stair2_near=((14.05,31.75,3.35),(13.75,34.0,2.85),58,1.9))
if CHG: broken_stairs(); upper()
if EXPORT:
    rd=lambda v:[round(float(x),3) for x in v]; r2=RN/10
    def stair(i,noses,at,lo,hi,z0,rise,land,old,note):
        B=[b for b in BRK if b[0]==i]; return dict(id=i,replaces=old,risers=len(noses),rise_m=round(rise,4),foot_ground_z=z0,note=note,
            steps=[dict(n=k+1,top_z=round(z0+rise*(k+1),3),front_edge_xy=[rd(at(t,lo(t))),rd(at(t,hi(t)))]) for k,t in enumerate(noses)],landing_far_edge_xy=[rd(at(land,lo(land))),rd(at(land,hi(land)))],
            broken_places=[dict(step=k+1,centre_xy=rd(at(noses[k],c)),half_width_m=round(float(w),2),depth_m=round(float(d),3),height_m=round(float(h),3)) for _,k,c,w,d,h in B])
    at2=lambda t,p:tuple(FT+DR*t+SD*p); at1=lambda t,p:(X0_+t,p)
    J=dict(task='A-SCENE1-LANE-02',source='verification/A-SCENE1-ROUTES-01/scripts/look_lane_stairs.py export (approved look, 2026-12-27)',frame='Blender metres: +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y). front_edge_xy: the straight line of a riser from the left wall to the right wall, seen going up for S1_STAIR_2, from S1_A1 to NEW_W1 for S1_STAIR_1.',
        stairs=[stair('S1_STAIR_1',[TR_*k for k in range(7)],at1,lambda t:16.4 if X0_+t<20.2 else 15.65,lambda t:19.0,1.35,(2.436-1.35)/7,22.0-X0_,['S1_STAIR_1','S1_LaneLow_Stair'],'East of x = 20.2 (corner of S1_A1) the steps reach south to y = 15.65, where they meet the sloping ground of the upper street. The landing is flat, reaches the barred passage S1_Closure_l, and joins the paving at x = 22.0. foot_ground_z is the height the ground must have at the first riser; at the walls it now lies up to 0.14 m higher.'),
                stair('S1_STAIR_2',[r2*k for k in range(11)],at2,lambda t:float(WL(t)),lambda t:WR,2.5,(4.3-2.5)/11,RN+.55,['S1_STAIR_2','S1_Lane_Stair'],'The first two steps begin before the corner of S1_E1 at (13.1, 32.4), so their left end stands free. The left end of the last step also stands free, past the corner at (11.3, 34.6). foot_ground_z is the height the ground must have at the first riser; it now lies 0.01 to 0.10 m lower.')],
        views=[dict(name=k,position=v[0],look_at=v[1],vertical_fov_deg=v[2]) for k,v in V_.items()])
    open(OUT+'/lane_stairs.json','w',encoding='utf8',newline='\n').write(re.sub(r'\[\s+([^\[\]{}]*?)\s+\]',lambda m:'['+re.sub(r'\s+',' ',m.group(1))+']',json.dumps(J,indent=1))+'\n'); print('EXPORTED',len(BRK),'broken places'); sys.exit()
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
M=cut(src,"C={'PlasterOld_Sage'","c=bpy.data.cameras.new('c')")
i=M.index("    c=C.get(k); base=None"); j=M.index("\n",i)
M=M[:i]+"""    was=k.endswith('_was'); k=k.replace('_was',''); c=C.get(k); base=None
    def ph(f,sz,nc=False,ox=.37):
        g=PH+f
        if g not in IM: IM[g]=bpy.data.images.load(g); IM[g].colorspace_settings.name='Non-Color' if nc else 'sRGB'
        mp=nd('Mapping'); mp.inputs['Scale'].default_value=(1/sz,1/sz,1); mp.inputs['Location'].default_value=(ox,.21,0); L(uv.outputs[0],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=IM[g]; L(mp.outputs[0],t.inputs[0]); return t.outputs[0]"""+M[j:]
M=rep(M,("    elif pl and c:","""    elif k in('StairBroken','StairChip'):
        def bx(f,sz,nc=False): mp=nd('Mapping'); mp.inputs['Scale'].default_value=(1/sz,)*3; L(geo.outputs['Position'],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=img(f,nc); t.projection='BOX'; t.projection_blend=.25; L(mp.outputs[0],t.inputs[0]); return t.outputs[0]
        if k=='StairChip': base=mix(1.,(.50,.455,.385),bx('T_ConcreteCast_BaseColor',.7),'MULTIPLY'); base=mix(rng(noise(75,2,.5),.52,.60,0,.6),base,(.13,.115,.095)); base=mix(rng(noise(48,2,.5),.60,.66,0,.7),base,(.27,.24,.20)); base=mix(rng(noise(2.3,7,.7),.45,.62,0,.6),base,(.085,.075,.055)); base=dirt(base,.95,dist=.14)
        else:
            base=mix(1.,(.62,.585,.52),bx('T_ConcreteCast_BaseColor',1.7),'MULTIPLY'); base=mix(rng(noise(1.3,8,.65),.44,.62,0,.8),base,(.075,.066,.052)); base=mix(rng(noise(3.1,7,.7),.56,.62,0,.45),base,(.30,.285,.25)); base=mix(rng(noise(40,3,.6),.55,.72,0,.4),base,(.05,.045,.038))
            ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.22; g_=N.new('ShaderNodeMath'); g_.operation='MULTIPLY'; L(rng(ao.outputs['AO'],.93,.62),g_.inputs[0]); L(rng(noise(1.9,8,.7),.40,.56),g_.inputs[1]); base=dirt(base,.95,dist=.25); base=mix(g_.outputs[0],base,mix(rng(noise(30,3,.6),.35,.7),(.045,.062,.018),(.12,.135,.045)))
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.02; L(noise(26,7,.75),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    elif k=='LaneDone':
        im_=bpy.data.images.load(LT); im_.alpha_mode='CHANNEL_PACKED'; t=N.new('ShaderNodeTexImage'); t.image=im_; t.extension='EXTEND'; mp=nd('Mapping'); sx,sy=im_.size[0]*.005,15.6; mp.inputs['Location'].default_value=(-(15.6-sx)/sx,-32.4/sy,0); mp.inputs['Scale'].default_value=(1/sx,1/sy,1); L(geo.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); base=mix(1.,t.outputs[0],(.77,.66,.64),'MULTIPLY')
    elif k=='LaneLowDone':
        im_=bpy.data.images.load(LT2); im_.alpha_mode='CHANNEL_PACKED'; t=N.new('ShaderNodeTexImage'); t.image=im_; t.extension='EXTEND'; mp=nd('Mapping'); sx,sy=6.7,21.2; mp.inputs['Location'].default_value=(-13.0/sx,-15.4/sy,0); mp.inputs['Scale'].default_value=(1/sx,1/sy,1); L(geo.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); base=mix(1.,t.outputs[0],(.77,.66,.64),'MULTIPLY')
    elif pl and c and not was:
        paint=mix(1.,ph('diff_2k.jpg',2.),tuple(x/m_ for x,m_ in zip(c,MEAN)),'MULTIPLY'); base=paint
        base=mix(rng(noise(.45),.4,.68,0,.35),base,tuple(min(1,x*.8+.14) for x in c))
        base=mix(rng(noise(3.2,5,.65,(1,1,.07)),.54,.78,0,.45),base,tuple(x*.42 for x in c)); ht=None
        if not k.startswith('Render'):
            lim=dict(PlasterInc=.60,Dado=.655).get(k.split('_')[0],.635); q=noise(.85,9,.62); e=N.new('ShaderNodeMath'); e.operation='MULTIPLY_ADD'; L(noise(9,3,.6),e.inputs[0]); e.inputs[1].default_value=.05; L(q,e.inputs[2]); q2=e.outputs[0]
            g1,g2=rng(q2,lim,lim+.002),rng(q2,lim+.007,lim+.009); under=mix(1.,ph('diff_2k.jpg',.9,ox=.1),tuple(x/m_ for x,m_ in zip((.33,.32,.30),MEAN)),'MULTIPLY'); base=mix(g1,base,under); base=mix(g2,base,mix(.85,(.30,.28,.25),tex('T_BrickCeramic_BaseColor',1.2)))
            s_=N.new('ShaderNodeMath'); s_.operation='ADD'; L(g1,s_.inputs[0]); L(g2,s_.inputs[1]); ht=s_.outputs[0]
        elif k=='Render_Splash': base=mix(rng(noise(1.1,9,.65),.60,.61),base,tex('T_BrickCeramic_BaseColor',1.2))
        base=dirt(base); n_=N.new('ShaderNodeNormalMap'); n_.uv_map='UV'; n_.inputs[0].default_value=1.2; L(ph('nor_gl_2k.jpg',2.,True),n_.inputs[1]); L(ph('rough_2k.jpg',2.,True),b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.3
        if ht: bp=N.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Distance'].default_value=.012; L(ht,bp.inputs['Height']); L(n_.outputs[0],bp.inputs['Normal']); L(bp.outputs[0],b.inputs['Normal'])
        else: L(n_.outputs[0],b.inputs['Normal'])
    elif pl and c:"""))
exec(M[:M.index("IM={}")])
C.update(PlasterOld_BlueDeep=(.29,.42,.55),Dado_Navy=(.12,.18,.27),Dado_Maroon=(.33,.13,.10),Dado_Green=(.20,.31,.23),PlasterInc_Pink=(.70,.50,.45),PlasterOld_Coral=(.66,.38,.28)); COL.update(LightGrey=(.45,.43,.4)) if 'COL' in globals() else None
COL={**eval(cut(src,"COL={'Weed'","\n")[4:]),'LightGrey':(.45,.43,.4),'Dark':(.03,.03,.035),'Brick_Red':(.4,.18,.1),'White':(.7,.66,.58)}
_i=bpy.data.images.load(PH+'diff_2k.jpg'); q=np.empty(_i.size[0]*_i.size[1]*4,'f4'); _i.pixels.foreach_get(q); q=q.reshape(-1,4)[::97,:3]; MEAN=(((q+.055)/1.055)**2.4).mean(0) if q.mean()>.35 else q.mean(0); print('photo mean',MEAN)
exec(M[M.index("IM={}"):])
w.node_tree.nodes['Background'].inputs[1].default_value=.75
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.clip_start=.05; c.clip_end=600
for v in VIEWS:
    e,t,fov,ex=V_[v]; c.angle=math.radians(fov); co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.view_settings.exposure=ex; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93; sc.render.filepath=f'{OUT}/{v}_{MODE}.jpg'; bpy.ops.render.render(write_still=True)
print('NOLOOK',[k for k in by if k not in C and k not in COL][:80])
