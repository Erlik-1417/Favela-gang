"""mockup_layout.json -> flat text 'key<TAB>id<TAB>numbers' for the Unity builder and runtime (no JSON package in the project)."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(H+'/../data/mockup_layout.json')); o=[]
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
    else: w('closure',c['id'],a,b,c['height_m'],{'a':0,'b':1,'c':2,'e':3,'f':2,'g':2,'h':2,'i':0,'j':3,'k':4,'l':2}[c['id']])   # 0 sheet metal, 1 low brick + bars, 2 bars, 3 brick, 4 two sheet leaves + post
for s in L['stairs']: w('stair',s['id'],s['start'],s['end'],s['risers'],s['width_m'])
for b in L['new_buildings']: w('building',b['id'],b['base_z'],b['height_m'],b['polygon_xy']); w('storeys',b['id'],b['storeys'])
for x in L['upper_floor_projections']: w('projection',x['on'],x['rect_xy'],x['underside_above_lane_m'])
w('open','-',L['open_ground']['polygon_xy']); t=L['terrace_curb']; w('curb','-',t['extend_from'],t['extend_to'],t['top_z'])
for i,p in enumerate(L['reach_points']): w('reachpoint',str(i+1),p)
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
N=H+'/../data/safety_net.txt'   # written by net.py from a dump of the built scene; absent on the very first build
if os.path.exists(N): o+=open(N).read().strip().split('\n')
open(sys.argv[-1],'w',newline='\n').write('\n'.join(o)+'\n')
