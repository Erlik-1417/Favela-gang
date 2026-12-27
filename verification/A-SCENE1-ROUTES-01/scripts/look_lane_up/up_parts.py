# the proposal for the upper part of the lane: four new houses, lane sides of the old ones, ground, third stair
import math,json
UPCOL.update(TileFacade=(.60,.53,.41),PlasterOld_BlueLayer=(.36,.50,.62),PlasterInc_RoseReach=(.66,.40,.38),PlasterOld_Yellow=(.72,.57,.30),PlasterInc_Rose=(.62,.43,.40),PlasterOld_Lime=(.76,.72,.63))
GONE=re.compile(r'S1_(C1|C2|E4|E5)(_Openings)?$|S1_Projection_S1_C1$|S1_STAIR_3$')
FT3,HD3=np.array([20.,49.]),np.array([16.2,49.5]); LN3=float(np.linalg.norm(HD3-FT3)); D3=(HD3-FT3)/LN3; S3=np.array([D3[1],-D3[0]])
def south3(x): return np.interp(x,[16.4,18.9,21.0],[47.9,47.9,47.6])
def side3(t,north):
    t=np.asarray(t,float); p=np.full(t.shape,1.6 if north else -1.4)
    for _ in range(6): x=FT3[0]+D3[0]*t+S3[0]*p; yw=np.full(t.shape,50.9) if north else south3(x); p=(yw-FT3[1]-D3[1]*t)/S3[1]
    return p
def in3(x,y,a=.05,b=3.96,m=.0): t=(x-FT3[0])*D3[0]+(y-FT3[1])*D3[1]; p=(x-FT3[0])*S3[0]+(y-FT3[1])*S3[1]; tc=np.clip(t,0,4.1); return (t>a)&(t<b)&(p>side3(tc,False)+.12-m)&(p<side3(tc,True)+.3)
def UPHOOK(k,t,lab):
    if k=='S1_Lane': TER.append(t)
    if GONE.match(k): return t[:0],lab[:0]
    if k.startswith('TERRAIN'):
        q=t.reshape(-1,3).copy(); a=in3(q[:,0],q[:,1],-.2,4.3,.4)&(q[:,2]>3.); q[a,2]-=.45; t=q.reshape(-1,3,3); TER[-1]=TER[-1]
    if k=='WALL_District_Retaining_Rails': m=~((t[...,0].min(1)>15.9)&(t[...,0].max(1)<16.7)&(t[...,1].min(1)>47.3)&(t[...,1].max(1)<48.7)); return t[m],lab[m]
    if k=='CL08_D04_Walls': lab=np.array(['Render_Splash' if q=='Brick' else q for q in lab])
    if k=='S1_Closure_j': lab=np.array(['Render_Splash']*len(lab))
    return t,lab
