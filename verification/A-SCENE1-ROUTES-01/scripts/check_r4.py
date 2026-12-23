# Checks the revision 4 layout data against the geometry of the second mockup (read-only dump outside the repository).
# Usage: blender -b --factory-startup --python-exit-code 1 --python check_r4.py -- <out_dir>   writes map.png (raw) and prints results
import sys,json,math,collections,os
OUTD=sys.argv[-1]; V_=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')).replace('\\','/'); src=open(os.path.dirname(os.path.abspath(__file__))+'/preview_lot_r4.py',encoding='utf8').read().split("if MODE=='measure':")[0]
sys.argv=['x','--','o','none']; exec(src)
L=json.load(open(V_+'/A-SCENE1-MOCKUP-03/data/mockup_layout.json',encoding='utf8'))
nocol={r[0].split('/')[-1] for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE) if len(r)>5 and 'Collider' not in r[5]}
chg=[b for b in L['new_buildings'] if b['changed_in_revision_4']]
out={'S1_F1','S1_F2','S1_F3','S1_A4','S1_Joint_A4_E2','S1_ClimbingAlley','S1_ClimbingAlley_SideFill','S1_LotSurface'}
P=[p for p in BASE if p[2] not in out and not p[2].startswith(('S1_Terrace_','S1_Closure')) and not(p[2].startswith('S1_F') and 'Openings' in p[2]) and p[2]!='S1_A4_Openings']
A=lambda t,k,n:P.append((np.array(t,dtype='f4'),k,n))
for b in chg: A(box(b['polygon_xy'],.4,b['base_z']+b['height_m']),'New_Light',b['id'])
def bar(a,b,w=.1):
    d=math.dist(a,b); u=(-(b[1]-a[1])/d*w/2,(b[0]-a[0])/d*w/2); return [(a[0]+u[0],a[1]+u[1]),(b[0]+u[0],b[1]+u[1]),(b[0]-u[0],b[1]-u[1]),(a[0]-u[0],a[1]-u[1])]
def tree(Q):
    T=np.concatenate([np.asarray(p[0],'f4').reshape(-1,3,3) for p in Q]); N=[p[2] for p in Q for _ in range(len(np.asarray(p[0]).reshape(-1,3,3)))]
    return BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist()),N
wantcol=lambda p:p[2] not in nocol and not p[2].startswith(('BKD','S1_Figure','S1_Discover','S1_Lot'))
G,GN=tree([p for p in P if p[2].startswith(('TERRAIN','STAIR','S1_STAIR'))]); W,WN=tree([p for p in P if wantcol(p)]); H,HN=tree(P)
print('1. closure ends: gap to the nearest wall along the closure line (m), 0.3 m and 1.0 m above ground')
for c in L['closures']:
    a,b=c['ends_xy']; m=((a[0]+b[0])/2,(a[1]+b[1])/2); l=math.dist(a,b); z=G.ray_cast((*m,3+ (4 if m[1]>44 else 3)),(0,0,-1),20)[0][2]; r=[]
    for h in(.3,1.0):
        for p in(a,b):
            q=W.ray_cast((*m,z+h),((p[0]-m[0])*2/l,(p[1]-m[1])*2/l,0),30); r.append('%.2f %s'%(q[3]-l/2,WN[q[2]]) if q[2] is not None else 'none')
    print('  ',c['id'],'length %.2f'%l,r)
for c in L['closures']: A(box(bar(*c['ends_xy']),0,9),'Bars','closure_'+c['id'])
t=L['terrace_curb']; A(box(bar(t['extend_from'],t['extend_to'],.2),1,t['top_z']),'Conc','curb')
F,FN=tree([p for p in P if wantcol(p)])
S=.15; rt=[[np.array(p[:2]) for p in L[k]] for k in('route_out','passage')]
gx,gy=np.meshgrid(np.arange(380)*S,np.arange(400)*S,indexing='ij'); near=np.full(gx.shape,9e9)
for r in rt:
    for a,b in zip(r,r[1:]):
        e=b-a; q=np.clip(((gx-a[0])*e[0]+(gy-a[1])*e[1])/(e@e),0,1); near=np.minimum(near,np.hypot(gx-a[0]-q*e[0],gy-a[1]-q*e[1]))
