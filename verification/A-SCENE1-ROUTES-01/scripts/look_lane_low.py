# Approved look of the lower narrow lane of Scene 1 (Owner, 2026-12-27). Reads the geometry dump of the fourth test corner (read-only), dresses S1_A1, S1_D0, S1_D1, S1_A2, S1_C4,
# gives NEW_W1 and NEW_W2 the photo plaster, and paints the lane. A drawing, not a production asset: its boxes overlap and touch.
# blender -b --factory-startup --python look_lane_low.py -- <out> <before|after> start,lane,back,end,over [fast]     renders
# blender -b --factory-startup --python look_lane_low.py -- <out> after export                                      writes lane_low_layout.json
import bpy,sys,csv,math,json,collections,re,numpy as np
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; OUT,MODE,VIEWS=a[0],a[1],a[2].split(','); FAST='fast' in a; AFTER=MODE=='after'; GREY=False; REC=[]; HN=[None]
S='C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/'; D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-corner-04/work/corner/'; TX='C:/Users/erlik/Desktop/Favela-gang/blend/approved/textures/'
C4='C:/Users/erlik/Desktop/archer/Favela-gang-a-scene1-corner-04/unity/FavelaURPTest/Assets/Favela/Textures/Scene1/'; PH=C4+'painted_plaster_wall_'; LT=C4+'T_S1_Lane_BaseSmooth.png'; EXPORT=VIEWS==['export']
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
MP={'ConcreteSill':'Concrete_Sill','DoorWood':'Door_Wood','SheetRust':'Corrugated','Lane_Corner':'LaneDone','Lane_Wedge':'Ground','C02_Plinth':'Plinth','C02_PlasterOld_Ochre':'PlasterOld_Ochre','Wall_DullBrownBrick':'Brick','Stair_NearWhite':'StairWorn','Iron_Rust':'Iron_Rust','Bars_NearBlack':'Grille'}
def name(m): m=re.sub(r'^(M_B2_|M_S1_|NEW_)','',m); m=MP.get(m,m); return m.replace('DoorMetal','Door_Metal')
def grab():
    for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
        p,o,n=r[0],int(r[3]),int(r[4]); k=p.split('/')[-1]
        if not n or r[1]!='1' or r[8]!='1' or re.search('S1_Later|Player|Mannequin|Figure|Foliage|S1_Age3|Spot|_Cracks',p): continue
        if AFTER and NEW.match(k): continue
        t=T[o:o+n].astype(float); lab=np.concatenate([[name(z.split(':',1)[1])]*int(z.split(':',1)[0]) for z in r[6].split(';') if ':' in z])
        if k.startswith('TERRAIN'): lab=np.array(['Ground']*n); TER.append(t)
        if k.startswith('S1_LaneWall') or k.startswith('S1_Joint') and lab[0]=='LightGrey': lab=np.array(['Concrete']*n) if AFTER else lab
        if k.startswith(('NEW_W1_','NEW_W2_')) and not AFTER: lab=np.array([str(q)+('_was' if str(q).startswith('Plaster') else '') for q in lab])
        for m in np.unique(lab): add(str(m),t[lab==m])
