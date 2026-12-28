# where the numbered house tags go in each view (0..1, from the top left): blender -b --factory-startup --python marks.py -- out.txt
import re,math,sys
from mathutils import Vector
s=open(__file__.replace('marks.py','look_houses.py'),encoding='utf8').read(); a=s.index('LV=dict('); b=s.index("\nfor k in LV"); exec(s[a:b])
P={1:(33.1,39.4,7.9),2:(38.0,40.5,8.6),3:(45.0,43.6,5.6),4:(48.6,42.4,6.3),5:(43.4,49.4,7.8),6:(46.4,36.0,5.4),7:(41.8,29.6,7.0),8:(38.9,28.45,5.5),9:(54.6,42.0,8.9),10:(54.6,37.4,5.4),11:(22.0,39.2,7.6),12:(12.5,50.4,9.6),13:(18.2,33.6,6.6)}
SHOW=dict(over_n=[1,2,3,4,6,7,9],over=[11,1,2,3,4,5,6,7,8,9],north=[1,2,3,4,6],east=[2,4,6,7,8,9],south=[7,8],arrive=[7,8,6,9],back=[3,4],a4=[7],turn=[12],turn2=[12],c4=[13],c1=[11],lane=[11],backn=[11],market=[1])
with open(sys.argv[-1],'w') as o:
    for v,L in SHOW.items():
        e,t,f,_=LV[v]; q=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').inverted(); h=math.tan(math.radians(f)/2)
        for n in L:
            c=q@(Vector(P[n])-Vector(e))
            if c.z>-.3: continue
            x=.5+c.x/-c.z/h/2*9/16; y=.5-c.y/-c.z/h/2
            print(v,n,round(x,3),round(y,3)); 
            if .02<x<.98 and .03<y<.97: o.write(f'{v} {x:.3f} {y:.3f} {n}\n')

with open(sys.argv[-1],'a') as o: o.write('back 0.205 0.290 5\nback 0.900 0.200 9\nfar 0.365 0.300 9\nfar 0.130 0.330 4\nfar 0.900 0.180 6\nturn 0.750 0.260 12\nturn2 0.450 0.330 12\n')      # set by eye
