# Revision 10: the front door of S5B_C02 (the slanted house beside the second yellow spot) leaves the wedge beside S1_E3 and swaps places with the barred window.
# Reads the geometry dump of A-SCENE1-MOCKUP-08 (outside the repository, read-only). Colors and light of the preview come from plan_r9.py.
# Usage: blender -b --factory-startup --python-exit-code 1 --python plan_r10.py -- <out_dir> before|after render_spot|render_stair
#        blender -b --factory-startup --python-exit-code 1 --python plan_r10.py -- <data_dir> after data     writes c02_door.obj and mockup_layout.json
import bpy,sys,os,csv,json,math,collections,numpy as np
from mathutils import Vector,Quaternion
OUT,ST,MODE=sys.argv[-3:]; HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); SRC=open(HERE+'/plan_r9.py',encoding='utf8').read()
D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-08/work/mockup/'; T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); R=list(csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE))
N=np.array([.543,.84,0]); N/=np.linalg.norm(N); A=np.array([-N[1],N[0],0]); P=np.array([8.5,37.1,0])   # wall frame: s along the wall from the street corner, n outward, z up
loc=lambda t:np.stack([(t-P)@A,(t-P)@N,t[...,2]],-1); wor=lambda l:P*[1,1,0]+l[...,:1]*A+l[...,1:2]*N+l[...,2:]*[0,0,1]
DS=-2.35; WIN=(2.35,.7)   # door, porch roof and stoop: shift along the wall; window: new start and width factor (1.3 m becomes 0.91 m)
DOOR=(.5,1.4,4.94,7.04); WINDOW=(WIN[0]+.05*WIN[1],WIN[0]+1.25*WIN[1],5.94,7.04)   # holes in the wall: s0, s1, z0, z1
PARTS=('S5B_C02_Walls','S5B_C02_Openings','S5B_C02_Roof','S5B_C02_Details','S5B_C02_Structure','S5C_Edge_C02_Structure')
def comps(t):   # connected parts of a mesh, one id per triangle
    q=np.round(t.reshape(-1,3),3); u,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.reshape(-1,3); p=list(range(len(u)))
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for a,b,c in inv: p[f(a)]=f(b); p[f(b)]=f(c)
    return np.array([f(a) for a in inv[:,0]])
def box(s0,s1,n0,n1,z0,z1):   # closed box, counter-clockwise seen from outside
    c=np.array([(s,n,z) for s in(s0,s1) for n in(n0,n1) for z in(z0,z1)],float); F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    t=wor(np.array([(c[f[0]],c[f[k]],c[f[k+1]]) for f in F for k in(1,2)])); m=t.reshape(-1,3).mean(0)
    for i in range(12):
        if np.dot(np.cross(t[i,1]-t[i,0],t[i,2]-t[i,0]),t[i].mean(0)-m)<0: t[i]=t[i,::-1].copy()
    return t
