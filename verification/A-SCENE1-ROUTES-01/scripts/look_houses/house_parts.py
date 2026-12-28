# the proposal: ten houses around the lot and three lane houses, each with one story. Footprints, ground, market, goal and closures stay as delivered.
exec(open(HERE_+'house_kit.py',encoding='utf8').read(),globals())
zg=lambda y:3.2+max(0,min(y,43.6)-38)*.0625
def begin(h,P): HN[0]=h; POLY[h]=P; return ring(P)
POLY={}
WT='White_Trim'
def f1():          # "always building": two lived-in floors, the third one half built and open to the sky
    P=[(31.4,39.4),(34.9,39.4),(34.9,43.),(31.4,43.)]; q=begin('S1_F1',P); f=q[0]; g=zg(39.4); B='PlasterOld_LotBlue'
    for i,w in enumerate(q):
        wall(w,[(.4,g+1.0,'Dado_Navy'),(g+1.0,5.9,B)],[D_('dglass',.30,.78,g+.09,2.02,m='Door_Metal_Grey',surr=WT),WN('slide',1.72,1.44,4.38,.98,cu='Cloth_White',c0=.02,c1=.36,gr='box',surr=WT)] if i==0 else [])
        wall(w,[(6.05,8.6,'Render_Splash')],[WN('wood',.98,1.10,6.95,1.20,sm='Shutter_Ochre',op=2,cu='Cloth_Yellow'),WN('basc',2.72,.52,7.55,.50)] if i==0 else [WN('pane',.28,.55,7.0,1.05)] if i==1 else [])
        for s0 in(0,w.L-.2): w.box('Concrete',s0,s0+.2,-.2,.006,6.05,8.62)
    prism('Concrete',off(P,.03),5.9,6.05); prism('Concrete',off(P,.04),8.6,8.75); step2(f,.18,1.20,g,.30,.05); meter(f,1.16,4.55,5.88); pipe(f,3.30,3.2,8.6)
    # third floor: columns, walls at different heights, a gap where the window will come
    for x,y,h in((31.5,39.5,2.55),(34.8,39.5,2.55),(34.8,42.9,2.6),(31.5,42.9,2.6),(33.3,39.5,2.35)): F((x-.1,y-.1),(x+.1,y-.1)).box('Concrete',0,.2,-.2,0,8.75,8.75+h); [cyl('Rebar',x+i,y+j,8.75+h,9.4+h+.06*(i>0)+.05*(j>0),.008,n=5) for i in(-.06,.06) for j in(-.06,.06)]
    for w,L in((q[0],((.2,.75,1.90),(.75,1.0,1.33),(1.0,1.80,.76),(2.0,2.55,.95),(2.55,2.95,.57),(2.95,3.3,.38))),(q[1],((.2,1.1,1.33),(1.1,1.9,1.9),(1.9,3.4,2.5))),(q[2],((.2,3.3,2.5),)),(q[3],((.2,1.3,2.5),(1.3,2.3,2.09),(2.3,3.4,1.90)))):
        for a,b,h in L: w.box('Brick',a,b,-.15,0,8.75,8.75+h)
    q[2].box('Concrete',0,3.5,-.2,.004,11.25,11.40)
    for x,y in((32.1,40.6),(33.0,41.5),(34.2,40.9)): rod('Frame_Wood',(x,y,8.75),(x+.05,y,11.28),.035,6)
    [F((31.7,y),(34.6,y)).box('Frame_Wood',0,2.9,-.05,.05,11.28,11.38) for y in(40.6,41.5,42.3)]; [F((x,40.4),(x+.24,40.4)).box('Plank_%d'%(i%4),0,.22,-2.4,0,11.38,11.405) for i,x in enumerate(np.arange(31.9,33.6,.25))]
    loose(33.75,39.62,9.70,6,3); wash((31.7,42.6),(31.7,39.8),10.95,5)
