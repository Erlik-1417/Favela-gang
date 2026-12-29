"""Offline checks of criteria 2 and 3 on the dumps of this mockup and of the eighth one.
python check_geometry.py -- <dump of 09> <dump of 08> house|same"""
import json,sys,os,csv,collections,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); NEW,OLD,part=sys.argv[sys.argv.index('--')+1:]; M=json.load(open(H+'/../data/mockup_layout.json',encoding='utf8'))['house_door_move']; ok=lambda c:'PASS' if c else 'FAIL'; bad=0
def dump(d):
    T=np.fromfile(d+'/tris.bin','<f4').reshape(-1,3,3); r=collections.defaultdict(list)
    for a in csv.reader(open(d+'/objects.tsv',encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE): r[a[0]].append((a[1]=='1',a[2],a[5:],T[int(a[3]):int(a[3])+int(a[4])]))
    return r
def say(s,c):
    global bad; bad+=not c; print(s,ok(c))
A=dump(NEW); seven=M['replaces']+M['adds']; oldp={p for p in A if p.split('/')[-1] in M['replaces'] and not p.startswith('S1_Mockup/')}; newp={'S1_Mockup/'+n for n in seven}
if part=='house':
    V=[]; F=collections.defaultdict(list)
    for l in open(H+'/../data/c02_door.obj'):
        a=l.split()
        if not a: continue
        if a[0]=='v': V.append([float(x) for x in a[1:]])
        elif a[0]=='g': g=a[1]
        elif a[0]=='f': F[g].append([int(x)-1 for x in a[1:]])
    V=np.array(V); b=lambda t:np.r_[t.reshape(-1,3).min(0),t.reshape(-1,3).max(0)]
    say('2 groups in the file: %d, the seven of the layout file'%len(F),set(F)==set(seven))
    for n in seven:
        r=A['S1_Mockup/'+n]; o=r[0]; t=V[np.array(F[n])]; d=abs(b(o[3])-b(t)).max(); say('2 %s: %d triangles, file %d, largest bounds difference %.4f m, active %s, collider %s'%(n,len(o[3]),len(t),d,o[0],o[2][0]),len(r)==1 and len(o[3])==len(t) and d<=.02 and o[0] and 'MeshRenderer' in o[1] and o[2][0]=='MeshCollider')
    for p in sorted(oldp): say('2 old %s: active %s'%(p,A[p][0][0]),len(A[p])==1 and not A[p][0][0])
    say('2 old objects found: %d of 6'%len(oldp),len(oldp)==6)
else:
    B=dump(OLD); only=[(set(A)-set(B))-newp,set(B)-set(A)]; diff=[]; mx=0; n=0
    for p in set(A)&set(B):
        if len(A[p])!=len(B[p]): diff.append((p,'count')); continue
        for x,y in zip(A[p],B[p]):
            n+=1; same=x[:3]==y[:3] and x[3].shape==y[3].shape
            if same and len(x[3]): d=float(abs(x[3]-y[3]).max()); mx=max(mx,d); same=d<1e-4
            if not same: diff.append((p,x[:3],y[:3],len(x[3]),len(y[3])))
    say('3 %d objects compared by path: active state, components, collider, materials, position, every triangle. Largest vertex difference %.6f m'%(n,mx),n>300)
    say('3 only in one of the two scenes, besides the seven groups: %s'%only,not any(only))
    say('3 differing objects: %d, the six hidden ones: %s'%(len(diff),{d[0] for d in diff}==oldp),{d[0] for d in diff}==oldp)
    for d in diff:
        if d[0] not in oldp: print('   ',d)
sys.exit(bad>0)