grab(); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
if AFTER:
    houses()
    R=rep(road,("X0,X1,Y0,Y1=8.0,15.6,32.4,48.0","X0,X1,Y0,Y1=13.0,19.7,15.4,36.6"),("q=gy+w1*.95+wf*.10+(gx-10.4)*.22","q=gy+w1*.95+wf*.10+(gx-15.5)*.22"),("path=10.45+.42*np.sin((gy-36)*.85)","path=15.6+.38*np.sin((gy-36)*.85)"),
        ("rough=np.clip(.92-.42*damp,0,1)*(1-pud)+.035*pud","rough=np.clip(.92-.14*damp,0,1)"),("ww=w*(.45+1.1*r.random())","ww=w*(.45+1.1*r.random())*tap.pop(0)"),("    for a,b in zip(P,P[1:]):\n        i0","    n_=len(P)-1; tap=[min(1,.12+5*i/n_,.12+5*(n_-1-i)/n_) for i in range(n_)]\n    for a,b in zip(P,P[1:]):\n        i0"),("by['StairWorn']=by.pop('Stair_NearWhite',[])",""))
    def sw(s,a,b,new): i=s.index(a)+len(a); return s[:i]+new+s[s.index(b,i):]
    R=sw(R,"\nwalls=","\nwm=","[[(15.9,12.6),(20.2,12.6),(20.2,16.4),(15.9,16.4)],[(11.6,13.4),(14.3,13.4),(14.3,17),(11.6,17)],[(11.9,17),(14.5,17),(14.5,23.6),(12.8,23.6),(13.5,22.3)],[(9.4,25.4),(14.2,25.4),(14.2,30.4),(9.4,30.4)],[(16.7,31.1),(21.15,31.1),(21.15,36.92),(19.5,36.92),(16.7,33.3)],[(16.9,19),(21.2,19),(21.2,25),(16.9,25)],[(16.8,25),(21.2,25),(21.2,31.1),(16.8,31.1)],[(9.6,30.4),(12.7,30.4),(13.1,32.4),(11.3,34.6),(9.9,34.2)],[(15.6,34.3),(18.9,38.6),(15.6,38)]]")
    R=sw(R,"\ncuts=","; q=","[(17.9,.53,.5,.0),(20.6,.45,.8,.010),(23.4,.55,.4,-.008),(25.9,.46,.9,.012),(28.7,.52,.5,-.006),(31.4,.45,.7,.008),(34.0,.53,.5,0)]")
    R=sw(R,"for cx,cy,rx,ry,an,t,wa,k in",":","((17.6,17.7,.75,.42,.1,.61,.2,1),(15.5,19.4,.55,.48,.4,.38,.6,2),(16.0,21.9,.45,.95,.1,.61,.4,3),(15.1,24.3,.55,.6,-.2,.40,.5,4),(15.9,26.9,.5,.42,.3,.62,.3,5),(15.1,29.3,.42,.85,.1,.41,.4,6),(16.0,31.7,.5,.4,.6,.60,.3,7))")
    R=sw(R,"for cx,cy,rx,ry,an,k in","\n    b=blob(cx,cy,rx,ry,an,1.9","((18.7,17.3,.5,.28,.2,1),(16.2,18.6,.62,.34,.5,2),(15.0,21.2,.26,.7,.05,3),(16.3,24.2,.32,.62,-.1,4),(14.9,27.2,.3,.55,.1,5),(16.1,29.2,.36,.6,-.1,6),(15.3,31.0,.6,.34,.3,7)):")
    R=sw(R,"\ncr=","*(1-brk*.8)","np.maximum.reduce([crack([(17.9,17.2),(16.6,17.9),(15.9,19.0),(15.7,20.9)],.0048,1),crack([(15.9,19.0),(15.1,19.6),(14.6,19.7)],.0045,2),crack([(15.4,22.6),(15.75,24.3),(15.4,25.9),(15.6,27.8)],.0055,3),crack([(15.75,24.3),(16.8,24.9)],.004,4),crack([(15.5,29.6),(15.8,31.0),(15.6,32.3)],.005,5)])")
    R=sw(R,"for cx,cy,rx,ry,an,k in((10.25,38.5","\n","(0,):\n    break") if False else R
    i=R.index("for cx,cy,rx,ry,an,k in((10.25,38.5"); j=R.index("h=h*(1-pud*.97)",i); R=R[:i]+R[j:]
    i=R.index("V=np.stack([hx,hy,z],-1)"); j=R.index("\n",i); R=R[:i]+"z=z+.012; V=np.stack([hx,hy,z],-1); a,b,c,d=V[:-1,:-1],V[:-1,1:],V[1:,1:],V[1:,:-1]; q_=np.concatenate([np.stack([a,b,c],-2).reshape(-1,3,3),np.stack([a,c,d],-2).reshape(-1,3,3)]); q_=q_[~((q_[...,1].max(1)>32.4)&(q_[...,0].min(1)<15.6))]; q_=q_[np.ptp(q_[...,2],axis=1)<.12]; add('RoadWorn',q_)"+R[j:]
    R=sw(R,"spots_=","\n","[(14.55,y) for y in(17.3,19.5,21.0,21.3,23.2,23.5)]+[(16.86,y) for y in(19.2,21.6,22.6,24.9,25.1,27.4,29.3,30.9)]+[(14.25,y) for y in(25.5,27.6,28.3,30.2)]+[(16.66,y) for y in(31.4,32.2,33.1)]+[(x,16.45) for x in(16.1,18.0,18.9)]")
    PAINT={k:R[R.index(a)+len(a):R.index(b,R.index(a))] for k,a,b in(('pours_y_tone_warm_level','\ncuts=','; q='),('patches_x_y_rx_ry_angle_tone_warm_seed','for cx,cy,rx,ry,an,t,wa,k in',':\n'),('broken_x_y_rx_ry_angle_seed','for cx,cy,rx,ry,an,k in',':\n'),('cracks_points_width_seed','\ncr=','*(1-brk*.8)'))}
    exec(R)
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
M=cut(src,"C={'PlasterOld_Sage'","c=bpy.data.cameras.new('c')")
i=M.index("    c=C.get(k); base=None"); j=M.index("\n",i)
M=M[:i]+"""    was=k.endswith('_was'); k=k.replace('_was',''); c=C.get(k); base=None
    def ph(f,sz,nc=False,ox=.37):
        g=PH+f
        if g not in IM: IM[g]=bpy.data.images.load(g); IM[g].colorspace_settings.name='Non-Color' if nc else 'sRGB'
        mp=nd('Mapping'); mp.inputs['Scale'].default_value=(1/sz,1/sz,1); mp.inputs['Location'].default_value=(ox,.21,0); L(uv.outputs[0],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=IM[g]; L(mp.outputs[0],t.inputs[0]); return t.outputs[0]"""+M[j:]
