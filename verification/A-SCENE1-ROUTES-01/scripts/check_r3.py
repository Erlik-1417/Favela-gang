# Mesh-based check of revision 3 against revision 2. Opens the R7 .blend read-only. Usage: blender -b --factory-startup --python check_r3.py
import os; D=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
D_FILE=D+'check.py'; __name__='x'; exec(open(D+'check.py').read().replace('__file__','D_FILE')); exec(open(D+'layout_r3.py').read())
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='C:/Users/erlik/Desktop/Favela-gang/blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend',load_ui=False)
HID={n for k in C['removed']+['PROP_Plaza_TreeBench'] for n in B0[k]['objects']}
dg=bpy.context.evaluated_depsgraph_get(); V0=[];F0=[];O0=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.name in HID or any(s in o.name for s in('Haze','Decal','TERRAIN','Cable','FX_','STAIR_','ALLEY')): continue
    me=o.evaluated_get(dg).to_mesh(); b=len(V0); V0+=[o.matrix_world@v.co for v in me.vertices]
    for p in me.polygons: F0.append([b+i for i in p.vertices]); O0.append(o.name)
def tree(o,cl=()):
    V=list(V0);F=list(F0);O=list(O0)
    def ext(q,z0,z1,n):
        b=len(V); m=len(q); V.extend(Vector((x,y,z)) for z in(z0,z1) for x,y in q)
        for i in range(m): F.append([b+i,b+(i+1)%m,b+m+(i+1)%m,b+m+i]); O.append(n)
        F.append(list(range(b+m,b+2*m))); O.append(n)
    for i,q,s,h,z in o['new']: ext(q,z-2,z+h,'S1_'+i)
    for i,w in enumerate(o['walls']): ext([w[0],w[1],(w[1][0]+.01,w[1][1])],0,6.5,'S1_wall')
    for k,a,b,h,s in cl: ext([a,b,(b[0]+.01,b[1]+.01)],0,gz(*a,None)+h,'close_'+k)
    return BVHTree.FromPolygons(V,F),O
def ray(T,O,o,d,m=30,skip=('PROP','UTIL','SIGN','WALL_District')):
    d=Vector(d).normalized(); t=0; o=Vector(o)
    while t<m:
        l,_,i,_=T.ray_cast(o+d*t,d,m-t)
        if l is None: return None
        t=(l-o).length+.004
        if not O[i].startswith(skip): return (l-o).length,O[i]
def prof(T,O,rt):
    out=[];s=0
    for a,b in zip(rt,rt[1:]):
        L=math.dist(a[:2],b[:2]); n=max(1,round(L/.5)); u=((b[0]-a[0])/L,(b[1]-a[1])/L)
        for k in range(n):
            t=(k+.5)/n; p=[a[j]+(b[j]-a[j])*t for j in range(3)]; p[2]+=1.1; l=ray(T,O,p,(-u[1],u[0],0)); r=ray(T,O,p,(u[1],-u[0],0))
            out.append((s+L*t,(l[0] if l else 30)+(r[0] if r else 30),L/n,l,r,p))
        s+=L
    return out
def top(T,O,e,az):
    c,s=math.cos(math.radians(az)),math.sin(math.radians(az))
    for el in np.arange(60,-8,-.5):
        h=ray(T,O,e,(c,s,math.tan(math.radians(el))),80)
        if h: return el,h[1],h[0]
    return -8,None,0