def change(n,t):
    t=t.astype('f8').copy(); l=loc(t); lo=lambda q:l[q].reshape(-1,3).min(0); hi=lambda q:l[q].reshape(-1,3).max(0)
    if n=='S5B_C02_Walls':
        m=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); m/=np.maximum(np.linalg.norm(m,axis=1),1e-9)[:,None]; c=l.mean(1); face=(abs(m@N)>.95)&(c[:,1]>-.12)&(c[:,1]<.2)&(l[...,2].max(1)<7.8)
        a,b,z1=lo(face)[0],hi(face)[0],hi(face)[2]; n0,n1=lo(face)[1],hi(face)[1]; (d0,d1,_,dz),(w0,w1,wz0,wz1)=DOOR,WINDOW; z0=4.94
        # old openings of this storey have reveals between the two wall skins: they go too, except those of the window behind S1_E3
        old=np.zeros(len(t),bool)
        for s0,s1 in((.4,1.7),(2.8,3.8)): old|=(l[...,0].min(1)>s0)&(l[...,0].max(1)<s1)&(l[...,1].min(1)>-.12)&(l[...,1].max(1)<.12)&(l[...,2].max(1)<7.1)
        return np.concatenate([t[~(face|old)]]+[box(*q[:2],n0,n1,*q[2:]) for q in((a,d0,z0,z1),(d0,d1,dz,z1),(d1,w0,z0,z1),(w0,w1,z0,wz0),(w0,w1,wz1,z1),(w1,b,z0,z1))])
    g=comps(t); moved=0
    for k in np.unique(g):
        q=g==k; a,b=lo(q),hi(q); mv=False
        if n=='S5B_C02_Openings' and a[1]>-.1 and b[2]<7.1 and a[0]>.39 and b[0]<1.71: l[q,:,0]=WIN[0]+(l[q][:,:,0]-.4)*WIN[1]; moved+=1
        elif n=='S5B_C02_Openings': mv=a[1]>-.1 and b[2]<7.1 and a[0]>2.8 and b[0]<3.8
        elif n=='S5B_C02_Roof': mv=a[0]>2.5 and b[0]<4.1 and b[2]<7.8 and a[1]>0
        elif n=='S5B_C02_Details': mv=a[0]>2.6 and b[0]<4 and 7.4<a[2]<7.5 and a[1]>0
        elif n=='S5B_C02_Structure': mv=a[0]>2.7 and b[0]<3.9 and a[1]>0 and b[2]<5
        if mv: l[q]+=[DS,0,0]; moved+=1
    print(n,'parts moved',moved); t=wor(l)
    if n=='S5B_C02_Structure': t=np.concatenate([t,box(.4,1.5,.07,.68,4.2,4.483),box(.4,1.5,.68,.98,4.2,4.63)])   # stoop reaches the lower ground, one more step
    if n.startswith('S5C_Edge_C02'): t=np.concatenate([t,box(2.61,3.55,.08,.24,4.4,4.68)])
    return t
