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
# house: (from, to, z0, z1, weight), limit of the drawing, top of the band or None; openings are not cut out: the noise does not know them
H={'S1_A1':([((20.2,16.4),(15.9,16.4),1.3,3.95,3),((15.9,16.4),(15.9,12.6),1.2,3.95,1)],.635,2.25),
'S1_D1':([((14.5,17),(14.5,23.6),1.3,4.28,3),((14.5,23.6),(12.8,23.6),1.7,4.28,2)],.635,2.15),
'S1_A2':([((14.2,25.4),(14.2,30.4),1.9,4.73,3),((14.7,26.2),(14.7,29.8),4.91,7.75,1),((12.8,25.4),(14.2,25.4),1.9,7.75,2)],.635,2.85),
'S1_C4':([((16.7,33.3),(16.7,31.1),3.25,8.25,3),((19.5,36.92),(16.7,33.3),3.25,8.25,2)],.60,None),
'NEW_W1':([((16.9,25),(16.9,19),2.0,4.8,1)],.60,None),'NEW_W2_low':([((16.8,31),(16.8,25),2.5,5.3,1)],.635,None),'NEW_W2_up':([((16.8,31),(16.8,25),5.45,9.4,1)],.60,None)}
sc=bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.pixel_filter_type='BOX'; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'
m=bpy.data.materials.new('n'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; N.clear(); g=N.new('ShaderNodeNewGeometry')
def noise(sc_,d,r): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L(g.outputs['Position'],n.inputs[0]); return n.outputs[0]
e=N.new('ShaderNodeMath'); e.operation='MULTIPLY_ADD'; L(noise(9,3,.6),e.inputs[0]); e.inputs[1].default_value=.05; L(noise(.85,9,.62),e.inputs[2]); em=N.new('ShaderNodeEmission'); L(e.outputs[0],em.inputs[0]); o=N.new('ShaderNodeOutputMaterial'); L(em.outputs[0],o.inputs[0])
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def drawing(p,q,z0,z1):
    p,q=Vector((*p,0)),Vector((*q,0)); a=(q-p).normalized(); n=Vector((a.y,-a.x,0)); w,h=(q-p).length,z1-z0; me=bpy.data.meshes.new('w'); me.from_pydata([p+Vector((0,0,z0)),q+Vector((0,0,z0)),q+Vector((0,0,z1)),p+Vector((0,0,z1))],[],[(0,1,2,3)]); me.materials.append(m); ob=bpy.data.objects.new('w',me); sc.collection.objects.link(ob)
    nx,ny=round(w/Q),round(h/Q); sc.render.resolution_x,sc.render.resolution_y=nx,ny; sc.render.resolution_percentage=100; cam.ortho_scale=max(w,h); co.location=(p+q)/2+Vector((0,0,(z0+z1)/2))+n*3; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(-n).to_track_quat('-Z','Y'); f=OUT+'/_mask.exr'; sc.render.filepath=f; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(f); v=np.array(im.pixels[:],'f4').reshape(ny,nx,4)[...,0]; bpy.data.images.remove(im); bpy.data.objects.remove(ob); s=(np.arange(nx)+.5)*w/nx; z=z0+(np.arange(ny)+.5)*h/ny; S,Z=np.meshgrid(s,z); return v,p.x+a.x*S,p.y+a.y*S,Z
def blur(a,r=7):
    for ax in(0,1): c=np.cumsum(np.pad(a,[(r+1,r) if k==ax else(0,0) for k in(0,1)],mode='edge'),ax); n=a.shape[ax]; a=(np.take(c,np.arange(2*r+1,2*r+1+n),ax)-np.take(c,np.arange(n),ax))/(2*r+1)
    return a
for h,(walls,lim,band) in H.items():
    D=[drawing(*w[:4]) for w in walls]; want=[]; low=[]
    for (v,x,y,z),w in zip(D,walls): d=(band is not None)&(z<(band or 0)); want.append(v>np.where(d,.655,lim)); low.append(d)
    A=sum(k.size*w[4] for k,w in zip(want,walls)); cover=sum(k[~l].sum() for k,l in zip(want,low))/max(1,sum((~l).sum() for l in low)); dado=sum(k[l].sum() for k,l in zip(want,low))/max(1,sum(l.sum() for l in low)); B=[blur(k.astype(float)) for k in want]; best=[]
    for s in np.arange(1.0,2.21,.01):
        F=[field(-x,z,-y,s) for _,x,y,z in D]; up=np.concatenate([f[~l] for f,l in zip(F,low)]); th=float(np.quantile(up,1-cover)); td=th if band is None else float(np.quantile(np.concatenate([f[l] for f,l in zip(F,low)]),1-min(dado,.03)))
        G=[blur((f>np.where(l,td,th)).astype(float)) for f,l in zip(F,low)]; num=sum((a*b).sum()*w[4] for a,b,w in zip(G,B,walls)); den=math.sqrt(sum((a*a).sum()*w[4] for a,w in zip(G,walls))*sum((b*b).sum()*w[4] for b,w in zip(B,walls)))+1e-9; best.append((round(num/den,3),round(float(s),2),round(th,3),round(td,3)))
    print('PEEL',h,'drawing cover %.3f band %.3f'%(cover,dado),sorted(best,reverse=True)[:4])
