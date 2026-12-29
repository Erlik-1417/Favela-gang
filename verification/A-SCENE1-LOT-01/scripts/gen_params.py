"""mockup_layout.json -> flat text 'key<TAB>id<TAB>numbers' for the Unity builder and runtime (no JSON package in the project)."""
import json,os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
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
C=json.load(open(H+'/../../A-SCENE1-CORNER-01/data/corner_layout.json',encoding='utf8')); W=json.load(open(H+'/../../A-SCENE1-LANE-01/data/lane_low_layout.json',encoding='utf8'))   # the six approved views of the test corner, the five new ones (low_*), and close views of the joint and the steps
for v in C['views']: w('cornerview',v['name'],v['position'],v['look_at'],v['vertical_fov_deg'])
for v in W['views']: w('cornerview','low_'+v['name'],v['position'],v['look_at'],v['vertical_fov_deg'])
for n,p,q in(('joint_south_adult',(15.1,30.9,2.25+1.65),(14.75,33.0,2.45)),('joint_south_child',(15.0,31.2,2.25+.90),(14.7,32.9,2.42)),('joint_east_adult',(16.15,31.9,2.35+1.65),(15.65,33.6,2.5)),('joint_east_child',(16.4,34.3,2.6+.90),(15.4,32.9,2.42)),
 ('steps_1_child',(17.3,17.9,1.34+.90),(20.4,17.0,1.75)),('close_cracks_NEW_W1',(16.0,22.2,3.3),(16.9,22.3,3.2)),('close_edge_S1_D1',(15.6,17.6,3.5),(14.5,17.5,3.75))): w('cornerview',n,p,q,60)
T=json.load(open(H+'/../../A-SCENE1-LANE-02/data/lane_stairs.json',encoding='utf8'))   # A-SCENE1-LANE-02: the four views of the approved pictures
for v in T['views']: w('cornerview',v['name'],v['position'],v['look_at'],v['vertical_fov_deg'])
for n,p,q in(('close',(18.35,17.55,2.12),(19.75,17.35,1.72)),('corner',(21.9,14.35,3.35),(21.0,15.75,2.32))): w('cornerview',n,p,q,50)   # A-SCENE1-LANE-03
U=json.load(open(H+'/../../A-SCENE1-LANE-04/data/lane_up_layout.json',encoding='utf8'))   # A-SCENE1-LANE-04: the nine approved views (up_*), the joint with the corner, and the three new surfaces from the height of the child (0.90 m)
for v in U['views']: w('cornerview','up_'+v['name'],v['position'],v['look_at'],v['vertical_fov_deg'])
for n,p,q,fv in(('up_joint',(10.35,46.2,5.42+1.65),(10.9,48.35,5.45),60),('up_joint_child',(11.0,46.9,5.45+.90),(10.7,48.4,5.5),60),('up_near_tiles',(9.95,49.35,5.58+.90),(9.55,50.4,6.55),55),('up_near_blue',(14.45,49.35,5.56+.90),(14.35,50.4,6.6),55),('up_near_reach',(17.75,49.35,4.93+.90),(17.75,47.9,6.9),62),
 ('up_near_notch',(15.2,48.9,5.55+.90),(16.2,47.75,5.5),60),('up_near_stair',(20.9,49.0,4.0+.90),(18.6,49.4,4.6),60),('up_near_render',(18.9,49.2,4.6+.90),(18.3,50.9,5.9),60)): w('cornerview',n,p,q,fv)
X=json.load(open(H+'/../../A-SCENE1-LANE-05/data/lane_fix.json',encoding='utf8'))   # A-SCENE1-LANE-05: the seven views of the brief (fix_*), two of them also with the passage gate open, the six other raised doors from the height of the child, the notch and the landing line
for v in X['views']:
    w('cornerview','fix_'+v['name'],v['position'],v['look_at'],v['vertical_fov_deg'])
    if v['name'] in('iron','iron_back'): w('cornerview','fix_'+v['name']+'_open',v['position'],v['look_at'],v['vertical_fov_deg'])
DOORS={}
for q in C['houses']+W['houses']+U['houses']:
    h_=X['doors'].get(q['id'])
    for k in q['walls']:
        for i in k['openings']:
            if h_ and abs(i['z0']+h_['raise_m']-h_['z0'])<1e-6: DOORS.setdefault(q['id'],(k['wall_from'],k['wall_to'],i['s0'],i['s1']))
