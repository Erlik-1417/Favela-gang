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
g=L['passage_gate']; w('gate','-',g['center'],g['line_azimuth_deg'],g['width_m'],g['height_m'])
for s in L['stairs']: w('stair',s['id'],s['start'],s['end'],s['risers'],s['width_m'])
for b in L['new_buildings']: w('building',b['id'],b['base_z'],b['height_m'],b['polygon_xy'])
for i,x in enumerate(L['new_walls']): w('wall',str(i+1),x['line'],x['height_m'],x['thickness_m'])
w('lot','-',L['lot']['corners']); w('apron','-',L['apron']['rect'])
for k,v in L['market_openings'].items(): w('opening',k,v)
p=L['parapet_to_remove']; w('parapet',p['object'],p['x'],p['y'],p['z_above'])
r=L['rail_to_open']; w('rail',r['object'],r['near'],r['clear_width_m'])
for v in L['hidden_objects'].values():
    for n in v: w('hide',n)
for n in L['hidden_roots']: w('hideroot',n)
for i,c in enumerate(L['closures']): w('closure',str(i+1),c['center'],c['line_azimuth_deg'],c['width_m'])
for i,c in enumerate(L['discovery_spots']): w('spot',str(i+1),c)
for m in L['view_moments']: w('moment',str(m['n']),m['position'],m['look_azimuth_deg'])
for i,s in enumerate(L['width_stations']): w('station',str(i+1),s['point'],s['travel_azimuth_deg'],s['wall_to_wall_m'])
open(sys.argv[-1],'w',newline='\n').write('\n'.join(o)+'\n')
