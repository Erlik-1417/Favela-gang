# Writes the revision 5 layout data from the revision 4 data. Usage: blender -b --factory-startup --python-exit-code 1 --python layout_r5.py
import json,os
V=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')).replace('\\','/')
L=json.load(open(V+'/A-SCENE1-MOCKUP-03/data/mockup_layout.json',encoding='utf8')); R=lambda a,b,c,d:[[a,b],[c,b],[c,d],[a,d]]
L['task']='A-SCENE1-MOCKUP-04'; L['source']='verification/A-SCENE1-ROUTES-01/scripts/layout_r5.py (option A, revision 5)'
new=[]
for b in L['new_buildings']:
    b.pop('changed_in_revision_4',None); b['changed_in_revision_5']=False
    if b['id']=='S1_N1': continue
    if b['id']=='S1_mkt': b.update(polygon_xy=R(21.15,29.16,30.85,36.92),changed_in_revision_5=True)
    if b['id']=='S1_C4': b.update(polygon_xy=[[21.15 if p[0]==21.45 else p[0],p[1]] for p in b['polygon_xy']],changed_in_revision_5=True)
    new.append(b)
def h(i,q,s,hh,z,w): new.append(dict(id=i,polygon_xy=q,storeys=s,height_m=hh,base_z=z,changed_in_revision_5=True,backdrop_only=True,where=w))
h('S1_U1',R(17.2,60.0,21.6,64.6),2,5.9,4.8,'upper street, west side')
h('S1_U2',R(21.6,63.6,26.0,67.6),2,5.9,4.9,'upper street, end of the view')
h('S1_U3',R(26.0,64.6,31.4,68.6),3,8.6,4.9,'upper street, outside of the bend')
h('S1_U4',R(31.4,60.4,35.6,68.6),2,5.9,4.8,'upper street, end of the bend')
h('S1_G1',R(54.6,39.6,58.4,44.4),2,5.9,3.2,'east of the lot, end of the view')
h('S1_G2',R(54.6,35.2,58.0,39.6),1,3.2,3.2,'east of the lot, end of the view')
L['new_buildings']=new
for k in L['market_openings']: L['market_openings'][k]=[[round(x-.3,2),y] for x,y in L['market_openings'][k]]
L['apron']['rect'][0]=30.85
L['closures']=[{k:v for k,v in c.items() if k!='changed_in_revision_4'} for c in L['closures'] if c['id'] not in('c','f','k')]
L['joints_to_keep']=[dict(id='S1_Joint_E3_C01',note='recessed filler of the third mockup, accepted by the director')]
L['joints_to_remove']=['S1_Joint_mkt_N1','S1_Joint_N1_BLD004']
L['upper_ground']=dict(polygon_xy=R(17.0,59.4,35.8,68.8),z_south=4.75,z_north=4.95,note='street surface joining the existing ground at y 59.4 to 60; seen, not walked')
L['terrace_curb']=dict(line_y=14.9,width_m=.2,top_z=2.705,segments_age_3=[[20.2,24.4],[26.8,30.1]],segments_later=[[20.2,24.4],[26.8,37.0]],note='same height as in the third mockup; the opening of 2.4 m lies in front of the door; the ground runs through it without a step above 0.05 m')
L['roadworks']=dict(
 trench=[[[30.75,12.2],[31.75,12.2],[31.95,18.0],[30.95,18.0]],[[31.25,18.0],[32.15,18.0],[32.15,23.4],[31.25,23.4]],[[30.6,23.4],[31.6,23.4],[31.5,26.2],[30.6,26.2]]],
 trench_floor_z=1.25,
 fence_home=[[29.9,17.6],[30.1,14.9],[30.1,12.2]],fence_lot=[[30.85,29.16],[32.0,28.8]],fence_height_m=1.1,
 spoil_heaps=[dict(center=[33.3,15.9],radius=[1.25,.95],height_m=.85),dict(center=[29.4,13.3],radius=[.7,.8],height_m=.55)],
 pipes=[dict(what='stack of three, diameter 0.30',start=[33.0,16.95],end=[36.0,17.25]),dict(what='one pipe in the trench',start=[31.4,12.6],end=[31.5,17.6])],
 plank=[[30.25,16.1],[32.05,16.22],[32.03,16.46],[30.23,16.34]],
 steps=dict(start=[31.0,26.2,2.42],end=[31.0,29.1,3.2],risers=5,width_m=2.0,x=[30.0,32.0],built_at_age_3=3,note='the lower three are cast at age 3, the rest is earth; all five exist later'))
L['lane_side_walls']=[dict(ends_xy=[[29.9,24.95],[29.9,26.35]]),dict(ends_xy=[[29.9,28.65],[29.9,29.16]]),dict(ends_xy=[[32.37,23.2],[31.98,24.7]])]
L['lane_side_walls_note']='brick, 2.2 m high, in both states; they close the side openings of the lane'
L['short_cut']=[[25.45,16.2],[30.6,16.6],[31.7,19.0],[31.7,23.4],[31.0,25.5],[31.0,28.0],[31.45,29.2],[33.2,31.0]]
L['father_call']=dict(
 cadde=dict(first_line=[[20.2,14.3],[30.1,14.3]],turn_line=[[20.2,12.8],[30.1,12.8]],text=['Oğlum, yola çıkma!','Oğlum, gel buraya!','Araba geçiyor, oğlum!']),
 ust=dict(first_line=[[22.75,53.2],[25.95,53.2]],turn_line=[[22.25,56.0],[26.85,56.0]],text=['Oğlum, uzaklaşma!','Oğlum, nereye?','Yanımda kal, oğlum!']),
 dogu=dict(first_line=[[48.2,38.6],[48.2,42.4]],turn_line=[[51.5,34.5],[51.5,43.2]],text=['Gel buraya, oğlum!','Oğlum, uzaklaşma!','Yanımda kal, oğlum!']),
 later_state_extra=dict(cadde_first_line=[[20.2,14.3],[32.0,14.3]],cadde_turn_line=[[20.2,12.8],[32.8,12.8],[32.8,17.6]]))
L['reach_points']=[p for p in L['reach_points']]+[[25.6,13.6],[21.0,13.6],[24.4,55.2],[50.6,40.5],[50.9,37.4]]
L['view_moments_added']=[dict(name='roadworks from the door',position=[26.5,16.1,2.43],look_azimuth_deg=3),dict(name='roadworks from the lot',position=[33.2,31.2,3.2],look_azimuth_deg=238),dict(name='upper street',position=[24.4,52.6,4.23],look_azimuth_deg=80),dict(name='east of the lot',position=[47.4,40.5,3.35],look_azimuth_deg=0),dict(name='street in front of the home',position=[25.6,15.6,2.43],look_azimuth_deg=270)]
json.dump(L,open(V+'/A-SCENE1-MOCKUP-04/data/mockup_layout.json','w',encoding='utf8',newline='\n'),indent=1,ensure_ascii=False)