# the dump lists its triangles clockwise, so they are turned here
new=lambda:{**{k:change(k,T[int(r[3]):int(r[3])+int(r[4])][:,::-1]) for r in R for k in[r[0].split('/')[-1]] if k in PARTS},'S1_Joint_E3_C02':box(3.5,4.05,-.05,.16,4.3,10.7)}   # the joint closes a 6 cm slit between the two houses
if __name__=='__main__' and MODE=='data':
    G=new(); o=[]; i=1
    for k,t in G.items():
        o.append('g '+k)
        for q in t: o+=['v %.4f %.4f %.4f'%tuple(p) for p in q.tolist()]+['f %d %d %d'%(i,i+1,i+2)]; i+=3
    open(OUT+'/c02_door.obj','w',newline='\n').write('# A-SCENE1-MOCKUP-09 full replacement of the S5B_C02 meshes. Blender metres, Z up, counter-clockwise seen from outside.\n'+'\n'.join(o)+'\n'); print({k:len(t) for k,t in G.items()})
    from mathutils.bvhtree import BVHTree
    X=np.concatenate(list(G.values())); C=BVHTree.FromPolygons(X.reshape(-1,3).tolist(),np.arange(len(X)*3).reshape(-1,3).tolist()); back=hit=0; gn=[k for k,t in G.items() for _ in t]; bad=collections.Counter()
    for e in((9.9,39,5.6),(10.9,38,5.5),(10.9,38,9),(9.6,37,6),(2,31,6),(8,31.5,9)):   # what the player sees must face the player
        for a in range(0,360,2):
            for z in np.linspace(-.6,.6,25):
                d=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),z)).normalized(); h=C.ray_cast(e,d,30)
                if h[0] is not None: hit+=1; back+=h[1].dot(d)>0; bad[gn[h[2]]]+=h[1].dot(d)>0
    print('winding: %d of %d rays hit a back face'%(back,hit),{k:v for k,v in bad.items() if v})
    J=json.load(open(HERE+'/../../A-SCENE1-MOCKUP-08/data/mockup_layout.json',encoding='utf8')); J['task']='A-SCENE1-MOCKUP-09'; J['source']='verification/A-SCENE1-ROUTES-01/scripts/plan_r10.py (option A, revision 10)'
    J['house_door_move']=dict(house='S5B_C02',mesh='data/c02_door.obj',replaces=list(PARTS),adds=['S1_Joint_E3_C02'],door_shift_m=[round(float(v),3)+0. for v in A*DS],door_corners_xy=[[round(float(v),2) for v in wor(np.array([s,.05,0]))[:2]] for s in DOOR[:2]],door_z=list(DOOR[2:]),window_corners_xy=[[round(float(v),2) for v in wor(np.array([s,.05,0]))[:2]] for s in WINDOW[:2]],window_z=list(WINDOW[2:]))
    e=[('door of the slanted house, from the spot',(9.9,39.0),(6.6,38.0)),('door of the slanted house, from the stair',(10.9,38.0),(7.0,38.3))]
    V=np.concatenate([T[int(r[3]):int(r[3])+int(r[4])] for r in R if r[0].split('/')[-1].startswith('TERRAIN') and r[1]=='1' and int(r[4])]); B=BVHTree.FromPolygons(V.reshape(-1,3).tolist(),np.arange(len(V)*3).reshape(-1,3).tolist())
    J['view_moments_added']=[dict(name=n,position=[x,y,round(B.ray_cast((x,y,6),(0,0,-1),4)[0][2],2)],look_azimuth_deg=round(math.degrees(math.atan2(v-y,u-x)))%360) for n,(x,y),(u,v) in e]
    json.dump(J,open(OUT+'/mockup_layout.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=1); print(J['house_door_move'],J['view_moments_added'])
if __name__=='__main__' and MODE.startswith('render'):
    i=SRC.index("    COL={"); exec(SRC[i:SRC.index("    key=lambda m")].strip()); COL.update({'DoorTint':(.42,.13,.06),'Spot':(.95,.6,.02)})
    key=lambda m:next((k for k in('BareEarth','DarkMetal','New_Light','PaleBlue','Earth_Brown')+tuple(COL) if k in m),'MidGrey'); by=collections.defaultdict(list); G=new() if ST=='after' else {}
    for r in R:
        p,o,n=r[0],int(r[3]),int(r[4]); k=p.split('/')[-1]
        if (r[1]!='1' and '/S1_Age3/' not in p) or '/S1_Later/' in p or not n or 'Player/' in p or 'Foliage' in p: continue
        if k in PARTS:
            x=G.get(k,T[o:o+n]); l=loc(x); d=DS if G else 0; leaf=(k=='S5B_C02_Openings')&(l[...,0].min(1)>2.84+d)&(l[...,0].max(1)<3.76+d)&(l[...,1].min(1)>-.1)&(l[...,2].max(1)<7.1); by['DoorTint'].append(x[leaf]); by[key(r[6])].append(x[~leaf]); continue   # the door gets a color in the preview only
        for z in r[6].split(';'):
            if ':' in z:
                a,b=z.split(':',1); a=int(a)
                if b!='-': by[key(b)].append(T[o:o+a])
                o+=a
    if G: by['New_Light'].append(G['S1_Joint_E3_C02'])
    for k in list(by): t=np.concatenate(by[k]).astype('f4'); by[k]=[t[np.linalg.norm(t.mean(1)[:,:2]-[8.5,38],axis=1)<24]]
    sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    a=SRC.index("    for k,l in by.items():\n        t=np.concatenate(l)"); exec('\n'.join(l[4:] for l in SRC[a:SRC.index("    e,t=dict(owner=")].splitlines()))
    v=MODE.split('_')[1]; e,t=dict(spot=((9.9,39.0,5.6),(6.6,38.0,5.6)),stair=((10.9,38.0,5.5),(7.0,38.3,5.6)))[v]
    sc.view_settings.exposure=1.25; co.location=e; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); sc.render.filepath=OUT+'/%s.png'%v; bpy.ops.render.render(write_still=True)
