# Revision 4 proposal for the lot: view check and before/after preview from the A-SCENE1-MOCKUP-02 geometry dump (read-only input outside the repo).
# Usage: blender -b --factory-startup --python preview_lot_r4.py -- <out_dir> measure|render|new  (new = proposal images only)
import bpy,csv,math,numpy as np,sys,collections
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion,Vector,Matrix
OUT=sys.argv[-2]; MODE=sys.argv[-1]
D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-02/work/mockup/'
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3)
COL={'Brick':(.42,.13,.06),'Concrete':(.33,.27,.2),'Coral':(.55,.2,.1),'Ochre':(.58,.33,.1),'OffWhite':(.6,.48,.32),'Turquoise':(.2,.3,.26),'Plinth':(.3,.2,.13),'Laje':(.25,.2,.16),'Tank':(.15,.25,.35),'Hill_Earth':(.3,.19,.12),'Hill_Green':(.12,.16,.06),'Skirt':(.3,.2,.13),'FarRidge':(.5,.45,.38),'Water':(.3,.4,.5),'MidGrey':(.24,.22,.21),'New_Light':(.6,.52,.44),'Stair':(.75,.7,.65),'Ground':(.12,.115,.12),'PaleBlue':(.35,.5,.62),'Orange':(.8,.25,.05),'Cyan':(.02,.45,.5),'PaleGreen':(.25,.42,.15),'Lot':(.25,.42,.15),'DullGreen':(.12,.17,.06),'DarkMetal':(.06,.06,.07),'Brown':(.27,.09,.05),'Bars':(.01,.01,.01),'Opening':(.012,.012,.016),'Dirt':(.36,.17,.085),'Raw':(.45,.17,.09),'Conc':(.4,.38,.36)}
def colkey(m):
    for k in COL:
        if k in m: return k
    return 'MidGrey'
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def box(q,z0,z1):
    n=len(q); t=[]
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; t+=[[(*a,z0),(*b,z0),(*b,z1)],[(*a,z0),(*b,z1),(*a,z1)]]
    for i in range(1,n-1): t.append([(*q[0],z1),(*q[i],z1),(*q[i+1],z1)])
    return t
BASE=[]  # tris, key, name
for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    n=int(r[4]); nm=r[0].split('/')[-1]
    if not n or r[1]!='1' or 'StageB3' in r[0] or (nm.startswith('S1_Closure') and r[6].startswith(('%d:-'%n)) ): continue
    o=int(r[3])
    for s in r[6].split(';'):
        if ':' not in s: continue
        c,m=s.split(':',1); c=int(c); BASE.append((T[o:o+c],colkey(m),nm)); o+=c
def cards(x0,y0,x1,y1,z,door,zs,face):
    out=[]
    L=(x1-x0) if face in 'S' else (y1-y0)
    def c(u,w,a,b):
        if face=='S': return box(R(x0+u-w/2,y0-.03,x0+u+w/2,y0),a,b)
        if face=='E': return box(R(x1,y0+u-w/2,x1+.03,y0+u+w/2),a,b)
        return box(R(x0-.03,y0+u-w/2,x0,y0+u+w/2),a,b)
    for f,zz in enumerate(zs):
        for u in np.arange(1.0,L-.6,1.9):
            if f==0 and abs(u-door)<.1: out+=c(u,.8,zz,zz+2)
            else: out+=c(u,.9,zz+1,zz+1.9)
    return out