def f23():
    P=[(34.9,40.5),(41.6,40.5),(41.6,43.7),(34.9,43.7)]; q=begin('S1_F23',P); f=q[0]; g=zg(40.5); m=3.15; R_='PlasterOld_LotRose'; G_='PlasterOld_LotLime'
    WL_=[(.4,6.1,R_),(6.25,9.1,R_)]; EL_=[(.4,g+.95,'Dado_LotBrown'),(g+.95,6.1,G_),(6.25,8.75,G_)]
    # west, "flowers": double door, balcony over the whole width with a breeze-block front, glass door, terrace under a sheet roof
    wall(f,WL_,[D_('dtwo',.42,1.06,g+.09,2.12,m='Door_Wood',surr=WT),WN('pane',2.0,.72,4.42,1.10,fr='Frame_White',cu='Cloth_Pink',gr='dia',surr=WT),D_('slide',.75,1.62,6.28,2.02,fr='Frame_Alu',n=2,cu='Cloth_White',c0=.02,c1=.5)],s0=0,s1=m)
    # east, "the closed workshop": roller shutter that stays shut, narrow door, one wide window above, air conditioner
    wall(f,EL_,[D_('roller',3.48,1.95,g+.05,2.22,m='Shutter_LotGrey'),D_('dbars',5.78,.70,g+.09,1.94,m='Door_Metal_Green',fr='Door_Metal_Green'),WN('venez',3.95,1.95,7.02,.98,n=4)],s0=m,s1=f.L)
    wall(q[1],EL_,[WN('basc',1.2,.60,7.3,.60)]); wall(q[2],EL_,[]); wall(q[3],WL_,[]); q[2].quad(R_,3.55,6.7,8.75,9.1); F((38.05,40.5),(38.05,43.7)).quad(R_,0,3.2,8.75,9.1)
    prism('Concrete',off(P,.03),6.1,6.25); prism('Concrete',off([(34.9,40.5),(38.05,40.5),(38.05,43.7),(34.9,43.7)],.05),9.1,9.25); prism('Concrete',off([(38.05,40.5),(41.6,40.5),(41.6,43.7),(38.05,43.7)],.055),8.75,8.9)
    step2(f,.30,1.60,g,.34,.05); step2(f,5.66,6.60,g,.30,.05); f.box('PVC',m-.04,m+.04,.02,.10,3.3,9.05); meter(f,2.82,4.72,6.05); meter(f,6.33-.05,5.45-.05,6.08)
    n1=.66; f.box('Concrete',.12,3.03,0,n1,6.08,6.24); out('balcony',f,.12,3.03,n1,6.08); f.box(R_,.12,3.03,n1-.10,n1,6.24,6.46); breeze(f,.22,2.93,6.46,6.98,n1-.095,n1-.005,R_,.26); [f.box(R_,s,s+.10,n1-.10,n1,6.46,6.98) for s in(.12,2.93)]; f.box('Concrete_Sill',.10,3.05,n1-.13,n1+.03,6.98,7.04)
    for s in(.12,2.93): f.box(R_,s,s+.10,0,n1-.10,6.24,6.98); f.box('Concrete_Sill',s-.02,s+.12,0,n1-.10,6.98,7.04)
    for i,(s,k,z_) in enumerate(((.42,1,.9),(.95,2,1.),(1.55,1,.8),(2.35,2,1.1),(2.75,0,.8))): p=f.w(s,n1-.05,0); pot(p[0],p[1],7.04,k,z_,('Pot_Clay','Can_Red','Pot_White','Pot_Clay','Can_Blue')[i])
    H_=lambda x,y:11.30-.16*(43.7-y); A_=[(35.05,40.75),(37.9,40.75),(37.9,43.55),(35.05,43.55)]; [rod('Frame_Wood',(x,y,9.25),(x,y,H_(x,y)),.045,8) for x,y in A_]; [rod('Frame_Wood',(x,40.5,H_(x,40.5)-.05),(x,43.7,H_(x,43.7)-.05),.035,6) for x in(35.05,36.5,37.9)]; wsheet((34.95,40.5,38.0,43.7),H_,'x','Fibre',.12,.177,.026)
    r_=F((34.98,40.58),(37.98,40.58)); rail(r_,0,3.0,0,9.25,.92,'Rail_White',.13); F((35.05,43.6),(37.9,43.6)).box('Brick',0,2.85,-.1,0,9.25,10.9); chair(35.8,41.7,9.25,.5); chair(36.9,41.9,9.25,-.4); dish((37.72,40.52,10.45),(-.7,-.55,.6),.34,(37.9,40.72,10.3)); [pot(x,40.8,9.25,k,1.5,'Pot_Clay') for x,k in((35.35,0),(37.3,1))]
    Q=ring([(38.15,40.5),(41.6,40.5),(41.6,43.7),(38.15,43.7)]); [w.box(G_,0,w.L-.121,-.12,0,8.9,9.22) for w in Q]; [w.box('Concrete_Sill',0,w.L-.121,-.14,.03,9.22,9.27) for w in Q]
    X=[(39.95,41.6),(41.45,41.6),(41.45,43.5),(39.95,43.5)]; HN[0]='S1_F23_stairhead'; [wall(w,[(8.9,10.75,'Render_Splash')],[D_('dplank',.40,.70,8.95,1.72,m='Shutter_Blue')] if i==0 else []) for i,w in enumerate(ring(X))]; HN[0]='S1_F23'; prism('Concrete',off(X,.10),10.75,10.87); tank_box(40.7,42.6,10.87)
    ac(f,5.82,6.42,.25); slab(f,3.36,5.60,g+2.66,.62,.09)
