# Checks the revision 6 layout data: rebuilds the plan from A-SCENE1-MOCKUP-05/data/mockup_layout.json in the geometry dump of A-SCENE1-MOCKUP-04 and runs the checks of plan_r6d.py on it.
# Usage: blender -b --factory-startup --python-exit-code 1 --python check_r6.py -- <any folder> <part> ; parts: check_child_age3 check_child_later check_adult_age3 check_adult_later street views
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); s=open(H+'/plan_r6d.py',encoding='utf8').read().replace('A-SCENE1-MOCKUP-04/data','A-SCENE1-MOCKUP-05/data'); i=s.index('# ---- geometry'); t=lambda l:[tuple(p) for p in l]
__file__=H+'/plan_r6d.py'; exec(s[:i]); J=L; E_=J['terrace']; R_=J['roadworks']; S_=E_['stair']
back=dict(zip(('solid','vertical','iron','cobogo','corrugated'),('brick','bars','pipe','cobogo','sheet')))
PIECES=[(tuple(p['start']),tuple(p['end']),'json',back[p['on_top'].split()[0]],p['on_top_height_m']) for p in E_['edge_pieces']]; WALL_END=[(*w['x'],w['top_z']) for w in E_['east_bank_wall']]; PILLARS=[(*p['center'],p['height_above_terrace_m']) for p in E_['pillars']]
TANK=tuple(E_['water_tank']['center']); BRICKS=[(*b['rect'],b['height_m']) for b in E_['stacked_bricks']]; LINE=t(E_['washing_line']['posts']); STAIR=dict(x=tuple(S_['x']),y=tuple(S_['y']),risers=S_['risers']); TERR=E_['height_z']
FENCE_HOME2=t(R_['fence_home'][1:]); TAPE=t(R_['tape_lot']['ends_xy']); SIGN=dict(at=tuple(R_['sign_lot']['center']),diagonal=R_['sign_lot']['diagonal_m'],base=R_['sign_lot']['lowest_corner_above_ground_m']); h_=R_['spoil_heaps'][1]; HEAPS=[(*h_['center'],*h_['radius'],h_['height_m'])]; YARD=t(J['yard_wall']['ends_xy'])
TRENCH0=[tuple(p) for p in R_['trench'][0][:2]]+[(31.84,14.8),(30.84,14.8)]; CADDE=dict(first=t(J['father_call']['cadde']['first_line']),turn=t(J['father_call']['cadde']['turn_line']))
g=s[i:].replace("(x0,ry[i]+SKEW[i]),(x1,ry[i]-SKEW[i])","(x0,S_['steps'][i]['front_edge_y_west']),(x1,S_['steps'][i]['front_edge_y_east'])").replace("rz=[lo+rise*(i+1)+STEP_H[i+1] for i in range(n-1)]","rz=[q['top_z'] for q in S_['steps']]")
assert "S_['steps'][i]" in g and "rz=[q['top_z']" in g
exec(g)
if MODE.startswith('check'):
    if LATER: print('  later points missed',[p for p in J['reach_points_later'] if z(p)>.2])
    # walking back: from every reached spot at a turn line, straight away from the line, for the distance in the data
    for k_ in('cadde','ust','dogu'):
        F=J['father_call'][k_]; w=F['walk_back_m']; ln=t(F['turn_line']); tot=bad=0; worst=9; where=[]
        for (a,b),gz in list(seen.items()):
            x,y=a*S,b*S
            for p,q in zip(ln,ln[1:]):
                d=math.dist(p,q); u=((q[0]-p[0])/d,(q[1]-p[1])/d); f=(x-p[0])*u[0]+(y-p[1])*u[1]; o=(x-p[0])*u[1]-(y-p[1])*u[0]
                if not(.2<f<d-.2) or abs(o)>.07: continue
                mid=t(F['first_line']); mx=((mid[0][0]+mid[-1][0])/2,(mid[0][1]+mid[-1][1])/2); sg=1 if (mx[0]-p[0])*u[1]-(mx[1]-p[1])*u[0]>0 else -1; tot+=1; free=0
                for m in range(1,int(round(w/S))+1):
                    c_=(round((x+u[1]*sg*m*S)/S),round((y-u[0]*sg*m*S)/S))
                    if c_ not in seen: break
                    free=m*S
                short=free<w-.051; bad+=short; worst=min(worst,free); where+=[(round(x,1),round(y,1),round(free,1))]*short
        print('  walk back %s: %d spots at the turn line, needed %.1f m, shortest free %.2f m, too short at %d'%(k_,tot,w,worst,bad),sorted(set(where)))