def houses_up():
    # C2: one long block, two homes. West: whitewash with a green foot. East: faded blue over a bare cement foot
    HN[0]='S1_C2'; P=[(8.6,48.4),(8.6,50.4),(16.2,50.4),(16.2,55.4),(5.3,55.4),(5.3,51.4),(7.9,48.4)]; r=ring(P); zf=8.45; t=11.65; X=lambda v:v-8.6; m=4.05; W='PlasterOld_Lime'; B='PlasterOld_BlueLayer'
    LW=[(2.9,zf,'TileFacade'),(zf+.17,t,W)]; ze=8.35; te=11.4; LE=[(2.9,ze,B),(ze+.17,te,B)]
    for i,f in enumerate(r):
        if i==0: wall(f,LW,[O(.45,1.35,6.76,7.66,gr=1,fr='Frame_White'),O(.45,1.35,9.46,10.36,fr='Frame_White',sh='Shutter_Green')])
        elif i==1:
            wall(f,LW,[O(X(9.5),X(10.3),5.79,7.77,k='door',m='Door_Metal_Green',fr='Door_Metal_Green',aw=1),O(X(11.25),X(12.15),6.69,7.59,gr=1,fr='Frame_White'),O(X(9.45),X(10.35),9.47,10.37,fr='Frame_White',sh='Shutter_Green'),O(X(11.25),X(12.15),9.39,10.29,fr='Frame_White',sh='Shutter_Green')],s0=0,s1=m)
            wall(f,LE,[O(X(13.05),X(13.95),6.64,7.54,gr=1,fr='Frame_Wood',surr='White_Trim'),O(X(14.85),X(15.75),6.58,7.48,gr=1,fr='Frame_Wood',surr='White_Trim'),O(X(13.05),X(13.95),9.34,10.24,fr='Frame_Wood',surr='White_Trim'),O(X(14.85),X(15.75),9.28,10.18,fr='Frame_Wood',surr='White_Trim')],s0=m,s1=f.L)
        elif i in(2,): wall(f,LE,[])
        else: wall(f,LW,[])
    PW=[(8.6,48.4),(8.6,50.4),(12.65,50.4),(12.65,55.4),(5.3,55.4),(5.3,51.4),(7.9,48.4)]; PE=[(12.65,50.4),(16.2,50.4),(16.2,55.4),(12.65,55.4)]
    prism('Concrete',off(PW,.03),zf,zf+.17); prism('Concrete',off(PE,.035),ze,ze+.17); prism('Concrete',off(PW,.06),t,11.8); prism('Concrete',off(PE,.08),te,te+.15)
    for f in ring(PW): f.box(W,0,f.L-.121,-.12,0,11.8,12.4); f.box('Concrete_Sill',0,f.L-.121,-.14,.03,12.4,12.45)
    r[1].box('PVC',m-.04,m+.04,.01,.09,5.7,11.7); [r[1].box('Metal_Dark',m-.06,m+.06,0,.1,z,z+.03) for z in(6.4,7.9,9.4,10.9)]
    meter(r[1],X(10.72),7.0,8.42); meter(r[1],X(12.75),6.75,8.3); pipe(r[1],X(15.95),5.6,11.4); tank(10.2,52.6,11.8); tank(15.0,53.6,te+.15); clothes((13.0,51.0),(15.9,51.0),te+1.75,3)
    for x in(13.0,15.9): cyl('Metal_Dark',x,51.0,te+.15,te+1.8,.025,n=8)
    for x,y in((12.95,50.65),(15.95,50.65),(15.95,55.1)): bars(x,y,te+.15)
    # E4: low annexe beside the top of the stair, rose plaster over cement, sheet roof
    HN[0]='S1_E4'; P=[(16.4,42.6),(18.9,42.6),(18.9,47.9),(16.4,47.9)]; r=ring(P); H=lambda p:8.02+.09*(47.9-p[1])
    for i,f in enumerate(r): wall(f,[(2.,7.9,'PlasterInc_RoseReach')],[O(.8,1.7,6.0,6.9,gr=1,fr='Frame_Wood')] if i==2 else []); upto(f,'PlasterInc_RoseReach',7.9,H)
    sheet(P,H,o=.18); pipe(r[2],2.2,5.4,8.0)
    # E5: narrow lean-to in front of the brick house, bare cement render, sheet roof
    HN[0]='S1_E5'; P=[(16.2,50.9),(20.4,50.9),(20.4,52.3),(16.2,52.3)]; r=ring(P); H5=lambda p:7.98+.14*(p[1]-50.9)
    for i,f in enumerate(r): wall(f,[(2.,7.9,'Render_Splash')],[O(16.93-16.2,17.83-16.2,6.28,7.18,gr=1,fr='Frame_Wood',surr='Dado_Turq'),O(18.88-16.2,19.78-16.2,5.5,6.4,gr=1,fr='Frame_Wood',surr='Dado_Turq')] if i==0 else []); upto(f,'Render_Splash',7.9,H5)
    sheet(P,H5,o=.2); meter(r[0],1.95,6.3,7.95)
    # C1: corner house of the lane and the market; yellow plaster below, the later upper floor still bare cement in a concrete frame, leaning over the lane
    HN[0]='S1_C1'; P=[(18.9,39.2),(23.5,39.2),(23.3,41.5),(22.7,43.5),(22.7,46.0),(21.0,47.6),(18.9,47.9)]; r=ring(P); zf=6.2; t=9.15; Y='PlasterOld_Yellow'; LL=[(.4,4.2,'Dado_Maroon'),(4.2,zf,Y)]; UU=[(zf+.17,t,'Render_Grey')]
    lo={0:[O(.88,1.68,3.22,5.2,k='door',m='Door_Metal_Maroon',fr='Door_Metal_Maroon',surr='White_Trim'),O(2.98,3.88,4.35,5.1,gr=1,fr='Frame_White',surr='White_Trim')],1:[O(.70,1.6,4.42,5.23,gr=1,fr='Frame_White',surr='White_Trim')],2:[O(.55,1.45,4.51,5.41,gr=1,fr='Frame_White',surr='White_Trim')],3:[O(.8,1.7,4.66,5.56,gr=1,fr='Frame_White',surr='White_Trim')],4:[O(.70,1.6,4.92,5.82,gr=1,fr='Frame_White',surr='White_Trim')],5:[O(.60,1.5,5.0,5.9,gr=1,fr='Frame_White',surr='White_Trim')]}
    up={0:[O(.82,1.72,6.9,7.8,fr='Frame_Wood'),O(2.98,3.88,6.9,7.8,fr='Frame_Wood')],1:[O(.70,1.6,7.03,7.93,fr='Frame_Wood')],4:[O(.70,1.6,7.62,8.52,fr='Frame_Wood')],5:[O(.60,1.5,7.7,8.6,fr='Frame_Wood')]}
    for i,f in enumerate(r):
        wall(f,[(.4,zf,Y)],lo.get(i,[])); wall(f,UU,up.get(i,[]))
        for s0 in(0,f.L-.2): f.box('Concrete',s0,s0+.2,-.2,.006,zf+.1,t)
    Q=[(22.65,41.0),(23.2,41.0),(23.2,45.2),(22.65,45.2)]; q=ring(Q)
    for i in(0,1,2): wall(q[i],UU,[O(1.15,2.05,7.25,8.15,fr='Frame_Wood',sh='Shutter_White')] if i==1 else [])
    for s0 in(0,2.55,4.0): q[1].box('Concrete',s0,s0+.2,-.2,.006,zf+.1,t)
    prism('Concrete',off(P,.03),zf,zf+.17); prism('Concrete',off(Q,.03),zf-.004,zf+.165); prism('Concrete',off(P,.06),t,9.3); prism('Concrete',off(Q,.06),t+.002,9.285)
    for yy in(43.75,45.0): F((22.7,yy),(23.2,yy)).box('Concrete',0,.45,-.16,0,zf-.2,zf)
    meter(r[3],.25,4.95,6.18); pipe(r[5],.12,3.9,9.2); pipe(r[1],.15,3.2,9.2); tank(20.2,41.2,9.3)
    for x,y in((23.2,39.5),(22.95,41.3),(22.4,45.7),(19.2,39.5)): bars(x,y,9.3)
    T4=[(19.3,43.2),(22.3,43.2),(22.3,46.0),(19.3,46.0)]; HT=lambda p:11.55-.10*(p[0]-19.3); sheet(T4,HT,o=.2); clothes((19.4,43.4),(22.2,43.4),11.0,1); [cyl('Metal_Dark',x,y,9.3,HT((x,y)),.03,n=8) for x,y in T4]
    # wires high above the lane
    for p,q_,s_ in(((10.95,50.35,8.35),(11.75,47.3,8.6),.14),((12.6,50.3,8.3),(15.9,47.75,8.8),.25),((16.1,50.3,8.6),(18.2,47.95,8.0),.18),((20.3,50.95,7.9),(21.6,47.1,8.9),.25),((22.75,45.4,8.9),(24.55,49.2,7.7),.3),((23.2,42.2,9.0),(25.05,43.3,9.2),.12),((23.2,41.2,8.9),(25.0,40.2,7.4),.15)): cable(p,q_,s_)
