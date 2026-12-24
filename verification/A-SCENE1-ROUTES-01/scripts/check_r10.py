# Reads the data of A-SCENE1-MOCKUP-09 back, puts it into the geometry dump of A-SCENE1-MOCKUP-08 (outside the repository) and checks it.
# Usage: blender -b --factory-startup --python-exit-code 1 --python check_r10.py -- <child|adult|door>_<age3|later>
import sys,os,json,csv,math,collections,numpy as np
from mathutils.bvhtree import BVHTree
MODE=sys.argv[-1]; later='later' in MODE; H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/../../A-SCENE1-MOCKUP-09/data/'; D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-08/work/mockup/'
L=json.load(open(H+'mockup_layout.json',encoding='utf8')); M=L['house_door_move']; G=collections.defaultdict(list); W=[]
for l in open(H+'c02_door.obj'):
    a=l.split()
    if a[0]=='g': g=a[1]
    elif a[0]=='v': W.append(tuple(map(float,a[1:])))
    elif a[0]=='f': G[g].append([W[int(i)-1] for i in a[1:]])
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); V=[np.array(t) for t in G.values()]; N=[k for k,t in G.items() for _ in t]
for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    p,n=r[0],int(r[4]); a=r[1]=='1'
    if '/S1_Age3/' in p: a=not later
    if '/S1_Later/' in p: a=later
    if not a or not n or 'Player/' in p or 'Foliage' in p or not r[5] or p.split('/')[-1] in M['replaces']: continue
    V.append(T[int(r[3]):int(r[3])+n]); N+=[p.split('/')[-1]]*n
V=np.concatenate(V); B=BVHTree.FromPolygons(V.reshape(-1,3).tolist(),np.arange(len(V)*3).reshape(-1,3).tolist())
if MODE.startswith('door'):
    a,b=[np.array(q) for q in M['door_corners_xy']]; n=np.array([.543,.84]); n/=np.linalg.norm(n)
    for f in(0,.5,1): c=a+(b-a)*f+n*.02; h=B.ray_cast((*c,5.9),(*n,0),12); print('door at %.0f %% of its width: %.2f m free in front, up to %s'%(f*100,h[3]+.02,N[h[2]]))
    c=(a+b)/2; print('height from the door outward, 0.1 to 1.5 m:',[round(B.ray_cast((*(c+n*d),5.9),(0,0,-1),3)[0][2],2) for d in np.arange(.1,1.55,.1)])
    e=(9.9,39.0,5.6); m=0
    for i in range(400):   # the joint: rays from the spot to the line where the two houses meet
        t=np.array([5.36+.0004*(i%20)*5,39.17,4.7+5.8*i/400])-e; h=B.ray_cast(e,t/np.linalg.norm(t),30); m+=h[0] is None or h[3]>np.linalg.norm(t)+.6
    print('open slit between the houses: %d of 400 rays'%m); sys.exit()
r,st,hs=(.285,.33,(.66,1.05,1.49)) if 'adult' in MODE else (.165,.22,(.42,.60,.77)); S=.05; o=lambda u,v,w:(v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0])
segs=[(k,(a[0]+.007,a[1]+.007),(b[0]+.007,b[1]+.007)) for k in('cadde','ust','dogu') for a,b in zip(L['father_call'][k]['turn_line'],L['father_call'][k]['turn_line'][1:])]
s=L['spawn']['position']; k0=(round(s[0]/S),round(s[1]/S)); seen={k0:s[2]}; Q=collections.deque([k0]); out=0; on=0
while Q:
    k=Q.popleft(); g=seen[k]; x,y=k[0]*S,k[1]*S
    if not(3<x<56 and 6<y<62): out+=1; continue
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        m=(k[0]+a,k[1]+b)
        if m in seen: continue
        u,v=m[0]*S,m[1]*S
        if any(o(p,q,(x,y))*o(p,q,(u,v))<0 and o((x,y),(u,v),p)*o((x,y),(u,v),q)<0 for _,p,q in segs): continue
        h=B.ray_cast((u,v,g+st+.02),(0,0,-1),6)
        if h[2] is None or any(B.find_nearest((u,v,h[0][2]+t),r)[0] is not None for t in hs): continue
        on+=N[h[2]].startswith('S5B_C02'); seen[m]=h[0][2]; Q.append(m)
z=lambda p:min(math.dist((k[0]*S,k[1]*S),p) for k in seen); pts=L['reach_points']+(L['reach_points_later'] if later else [])+L['discovery_spots']
print(MODE,'%.0f m2'%(len(seen)*S*S),'cells at the map edge',out,'points missed',[p for p in pts if z(p)>.2],'cells on the stoop',on)