def f4():          # "the first shelter": lowest house, bricks below, boards under the roof, long sheet awning
    P=[(43.2,43.6),(46.8,43.6),(46.8,47.2),(43.2,47.2)]; q=begin('S1_F4',P); g=3.55; H=lambda x,y:6.22+.13*(y-43.6)
    for i,f in enumerate(q):
        wall(f,[(.4,4.15,'Render_Splash'),(4.15,5.72,'Brick')],[D_('dhalf',2.42,.82,g+.09,1.90,m='Shutter_Blue'),WN('basc',.42,1.52,4.72,.56,fr='Frame_Wood')] if i==0 else [])
        s=0; j=0
        while s<f.L-.01: w=min(.17+.05*((j*3)%4)/3,f.L-s); a,b=[H(*f.w(v,0,0)[:2]) for v in(s,s+w)]; poly('Plank_%d'%(j*7%4),f,[(s+.004,5.70),(s+w-.004,5.70),(s+w-.004,b-.04),(s+.004,a-.04)],.012+.006*(j%2)); f.quad('Black',s,s+w,5.70,min(a,b)-.05); s+=w; j+=1
        f.box('Frame_Wood',0,f.L,-.03,.03,5.66,5.75)
    wsheet((43.2,43.6,46.8,47.2),H,'x','Corrugated',.22); awn(q[0],.25,3.45,5.78,1.0,.22,wood=True); step2(q[0],2.30,3.36,g,.30,.05); meter(q[0],.03,4.3,5.7); [tyre(x,y,H(x,y)+.03) for x,y in((44.0,44.3),(46.0,45.0))]; loose(44.9,44.1,H(44.9,44.1)+.03,3,8); dish((46.45,43.75,6.95),(-.75,-.45,.6),.33,(46.55,43.95,6.3))
    cyl('Metal_Dark',44.6,45.6,6.4,7.35,.055,n=10); cyl('Metal_Dark',44.6,45.6,7.38,7.46,.10,.03,n=10)
def f5():          # "grandmother's house": the oldest one, clay tiles, wooden shutters, flowers
    P=[(46.8,42.4),(50.4,42.4),(50.4,46.),(46.8,46.)]; q=begin('S1_F5',P); g=zg(42.4); M='PlasterOld_LotMustard'; e=6.05; rt=7.25; my=44.2
    for i,f in enumerate(q): wall(f,[(.4,g+.55,'Dado_LotBrown'),(g+.55,e,M)],[D_('dtwo',.42,.98,g+.09,2.10,m='Shutter_Red',surr=WT,sw=.13),WN('wood',2.16,.92,4.32,1.18,sm='Shutter_Green',op=2,cu='Cloth_White',surr=WT)] if i==0 else [WN('pane',2.72,.42,4.75,.60,fr='Frame_White')] if i==3 else [])
    for i in(1,3): f=q[i]; poly(M,f,[(0,e),(f.L,e),(f.L/2,rt-.05)])
    k=(rt-e)/1.8; tiles((46.62,42.02),(50.58,42.02),e-.38*k,(0,1),my-42.02,rt-e+.38*k); tiles((50.58,46.38),(46.62,46.38),e-.38*k,(0,-1),46.38-my,rt-e+.38*k); ridge((46.6,my,rt+.03),(50.6,my,rt+.03))
    f=q[0]; f.box('Frame_Wood',2.14,3.10,.04,.24,4.10,4.24); [plant(f.w(s,.14,4.22),1,.62) for s in(2.30,2.62,2.94)]; step2(f,.24,1.58,g,.42,.05); f.box('Concrete',2.0,3.25,.02,.40,3.3,g+.42); out('bench',f,2.0,3.25,.40,3.3); meter(f,1.58,5.05,6.0)
    wdish(f,3.3,5.55) if 0 else None; rod('Metal_Dark',(50.1,44.3,7.2),(50.1,44.3,8.5),.018,6); [rod('Metal_Dark',(50.1-w,44.3,z),(50.1+w,44.3,z),.008,5) for w,z in((.45,8.4),(.36,8.2),(.28,8.0))]
def f6():          # "above everybody": tall window with a small iron balcony, fibre-cement roof
    P=[(41.6,49.4),(45.2,49.4),(45.2,53.2),(41.6,53.2)]; q=begin('S1_F6',P); H=lambda x,y:8.62-.16*(x-41.6); f=q[0]
    for i,w in enumerate(q): wall(w,[(2.3,7.9,'PlasterOld_Turq')],[D_('pane',.62,.86,5.95,1.80,fr='Frame_White',cu='Cloth_Yellow',surr=WT),WN('basc',2.45,.62,6.9,.48)] if i==0 else []); a,b=[H(*w.w(v,0,0)[:2]) for v in(0,w.L)]; poly('PlasterOld_Turq',w,[(0,7.9),(w.L,7.9),(w.L,b-.03),(0,a-.03)])
    f.box('Concrete',.45,1.65,0,.42,5.82,5.92); r_=rail(f,.47,1.63,.39,5.92,.9); [bar(f,'Grille',s,6.82,s,6.82,.2) for s in()]; [rod('Grille',f.w(s,0,z),f.w(s,.39,z),.012,5) for s in(.47,1.63) for z in(5.98,6.82)]; wsheet((41.6,49.4,45.2,53.2),H,'y','Fibre',.22,.177,.026); tank_black(43.9,51.8,8.2); dish((42.0,49.35,8.95),(-.6,-.6,.55),.34,(42.0,49.55,8.55))
