# the proposal itself: market, seven houses, closures, earth lot. Loaded by look_lot.py in "after" mode.
import re,math,numpy as np
LOTCOL.update(PlasterOld_LotBlue=(.33,.43,.60),PlasterOld_LotCream=(.80,.73,.58),Dado_LotRed=(.46,.12,.08),PlasterOld_LotRose=(.68,.42,.38),PlasterOld_LotLime=(.62,.66,.44),PlasterOld_LotTerra=(.70,.37,.20),PlasterOld_LotMint=(.42,.62,.56),PlasterOld_LotMustard=(.72,.52,.20),Dado_LotBrown=(.30,.17,.11),
  Plastic_Red=(.55,.05,.04),Plastic_Blue=(.05,.14,.45),TreeLeaf=(.12,.28,.07),Fabric_Yellow=(.80,.52,.06),Wood=(.36,.23,.13),Wood_Mercadinho=(.36,.23,.13),Furniture=(.30,.20,.13),Orange=(.80,.27,.03),Tomato=(.60,.06,.03),Banana=(.75,.55,.08),Ball=(.78,.75,.68),Brick_Goal=(.42,.15,.08),Wall_Shop=(.50,.47,.38),Floor_Shop=(.42,.38,.32),Shutter_LotRed=(.42,.13,.10),Shutter_LotGrey=(.42,.42,.40),Gas_Blue=(.10,.22,.42),Gas_Grey=(.42,.42,.40),Crate_Red=(.50,.06,.05),Crate_Yellow=(.75,.50,.06),Rubber_Black=(.03,.03,.03),Plastic_OffWhite=(.7,.68,.62))
LGONE=re.compile(r'S1_(mkt|N2|A4|F1|F23|F4|F5|F6|F7|G1|G2)(_Openings|_shopfront|_window_to_lot)?$|S1_LotSurface$|S1_Closure_h_Bars$|S1_Joint_N2_BLD004$'); SHOP={}; TERL=[]
def LOTHOOK(k,t,lab):
    if LGONE.match(k): return t[:0],lab[:0]
    if k.startswith('TERRAIN'): TERL.append(t)
    m=re.match('BLD_M1_Mercadinho_Int_(Coolers|Counter|CounterShelf|EastShelf|Gondola_A|Gondola_B)$',k)
    if m:      # the approved shop interior, turned by 180 degrees into the new shell, which has the same size
        q=t.reshape(-1,3).copy(); q[:,0]=70.4-q[:,0]; q[:,1]=49.2-q[:,1]; q[:,2]+=2.18
        SHOP[k]=(q.reshape(-1,3,3),lab)
    if k in('S1_Closure_e','S1_YardWall'): lab=np.array(['Render_Splash']*len(lab))
    return t,lab
