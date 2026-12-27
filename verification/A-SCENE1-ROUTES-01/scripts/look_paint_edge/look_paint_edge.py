# Proposal after the Owner's walk of A-SCENE1-LANE-05 (2026-12-27): the front paint of CL08_D02 ends in a ruler-straight strip on the side wall; after: it wraps around the corner and breaks off unevenly.
# Reads the delivery (geometry dump, .blend files, images), read-only. A drawing, not a production asset: its boxes overlap and touch.
# blender -b --factory-startup --python look_paint_edge.py -- <out> <before|after> edge,edge_near,strip [fast]
import sys,re,math,bpy,numpy as np
OUT,MODE,VIEWS=sys.argv[sys.argv.index('--')+1:][:3]; FASTQ='fast' in sys.argv; NEW_=MODE=='after'
R0='C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/'; A='C:/Users/erlik/Desktop/archer/'; W=A+'Favela-gang-a-scene1-lane-05/'; TS=W+'unity/FavelaURPTest/Assets/Favela/Textures/Scene1/'
V_=dict(edge=((23.75,46.2,4.88),(24.95,48.4,6.15),64,2.4),edge_near=((23.95,47.05,4.95),(24.75,48.6,6.05),60,2.4),strip=((14.9,24.0,2.75),(12.7,24.4,1.75),62,2.4))
s=open(R0+'look_lane_stairs.py',encoding='utf8').read()
def rp(s,a,b): assert s.count(a)>=1,a[:60]; return s.replace(a,b)
s=rp(s,'unity-copies/a-scene1-lane-01/work','unity-copies/a-scene1-lane-05/work'); s=rp(s,'archer/Favela-gang-a-scene1-lane-01/','archer/Favela-gang-a-scene1-lane-05/')
s=rp(s,"MP={","MP={'Render_Rain':'Render_Grey','Trim_Turq':'Dado_Turq',"); s=rp(s,"re.sub('_Low$','',m) if m!='Lane_Low'","re.sub('_(Low|Up|C01|C03|C04|D02|D04)$','',m) if m!='Lane_Low'")
s=rp(s,"        for m in np.unique(lab): add(str(m),t[lab==m])","        t,lab=HOOK(k,t,lab)\n        for m in np.unique(lab): add(str(m),t[lab==m])")
sys.argv=['x','--',OUT,'before',VIEWS]+(['fast'] if FASTQ else [])
B1=(8.0,33.6,12.4,38.2); B2=(16.0,34.6,22.6,39.0); inb=lambda q,b:(q[...,0]>b[0]).all(-1)&(q[...,0]<b[2]).all(-1)&(q[...,1]>b[1]).all(-1)&(q[...,1]<b[3]).all(-1)
def HOOK(k,t,lab):
    if k in('S1_Lane','S1_LaneLow','S1_LaneUp','S1_Stair1','S1_Stair2','S1_Stair3'): return t[:0],lab[:0]      # these come from the .blend files, with their images
    if not NEW_: return t,lab
    if k=='CL08_D02_Walls':       # the 15 cm end of the front wall becomes brick like the side; paint and plaster are laid on in edge()
        n_=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n_/=np.maximum(np.linalg.norm(n_,axis=1),1e-9)[:,None]; c=t.mean(1); q=(abs(n_@np.array([-.307,-.952,0]))>.99)&(c[:,0]<24.65)&(c[:,1]<48.6); print('CAP',int(q.sum()),set(lab[q])); lab=np.where(q,'Brick',lab)
    return t,lab
exec(s[:s.index("FT,HD=np.array")])
MODE='after' if NEW_ else 'before'      # the older script reset it
grab(); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def side(p,q,to):      # wall frame whose outward side looks at the point `to`
    f=F(p,q); return f if (np.array([*to,0])-f.p)@f.n>0 else F(q,p)
