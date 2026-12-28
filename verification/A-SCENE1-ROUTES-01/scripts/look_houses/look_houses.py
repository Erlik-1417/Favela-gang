# Proposal: every house around the lot, and the three most repeated lane houses, gets its own shape (2026-12-29, not approved yet).
# "before" is the real delivery of A-SCENE1-LOT-01: its geometry dump, .blend files and images, all read-only. "after" takes out the old houses and draws those of house_parts.py on the same walls.
# A drawing, not a production asset: its boxes overlap and touch.
# blender -b --factory-startup --python look_houses.py -- <out> <before|after> <views> [fast]
import sys,re,math
sys.argv0=list(sys.argv); HERE_='C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/look_houses/'
def rq(s,a,b): assert s.count(a)==1,(s.count(a),a[:70]); return s.replace(a,b)
E0=-.35
LV=dict(arrive=((31.5,38.35,4.3),(37.6,34.3,4.55),66,1.1),north=((37.6,29.7,4.25),(38.6,41,5.7),68,1.0),east=((33.4,33.6,4.25),(44.5,33.0,4.9),66,1.1),south=((38.6,38.9,4.4),(37.8,29.5,4.7),66,1.3),window=((38.6,32.6,4.25),(31.0,34.4,4.7),62,1.3),
  over=((38.5,13,27),(38.6,36.5,3.2),42,.0),over_n=((35.5,24.5,15.5),(39.8,41.5,4.6),52,.1),market=((25.0,38.75,4.3),(28.6,36.3,4.35),68,1.4),
  row=((37.6,33.6,4.3),(37.4,42,6.6),66,1.0),f1=((35.6,36.0,4.3),(33.4,40.2,7.0),72,1.1),f23=((38.2,36.3,4.3),(38.3,42,6.3),74,1.0),back=((43.2,38.6,4.3),(46.6,45.2,5.3),62,.9),f7=((42.7,37.4,4.3),(47.6,36.2,4.9),66,1.0),a4=((38.6,33.4,4.3),(43.6,30.4,5.4),66,1.1),n2=((38.3,32.0,4.25),(38.9,27.6,4.5),62,1.3),far=((41.9,36.8,4.4),(56,40.6,5.6),46,.9),
  lane=((23.4,47.4,5.5),(23.7,40.5,5.1),66,2.5),backn=((24.9,38.4,4.7),(23.1,44.0,5.7),66,2.2),end=((15.2,28.2,3.45),(17.0,34.6,4.6),64,2.3),turn=((14.9,48.9,7.2),(10.6,50.6,7.75),68,2.3),turn2=((10.6,48.9,7.2),(14.6,50.4,7.7),68,2.3),c4=((14.3,31.7,3.5),(17.7,34.0,5.3),72,2.3),c1=((26.3,37.7,4.4),(21.6,39.9,6.0),66,1.3),plan=((40,38,40),(40,38.01,3.2),40,.0))
