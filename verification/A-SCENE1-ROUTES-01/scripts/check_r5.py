# Checks the revision 5 layout data against the geometry dump of A-SCENE1-MOCKUP-03 (outside the repository, read-only).
# Usage: blender -b --factory-startup --python-exit-code 1 --python check_r5.py
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); sys.argv=['x','--','o','none']; exec(open(HERE+'/plan_r5.py',encoding='utf8').read().split("fences=[")[0])
L=json.load(open(HERE+'/../../A-SCENE1-MOCKUP-04/data/mockup_layout.json',encoding='utf8')); P=lambda q:[tuple(p) for p in q]
def walls(line,n,z=(0,9),w=.1): q=P(line); return [(box(bar(a,b,w),*z),n) for a,b in zip(q,q[1:])]
drop=('S1_C4','S1_Joint_C4','S1_Closure'); base=[(box(P(b['polygon_xy']),b['base_z']-2,b['base_z']+b['height_m']),b['id']) for b in L['new_buildings'] if b['changed_in_revision_5'] and b['id']!='S1_mkt']
for c in L['closures']: base+=walls(c['ends_xy'],'closure_'+c['id'])
for w in L['lane_side_walls']: base+=walls(w['ends_xy'],'lane_wall')
g=L['upper_ground']; base+=[(box(P(g['polygon_xy']),3,g['z_south']),'upper_ground')]
base+=[(box([(22.0,14.5),(37.0,14.5),(37.0,15.65),(22.0,15.65)],1.4,2.43),'ground under the old curb')]
cb=L['terrace_curb']; curb=lambda k:[(box([(a,14.8),(b,14.8),(b,15.0),(a,15.0)],1.4,cb['top_z']),'curb') for a,b in cb[k]]
rw=L['roadworks']; F0=walls(rw['fence_home'],'fence',(0,6))+walls(rw['fence_lot'],'fence',(0,6)); fc=L['father_call']; turn={k:walls(fc[k]['turn_line'],'father') for k in('cadde','ust','dogu')}
s=L['spawn']['position']; now=base+curb('segments_age_3')+F0
W,WN=tree(base,drop)
print('1. closure ends, gap to a wall 1.0 m above ground')
for c in L['closures']+[dict(id='lane',ends_xy=w['ends_xy']) for w in L['lane_side_walls']]+[dict(id='fence_lot',ends_xy=rw['fence_lot'])]:
    a,b=c['ends_xy']; Q,QN=tree([x for x in base if x[1] not in('closure_'+c['id'],'lane_wall')],drop); m=((a[0]+b[0])/2,(a[1]+b[1])/2); l=math.dist(a,b); z=Q.ray_cast((*m,3.9 if m[1]<34 else 4.6 if m[1]<46 else 7),(0,0,-1),9)[0][2]+1; r=[]
    for p in(a,b): q=Q.ray_cast((*m,z),((p[0]-m[0])*2/l,(p[1]-m[1])*2/l,0),20); r.append('%.2f %s'%(q[3]-l/2,QN[q[2]]) if q[2] is not None else 'none')
    print('  ',c['id'],r)
f3,_,e=flood(tree(now+sum(turn.values(),[]),drop)[0],s,.17,.2); print('2. age 3: reachable %.0f m2, cells at the map edge %d'%(len(f3)*.01,e))
for p in L['reach_points']: 
    if not any((round(p[0]/.1)+i,round(p[1]/.1)+j) in f3 for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2)): print('   NOT REACHED',p)
x=fc['later_state_extra']; later=base+curb('segments_later')+turn['ust']+turn['dogu']+walls(x['cadde_turn_line'],'father')
st=rw['steps']; n=st['risers']; later+=[(box([(30,26.2+2.9/n*i),(32,26.2+2.9/n*i),(32,29.1),(30,29.1)],1,2.42+.78/n*(i+1)),'steps') for i in range(n)]
for lab,r,sp,hs in(('child',.17,.2,(.45,.77)),('adult',.3,.3,(.7,1.1,1.5))):
    F=tree(later,drop)[0]; q,pr,e=flood(F,s,r,sp,hs=hs); m,l,_=length(q,pr,(33.2,31.0)); print('3. later state, %s: door to lot %.1f m (ends %.1f m from the goal), cells at the map edge %d'%(lab,l,m,e))
sight=[(t if not n.startswith(('closure_','lane_wall')) else np.where(t>[99,99,8.9],np.array([0,0,5.4 if n!='closure_j' else 7.8],'f4'),t).astype('f4'),n) for t,n in base]   # closures at their real top height
H,HN=tree(sight+curb('segments_age_3'),drop,col=False)
for v in L['hill_view_checks']:
    m=[q for q in L['view_moments'] if q['n']==v['moment']][0]['position']; bad=[]
    for a in range(v['azimuth_from'],v['azimuth_to']+1):
        q=H.ray_cast((m[0],m[1],m[2]+1),Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),math.tan(math.radians(14.5)))).normalized(),60)
        if q[2] is not None and not HN[q[2]].startswith('BKD'): bad.append((a,HN[q[2]]))
    print('4. hillside, moment',v['moment'],'blocked:',bad or 'none')
for nm,pts,az in(('upper street',[(24.3,52.5,4.2),(24.4,55.8,4.5),(22.8,55.8,4.5),(26.2,55.8,4.5)],range(30,151,3)),('east of the lot',[(47.5,40.5,3.35),(51.3,40.5,3.27),(51.3,37,3.2)],range(-60,61,4))):
    s_=collections.Counter()
    for p in pts:
        for a in az:
            for el in np.arange(-25,0,1.):
                h=H.ray_cast((p[0],p[1],p[2]+1),Vector((math.cos(math.radians(a))*math.cos(math.radians(el)),math.sin(math.radians(a))*math.cos(math.radians(el)),math.sin(math.radians(el)))),500); k='void' if h[2] is None else HN[h[2]] if HN[h[2]].startswith('BKD') else 'solid'; s_[k]+=1
                if k!='solid' and s_[k]<4: s_[(k,p[:2],a,float(el),)]=1
    print('5. below the horizon,',nm,dict(s_))
B=tree(col=True)[0]
for b in L['new_buildings']:
    if b.get('backdrop_only'):
        q=b['polygon_xy']; hit=collections.Counter()
        for X in np.arange(q[0][0]+.1,q[1][0],.2):
            for Y in np.arange(q[0][1]+.1,q[2][1],.2):
                h=H.ray_cast((X,Y,40),(0,0,-1),60)
                if h[2] is not None and HN[h[2]]!=b['id']: hit[HN[h[2]]]+=1
        print('6. backdrop house',b['id'],'covered by something taller:',dict(hit) or 'no')
W,WN=tree([x for x in base if not x[1].startswith('closure_')],drop+('S1_GateLeaf',))
for w in L['width_stations']:
    x_,y_,z_=w['point']; a=math.radians(w['travel_azimuth_deg']+90); d=sum(W.ray_cast((x_,y_,z_+1.1),(k*math.cos(a),k*math.sin(a),0),20)[3] or 99 for k in(1,-1)); print('7. width plan %.2f now %.2f'%(w['wall_to_wall_m'],d))