def f7():          # "washing day": one low floor, everything happens on the roof terrace
    P=[(46.4,34.6),(50.2,34.6),(50.2,38.6),(46.4,38.6)]; q=begin('S1_F7',P); g=3.2; M='PlasterOld_LotMint'; f=q[3]
    for i,w in enumerate(q): wall(w,[(-.1,5.85,M)],{3:[D_('dgate',.42,.94,g+.09,2.08,m='Gate_Rust'),WN('venez',1.78,1.72,4.28,.92,n=4,gr='sun',gm='Rail_White')],2:[WN('basc',2.55,.62,4.75,.62)]}.get(i,[]))
    prism('Concrete',off(P,.05),5.85,6.0); f.box('Concrete',.12,3.72,0,.62,5.56,5.68); out('slab',f,.12,3.72,.62,5.56); step2(f,.30,1.48,g,.32,.05); meter(q[2],3.30,4.4,5.85); pipe(f,.05,3.1,5.85)
    T=[(46.4,34.6),(50.2,34.6),(50.2,38.6),(46.4,38.6)]
    for i,w in enumerate(q):
        if i in(2,3): e_=.105 if i==3 else .0; w.box(M,e_,w.L-.105*(i==3),-.10,-.001*i,6.0,6.16); breeze(w,.145,w.L-.145,6.16,6.72,-.095,-.005,'Cobogo',.28); [w.box(M,s,t_,-.10,-.001*i,6.16,6.72) for s,t_ in((e_,.14),(w.L-.14,w.L-.105*(i==3)))]; w.box('Concrete_Sill',e_+.03*(i==3),w.L+.03*(i==2),-.13,.03+.002*i,6.72,6.77+.002*i)
        else: w.box(M,.104*(i==1),w.L-.104*(i==1),-.10,0,6.0,6.768)
    for y in(34.9,38.3): [rod('Metal_Dark',(x,y,6.0),(x,y,8.15),.022,6) for x in(46.75,47.6,48.45)]
    [wash((x,34.9),(x,38.3),z,k) for x,z,k in((46.75,8.05,1),(47.6,8.10,7),(48.45,8.0,12))]
    H=lambda x,y:8.45-.13*(x-48.9); wsheet((48.9,34.6,50.2,36.9),H,'y','Corrugated',.12); [rod('Metal_Dark',(x,y,6.0),(x,y,H(x,y)),.025,6) for x in(48.95,50.1) for y in(34.75,36.8)]; tank_black(49.6,37.9,6.0); chair(49.3,36.0,6.0,1.2,'Plastic_Blue'); [pot(46.62,y,6.0,1,1.4,'Can_Blue') for y in(37.9,)]
    ac(q[2],.5,5.27,1.1)
def a4():          # "the garage": two iron leaves below, home above, reached by an outside stair
    P=[(41.8,26.95),(46.,26.95),(46.,31.6),(41.8,31.6)]; q=begin('S1_A4',P); g=3.2; T_='PlasterOld_LotTerra'; w,n=q[3],q[2]
    lo={3:[D_('garage',.38,2.36,g+.05,2.30,m='Gate_Garage')]}; up={3:[WN('slide',.72,1.62,6.86,1.08,fr='Frame_Wood',cu='Cloth_Red',c0=.55,c1=.98)],2:[D_('dflush',.12,.76,6.08,1.98,m='Door_Metal_White'),WN('pane',2.35,.66,6.75,1.25,cu='Cloth_White')]}
    for i,f in enumerate(q): wall(f,[(.2,5.85,T_)],lo.get(i,[])); wall(f,[(6.0,8.35,'Brick')],up.get(i,[])); [f.box('Concrete',s0,s0+.2,-.2,.006,6.0,8.35) for s0 in(0,f.L-.2)] if i!=2 else f.box('Concrete',f.L-.2,f.L,-.2,.006,6.0,8.35)
    prism('Concrete',off(P,.03),5.85,6.0); prism('Concrete',off(P,.06),8.35,8.5); paint_text(w,'NÃO ESTACIONE',.62,5.61,.15,'SignPaint'); pipe(w,3.02,3.2,8.3); acbox(w,2.62,7.30) if 0 else None
    # stair along the north wall: 16 rises from the lot side up to a landing in front of the door
    N=15; r_=.179; t_=.22; s1=4.2; B=.80
    for i in range(N): a=s1-(i+1)*t_; n.box('Concrete',a,a+t_+.015,0,B,(3.0 if i<4 else 3.2+i*r_-.20),3.2+(i+1)*r_)
    n.box('Concrete',0,s1-N*t_+.0,0,B,5.90,6.055); land=s1-N*t_
    zt=lambda s:3.2+((s1-s)/t_+1)*r_
    poly(T_,n,[(s1,3.0),(s1,3.2+.30),(land,min(zt(land),6.06)+.02),(0,6.08),(0,3.0)][::-1],B+.05); poly(T_,n,[(s1,3.0),(s1,3.5),(land,6.08),(0,6.08),(0,3.0)],B-.02) ; n.box(T_,s1-.05,s1+.01,B-.02,B+.05,3.0,3.5); n.box('Concrete',0,land,B-.02,B+.07,6.055,6.10)
    p,q_=n.w(s1,B+.015,3.5),n.w(land,B+.015,6.08); d=q_-p; rod('Concrete_Sill',p,q_,.045,6)
    for i in range(23): c=p+d*(i+.5)/23; rod('Rail_Rust',c,c+UP*.86,.008,5)
    [rod('Rail_Rust',p+UP*k,q_+UP*k,.018,6) for k in(.12,.88)]; rail(n,0,land,B+.015,6.10,.90,'Rail_Rust'); [rod('Rail_Rust',n.w(0.02,k,z),n.w(.02,B,z),.018,6) for k in(0,) for z in(6.95,6.2)]; [rod('Rail_Rust',n.w(.02,k,6.1),n.w(.02,k,6.95),.008,5) for k in np.arange(.08,B,.115)]
    gt=F(n.w(s1-.02,0,0)[:2],n.w(s1-.02,B+.02,0)[:2]); gt=gt if gt.n[0]<0 else F(n.w(s1-.02,B+.02,0)[:2],n.w(s1-.02,0,0)[:2]); L=gt.L; frame(gt,'Gate_Green',.02,L-.02,3.42,5.0,-.02,.02,.035); [bar(gt,'Gate_Green',.02+(L-.04)*i/7,3.44,.02+(L-.04)*i/7,4.98,0,.008) for i in range(1,7)]; gt.box('Gate_Green',.03,L-.03,-.006,.006,3.45,4.05); gt.box('Gate_Lock',L-.16,L-.07,.01,.05,4.30,4.40)
    o=dict(s0=.14,s1=.86); u=F(n.w(0,B+.05,0)[:2],n.w(4.2,B+.05,0)[:2]); u.box('Frame_Wood',.10,.90,-.01,.02,3.22,4.72); leaf(u,'Plank_1',.15,.85,3.25,4.67,.012,.02)
    out('stair',n,0,s1,B+.05,3.2); awn(n,.02,1.05,8.42,.85,.16); H=None
    tank_tower(44.8,28.4,8.5,1.1); [rebar(x,y,8.5) for x,y in((42.0,27.2),(45.8,31.4))]; wash((42.1,31.3),(42.1,27.4),10.15,9); [rod('Metal_Dark',(42.1,y,8.5),(42.1,y,10.2),.022,6) for y in(31.3,27.4)]; pot(*n.w(.2,.35,0)[:2],6.06,0,1.1,'Can_Red'); meter(w,3.0+.12,4.35,5.8) if 0 else meter(n,3.62,5.02,5.84)