if __name__=='x':
  for nm,o,cl in(('r2',C,()),('r3',D3,CLOSE3)):
    T,O=tree(o,cl); rt=o['route']; W=prof(T,O,rt); tot=sum(q[2] for q in W); print('=====',nm,'length %.1f (district rails ignored: they are opened where they cross)'%tot,'new houses',len(o['new'])-1)
    lane=[q for q in W if q[0]>4.2]
    lt=sum(q[2] for q in lane)
    for lo,hi in((0,1.5),(1.5,2.5),(2.5,3.5),(3.5,5),(5,99)): print('  lanes after the home terrace: width %.1f-%.1f m: %.0f%%'%(lo,hi,100*sum(q[2] for q in lane if lo<=q[1]<hi)/lt))
    print('  narrowest',[(round(q[0],1),round(q[1],2)) for q in sorted(lane,key=lambda q:q[1])[:3]],'closest wall to line %.2f'%min(min(q[3][0] if q[3] else 9,q[4][0] if q[4] else 9) for q in lane))
    if nm=='r3':
        for q in W[::3]: print('   s%.0f (%.1f,%.1f) w%.1f L%s R%s'%(q[0],q[5][0],q[5][1],q[1],q[3] and (round(q[3][0],2),q[3][1]),q[4] and (round(q[4][0],2),q[4][1])))
        for u,v in zip(D3['passage'],D3['passage'][1:]):
            p=[(a+b)/2 for a,b in zip(u,v)]; L=math.dist(u[:2],v[:2]); n=((u[1]-v[1])/L,(v[0]-u[0])/L,0); p[2]+=1.1; l=ray(T,O,p,n); r=ray(T,O,p,(-n[0],-n[1],0)); print('  passage (%.1f,%.1f)'%tuple(p[:2]),l,r)
    for h in(.25,.6,1.1):
        for a,b in zip(rt,rt[1:]):
            A=Vector(a)+Vector((0,0,h)); B1=Vector(b)+Vector((0,0,h)); r=ray(T,O,A,B1-A,(B1-A).length,())
            if r: print('  ON THE LINE at +%.2f'%h,a[:2],b[:2],r)
    T2,O2=tree(o,())
    for k,a,b,h,s in cl:
        L=math.dist(a,b); u=((b[0]-a[0])/L,(b[1]-a[1])/L); m=((a[0]+b[0])/2,(a[1]+b[1])/2,gz((a[0]+b[0])/2,(a[1]+b[1])/2,None)+1); f=ray(T2,O2,m,(*u,0)); g=ray(T2,O2,m,(-u[0],-u[1],0)); print('  closure',k,a,b,'gap to wall:',f and (round(f[0]-L/2,2),f[1]),g and (round(g[0]-L/2,2),g[1]))
    print('  overlaps with existing roofs/walls (plan view, m2):'); TT,ow=build(dict(o,new=[]))
    for i,q,s,h,z in o['new']:
        m=inpoly(q); c={k:round(float((ow[m]==k).sum())/100,1) for k in set(ow[m])-{''}}; c={k:v for k,v in c.items() if v>.3}
        if c: print('    ',i,c)
        if (m&inpoly(LOT)).any(): print('     LOT CONFLICT',i)
    ids=[n for n in o['new']]
    for i in range(len(ids)):
        for j in range(i): 
            a=(inpoly(ids[i][1])&inpoly(ids[j][1])).sum()/100
            if a>.2: print('     new-new overlap',ids[i][0],ids[j][0],a)
    for lab,e,rng in(('door glimpse',(25.45,16.2,3.43),range(262,292,2)),):
        print('  ',lab,'open az',[a for a in rng if top(T,O,e,a)[0]<=-5])
    for lab,e in(('arrive (33.2,35.8)',(33.2,35.8,4.2)),('lot middle (37.5,32.3)',(37.5,32.3,4.2)),('lot south (38.3,30.0)',(38.3,30.0,4.2))):
        r=[(a,*top(T,O,e,a)[:2],hilltop(a,*e)) for a in range(10,111,5)]; print('  ',lab,'degrees with >=8 deg of hill:',5*sum(h-t>=8 for a,t,n,h in r),'| >=4 deg:',5*sum(h-t>=4 for a,t,n,h in r))
        if nm=='r3': print('      ',[(a,float(t),n,round(h)) for a,t,n,h in r])
    e=(15.0,31.8,3.3) if nm=='r2' else (15.4,31.2,3.25); print('   stacked view: az, top angle, what',[(a,float(top(T,O,e,a)[0]),top(T,O,e,a)[1]) for a in range(95,156,6)])
    A=~(ow!='')&(X>32)&(X<47)&(Y>37.5)&(Y<48)
    for i,q,s,h,z in o['new']: A&=~inpoly(q)
    print('   bare ground north of the lot (x 32-47, y 37.5-48):',round(A.sum()/100),'m2', '| after low terraces',round((A&~(inpoly(LOW3[0][0])|inpoly(LOW3[1][0]))).sum()/100) if nm=='r3' else '')
