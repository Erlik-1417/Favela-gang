"""Offline checks on a dump of the finished scene, criteria 2 and 4 (heights). Shortened from A-SCENE1-MOCKUP-07.
python check_geometry.py -- <dump> gates|street|street_later"""
import json,math,sys,os,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from geo import *
L=json.load(open(H+'/../data/mockup_layout.json',encoding='utf8')); D=sys.argv[sys.argv.index('--')+1]; part=sys.argv[-1]; LATER=part.endswith('_later'); part=part.replace('_later','')
g=Geo(D,box=(-2,-2,62,72),skip=('StageB3_Foliage','StageB1_Backdrop','Player/','Figure180','S1_Spot'),later=LATER)
def obj(f):
    """the plan file itself, read here a second time and independently of the builder"""
    V=[]; F=collections.defaultdict(list); q=None
    for l in open(H+'/../data/'+f):
        a=l.split()
        if a[0]=='v': V.append([float(v) for v in a[1:]])
        elif a[0]=='g': q=a[1]
        elif a[0]=='f': F[q].append([int(v)-1 for v in a[1:]])
    V=np.array(V,'f4'); return {k:V[np.array(f)] for k,f in F.items()}
def built(n): r=[g.all[o['off']:o['off']+o['n']] for o in g.obj if o['name']==n]; assert len(r)==1,(n,len(r)); return r[0]
def bounds(t): v=t.reshape(-1,3); return np.r_[v.min(0),v.max(0)].astype(float)
ok=lambda c:'PASS' if c else 'FAIL'; f3=lambda v:'('+', '.join('%.3f'%x for x in v)+')'
if part=='gates':
    G=obj('gates.obj'); names={o['name'] for o in g.obj if o['active']}
    for k,t in G.items():
        b,p=bounds(built('S1_IronGate_'+k)),bounds(t); d=abs(b-p).max(); col=[o['col'] for o in g.obj if o['name']=='S1_IronGate_'+k][0]
        print('2 %s: built min %s max %s, largest difference from gates.obj %.4f m, collider "%s"'%(k,f3(b[:3]),f3(b[3:]),d,col),ok(d<=.02 and not col))
    t=built('S1_E3_Openings'); cards=[bounds(t[i:i+12]) for i in range(0,len(t),12)]; m=L['opening_moves'][0]; print('  cards of S1_E3:',len(cards)); assert len(t)%12==0
    for k in('door','window'):
        want=[m[k]['to_y'][0],m[k]['to_z'][0],m[k]['to_y'][1],m[k]['to_z'][1]]; best=min(cards,key=lambda c:abs(c[[1,2,4,5]]-want).max()); d=abs(best[[1,2,4,5]]-want).max(); old=[c for c in cards if abs(c[1]-m[k]['from_y'][0])<.03 and abs(c[4]-m[k]['from_y'][1])<.03 and c[2]<7]
        print('2 card %s: x %.3f-%.3f, y %.3f-%.3f, z %.3f-%.3f, largest difference %.4f m, wall face inside the card %s, cards left at the old place on this floor: %d'%(k,best[0],best[3],best[1],best[4],best[2],best[5],d,best[0]<9.2<best[3],len(old)),ok(d<=.02 and best[0]<9.2<best[3] and not old))
    for c in L['closures']:
        if c['id'] not in 'ag': continue
        i=c['id']; vis=[o['name'] for o in g.obj if o['name'].startswith('S1_Closure_'+i) and 'MeshRenderer' in o['comps']]; other=[n for n in names if n.startswith('S1_Closure_'+i) and n!='S1_Closure_'+i]
        print('2 gate %s: old visible parts left %s, other parts %s'%(i,vis,other),ok(not vis and not other))
        w=bounds(np.concatenate([G[i+'_frame'],G[i+'_door']])); y=c['ends_xy'][0][1]; x=(w[0]+w[3])/2; b=bounds(built('S1_Closure_'+i)); gaps=[]; walls=set()
        O=Geo(D,box=(x-4,y-4,x+4,y+4),later=LATER,hide=('S1_Closure_'+i,'S1_IronGate_%s_frame'%i,'S1_IronGate_%s_door'%i))
        for z in np.arange(c['ground_z']+.1,c['ground_z']+2.2,.1):
            for s,e in((-1,w[0]),(1,w[3])): h=O.ray((x,y,z),(s,0,0),5); gaps.append((h[0]-abs(e-x)) if h else 9); walls.add(h[1] if h else 'none')
        print('2 gate %s beside its walls %s: gap %.3f to %.3f m over the full height; collider x %.3f-%.3f, z %.2f-%.2f, ground %.2f'%(i,sorted(walls),min(gaps),max(gaps),b[0],b[3],b[2],b[5],c['ground_z']),ok(max(gaps)<=.05 and b[2]<c['ground_z'] and abs(b[5]-c['ground_z']-2.2)<=.02))
if part=='street':
    S=obj('street_surface.obj'); n={k:len(t) for k,t in S.items()}; print('4 groups of street_surface.obj against the layout file, state',int(LATER),n,ok(n==L['street_surface']['groups']))
    O=Geo.__new__(Geo); O.obj=[dict(name=k) for k in S]; O.T=np.concatenate(list(S.values())); O.own=np.concatenate([np.full(len(t),i) for i,t in enumerate(S.values())]); O.lo,O.hi=O.T.min(1),O.T.max(1); bad=[]; w=(0,); cnt=collections.Counter()
    for x in np.arange(2,58.01,4):
        for y in np.arange(7.2,12.35,.05):
            X,Y=float(x)+.0007,float(y)+.0007; e=[q for q in O.down(X,Y,3) if 'moto' not in q[1]]; a=g.down(X,Y,2.0); t=[q for q in a if q[1].startswith(('S1_Street_','TERRAIN')) and 'moto' not in q[1]]
            if not e or not t: bad.append((round(X,2),round(Y,2),'no surface',bool(e),bool(t))); continue
            cnt[a[0][1]]+=1; d=t[0][0]-e[0][0]; w=max(w,(abs(round(d,4)),round(X,2),round(Y,2),t[0][1]))
            if abs(d)>.03 or t[0][1].startswith('TERRAIN'): bad.append((round(X,2),round(Y,2),round(d,3),t[0][1],e[0][1]))
    print('4 heights: %d samples, largest difference'%sum(cnt.values()),w,ok(not bad),bad[:8]); print('  first thing below z 2.0 there:',dict(cnt))