def n2():          # "one room": the smallest house; its second window was bricked up, a wooden flap on a stick is left
    P=[(36.95,25.95),(40.6,25.95),(40.6,28.45),(36.95,28.45)]; q=begin('S1_N2',P); g=3.2; H=lambda x,y:5.42+.10*(28.45-y); f=q[2]
    for i,w in enumerate(q): wall(w,[(-.6,3.85,'Dado_Turq'),(3.85,5.3,'PlasterOld_White')],[D_('dflush',2.55,.74,g+.09,1.84,m='Door_Metal_Ochre'),WN('flap',1.12,.98,4.32,.66,sm='Shutter_Blue',an=52),WN('shut',.32,.55,4.25,.62)] if i==2 else []); a,b=[H(*w.w(v,0,0)[:2]) for v in(0,w.L)]; poly('PlasterOld_White',w,[(0,5.3),(w.L,5.3),(w.L,b-.03),(0,a-.03)])
    wsheet((36.95,25.95,40.6,28.45),H,'x','Corrugated',.16); step2(f,2.44,3.40,g,.30,.05); meter(f,2.18-.02,4.55,5.35); dish((37.35,28.35,6.02),(-.5,.7,.6),.36,(37.35,28.2,5.45)); tyre(39.6,27.9,H(39.6,27.9)+.02); loose(38.2,27.75,H(38.2,27.75)+.03,4,4); loose(40.0,27.0,H(40,27)+.03,2,6)
