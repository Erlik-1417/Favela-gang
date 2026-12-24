# Writes the revision 6 layout data from the revision 5 data and the constants in plan_r6d.py. Usage: blender -b --factory-startup --python-exit-code 1 --python layout_r6.py
import json,os,math
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); V=os.path.abspath(H+'/../..').replace('\\','/'); OUT=V+'/A-SCENE1-MOCKUP-05/data/mockup_layout.json'
L=json.load(open(V+'/A-SCENE1-MOCKUP-04/data/mockup_layout.json',encoding='utf8'))
c={}; s=open(H+'/plan_r6d.py',encoding='utf8').read(); exec(s[s.index('WALL_Y='):s.index('# ---- geometry')],c)
q=lambda l:[[round(v,3) for v in p] for p in l]
L['task']='A-SCENE1-MOCKUP-05'; L['source']='verification/A-SCENE1-ROUTES-01/scripts/layout_r6.py (option A, revision 6)'
for b in L['new_buildings']: b.pop('changed_in_revision_5',None)
L['hidden_objects']['old_yard_wall']=['CL08_Quintal_D03_D04_Wall_'+k for k in('Details','Structure','Walls')]
del L['terrace_curb']
name=dict(r6Plaster='rendered masonry, ochre',r6Block='bare red-brown brick',r6Cement='grey cement render',r6Stone='dark rubble stone'); top=dict(brick='solid brick parapet',bars='vertical iron bars',pipe='iron pipe railing, three rails',cobogo='cobogo screen (pierced blocks), see-through',sheet='corrugated metal sheets')
T=c['TERR']; st=c['STAIR']; n=st['risers']; y0,y1=st['y']; lo=.65+.115*(y0-.02-10); rise=(T-lo)/n; tr=(y1-y0)/(n-1)
L['street_surface']=dict(rule='z = 0.65 + 0.115 * (y - 10) for y from 10.0 to the terrace edge, never above the height of today',x_full=[17.0,37.2],blend_west='from today at x 16.0 to the rule at x 17.0',blend_east='from the rule at x 37.2 to today at x 39.4',south_of_y_10='unchanged',note='this removes the bulge of about 1.2 m in the main street')
L['terrace']=dict(height_z=T,ground_rule='from the terrace edge north to y 14.8: the smaller of 2.40 and the height of today at (x, 14.75); north of y 14.8: unchanged',
 edge_pieces=[dict(start=list(a),end=list(b),wall=name[m],wall_width_m=.24 if a[1]<14.7 and b[1]<14.7 else .2,wall_top_z=T,on_top=top[k],on_top_height_m=h) for a,b,m,k,h in c['PIECES']],
 east_bank_wall=[dict(x=[a,b],y=12.6,width_m=.2,top_z=z,wall=name['r6Stone']) for a,b,z in c['WALL_END']],
 pillars=[dict(center=[x,y],size_m=.24,height_above_terrace_m=h,rebar='four thin bars, about 0.4 m longer') for x,y,h in c['PILLARS']],
 stair=dict(x=list(st['x']),y=list(st['y']),bottom_z=round(lo,3),top_z=T,risers=n,steps=[dict(front_edge_y_west=round(y0+tr*i+c['STEP_Y'][i]+c['SKEW'][i],3),front_edge_y_east=round(y0+tr*i+c['STEP_Y'][i]-c['SKEW'][i],3),top_z=round(lo+rise*(i+1)+c['STEP_H'][i+1],3)) for i in range(n-1)],note='the last riser is the terrace edge at y 14.8; irregular on purpose, risers 0.149 to 0.177 m'),
 surface_patches=[dict(polygon_xy=q(p),colour=name[k],note='follows the ground, at most 0.02 m thick') for p,k in c['PATCH']],
 water_tank=dict(center=list(c['TANK']),radius_m=.52,tank_z=[T+.5,round(T+1.3,2)],base_size_m=1.0,base_height_m=.5,colour='blue on bare brick'),
 stacked_bricks=[dict(rect=[a,b,d,e],height_m=h) for a,b,d,e,h in c['BRICKS']],
 washing_line=dict(posts=q(c['LINE']),post_height_m=1.9,line_height_m=1.82,cloths=[dict(along=[f,g],drop_m=l,colour=k) for f,g,l,k in((.12,.3,.55,'white'),(.36,.5,.7,'red'),(.56,.76,.5,'blue'),(.8,.92,.6,'yellow'))]),
 both_states=True)
L['yard_wall']=dict(ends_xy=q(c['YARD']),width_m=.12,top_z=5.45,wall='light render',note='replaces the old yard wall and touches CL08_D04 and S1_F1 without a gap; both states')
R=L['roadworks']; R['trench'][0]=[[30.78,13.2],[31.78,13.2],[31.95,18.0],[30.95,18.0]]; R['fence_home'][2]=list(c['FENCE_HOME2'][1]); del R['fence_lot']
x,y,a,b,h=c['HEAPS'][0]; R['spoil_heaps'][1]=dict(center=[x,y],radius=[a,b],height_m=h); R['pipes'][1].update(start=[31.35,13.3],end=[31.5,17.6],center_z=1.42)
R['tape_lot']=dict(ends_xy=q(c['TAPE']),posts='two wooden posts, 1.15 m high',strips_height_m=[.3,.65,1.0],strip_width_m=.075,colours='yellow and black stripes',collider_height_m=1.1)
g=c['SIGN']; R['sign_lot']=dict(center=list(g['at']),faces='the lot, the same direction as the tape',shape='square on its corner',diagonal_m=g['diagonal'],lowest_corner_above_ground_m=g['base'],colours='orange, black border line, black symbol',symbol='worker with a shovel beside a heap, no text',stand='three thin dark legs',ground_z=3.2,collider='one box around sign and legs, up to the top corner')
L['width_stations'][7]['wall_to_wall_m']=2.44
F=L['father_call']; F['cadde'].update(first_line=q(c['CADDE']['first']),turn_line=q(c['CADDE']['turn'])); del F['later_state_extra']
for k,v in(('cadde',1.5),('ust',1.5),('dogu',.7)): F[k]['walk_back_m']=v
L['reach_points']+=[[25.4,11.2],[23.0,11.2],[28.8,11.2],[21.5,13.8]]; L['reach_points_later']=[[35.0,14.0],[31.4,13.9]]
L['view_moments_added']=[dict(name='terrace from the door',position=[25.6,17.1,2.43],look_azimuth_deg=268),dict(name='main street toward the terrace',position=[17.6,9.4,.72],look_azimuth_deg=25),dict(name='stair from the street',position=[23.6,10.9,.75],look_azimuth_deg=55),dict(name='tape and sign from the lot',position=[32.75,31.75,3.2],look_azimuth_deg=246),dict(name='new wall beside the market',position=[33.6,36.9,3.2],look_azimuth_deg=150)]
os.makedirs(os.path.dirname(OUT),exist_ok=True); json.dump(L,open(OUT,'w',encoding='utf8',newline='\n'),indent=1,ensure_ascii=False)