def wave(m,f,s0,s1,z0,z1,n,tilt=0.,amp=.009,pitch=.075):
    S_=np.linspace(s0,s1,int((s1-s0)/pitch*10)+1); N_=n+amp*np.sin((S_-s0)/pitch*2*np.pi); zz=lambda s,z:z+tilt*(s-s0)
    for a,b,c,d in zip(S_,S_[1:],N_,N_[1:]):
        for o in(0,-.0015): v=[f.w(a,c+o,zz(a,z0)),f.w(b,d+o,zz(b,z0)),f.w(b,d+o,zz(b,z1)),f.w(a,c+o,zz(a,z1))]; add(m,[(v[0],v[1],v[2]),(v[0],v[2],v[3])])
def rod(m,p,q,r,n=8):
    p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); v=np.cross(d,u); c=[(u*math.cos(k*2*math.pi/n)+v*math.sin(k*2*math.pi/n))*r for k in range(n)]
    for i in range(n): a,b=c[i],c[(i+1)%n]; add(m,[(p+a,q+b,p+b),(p+a,q+a,q+b),(p,p+a,p+b),(q,q+b,q+a)])
def link(m,c,ax,up,L=.034,w=.011,r=.0032):
    P_=[c+ax*(math.cos(a)*w)+up*(math.sin(a)*w+(L/2-w)*np.sign(math.sin(a)+1e-9)) for a in np.linspace(0,2*math.pi,13)]
    for p,q in zip(P_,P_[1:]): rod(m,p,q,r,5)
def yard_gate():       # S1_Closure_i: boards of different age, one sheet nailed over the rotten foot, chain and lock. It never opens.
    f=side((8.94,34.83),(9.90,34.20),(11,36.2)); L=f.L; r=np.random.default_rng(5); up=np.array([0,0,1.])
    f.box('Gate_Back',.0,L,-.075,-.07,3.9,5.98)
    for a in(-.02,L-.075): f.box('Plank_3',a,a+.095,-.075,.02,3.8,6.17+(.05 if a<0 else 0))
    s_=.085; i=0
    while s_<L-.10:
        w=min(float(r.uniform(.085,.145)),L-.085-s_); z1=6.06+float(r.uniform(-.09,.05)); z0=4.13+float(r.uniform(-.01,.05)); n0=float(r.uniform(-.004,.004)); lean=float(r.uniform(-.006,.006))
        a,b=s_,s_+w; v=[f.w(a+q*lean,n0+n,z) for n in(-.022,0) for z,q in((z0,0),(z1,1))]+[f.w(b+q*lean,n0+n,z+float(r.uniform(-.012,.012))) for n in(-.022,0) for z,q in((z0,0),(z1,1))]
        A0,A1,B0,B1,C0,C1,D0,D1=v; add('Plank_%d'%(i%4),[t for q in((B0,D0,D1,B1),(C0,A0,A1,C1),(A0,B0,B1,A1),(D0,C0,C1,D1),(B1,D1,C1,A1)) for t in((q[0],q[1],q[2]),(q[0],q[2],q[3]))])
        for z in(4.55,5.25,5.85): rod('Gate_Rust',f.w(a+w*.5,n0-.002,z),f.w(a+w*.5,n0+.003,z),.005,6)
        s_=b+float(r.uniform(.005,.013)); i+=1
    for z in(4.52,5.22,5.82): f.box('Plank_2',.05,L-.05,-.055,-.022,z,z+.07)
    wave('Gate_Sheet',f,.30,.93,4.15,4.93,.016,.05)
    for a,z in((.34,4.86),(.62,4.89),(.90,4.90),(.35,4.40),(.89,4.45)): rod('Gate_Rust',f.w(a,.02,z),f.w(a,.031,z),.011,8)
    for z in(4.75,5.62): f.box('Gate_Rust',.03,.36,.001,.007,z,z+.038); rod('Gate_Rust',f.w(.045,.012,z-.02),f.w(.045,.012,z+.06),.012)
    c=L-.115; zc=5.30
    for j in range(17):
        a=j/16*2*math.pi; p=f.w(c+.075*math.cos(a),.022+.012*math.sin(a*2),zc+.045*math.sin(a)-.02*abs(math.cos(a))); tg=f.a*(-math.sin(a)*.075)+up*(math.cos(a)*.045); tg/=np.linalg.norm(tg); link('Gate_Chain',p,(f.n if j%2 else np.cross(tg,f.n)),tg)
    f.box('Gate_Lock',c-.026,c+.026,.030,.052,zc-.155,zc-.095); P_=[f.w(c+.017*math.cos(a),.041,zc-.095+.036*math.sin(a)) for a in np.linspace(0,math.pi,9)]; [rod('Gate_Chain',p,q,.0045,6) for p,q in zip(P_,P_[1:])]