def g1():          # "the veranda": gable to the lot, open veranda on the upper floor
    P=[(54.6,39.6),(58.4,39.6),(58.4,44.4),(54.6,44.4)]; q=begin('S1_G1',P); M='PlasterInc_Pink'; f=q[3]; e=8.75; rt=10.2; a,b,c,d=.55,4.25,6.10,8.35; D=1.0
    for i,w in enumerate(q): wall(w,[(.2,e,M)],{3:[WN('slide',3.02,1.25,4.45,.92,fr='Frame_White',gr='h',cu='Cloth_Yellow',c0=.5,c1=.97),O(a,b,c,d,k='hole',ty='loggia')],0:[WN('pane',.5,.6,6.9,1.1,fr='Frame_White')]}.get(i,[]))
    i_=F(f.w(a,-D,0)[:2],f.w(b,-D,0)[:2]); wall(i_,[(c,d,'PlasterOld_LotCream')],[D_('dplank',.42,.80,c+.03,1.96,m='Shutter_Green'),WN('wood',2.05,.95,c+.85,1.0,sm='Shutter_Green',op=2)]); [f.box(M,s,s+.02,-D,0,c,d) for s in(a-.02,b)]; f.box('Concrete',a,b,-D,.10,c-.12,c); f.box(M,a,b,-D,0,d,d+.02); f.box(M,(a+b)/2-.09,(a+b)/2+.09,-.18,0,c,d); rail(f,a,b,-.06,c,.92,'Rail_White',.13); wash(f.w(a+.1,-.35,0)[:2],f.w((a+b)/2-.1,-.35,0)[:2],8.05,3); [pot(*f.w(s,-.25,0)[:2],c,k,1.5) for s,k in((3.95,0),(2.75,1))]
    prism('Concrete',off(P,.03),5.80,5.92); my=42.0
    for w in(q[1],q[3]): poly(M,w,[(0,e),(w.L,e),(w.L/2,rt-.05)])
    k=(rt-e)/2.4; tiles((58.75,39.25),(54.25,39.25),e-.35*k,(0,1),2.75,rt-e+.35*k) if 0 else tiles((54.25,39.25),(58.75,39.25),e-.35*k,(0,1),2.75,rt-e+.35*k); tiles((58.75,44.75),(54.25,44.75),e-.35*k,(0,-1),2.75,rt-e+.35*k); ridge((54.2,my,rt+.03),(58.8,my,rt+.03)); poly('Cobogo',f,[(2.15,9.05),(2.65,9.05),(2.65,9.35),(2.15,9.35)],.01)
    pipe(f,4.55,3.2,8.7)
def g2():          # "the next floor has begun": slab on top, first rows of brick, steel rods everywhere
    P=[(54.6,35.2),(58.,35.2),(58.,39.6),(54.6,39.6)]; q=begin('S1_G2',P); f=q[3]
    for i,w in enumerate(q): wall(w,[(.2,3.95,'Render_Splash'),(3.95,5.95,'Brick')],[D_('dbars',.65,.80,3.22,1.98,m='Door_Metal_Blue',fr='Door_Metal_Blue'),WN('slide',2.10,1.40,4.32,.78,fr='Frame_White',gr='h')] if i==3 else [])
    prism('Concrete',off(P,.06),5.95,6.13)
    for w,L in((q[3],((.2,1.5,.76),(1.5,2.2,.38),(3.0,4.2,1.14))),(q[0],((.2,2.0,.95),(2.0,3.2,.57))),(q[2],((.2,3.2,.57),))): [w.box('Brick',a,b,-.14,0,6.13,6.13+h) for a,b,h in L]
    for x,y,h in((54.75,35.35,1.2),(54.75,37.4,1.6),(54.75,39.45,.5),(57.85,35.35,.6),(57.85,39.45,.6)): F((x-.1,y-.1),(x+.1,y-.1)).box('Concrete',0,.2,-.2,0,6.13,6.13+h); [cyl('Rebar',x+i,y+j,6.13+h,6.95+h+.07*(i>0),.009,n=5) for i in(-.06,.06) for j in(-.06,.06)]
    awn(f,.45,1.65,5.62,.7,.2); f.box('Concrete',.5,1.6,0,.34,2.75,3.19); tank_black(56.8,37.0,6.13)
