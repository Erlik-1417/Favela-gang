"""Old ground heights around the corner, taken once from the geometry dump of the ninth mockup (read-only), so that the generator in src/ needs nothing outside the repository.
<Blender python> extract_ground.py -- <dump folder> <out.npz>     needs bpy's mathutils, so: blender -b --factory-startup --python-exit-code 1 --python extract_ground.py -- ...
lane: height of the old terrain on the lane rectangle, 4 cm grid. wide: highest ground (terrain, street, stair) on x 3-21, y 27-50, 8 cm grid, for the rising damp map."""
import csv,sys,numpy as np; from mathutils.bvhtree import BVHTree
D,OUT=sys.argv[sys.argv.index('--')+1:]; T=np.fromfile(D+'/tris.bin','<f4').reshape(-1,3,3); g={'terrain':[],'other':[]}
for r in csv.reader(open(D+'/objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    k=r[0].split('/')[-1]; t=T[int(r[3]):int(r[3])+int(r[4])]
    if (r[1]!='1' and '/S1_Age3/' not in r[0]) or '/S1_Later/' in r[0] or not len(t): continue
    if k.startswith('TERRAIN'): g['terrain'].append(t)
    elif k.startswith(('S1_Street_','S1_STAIR_2','S1_ClimbingAlley')) and 'moto' not in k: g['other'].append(t)
def tree(l): t=np.concatenate(l); t=t[(t[...,0].max(1)>2)&(t[...,0].min(1)<22)&(t[...,1].max(1)>26)&(t[...,1].min(1)<51)].astype(float); return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(len(t)*3).reshape(-1,3).tolist())
def grid(b,x0,x1,y0,y1,s):
    xs=np.arange(x0,x1+s/2,s); ys=np.arange(y0,y1+s/2,s); return np.array([[(lambda q:q[2] if q else np.nan)(b.ray_cast((x,y,12),(0,0,-1),30)[0]) for x in xs] for y in ys],'f4')
a=tree(g['terrain']); b=tree(g['terrain']+g['other']); lane=grid(a,8,15.6,32.4,48,.04); wide=grid(b,3,21,27,50,.08)
print('lane',lane.shape,np.nanmin(lane),np.nanmax(lane),'missing',int(np.isnan(lane).sum()),'wide',wide.shape,np.nanmin(wide),np.nanmax(wide),'missing',int(np.isnan(wide).sum()))
np.savez_compressed(OUT,lane=lane.round(4),lane_origin=[8,32.4,.04],wide=wide.round(4),wide_origin=[3,27,.08])
