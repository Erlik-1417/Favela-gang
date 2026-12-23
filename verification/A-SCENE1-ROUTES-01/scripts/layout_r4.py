# Writes the revision 4 layout data from the revision 3 data. Usage: blender -b --factory-startup --python-exit-code 1 --python layout_r4.py
import json,os
V=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')).replace('\\','/')
L=json.load(open(V+'/A-SCENE1-MOCKUP-02/data/mockup_layout.json',encoding='utf8'))
R=lambda a,b,c,d:[[a,b],[c,b],[c,d],[a,d]]
L['task']='A-SCENE1-MOCKUP-03'; L['source']='verification/A-SCENE1-ROUTES-01/scripts/layout_r4.py (option A, revision 4)'
new=[]
for b in L['new_buildings']:
    b.pop('added_in_revision_3',None); b['changed_in_revision_4']=False
    if b['id']=='S1_F1': b.update(polygon_xy=R(31.4,39.4,34.9,43.0),storeys=3,height_m=8.6,base_z=3.2,changed_in_revision_4=True)
    if b['id']=='S1_F2': b.update(id='S1_F23',polygon_xy=R(34.9,40.5,41.6,43.7),storeys=2,height_m=5.9,base_z=3.4,changed_in_revision_4=True)
    if b['id']=='S1_F3': continue
    if b['id']=='S1_A4': b.update(polygon_xy=R(41.8,26.95,46.0,31.6),storeys=2,height_m=5.3,base_z=3.2,changed_in_revision_4=True)
    new.append(b)
L['new_buildings']=new
C={c['id']:c for c in L['closures']}
for c in C.values(): c['changed_in_revision_4']=False
C['e'].update(ends_xy=[[45.95,31.6],[46.4,34.6]],changed_in_revision_4=True)
def add(i,k,a,b,h,s,w): C[i]=dict(id=i,kind=k,ends_xy=[a,b],height_m=h,see_through=s,changed_in_revision_4=True,where=w)
add('g','see-through barred gate',[41.6,43.6],[43.2,43.6],2.2,True,'foot of the climbing alley, between S1_F23 and S1_F4')
add('h','see-through barred gate',[40.6,28.3],[41.8,28.3],2.2,True,'southeast of the lot, between S1_N2 and S1_A4')
add('i','solid sheet-metal gate',[9.9,34.2],[8.94,34.83],2.0,False,'top of stair 2, between S1_E1 and S5B_C02')
add('j','solid brick wall',[7.52,48.04],[7.9,48.4],2.2,False,'upper street corner, between S5B_C01 and S1_C2')
add('k','solid sheet-metal gate, two leaves, with a 0.2 x 0.2 m masonry post at its south end on the curb',[29.6,17.6],[29.6,14.7],2.0,False,'east end of the home terrace, from the southeast corner of the home to the curb')
add('l','see-through barred gate',[21.2,19.1],[22.6,19.1],2.0,True,'lane on the west side of the home, between NEW_W1 and the home')
L['closures']=list(C.values())
L['terrace_curb']=dict(keep='curb of the second mockup, centre line y 14.93, x 22 to 37, top z 2.71',extend_from=[22.0,14.93],extend_to=[20.2,14.93],top_z=2.71,width_m=0.2,note='the extension touches the east face of S1_A1')
L['low_terraces']=[]
L['climbing_alley'].update(start=[42.4,43.9,3.55],end=[42.4,48.0,5.3],risers=10,note='behind gate g')
L['lot']=dict(polygon_xy=[[33.45,29.35],[35.6,28.95],[38.4,29.1],[40.9,28.85],[41.35,30.6],[41.2,32.4],[41.35,33.7],[38.9,34.15],[36.3,33.95],[33.85,34.3],[33.6,32.0]],z=3.2,area_m2=38.2,surface='bare earth, flat brown, never green')
L['open_ground']=dict(polygon_xy=[[31.15,36.92],[31.4,39.4],[34.9,40.5],[41.6,40.5],[41.6,43.6],[43.2,43.6],[46.8,43.6],[46.8,42.4],[48.2,42.4],[48.2,38.6],[46.4,38.6],[46.4,34.6],[45.95,31.6],[41.8,31.6],[41.8,28.3],[40.6,28.3],[40.6,28.45],[36.95,28.45],[31.95,29.1],[31.15,29.1]],height_rule='z 3.20 where y <= 38.0; from there a straight slope to z 3.55 at y 43.6',surface='the same grey ground as the lanes, all of it walkable')
L['reach_points']=[[45.4,33.5],[47.6,40.5],[45.0,42.8],[42.4,43.0],[38.0,39.8],[33.5,38.6],[34.0,30.0],[41.2,29.0],[10.2,35.0],[28.8,16.2],[21.9,18.3],[15.1,16.2],[9.4,47.6]]
L['hill_view_checks']=[dict(moment=4,ray_elevation_deg=14.5,azimuth_from=7,azimuth_to=27),dict(moment=5,ray_elevation_deg=14.5,azimuth_from=29,azimuth_to=70)]
json.dump(L,open(V+'/A-SCENE1-MOCKUP-03/data/mockup_layout.json','w',encoding='utf8',newline='\n'),indent=1)
