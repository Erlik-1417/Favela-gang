# One wall section of S1_E3 (south wall), drawn twice: side=old rebuilds the delivered Unity material, side=photo uses the photo plaster with sharp broken edges.
import bpy,sys,math,numpy as np; A=sys.argv[sys.argv.index("--")+1:]; D,side,spp=A[0],A[1],int(A[2]); sys.path.insert(0,D); from noise import *
T="C:/Users/erlik/Desktop/archer/Favela-gang-a-scene1-corner-01/unity/FavelaURPTest/Assets/Favela/Textures/"; PH=D+"/../photo/painted_plaster_wall_"
X0,X1,Z0,Z1,BAND,GY=6.95,9.15,4.70,7.20,5.75,4.72; R=1400; W,H=round((X1-X0)*R),round((Z1-Z0)*R); xs=X0+(np.arange(W)+.5)/R; zs=Z0+(np.arange(H)+.5)/R
def grid(r): a,b=np.arange(X0-.05,X1+.06,1/r),np.arange(Z0-.05,Z1+.06,1/r); return a,b,*np.meshgrid(a,b)
def up(F,a,b,x=None,z=None):
    x,z=(xs,zs) if x is None else (x,z); i=(x-a[0])/(a[1]-a[0]); j=(z-b[0])/(b[1]-b[0])
    if x is xs: j=j[:,None]; i=i[None,:]
    i0=np.clip(i.astype(int),0,len(a)-2); j0=np.clip(j.astype(int),0,len(b)-2); fi,fj=i-i0,j-j0; return (F[j0,i0]*(1-fi)+F[j0,i0+1]*fi)*(1-fj)+(F[j0+1,i0]*(1-fi)+F[j0+1,i0+1]*fi)*fj
a,b,X,Z=grid(200); P=(-X,Z,np.full_like(X,-39.2)); m=vn(P[0]*.18,P[1]*.18,P[2]*.18)*.65+vn(P[0]*.558+17,P[1]*.558+17,P[2]*.558+17)*.35; h=Z-GY
sv=vn(X*1.6,Z*.22,3.7); sb=vn(X*.592,Z*.6,11.3); wm=1+(m*2-1)*.11; W3=np.array([.7,.62,.52]); lin=lambda c:np.where(np.array(c)<=.04045,np.array(c)/12.92,((np.array(c)+.055)/1.055)**2.4); mix=lambda p,q,t:p*(1-t[...,None])+q*t[...,None]; one=np.ones(3)
g=np.clip(ss(.52,.86,sv)*(.55+.45*sb)*.3*(.75+.5*m),0,1); th=ss(.56,.86,vn(X*3.5,Z*.35,29.1))*ss(.3,.7,vn(X*.6,Z*.5,47.3))*ss(.6,2.6,h)*.62
edge=np.maximum(.5*(.45+1.1*fbm(P[0]*.9+3.1,3.1,P[2]*.9+3.1))*(.7+.6*vn(X*1.7,0,19.)),.05); t=(h-(fbm(X*3.2,Z*2.2,61.)-.5)*.3)/edge; blot=.65+.35*vn(P[0]*3.7+5,P[1]*3.7+5,P[2]*3.7+5); body=(1-ss(.55,1,t))*(1-.3*np.clip(t,0,1))*blot; tide=ss(.75,.95,t)*(1-ss(.95,1.1,t)); spl=(1-ss(0,.25,h))*(.55+.45*vn(P[0]*9,P[1]*9,P[2]*9)); dm=np.clip((body*.95+spl*.45+tide*.15)*.4,0,1); mold=ss(.5,.72,fbm(P[0]*1.7+17,P[1]*1.7+17,P[2]*1.7+17))
wea=mix(one,lin(W3),g)*mix(one,lin([.5,.45,.4]),th)*mix(one,mix(lin([.42,.37,.3]),lin([.33,.36,.27])*np.ones((*X.shape,3)),mold),dm)*1.0
WM=np.stack([up(wm,a,b)*up(wea[...,k],a,b) for k in range(3)],-1); field=peel(*P,1.23)
if side=="old":
    d=up(field,a,b)-np.where(zs>BAND,.645,.72)[:,None]; aa=.0035; mw=.014*(.45+1.1*up(vn(P[0]*2.3+3.3,P[1]*2.3+3.3,P[2]*2.3+3.3),a,b)); under=ss(-aa,aa,d); brick=ss(mw-aa,mw+aa,d); lip=np.clip(ss(-.022,-.004,d)-under,0,1); height=np.zeros_like(d); shade=1-.2*lip; crack=np.zeros_like(d)
