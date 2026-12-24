# Writes the layout data of A-SCENE1-MOCKUP-08 from plan_r9.py, starting from the data of A-SCENE1-MOCKUP-07: mockup_layout.json, street_surface.obj and gates.obj (Blender metres, one group per surface).
# Usage: blender -b --factory-startup --python-exit-code 1 --python layout_r9.py -- <out_dir> layout
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); out=sys.argv[-2]; __file__=H+'/plan_r9.py'; exec(open(__file__,encoding='utf8').read())
J=json.load(open(H+'/../../A-SCENE1-MOCKUP-07/data/mockup_layout.json',encoding='utf8')); J['task']='A-SCENE1-MOCKUP-08'; J['source']='verification/A-SCENE1-ROUTES-01/scripts/layout_r9.py (option A, revision 9)'
def write(name,head,groups):
    l=[]; i=1
    for k,t in groups:
        l.append('g '+k)
        for q in t: l+=['v %.4f %.4f %.4f'%tuple(p) for p in q.tolist()]+['f %d %d %d'%(i,i+1,i+2)]; i+=3
    open(out+'/'+name,'w',newline='\n').write('# '+head+' Blender metres, Z up.\n'+'\n'.join(l)+'\n')
st={('ramp' if k=='patch1' else k):t for k,t in street().items() if len(t)}; g=[]
for k in sorted(st):
    t=st[k].astype('f8'); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(n,axis=1); t,n=t[a>1e-9],n[a>1e-9]/a[a>1e-9][:,None]
    flat=(abs(n[:,2])>.35) if not k.startswith('moto') else np.zeros(len(t),bool); up=t[flat].copy(); f=n[flat][:,2]<0; up[f]=up[f][:,::-1]; side=t[~flat]; g.append((k,np.concatenate([up,side,side[:,::-1]])))
write('street_surface.obj','A-SCENE1-MOCKUP-08 main street. Counter-clockwise seen from the visible side; steep faces are written twice, once per side.',g); J['street_surface']['groups']={k:len(t) for k,t in g}; J['street_surface']['note']='replaces the street of mockup 07 completely; same size, neighbouring pieces share their edge, a closed earth bed lies under both sidewalks'
def outward(t):   # boxes of 12 triangles, faces turned away from the centre of the box
    t=t.astype('f8').copy()
    for i in range(0,len(t),12):
        c=t[i:i+12].reshape(-1,3); c=(c.min(0)+c.max(0))/2
        for j in range(i,i+12):
            if np.dot(np.cross(t[j,1]-t[j,0],t[j,2]-t[j,0]),t[j].mean(0)-c)<0: t[j]=t[j,::-1].copy()
    return t
g=[(k+{'Bars':'_frame','Iron_Rust':'_door'}[c],outward(t)) for k,v in GATES.items() for c,t in gate(v).items()]; th=[]; bx(th,9.18,9.26,E3['door_y'][0]-.08,E3['door_y'][1]+.08,4.8,E3['door_z0']); g.append(('e3_threshold',outward(np.array(th))))
write('gates.obj','A-SCENE1-MOCKUP-08 gates a and g and the threshold of S1_E3. Closed boxes, counter-clockwise seen from outside.',g); print({k:len(t) for k,t in g})
for c in J['closures']:
    if c['id'] in GATES: v=GATES[c['id']]; c.update(kind='see-through iron bars with one locked iron door that never opens',see_through=True,mesh='data/gates.obj',groups=[c['id']+'_frame',c['id']+'_door'],door_x=list(v['leaf']),ground_z=v['ground'])
J['opening_moves']=[dict(object='S1_E3_Openings',wall='east wall, x 9.2',door={'from_y':[39.92,40.72],'to_y':list(E3['door_y']),'to_z':[E3['door_z0'],round(E3['door_z0']+1.98,2)]},window={'from_y':[42.10,43.00],'to_y':[39.87,40.77],'to_z':[5.79,6.69]},threshold='data/gates.obj, group e3_threshold')]
B,N=bvh(scene(True,False)); V=[v for v in J['view_moments_added'] if v['name'] in('main street beside the stair','home sidewalk close')]
for n,(x,y),(u,v) in(('gate at the start of the lane',(15.75,19.4),(15.1,15.0)),('gate of the climbing stair',(43.7,39.1),(42.4,43.8)),('house at the second spot',(11.2,37.2),(9.3,42.2))):
    z=B.ray_cast((x,y,6.2 if x<12 else 4.6 if x>40 else 3),(0,0,-1),6)[0][2]; V.append(dict(name=n,position=[x,y,round(z,2)],look_azimuth_deg=round(math.degrees(math.atan2(v-y,u-x)))%360))
J['view_moments_added']=V; json.dump(J,open(out+'/mockup_layout.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=1); print(V[2:]); print(J['street_surface']['groups'])
