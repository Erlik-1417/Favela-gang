# Checks the data of A-SCENE1-CORNER-01 against the ninth mockup. Usage: <Blender python> check_corner.py
import json,csv,os,numpy as np
R=os.path.dirname(os.path.abspath(__file__))+'/../../'; D='C:/Users/erlik/Desktop/archer/unity-copies/a-scene1-mockup-09/work/mockup/'
J=json.load(open(R+'A-SCENE1-CORNER-01/data/corner_layout.json',encoding='utf8')); L=json.load(open(R+'A-SCENE1-MOCKUP-09/data/mockup_layout.json',encoding='utf8'))
T=np.fromfile(D+'tris.bin',dtype='<f4').reshape(-1,3,3); rows=[r for r in csv.reader(open(D+'objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE) if int(r[4])]
def rd(f):
    V=[];G={};M={};g=m=None
    for l in open(f):
        a=l.split()
        if not a: continue
        if a[0]=='v': V.append([float(x) for x in a[1:4]])
        elif a[0]=='g': g=a[1]; G.setdefault(g,[])
        elif a[0]=='usemtl': m=a[1]
        elif a[0]=='f': G[g].append([int(x)-1 for x in a[1:4]]); M[m]=M.get(m,0)+1
    V=np.array(V); return {k:V[np.array(f)] for k,f in G.items()},M
a,_=rd(R+'A-SCENE1-MOCKUP-09/data/c02_door.obj'); b,M=rd(R+'A-SCENE1-CORNER-01/data/c02_door_materials.obj')
for k,x in a.items():
    if k not in b: print('S5B_C02:',k,'only in c02_door.obj'); continue
    y=b[k]; f=lambda t:np.concatenate([t.mean(1),t.min(1),t.max(1),np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])],1); p,q=f(x),f(y)
    d=lambda p,q:max(np.abs(p[i:i+400,None]-q[None]).max(2).min(1).max() for i in range(0,len(p),400)); print('S5B_C02:',k,len(x),len(y),'largest difference to the nearest triangle, position and facing %.4f'%max(d(p,q),d(q,p)))
print('materials',len(M))
def comp(t):
    u,i=np.unique(np.round(t.reshape(-1,3),3),axis=0,return_inverse=True); i=i.reshape(-1,3); p=list(range(len(u)))
    def f(a):
        while p[a]!=a: a=p[a]
        return a
    for a_,b_,c in i: p[f(a_)]=f(b_); p[f(b_)]=f(c)
    return np.array([f(v) for v in i[:,0]])
G=np.concatenate([T[int(r[3]):int(r[3])+int(r[4])] for r in rows if r[5] and (r[1]=='1' or '/S1_Age3/' in r[0]) and '/S1_Later/' not in r[0] and 'Projection' not in r[0]]); g2=G[(G[...,0].max(1)>8)&(G[...,0].min(1)<20)&(G[...,1].max(1)>30)&(G[...,1].min(1)<48)]; c_=np.cross(g2[:,1]-g2[:,0],g2[:,2]-g2[:,0]); g2=g2[np.abs(c_[:,2])>.5*np.linalg.norm(c_,axis=1)]
def ground(x,y,top):      # highest walkable-looking surface with a collider below 'top'
    a,b,c=g2[:,0],g2[:,1],g2[:,2]; d=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); d=np.where(np.abs(d)<1e-9,np.nan,d); u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/d; v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/d; m=(u>=0)&(v>=0)&(u+v<=1); z=(u*a[:,2]+v*b[:,2]+(1-u-v)*c[:,2])[m]; z=z[z<top]; return z.max() if len(z) else np.nan
bad=0
for h in J['houses']:
    o=next(q for q in L['new_buildings'] if q['id']==h['id']); assert o['polygon_xy']==h['polygon_xy'] and o['base_z']==h['base_z']
    cards=[]
    for r in rows:
        if r[0].split('/')[-1]==h['id']+'_Openings': t=T[int(r[3]):int(r[3])+int(r[4])]; k=comp(t); cards=[t[k==v].reshape(-1,3) for v in np.unique(k)]
    cen=[(c.min(0)+c.max(0))/2 for c in cards]; zs=[(c[:,2].min(),c[:,2].max()) for c in cards]; seen=set()
    for w in h['walls']:
        p,q=np.array(w['wall_from']),np.array(w['wall_to']); u=(q-p)/np.linalg.norm(q-p); n=np.array([u[1],-u[0]])
        for e in w['openings']:
            if e['s0']<w['s_range'][0]+.1 or e['s1']>w['s_range'][1]-.1: bad+=1; print('  near a wall end',h['id'],e)
            m=p+u*(e['s0']+e['s1'])/2; c=np.array([*m,(e['z0']+e['z1'])/2]); d=[np.linalg.norm((c-k)[:2])+abs(c[2]-k[2]) for k in cen]; i=int(np.argmin(d)); txt='NEW, not in the mockup' if d[i]>.6 else 'moved %.2f m sideways, z %.2f-%.2f (mockup %.2f-%.2f)'%(np.linalg.norm((c-cen[i])[:2]),e['z0'],e['z1'],*zs[i])
            if d[i]<=.6: seen.add(i)
            f=m+n*.35; gz=ground(*f,e['z0']+.1); print(h['id'],e['kind'],txt,'| sill above ground %.2f'%(e['z0']-gz),'| awning clearance %.2f'%(e['z1']+.23-ground(*(m+n*.7),e['z0']+.1)) if e.get('awning') else '')
    print(h['id'],'mockup cards without an opening:',len(cards)-len(seen))
print('openings too near a wall end:',bad)
