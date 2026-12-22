import os; D=os.path.dirname(__file__).replace('\\','/')+'/'
exec(open(D+'base.py').read()); exec(open(D+'layout.py').read())
N=600; X,Y=np.meshgrid((np.arange(N)+.5)/10,(np.arange(N)+.5)/10,indexing='ij')
def inpoly(p):
    m=np.zeros((N,N),bool); n=len(p)
    for i in range(n):
        (x1,y1),(x2,y2)=p[i],p[(i+1)%n]
        if y1==y2: continue
        c=((y1>Y)!=(y2>Y))&(X<(x2-x1)*(Y-y1)/(y2-y1)+x1); m^=c
    return m
isb=SURF[::2,::2]==6
def build(o,proposed=True):
    top=np.full((N,N),-9.); own=np.full((N,N),'',dtype=object)
    for k,v in B0.items():
        if k.startswith(('PROP','SIGN','UTIL','ALLEY','WALL')) or v['est_storeys']==0: continue
        b=v['bbox']; m=isb&(X>=b[0])&(X<=b[3])&(Y>=b[1])&(Y<=b[4])
        t=v['ground_z']+v['wall_height_m']
        if proposed:
            if k in o.get('removed',REMOVED): continue
            if k in LOWERED: t=v['ground_z']+LOWERED[k][1]
        u=m&(t>top); top[u]=t; own[u]=k
    if proposed:
        for i,p,s,h,z in o['new']:
            m=inpoly(p); 
            ov=m&(top>-5); 
            if ov.sum()>20: print('   overlap',i,round(ov.sum()/100,2),'m2 with',{a for a in own[ov]})
            top[m]=z+h; own[m]=i
        for (x1,y1),(x2,y2) in o['walls']:
            for t in np.linspace(0,1,400):
                i,j=int((x1+(x2-x1)*t)*10),int((y1+(y2-y1)*t)*10); top[i-1:i+1,j-1:j+1]=np.maximum(top[i-1:i+1,j-1:j+1],H[i,j]+2.0); own[i-1:i+1,j-1:j+1]='wall'
    G=H.copy()
    if proposed:
        m=(X>39)&(X<53.2)&(Y>11.6)&(Y<20.5); G[m]=np.minimum(G[m],1.1)     # old market floor and its outside stair go
        if o is B:                                                        # parapet moves 1 m south on the shelf
            m=(X>25.9)&(X<37.0)&(Y>14.8)&(Y<15.8); G[m]=2.43; m=(X>25.9)&(X<37.0)&(Y>14.1)&(Y<14.55); G[m]=3.93
        if o.get('no_parapet'): m=(X>21.8)&(X<37.0)&(Y>14.8)&(Y<15.8); G[m]=2.43
    return np.maximum(top,G),own
B0=B_ = json.load(open(P+'data/site_survey.json'))['buildings_all']
def gz(x,y,o):
    return H[int(x*10),int(y*10)]
def occ(T,ex,ey,ez,az,step=.1):
    c,s=math.cos(math.radians(az)),math.sin(math.radians(az)); d=np.arange(.3,90,step); x=ex+d*c; y=ey+d*s; k=(x>0)&(x<60)&(y>0)&(y<60)
    d,x,y=d[k],x[k],y[k]; a=np.degrees(np.arctan2(T[(x*10).astype(int),(y*10).astype(int)]-ez,d)); i=a.argmax(); return a[i],d[i],x[i],y[i]
_c={}
def hilltop(az,ex,ey,ez):
    best=-90
    for d in range(20,520,6):
        x=ex+d*math.cos(math.radians(az)); y=ey+d*math.sin(math.radians(az))
        if 0<=x<=60 and 0<=y<=60: continue
        best=max(best,math.degrees(math.atan2(hill(x,y)+(6 if d<300 else 0)-ez,d)))
    return best
def reveal(T,ex,ey,ez):
    out=[]
    for az in range(25,151,5): out.append((az,occ(T,ex,ey,ez,az)[0],hilltop(az,ex,ey,ez)))
    vis=[max(0,h-o) for a,o,h in out]; tot=[h for a,o,h in out]
    return round(100*sum(vis)/sum(tot)), [a for (a,o,h),v in zip(out,vis) if v>=8]
