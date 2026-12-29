"""Height of the old ground in the wedge between S5B_C02 and S1_E3, taken once from the geometry dump of the ninth mockup (read-only), 2.5 cm grid. Same method as extract_ground.py.
blender -b --factory-startup --python-exit-code 1 --python extract_wedge_ground.py -- <dump folder> <out.npz>"""
import csv,sys,numpy as np; from mathutils.bvhtree import BVHTree
D,OUT=sys.argv[sys.argv.index('--')+1:]; T=np.fromfile(D+'/tris.bin','<f4').reshape(-1,3,3); g=[]
for r in csv.reader(open(D+'/objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    t=T[int(r[3]):int(r[3])+int(r[4])]
    if (r[1]!='1' and '/S1_Age3/' not in r[0]) or '/S1_Later/' in r[0] or not len(t): continue
    if r[0].split('/')[-1].startswith('TERRAIN'): g.append(t)
t=np.concatenate(g); t=t[(t[...,0].max(1)>4)&(t[...,0].min(1)<10)&(t[...,1].max(1)>36)&(t[...,1].min(1)<41)].astype(float); b=BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(len(t)*3).reshape(-1,3).tolist())
s=.025; xs=5+np.arange(133)*s; ys=37+np.arange(101)*s; a=np.array([[(lambda q:q[2] if q else np.nan)(b.ray_cast((x,y,7.5),(0,0,-1),30)[0]) for x in xs] for y in ys],'f4')
print('WEDGE',a.shape,np.nanmin(a),np.nanmax(a),'missing',int(np.isnan(a).sum())); np.savez_compressed(OUT,wedge=a.round(4),origin=[5,37,s])
