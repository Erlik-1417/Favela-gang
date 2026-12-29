"""Slits and see-through places as the player sees them: narrow runs of rays that go much deeper than both neighbours.
blender -b --factory-startup --python-exit-code 1 --python sight.py -- <dump>"""
import sys,os,math,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
from mathutils.bvhtree import BVHTree
from geo import Geo
g=Geo(sys.argv[-1],box=(-200,-200,300,300),skip=('StageB3_Foliage','Player/','Figure180','_Bars','S1_Fence','CABLE','UTIL_','PROP_','WALL_District_Retaining_Rails','S1_Spot','_Openings'),hide=[o for o in('S1_Closure_%s'%c for c in 'bghl')])
T=g.T.astype(float); B=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
C=[]
for l in open(H+'/../data/safety_net.txt'):
    p=l.split('\t')
    if p[0]=='reach0_1': C+=[(( int(p[2])+i)*.1,int(p[1])*.1,int(z)/100) for i,z in enumerate(p[3:])]
sel=[]
for c in C:
    if all(math.dist(c[:2],q[:2])>=2.0 for q in sel): sel.append(c)
found=collections.defaultdict(list); K=1800
for x,y,z in sel:
    for el in(3,18):
        e=math.radians(el); d=[]; nm=[]
        for i in range(K):
            a=2*math.pi*i/K; h=B.ray_cast((x,y,z+1.0),(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)),150); d.append(h[3] if h[3] is not None else 150); nm.append(g.name(g.own[h[2]]) if h[2] is not None else 'sky')
        i=0
        while i<K:
            n=next((n for n in range(1,9) if d[i]>d[i-1]+4 and d[i]>d[(i+n)%K]+4 and min(d[(i+k)%K] for k in range(n))>max(d[i-1],d[(i+n)%K])+4),0)
            if n:
                near=max(d[i-1],d[(i+n)%K]); a=2*math.pi*(i+n/2)/K; w=near*2*math.pi*n/K
                if w<.35 and near<20: found[tuple(sorted((nm[i-1],nm[(i+n)%K])))].append((round(w,2),round(x+near*math.cos(a),1),round(y+near*math.sin(a),1),round(z+1+near*math.tan(e),1),nm[i],(round(x,1),round(y,1))))
                i+=n
            else: i+=1
print(len(sel),'eye points, 2 heights,',K,'directions each')
for k,v in sorted(found.items(),key=lambda t:-len(t[1])): print(len(v),k,'|',v[:3])
