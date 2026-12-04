# usage: blender -b -P crop.py -- outpng x0 y0 x1 y1 scale cols img1 img2 ...  (y from top)
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--")+1:]
out=a[0]; x0,y0,x1,y1,sc,cols=map(int,a[1:7]); files=a[7:]
tiles=[]
for f in files:
    im=bpy.data.images.load(f); w,h=im.size
    p=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1]  # top-down
    c=p[y0:y1,x0:x1]; c=np.repeat(np.repeat(c,sc,0),sc,1)
    c=np.pad(c,((2,2),(2,2),(0,0)),constant_values=1.0)
    tiles.append(c); bpy.data.images.remove(im)
rows=[]
for i in range(0,len(tiles),cols):
    r=tiles[i:i+cols]
    while len(r)<cols: r.append(np.ones_like(tiles[0]))
    rows.append(np.concatenate(r,1))
g=np.concatenate(rows,0)[::-1]
H,W=g.shape[:2]
o=bpy.data.images.new("o",W,H,alpha=True); o.pixels[:]=g.ravel(); o.filepath_raw=out; o.file_format='PNG'; o.save()
