"""Finds peel scale and threshold of every new plaster, so that fallen plaster lands near the places of the approved drawings (same method as the test corner).
The drawing's mask is rendered from the drawing's own noise nodes; the shader's field is computed. blender -b --factory-startup --python fit_peel.py -- <work folder>"""
import bpy,sys,math,numpy as np
from mathutils import Vector
OUT=sys.argv[-1]; Q=.02
def hash13(x,y,z): x,y,z=(np.mod(q*.1031,1) for q in(x,y,z)); d=x*(z+31.32)+y*(y+31.32)+z*(x+31.32); return np.mod((x+d+y+d)*(z+d),1)
def value3(x,y,z):
    i,j,k=np.floor(x),np.floor(y),np.floor(z); f=[q*q*(3-2*q) for q in(x-i,y-j,z-k)]
    return sum(hash13(i+a,j+b,k+c)*(f[0] if a else 1-f[0])*(f[1] if b else 1-f[1])*(f[2] if c else 1-f[2]) for a in(0,1) for b in(0,1) for c in(0,1))
def fbm3(x,y,z): return sum(w*value3(x*s+o,y*s+o,z*s+o) for w,s,o in((.5,1,0),(.25,2.03,5.1),(.125,4.01,11.7),(.0625,8.07,23.3)))/.9375
def field(x,y,z,s):
    a,b,c=x*s,y*s,z*s; w=[(value3(a*.5+o,b*.5+o,c*.5+o)-.5)*1.2 for o in(40.2,71.9,13.4)]
    return fbm3(a+w[0],b+w[1],c+w[2])+(value3(x*.07+91.7,y*.07+91.7,z*.07+91.7)-.5)*.18
OLD=(.85,9,.62,.05); SPL=(1.1,9,.65,0); COAT=(.62,11,.66,0)
H={'C2_lime':([((8.6,50.4),(12.65,50.4),8.62,11.65,2),((8.6,48.4),(8.6,50.4),8.62,11.65,3)],.635,OLD),
'C2_blue':([((12.65,50.4),(16.2,50.4),5.6,11.4,3),((16.2,50.4),(16.2,50.9),5.6,11.4,1)],.635,OLD),
'C2_coat':([((12.65,50.4),(16.2,50.4),5.6,11.4,3),((16.2,50.4),(16.2,50.9),5.6,11.4,1)],.590,COAT),
'E4_rose':([((18.9,47.9),(16.4,47.9),4.4,7.95,1)],.60,OLD),
'E5_splash':([((16.2,50.9),(20.4,50.9),4.0,7.95,3),((20.4,50.9),(20.4,52.3),4.0,7.95,1)],.605,SPL),
'C1_yellow':([((21.0,47.6),(18.9,47.9),4.0,6.2,3),((22.7,46.0),(21.0,47.6),3.9,6.2,3),((22.7,43.5),(22.7,46.0),3.6,6.2,2),((23.3,41.5),(22.7,43.5),3.4,6.2,2),((23.5,39.2),(23.3,41.5),3.2,6.2,1),((18.9,39.2),(23.5,39.2),3.2,6.2,1)],.635,OLD),
'C03_coral':([((16.146,47.522),(11.82,47.74),5.7,11.5,3)],.635,OLD),'C04_grey':([((17.08,52.03),(22.8,52.99),4.99,7.79,1),((22.8,52.99),(22.1,57.1),4.99,7.79,1)],.60,OLD),
'D02_sage':([((26.39,54.70),(24.36,48.42),4.48,7.28,1)],.60,OLD),'D04_white':([((24.88,45.18),(27.5,39.12),3.77,6.57,3),((25.46,48.21),(25.588,45.334),3.98,6.43,1)],.635,OLD),'D04_grey':([((27.5,39.12),(31.54,40.87),3.77,6.57,1)],.60,OLD),
'D04_splash':([((24.88,45.18),(27.5,39.12),6.72,9.9,1),((27.5,39.12),(31.54,40.87),6.72,9.9,1)],.605,SPL)}
sc=bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'
m=bpy.data.materials.new('n'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; N.clear(); g=N.new('ShaderNodeNewGeometry')
def noise(sc_,d,r): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L(g.outputs['Position'],n.inputs[0]); return n.outputs[0]
em=N.new('ShaderNodeEmission'); o=N.new('ShaderNodeOutputMaterial'); L(em.outputs[0],o.inputs[0])
def setup(a,d,r,k):
    e=N.new('ShaderNodeMath'); e.operation='MULTIPLY_ADD'; L(noise(9,3,.6),e.inputs[0]); e.inputs[1].default_value=k; L(noise(a,d,r),e.inputs[2]); L(e.outputs[0],em.inputs[0])
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def drawing(p,q,z0,z1):
    p,q=Vector((*p,0)),Vector((*q,0)); a=(q-p).normalized(); n=Vector((a.y,-a.x,0)); w,h=(q-p).length,z1-z0; me=bpy.data.meshes.new('w'); me.from_pydata([p+Vector((0,0,z0)),q+Vector((0,0,z0)),q+Vector((0,0,z1)),p+Vector((0,0,z1))],[],[(0,1,2,3)]); me.materials.append(m); ob=bpy.data.objects.new('w',me); sc.collection.objects.link(ob)
    nx,ny=round(w/Q),round(h/Q); sc.render.resolution_x,sc.render.resolution_y=nx,ny; sc.render.resolution_percentage=100; cam.ortho_scale=max(w,h); co.location=(p+q)/2+Vector((0,0,(z0+z1)/2))+n*3; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(-n).to_track_quat('-Z','Y'); f=OUT+'/_mask.exr'; sc.render.filepath=f; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(f); v=np.array(im.pixels[:],'f4').reshape(ny,nx,4)[...,0]; bpy.data.images.remove(im); bpy.data.objects.remove(ob); s=(np.arange(nx)+.5)*w/nx; z=z0+(np.arange(ny)+.5)*h/ny; S,Z=np.meshgrid(s,z); return v,p.x+a.x*S,p.y+a.y*S,Z
def blur(a,r=7):
    for ax in(0,1): c=np.cumsum(np.pad(a,[(r+1,r) if k==ax else(0,0) for k in(0,1)],mode='edge'),ax); n=a.shape[ax]; a=(np.take(c,np.arange(2*r+1,2*r+1+n),ax)-np.take(c,np.arange(n),ax))/(2*r+1)
    return a
for h,(walls,lim,kind) in H.items():
    setup(*kind); off=57.3 if kind is COAT else 0.0
    D=[drawing(*w[:4]) for w in walls]; want=[v>lim for v,_,_,_ in D]; A=sum(k.size for k in want); cover=sum(k.sum() for k in want)/A; B=[blur(k.astype(float)) for k in want]; best=[]
    for s in np.arange(1.0,2.4,.01):
        F=[field(-x+off,z+off,-y+off,s) for _,x,y,z in D]; allf=np.concatenate([f.ravel() for f in F]); th=float(np.quantile(allf,1-max(cover,.004))); G=[blur((f>th).astype(float)) for f in F]
        num=sum((a*b).sum()*w[4] for a,b,w in zip(G,B,walls)); den=math.sqrt(sum((a*a).sum()*w[4] for a,w in zip(G,walls))*sum((b*b).sum()*w[4] for b,w in zip(B,walls)))+1e-9; best.append((round(num/den,3),round(float(s),2),round(th,3)))
    print('PEEL',h,'drawing cover %.3f per wall %s'%(cover,[round(float(k.mean()),3) for k in want]),sorted(best,reverse=True)[:5])