LOT4=[(33.45,29.35),(35.6,28.95),(38.4,29.1),(40.9,28.85),(41.35,30.6),(41.2,32.4),(41.35,33.7),(38.9,34.15),(36.3,33.95),(33.85,34.3),(33.6,32.0)]
def scene(v):
    if v=='now': return BASE
    drop=['S1_F1','S1_F2','S1_F3','S1_LotSurface','S1_F1_Openings','S1_F2_Openings','S1_F3_Openings']
    if v=='new': drop+=['S1_A4','S1_A4_Openings','S1_Joint_A4_E2','S1_Closure_e']
    P=[p for p in BASE if p[2] not in drop]; A=lambda t,k,n:P.append((np.array(t,dtype='f4'),k,n))
    A(box(R(32,39.4,34.9,43),1.2,3.2+8.6),'New_Light','S1_F1'); A(cards(32,39.4,34.9,43,0,1.0,[3.2,5.9,8.6],'S')+cards(32,39.4,34.9,43,0,9,[3.2,5.9,8.6],'E'),'Opening','cards')
    A(box(R(34.9,43,41.6,46.1),1.5,3.5+5.9),'New_Light','S1_F23'); A(cards(34.9,43,41.6,46.1,0,2.9,[3.95,6.65],'S')+cards(34.9,43,41.6,46.1,0,9,[3.95,6.65],'E'),'Opening','cards')
    if v=='new':
        A(box(R(41.6,26.95,45.8,31.6),.4,2.6+5.9),'New_Light','S1_A4'); A(cards(41.6,26.95,45.8,31.6,0,2.9,[3.2,5.9],'W'),'Opening','cards')
        A(box([(45.8,31.6),(46.4,34.6),(46.45,34.6),(45.85,31.6)],1.5,4.8),'Brown','S1_Closure_e')
        # half-built house: uneven brick walls, columns, rebar
        for q,z in((R(41.9,31.6,42.05,33.0),4.15),(R(41.9,33.0,42.05,34.6),3.75),(R(41.9,34.6,42.05,36.0),4.05),(R(42.05,35.85,43.6,36.0),3.95),(R(43.6,35.85,46.4,36.0),4.2),(R(44.0,31.6,44.12,35.85),3.8)): A(box(q,2,z),'Raw','S1_G1')
        A(box(R(42.05,31.6,46.4,35.85),2,3.25),'Conc','S1_G1_floor')
        for x,y,h in((41.9,33.0,5.2),(41.9,35.8,5.5),(43.9,35.8,5.0),(46.1,35.8,5.6),(44.0,32.6,4.9)):
            A(box(R(x-.02,y-.02,x+.22,y+.22),2,h),'Conc','S1_G1_col')
            for i,j in((.03,.03),(.15,.03),(.03,.15),(.15,.15)): A(box(R(x+i,y+j,x+i+.02,y+j+.02),h,h+.55),'Bars','rebar')
        for x in np.arange(40.66,41.6,.12): A(box(R(x,28.4,x+.03,28.43),2.2,5.2),'Bars','S1_Closure_h')
        A([[(37.4,31.5,3.215),(*LOT4[i],3.215),(*LOT4[(i+1)%len(LOT4)],3.215)] for i in range(len(LOT4))],'Dirt','S1_Lot')
    else: P+= [p for p in BASE if p[2]=='S1_LotSurface']
    return P
