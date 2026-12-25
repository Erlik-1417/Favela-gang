import bpy,sys,math,numpy as np; from mathutils import Vector; A=sys.argv[sys.argv.index("--")+1:]; D,V,spp=A[0],A[1],int(A[2]); T="C:/Users/erlik/Desktop/Favela-gang/blend/approved/textures/"; PH=D+"/../photo/painted_plaster_wall_"; new=V=="new"; sc=bpy.context.scene
LOOK=dict(PlasterOld_Turq=(.40,.56,.52),Dado_Turq=(.19,.34,.33),PlasterOld_White=(.8,.76,.67),Dado_Blue=(.20,.30,.40)); MAPS={}; IM={}
def fimg(n,a,ch=3):
    if a.ndim==2: a=np.repeat(a[...,None],3,-1)
    q=np.ones((*a.shape[:2],4),"f4"); q[...,:3]=a; i=bpy.data.images.new(n,a.shape[1],a.shape[0],alpha=False,float_buffer=True); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(q.ravel()); i.update(); return i
def pic(f,nc=False):
    if f not in IM: IM[f]=bpy.data.images.load(f); IM[f].colorspace_settings.name="Non-Color" if nc else "sRGB"
    return IM[f]
PL=PH+"diff_4k.jpg" if new else T+"T_PlasterPaint_BaseColor.png"; ii=pic(PL); q=np.empty(ii.size[0]*ii.size[1]*4,"f4"); ii.pixels.foreach_get(q); q=q.reshape(-1,4)[::97,:3]; mean=(((q+.055)/1.055)**2.4).mean(0)
for o in bpy.data.objects:
    if not o.name.startswith("XW_"): continue
    w,look=o.name[3:6],o.name[7:]
    if w not in MAPS: z=np.load(f"{D}/house/{w}_{V}.npz"); MAPS[w]=(fimg(w+"a",z["a"]),fimg(w+"w",z["w"]),fimg(w+"h",z["h"]*50+1),z["box"])
    ia,iw,ih,bx=MAPS[w]; m=bpy.data.materials.new(o.name+V); m.use_nodes=True; N=m.node_tree.nodes; Lk=m.node_tree.links.new; B=N["Principled BSDF"]
    def tex(im,sx,sz,ox=0,oz=0,clip=False):
        u=N.new("ShaderNodeUVMap"); u.uv_map="UV"; mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(sx,sz,1); mp.inputs["Location"].default_value=(ox,oz,0); t=N.new("ShaderNodeTexImage"); t.image=im; t.extension="EXTEND" if clip else "REPEAT"; Lk(u.outputs[0],mp.inputs[0]); Lk(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    sg=-1 if w=='C3W' else 1; own=lambda im:tex(im,sg/(bx[1]-bx[0]),1/(bx[3]-bx[2]),-bx[0]/(bx[1]-bx[0]),-bx[2]/(bx[3]-bx[2]),True)
    def mx(mode,f,p,q):
        n=N.new("ShaderNodeMix"); n.data_type="RGBA"; n.blend_type=mode
        for s,x in((n.inputs[0],f),(n.inputs[6],p),(n.inputs[7],q)): Lk(x,s) if hasattr(x,"is_output") else setattr(s,"default_value",x)
        return n.outputs[2]
    nm=lambda c,s:(lambda n:(setattr(n,"uv_map","UV"),setattr(n.inputs[0],"default_value",s),Lk(c,n.inputs[1]),n.outputs[0])[-1])(N.new("ShaderNodeNormalMap"))
    sp=N.new("ShaderNodeSeparateColor"); Lk(own(ia),sp.inputs[0]); of=(.37,.21) if new else (0,0); paint=mx("MULTIPLY",1.,tex(pic(PL),.5,.5,*of),(*(np.array(LOOK[look])/mean),1)); br=mx("MIX",.15,tex(pic(T+"T_BrickCeramic_BaseColor.png"),.81967,.81301),(.355,.342,.307,1))
    under=mx("MULTIPLY",1.,tex(pic(PL),1.1,1.1,.1,.6),(*(np.array([.33,.32,.30])/mean),1)) if new else (.355,.342,.307,1); Lk(mx("MULTIPLY",1.,mx("MIX",sp.outputs[1],mx("MIX",sp.outputs[0],paint,under),br),own(iw)),B.inputs["Base Color"])
    vm=N.new("ShaderNodeMix"); vm.data_type="VECTOR"; Lk(sp.outputs[1],vm.inputs[0]); Lk(nm(tex(pic(PH+"nor_gl_4k.jpg",True),.5,.5,*of),1.2) if new else nm(tex(pic(T+"T_PlasterPaint_Normal.png",True),.5,.5),1.4),vm.inputs[4]); Lk(nm(tex(pic(T+"T_BrickCeramic_Normal.png",True),.81967,.81301),1.),vm.inputs[5]); n=vm.outputs[1]
    if new: b=N.new("ShaderNodeBump"); b.inputs["Distance"].default_value=.02; Lk(own(ih),b.inputs["Height"]); Lk(n,b.inputs["Normal"]); n=b.outputs[0]; Lk(tex(pic(PH+"rough_4k.jpg",True),.5,.5,*of),B.inputs["Roughness"])
    else: B.inputs["Roughness"].default_value=.9
    B.inputs["Specular IOR Level"].default_value=.3; Lk(n,B.inputs["Normal"]); o.data.materials[0]=m
c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit="VERTICAL"; c.clip_start=.04; c.clip_end=600; co.rotation_mode="QUATERNION"
def flat(n,rgb): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*rgb,1); t.links.new(e.outputs[0],t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m
tx=bpy.data.curves.new("t","FONT"); tx.body="Foto\u011fraf s\u0131va" if new else "\u015eimdiki s\u0131va"; tx.size=.0062; ma=flat("a",(.5,.5,.5)); tx.materials.append(ma); to=bpy.data.objects.new("t",tx); pm=bpy.data.meshes.new("p"); pm.from_pydata([(-.0010,-.0028,-.0002),(.0435,-.0028,-.0002),(.0435,.0070,-.0002),(-.0010,.0070,-.0002)],[],[(0,1,2,3)]); pm.materials.append(flat("b",(.004,.004,.004))); po=bpy.data.objects.new("p",pm)
for ob in(to,po): sc.collection.objects.link(ob); ob.parent=co; ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="HIP"; pr.get_devices(); [setattr(d,"use",d.type=="HIP") for d in pr.devices]; sc.cycles.device="GPU"; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.denoising_input_passes="RGB_ALBEDO_NORMAL"; sc.cycles.denoising_prefilter="ACCURATE"; sc.render.resolution_percentage=int(A[3]); sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=94
for n,e,t,fov,ex in(("house",(12.65,35.45,5.0),(9.75,39.4,7.15),68,1.35),("lane",(10.35,36.6,5.9),(10.35,44,6.1),64,1.4)):
    [setattr(o,'hide_render',n=='house') for o in bpy.data.objects if o.name.startswith('Figure')]; c.angle=math.radians(fov); co.location=e; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat("-Z","Y"); sc.view_settings.exposure=ex; k=math.tan(math.radians(fov/2))/math.tan(math.radians(30)); s=k; to.scale=po.scale=(s,s,1); to.location=po.location=(-.0985*k,.0475*k,-.1); sc.render.filepath=f"{D}/house/{n}_{V}.jpg"; bpy.ops.render.render(write_still=True)
print("DONE",V,mean)
