# Approved look of the stair concrete and the filled dent (Owner, 2026-12-27, A-SCENE1-LANE-03). Reads the delivery of A-SCENE1-LANE-02 (worktree and geometry dump, read-only) and draws it in Blender.
# A drawing, not a production asset: stairmat() shows size, amount and contrast of stains, pits and stones; the lines with DENT show the filled ground.
# blender -b --factory-startup --python look_stair_concrete.py -- <out> <before|after> close,stair1,stair2_near,dent [fast]
import sys,bpy,numpy as np
OUT,MODE,VIEWS=sys.argv[sys.argv.index('--')+1:][:3]; FASTQ='fast' in sys.argv
A='C:/Users/erlik/Desktop/archer/'; W=A+'Favela-gang-a-scene1-lane-02/'
s=open('C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/look_lane_stairs.py',encoding='utf8').read()
def rp(s,a,b): assert s.count(a)>=1,a[:50]; return s.replace(a,b,1)
s=rp(s,"unity-copies/a-scene1-lane-01/work","unity-copies/a-scene1-lane-02/work"); s=rp(s,"archer/Favela-gang-a-scene1-lane-01/","archer/Favela-gang-a-scene1-lane-02/")
s=rp(s,"CHG=MODE!='before'","CHG=False")
s=rp(s,"MP={","MP={'Render_Rain':'Render_Grey',")
s=rp(s,"        if k in('S1_Lane_Stair'","        if k.startswith(('S1_Stair1','S1_Stair2')) and not k.endswith('_Grass'): continue\n        if DENT and k.startswith(('S1_Patch_1','TERRAIN')):\n            q=t.reshape(-1,3).copy(); a=(q[:,0]>20.85)&(q[:,0]<21.5)&(q[:,1]>15.2)&(q[:,1]<15.67)&(q[:,2]>2.0)&(q[:,2]<2.5); q[a,2]=np.maximum(q[a,2],np.interp(q[a,0],[20.85,21.07,21.12,21.45],[2.30,2.34,2.415,2.436])+(.006 if k.startswith('S1_P') else -.012)); t=q.reshape(-1,3,3)\n        if k in('S1_Lane_Stair'")
s=rp(s,"V_=dict(","V_=dict(close=((18.35,17.55,2.12),(19.75,17.35,1.72),50,1.3),dent=((21.9,14.35,3.35),(21.0,15.75,2.32),50,1.3),")
i=s.index("for v in VIEWS:\n    e,t,fov,ex=V_[v]"); main,tail=s[:i],s[i:]
DENT=MODE=='after'; sys.argv=['x','--',OUT,MODE,VIEWS]+(['fast'] if FASTQ else [])
exec(main)
def stairmat(broken,after):
    m=bpy.data.materials.new('st'); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.92; b.inputs['Specular IOR Level'].default_value=.3
    T2=W+'unity/FavelaURPTest/Assets/Favela/Textures/Scene1/T_S1_ConcreteDetail_'
    col=N.new('ShaderNodeVertexColor'); col.layer_name='Col'; uv=N.new('ShaderNodeUVMap'); uv.uv_map='UVMap'
    def im(f): t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T2+f,check_existing=True); t.image.colorspace_settings.name='Non-Color'; K(uv.outputs[0],t.inputs[0]); return t.outputs[0]
    def math(op,a,c=None,d=None,cl=False):
        n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=cl
        for j,x in enumerate((a,c,d)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[j].default_value=x
            else: K(x,n.inputs[j])
        return n.outputs[0]
    def scale(c,f):
        n=N.new('ShaderNodeVectorMath'); n.operation='SCALE'; K(c,n.inputs[0]); (setattr(n.inputs['Scale'],'default_value',f) if isinstance(f,(int,float)) else K(f,n.inputs['Scale'])); return n.outputs[0]
    base=scale(col.outputs[0],im('Grain.png')); nm=N.new('ShaderNodeNormalMap'); nm.uv_map='UVMap'; nm.inputs[0].default_value=3.6 if broken else 1.; K(im('Normal.png'),nm.inputs[1])
    if not after: K(base,b.inputs['Base Color']); K(nm.outputs[0],b.inputs['Normal']); return m
    geo=N.new('ShaderNodeNewGeometry').outputs['Position']
    def noise(sc,det,ro): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; K(geo,n.inputs['Vector']); return n.outputs[0]
    def rng(v,a,c,lo=0.,hi=1.): n=N.new('ShaderNodeMapRange'); K(v,n.inputs[0]); [setattr(n.inputs[j+1],'default_value',x) for j,x in enumerate((a,c,lo,hi))]; return n.outputs[0]
    def vor(sc,feat='F1'):
        n=N.new('ShaderNodeTexVoronoi'); n.feature=feat; n.inputs['Scale'].default_value=sc; w=N.new('ShaderNodeVectorMath'); w.operation='ADD'; j=N.new('ShaderNodeTexNoise'); j.inputs['Scale'].default_value=sc*.9; K(geo,j.inputs['Vector']); K(geo,w.inputs[0]); K(scale(j.outputs['Color'],.45/sc),w.inputs[1]); K(w.outputs[0],n.inputs['Vector']); return n
    hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.78; hs.inputs['Value'].default_value=1.12; K(base,hs.inputs['Color']); c=hs.outputs[0]
    sep=lambda v:(lambda n:(K(v.outputs['Color'],n.inputs[0]),n.outputs[0])[1])(N.new('ShaderNodeSeparateColor'))
    mid=rng(noise(11,12,.72),.32,.68,.62,1.42); sand=vor(210); sd=rng(sep(sand),0,1,.80,1.22); f=math('MULTIPLY',mid,sd)
    if broken:
        st=vor(48); s2=vor(105); shape=lambda v_,a_:math('MULTIPLY',rng(math('ADD',v_.outputs['Distance'],math('MULTIPLY',noise(160,4,.6),.30)),.56,.46),rng(sep(v_),a_,a_+.02)); on=math('MAXIMUM',shape(st,.66),math('MULTIPLY',shape(s2,.60),.8)); tone=rng(noise(23,3,.5),.35,.65,.72,1.62)
        f=math('MULTIPLY',f,math('ADD',math('MULTIPLY',on,math('SUBTRACT',tone,.86)),.86)); h=math('ADD',math('ADD',math('MULTIPLY',on,.55),math('MULTIPLY',noise(34,10,.72),1.1)),math('MULTIPLY',sep(sand),.10)); dist=.016; stg=.95
    else:
        pit=math('MAXIMUM',*[math('MULTIPLY',math('MULTIPLY',rng(math('ADD',v_.outputs['Distance'],math('MULTIPLY',noise(140,4,.6),.35)),hi_,hi_-.07),rng(sep(v_),a_,a_+.02)),rng(noise(2.2+a_,6,.6),.50,.60)) for v_,a_,hi_ in((vor(33),.80,.36),(vor(75),.72,.42))]); stain=rng(noise(3.6,12,.70),.535,.560); pale=rng(noise(2.7,12,.74),.575,.592); worn=rng(noise(17,10,.75),.55,.60)
        f=math('MULTIPLY',f,math('SUBTRACT',1,math('MULTIPLY',stain,.40))); f=math('MULTIPLY',f,math('ADD',1,math('MULTIPLY',pale,.42))); f=math('MULTIPLY',f,math('SUBTRACT',1,math('MULTIPLY',worn,.22))); f=math('MULTIPLY',f,math('SUBTRACT',1,math('MULTIPLY',pit,.62)))
        h=math('SUBTRACT',math('ADD',math('MULTIPLY',noise(26,12,.74),.55),math('MULTIPLY',sep(sand),.13)),math('ADD',math('MULTIPLY',pit,.45),math('MULTIPLY',worn,.18))); dist=.010; stg=.85
    c=scale(c,f); K(c,b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=stg; bp.inputs['Distance'].default_value=dist; K(h,bp.inputs['Height']); K(nm.outputs[0],bp.inputs['Normal']); nm.inputs[0].default_value=1.; K(bp.outputs[0],b.inputs['Normal']); return m
for f,o in(('corner','S1_Stair2'),('lane_low','S1_Stair1')):
    with bpy.data.libraries.load(W+f'blend/active/favela_scene1_{f}_r1.blend') as (a_,b_): b_.objects=[o]
    ob=bpy.data.objects[o]; sc.collection.objects.link(ob); ob.parent=None if ob.parent is None else ob.parent; bpy.context.view_layer.update(); bb=[ob.matrix_world@Vector(q) for q in ob.bound_box]; print(o,[round(min(q[i] for q in bb),2) for i in range(3)],[round(max(q[i] for q in bb),2) for i in range(3)],[m.name for m in ob.data.materials])
    for j,mm in enumerate(ob.data.materials): ob.data.materials[j]=stairmat('Broken' in mm.name,MODE=='after')
sc.cycles.samples=28; exec(tail)
