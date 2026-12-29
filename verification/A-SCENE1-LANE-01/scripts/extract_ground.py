"""Data the generator needs from the scene, taken once from two geometry dumps (read-only), so that the generator in src/ needs nothing outside the repository.
blender -b --factory-startup --python-exit-code 1 --python extract_ground.py -- <dump of the ninth mockup> <dump of Scene1_Corner_R4> <out folder>
old_ground_low.npz   lane: height of the old terrain, x 12-20.6, y 14.4-37.4, 4 cm grid, nodes on the grid of the corner's file. wide: highest ground (terrain, street, stairs), x 8-24, y 11-39, 8 cm grid, for the rising damp map
old_walls_w12.npz    triangles of NEW_W1 and NEW_W2 near their lane side with their material names, for the cracks in their plaster (only read, never written back)"""
import csv,sys,numpy as np; from mathutils.bvhtree import BVHTree
MOCK,CORNER,OUT=sys.argv[sys.argv.index('--')+1:]
def rows(D):
    T=np.fromfile(D+'/tris.bin','<f4').reshape(-1,3,3)
    for r in csv.reader(open(D+'/objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
        t=T[int(r[3]):int(r[3])+int(r[4])]
        if len(t): yield r,r[0].split('/')[-1],t
g={'terrain':[],'other':[]}; wt,wm=[],[]
for r,k,t in rows(MOCK):
    if (r[1]!='1' and '/S1_Age3/' not in r[0]) or '/S1_Later/' in r[0]: continue
    if k.startswith('TERRAIN'): g['terrain'].append(t)
    elif k.startswith(('S1_Street_','S1_STAIR_','S1_ClimbingAlley')) and 'moto' not in k: g['other'].append(t)
for r,k,t in rows(CORNER):
    if k.startswith(('NEW_W1_','NEW_W2_')) and r[1]=='1':
        lab=np.concatenate([[z.split(':',1)[1]]*int(z.split(':',1)[0]) for z in r[6].split(';') if ':' in z]); m=t[...,0].min(1)<17.6; wt.append(t[m]); wm.append(np.array([k.split('_')[1]+'/'+q for q in lab])[m])
def tree(l): t=np.concatenate(l); t=t[(t[...,0].max(1)>7)&(t[...,0].min(1)<25)&(t[...,1].max(1)>10)&(t[...,1].min(1)<40)].astype(float); return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(len(t)*3).reshape(-1,3).tolist())
def grid(b,x0,nx,y0,ny,s): return np.array([[(lambda q:q[2] if q else np.nan)(b.ray_cast((x0+i*s,y0+j*s,7.5),(0,0,-1),30)[0]) for i in range(nx)] for j in range(ny)],'f4')
a=tree(g['terrain']); b=tree(g['terrain']+g['other']); lane=grid(a,12,216,14.4,576,.04); wide=grid(b,8,201,11,351,.08)
print('GROUND lane',lane.shape,np.nanmin(lane),np.nanmax(lane),'missing',int(np.isnan(lane).sum()),'wide',wide.shape,np.nanmin(wide),np.nanmax(wide),'missing',int(np.isnan(wide).sum()))
np.savez_compressed(OUT+'/old_ground_low.npz',lane=lane.round(4),lane_origin=[12,14.4,.04],wide=wide.round(4),wide_origin=[8,11,.08])
wt=np.concatenate(wt); wm=np.concatenate(wm); u,i=np.unique(wm,return_inverse=True); print('GROUND walls',len(wt),list(map(str,u))); np.savez_compressed(OUT+'/old_walls_w12.npz',tris=wt.round(4),names=u,mat=i.astype('u1'))