def iron_gate():       # S1_GateLeaf: frame of square tube, folded sheet, hinges, a sliding bolt and a handle. It opens (key G).
    f=side((17.005,36.115),(18.0,35.0),(19,38)); L=f.L; b=2.87; t=4.96
    for a in(0,L-.07): f.box('Gate_Rust',a,a+.07,-.035,.035,2.6,5.04)
    f.box('Gate_Rust',0,L,-.034,.034,4.99,5.045)
    l0,l1=.085,L-.085; f.box('Gate_Blue',l0,l1,-.004,.004,b,t)
    for s0,s1,z0,z1 in((l0,l1,t-.045,t),(l0,l1,b,b+.045),(l0,l1,3.78,3.825),(l0,l0+.045,b,t),(l1-.045,l1,b,t)): f.box('Gate_Blue',s0,s1,-.021,.021,z0,z1)
    n=9
    for i in range(1,n): x=l0+.045+(l1-l0-.09)*i/n; [f.box('Gate_Blue',x-.013,x+.013,-.013,.013,z0,z1) for z0,z1 in((b+.045,3.78),(3.825,t-.045))]
    for z in(3.15,4.05,4.72): rod('Gate_Rust',f.w(l0-.008,.026,z-.05),f.w(l0-.008,.026,z+.05),.013,10); rod('Gate_Rust',f.w(l0-.008,-.026,z-.05),f.w(l0-.008,-.026,z+.05),.013,10)
    for d in(1,-1):
        g=lambda s,n_,z:f.w(s,n_*d,z); lo=lambda a,b_:(min(a*d,b_*d),max(a*d,b_*d))
        f.box('Gate_Rust',l1-.30,l1-.06,*lo(.021,.026),3.88,3.97)
        rod('Gate_Bolt',g(l1-.33,.038,3.925),g(l1+.055,.038,3.925),.009,10); rod('Gate_Bolt',g(l1-.22,.038,3.925),g(l1-.22,.085,3.925),.007,8)
        for x in(l1-.27,l1-.10): f.box('Gate_Rust',x,x+.022,*lo(.024,.052),3.905,3.945)
        rod('Gate_Bolt',g(l1-.13,.024,4.10),g(l1-.13,.065,4.10),.008,8); rod('Gate_Bolt',g(l1-.13,.024,4.30),g(l1-.13,.065,4.30),.008,8); rod('Gate_Bolt',g(l1-.13,.065,4.09),g(l1-.13,.065,4.31),.009,8)
    f.box('Gate_Primer',.36,.78,.013,.017,b+.05,3.30); f.box('Gate_Primer',.62,1.02,-.017,-.013,b+.05,3.22)      # a patch welded over the rusted foot, on both sides
