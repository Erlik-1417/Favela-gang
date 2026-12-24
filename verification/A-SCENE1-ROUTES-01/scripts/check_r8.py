# Repeats the walking checks of plan_r8b.py, but with the street mesh, moves, poles, call lines, and reach points read back from the A-SCENE1-MOCKUP-07 layout data.
# Usage: blender -b --factory-startup --python-exit-code 1 --python check_r8.py -- x check_child_age3   (also check_child_later, check_adult_age3, check_adult_later)
import sys,os,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); src=open(H+'/plan_r8b.py',encoding='utf8').read(); __file__=H+'/plan_r8b.py'; cut_=src.index("if MODE.startswith('check'):"); exec(src[:cut_])
T6=H+'/../../A-SCENE1-MOCKUP-07/data/'; J=json.load(open(T6+'mockup_layout.json',encoding='utf8')); L=J
MOVE={r['id']:-r['move_y_m'] for r in J['houses_across']['moved']}; _dz.update({r['id']:r['lift_z_m'] for r in J['houses_across']['moved']}); POLES=(J['poles_south']['x'],[-v for v in J['poles_south']['move_y_m']])
CALL={k:dict(first=v['first_line'],turn=v['turn_line'],back=v['walk_back_m']) for k,v in J['father_call'].items()}; REACH_OFF=REACH_NEW=[]
S_={}; V=[]; g=None
for l in open(T6+J['street_surface']['mesh'].split('/')[-1]):
    a=l.split()
    if a[0]=='g': g=a[1]; S_[g]=[]
    elif a[0]=='v': V.append(tuple(map(float,a[1:])))
    elif a[0]=='f': S_[g].append([V[int(i)-1] for i in a[1:]])
S_={k:np.array(v,'f4') for k,v in S_.items()}; assert {k:len(v) for k,v in S_.items()}==J['street_surface']['groups']
def street(): return S_
exec(src[cut_:])