Y=json.load(open(H+'/../data/lot_layout.json',encoding='utf8'))   # A-SCENE1-LOT-01: the 13 views of the brief (lot_*), and close views; w(name, position, look at, field of view)
for v in Y['views']: w('cornerview','lot_'+v['name'],v['position'],v['look_at'],v['vertical_fov_deg'])
LOTCLOSE=(('edge_D04_west',(23.6,43.6,4.95),(25.0,45.3,5.6),62),('edge_D04_south',(29.2,37.3,4.75),(27.5,39.2,5.4),62),('beam_D04',(29.9,37.6,4.2),(28.7,39.6,9.6),16),('beam_close',(29.75,37.9,9.35),(28.75,39.6,9.65),38),('step_E1',(13.95,31.35,3.35),(12.85,30.75,2.35),62),
 ('joint_from_lane',(29.7,38.2,4.30),(32.4,37.9,3.2),62),('joint_from_lot',(33.2,37.7,4.15),(30.4,38.1,3.2),62),('joint_low',(31.0,37.4,4.0),(31.6,38.6,3.2),62),('letters',(32.1,30.9,4.12),(30.85,30.9,5.05),66),('letters_low',(32.0,31.2,4.12),(30.85,31.3,4.75),62),('fruit',(26.35,37.95,4.12),(26.37,36.9,3.65),62),
 ('goods',(31.95,35.35,4.12),(30.7,35.35,4.6),62),('crates',(31.9,31.0,4.12),(30.9,31.0,3.6),66),('bricks',(35.3,30.6,4.1),(34.35,29.75,3.3),60),('ball',(37.8,31.7,4.1),(37.0,31.2,3.31),60),('inside',(28.35,32.55,4.62),(29.75,36.9,4.1),70),('inside_shelves',(29.6,36.2,4.35),(23.5,32.5,4.1),70),('gate',(41.0,30.2,4.3),(41.2,28.3,4.2),62),
 ('bank',(48.6,40.9,4.4),(51.0,43.6,4.1),66),('alley',(42.4,41.6,4.6),(42.4,46.0,5.0),66),('far_east',(48.6,40.2,4.6),(54.6,39.4,4.2),62),('works',(32.3,31.6,4.4),(31.0,28.6,3.0),66),('ground_near',(35.2,34.9,4.1),(36.4,33.5,3.2),62))
for n,p,q,fv in LOTCLOSE: w('cornerview','lot_'+n,p,q,fv)
SIDE={'S1_E2':(.95,-.75),'S1_C4':(.95,.75),'S1_E1':(1.3,.6),'S1_A2':(1.3,.6),'S1_C1':(1.3,.6),'S1_C3':(1.3,.6)}   # metres in front of the door and along the wall
for h,(out,along) in SIDE.items():
    a,b,s0,s1=DOORS[h]; l=math.dist(a,b); d=((b[0]-a[0])/l,(b[1]-a[1])/l); n=(d[1],-d[0]); m=(s0+s1)/2; z=X['doors'][h]['z0']; at=lambda s,o: (a[0]+d[0]*s+n[0]*o,a[1]+d[1]*s+n[1]*o); w('cornerview','fix_door_'+h,at(m+along,out),z-.08+.90,at(m,0),z+.30,72)