def step():            # one worn block over the whole width, level, its foot in the ground
    x0,x1,y0,y1=9.36,10.46,50.10,50.56; zt=5.885; r=np.random.default_rng(3); nx,ny=56,16; X=np.linspace(x0,x1,nx); Y=np.linspace(y0,y1,ny); from mathutils import noise as mn
    def P_(x,y):
        e=min(y-y0,(x-x0)*1.,(x1-x)*1.); w=.5+.5*mn.noise(Vector((x*7,y*7,2.))); c=.012+.016*max(0,w-.45); d=c*max(0,1-e/.03)**1.6; wear=.010*math.exp(-((x-9.9)/.22)**2)*max(0,1-(y-y0)/.25); return (x+.004*mn.noise(Vector((x*9,y*5,0))),y+(.006*mn.noise(Vector((x*8,0,1.))) if y<y0+.03 else 0),zt-d-wear+.0025*mn.noise(Vector((x*16,y*16,0))))
    G_=[[P_(x,y) for x in X] for y in Y]
    for j in range(ny-1):
        for i in range(nx-1): a,b,c,d=G_[j][i],G_[j][i+1],G_[j+1][i+1],G_[j+1][i]; add('Step_Conc',[(a,b,c),(a,c,d)])
    ed=[G_[0][i] for i in range(nx)]; dn=lambda p:(p[0],p[1],5.5)
    for E_ in(ed,[G_[j][nx-1] for j in range(ny)],[G_[j][0] for j in range(ny)][::-1]): [add('Step_Conc',[(q,p,dn(p)),(q,dn(p),dn(q))]) for p,q in zip(E_,E_[1:])]
def edge():      # plaster on the side wall: long at the top, thin and ragged lower down, a grey rim where it broke off
    from mathutils import noise as mn
    p0=np.array([24.36,48.42,0]); a=np.array([.952,-.307,0]); a/=np.linalg.norm(a); n_=np.array([-.307,-.952,0]); n_/=np.linalg.norm(n_); P0=np.array(CORNER+[0]); H=.004
    N=lambda x,y,z:mn.noise(Vector((x,y,z)))
    def W_(z):       # width of the paint at height z
        b=np.interp(z,[4.48,5.0,5.25,5.45,5.65,5.85,6.05,6.25,6.45,6.75,7.0,7.28],[-.1,-.1,.03,.11,.02,-.08,-.03,.10,.27,.34,.22,.40]); return b+.085*N(z*2.6,1.7,0)+.035*N(z*8,4.,0)+.014*N(z*26,9.,0)
    cells={}
    for j in range(int((7.28-4.48)/H)):
        z=4.48+j*H; 
        for i in range(int(.75/H)):
            s_=i*H; w=W_(z+H/2)+.02*N(s_*22,z*22,3.); hole=N(s_*7,z*7,11.)>.50 and s_>.05; r=.022+.03*max(0,N(z*6,s_*6,5.)+.3)
            if w<=0: r=max(0,r+w*.6)
            k='PlasterInc_Sage' if s_<w and not hole else ('Render_Grey' if s_<w+r else None)
            if k: cells[i,j]=k
    for (i,j),k in cells.items():
        d=.009 if k[0]=='P' else .005; z=4.48+j*H; q=lambda s_,o,zz:tuple(P0+a*s_+n_*o+np.array([0,0,zz])); A_,B_=i*H-(.0 if i else .002),i*H+H
        v=(q(A_,d,z),q(B_,d,z),q(B_,d,z+H),q(A_,d,z+H)); add(k,[(v[0],v[1],v[2]),(v[0],v[2],v[3])])
        for (di,dj),e in(((1,0),((B_,z),(B_,z+H))),((-1,0),((A_,z+H),(A_,z))),((0,1),((B_,z+H),(A_,z+H))),((0,-1),((A_,z),(B_,z)))):
            if cells.get((i+di,j+dj))!=k: v=(q(e[0][0],d,e[0][1]),q(e[0][0],0,e[0][1]),q(e[1][0],0,e[1][1]),q(e[1][0],d,e[1][1])); add('Render_Grey',[(v[0],v[1],v[2]),(v[0],v[2],v[3])])
CORNER=[24.36,48.42]
if NEW_: edge()
# ------------------------------------------------------------ ground: the delivered images; after: the unpainted grey is filled
def load(f):
    im=bpy.data.images.load(TS+f); w_,h_=im.size; a=np.empty(w_*h_*4,'f4'); im.pixels.foreach_get(a); return a.reshape(h_,w_,4)
