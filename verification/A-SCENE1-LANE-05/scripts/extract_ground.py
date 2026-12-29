"""Data the generator needs from the scene, taken once from the geometry dump of Scene1_LaneLow_R3 (read-only), so that the generator in src/ needs nothing outside the repository.
blender -b --factory-startup --python-exit-code 1 --python extract_ground.py -- <dump of Scene1_LaneLow_R3> <out folder>
old_ground_up.npz    lane: height of the ground of today (terrain and the finished corner), x 7-33, y 35.5-55, 4 cm grid. wide: the same, x -1-34, y 35-61, 8 cm grid, for the rising damp map. feet: outlines of the existing houses near the ground, one row per corner (house, x, y)
old_walls_up.npz     triangles of the six existing houses near the new lane with their material names, for the cracks in their plaster (only read, never written back)"""
import csv,sys,collections,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from mathutils.geometry import convex_hull_2d
D,OUT=sys.argv[sys.argv.index('--')+1:]; T=np.fromfile(D+'/tris.bin','<f4').reshape(-1,3,3); HOUSES=('S5B_C01','S5B_C03','S5B_C04','CL08_D02','CL08_D04','CL08_Wedge_D02_D04_LeanTo')
g=[]; wt,wm=[],[]; feet=collections.defaultdict(list); planes=collections.Counter()
for r in csv.reader(open(D+'/objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    k=r[0].split('/')[-1]; n=int(r[4])
    if r[1]!='1' or not n: continue
    t=T[int(r[3]):int(r[3])+n]
    if k.startswith('TERRAIN') or k=='S1_Lane': g.append(t)
    h=next((h for h in sorted(HOUSES,key=len,reverse=True) if k.startswith(h+'_')),None)
    if h and k.endswith(('_Walls','_Structure','_Openings')):
        lab=np.concatenate([[z.split(':',1)[1]]*int(z.split(':',1)[0]) for z in r[6].split(';') if ':' in z]); wt.append(t); wm.append(np.array([h+'/'+q for q in lab]))
        if k.endswith('_Walls'):
            p=t.reshape(-1,3); p=p[p[:,2]<p[:,2].min()+3]; p=np.unique(p[:,:2].round(2),axis=0); hull=[p[i] for i in convex_hull_2d([Vector(q) for q in p.tolist()])]; feet[h]=[q.tolist() for q in hull]
            e=t.astype(float); c=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]); a=np.linalg.norm(c,axis=1); c=c/np.maximum(a,1e-12)[:,None]; o=(c*e[:,0]).sum(1)
            for i in np.where((abs(c[:,2])<.01)&(a>.02))[0]:
                key=(h,lab[i],*(c[i,:2].round(2)+0.),round(float(o[i]),2)); planes[key]+=float(a[i])/2
def grid(x0,y0,nx,ny,s):
    t=np.concatenate(g); t=t[(t[...,0].max(1)>x0-1)&(t[...,0].min(1)<x0+nx*s+1)&(t[...,1].max(1)>y0-1)&(t[...,1].min(1)<y0+ny*s+1)].astype(float); B=BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(len(t)*3).reshape(-1,3).tolist())
    return np.array([[(lambda q:q[2] if q else np.nan)(B.ray_cast((x0+i*s+1e-5,y0+j*s+1e-5,7.4),(0,0,-1),30)[0]) for i in range(nx)] for j in range(ny)],'f4')
s,x0,y0=.04,7.0,35.5; lane=grid(x0,y0,651,488,s); wide=grid(-1.0,35.0,438,326,.08)
print('GROUND lane',lane.shape,np.nanmin(lane),np.nanmax(lane),'missing',int(np.isnan(lane).sum()),'wide',wide.shape,'missing',int(np.isnan(wide).sum()))
rows=[(HOUSES.index(h),*q) for h in HOUSES for q in feet[h]]; np.savez_compressed(OUT+'/old_ground_up.npz',lane=lane.round(4),origin=[x0,y0,s],wide=wide.round(4),wide_origin=[-1.0,35.0,.08],feet=np.array(rows,'f8'),houses=np.array(HOUSES))
for h in HOUSES: print('FEET',h,feet[h])
wt=np.concatenate(wt); wm=np.concatenate(wm); u,i=np.unique(wm,return_inverse=True); print('GROUND walls',len(wt),list(map(str,u))); np.savez_compressed(OUT+'/old_walls_up.npz',tris=wt.round(4),names=u,mat=i.astype('u1'))
for k,v in sorted(planes.items(),key=lambda q:-q[1]):
    if v>2.5: print('PLANE',k,round(v,1))