# ---------------------------------------------------------------- three lane houses, same facades, other openings and add-ons
def c1():          # corner house of lane and market: rooms to let, every room got its own window
    P=[(18.9,39.2),(23.5,39.2),(23.3,41.5),(22.7,43.5),(22.7,46.0),(21.0,47.6),(18.9,47.9)]; r=begin('S1_C1',P); zf=6.2; t=9.15; Y='PlasterOld_Yellow'
    lo={0:[D_('dtwo',.80,.92,3.26,2.05,m='Shutter_Red',surr=WT),WN('slide',2.55,1.55,4.32,.82,gr='v',cu='Cloth_White')],1:[WN('pane',.85,.58,4.22,1.10,fr='Frame_White',gr='h',surr=WT)],2:[WN('basc',.62,.62,5.05,.50)],3:[WN('wood',.62,1.0,4.62,1.10,sm='Shutter_Blue',op=0,surr=WT)],4:[WN('cobo',.80,.80,4.85,1.0)],5:[WN('venez',.62,1.12,4.95,.86,gr='v')]}
    up={0:[WN('slide',.70,1.90,7.0,1.05,fr='Frame_White',cu='Cloth_Blue',c0=.5,c1=.74),WN('basc',3.55,.50,7.65,.50)],1:[WN('pane',.75,.70,7.0,1.20)],4:[WN('basc',.85,.62,7.75,.62)],5:[WN('wood',.62,.95,7.55,1.05,sm='Shutter_Ochre',op=1)]}
    for i,f in enumerate(r): wall(f,[(.4,zf,Y)],lo.get(i,[])); wall(f,[(zf+.17,t,'Render_Grey')],up.get(i,[])); [f.box('Concrete',s0,s0+.2,-.2,.006,zf+.1,t) for s0 in(0,f.L-.2)]
    Q=[(22.65,41.0),(23.2,41.0),(23.2,45.2),(22.65,45.2)]; q=ring(Q); HN[0]='S1_C1'
    wall(q[0],[(zf+.17,t,'Render_Grey')],[]); wall(q[2],[(zf+.17,t,'Render_Grey')],[]); f=q[1]; wall(f,[(zf+.17,t,'Render_Grey')],[WN('venez',.55,3.05,7.18,1.02,n=4,fr='Frame_Wood')])
    for s0 in(0,4.0): f.box('Concrete',s0,s0+.2,-.2,.006,zf+.1,t)
    prism('Concrete',off(P,.03),zf,zf+.17); prism('Concrete',off(Q,.03),zf-.004,zf+.165); prism('Concrete',off(P,.06),t,9.3); prism('Concrete',off(Q,.06),t+.002,9.285)
    for yy in(43.75,45.0): F((22.7,yy),(23.2,yy)).box('Concrete',0,.45,-.16,0,zf-.2,zf)
    meter(r[3],.16,4.95,6.18); pipe(r[5],.12,3.9,9.2); pipe(r[1],.15,3.2,9.2); canvas(r[0],2.35,4.3,5.95,.62,.34,('Cloth_White','Cloth_Green')); ac(r[0],2.72,6.42,.2)
    tank_tower(20.2,41.2,9.3,.9); [rebar(x,y,9.3) for x,y in((23.2,39.5),(22.4,45.7),(19.2,39.5))]; T4=[(19.3,43.2),(22.3,43.2),(22.3,46.0),(19.3,46.0)]; HT=lambda x,y:11.55-.10*(x-19.3); wsheet((19.3,43.2,22.3,46.0),HT,'y','Fibre',.2,.177,.026); [rod('Metal_Dark',(x,y,9.3),(x,y,HT(x,y)),.03,8) for x,y in T4]; wash((19.4,43.4),(22.2,43.4),11.0,1); dish((23.35,40.3,9.95),(-.2,-.75,.6),.36,(23.2,40.5,9.35))
def c2():          # two homes: tiles in the west, blue in the east
    P=[(8.6,48.4),(8.6,50.4),(16.2,50.4),(16.2,55.4),(5.3,55.4),(5.3,51.4),(7.9,48.4)]; r=begin('S1_C2',P); zf=8.45; t=11.65; X=lambda v:v-8.6; m=4.05; L_='PlasterOld_Lime'; B='PlasterOld_BlueLayer'
    LW=[(2.9,zf,'TileFacade'),(zf+.17,t,L_)]; ze=8.35; te=11.4; LE=[(2.9,ze,B),(ze+.17,te,B)]
    for i,f in enumerate(r):
        if i==0: wall(f,LW,[WN('basc',.62,.62,7.05,.62),WN('wood',.55,.85,9.45,1.15,sm='Shutter_Green',op=2)])
        elif i==1:
            wall(f,LW,[D_('dbars',X(9.5),.80,5.88,1.98,m='Door_Metal_Green',fr='Door_Metal_Green',aw=1),WN('slide',X(11.05),1.28,6.62,.92,gr='dia',cu='Cloth_White'),WN('wood',X(9.95),1.0,9.42,1.10,sm='Shutter_Green',op=1,cu='Cloth_Yellow'),WN('basc',X(11.75),.50,9.85,.50)],s0=0,s1=m)
            wall(f,LE,[WN('pane',X(13.15),.62,6.55,1.12,fr='Frame_Wood',gr='h',surr=WT),WN('cobo',X(14.75),.80,7.05,.60),D_('slide',X(13.35),1.55,ze+.20,2.02,fr='Frame_White',n=2,cu='Cloth_Pink',c0=.03,c1=.5)],s0=m,s1=f.L)
        elif i==2: wall(f,LE,[])
        else: wall(f,LW,[])
    PW=[(8.6,48.4),(8.6,50.4),(12.65,50.4),(12.65,55.4),(5.3,55.4),(5.3,51.4),(7.9,48.4)]; PE=[(12.65,50.4),(16.2,50.4),(16.2,55.4),(12.65,55.4)]; f=r[1]
    prism('Concrete',off(PW,.03),zf,zf+.17); prism('Concrete',off(PE,.035),ze,ze+.17); prism('Concrete',off(PW,.06),t,11.8); prism('Concrete',off(PE,.08),te,te+.15)
    for w in ring(PW): w.box(L_,0,w.L-.121,-.12,0,11.8,12.4); w.box('Concrete_Sill',0,w.L-.121,-.14,.03,12.4,12.45)
    f.box('Concrete',X(13.2),X(15.05),0,.38,ze+.02,ze+.17); out('juliet',f,X(13.2),X(15.05),.38,ze); rail(f,X(13.23),X(15.02),.35,ze+.17,.95); [rod('Grille',f.w(s,0,z),f.w(s,.35,z),.013,5) for s in(X(13.23),X(15.02)) for z in(ze+.23,ze+1.12)]
    f.box('PVC',m-.04,m+.04,.01,.09,5.7,11.7); [f.box('Metal_Dark',m-.06,m+.06,0,.1,z,z+.03) for z in(6.4,7.9,9.4,10.9)]; meter(f,X(10.52),7.0,8.42); meter(f,X(12.75),6.9,8.3); pipe(f,X(15.95),5.6,11.4); ac(f,X(15.12),9.15,.6); tank_box(10.2,52.6,11.8); H=lambda x,y:te+2.35-.10*(y-50.8); wsheet((12.9,50.8,16.0,53.4),H,'x','Corrugated',.12); [rod('Metal_Dark',(x,y,te+.15),(x,y,H(x,y)),.028,6) for x in(12.95,15.95) for y in(50.85,53.3)]; wash((13.0,50.75),(15.9,50.75),te+1.95,3); dish((12.4,50.42,12.95),(-.3,-.8,.55),.35,(12.45,50.6,12.4))