def hull(k):
    from mathutils.geometry import convex_hull_2d
    for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
        if r[0].split('/')[-1]==k and int(r[4]): p=T[int(r[3]):int(r[3])+int(r[4])].reshape(-1,3); p=p[p[:,2]<p[:,2].min()+3]; p=np.unique(p[:,:2].round(2),axis=0); h=[p[i] for i in convex_hull_2d([Vector(q) for q in p.tolist()])]; return [(round(float(a),2),round(float(b),2)) for a,b in h]
def ground_up():
    def sw(s,a,b,new): i=s.index(a)+len(a); return s[:i]+new+s[s.index(b,i):]
    W_=[[(8.6,48.4),(8.6,50.4),(16.2,50.4),(16.2,55.4),(5.3,55.4),(5.3,51.4),(7.9,48.4)],[(16.2,50.9),(20.4,50.9),(20.4,52.3),(16.2,52.3)],[(16.4,42.6),(18.9,42.6),(18.9,47.9),(16.4,47.9)],[(18.9,39.2),(23.5,39.2),(23.3,41.5),(22.7,43.5),(22.7,46.0),(21.0,47.6),(18.9,47.9)],*[hull(k) for k in('S5B_C03_Walls','CL08_D02_Walls','CL08_D04_Walls','CL08_Wedge_D02_D04_LeanTo_Walls','S5B_C04_Walls')]]
    R=rep(road,("X0,X1,Y0,Y1=8.0,15.6,32.4,48.0; PX=.005","X0,X1,Y0,Y1=8.0,31.4,36.9,53.6; PX=%s"%(.0128 if FASTQ else .0075)),("q=gy+w1*.95+wf*.10+(gx-10.4)*.22","q=np.minimum(gx,21.5+(gx-21.5)*.3)+np.clip(48.2-gy,0,None)+w1*.95+wf*.10"),("path=10.45+.42*np.sin((gy-36)*.85)","path=23.9+.3*np.sin((gy-36)*.85)"),
        ("rough=np.clip(.92-.42*damp,0,1)*(1-pud)+.035*pud","rough=np.clip(.92-.14*damp,0,1)"),("ww=w*(.45+1.1*r.random())","ww=w*(.45+1.1*r.random())*tap.pop(0)"),("    for a,b in zip(P,P[1:]):\n        i0","    n_=len(P)-1; tap=[min(1,.12+5*i/n_,.12+5*(n_-1-i)/n_) for i in range(n_)]\n    for a,b in zip(P,P[1:]):\n        i0"),("by['StairWorn']=by.pop('Stair_NearWhite',[])",""))
    R=sw(R,"\nwalls=","\nwm=",repr(W_)); R=sw(R,"\ncuts=","; q=","[(10.4,.53,.4,.0),(12.9,.45,.7,.010),(15.1,.54,.4,-.006),(20.6,.47,.6,.0),(23.3,.55,.5,.010),(25.7,.45,.8,-.006),(28.2,.53,.4,.010),(30.6,.48,.6,0)]")
    R=sw(R,"for cx,cy,rx,ry,an,t,wa,k in",":","((9.5,49.3,.62,.45,.3,.61,.2,1),(12.1,49.7,.85,.42,.1,.40,.6,2),(14.4,48.5,.60,.34,-.1,.60,.3,3),(21.8,49.2,.62,.50,.4,.61,.3,4),(23.5,46.7,.42,.85,.1,.40,.5,5),(24.0,44.2,.40,.60,-.2,.61,.4,6),(24.2,41.3,.46,.95,.05,.41,.6,7),(25.1,38.8,.85,.50,.2,.60,.3,8))")
    R=sw(R,"for cx,cy,rx,ry,an,k in","\n    b=blob(cx,cy,rx,ry,an,1.9","((10.9,48.4,.55,.26,.1,1),(13.4,50.0,.70,.25,0,2),(15.2,49.3,.34,.55,.3,3),(21.5,50.3,.5,.34,.2,4),(23.9,48.1,.55,.32,.5,5),(23.1,44.9,.24,.65,.05,6),(24.5,42.7,.26,.6,.1,7),(23.9,39.8,.30,.6,0,8),(25.6,38.0,.6,.28,.1,9)):")
    R=sw(R,"\ncr=","*(1-brk*.8)","np.maximum.reduce([crack([(8.9,49.8),(10.3,49.2),(11.9,49.3),(13.4,48.8)],.0055,1),crack([(11.9,49.3),(12.6,50.2)],.0045,2),crack([(14.1,49.5),(15.0,49.1),(15.8,49.4)],.005,3),crack([(22.2,48.9),(23.4,47.2),(23.7,45.5),(23.6,43.8)],.0055,4),crack([(23.7,45.5),(24.4,45.0)],.004,5),crack([(24.0,42.4),(24.3,40.9),(24.7,39.6),(25.3,38.3)],.0055,6)])")
    i=R.index("for cx,cy,rx,ry,an,k in((10.25,38.5"); j=R.index("h=h*(1-pud*.97)",i); R=R[:i]+R[j:]
    i=R.index("a_,b_=np.array([14.8,33.3])"); j=R.index("V=np.stack([hx,hy,z],-1)"); R=R[:i]+"""on=in3(hx,hy)|((hx>15.97)&(hx<16.9)&(hy<47.97)&(hy>47.2)); flat=1-on; t_=(hx-FT3[0])*D3[0]+(hy-FT3[1])*D3[1]; z=np.where((t_>np.where(hy<47.95,3.2,3.6))&(t_<4.75)&(hy>47.3)&(hy<51),np.maximum(z,5.525),z); z=z+hh*flat*ss(0,.3,np.minimum.reduce([hx-X0,X1-hx,hy-Y0,Y1-hy])); z=np.where(on,z-.5,z)
"""+R[j:]
    i=R.index("V=np.stack([hx,hy,z],-1)"); j=R.index("\n",i); R=R[:i]+"z=z+.012-.035*(1-ss(46.9,47.35,hy))*(hx<15.6); V=np.stack([hx,hy,z],-1); a,b,c,d=V[:-1,:-1],V[:-1,1:],V[1:,1:],V[1:,:-1]; q_=np.concatenate([np.stack([a,b,c],-2).reshape(-1,3,3),np.stack([a,c,d],-2).reshape(-1,3,3)]); q_=q_[~((q_[...,1].min(1)<46.9)&(q_[...,0].min(1)<15.6))]; q_=q_[np.ptp(q_[...,2],axis=1)<.12]; add('RoadWorn',q_)"+R[j:]
    R=sw(R,"spots_=","\n","[(x,50.36) for x in(8.9,10.6,12.6,12.75,14.3,15.95)]+[(22.74,y) for y in(43.6,44.9,45.8)]+[(23.46,40.2),(23.5,39.35),(21.9,46.86),(21.3,47.42),(20.45,50.95),(12.9,47.72),(14.6,47.82)]")
    globals()['UPR']=R; exec(R,globals())