def width(T,own,x,y,z,dx,dy):
    n=math.hypot(dx,dy); px,py=-dy/n,dx/n; r=[]
    for s in(1,-1):
        for d in np.arange(0,25,.05):
            i,j=int((x+s*px*d)*10),int((y+s*py*d)*10)
            if not(0<=i<N and 0<=j<N) or T[i,j]>z+1.1: break
        r.append((d,own[i,j] if 0<=i<N and 0<=j<N else 'edge'))
    return r
if __name__=='__main__':
  import sys; pick=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else 'ABC'
  for name,o in(('A',A),('B',B),('C',C)):
    if name not in pick: continue
    print('=====',name); T,own=build(o); T0,own0=build(o,False)
    rt=o['route']; L=sum(math.dist(a[:2],b[:2]) for a,b in zip(rt,rt[1:])); print('length',round(L,1)); acc=0
    for a,b in zip(rt,rt[1:]):
        l=math.dist(a[:2],b[:2]); n=max(1,int(l/1.3))
        for q in range(n):
            t=(q+.5)/n; x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; z=a[2]+(b[2]-a[2])*t
            w=width(T,own,x,y,z,b[0]-a[0],b[1]-a[1]); w0=width(T0,own0,x,y,z,b[0]-a[0],b[1]-a[1])
            print('  s=%4.1f (%.1f,%.1f) z%.2f w=%.1f  L%.1f %s | R%.1f %s  now %.1f'%(acc+l*t,x,y,z,w[0][0]+w[1][0],w[0][0],w[0][1],w[1][0],w[1][1],w0[0][0]+w0[1][0]))
        acc+=l
    for k,(x,y,z,az) in o['eyes'].items():
        if k[0]=='4': print(k,'hill visible %, open azimuths',reveal(T,x,y,z+1),'| today',reveal(T0,x,y,z+1)[0],'%')
        if k[0]=='2':
            ok=[a/2 for a in range(440,680) if occ(T,x,y,z+1,a/2)[0]<-2]; ok0=[a/2 for a in range(440,680) if occ(T0,x,y,z+1,a/2)[0]<-2]
            print(k,'downhill open az',(min(ok),max(ok),len(ok)/2) if ok else None,[round(occ(T,x,y,z+1,a)[0],1) for a in ok[::4]],'today',len(ok0)/2)
        if k[0]=='3': print(k,[(a,round(float(occ(T,x,y,z+1,a)[0])),round(float(occ(T,x,y,z+1,a)[1]),1)) for a in range(int(az)-40,int(az)+41,10)])
    ser=[]; acc=-0.0; pts=rt[-5:]+(B_IN if o is B else A_IN)[1:]
    for a,b in zip(pts,pts[1:]):
        for t in (0,.5):
            x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; r=reveal(T,x,y,a[2]+(b[2]-a[2])*t+1); ser.append((round(x,1),round(y,1),r[0],len(r[1])*5))
    r=reveal(T,38.3,30.0,4.2); print('approach: x,y,% of hill height seen, degrees of view with >=8 deg of hill'); [print('   ',q) for q in ser]; print('    lot south',r, 'today',reveal(T0,38.3,30.0,4.2))
    if 'passage' in o:
        ps=o['passage']; dl=lambda q:sum(math.dist(u[:2],v[:2]) for u,v in zip(q,q[1:]))
        i=rt.index(ps[0]); j=rt.index(ps[-1]); print('passage length',round(dl(ps),1),'| return over the passage',round(dl(rt[:i+1])+dl(ps)+dl(rt[j:]),1),'m')
        for u,v in zip(ps,ps[1:]):
            x,y,z=[(p+q)/2 for p,q in zip(u,v)]; w=width(T,own,x,y,z,v[0]-u[0],v[1]-u[1]); print('  passage (%.1f,%.1f) w=%.1f'%(x,y,w[0][0]+w[1][0]),w[0][1],w[1][1])
    m=inpoly(LOT); print('lot conflicts',{a for a in own[m]},'lot z now',H[m].min(),H[m].max())

    if o is A:
        best=[]
        for x in np.arange(19.6,24,.3):
            for y in (15.8,16.3,16.8,17.3):
                if T[int(x*10),int(y*10)]>2.6: continue
                z=H[int(x*10),int(y*10)]; best.append((sum(occ(T,x,y,z+1,a/2,.2)[0]<-2 for a in range(500,640))/2,round(x,1),y,round(z,2)))
        print('A best downhill slit',sorted(best)[-4:])