for k in LV: LV[k]=(*LV[k][:3],LV[k][3]+E0)
p_=open(HERE_+'../look_paint_edge/look_paint_edge.py',encoding='utf8').read().replace('a-scene1-lane-05','a-scene1-lot-01')
i=p_.index("V_=dict("); p_=p_[:i]+"V_=LV"+p_[p_.index("\n",i):]
p_=rq(p_,"def HOOK(k,t,lab):\n","def HOOK(k,t,lab):\n    t,lab=HOUSEHOOK(k,t,lab)\n    if not len(t): return t,lab\n")
p_=rq(p_,"_(Low|Up|C01|C03|C04|D02|D04)$","_(Low|Up|C01|C03|C04|D02|D04|Lot)$")
p_=rq(p_,"MP={'Render_Rain':","MP={'DoorStep':'Concrete','Gate_Paint':'Gate_Blue','Gate_LotBlue':'Gate_Blue','Gate_LotRust':'Gate_Rust','Gate_Steel':'Gate_Bolt','Gate_Brass':'Gate_Lock','Lot_Lock':'Gate_Lock','Gate_Wood':'Plank_0','Render_LotSplash':'Render_Splash','Render_LotGrey':'Render_Grey','Shutter_Box':'Shutter_LotGrey','PlasterOld_LotTurq':'PlasterOld_Turq','PlasterOld_LotWhite':'PlasterOld_White','PlasterInc_LotPink':'PlasterInc_Pink','Dado_LotNavy':'Dado_Navy','Dado_LotTurq':'Dado_Turq','Render_Rain':")
p_=rq(p_,"exec(s[:s.index(\"FT,HD=np.array\")])","s=s.replace('Foliage|S1_Age3|Spot','Foliage|Spot'); exec(s[:s.index(\"FT,HD=np.array\")])")
p_=rq(p_,"if NEW_: edge()","if NEW_: exec(open(HERE_+'house_parts.py',encoding='utf8').read(),globals()); HOUSES_()")
p_=rq(p_,"C.update(UPCOL)\")\nexec(m_)","C.update(UPCOL); C.update(HCOL)\")\nexec(m_)\nexec(open(HERE_+'house_mats.py',encoding='utf8').read())")
m0="exec(m_)\nexec(open(HERE_"; p_=rq(p_,m0,"m_=rp(m_,\"'Brick_Red':(.4,.18,.1),\",\"'Brick_Red':(.4,.18,.1),**HCOL2,\")\n"+m0)
p_=rq(p_,"('lane_up',('S1_LaneUp','S1_Stair3'))","('lane_up',('S1_LaneUp','S1_Stair3')),('lot',BL),('market',BM)")
p_=rq(p_,"n=mm.name.split('.')[0]\n        if n not in IMG: f=","n=mm.name.split('.')[0]\n        if n in PROPS: ob.data.materials[j]=propmat(n,ob.data.uv_layers[0].name); cutpaint(ob,n); continue\n        if n not in IMG: f=")
BL=('S1_LotGround','S1_Goal_Pile_A','S1_Goal_Pile_B','S1_Goal_Ball','S1_Fretes_Paint'); BM=('S1_mkt_Paint','S1_mkt_Fruit','S1_mkt_WindowGoods')
PROPS={'S1_Lot_Props':'T_S1_Lot_Props_Base.png','S1_Lot_Fretes':'T_S1_Lot_Fretes.png','S1_Market_Paint':'T_S1_Market_Paint.png','S1_Market_Goods':'T_S1_Market_Goods.png'}
OLD=re.compile(r'S1_(F1|F23|F4|F5|F6|F7|A4|N2|G1|G2|C1|C2|C4)_(Cracks|Details|Openings|Roof|Structure|Walls)$|S1_Lot_Steps$|S1_Lot_Wires$')
def HOUSEHOOK(k,t,lab):
    if k in BL+BM or 'after' in sys.argv0 and OLD.match(k): return t[:0],lab[:0]
    return t,lab