def UPPARTS(): houses_up(); globals().update(CSV=csv); ground_up()
STAIR3=dict(broken={0:[(-.55,.34,.20,.115)],2:[(.95,.26,.18,.11)],3:[(-.95,.20,.15,.10)],5:[(.10,.36,.21,.125)],7:[(1.05,.22,.17,.11),(-.75,.18,.13,.09)],9:[(.35,.30,.17,.11)]},cracks={1:[(.35,.12)],4:[(-.45,-.10)],8:[(.55,.12)]})
def UPSTAIR():
    sys.dont_write_bytecode=True; sys.path.insert(0,W0+'src'); from favela_res import worn_lane as WL_
    tr=LN3/9; at=lambda t,p:(FT3[0]+D3[0]*t+S3[0]*p,FT3[1]+D3[1]*t+S3[1]*p); lo=lambda t:side3(t,False)-.02; hi=lambda t:side3(t,True)+.02
    st=WL_.WornStair('S1_Stair3',at,[tr*i for i in range(10)],LN3+.32,4.0,.155,lo,hi,[],STAIR3['broken'],STAIR3['cracks'],[(-1,0,LN3),(1,0,LN3)],83)
    P,uv_,col=st.visible(); ms={n:bpy.data.materials.new('u'+n) for n in('Stair','StairBroken')}; gr=bpy.data.materials.get('Weed') or bpy.data.materials.new('Weed'); ms['Weed']=gr
    co_=bpy.data.collections.new('up'); sc.collection.children.link(co_); ob=WL_.build_painted(P,co_,ms,uv_,col); st.tufts().build(co_,ms)
    a_=ob.data.color_attributes['Col']; c_=np.empty(len(a_.data)*4,'f4'); a_.data.foreach_get('color',c_); c_=c_.reshape(-1,4); c_[:,:3]*=(1.13,.98,.90); a_.data.foreach_set('color',c_.ravel())   # the stair lies in open blue shade: a little warmer in the drawing
    for j,mm in enumerate(ob.data.materials): ob.data.materials[j]=stairmat('Broken' in mm.name,True)
    w_=[float(hi(t)-lo(t)) for t in(0,LN3)]; print('STAIR3 tread',round(tr,3),'width foot/head',[round(v,2) for v in w_],'steps z',[round(4+.155*(i+1),3) for i in range(10)])

