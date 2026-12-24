# Writes the layout data of A-SCENE1-MOCKUP-06 from plan_r7b.py: mockup_layout.json and street_surface.obj (Blender metres, one group per surface).
# Usage: blender -b --factory-startup --python-exit-code 1 --python layout_r7.py -- <out_dir> layout
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); out=sys.argv[-2]; __file__=H+'/plan_r7b.py'; exec(open(__file__,encoding='utf8').read())
rd=lambda v,n=3:round(float(v),n); names=sorted({k for k,*_ in objects(False)}|{k for k,*_ in objects(True)})
L['task']='A-SCENE1-MOCKUP-06'; L['source']='verification/A-SCENE1-ROUTES-01/scripts/layout_r7.py (option A, revision 7)'
st=street(); lines_=[]; i=1; cnt={}
for k in sorted(st):
    lines_.append('g '+k); cnt[k]=len(st[k])
    for t in st[k]: lines_+=['v %.4f %.4f %.4f'%tuple(p) for p in t.tolist()]+['f %d %d %d'%(i,i+1,i+2)]; i+=3
open(out+'/street_surface.obj','w',newline='\n').write('# A-SCENE1-MOCKUP-06 main street. Blender metres, Z up. Triangles are not wound consistently: make them face up or outward.\n'+'\n'.join(lines_)+'\n')
xs=list(range(0,61,4))
L['street_surface']=dict(mesh='data/street_surface.obj',groups=cnt,y_wall_line_north=12.4,kerb_y_north=KERB_N,kerb_y_south=KERB_S,road_width_m=rd(KERB_N-KERB_S),kerb_height_m=KERB_H,road_fall_to_south=CROSSFALL,x_range=[0,60],y_range=[YARD_END,13.0],
    heights=dict(x=xs,north_wall=[rd(ground(min(x,59.9),12.4)) for x in xs],road_north=[rd(ground(min(x,59.9),KERB_N-.01)) for x in xs],road_south=[rd(ground(min(x,59.9),KERB_S+.01)) for x in xs],sidewalk_south=[rd(ground(min(x,59.9),KERB_S-.2)) for x in xs]),
    old_ground='cut every TERRAIN_* copy between y %.2f and 12.35 over the full x range; do not build the street strip of mockup 05 (TERRAIN_S1_Street*)'%YARD_END,note='replaces the street_surface rule of mockup 05; the sidewalk reaches under the terrace edge at x 16 to 39.4')
rows=[]
for b in MOVE:
    ob=[k for k in names if shift(k)==b]; t=np.concatenate([moved(T[o:o+n],k) for k,o,n,c,m in objects(False) if k in ob and k.endswith(('Structure','Walls'))]).reshape(-1,3); x0,x1,y0=t[:,0].min(),t[:,0].max(),t[:,1].min(); ys=max(y0,YARD_END)
    rows.append(dict(id=b,move_y_m=-MOVE[b],lift_z_m=rd(lift(b)),objects=ob,base_z_after=rd(t[:,2].min()),lowest_ground_under_it_z=rd(min(ground(x,y) for x in np.linspace(x0,x1,5) for y in np.linspace(ys,SOUTH,5)))))
L['houses_across']=dict(moved=rows,note='close every open space between a moved house and the ground with a plain base down to 0.3 m below the ground')
L['poles_south']=dict(objects=[k for k in names if k.startswith(('CABLE_Pole','CABLE_S','UTIL_District'))],applies_to='only the triangles whose centre lies south of y 9.5',x=list(POLES[0]),move_y_m=[-v for v in POLES[1]],lift_z_m=.2,pole_y_after=5.55,note='between the listed x the move is interpolated; cable ends that touched a house must touch it again')
L['motorcycle']=dict(rear_wheel_xy=list(MOTO),facing='+X',length_m=1.8,groups=['moto_tyre','moto_red'],note='in street_surface.obj; one plain box collider')
c=L['father_call']
for k in('cadde','dogu'): c[k]['first_line']=[list(p) for p in CALL[k]['first']]; c[k]['turn_line']=[list(p) for p in CALL[k]['turn']]; c[k]['walk_back_m']=CALL[k]['back']
L['reach_points']=[p for p in L['reach_points'] if p not in REACH_OFF]+REACH_NEW
g=lambda x,y:rd(ground(x,y),2)
L['view_moments_added']=[v for v in L['view_moments_added'] if v['name'] in('terrace from the door',)]+[dict(name='main street from the west',position=[13.5,8.4,g(13.5,8.4)],look_azimuth_deg=1),dict(name='main street beside the stair',position=[25.2,11.0,g(25.2,11.0)],look_azimuth_deg=354),dict(name='sidewalk where the father calls',position=[25.4,11.8,g(25.4,11.8)],look_azimuth_deg=270),dict(name='sidewalk across with the motorcycle',position=[36.0,8.5,g(36.0,8.5)],look_azimuth_deg=205),dict(name='east opening',position=[46.0,40.5,3.2],look_azimuth_deg=0)]
B,N=bvh(scene(False,False)); clear=[]
for a in range(262,292):
    q=math.radians(a); d=Vector((math.cos(q),math.sin(q),-math.tan(math.radians(1)))).normalized(); h=B.ray_cast((25.45,16.2,3.43),d,400)
    if h[2] is None or N[h[2]].startswith(('BKD','UTIL_District')): clear.append(a)
L['downhill_view_check']=dict(eye=[25.45,16.2,3.43],ray_elevation_deg=-1,azimuths_deg=clear,may_hit=['BKD_*','UTIL_District_Poles'])
json.dump(L,open(out+'/mockup_layout.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=1)
print('triangles',cnt); print('clear azimuths',clear); [print(q['id'],q['move_y_m'],q['lift_z_m'],'base',q['base_z_after'],'ground',q['lowest_ground_under_it_z'],len(q['objects'])) for q in rows]; print(L['poles_south']['objects']); print(json.dumps(L['street_surface']['heights'])); print(json.dumps(L['view_moments_added']))
