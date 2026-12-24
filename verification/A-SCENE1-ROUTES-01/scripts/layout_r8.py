# Writes the layout data of A-SCENE1-MOCKUP-07 from plan_r8b.py, starting from the data of A-SCENE1-MOCKUP-06: mockup_layout.json and street_surface.obj (Blender metres, one group per surface).
# Usage: blender -b --factory-startup --python-exit-code 1 --python layout_r8.py -- <out_dir> layout
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); out=sys.argv[-2]; __file__=H+'/plan_r8b.py'; exec(open(__file__,encoding='utf8').read())
J=json.load(open(H+'/../../A-SCENE1-MOCKUP-06/data/mockup_layout.json',encoding='utf8')); rd=lambda v,n=3:round(float(v),n); names=sorted({k for k,*_ in objects(False)}|{k for k,*_ in objects(True)})
J['task']='A-SCENE1-MOCKUP-07'; J['source']='verification/A-SCENE1-ROUTES-01/scripts/layout_r8.py (option A, revision 8)'
st={('ramp' if k=='patch1' else k):t for k,t in street().items() if len(t)}; lines_=[]; i=1; cnt={}
for k in sorted(st):
    t=st[k].astype('f8'); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(n,axis=1); t,n=t[a>1e-9],n[a>1e-9]/a[a>1e-9][:,None]
    flat=(n[:,2]>.35)|(n[:,2]<-.35) if not k.startswith('moto') else np.zeros(len(t),bool); up=t[flat].copy(); f=n[flat][:,2]<0; up[f]=up[f][:,::-1]; side=t[~flat]; t=np.concatenate([up,side,side[:,::-1]])
    lines_.append('g '+k); cnt[k]=len(t)
    for q in t: lines_+=['v %.4f %.4f %.4f'%tuple(p) for p in q.tolist()]+['f %d %d %d'%(i,i+1,i+2)]; i+=3
open(out+'/street_surface.obj','w',newline='\n').write('# A-SCENE1-MOCKUP-07 main street. Blender metres, Z up. Counter-clockwise seen from the visible side; steep faces are written twice, once per side.\n'+'\n'.join(lines_)+'\n')
xs=list(range(0,61,4)); g_=lambda x,y:rd(ground(min(x,59.9),y))
J['street_surface']=dict(mesh='data/street_surface.obj',groups=cnt,y_wall_line_north=12.4,kerb_y_north=KERB_N,kerb_y_south=KERB_S,road_width_m=rd(KERB_N-KERB_S),kerb_height_m=KERB_H,road_fall_to_south=CROSSFALL,x_range=[0,60],y_range=[YARD_END,13.0],
    heights=dict(x=xs,north_wall=[g_(x,12.4) for x in xs],road_north=[g_(x,KERB_N-.01) for x in xs],road_south=[g_(x,KERB_S+.01) for x in xs],sidewalk_south=[g_(x,KERB_S-.2) for x in xs]),
    old_ground=J['street_surface']['old_ground'],note='replaces the street of mockup 06 completely; sidewalk heights in the mesh vary around the listed values')
rows=[]
for b in MOVE:
    ob=[k for k in names if shift(k)==b]; t=np.concatenate([moved(T[o:o+n],k) for k,o,n,c,m in objects(False) if k in ob and k.endswith(('Structure','Walls'))]).reshape(-1,3); x0,x1,y0=t[:,0].min(),t[:,0].max(),t[:,1].min()
    rows.append(dict(id=b,move_y_m=rd(-MOVE[b])+0.,lift_z_m=rd(lift(b)),objects=ob,base_z_after=rd(t[:,2].min()),lowest_ground_under_it_z=rd(min(ground(x,y) for x in np.linspace(x0,x1,5) for y in np.linspace(max(y0,YARD_END),SOUTH,5)))))
J['houses_across']=dict(moved=rows,note='moves count from the source scene FavelaCompositionV2IntegratedR10_TerrainB3, not from mockup 06; close every open space between a moved house and the ground with a plain base down to 0.3 m below the ground')
J['poles_south'].update(x=list(POLES[0]),move_y_m=[-v for v in POLES[1]],pole_y_after=rd(KERB_S-.2)); J['motorcycle']['rear_wheel_xy']=[rd(v) for v in MOTO]
c=J['father_call']['cadde']; c['first_line']=[list(p) for p in CALL['cadde']['first']]; c['turn_line']=[list(p) for p in CALL['cadde']['turn']]; c['walk_back_m']=CALL['cadde']['back']; assert J['father_call']['dogu']['turn_line']==[list(p) for p in CALL['dogu']['turn']]
J['reach_points']=[p for p in L['reach_points'] if p not in REACH_OFF]+REACH_NEW; G2=lambda x,y:rd(ground(x,y),2)
J['view_moments_added']=[dict(name=n,position=[x,y,G2(x,y)],look_azimuth_deg=a) for n,x,y,a in(('main street from the west',13.5,10.0,1),('main street beside the stair',25.2,11.3,356),('home sidewalk close',21.2,11.95,358),('sidewalk where the father calls',25.4,12.05,270),('sidewalk across with the motorcycle',35.0,10.0,200))]+[v for v in J['view_moments_added'] if v['name']=='terrace from the door']
B,N=bvh(scene(False,False)); clear=[]
for a in range(262,292):
    q=math.radians(a); h=B.ray_cast((25.45,16.2,3.43),Vector((math.cos(q),math.sin(q),-math.tan(math.radians(1)))).normalized(),400)
    if h[2] is None or N[h[2]].startswith(('BKD','UTIL_District')): clear.append(a)
J['downhill_view_check']['azimuths_deg']=clear
json.dump(J,open(out+'/mockup_layout.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=1)
print('triangles',cnt); print('clear azimuths',clear); [print(q['id'],q['move_y_m'],q['lift_z_m'],'base',q['base_z_after'],'ground',q['lowest_ground_under_it_z']) for q in rows]; print(J['poles_south']['move_y_m'],J['father_call']['cadde'],J['view_moments_added'])