def raster(obs,box,R=.005):
    x0,y0,x1,y1=box; Wp,Hp=round((x1-x0)/R),round((y1-y0)/R); O_=np.full((Hp,Wp,3),np.nan,'f4')
    for ob in obs:
        me=ob.data; P=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)@np.array(ob.matrix_world.to_3x3()).T+np.array(ob.matrix_world.translation); me.calc_loop_triangles(); uv=me.uv_layers[0].data; TT={}
        for t in me.loop_triangles:
            p=P[list(t.vertices)][:,:2]; lo=p.min(0); hi=p.max(0)
            if hi[0]<x0 or lo[0]>x1 or hi[1]<y0 or lo[1]>y1: continue
            m=me.materials[t.material_index].name.split('.')[0]
            if m not in TT: TT[m]=load('T_'+m+'_BaseSmooth.png')
            q=np.array([uv[l].uv[:] for l in t.loops]); a,b,c=p; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(d)<1e-9: continue
            i0,i1=max(0,int((lo[0]-x0)/R)),min(Wp,int((hi[0]-x0)/R)+2); j0,j1=max(0,int((lo[1]-y0)/R)),min(Hp,int((hi[1]-y0)/R)+2); X,Y=np.meshgrid(x0+(np.arange(i0,i1)+.5)*R,y0+(np.arange(j0,j1)+.5)*R)
            u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; k=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001); U=q[0]+u[...,None]*(q[1]-q[0])+v[...,None]*(q[2]-q[0]); T_=TT[m]; h_,w_=T_.shape[:2]
            O_[j0:j1,i0:i1][k]=T_[np.clip((U[...,1]*h_).astype(int),0,h_-1),np.clip((U[...,0]*w_).astype(int),0,w_-1)][...,:3][k]
    return O_
def blur(a,n):
    for ax in(0,1):
        for _ in range(2): c=np.cumsum(np.concatenate([np.repeat(np.take(a,[0],ax),n+1,ax),a,np.repeat(np.take(a,[-1],ax),n,ax)],ax),ax); a=(np.take(c,range(2*n+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*n-1),ax))/(2*n+1)
    return a
def fill(O_,box,src,R=.005):
    x0,y0,x1,y1=src; i0,i1,j0,j1=[round(v/R) for v in(x0-box[0],x1-box[0],y0-box[1],y1-box[1])]; S_=O_[j0:j1,i0:i1]; assert not np.isnan(S_).any(),'source has holes'
    S_=np.concatenate([S_,S_[::-1]],0); S_=np.concatenate([S_,S_[:,::-1]],1); H_,W_=O_.shape[:2]; C_=S_[np.arange(H_)[:,None]%S_.shape[0],np.arange(W_)[None]%S_.shape[1]]
    g=np.nan_to_num(O_,nan=.35); flat=np.isnan(O_[...,0])|((np.ptp(g,axis=2)<.012)&(g.mean(2)<.375)&(np.abs(g-blur(g,4)).max(2)<.012)); a=np.clip(blur(flat.astype('f4'),26)*2.6,0,1)[...,None]; a=a*a*(3-2*a); print('FILL',box,'flat %.1f %%'%(100*flat.mean())); return g*(1-a)+C_*a,a[...,0]
def planar(name_,box,Om,obs):      # the same faces with the filled image, laid on from above
    x0,y0,x1,y1=box; O_=Om[0]; im=bpy.data.images.new(name_,O_.shape[1],O_.shape[0]); im.pixels.foreach_set(np.concatenate([O_,np.ones((*O_.shape[:2],1),'f4')],2).astype('f4').ravel()); im.pack(); m=gmat(name_,im,'Fix')
    for ob in obs:
        me=ob.data; P=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)@np.array(ob.matrix_world.to_3x3()).T+np.array(ob.matrix_world.translation); L=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',L); Q=(P[L][:,:2]-(x0,y0))/(x1-x0,y1-y0); u=me.uv_layers.get('Fix') or me.uv_layers.new(name='Fix'); u.data.foreach_set('uv',Q.astype('f4').ravel()); me.materials.append(m); n=0
        for f in me.polygons:
            if ((q:=P[list(f.vertices)][:,:2])>(x0,y0)).all() and (q<(x1,y1)).all(): f.material_index=len(me.materials)-1; n+=1
        print('GROUND',ob.name,n,'faces')
