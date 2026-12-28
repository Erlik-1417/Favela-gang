# checks of the drawing: openings, door sills, things that stand out over the walking ground, shots at the market. Run by look_houses.py with the word check.
J=json.load(open(OUT+'/walls_after.json')) if 0 else __import__('json').load(open(OUT+'/walls_after.json'))
dg=bpy.context.evaluated_depsgraph_get(); GR=[o for o in bpy.data.objects if o.name.split('.')[0] in('S1_LotGround','S1_LaneUp','S1_LaneLow','S1_Lane','Ground','Street_Dirt','Earth_Brown')]
VV=[];TT_=[]
for o in GR:
    me=o.data; me.calc_loop_triangles(); n=len(VV); VV+=[tuple(o.matrix_world@v.co) for v in me.vertices]; TT_+=[tuple(n+i for i in t.vertices) for t in me.loop_triangles]
BG=BVHTree.FromPolygons(VV,TT_); gz=lambda x,y,z=9.:(lambda h:h[0].z if h[0] else None)(BG.ray_cast(Vector((x,y,z)),Vector((0,0,-1)),12))
bad=0
for h in J['houses']:
    for w in h['walls']:
        f=F(w['wall_from'],w['wall_to']); ops=w['openings']; bz=[(b['z0'],b['z1']) for b in w['bands']]; mg=[]      # bands that touch form one height
        for a,b in sorted(bz): mg=mg[:-1]+[(mg[-1][0],b)] if mg and abs(mg[-1][1]-a)<.002 else mg+[(a,b)]
        for i,o in enumerate(ops):
            if o['s0']<w['s_range'][0]+.02 or o['s1']>w['s_range'][1]-.02 or not any(a<=o['z0'] and o['z1']<=b+.001 for a,b in mg): bad+=1; print('CHECK opening leaves its wall',h['id'],o)
            for p in ops[i+1:]:
                g=.10
                if o['s0']-g<p['s1'] and p['s0']-g<o['s1'] and o['z0']-g<p['z1'] and p['z0']-g<o['z1']: bad+=1; print('CHECK openings closer than 10 cm',h['id'],o.get('ty'),p.get('ty'))
            c=f.w((o['s0']+o['s1'])/2,.22,(o['z0']+o['z1'])/2); r=sc.ray_cast(dg,Vector(c),Vector(f.n),distance=.55)
            if r[0]: print('CHECK something within 0.75 m in front of',h['id'],o.get('ty'),round((Vector(r[1])-Vector(c)).length+.22,2),r[4].name)
            if o.get('ty') in('wood',) :
                k=(o['s1']-o['s0'])/2; e=(o['s0']-(k if o.get('op',2)>=1 else 0),o['s1']+(k if o.get('op',2)>=2 else 0))
                if e[0]<w['s_range'][0]-.001 or e[1]>w['s_range'][1]+.001: bad+=1; print('CHECK shutter leaves the wall',h['id'],e)
                for p in ops:
                    if p is not o and e[0]<p['s1'] and p['s0']<e[1] and o['z0']<p['z1'] and p['z0']<o['z1']: bad+=1; print('CHECK shutter covers',h['id'],p.get('ty'))
            if o['k']=='door' and o['z0']<8 and not(h['id'] in('S1_F1','S1_F23','S1_A4','S1_G1','S1_F6','S1_C4') and o['z0']>5.3):
                z=[gz(*f.w(s,.45,0)[:2]) for s in np.linspace(o['s0'],o['s1'],5)]; z=[q for q in z if q is not None]; print('SILL',h['id'],o.get('ty'),'sill %.2f'%o['z0'],'ground in front %.2f to %.2f'%(min(z),max(z)) if z else 'no ground','step up %.0f cm'%(100*(o['z0']-min(z))) if z else '')
for n,k,p,w_,d,z0 in J['stands_out']:
    g=gz(p[0],p[1],z0+.05)
    if g is not None: print('OUT',n,k,'at',p[:2],'stands out %.2f m'%d,'underside %.2f m above ground'%(z0-g),'  <-- under 2.0 m' if z0-g<2 and k not in('stair','bench') else '')
print('CHECK faults',bad)
# straight shots from the bare earth through the goal, 25 cm, 60 cm and 1 m high: what do they hit first?
LOTB=[(33.45,29.35),(35.6,28.95),(38.4,29.1),(40.9,28.85),(41.35,30.6),(41.2,32.4),(41.35,33.7),(38.9,34.15),(36.3,33.95),(33.85,34.3),(33.6,32.0)]
def inp(x,y): c=False; n=len(LOTB); [0 for _ in()]; 
def inside(x,y):
    c=False
    for (a,b),(d,e) in zip(LOTB,LOTB[1:]+LOTB[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
N_=H_=0
for x in np.arange(35.2,41.4,.25):
    for y in np.arange(29,34.3,.25):
        if not inside(x,y): continue
        for t in np.linspace(29.95,31.6,8):
            for z in(3.47,3.82,4.2):
                d=Vector((34.4-x,t-y,0)).normalized(); r=sc.ray_cast(dg,Vector((x,y,z)),d,distance=40); N_+=1; H_+=bool(r[0] and r[1].x<33.2 and r[1].x>29.8 and 29.1<r[1].y<37)
print('SHOTS',N_,'reach the market side %.1f %%'%(100*H_/N_))