HCOL=dict(PlasterOld_LotBlue=(.33,.43,.60),PlasterOld_LotCream=(.80,.73,.58),Dado_LotRed=(.46,.12,.08),PlasterOld_LotRose=(.68,.42,.38),PlasterOld_LotLime=(.62,.66,.44),PlasterOld_LotTerra=(.70,.37,.20),PlasterOld_LotMint=(.42,.62,.56),PlasterOld_LotMustard=(.72,.52,.20),Dado_LotBrown=(.30,.17,.11),Shutter_LotRed=(.42,.13,.10),Shutter_LotGrey=(.42,.42,.40))
HCOL.update(PlasterOld_Blue=(.42,.42,.40),PlasterInc_Blue=(.42,.43,.42),Shutter_DarkGreen=(.10,.22,.15),Shutter_Blue=(.16,.29,.44),Shutter_Ochre=(.58,.36,.12),Shutter_Red=(.38,.09,.06),Door_Metal_White=(.62,.60,.54),Door_Metal_Ochre=(.52,.33,.13),Frame_Alu=(.42,.43,.43))
HCOL2=dict(Gas_Blue=(.10,.22,.42),Gas_Grey=(.42,.42,.40),Crate_Red=(.50,.06,.05),Crate_Yellow=(.75,.50,.06),Glass_Brown=(.10,.045,.015),Shop_Steel=(.4,.4,.4),Shop_Black=(.03,.03,.03),Shop_Wood=(.30,.20,.12),Shop_Wall=(.50,.47,.38),Shop_Brass=(.42,.31,.12),Shop_Bulb=(1.,.8,.5),Shop_Glass=(.3,.33,.33),Lot_Clod=(.24,.14,.08),Lot_Crumb=(.33,.30,.26),Tape_Yellow=(.80,.52,.04),Black=(.02,.02,.02),Sign_Orange=(.80,.20,.03),Gate_DarkMetalGrey=(.06,.06,.06),Fence_Orange=(.75,.22,.04),Earth_Brown=(.26,.16,.09),Pipe_Orange=(.55,.22,.08),Plastic_Red=(.55,.05,.04),Plastic_Blue=(.05,.14,.45),TreeLeaf=(.12,.28,.07),Fabric_Yellow=(.80,.52,.06),Plastic_OffWhite=(.7,.68,.62),Rubber_Black=(.03,.03,.03),Furniture=(.30,.20,.13),Wood=(.36,.23,.13),Sign_Board=(.72,.66,.50),Glass_Window=(.3,.33,.33))
def propmat(n,uvn):
    m=bpy.data.materials.new('p_'+n); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.85; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TS+PROPS[n]); t.image.alpha_mode='CHANNEL_PACKED'; u=N.new('ShaderNodeUVMap'); u.uv_map=uvn; K(u.outputs[0],t.inputs[0]); K(t.outputs[0],b.inputs['Base Color'])
    if n in('S1_Lot_Fretes','S1_Market_Paint'): mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.45; mr.inputs[2].default_value=.6; K(t.outputs[1],mr.inputs[0]); K(mr.outputs[0],b.inputs['Alpha'])
    return m
def cutpaint(ob,n):      # keep only the painted cells of the two lettering sheets: the clear parts would darken the wall behind them in the drawing's corner shading
    if n not in('S1_Lot_Fretes','S1_Market_Paint'): return
    im=bpy.data.images.load(TS+PROPS[n]); w,h=im.size; A=np.empty(w*h*4,'f4'); im.pixels.foreach_get(A); A=A.reshape(h,w,4)[...,3]; me=ob.data; uvn=me.uv_layers[0].name; U=me.uv_layers[0].data; V=[]; Q=[]; T_=[]
    for f in me.polygons:
        P=[np.array(me.vertices[i].co) for i in f.vertices]; u=[np.array(U[i].uv) for i in f.loop_indices]
        if len(P)!=4: print('PAINT not a quad',len(P)); return
        nx,ny=[max(1,int(np.linalg.norm(P[k]-P[0])/.02)) for k in(1,3)]; bl=lambda C,a,b:(C[0]*(1-a)+C[1]*a)*(1-b)+(C[3]*(1-a)+C[2]*a)*b
        for i in range(nx):
            for j in range(ny):
                c=[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)]; t=np.array([bl(u,*q) for q in c]); x0,x1=sorted((t[:,0].min()*w,t[:,0].max()*w)); y0,y1=sorted((t[:,1].min()*h,t[:,1].max()*h))
                if A[max(0,int(y0)):int(y1)+2,max(0,int(x0)):int(x1)+2].max(initial=0)>.3: Q.append(tuple(range(len(V),len(V)+4))); V+=[tuple(bl(P,*q)) for q in c]; T_+=[tuple(q) for q in t]
    m2=bpy.data.meshes.new(n); m2.from_pydata(V,[],Q); m2.uv_layers.new(name=uvn).data.foreach_set('uv',np.array(T_,'f4').ravel()); m2.materials.append(me.materials[0]); ob.data=m2
exec(p_)
if 'check' in sys.argv0: exec(open(HERE_+'check_houses.py',encoding='utf8').read())
if 'probe' in sys.argv0:      # name of the material behind a picture point: probe view x y (0..1)
    i=sys.argv0.index('probe'); e,t,fov,_=LV[sys.argv0[i+1]]; X,Y=float(sys.argv0[i+2]),float(sys.argv0[i+3]); q=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); h=math.tan(math.radians(fov)/2); d=q@Vector(((2*X-1)*h*16/9,(1-2*Y)*h,-1)).normalized(); r=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(e)+d*.05,d); print('PROBE',r[4].name if r[0] else 'sky',tuple(round(v,2) for v in r[1]))