def gmat(n,im,uvn,rough=.92,tint=(.77,.66,.64)):
    m=bpy.data.materials.new('g_'+n); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough; im.alpha_mode='CHANNEL_PACKED'; t=N.new('ShaderNodeTexImage'); t.image=im; u=N.new('ShaderNodeUVMap'); u.uv_map=uvn; K(u.outputs[0],t.inputs[0])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; K(t.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*tint,1); g=N.new('ShaderNodeNewGeometry'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=60; no.inputs['Detail'].default_value=6; K(g.outputs['Position'],no.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.006; bp.inputs['Strength'].default_value=.5; K(no.outputs[0],bp.inputs['Height']); K(bp.outputs[0],b.inputs['Normal'])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.25; r=N.new('ShaderNodeMapRange'); K(ao.outputs['AO'],r.inputs[0]); [setattr(r.inputs[j+1],'default_value',v) for j,v in enumerate((.95,.5,0,.5))]; y=N.new('ShaderNodeMix'); y.data_type='RGBA'; K(r.outputs[0],y.inputs[0]); K(x.outputs[2],y.inputs[6]); y.inputs[7].default_value=(.10,.075,.055,1); K(y.outputs[2],b.inputs['Base Color']); return m
# ------------------------------------------------------------ materials of the earlier drawings
i=s.index("M=cut(src,\"C={'PlasterOld_Sage'"); j=s.index("c=bpy.data.cameras.new('c'); co=",i); m_=s[i:j]
u=open(R0+'look_lane_up/up_parts.py',encoding='utf8').read(); UPCOL={}; exec(u[u.index('UPCOL.update('):u.index('\n',u.index('UPCOL.update('))]); exec(u[u.index('def UPMAT(M):'):u.index('\n_h=houses_up')])
m_=rp(m_,"exec(M[:M.index(\"IM={}\")])","M=UPMAT(M); exec(M[:M.index(\"IM={}\")]); C.update(UPCOL)")
exec(m_)
exec(open(R0+'look_lane_fix/fix_mats.py',encoding='utf8').read())
L_=[]
for f_,obs in(('corner',('S1_Lane','S1_Stair2')),('lane_low',('S1_LaneLow','S1_Stair1')),('lane_up',('S1_LaneUp','S1_Stair3'))):
    with bpy.data.libraries.load(W+f'blend/active/favela_scene1_{f_}_r1.blend') as (a_,b_): b_.objects=list(obs)
    for o in obs: ob=bpy.data.objects[o]; sc.collection.objects.link(ob); L_.append(ob)
bpy.context.view_layer.update(); G3={o.name:o for o in L_}
if 0: FI=fill(raster([G3['S1_LaneLow'],G3['S1_LaneUp']],B2),B2,(20.0,37.45,21.4,38.7)); RY=raster([G3['S1_Lane']],B1)
IMG={}
for ob in L_:
    for j,mm in enumerate(ob.data.materials):
        n=mm.name.split('.')[0]
        if n not in IMG: f='T_'+n+('_Base.jpg' if 'Stair' in n else '_BaseSmooth.png'); IMG[n]=gmat(n,bpy.data.images.load(TS+f),ob.data.uv_layers[0].name)
        ob.data.materials[j]=IMG[n]
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.clip_start=.05; c.clip_end=600; sc.cycles.samples=16 if FASTQ else 40
for v in VIEWS.split(',') if isinstance(VIEWS,str) else VIEWS:
    e,t,fov,ex=V_[v]; c.angle=math.radians(fov); co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.view_settings.exposure=ex; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93; sc.render.filepath=f'{OUT}/{v}_{MODE}.jpg'; bpy.ops.render.render(write_still=True)
print('NOLOOK',[k for k in by if k not in C and k not in COL][:80])