def c4():          # narrow end of the block at the passage gate: the smallest rooms have the smallest windows
    P=[(16.7,31.1),(21.15,31.1),(21.15,36.92),(19.5,36.92),(16.7,33.3)]; r=begin('S1_C4',P); zf=5.3; t=8.25; K='PlasterInc_Pink'
    for i,f in enumerate(r):
        ops=[]
        if i==4: ops=[WN('wood',.62,1.0,3.42,1.10,sm='Shutter_DarkGreen',op=1,cu='Cloth_White',surr=WT),WN('slide',.40,1.42,6.10,.98,cu='Cloth_Red')]
        if i==3: s=fit(f,(17.04,33.75),(17.62,34.48)); c=sum(s)/2; e=sum(fit(f,(18.57,35.72),(19.08,36.38)))/2; ops=[WN('basc',c-.30,.60,4.20,.60),D_('dglass',e-.4,.80,3.05,1.98,m='Door_Metal_Maroon'),D_('pane',(c+e)/2-.35,.78,5.55,2.0,fr='Frame_White',cu='Cloth_Blue')]
        if i==2: ops=[WN('cobo',.45,.80,4.1,.80),WN('basc',.62,.60,7.0,.60)]
        if i==1: ops=[WN('slide',1.0,1.70,7.02,.90),WN('pane',4.1,.60,7.0,.95)]
        wall(f,[(-.5,3.25,'Render_Splash'),(3.25,zf,K),(zf+.15,t,K)],ops)
    f=r[3]; s=fit(f,(17.04,33.75),(17.62,34.48)); c=sum(s)/2; e=sum(fit(f,(18.57,35.72),(19.08,36.38)))/2; u=(c+e)/2; f.box('Concrete',u-.55,u+.65,0,.34,5.42,5.53); out('juliet',f,u-.55,u+.65,.34,5.42); rail(f,u-.52,u+.62,.31,5.53,.92,'Rail_White'); [rod('Rail_White',f.w(v,0,z),f.w(v,.31,z),.013,5) for v in(u-.52,u+.62) for z in(5.59,6.45)]
    prism('Concrete',off(P,.03),zf,zf+.15); prism('Concrete',off(P,.06),t,8.4); pipe(r[4],2.02,2.6,8.3); H=lambda x,y:10.75-.14*(x-17.0); wsheet((17.0,31.4,20.2,33.6),H,'y','Corrugated',.15); [rod('Frame_Wood',(x,y,8.4),(x,y,H(x,y)),.045,6) for x in(17.05,20.1) for y in(31.5,33.5)]; wash((17.05,31.5),(17.05,33.5),10.35,4); tank_black(20.3,35.2,8.4); [rebar(x,y,8.4) for x,y in((19.4,36.5),(20.9,36.6))]
def _nop(f,o,wm): pass
TY['loggia']=_nop
def wires():
    for p,q_,s_ in(((34.8,28.9,9.2),(34.75,39.5,8.4),.45),((36.7,28.9,8.9),(41.9,31.5,8.2),.3),((41.9,31.5,8.1),(46.75,34.9,8.12),.3),((31.5,39.5,8.3),(30.8,36.93,6.5),.12),((38.1,40.6,8.6),(43.3,43.6,5.9),.3),((38.12,40.48,8.5),(46.75,38.3,8.12),.4),((34.8,39.38,8.45),(38.1,40.45,8.6),.10),((34.75,39.35,8.3),(38.1,40.4,8.4),.22)): cable(p,q_,s_)
    p=np.array([34.78,39.33,8.25]); [cable(p+[0,0,.03*i],p+[.0,.02,-.25-.02*i],-.0,.008) for i in range(1)]
def HOUSES_():
    for fn in(f1,f23,f4,f5,f6,f7,a4,n2,g1,g2,c1,c2,c4,wires): fn()
    import json
    H={}
    for w in REC:
        if w['house'] in POLY or w['house'].startswith('S1_F23'): H.setdefault(w['house'] if w['house'] in POLY else 'S1_F23',[]).append({k:v for k,v in w.items() if k!='house'})
    json.dump(dict(houses=[dict(id=h,polygon_xy=POLY[h],walls=v) for h,v in H.items()],stands_out=HBOX),open(OUT+'/walls_after.json','w'),indent=0)