else:
    fine=fbm(X*9,Z*9,5.)-.5; F=field+fine*.035; r=np.random.default_rng(3); gx,gz=np.meshgrid(xs,zs)
    def cell(c,sd):                                          # angular chips: every small irregular cell breaks off as a whole; also distance to the cell border
        r=np.random.default_rng(sd); n=(int(3/c)+4,int(3/c)+4); J=r.random((n[1],n[0],2)); bx,bz=X0-2*c,Z0-2*c; i=((gx-bx)/c).astype(int); j=((gz-bz)/c).astype(int); d1=np.full(gx.shape,9.,"f4"); d2=d1.copy(); px=np.zeros(gx.shape,"f4"); pz=px.copy()
        for q in(-1,0,1):
            for p in(-1,0,1):
                o=J[j+q,i+p]; cx=bx+(i+p+o[...,0])*c; cz=bz+(j+q+o[...,1])*c; e=np.hypot(gx-cx,gz-cz).astype("f4"); k=e<d1; d2=np.where(k,d1,np.minimum(d2,e)); d1=np.where(k,e,d1); px=np.where(k,cx,px); pz=np.where(k,cz,pz)
        return up(F,a,b,np.clip(px,a[0],a[-2]),np.clip(pz,b[0],b[-2])),d2-d1
    CUT=(.645+.075*np.clip((BAND+.02-zs)/.22,0,1))[:,None]; loc=up(F,a,b); c1,_=cell(.045,1); c2,_=cell(.016,2); grain=(up(fbm(X*40,Z*40,9.)-.5,a,b))*.012
    d=.45*c1+.3*c2+.25*loc+grain-CUT; s=.0012; under=ss(-s,s,d+.010); brick=ss(-s,s,.55*c1+.15*c2+.3*loc+grain-CUT-.012)*under
    crack=np.zeros(d.shape,"f4"); r=np.random.default_rng(11)
    for x,z,an,ln in((7.90,6.36,-1.75,.50),(8.16,6.62,-.55,.42),(7.84,6.62,2.75,.30),(8.28,6.98,.25,.38),(8.00,5.66,-1.2,.34),(7.93,5.70,-2.3,.22)):
        q=[(x,z)]; n=int(ln/.014); tr=an
        for k in range(n): tr+=r.normal(0,.16)+(an-tr)*.12; e=tr+r.normal(0,.42); q.append((q[-1][0]+math.cos(e)*.014,q[-1][1]+math.sin(e)*.014))
        for k in range(n):
            (ax,az),(bx,bz)=q[k],q[k+1]; w=.0011*(1-k/n)+.00035; m0=.004; i0,i1=int((min(ax,bx)-m0-X0)*R),int((max(ax,bx)+m0-X0)*R)+1; j0,j1=int((min(az,bz)-m0-Z0)*R),int((max(az,bz)+m0-Z0)*R)+1
            if i0<0 or j0<0 or i1>W or j1>H: continue
            gX,gZ=gx[j0:j1,i0:i1],gz[j0:j1,i0:i1]; vx,vz=bx-ax,bz-az; tt=np.clip(((gX-ax)*vx+(gZ-az)*vz)/(vx*vx+vz*vz),0,1); crack[j0:j1,i0:i1]=np.maximum(crack[j0:j1,i0:i1],1-ss(w*.5,w*.5+.0008,np.hypot(gX-ax-tt*vx,gZ-az-tt*vz)))
    crack*=1-under; height=-.004*under-.009*brick-.0015*crack
    def blur(q,n):
        for ax in(0,1):
            c=np.cumsum(np.concatenate([np.repeat(np.take(q,[0],ax),n+1,ax),q,np.repeat(np.take(q,[-1],ax),n,ax)],ax),ax,dtype="f8"); q=(np.take(c,range(2*n+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*n-1),ax))/(2*n+1)
        return q
    k=12; hb=blur(height,k); hb=np.roll(hb,-k//2,0); shade=1-np.clip((hb-height)/.009,0,1)*.62; shade*=1-.75*crack                    # contact shade under the broken edge, stronger below the upper lip
def img(n,arr):
    q=np.ones((H,W,4),"f4"); q[...,:arr.shape[-1]]=arr; i=bpy.data.images.new(n,W,H,alpha=False,float_buffer=True); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(q.ravel()); i.pack() if 0 else None; return i
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; IM=img("mask",np.stack([under,brick,crack],-1)); IW=img("wear",WM*shade[...,None]); IH=img("height",np.repeat(height[...,None]*50+1,3,-1))
me=bpy.data.meshes.new("w"); me.from_pydata([(X0,0,Z0),(X1,0,Z0),(X1,0,Z1),(X0,0,Z1)],[],[(0,1,2,3)]); u=me.uv_layers.new(name="m"); v=me.uv_layers.new(name="s"); [setattr(u.data[i],"uv",(me.vertices[i].co.x,me.vertices[i].co.z)) for i in range(4)]; [setattr(v.data[i],"uv",c) for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)])]; o=bpy.data.objects.new("w",me); sc.collection.objects.link(o)
M=bpy.data.materials.new("m"); M.use_nodes=True; N=M.node_tree.nodes; Lk=M.node_tree.links.new; B=N["Principled BSDF"]; me.materials.append(M)
def tex(image,sx=None,sz=None,off=(0,0),data=True):
    t=N.new("ShaderNodeTexImage"); t.image=image if not isinstance(image,str) else bpy.data.images.load(image)
    if isinstance(image,str) and data: t.image.colorspace_settings.name="Non-Color"
    uv=N.new("ShaderNodeUVMap"); uv.uv_map="s" if sx is None else "m"; mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(sx or 1,sz or 1,1); mp.inputs["Location"].default_value=(*off,0); Lk(uv.outputs[0],mp.inputs[0]); Lk(mp.outputs[0],t.inputs[0]); return t