M=rep(M,("    elif pl and c:","""    elif k=='LaneDone':
        im_=bpy.data.images.load(LT); im_.alpha_mode='CHANNEL_PACKED'; t=N.new('ShaderNodeTexImage'); t.image=im_; t.extension='EXTEND'; mp=nd('Mapping'); sx,sy=im_.size[0]*.005,15.6; mp.inputs['Location'].default_value=(-(15.6-sx)/sx,-32.4/sy,0); mp.inputs['Scale'].default_value=(1/sx,1/sy,1); L(geo.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); base=mix(1.,t.outputs[0],(.77,.66,.64),'MULTIPLY')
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
V_=dict(lane=((15.75,18.9,2.85),(15.45,28,3.15),64,1.85),start=((20.2,17.35,3.0),(14.8,18.6,2.75),66,1.75),back=((15.5,31.2,3.7),(15.55,22,3.0),62,1.85),end=((15.2,28.2,3.45),(16.7,34.6,4.05),62,1.75),over=((3.5,12.5,21.5),(15.8,24.8,2.8),38,.35))
if EXPORT:
    ML=json.load(open('C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-MOCKUP-09/data/mockup_layout.json',encoding='utf8')); B_={b['id']:b for b in ML['new_buildings']}; HS=[]
    for h in('S1_A1','S1_D0','S1_D1','S1_A2','S1_C4'): b=B_[h]; HS.append(dict(id=h,polygon_xy=b['polygon_xy'],base_z=b['base_z'],height_m=b['height_m'],top_z=round(b['base_z']+b['height_m'],3),walls=[{k:v for k,v in w.items() if k!='house'} for w in REC if w['house']==h]))
    used={b['look'] for h in HS for w in h['walls'] for b in w['bands']}|{o[k] for h in HS for w in h['walls'] for o in w['openings'] for k in('m','fr','sh','surr') if k in o}
    J=dict(task='A-SCENE1-LANE-01',source='verification/A-SCENE1-ROUTES-01/scripts/look_lane_low.py export (approved look, 2026-12-27)',frame='Blender metres: +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y). Polygons counter-clockwise. s runs from wall_from to wall_to, outward is to the right of that direction. Openings: s and z ranges in metres; k door or window, m leaf, fr frame, gr grille, sh shutters, surr surround, aw awning.',
        houses=HS,existing_houses=[dict(id='NEW_W1',lane_wall_x=16.9,y=[19.0,25.0],slots={'M_B2_PlasterInc_Sage':'PlasterInc_Sage'}),dict(id='NEW_W2',lane_wall_x=16.8,y=[25.0,31.0],slots={'M_B2_PlasterInc_Ochre':'PlasterInc_Ochre','M_B2_PlasterOld_Ochre':'PlasterOld_Ochre'})],
        looks_linear_rgb={k:C.get(k) for k in sorted(used|{'PlasterInc_Sage','PlasterInc_Ochre','PlasterOld_Ochre','Meter','PVC','Tank_Blue','Rebar','Cable','Metal_Dark'})},
        lane=dict(rect_xy=[X0,Y0,X1,Y1],without_rect_xy=[8.0,32.4,15.6,48.0],relief_m=[round(float(hh.min()),3),round(float(hh.max()),3)],paint={k:(eval(v) if 'crack' not in k else eval('['+re.sub(r'\bcrack\(','(',v[v.index('[')+1:v.rindex(']')])+']')) for k,v in PAINT.items()}),
        views=[dict(name=k,position=v[0],look_at=v[1],vertical_fov_deg=v[2]) for k,v in V_.items()])
    open(OUT+'/lane_low_layout.json','w',encoding='utf8',newline='\n').write(re.sub(r'\[\s+([^\[\]{}]*?)\s+\]',lambda m:'['+re.sub(r'\s+',' ',m.group(1))+']',json.dumps(J,indent=1))+'\n'); np.savez(OUT+'/_lane.npz',z=z,hx=hx,hy=hy,hh=hh); print('EXPORTED',len(HS),'houses',sum(len(w['openings']) for h in HS for w in h['walls']),'openings'); sys.exit()
exec(M[M.index("IM={}"):])
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.clip_start=.05; c.clip_end=600
for v in VIEWS:
    e,t,fov,ex=V_[v]; c.angle=math.radians(fov); co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.view_settings.exposure=ex; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93; sc.render.filepath=f'{OUT}/{v}_{MODE}.jpg'; bpy.ops.render.render(write_still=True)
print('NOLOOK',[k for k in by if k not in C and k not in COL][:80])