def UPMAT(M):      # the new ground runs into the finished corner between y = 46.9 and 48
    a="base=mix(.35,ti('col'),tex('T_ConcreteCast_BaseColor',1.9),'OVERLAY')"; assert M.count(a)==1
    b_="'MULTIPLY'); base=paint"; assert M.count(b_)==1; M=M.replace(b_,b_+'''
        if k=='PlasterOld_BlueLayer':      # two coats of paint: the older pink one shows where the blue came off
            old_=mix(1.,ph('diff_2k.jpg',2.,ox=.6),tuple(x/m_ for x,m_ in zip((.66,.47,.42),MEAN)),'MULTIPLY'); base=mix(rng(noise(.62,11,.66),.588,.592),base,old_)
        if k=='PlasterInc_RoseReach':      # the roller stopped at arm's length
            xz=N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],xz.inputs[0]); u_=N.new('ShaderNodeMath'); u_.operation='MULTIPLY_ADD'; L(noise(5.2,2,.4,(1,1,.05)),u_.inputs[0]); u_.inputs[1].default_value=.55; L(xz.outputs[2],u_.inputs[2]); u2=N.new('ShaderNodeMath'); u2.operation='MULTIPLY_ADD'; L(noise(38,3,.7,(1,1,.12)),u2.inputs[0]); u2.inputs[1].default_value=.12; L(u_.outputs[0],u2.inputs[2])
            cem=mix(1.,ph('diff_2k.jpg',2.,ox=.6),tuple(x/m_ for x,m_ in zip((.42,.40,.37),MEAN)),'MULTIPLY'); base=mix(rng(u2.outputs[0],7.66,7.69),base,cem)'''); t_="    elif pl and c and not was:"; assert M.count(t_)==1; M=M.replace(t_,'''    elif k=='TileFacade':      # 20 cm wall tiles, some replaced by others, some fallen off
        uvm=nd('Mapping'); uvm.inputs['Scale'].default_value=(5,5,1); L(uv.outputs[0],uvm.inputs[0])
        def vm(op,x,y=None):
            n=N.new('ShaderNodeVectorMath'); n.operation=op; L(x,n.inputs[0])
            if y is not None: (L(y,n.inputs[1]) if not isinstance(y,tuple) else setattr(n.inputs[1],'default_value',y))
            return n.outputs[0]
        def ma(op,x,y): 
            n=N.new('ShaderNodeMath'); n.operation=op
            for j_,v_ in enumerate((x,y)): (L(v_,n.inputs[j_]) if not isinstance(v_,(int,float)) else setattr(n.inputs[j_],'default_value',v_))
            return n.outputs[0]
        cell=vm('FLOOR',uvm.outputs[0]); fr_=vm('SUBTRACT',uvm.outputs[0],cell); w1=N.new('ShaderNodeTexWhiteNoise'); w1.noise_dimensions='2D'; L(cell,w1.inputs['Vector']); sx_=N.new('ShaderNodeSeparateXYZ'); L(fr_,sx_.inputs[0]); a1=ma('ABSOLUTE',ma('SUBTRACT',sx_.outputs[0],.5),0); a2=ma('ABSOLUTE',ma('SUBTRACT',sx_.outputs[1],.5),0); ed=ma('MAXIMUM',a1,a2); joint=rng(ed,.476,.484)
        rad=ma('ABSOLUTE',ma('SUBTRACT',ma('ADD',a1,a2),.36),0); motif=rng(rad,.035,.02); base=mix(rng(w1.outputs[0],0,1,0,.30),c,tuple(x*.72 for x in c)); base=mix(ma('MULTIPLY',motif,.55),base,(.30,.20,.12)); other=rng(w1.outputs[0],.955,.956); base=mix(other,base,(.20,.33,.36)); base=mix(ma('MULTIPLY',joint,.85),base,(.16,.145,.125))
        cl_=N.new('ShaderNodeTexNoise'); cl_.inputs['Scale'].default_value=.33; cl_.inputs['Detail'].default_value=2; L(cell,cl_.inputs['Vector']); w2_=N.new('ShaderNodeSeparateColor'); L(w1.outputs[1],w2_.inputs[0]); gone=rng(ma('ADD',cl_.outputs[0],ma('MULTIPLY',w2_.outputs[1],.10)),.695,.697); cem=mix(1.,ph('diff_2k.jpg',.9),tuple(x/m_ for x,m_ in zip((.34,.32,.29),MEAN)),'MULTIPLY'); base=mix(gone,base,cem)
        base=mix(rng(noise(3.2,5,.65,(1,1,.07)),.52,.78,0,.45),base,tuple(x*.35 for x in c)); base=dirt(base); L(rng(gone,0,1,.42,.9),b.inputs['Roughness']); hh_=ma('SUBTRACT',1,ma('MAXIMUM',ma('MULTIPLY',joint,.35),gone)); bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.012; bp.inputs['Strength'].default_value=.8; L(hh_,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
'''+t_)
    return M.replace(a,a+"""
        im_=bpy.data.images.load(LT); im_.alpha_mode='CHANNEL_PACKED'; t=N.new('ShaderNodeTexImage'); t.image=im_; t.extension='EXTEND'; mp=nd('Mapping'); sx,sy=im_.size[0]*.005,15.6; mp.inputs['Location'].default_value=(-(15.6-sx)/sx,-32.4/sy,0); mp.inputs['Scale'].default_value=(1/sx,1/sy,1); L(geo.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); old=mix(1.,t.outputs[0],(.77,.66,.64),'MULTIPLY')
        xyz=N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],xyz.inputs[0]); jy=N.new('ShaderNodeMath'); jy.operation='MULTIPLY_ADD'; L(noise(3,6,.6),jy.inputs[0]); jy.inputs[1].default_value=.8; L(xyz.outputs[1],jy.inputs[2]); fa=N.new('ShaderNodeMath'); fa.operation='MULTIPLY'; L(rng(jy.outputs[0],47.35,47.75,1,0),fa.inputs[0]); L(rng(xyz.outputs[0],11.3,12.0,1,0),fa.inputs[1]); base=mix(fa.outputs[0],base,old)""")

_h=houses_up
def houses_up():
    _h(); f=F((15.93,47.4),(16.45,47.4)); f.box('Concrete',0,.29,-.55,0,4.8,5.546); f.box('Concrete',.29,.52,-.55,0,4.8,5.392)   # drawing only: closes the corner where the old wall piece stood