def zg(y): return 3.2+max(0,min(y,43.6)-38)*.0625
def LOTPARTS():
    G=globals(); old=G['opening']
    def opening(f,o,ins,wm):
        if o.get('k')!='hole': return old(f,o,ins,wm)
        a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']
        for s,t in((a-.001,a+.001),(b-.001,b+.001)): f.box('Concrete',s,t,-.2,0,c,d)
        f.box('Concrete',a,b,-.2,0,d-.001,d+.001); f.box('Concrete',a,b,-.2,.0,c-.02,c)
    G['opening']=opening
    r=np.random.default_rng(12)
    FN={}
    def text(f,tx,s,z,h,m,font,n=.007,jit=.012,sp=.10,mir=None):      # hand-painted letters: every letter a little off
        if font not in FN: FN[font]=bpy.data.fonts.load('C:/Windows/Fonts/'+font)
        x=s
        for ch in tx:
            if ch==' ': x+=h*.42; continue
            cu=bpy.data.curves.new('t','FONT'); cu.body=ch; cu.font=FN[font]; cu.size=1; cu.fill_mode='FRONT' if hasattr(cu,'fill_mode') else cu.fill_mode; ob=bpy.data.objects.new('t',cu); sc.collection.objects.link(ob); bpy.context.view_layer.update(); me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); V=np.array([v.co[:2] for v in me.vertices]); I=[t.vertices[:] for t in me.loop_triangles]
            k=h/CAP(font); V=V*k; V[:,0]-=V[:,0].min(); w=V[:,0].max(); a=float(r.normal(0,.014)); dz=float(r.normal(0,jit*h)); sc_=1+float(r.normal(0,.012)); P=V*sc_; P=P@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
            add(m,[[f.w(x+P[i][0],n,z+dz+P[i][1]) for i in t] for t in I]); bpy.data.objects.remove(ob); x+=w+h*sp
        return x
    def CAP(font): return {'ariblk.ttf':.716,'impact.ttf':.79,'segoeprb.ttf':.70,'comicbd.ttf':.73}[font]
    def shadowed(f,tx,s,z,h,m1,m2,font): text(f,tx,s+.035*h/.5,z-.035*h/.5,h,m2,font,.005,0); return text(f,tx,s,z,h,m1,font,.009,0)
    def step(f,a,b,z,d=.32,h=.16): f.box('Concrete',a,b,0,d,z-.4,z+h)
    # ------------------------------------------------ the market
    HN[0]='S1_mkt'; P=[(21.15,29.16),(30.85,29.16),(30.85,36.92),(21.15,36.92)]; q=ring(P); L_=[(.2,4.12,'Dado_LotRed'),(4.12,6.72,'PlasterOld_LotCream')]
    for i,f in enumerate(q): wall(f,L_,{1:[O(5.14,7.24,4.06,5.44,k='hole')],2:[O(.75,3.75,3.22,5.62,k='hole'),O(5.15,7.75,3.22,5.62,k='hole')]}.get(i,[]))
    prism('Concrete',off(P,.05),6.72,6.9)
    E,N_=q[1],q[2]
    E.box('PaintBand',0,E.L,0,.004,4.12,4.18); N_.box('PaintBand',0,.75,0,.004,4.12,4.18); N_.box('PaintBand',3.75,5.15,0,.004,4.12,4.18)
    # room behind
    F((21.3,31.7),(30.65,31.7)).box('Wall_Shop',0,9.35,-.02,0,3.2,6.6); add('Floor_Shop',[((21.2,31.6,3.225),(30.8,31.6,3.225),(30.8,36.9,3.225)),((21.2,31.6,3.225),(30.8,36.9,3.225),(21.2,36.9,3.225))]); add('Wall_Shop',[((21.2,31.6,6.6),(30.8,36.9,6.6),(30.8,31.6,6.6)),((21.2,31.6,6.6),(21.2,36.9,6.6),(30.8,36.9,6.6))])
    f=F((30.64,31.7),(30.64,36.9)); wall(f,[(3.2,6.6,'Wall_Shop')],[O(34.3-31.7,36.4-31.7,4.06,5.44,k='hole')])
    for t,lab in SHOP.values():
        for m in np.unique(lab): add(str(m),t[lab==m])
    # shop window: three panes, goods on two boards
    a,b,c,d=5.14,7.24,4.06,5.44
    for z0,z1 in((c,c+.05),(d-.05,d)): E.box('Frame_White',a,b,-.10,-.04,z0,z1)
    for s in(a,a+.68,a+1.37,b-.05): E.box('Frame_White',s,s+.05,-.10,-.04,c,d)
    E.quad('PaneClear',a,b,c,d,-.07); E.box('Concrete_Sill',a-.08,b+.08,-.2,.07,c-.07,c); E.box('Shutter_LotGrey',a-.06,b+.06,.0,.20,d+.02,d+.27)
    cs=['Cloth_Red','Cloth_Yellow','Cloth_Blue','Plastic_Red','TreeLeaf','Cloth_White','Fabric_Yellow','Plastic_Blue','Orange']
    for z in(c+.02,c+.62):
        E.box('Wood',a+.02,b-.02,-.46,-.16,z-.025,z); s=a+.05
        while s<b-.16:
            w=float(r.uniform(.07,.16)); h=float(r.uniform(.13,.36)); m=cs[int(r.integers(9))]; n=int(r.integers(1,4))
            for j in range(n):
                if s+w<b-.04: E.box(m,s,s+w*.92,-.30-float(r.uniform(0,.05)),-.18,z,z+h); E.box('Cloth_White',s+.01,s+w*.92-.01,-.181,-.178,z+h*.35,z+h*.62); s+=w
            s+=.02
    # roll-up shutters
    for a,b,op in((.75,3.75,1),(5.15,7.75,0)):
        N_.box('Shutter_LotGrey',a-.05,b+.05,0,.24,5.62,5.90)
        for s in(a,b-.05): N_.box('Metal_Dark',s,s+.05,-.08,-.02,3.22,5.62)
        z=5.42 if op else 3.24
        while z<5.6: N_.box('Shutter_LotRed',a+.04,b-.04,-.06,-.045,z,z+.085); N_.box('Shutter_LotRed',a+.04,b-.04,-.045,-.030,z+.02,z+.06); z+=.085
        N_.box('Metal_Dark',a+.04,b-.04,-.07,-.02,5.40 if op else 3.22,5.43 if op else 3.27)
    # painted signs
    shadowed(E,'MERCADINHO',.75,5.86,.60,'SignRed','SignBlue','ariblk.ttf'); shadowed(N_,'MERCADINHO',.8,6.06,.46,'SignRed','SignBlue','ariblk.ttf')
    text(E,'ARROZ  FEIJÃO',.75,5.10,.27,'SignBlue','impact.ttf',sp=.14); text(E,'CAFÉ  PÃO',.75,4.70,.27,'SignBlue','impact.ttf',sp=.14); text(E,'GÁS  GELO',.75,4.30,.27,'SignRed','impact.ttf',sp=.14)
    N_.box('SignBoard',4.0,4.92,.0,.022,4.60,5.16); [N_.box('Wood',*v,.0,.032,*w) for v,w in(((3.97,4.0),(4.57,5.19)),((4.92,4.95),(4.57,5.19)),((3.97,4.95),(4.57,4.60)),((3.97,4.95),(5.16,5.19)))]; text(N_,'FIADO',4.20,4.90,.17,'BoardRed','impact.ttf',.026,sp=.16); text(N_,'SÓ AMANHÃ',4.09,4.69,.125,'BoardBlue','impact.ttf',.026,sp=.13)
    def ball(m,p,r_,sq=(1,1,1),N1=10,N2=6):
        u=[[np.array(p)+r_*np.array(sq)*[math.cos(a)*math.sin(b),math.sin(a)*math.sin(b),math.cos(b)] for a in np.linspace(0,2*math.pi,N1+1)] for b in np.linspace(0,math.pi,N2+1)]
        for A_,B_ in zip(u,u[1:]):
            for i in range(N1): add(m,[(A_[i],B_[i],B_[i+1]),(A_[i],B_[i+1],A_[i+1])])
    # fruit crates on a low stand between the two shutters
    for i,(m,rr,sq) in enumerate((('Orange',.042,(1,1,1)),('Tomato',.036,(1,1,.85)),('Banana',.034,(1,2.4,1)))):
        s0=3.98+i*.34
        for a_,b_,n0,n1,z0,z1 in((s0,s0+.32,.05,.07,3.60,3.80),(s0,s0+.32,.47,.49,3.52,3.70),(s0,s0+.015,.05,.49,3.55,3.70),(s0+.305,s0+.32,.05,.49,3.55,3.70),(s0,s0+.32,.05,.49,3.55,3.57)): N_.box('Wood',a_,b_,n0,n1,z0,z1)
        for lay in range(3):
            for x_ in np.arange(s0+.05,s0+.29,rr*2.05):
                for y_ in np.arange(.12 if sq[1]<2 else .165,.425 if sq[1]<2 else .39,rr*2.05*(1 if sq[1]<2 else 2.3)): ball(m,N_.w(x_+float(r.normal(0,.004)),y_+float(r.normal(0,.004)),3.60+lay*rr*1.4+float(r.normal(0,.004))),rr,sq)
    for a_,b_,n0,n1 in((3.98,4.02,.06,.10),(4.94,4.98,.06,.10),(3.98,4.02,.44,.48),(4.94,4.98,.44,.48)): N_.box('Wood',a_,b_,n0,n1,3.2,3.55)
    N_.box('Wood',3.96,5.0,.04,.50,3.51,3.55)
    # roof: waiting for the next floor
    for x,y in((30.55,29.5),(30.55,36.6),(26,36.6),(21.5,36.6),(30.55,33)): bars(x,y,6.9)
    tank(23.6,31.2,6.9); [cyl('Metal_Dark',27.5,30.4,6.9,9.0,.02,n=8),F((27.0,30.4),(28.0,30.4)).box('Metal_Dark',0,1,-.01,.01,8.6,8.62),F((27.1,30.4),(27.9,30.4)).box('Metal_Dark',0,.8,-.01,.01,8.85,8.87)]
    # gas bottles in a cage, drink crates
    f=E; a,b,z=.35,1.55,3.22; f.box('Concrete',a-.05,b+.05,.02,.56,3.1,z+.05)
    for i in range(4):
        x=a+.16+i*.29; p=f.w(x,.29,0); cyl(('Gas_Blue','Gas_Grey')[i%2],p[0],p[1],z+.05,z+.42,.13,n=16); cyl(('Gas_Blue','Gas_Grey')[i%2],p[0],p[1],z+.42,z+.50,.13,.06,n=16); cyl('Metal_Dark',p[0],p[1],z+.50,z+.58,.07,n=10)
    for s in np.linspace(a,b,13): f.box('Grille',s-.006,s+.006,.52,.532,z+.05,z+1.0)
    for s in(a,b): [f.box('Grille',s-.006,s+.006,n,n+.012,z+.05,z+1.0) for n in np.linspace(.04,.5,5)]
    for zz in(z+.07,z+.98): f.box('Metal_Dark',a-.01,b+.01,.515,.54,zz,zz+.03); [f.box('Metal_Dark',s-.012,s+.012,.02,.54,zz,zz+.03) for s in(a,b)]
    def crate(f,s,n,z,m):
        w,dp,h=.40,.30,.27
        for q_ in((s,s+w,n,n+.02),(s,s+w,n+dp-.02,n+dp),(s,s+.02,n,n+dp),(s+w-.02,s+w,n,n+dp)):
            for z0,z1 in((z,z+.07),(z+.11,z+.17),(z+.21,z+h)): f.box(m,*q_,z0,z1)
        f.box(m,s,s+w,n,n+dp,z,z+.02)
        for i in range(4): 
            for j in range(3): p=f.w(s+.07+i*.087,n+.06+j*.087,0); cyl('Glass_Brown',p[0],p[1],z+.02,z+.19,.032,n=8); cyl('Glass_Brown',p[0],p[1],z+.19,z+.29,.013,n=6)
    for i,(s,n,l,m) in enumerate(((1.85,.05,0,'Crate_Red'),(1.86,.06,1,'Crate_Red'),(1.83,.05,2,'Crate_Yellow'),(2.32,.05,0,'Crate_Yellow'),(2.33,.07,1,'Crate_Red'))): crate(E,s,n,3.22+l*.275,m)
    # ------------------------------------------------ S1_F1: three storeys from three decades
    HN[0]='S1_F1'; P=[(31.4,39.4),(34.9,39.4),(34.9,43.),(31.4,43.)]; q=ring(P); B='PlasterOld_LotBlue'; g=zg(39.4)
    for i,f in enumerate(q):
        wall(f,[(.4,g+1.0,'Dado_Navy'),(g+1.0,5.9,B)],[O(.45,1.25,g+.09,g+2.07,k='door',m='Door_Metal_Grey',fr='Door_Metal_Grey',surr='White_Trim'),O(2.05,2.95,4.42,5.32,gr=1,fr='Frame_White',surr='White_Trim')] if i==0 else [])
        wall(f,[(6.05,8.6,'Render_Splash')],[O(.55,1.45,7.0,7.95,fr='Frame_Wood'),O(2.05,2.95,7.0,7.95,fr='Frame_Wood')] if i==0 else [])
        wall(f,[(8.75,11.35,'Brick')],[O(.55,1.45,9.75,10.65,fr='Frame_Wood'),O(2.05,2.95,9.75,10.65,fr='Frame_Wood')] if i==0 else [O(1.3,2.2,9.9,10.7,fr='Frame_Wood')] if i==1 else [])
        for s0 in(0,f.L-.2): f.box('Concrete',s0,s0+.2,-.2,.006,6.05,11.35)
    prism('Concrete',off(P,.03),5.9,6.05); prism('Concrete',off(P,.04),8.6,8.75); prism('Concrete',off(P,.06),11.35,11.5); step(q[0],.35,1.35,g,.30,.08)
    for x,y in((31.6,39.6),(34.7,39.6),(34.7,42.8)): bars(x,y,11.5)
    tank(32.6,41.9,11.5); meter(q[0],1.45,4.6,5.85); pipe(q[0],3.28,3.3,11.3); clothes((32.0,39.55),(34.4,39.55),12.5,4); [cyl('Metal_Dark',x,39.55,11.5,12.6,.022,n=8) for x in(32.0,34.4)]
    # ------------------------------------------------ S1_F23: one block, two families
    HN[0]='S1_F23'; P=[(34.9,40.5),(41.6,40.5),(41.6,43.7),(34.9,43.7)]; q=ring(P); g=zg(40.5); m=3.15; R_='PlasterOld_LotRose'; G_='PlasterOld_LotLime'
    f=q[0]; WL_=[(.4,6.1,R_),(6.25,9.1,R_)]; EL_=[(.4,g+.95,'Dado_LotBrown'),(g+.95,6.1,G_),(6.25,8.75,G_)]
    wall(f,WL_,[O(.55,1.35,g+.09,g+2.07,k='door',m='Door_Wood',fr='Frame_Wood',surr='White_Trim'),O(1.95,2.75,4.55,5.4,gr=1,fr='Frame_White',surr='White_Trim'),O(1.2,2.0,6.30,8.28,k='door',m='Door_Wood',fr='Frame_Wood',surr='White_Trim')],s0=0,s1=m)
    wall(f,EL_,[O(3.7,4.6,4.5,5.4,gr=1,fr='Frame_Alu'),O(5.35,6.15,g+.09,g+2.07,k='door',m='Door_Metal_Green',fr='Door_Metal_Green',aw=1),O(3.7,4.6,7.15,8.05,fr='Frame_Alu',sh='Shutter_White'),O(5.35,6.25,7.15,8.05,fr='Frame_Alu',sh='Shutter_White')],s0=m,s1=f.L)
    wall(q[1],EL_,[O(1.1,1.9,7.15,8.0,fr='Frame_Alu')]); wall(q[2],EL_,[]); wall(q[3],WL_,[])
    prism('Concrete',off(P,.03),6.1,6.25); prism('Concrete',off([(34.9,40.5),(38.05,40.5),(38.05,43.7),(34.9,43.7)],.06),9.1,9.25); prism('Concrete',off([(38.05,40.5),(41.6,40.5),(41.6,43.7),(38.05,43.7)],.055),8.75,8.9)
    step(f,.45,1.45,g,.32,.08); step(f,5.25,6.25,g,.30,.08); f.box('PVC',m-.04,m+.04,.01,.09,3.4,9.05)
    f.box('Concrete',.35,2.85,0,.62,6.10,6.24)      # balcony
    for s in np.arange(.40,2.82,.115): f.box('Grille',s-.007,s+.007,.575,.589,6.24,7.18)
    for n in np.arange(.06,.58,.115): [f.box('Grille',s-.007,s+.007,n-.007,n+.007,6.24,7.18) for s in(.40,2.80)]
    f.box('Metal_Dark',.38,2.82,.565,.60,7.16,7.20); [f.box('Metal_Dark',s-.018,s+.018,0,.6,7.16,7.20) for s in(.40,2.80)]
    clothes((35.32,39.90),(37.68,39.90),7.22+.02,1); meter(f,2.9,4.75,6.05); meter(f,4.85,4.75,6.0)
    A_=[(35.0,40.6),(37.95,40.6),(37.95,43.6),(35.0,43.6)]; H_=lambda p:11.15-.09*(p[0]-35); [cyl('Metal_Dark',x,y,9.25,H_((x,y)),.03,n=8) for x,y in A_]; sheet(A_,H_,o=.2)
    for s0,s1 in((0,2.9),):
        for ff in ring([(38.15,40.5),(41.6,40.5),(41.6,43.7),(38.15,43.7)]): ff.box(G_,0,ff.L-.121,-.12,0,8.9,9.45); ff.box('Concrete_Sill',0,ff.L-.121,-.14,.03,9.45,9.5)
    tank(40.4,42.6,8.9)
    # ------------------------------------------------ S1_F4 and S1_F5: low houses at the back
    HN[0]='S1_F4'; P=[(43.2,43.6),(46.8,43.6),(46.8,47.2),(43.2,47.2)]; q=ring(P); g=3.55; H4=lambda p:6.35+.10*(p[1]-43.6)
    for i,f in enumerate(q): wall(f,[(.4,4.45,'Render_Splash'),(4.45,6.2,'Brick')],[O(.5,1.3,g+.09,g+2.07,k='door',m='Door_Metal_Blue',fr='Door_Metal_Blue'),O(2.0,2.9,4.65,5.5,gr=1,fr='Frame_Wood')] if i==0 else []); upto(f,'Brick',6.2,H4)
    sheet(P,H4,o=.25); step(q[0],.4,1.4,g,.3,.08); meter(q[0],1.5,4.9,6.2)
    HN[0]='S1_F5'; P=[(46.8,42.4),(50.4,42.4),(50.4,46.),(46.8,46.)]; q=ring(P); g=zg(42.4)
    for i,f in enumerate(q): wall(f,[(.4,g+.9,'Dado_LotBrown'),(g+.9,6.7,'PlasterOld_LotMustard')],[O(.55,1.35,g+.09,g+2.07,k='door',m='Door_Wood',fr='Frame_Wood',surr='White_Trim'),O(2.05,2.95,4.5,5.4,gr=1,fr='Frame_White',surr='White_Trim')] if i==0 else [O(1.6,2.5,4.7,5.6,gr=1,fr='Frame_White')] if i==3 else [])
    prism('Concrete',off(P,.06),6.7,6.85); step(q[0],.45,1.45,g,.3,.08); tank(49.2,44.8,6.85); [bars(x,y,6.85) for x,y in((47.0,42.6),(50.2,42.6))]
    HN[0]='S1_F6'; P=[(41.6,49.4),(45.2,49.4),(45.2,53.2),(41.6,53.2)]; q=ring(P)
    for i,f in enumerate(q): wall(f,[(2.3,8.35,'PlasterOld_Turq')],[O(.6,1.5,6.7,7.6,gr=1,fr='Frame_White'),O(2.2,3.1,6.7,7.6,gr=1,fr='Frame_White')] if i==0 else [])
    prism('Concrete',off(P,.06),8.35,8.5); tank(43.6,51.6,8.5)
    # ------------------------------------------------ S1_G1 and S1_G2: seen through the open side in the east
    HN[0]='S1_G1'; P=[(54.6,39.6),(58.4,39.6),(58.4,44.4),(54.6,44.4)]; q=ring(P)
    for i,f in enumerate(q): wall(f,[(.2,8.95,'PlasterInc_Pink')],{3:[O(.75,1.65,5.99,6.89,fr='Frame_White',surr='White_Trim'),O(3.15,4.05,4.47,5.37,gr=1,fr='Frame_White',surr='White_Trim'),O(3.15,4.05,7.17,8.07,fr='Frame_White',surr='White_Trim')],0:[O(.25,1.15,6.9,7.8,fr='Frame_White')]}.get(i,[]))
    prism('Concrete',off(P,.06),8.95,9.1); tank(56.8,42.6,9.1); [bars(x,y,9.1) for x,y in((54.8,39.8),(54.8,44.2))]
    HN[0]='S1_G2'; P=[(54.6,35.2),(58.,35.2),(58.,39.6),(54.6,39.6)]; q=ring(P); HG=lambda p:6.15+.07*(p[0]-54.6)
    for i,f in enumerate(q): wall(f,[(.2,4.3,'Render_Splash'),(4.3,6.0,'Brick')],[O(.65,1.45,3.22,5.2,k='door',m='Door_Metal_Blue',fr='Door_Metal_Blue')] if i==3 else []); upto(f,'Brick',6.,HG)
    sheet(P,HG,o=.2)
    # ------------------------------------------------ S1_F7: mint house east of the lot
    HN[0]='S1_F7'; P=[(46.4,34.6),(50.2,34.6),(50.2,38.6),(46.4,38.6)]; q=ring(P); g=3.2
    for i,f in enumerate(q): wall(f,[(-.1,5.95,'PlasterOld_LotMint')],{3:[O(.75,1.55,g+.09,g+2.07,k='door',m='Door_Metal_Maroon',fr='Door_Metal_Maroon',surr='White_Trim'),O(2.35,3.25,4.25,5.15,gr=1,fr='Frame_White',surr='White_Trim')],2:[O(2.0,2.9,4.3,5.2,gr=1,fr='Frame_White',surr='White_Trim')]}.get(i,[]))
    prism('Concrete',off(P,.06),5.95,6.1); step(q[3],.65,1.65,g,.3,.08); meter(q[3],1.75,4.5,5.9)
    for f in(q[2],q[3]): f.box('PlasterOld_LotMint',0,f.L-.121,-.12,0,6.1,6.5); f.box('Concrete_Sill',0,f.L-.121,-.14,.03,6.5,6.55)
    clothes((46.9,35.0),(46.9,38.2),7.75,0); [cyl('Metal_Dark',46.9,y,6.1,7.8,.025,n=8) for y in(35.0,38.2)]
    # ------------------------------------------------ S1_A4: terracotta below, unfinished above
    HN[0]='S1_A4'; P=[(41.8,26.95),(46.,26.95),(46.,31.6),(41.8,31.6)]; q=ring(P); g=3.2; T_='PlasterOld_LotTerra'
    lo={2:[O(.75,1.55,g+.09,g+2.07,k='door',m='Door_Metal_Green',fr='Door_Metal_Green',surr='White_Trim'),O(2.5,3.4,4.25,5.15,gr=1,fr='Frame_White',surr='White_Trim')],3:[O(1.1,2.0,4.3,5.15,gr=1,fr='Frame_White',surr='White_Trim')]}
    up={2:[O(.75,1.65,6.95,7.8,fr='Frame_Wood'),O(2.5,3.4,6.95,7.8,fr='Frame_Wood')],3:[O(1.1,2.0,6.95,7.8,fr='Frame_Wood')]}
    for i,f in enumerate(q):
        wall(f,[(.2,5.85,T_)],lo.get(i,[])); wall(f,[(6.0,8.35,'Brick')],up.get(i,[])); [f.box('Concrete',s0,s0+.2,-.2,.006,6.0,8.35) for s0 in(0,f.L/2-.1,f.L-.2)]
    prism('Concrete',off(P,.03),5.85,6.0); prism('Concrete',off(P,.06),8.35,8.5); step(q[2],.65,1.65,g,.32,.08); pipe(q[2],3.95,3.2,8.3); meter(q[2],1.75,4.6,5.8); tank(44.9,28.3,8.5); [bars(x,y,8.5) for x,y in((42.0,31.4),(45.8,31.4),(42.0,27.2))]
    # ------------------------------------------------ S1_N2: low cement house with a sheet roof
    HN[0]='S1_N2'; P=[(36.95,25.95),(40.6,25.95),(40.6,28.45),(36.95,28.45)]; q=ring(P); H2=lambda p:5.42+.10*(28.45-p[1])
    for i,f in enumerate(q): wall(f,[(-.6,4.1,'Dado_Turq'),(4.1,5.3,'PlasterOld_White')],[O(.5,1.3,g+.09,g+2.0,k='door',m='Door_Wood',fr='Frame_Wood'),O(2.0,2.9,4.25,5.05,gr=1,fr='Frame_Wood')] if i==2 else []); upto(f,'PlasterOld_White',5.3,H2)
    sheet(P,H2,o=.25); step(q[2],.4,1.4,g,.3,.08); meter(q[2],1.45,4.35,5.3)
    # ------------------------------------------------ closures and the big brick wall
    f=F((41.8,28.32),(40.6,28.32)); L=f.L
    for s in(0,L-.05): f.box('Gate_Rust',s,s+.05,-.025,.025,2.9,5.4)
    for z in(5.05,5.36): f.box('Gate_Rust',0,L,-.025,.025,z,z+.04)
    for s in np.linspace(.14,L-.14,9): f.box('Gate_Rust',s-.008,s+.008,-.008,.008,5.09,5.36)
    f.box('Gate_Blue',.08,L-.08,-.018,.018,3.27,3.31); f.box('Gate_Blue',.08,L-.08,-.018,.018,4.98,5.02); f.box('Gate_Blue',.08,L-.08,-.018,.018,4.05,4.09); f.box('Gate_Blue',.10,L-.10,-.004,.004,3.31,4.05)
    for s in np.linspace(.095,L-.095,11): f.box('Gate_Blue',s-.010,s+.010,-.010,.010,4.09,4.98)
    f.box('Gate_Lock',L-.20,L-.13,.018,.05,4.12,4.22)
    from mathutils import noise as mn
    N=lambda x,y,z:mn.noise(Vector((x,y,z)))
    def coat(f,s0,s1,z0,top,m,rim='Render_Grey',H=.012,n=.012):      # a coat of plaster with a broken upper edge
        ns=int((s1-s0)/H); tp=np.array([top(s0+i*H) for i in range(ns+1)])
        for i in range(ns): a,b=s0+i*H,s0+(i+1)*H; f.quad(m,a,b,z0,tp[i],n); f.quad(rim,a,b,tp[i],tp[i]+.02+.03*max(0,N(a*7,3.,1.)),n*.6); f.box(rim,a,b,0,n,tp[i]-.001,tp[i]+.001)
    f=F((36.78,28.862),(32.02,28.862)); coat(f,0,f.L,2.9,lambda s:4.95+.16*N(s*.9,2.,0)+.07*N(s*3.1,5.,0)+.025*N(s*11,8.,0),'PlasterOld_White')
    f.box('SignBlue',.45,4.30,.012,.0135,4.72,4.76); f.box('SignBlue',.45,4.30,.012,.0135,3.72,3.76); text(f,'FRETES E',.62,4.30,.34,'SignBlue','impact.ttf',.016,sp=.15); text(f,'MUDANÇAS',.62,3.83,.34,'SignRed','impact.ttf',.016,sp=.15)
    # the goal: two small piles of old bricks at the market end of the lot, where the Owner marked it, the market wall behind it
    def slab(x,y,z,an,m='Brick_Goal'): c_,s_=math.cos(an),math.sin(an); F((x-.11*c_+.055*s_,y-.11*s_-.055*c_),(x+.11*c_+.055*s_,y+.11*s_-.055*c_)).box(m,0,.22,-.11,0,z,z+.065)
    for x,y,an in((34.29,29.75,.3),(34.46,31.81,-.25)):
        for i in range(4): slab(x+float(r.normal(0,.012)),y+float(r.normal(0,.012)),3.222+i*.066,an+float(r.normal(0,.16)))
        slab(x+.18,y+(.16 if y>31 else -.17),3.222,1.1)
    ball('Ball',(37.0,31.2,3.335),.11,N1=48,N2=28)
    # wires
    for p,q_,s_ in(((34.8,28.9,9.2),(34.7,39.5,8.4),.45),((36.7,28.9,8.9),(41.9,31.5,8.2),.3),((41.9,31.5,8.1),(46.5,36.6,6.6),.35),((31.5,39.5,8.3),(30.8,36.8,7.4),.12),((38.1,40.6,8.9),(43.3,43.7,6.6),.3)): cable(p,q_,s_)
    # crumbs along the broken concrete edge
    LOTP=LOT_; n=len(LOTP)
    for _ in range(520):
        i=int(r.integers(n)); a,b=np.array(LOTP[i]),np.array(LOTP[(i+1)%n]); p=a+(b-a)*r.random()+r.normal(0,.22,2)
        if r.random()<.35: p=np.array([r.uniform(33.8,41),r.uniform(29.3,33.8)])
        r_=float(r.uniform(.005,.024))*(1 if r.random()<.93 else 1.9); o=np.array([*p,3.235+r_*.25]); v=r.normal(0,1,(6,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v=o+v*r_*[1,1,.7]
        from mathutils.geometry import convex_hull_2d
        add('StairChip',[(v[i],v[j],v[k]) for i,j,k in((0,1,2),(0,2,3),(0,3,1),(1,3,2),(4,5,0),(4,1,5),(5,2,0))])
LOT_=[(33.45,29.35),(35.6,28.95),(38.4,29.1),(40.9,28.85),(41.35,30.6),(41.2,32.4),(41.35,33.7),(38.9,34.15),(36.3,33.95),(33.85,34.3),(33.6,32.0)]
OPEN_=[(30.85,29.35),(30.85,36.9),(30.55,36.9),(30.55,39.5),(35,39.5),(35,40.6),(41.6,40.6),(41.6,43.95),(43.2,43.95),(43.2,43.7),(46.9,43.7),(46.9,42.5),(50.4,42.5),(50.4,38.5),(46.5,38.5),(46.5,34.6),(46.1,31.5),(41.8,31.6),(41.8,28.3),(40.6,28.3),(36.9,28.45),(36.9,28.85),(32.1,28.9),(32.1,29.35)]
exec(open(HERE_+'lot_ground.py',encoding='utf8').read())