def mx(mode,f,p,q):
    n=N.new("ShaderNodeMix"); n.data_type="RGBA"; n.blend_type=mode
    for s,x in((n.inputs[0],f),(n.inputs[6],p),(n.inputs[7],q)): Lk(x,s) if hasattr(x,"is_output") else setattr(s,"default_value",x)
    return n.outputs[2]
def nm(t,st): n=N.new("ShaderNodeNormalMap"); n.uv_map="m"; n.inputs["Strength"].default_value=st; Lk(t.outputs[0],n.inputs["Color"]); return n.outputs[0]
sp=N.new("ShaderNodeSeparateColor"); Lk(tex(IM).outputs[0],sp.inputs[0]); wear=tex(IW).outputs[0]
geo=N.new("ShaderNodeNewGeometry"); xyz=N.new("ShaderNodeSeparateXYZ"); Lk(geo.outputs["Position"],xyz.inputs[0]); gt=N.new("ShaderNodeMath"); gt.operation="GREATER_THAN"; gt.inputs[1].default_value=BAND; Lk(xyz.outputs[2],gt.inputs[0])
up_c,lo_c=np.array([.32,.56,.605]),np.array([.14,.33,.37]); f=T+"T_PlasterPaint_BaseColor.png" if side=="old" else PH+"diff_4k.jpg"; ii=bpy.data.images.load(f); q=np.empty(ii.size[0]*ii.size[1]*4,"f4"); ii.pixels.foreach_get(q); mean=lin(q.reshape(-1,4)[::97,:3]).mean(0); q=None; print("MEAN",mean)
off=(0,0) if side=="old" else (.37,.21); base=tex(f,.5,.5,off,False).outputs[0]; pl=mx("MULTIPLY",1.0,base,mx("MIX",gt.outputs[0],(*(lo_c/mean),1),(*(up_c/mean),1))); mort=tuple(lin([.63,.62,.59]))+(1,)
brk=mx("MIX",.15,tex(T+"T_BrickCeramic_BaseColor.png",.81967,.81301,data=False).outputs[0],mort)
if side!="old": conc=tex(PH+"diff_4k.jpg",1.1,1.1,(.1,.6),False).outputs[0]; mort=mx("MULTIPLY",1.0,conc,(*(np.array([.30,.285,.26])/mean),1))
col=mx("MIX",sp.outputs[1],mx("MIX",sp.outputs[0],pl,mort),brk); Lk(mx("MULTIPLY",1.0,col,wear),B.inputs["Base Color"])
nB=nm(tex(T+"T_BrickCeramic_Normal.png",.81967,.81301),1.0); nP=nm(tex(T+"T_PlasterPaint_Normal.png",.5,.5),1.4) if side=="old" else nm(tex(PH+"nor_gl_4k.jpg",.5,.5,off),1.2); vm=N.new("ShaderNodeMix"); vm.data_type="VECTOR"; Lk(sp.outputs[1],vm.inputs[0]); Lk(nP,vm.inputs[4]); Lk(nB,vm.inputs[5]); n=vm.outputs[1]
if side!="old": bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=1; bu.inputs["Distance"].default_value=.02; Lk(tex(IH).outputs[0],bu.inputs["Height"]); Lk(n,bu.inputs["Normal"]); n=bu.outputs[0]; Lk(tex(PH+"rough_4k.jpg",.5,.5,off).outputs[0],B.inputs["Roughness"])
else: B.inputs["Roughness"].default_value=.9
B.inputs["Specular IOR Level"].default_value=.3; Lk(n,B.inputs["Normal"])
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.66,.56,.42,1); w.node_tree.nodes["Background"].inputs[1].default_value=.40
l=bpy.data.lights.new("k","SUN"); l.energy=1.15; l.angle=math.radians(14); l.color=(1,.72,.42); lo=bpy.data.objects.new("k",l); sc.collection.objects.link(lo); lo.rotation_euler=(math.radians(33),0,math.radians(-52))
c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit="VERTICAL"; c.clip_start=.05