for n,p,q in(('notch',(15.2,48.9,5.55+.90),(16.2,47.75,5.45)),('notch_below',(17.5,48.75,5.02+.90),(16.2,47.75,5.35)),('landing',(14.75,50.0,5.55+.90),(16.1,48.95,5.5)),('landing_adult',(14.3,48.75,5.55+1.62),(16.1,49.4,5.5))): w('cornerview','fix_'+n,p,q,60)
N=H+'/../data/safety_net.txt'   # for the very first build the file of the last delivery; net.py then writes the one of this scene
R={}   # walks along both walls of the lane: outermost cells the player can reach, every 0.4 m
if os.path.exists(N):
    for l in open(N,encoding='utf8'):
        a=l.rstrip().split('\t')
        if a[0] in('reach0_1','reach0_2'):
            for i,z in enumerate(a[3:]): R.setdefault(a[0][-1],{})[(int(a[2])+i,int(a[1]))]=int(z)/100
    def walk(cells,mid,lines,sign,across):
        """Every 0.4 m along lines the outermost cell on the side sign, 0.1 m inside, seen from the middle; doorsteps (more than 0.12 m above the middle) are left out."""
        Q=[]
        for y in lines:
            lim=[]
            for v in range(y-4,y+5):
                k=lambda c: (v,c) if across else (c,v); m=mid(v)
                while k(m) not in cells and m!=mid(v)-12: m-=1
                if k(m) not in cells: continue
                z=cells[k(m)]; c=m
                while k(c+sign) in cells and abs(cells[k(c+sign)]-z)<.12: c+=sign
                lim.append(c)
            c=(min(lim) if sign>0 else max(lim))-sign; q=(y,c) if across else (c,y); Q.append((q[0]*.1,q[1]*.1,cells[q]))
        return Q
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
        # A-SCENE1-LANE-02: both stairs along the left wall, in the middle and along the right wall; 6 cm of air between body and wall
        r={'1':.18,'2':.30}[p]+.06; near=lambda x,y: min((abs(a*.1-x)+abs(b*.1-y),z) for (a,b),z in cells.items() if abs(a*.1-x)<.4 and abs(b*.1-y)<.4)[1]
        for side,y in(('left',16.4+r),('middle',17.7),('right',18.98-r)): w('stairwalk','stair1_%s_%s'%(side,p),[(x,y,near(x,y)) for x in [18.4+.4*i for i in range(9)]])
        # A-SCENE1-LANE-03: up and down the first stair along its south edge, and over the filled place from four sides
        w('stairwalk','stair1_southedge_'+p,[(x,y,near(x,y)) for x,y in [(18.4,16.4+r),(19.2,16.4+r),(19.8,16.4+r),(20.2+r+.04,16.4+r*.7),(20.2+r+.06,16.15),(20.2+r+.12,15.95),(20.9,15.95),(21.3,15.95),(21.8,15.95)]])
        for i,L4 in(('fill_westeast',[(20.2+r+.04,15.45),(20.8,15.45),(21.15,15.45),(21.5,15.45),(21.9,15.45)]),('fill_southnorth',[(21.2,14.7),(21.2,15.1),(21.2,15.45),(21.2,15.8),(21.2,16.2)]),('fill_southnorth_west',[(20.95,14.7),(20.95,15.1),(20.95,15.45),(20.95,15.8),(20.95,16.2)])): w('stairwalk',i+'_'+p,[(x,y,near(x,y)) for x,y in L4])
        A,B2=(14.8,33.3),(12.3,36.0); q=math.dist(A,B2); d=((B2[0]-A[0])/q,(B2[1]-A[1])/q); at=lambda t,s:(A[0]+d[0]*t+d[1]*s,A[1]+d[1]*t-d[0]*s)
        for side,s in(('left',-1.68+r),('middle',-.2),('right',1.25-r)): w('stairwalk','stair2_%s_%s'%(side,p),[(*at(t,s),near(*at(t,s))) for t in [-.8+.4*i for i in range(13)]])
        # A-SCENE1-LANE-04: the third stair, the place of the old wall piece, and both walls of the upper lane
        q=math.dist((20.,49.),(16.2,49.5)); d=(-3.8/q,.5/q); at=lambda t,p_: (20+d[0]*t+d[1]*p_,49+d[1]*t-d[0]*p_)
        south=lambda x: 47.9 if x<18.9 else 47.9-(x-18.9)/7; cell=lambda x,y: min((abs(a*.1-x)+abs(b*.1-y),a*.1,b*.1,z) for (a,b),z in cells.items() if abs(a*.1-x)<.5 and abs(b*.1-y)<.5)[1:]
        for side in('left','middle','right'):
            Q=[]
            for t in [-.8+.4*i for i in range(14)]:
                x,y=at(t,0); x-=.0; y={'left':south(x)+r,'middle':49.35,'right':(50.9 if x>16.2+r else 50.4)-r}[side]; Q.append(cell(x,y))
            w('stairwalk','stair3_%s_%s'%(side,p),Q)
        w('stairwalk','oldwall_'+p,[cell(*q) for q in((15.0,48.9),(15.6,48.2),(16.05,47.72),(16.0,48.1),(15.7,48.6),(16.05,47.75),(16.25,48.3),(16.7,48.6))])
        mx=lambda v: 243 if v<455 else 238 if v<475 else 230 if v<515 else 242
        w('upwalk','north_'+p,walk(cells,lambda v:491,range(94,157,4),1,True)); w('upwalk','south_'+p,walk(cells,lambda v:491,range(94,157,4),-1,True))
        w('upwalk','west_'+p,walk(cells,mx,range(396,466,4),-1,False)); w('upwalk','east_'+p,walk(cells,mx,range(396,506,4),1,False)); w('upwalk','market_'+p,walk(cells,lambda v:381,range(186,308,4),-1,True))
        # A-SCENE1-LANE-05: over the step of S1_C2 from three sides, over the notch, through the open passage gate left, middle, right, and along both gates
        y=50.4-r+.03; at=lambda *q: [(a,b,near(a,b)) for a,b in q]
        w('stairwalk','step_west_south_'+p,at((8.62+r,y),(9.2,y),(9.9,y),(9.9,49.7),(9.9,49.2))); w('stairwalk','step_east_south_'+p,at((11.1,y),(10.6,y),(9.9,y),(9.7,49.7),(9.7,49.2))); w('stairwalk','step_along_'+p,at((8.62+r,y),(9.9,y),(11.1,y)))
        w('stairwalk','notch_'+p,[cell(*q) for q in(((15.4,48.7),(15.9,48.0),(16.2,47.75),(16.5,48.1),(16.9,48.2),(16.4,47.95),(16.1,47.7),(15.8,48.2)) if p=='1' else ((15.4,48.7),(15.9,48.2),(16.1,48.1),(16.5,48.3),(16.9,48.3),(16.2,48.2),(16.0,48.1),(15.8,48.3)))])      # the adult (radius 0.30 m) does not fit deeper between the two houses: 0.27 m to the wall at (16.1, 47.8)
        w('wedgewalk','notch'+p,[cell(*q) for q in(((15.4,48.7),(15.9,48.1),(16.2,47.8)) if p=='1' else ((15.4,48.7),(15.9,48.3),(16.1,48.1)))])      # and pushed further in for a second, then out again
        hx,hy,ex,ey=17.005,36.1145,18.0015,34.9985; l=math.dist((hx,hy),(ex,ey)); a=((ex-hx)/l,(ey-hy)/l); n=(a[1],-a[0]); G1=lambda s,o:(hx+a[0]*s+n[0]*o,hy+a[1]*s+n[1]*o)
        for side,s in(('left',r+.10),('middle',l/2),('right',l-r-.10)): w('gatewalk','passage_%s_%s'%(side,p),[(x,y,near(x,y)) for x,y in [cell(*G1(l/2,1.7))[:2]]+[G1(s,o) for o in(.75,.35,0,-.35,-.75)]+[cell(*G1(l/2,-1.7))[:2]]])
        for side,u_ in(('south',1),('north',-1)): w('shutwalk','passage_%s_%s'%(side,p),[cell(*G1(l/2,1.7*u_))]+[cell(*G1(s,(r+.06)*u_)) for s in(r+.06,l/2,l-r-.06)])
        gx,gy,fx,fy=9.9,34.2,8.939,34.831; l=math.dist((gx,gy),(fx,fy)); a=((fx-gx)/l,(fy-gy)/l); n=(a[1],-a[0]); G2=lambda s,o:(gx+a[0]*s+n[0]*o,gy+a[1]*s+n[1]*o)
        w('shutwalk','yard_'+p,[cell(*G2(l/2,1.6))]+[cell(*G2(s,r+.09)) for s in(r+.08,l/2,l-r-.08)])
        # A-SCENE1-LANE-01, the lower lane
        up=lambda v: 155 if v<316 else 155+round((v-316)*.45)
        # west: along S1_A1, past gate a, S1_D1, wall b, S1_A2 to S1_E1. east: along NEW_W1 (south and lane side), NEW_W2, S1_C4 to gate d
        w('lowwalk','west_'+p,walk(cells,lambda v:177,range(188,162,-4),-1,True)+walk(cells,up,range(180,320,4),-1,False))
        w('lowwalk','east_'+p,walk(cells,lambda v:177,range(188,162,-4),1,True)+walk(cells,up,range(196,340,4),1,False))
        import lot_walks
        for i,Q in lot_walks.make(cells,json.load(open(H+'/../data/lot_layout.json',encoding='utf8'))): w('lotwalk',i+'_'+p,Q)      # A-SCENE1-LOT-01
# the net is written by net.py from a dump of the built scene
if os.path.exists(N): o+=open(N,encoding='utf8').read().strip().split('\n')
open(sys.argv[-1],'w',encoding='utf8',newline='\n').write('\n'.join(o)+'\n')
