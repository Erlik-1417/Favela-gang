# writes lot_layout.json from the drawing's own numbers. Run: blender -b --factory-startup --python look_lot.py -- <out> after arrive export
import json,re
ML=json.load(open('C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-MOCKUP-09/data/mockup_layout.json',encoding='utf8')); B_={b['id']:b for b in ML['new_buildings']}; HS=[]
for h in('S1_mkt','S1_F1','S1_F23','S1_F4','S1_F5','S1_F6','S1_F7','S1_A4','S1_N2','S1_G1','S1_G2'):
    b=B_[h]; ws=[{k:v for k,v in w.items() if k!='house'} for w in REC if w['house']==h]
    if h=='S1_mkt': ws=[w for w in ws if w['bands'][0]['look']!='Wall_Shop']
    HS.append(dict(id=h,polygon_xy=b['polygon_xy'],grey_base_z=b['base_z'],grey_top_z=round(b['base_z']+b['height_m'],3),walls=ws))
C_={**C,**LOTCOL}
used={b['look'] for h in HS for w in h['walls'] for b in w['bands']}|{o[k] for h in HS for w in h['walls'] for o in w['openings'] for k in('m','fr','sh','surr') if k in o}
g_=open(HERE_+'lot_ground.py',encoding='utf8').read(); i=g_.index('for a,b,rx,ry,an,t in(')+len('for a,b,rx,ry,an,t in'); PA=eval(g_[i:g_.index('):',i)+1])
J=dict(task='A-SCENE1-LOT-01',source='verification/A-SCENE1-ROUTES-01/scripts/look_lot/look_lot.py export (look approved 2026-12-28)',frame='Blender metres: +X east, +Y north and uphill, +Z up. Unity position = (-X, Z, -Y). Polygons counter-clockwise. s runs from wall_from to wall_to, outward is to the right of that direction. Openings: s and z ranges in metres; k door, window or hole, m leaf, fr frame, gr grille, sh shutters, surr surround, aw awning. S1_F23 has two entries for its street wall: two homes in one block.',
    houses=HS,looks_linear_rgb={k:C_.get(k) for k in sorted(used|set(LOTCOL))},
    market=dict(floor_z=3.225,room_inner_xy=[21.2,31.7,30.64,36.72],ceiling_z=6.6,shutter_open_s=[.75,3.75],shutter_closed_s=[5.15,7.75],
        interior_copies=dict(meshes=sorted(SHOP),place='turned by 180 degrees: x = 70.4 - x0, y = 49.2 - y0, z = z0 + 2.18'),
        gas_cage_s=[.35,1.55],drink_crates_s=[1.83,2.73],fruit_stand_s=[3.96,5.0]),
    letters=[dict(on='S1_mkt east wall',text=t,s=s,z=z,cap_height_m=h,colour=c,shadow=sh) for t,s,z,h,c,sh in(('MERCADINHO',.75,5.86,.60,'red','blue'),('ARROZ  FEIJÃO',.75,5.10,.27,'blue',None),('CAFÉ  PÃO',.75,4.70,.27,'blue',None),('GÁS  GELO',.75,4.30,.27,'red',None))]
        +[dict(on='S1_mkt north wall',text='MERCADINHO',s=.8,z=6.06,cap_height_m=.46,colour='red',shadow='blue'),dict(on='wooden board, S1_mkt north wall, s 3.97 to 4.95, z 4.57 to 5.19',text='FIADO',s=4.20,z=4.90,cap_height_m=.17,colour='red',shadow=None),dict(on='the same board',text='SÓ AMANHÃ',s=4.09,z=4.69,cap_height_m=.125,colour='blue',shadow=None)]
        +[dict(on='BLD_Residential_004 north wall, frame from (36.78, 28.86) to (32.02, 28.86)',text=t,s=.62,z=z,cap_height_m=.34,colour=c,shadow=None) for t,z,c in(('FRETES E',4.30,'blue'),('MUDANÇAS',3.83,'red'))],
    letter_colours_linear_rgb=dict(red=(.50,.07,.045),blue=(.07,.14,.34)),
    ground=dict(open_ground_polygon_xy=OPEN_,height_rule='z 3.20 where y <= 38.0; from there a straight slope to 3.55 at y 43.6; meets S1_LaneUp at x 31.4',bare_earth_polygon_xy=LOT_,bare_earth_m2_in_drawing=39.9,cement_patches_x_y_rx_ry_angle_tone=PA),
    goal=dict(piles_xy=[[34.29,29.75],[34.46,31.81]],bricks_per_pile=5,brick_m=[.22,.11,.065],opens_towards='west, the market wall is 3.5 m behind it',ball=dict(place=[37.0,31.2],radius_m=.11)),
    small_fixes=dict(paint_edges=[dict(house='CL08_D02',strip_xy=[[24.36,48.42],[24.50,48.38]],z=[4.48,7.28],wall_beside='brick',picture='approved_paint_edge.jpg'),dict(house='CL08_D04',strip_xy=[[24.88,45.18],[25.02,45.24]],z=[3.77,6.57],wall_beside='grey cement render'),dict(house='CL08_D04',strip_xy=[[27.50,39.12],[27.64,39.18]],z=[3.77,6.57],wall_beside='grey plaster')],
        flush_ends=[dict(object='CL08_D04_Roof',part='ends of the three wooden beams, both gable walls',z=[9.45,9.82]),dict(object='S5B_C01_Roof',part='wooden beam ends, both gable walls',z=[11.30,11.64]),dict(object='S5B_C02_Details',part='ends against S5B_C02_Structure, both sides',z=[10.84,11.84])],
        dark_ground_beside_step=dict(house='S1_E1',rect_xy=[12.6,30.4,12.95,31.0])),
    views=[dict(name=k,position=LV[k][0],look_at=LV[k][1],vertical_fov_deg=LV[k][2]) for k in('arrive','market','window','north','east','shop','kick','south','front','fiado','plan','over')]+[dict(name='edge',position=(23.75,46.2,4.88),look_at=(24.95,48.4,6.15),vertical_fov_deg=64)])
J=json.loads(json.dumps(J,default=float)); open(OUT+'/lot_layout.json','w',encoding='utf8',newline='\n').write(re.sub(r'\[\s+([^\[\]{}]*?)\s+\]',lambda m:'['+re.sub(r'\s+',' ',m.group(1))+']',json.dumps(J,indent=1,ensure_ascii=False))+'\n')
np.savez(OUT+'/_by.npz',**{k:np.concatenate(v) for k,v in by.items()})
print('EXPORTED',len(HS),'houses',{h['id']:sum(len(w['openings']) for w in h['walls']) for h in HS}); print('NO COLOUR',[k for k,v in J['looks_linear_rgb'].items() if v is None]); sys.stdout.flush(); import os; os._exit(0)