s=L['spawn']['position']; k0=(round(s[0]/S),round(s[1]/S)); seen={k0:s[2]}; Q=collections.deque([k0]); esc=0
while Q:
    k=Q.popleft(); x,y=k[0]*S,k[1]*S; g=seen[k]
    if not(3<x<53 and 9<y<57): esc+=1; continue
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        m=(k[0]+a,k[1]+b)
        if m in seen or any(F.ray_cast((x,y,g+h),(a,b,0),.32)[2] is not None for h in(.3,.5,.85)): continue
        h=F.ray_cast((x+a*S,y+b*S,g+.6),(0,0,-1),6)
        if h[2] is None or h[0][2]-g>.2 or g-h[0][2]>1: continue
        seen[m]=h[0][2]; Q.append(m)
print('2. child-size flood fill, all gates shut, NO invisible limit: area %.0f m2, cells that reach the edge of the map: %d, farthest from the route outside the lot area: %.1f m'%(len(seen)*S*S,esc,max(near[k] for k in seen if not(31<k[0]*S<48.4 and 28<k[1]*S<44))))
for p in L['reach_points']: print('   reach point',p,'OK' if any((round(p[0]/S)+i,round(p[1]/S)+j) in seen for i in(-1,0,1) for j in(-1,0,1)) else 'NOT REACHED')
print('3. hillside rays'); 
for v in L['hill_view_checks']:
    m=[q for q in L['view_moments'] if q['n']==v['moment']][0]['position']; bad=[]
    for a in range(v['azimuth_from'],v['azimuth_to']+1):
        d=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),math.tan(math.radians(v['ray_elevation_deg'])))).normalized(); q=H.ray_cast((m[0],m[1],m[2]+1),d,60)
        if q[2] is not None and not HN[q[2]].startswith('BKD'): bad.append((a,HN[q[2]]))
    print('   moment',v['moment'],'azimuth',v['azimuth_from'],'to',v['azimuth_to'],'blocked:',bad or 'none')
print('4. widths, wall to wall 1.1 m above ground')
for w in L['width_stations']:
    x,y,z=w['point']; a=math.radians(w['travel_azimuth_deg']+90); d=0; ok=True
    WW=W
    for sg in(1,-1):
        q=WW.ray_cast((x,y,z+1.1),(sg*math.cos(a),sg*math.sin(a),0),20); d+=q[3] if q[2] is not None else 99
    print('   ',w['point'][:2],'plan',w['wall_to_wall_m'],'now %.2f'%d)
px=20; x0,x1,y0,y1=3,54,8,58; w,h=(x1-x0)*px,(y1-y0)*px; im=np.ones((h,w,4),'f4'); im[:,:,:3]=(.80,.79,.77)
for j in range(0,h,2):
    for i in range(0,w,2):
        x,y=x0+(i+1)/px,y0+(j+1)/px; q=H.ray_cast((x,y,60),(0,0,-1),70)
        if q[2] is None: continue
        n=HN[q[2]]
        if n.startswith(('TERRAIN','STAIR','S1_STAIR','PROP','CABLE','UTIL','S5C_Edge','WALL')) or 'Figure' in n or 'Curb' in n: continue
        im[j:j+2,i:i+2,:3]=(.93,.62,.36) if n in {b['id'] for b in chg} else (.45,.62,.80) if n.startswith('S1_mkt') else (.60,.58,.56) if n.startswith('S1_') else (.68,.66,.64)
for (i,j),z in seen.items():
    a,b=int((i*S-x0-S/2)*px),int((j*S-y0-S/2)*px); m=im[b:b+3,a:a+3,:3]; 
    if (abs(m-np.array((.80,.79,.77))).sum(2)<.05).any(): im[b:b+3,a:a+3,:3]=(.72,.86,.66)
I=bpy.data.images.new('i',w,h,alpha=True); I.pixels=im.ravel(); I.filepath_raw=OUTD+'/map.png'; I.file_format='PNG'; I.save()
