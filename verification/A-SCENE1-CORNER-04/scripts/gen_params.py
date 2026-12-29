"""mockup_layout.json -> flat text 'key<TAB>id<TAB>numbers' for the Unity builder and runtime (no JSON package in the project)."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(H+'/../../A-SCENE1-MOCKUP-09/data/mockup_layout.json',encoding='utf8')); o=[]
def f(v):
    r=[]
    for x in v: r+= f(x) if isinstance(x,(list,tuple)) else [x]
    return r
def w(k,i,*v): o.append('\t'.join([k,i]+[repr(float(x)) for x in f(v)]))
w('spawn','-',L['spawn']['position'],L['spawn']['facing_azimuth_deg'])
for k in('route_out','route_into_lot','passage'): w(k,'-',L[k])
import math
for c in L['closures']:
    a,b=c['ends_xy']
    if c['id']=='d': w('gate','-',[(a[0]+b[0])/2,(a[1]+b[1])/2],math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),math.dist(a,b),c['height_m'])
    else: w('closure',c['id'],a,b,c['height_m'],{'a':5,'b':1,'c':2,'e':3,'f':2,'g':5,'h':2,'i':0,'j':3,'k':4,'l':2}[c['id']])   # 0 sheet metal, 1 low brick + bars, 2 bars, 3 brick, 4 two sheet leaves + post, 5 gate drawn from gates.obj
for s in L['stairs']: w('stair',s['id'],s['start'],s['end'],s['risers'],s['width_m'])
for b in L['new_buildings']: w('building',b['id'],b['base_z'],b['height_m'],b['polygon_xy']); w('storeys',b['id'],b['storeys'])
for x in L['upper_floor_projections']: w('projection',x['on'],x['rect_xy'],x['underside_above_lane_m'])
w('open','-',L['open_ground']['polygon_xy'])
r=L['roadworks']
for i,q in enumerate(r['trench']): w('trench',str(i+1),q)
w('trenchfloor','-',r['trench_floor_z'])
for i,(a,b) in enumerate(zip(r['fence_home'],r['fence_home'][1:])): w('fence','home_%d'%(i+1),a,b,r['fence_height_m'])
for i,h in enumerate(r['spoil_heaps']): w('heap',str(i+1),h['center'],h['radius'],h['height_m'])
for i,h in enumerate(r['pipes']): w('pipe',str(i+1),h['start'],h['end'],h.get('center_z',0))
w('plank','-',r['plank']); s=r['steps']; w('steps','-',s['start'],s['end'],s['risers'],s['x'],s['built_at_age_3'])
for i,s in enumerate(L['lane_side_walls']): w('lanewall',str(i+1),s['ends_xy'])
g=L['upper_ground']; w('upper','-',g['z_south'],g['z_north'],g['polygon_xy'])
w('shortcut','-',[(x,y,0) for x,y in L['short_cut']])
for n in('cadde','ust','dogu'):
    c=L['father_call'][n]; w('first',n,c['first_line']); w('turn',n,c['turn_line']); w('back',n,c['walk_back_m']); o+=['text_'+n+'_'+str(i)+'\t'+s for i,s in enumerate(c['text'])]
for b in L['new_buildings']:
    if b.get('backdrop_only'): w('backdrop',b['id'],[0])
for i,x in enumerate(L['view_moments_added']): w('viewadd',x['name'].replace(',','').replace(' ','_'),x['position'],x['look_azimuth_deg'])
for i,p in enumerate(L['reach_points']+L['reach_points_later']): w('reachpoint' if i<len(L['reach_points']) else 'reachpoint_later',str(i+1),p)
a=L['climbing_alley']; w('alley','-',a['start'],a['end'],a['risers'],a['width_m'],a['landing_rect_xy'],a['landing_z'])
for i,x in enumerate(L['lane_views']): w('laneview',str(i+1),x['position'],x['look_azimuth_deg'])
w('lot','-',L['lot']['polygon_xy']); w('apron','-',L['apron']['rect'])
for k,v in L['market_openings'].items(): w('opening',k,v)
p=L['parapet_to_remove']; w('parapet',p['object'],p['x'],p['y'],p['z_above'])
r=L['rail_to_open']; w('rail',r['object'],r['near'],r['clear_width_m'])
for v in L['hidden_objects'].values():
    for n in v: w('hide',n)
for n in L['hidden_roots']: w('hideroot',n)
for i,c in enumerate(L['discovery_spots']): w('spot',str(i+1),c)
for m in L['view_moments']: w('moment',str(m['n']),m['position'],m['look_azimuth_deg'])
for i,s in enumerate(L['width_stations']): w('station',str(i+1),s['point'],s['travel_azimuth_deg'],s['wall_to_wall_m'])
# terrace: kinds by the first word of the names in the data
T=L['terrace']; WALL={'rendered':0,'bare':1,'grey':2,'dark':3}; TOP={'solid':0,'vertical':1,'iron':2,'cobogo':3,'corrugated':4}; k1=lambda d,s:d[s.split()[0]]
for i,p in enumerate(T['edge_pieces']): w('edge','%02d'%(i+1),p['start'],p['end'],p['wall_width_m'],p['wall_top_z'],p['on_top_height_m'],k1(WALL,p['wall']),k1(TOP,p['on_top']))
for i,p in enumerate(T['east_bank_wall']): w('bank',str(i+1),p['x'],p['y'],p['width_m'],p['top_z'],k1(WALL,p['wall']))
for i,p in enumerate(T['pillars']): w('pillar',str(i+1),p['center'],p['size_m'],p['height_above_terrace_m'])
q=T['stair']; w('homestair','-',q['x'],q['y'],q['bottom_z'],q['top_z'])
for i,p in enumerate(q['steps']): w('homestep',str(i+1),p['front_edge_y_west'],p['front_edge_y_east'],p['top_z'])
for i,p in enumerate(T['surface_patches']): w('patch',str(i+1),k1(WALL,p['colour']),p['polygon_xy'])
q=T['water_tank']; w('tank','-',q['center'],q['radius_m'],q['tank_z'],q['base_size_m'],q['base_height_m']); w('terracez','-',T['height_z'])
for i,p in enumerate(T['stacked_bricks']): w('bricks',str(i+1),p['rect'],p['height_m'])
q=T['washing_line']; w('washing','-',q['posts'],q['post_height_m'],q['line_height_m'])
for p in q['cloths']: w('cloth',p['colour'],p['along'],p['drop_m'])
q=L['yard_wall']; w('yard','-',q['ends_xy'],q['width_m'],q['top_z'])
q=L['roadworks']['tape_lot']; w('tape','-',q['ends_xy'],1.15,q['collider_height_m'],q['strip_width_m'],q['strips_height_m'])
q=L['roadworks']['sign_lot']; w('sign','-',q['center'],q['ground_z'],q['diagonal_m'],q['lowest_corner_above_ground_m'])
# revision 7: houses across, poles and cables, the sign as a view target
for i,h in enumerate(L['houses_across']['moved']):
    for n in h['objects']: w('move',n,h['move_y_m'],h['lift_z_m'],i)
p=L['poles_south']; w('poles','x',p['x']); w('poles','dy',p['move_y_m']); w('poles','lift',p['lift_z_m'])
for n in p['objects']: w('poleobj',n,[0])
c=L['roadworks']['sign_lot']['center']; e=(32.75,31.75,3.2); w('viewtape','tape_and_sign_from_the_lot',e,math.degrees(math.atan2(c[1]-e[1],c[0]-e[0])))
for q in L['opening_moves']:
    for k in('door','window'): w('openmove',k,q[k]['from_y'],q[k]['to_y'],q[k]['to_z']); o.append('openmove_house\t'+q['object'].replace('_Openings',''))
q=L['house_door_move']; w('housedoor','-',q['door_corners_xy'],q['door_z'])
for k,n in(('houseold','replaces'),('houseadd','adds')):
    for i in q[n]: w(k,i,[0])
C=json.load(open(H+'/../../A-SCENE1-CORNER-01/data/corner_layout.json',encoding='utf8'))   # test corner: the six approved views and four close-ups, 0.5 m from the surface
for v in C['views']: w('cornerview',v['name'],v['position'],v['look_at'],v['vertical_fov_deg'])
w('cornerview','house',(12.65,35.45,5.0),(9.75,39.4,7.15),68)
for n,p,q in(('close_turquoise_S1_E3',(9.7,41.72,5.97),(9.2,41.72,5.90)),('close_broken_edge_S1_E3',(7.90,38.70,6.36),(7.90,39.2,6.36)),('close_plaster_S5B_C02',(8.56,37.66,5.45),(8.29,37.24,5.42)),('close_puddle',(10.30,38.05,5.05),(10.25,38.40,4.76)),('eye_puddle',(10.45,36.9,5.55),(10.25,38.55,4.8)),('eye_puddle_2',(10.6,39.6,5.75),(10.75,41.2,5.0)),('eye_wedge',(8.75,38.15,5.7),(6.4,38.75,4.7)),('eye_wedge_child',(8.6,38.3,5.45),(7.2,38.75,4.6))): w('cornerview',n,p,q,60)
# the places of the four former puddles, coming up and going down the lane, at the eyes of the child (0.90 m) and of an adult (1.65 m). Ground heights as in the third delivery, so that the cameras stand in exactly the same places
for i,(x,y,z,up,down) in enumerate(((10.25,38.5,4.53,(4.44,4.37),(4.72,4.77)),(10.75,41.15,4.82,(4.67,4.59),(4.97,5.07)),(10.15,43.5,5.08,(4.92,4.84),(5.29,5.37)),(9.95,46.2,5.42,(5.25,5.16),(5.62,5.64))),1):
    for way,s,G in(('up',-1,up),('down',1,down)):
        for who,e,far,g in(('child',.90,1.5,G[0]),('adult',1.65,2.2,G[1])): w('cornerview',f'puddle_{i}_{way}_{who}',(10.4,y+s*far,g+e),(x,y+s*.1,z),60)
R={}   # walks along both walls of the lane: outermost cells the player can reach, every 0.4 m
if os.path.exists(H+'/../data/safety_net.txt'):
    for l in open(H+'/../data/safety_net.txt',encoding='utf8'):
        a=l.rstrip().split('\t')
        if a[0] in('reach0_1','reach0_2'):
            for i,z in enumerate(a[3:]): R.setdefault(a[0][-1],{})[(int(a[2])+i,int(a[1]))]=int(z)/100
    for p,cells in R.items():
        Q=[]   # into the wedge beside S5B_C02: middle of the reachable cells in every column, from the lane to the last one
        for x in range(90,50,-2):
            ys=[y for y in range(372,393) if (x,y) in cells and abs(cells[(x,y)]-4.6)<.15]
            if not ys: break
            y=ys[len(ys)//2] if x<82 else 387; y=y if (x,y) in cells else ys[len(ys)//2]; Q.append((x*.1,y*.1,cells[(x,y)]))
        w('wedgewalk',p,Q[:-1])   # the flood fill uses a radius 1.5 cm smaller than the real one, so the very last column is not a fair target
        for side,pick in(('west',min),('east',max)):
            Q=[]   # 0.1 m inside the outermost cell of the next 0.5 m on both sides, so that the straight pieces between the points do not cut a house corner; side steps (more than 0.12 m above the middle of the lane) are left out
            for y in range(386,456,4):
                lim=[]
                for v in range(y-5,y+6):
                    mid=cells.get((104,v)); xs=[x for x in range(92,118) if (x,v) in cells and mid is not None and abs(cells[(x,v)]-mid)<.12]
                    run=[104]
                    while run[-1]+(1 if side=='east' else -1) in xs: run.append(run[-1]+(1 if side=='east' else -1))
                    lim.append(run[-1])
                x=(max(lim)+1 if side=='west' else min(lim)-1); Q.append((x*.1,y*.1,cells[(x,y)]))
            w('lanewalk',side+'_'+p,Q)
N=H+'/../data/safety_net.txt'   # written by net.py from a dump of the built scene; absent on the very first build
if os.path.exists(N): o+=open(N,encoding='utf8').read().strip().split('\n')
open(sys.argv[-1],'w',encoding='utf8',newline='\n').write('\n'.join(o)+'\n')