def flat(n,rgb):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*rgb,1); t.links.new(e.outputs[0],t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m
tx=bpy.data.curves.new("t","FONT"); tx.body="\u015eimdiki s\u0131va" if side=="old" else "Foto\u011fraf s\u0131va"; tx.size=.0062; tx.materials.append(flat("a",(1,1,1))); to=bpy.data.objects.new("t",tx); pm=bpy.data.meshes.new("p"); pm.from_pydata([(-.0495,.0455,-.1002),(-.0050,.0455,-.1002),(-.0050,.0555,-.1002),(-.0495,.0555,-.1002)],[],[(0,1,2,3)]); pm.materials.append(flat("b",(.01,.01,.01))); po=bpy.data.objects.new("p",pm); to.location=(-.0475,.0486,-.1)
for ob in(to,po): sc.collection.objects.link(ob); ob.parent=co; ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False
sc.render.engine="CYCLES"; sc.cycles.samples=spp; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=True; sc.render.threads_mode="FIXED"; sc.render.threads=6; sc.cycles.max_bounces=2; sc.view_settings.view_transform="Standard"; sc.render.resolution_x,sc.render.resolution_y=720,810; sc.render.image_settings.file_format="PNG"
for name,x,z,dist,fov in[q for q in(("wide",8.05,5.95,2.14,60),("near",8.72,6.35,.5,60),("break",float(A[3]),float(A[4]),.72,60))]:
    co.location=(x,-dist,z); co.rotation_euler=(math.pi/2,0,0); c.angle_y=math.radians(fov); sc.render.filepath=f"{D}/{side}_{name}.png"; bpy.ops.render.render(write_still=True)
print("DONE",side)