if MODE=='measure':
    for v in('now','evler','new'):
        P=scene(v); V=np.concatenate([p[0] for p in P]); N=[p[2] for p in P for _ in range(len(p[0]))]
        B=BVHTree.FromPolygons([tuple(map(float,q)) for q in V.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(V))])
        for lab,e in(('arrive',(33.2,35.8,4.2)),('lot mid',(37.5,32.0,4.2)),('lot south',(38.3,30.0,4.2))):
            seen=[]
            for az in range(10,111):
                c,s=math.cos(math.radians(az)),math.sin(math.radians(az)); g=0
                for el in np.arange(.25,40,.5):
                    h=B.ray_cast(e,Vector((c,s,math.tan(math.radians(el)))).normalized(),400)
                    if h[2] is not None and N[h[2]].startswith('BKD_Favela'): g+=.5
                seen.append((az,g))
            w=[a for a,g in seen if g>=5]; print(v,lab,'az with >=5 deg of hillside houses:',len(w),'range',w and (w[0],w[-1]),'total deg2',round(sum(g for a,g in seen)))
        if v=='new':
            for lab,o,d in(('E-W across lot',(36,31,4.2),0),('N-S',(37.5,31.5,4.2),90)):
                q=[B.ray_cast(o,(math.cos(math.radians(a)),math.sin(math.radians(a)),0),60) for a in(d,d+180)]; print(lab,[(round(h[3],2),N[h[2]]) for h in q])
            bad=[p for p in((41.6,27,45.8,31.6),(41.9,31.6,46.4,36.0)) for x in np.arange(p[0]+.05,p[2],.2) for y in np.arange(p[1]+.05,p[3],.2) for h in [BVHTree.FromPolygons([tuple(map(float,q)) for q in np.concatenate([b[0] for b in BASE if not b[2].startswith('S1_')]).reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(sum(len(b[0]) for b in BASE if not b[2].startswith('S1_')))]) if 'TT' not in globals() else TT] for _ in [globals().__setitem__('TT',h)] for r in [h.ray_cast((x,y,30),(0,0,-1),26.6)] if r[2] is not None]; print('existing things above z3.4 under new footprints:',len(bad))
    A=lambda q:abs(sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q))))/2
    print('lot area now',A([(33.11,29.45),(43.07,28.58),(43.59,34.55),(33.63,35.42)]),'new',round(A(LOT4),1)); sys.exit()
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
mats={}
for k,c in COL.items():
    m=bpy.data.materials.new(k); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=1; mats[k]=m
def build(P):
    by=collections.defaultdict(list)
    for t,k,n in P: by[k].append(t)
    for k,l in by.items():
        t=np.concatenate(l); me=bpy.data.meshes.new(k); me.from_pydata([tuple(map(float,q)) for q in t.reshape(-1,3)],[],[(3*i,3*i+1,3*i+2) for i in range(len(t))]); me.materials.append(mats[k]); o=bpy.data.objects.new('G_'+k,me); sc.collection.objects.link(o)
q=Quaternion((.51108074,.10863355,-.834008,.17727387)); f=q@Vector((0,0,1)); f=Vector((-f.x,-f.z,f.y)); print('sun dir',f)
l=bpy.data.lights.new('s','SUN'); l.energy=5.5; l.color=(1,.78,.55); l.angle=.01; so=bpy.data.objects.new('s',l); so.rotation_mode='QUATERNION'; so.rotation_quaternion=f.to_track_quat('-Z','Y'); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.22,.36,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1280; sc.render.resolution_y=560
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit='VERTICAL'; c.angle=math.radians(60)
def look(e,az,p): co.location=e; d=Vector((math.cos(math.radians(az))*math.cos(math.radians(p)),math.sin(math.radians(az))*math.cos(math.radians(p)),math.sin(math.radians(p)))); co.rotation_mode='QUATERNION'; co.rotation_quaternion=d.to_track_quat('-Z','Y')
for v in(('now','new') if MODE=='render' else ('new',)):
    for o in list(bpy.data.objects):
        if o.name.startswith('G_'): bpy.data.objects.remove(o)
    build(scene(v))
    for n,e,az,p in(('ne',(36.4,30.2,4.75),68,7),('se',(32.4,36.2,4.3),-38,-4),('arr',(32.2,37.3,4.5),25,4)):
        look(e,az,p); sc.render.filepath=OUT+'/%s_%s.png'%(v,n); bpy.ops.render.render(write_still=True)
    c.type='ORTHO'; c.ortho_scale=21; c.sensor_fit='AUTO'; co.location=(39.5,36.2,60); co.rotation_quaternion=(1,0,0,0); sc.render.resolution_x=1000; sc.render.resolution_y=960; sc.render.filepath=OUT+'/%s_top.png'%v; bpy.ops.render.render(write_still=True); c.type='PERSP'; c.sensor_fit='VERTICAL'; sc.render.resolution_x=1280; sc.render.resolution_y=560
