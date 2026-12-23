# Revision 4 second proposal: no green beds, no half-built house, no invisible edge. Usage: blender -b --factory-startup --python preview_lot_r4b.py -- <out_dir> measure|render
import sys; MODE_=sys.argv[-1]; OUT_=sys.argv[-2]
src=open('C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/preview_lot_r4.py',encoding='utf8').read().split("if MODE=='measure':")
exec(src[0])
SHIFT=2.5
def scene5(s,gates=True):
    drop=('S1_F1','S1_F2','S1_F3','S1_LotSurface','S1_F1_Openings','S1_F2_Openings','S1_F3_Openings','S1_ClimbingAlley','S1_A4','S1_A4_Openings','S1_Joint_A4_E2','S1_Closure_e')
    P=[p for p in BASE if p[2] not in drop and not p[2].startswith('S1_Terrace_')]; A=lambda t,k,n:P.append((np.array(t,dtype='f4'),k,n)); y=43-s
    A(box(R(31.4,39.4,34.9,43),1.2,11.8),'New_Light','S1_F1'); A(cards(32,39.4,34.9,43,0,1.0,[3.2,5.9,8.6],'S')+cards(32,39.4,34.9,43,0,9,[5.9,8.6],'E'),'Opening','cards')
    A(box(R(34.9,y,41.6,y+3.1),1.5,9.3),'New_Light','S1_F23'); A(cards(34.9,y,41.6,y+3.1,0,2.9,[3.6,6.4],'S')+cards(34.9,y,41.6,y+3.1,0,9,[3.6,6.4],'E'),'Opening','cards')
    for i in range(8): A(box(R(41.6,43.9+i*.55,43.2,49.4),2,3.75+(i+1)*.19),'Stair','S1_Alley')
    A(box(R(41.8,26.95,46.0,31.6),.4,8.5),'New_Light','S1_A4'); A(cards(41.8,26.95,46,31.6,0,2.9,[3.2,5.9],'W')+cards(41.8,26.95,46,31.6,0,9,[3.2,5.9],'W'),'Opening','cards'); A(box([(45.95,31.6),(46.4,34.6),(46.45,34.6),(46.0,31.6)],1.5,4.8),'Brown','S1_Wall_e')
    if gates:
        for x in np.arange(41.64,43.2,.12): A(box(R(x,43.6,x+.03,43.63),3.3,5.8),'Bars','gate_g')
        for q in range(2): A(box(R(41.6,43.6,43.2,43.63),3.6+q*1.9,3.65+q*1.9),'Bars','gate_g')
        for x in np.arange(40.64,41.8,.12): A(box(R(x,28.3,x+.03,28.33),2.2,5.3),'Bars','gate_h')
        for q in range(2): A(box(R(40.6,28.3,41.8,28.33),3.4+q*1.7,3.45+q*1.7),'Bars','gate_h')
    A([[(37.4,31.5,3.215),(*LOT4[i],3.215),(*LOT4[(i+1)%len(LOT4)],3.215)] for i in range(len(LOT4))],'Dirt','S1_Lot')
    return P
def bvh(P):
    V=np.concatenate([p[0] for p in P]); N=[p[2] for p in P for _ in range(len(p[0]))]
    return BVHTree.FromPolygons([tuple(map(float,q)) for q in V.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(V))]),N
if MODE_=='measure':
    for s in(2.5,):
        B,N=bvh(scene5(s))
        for lab,e in(('arrive',(33.2,35.8,4.2)),('south',(38.3,30.0,4.2))):
            g=[0]*101
            for a in range(10,111,1):
                c,q=math.cos(math.radians(a)),math.sin(math.radians(a))
                for el in np.arange(.25,40,.5):
                    h=B.ray_cast(e,Vector((c,q,math.tan(math.radians(el)))).normalized(),400)
                    if h[2] is not None and N[h[2]].startswith('BKD_Favela'): g[a-10]+=.5
            w=[a+10 for a in range(101) if g[a]>=5]; print('shift',s,lab,'total',round(sum(g)),'az',w and (w[0],w[-1]))
    for gates in(True,):
        P=[p for p in scene5(2.5,False) if not p[2].startswith(('S1_Closure','BKD','S1_Figure','S1_Lot','cards'))]; C=lambda a,b:P.append((np.array(box([a,b,(b[0]+.05,b[1]+.05),(a[0]+.05,a[1]+.05)],1,6),dtype='f4'),'Bars','closure'))
        C((45.95,31.6),(46.4,34.6)); C((48.2,38.6),(48.2,42.4))
        if gates: C((41.6,43.6),(43.2,43.6)); C((40.6,28.3),(41.8,28.3))
        G=bvh([p for p in P if p[2].startswith(('TERRAIN','S1_Alley'))])[0]; B,N=bvh([p for p in P if not p[2].startswith('TERRAIN')])
        z={}
        def gz(i,j):
            if (i,j) not in z:
                h=G.ray_cast((i*.15,j*.15,7),(0,0,-1),9); z[i,j]=h[0][2] if h[2] is not None else None
            return z[i,j]
        st=(int(38/.15),int(32/.15)); seen={st}; Q=[st]; esc=[]
        while Q:
            i,j=Q.pop(); x,y=i*.15,j*.15
            if not(31.4<x<52 and 24<y<50.5): esc.append((round(x,1),round(y,1))); continue
            g=gz(i,j)
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                k=(i+a,j+b)
                if k in seen: continue
                g2=gz(*k)
                if g2 is None or g2-g>.2: continue
                if any(B.ray_cast((x,y,g+hh),(a,b,0),.33)[2] is not None for hh in(.45,.9)): continue
                seen.add(k); Q.append(k)
        print('gates',gates,'reachable m2',round(len(seen)*.0225),'escapes',len(esc),'at x<31.5 (street back):',sum(e[0]<31.5 for e in esc),'others',sorted({(round(e[0]),round(e[1])) for e in esc if e[0]>=31.5})[:12],'extent',[round(f(q[k] for q in seen)*.15,1) for k in(0,1) for f in(min,max)])
        print('  reach samples S alley (43,26):',any(abs(i*.15-43)<.3 and abs(j*.15-26)<.3 for i,j in seen),' old terrace (40,39.5):',any(abs(i*.15-40)<.3 and abs(j*.15-39.5)<.3 for i,j in seen),' behind F4 (44,48):',any(abs(i*.15-44)<.3 and abs(j*.15-48.2)<.3 for i,j in seen),' W of F1 (31.7,41.5):',any(abs(i*.15-31.7)<.2 and abs(j*.15-41.5)<.3 for i,j in seen))
    sys.exit()
scene=lambda v:scene5(SHIFT); MODE='new'; OUT=OUT_
exec("sc=bpy.context.scene"+src[1].split("sc=bpy.context.scene",1)[1].replace("samples=24","samples=16").replace("OUT+'/%s_","OUT+'/r5%s_"))
