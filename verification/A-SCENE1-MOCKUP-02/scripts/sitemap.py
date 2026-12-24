"""top-down map: ground height hillshade + obstacle samples 0.15-1.9 m above ground + plan overlay"""
import json,math,sys,os,zlib,struct; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from geo import *
def png(p,a):
    h,w=a.shape[:2]; raw=b''.join(b'\0'+a[i].tobytes() for i in range(h)); c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw,6))+c(b'IEND',b''))
def samples(T,own,st):
    P=[];O=[]
    e=np.maximum.reduce([np.linalg.norm(T[:,i]-T[:,(i+1)%3],axis=1) for i in range(3)]); n=np.ceil(e/st).astype(int).clip(1,400)
    for k in np.unique(np.ceil(n**.5)**2).astype(int):
        m=np.ceil(n**.5)**2==k
        i,j=np.meshgrid(range(k+1),range(k+1)); q=i+j<=k; u=(i[q]/k)[None,:,None]; v=(j[q]/k)[None,:,None]
        idx=np.where(m)[0]
        for c in np.array_split(idx,max(1,len(idx)*q.sum()//2000000)):
            t=T[c]; s=t[:,None,0]*(1-u-v)+t[:,None,1]*u+t[:,None,2]*v; P.append(s.reshape(-1,3).astype('f4')); O.append(np.repeat(own[c],q.sum()))
    return np.concatenate(P),np.concatenate(O)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; L=json.load(open(H+'/../data/mockup_layout.json')); x0,y0,x1,y1=map(float,a[2:6]); px=float(a[6])
    hide=[n for v in L['hidden_objects'].values() for n in v] if 'new' not in a else ()
    g=Geo(a[0],box=(x0,y0,x1,y1),hide=hide); names=[o['name'] for o in g.obj]
    gr=np.array([n.startswith(('TERRAIN','STAIR_','S1_Ground','S1_STAIR')) for n in names]); W,HH=int((x1-x0)/px),int((y1-y0)/px)
    def cell(P): i=((P[:,0]-x0)/px).astype(int); j=((P[:,1]-y0)/px).astype(int); k=(P[:,0]>=x0)&(P[:,1]>=y0)&(i<W)&(j<HH); return i[k],j[k],k
    m=gr[g.own]; P,O=samples(g.T[m],g.own[m],px*.7); G=np.full((W,HH),-9.); i,j,k=cell(P); np.maximum.at(G,(i,j),P[k,2])
    P,O=samples(g.T[~m],g.own[~m],px*.9); i,j,k=cell(P); dz=P[k,2]-G[i,j]; q=(dz>.15)&(dz<1.9); ob=np.zeros((W,HH),bool); ob[i[q],j[q]]=1
    gx,gy=np.gradient(G,px); sh=np.clip(.75-.35*gx+.35*gy,.15,1); t=np.clip((G-1)/5.5,0,1)
    im=np.stack([sh*(120+110*t),sh*(170+20*t),sh*(200-110*t)],2); im[(np.floor(G/.25)%2==0)]*=.93
    im[np.hypot(gx,gy)>1.2]=(90,40,120); im[ob]=(30,30,30)
    def dot(x,y,c,r=0):
        i,j=int((x-x0)/px),int((y-y0)/px)
        if r<=i<W-r and r<=j<HH-r: im[i-r:i+r+1,j-r:j+r+1]=c
    def line(p,q,c,r=0):
        for t in np.linspace(0,1,int(math.dist(p[:2],q[:2])/px*1.5)+2): dot(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,c,r)
    for b in L['new_buildings']:
        p=b['polygon_xy']; [line(u,v,(230,150,0),1) for u,v in zip(p,p[1:]+p[:1])]
    p=L['lot']['corners']; [line(u,v,(0,150,0),1) for u,v in zip(p,p[1:]+p[:1])]
    for c in L['closures']: line(*c['ends_xy'],(220,0,0),1)
    for c in L['low_terraces']: p=c['polygon_xy']; [line(u,v,(120,160,60),1) for u,v in zip(p,p[1:]+p[:1])]
    for c in L['upper_floor_projections']: x,y,X,Y=c['rect_xy']; p=[(x,y),(X,y),(X,Y),(x,Y)]; [line(u,v,(160,60,0)) for u,v in zip(p,p[1:]+p[:1])]
    for nm,c in(('route_out',(255,0,60)),('route_into_lot',(255,0,60)),('passage',(0,60,255))): [line(u,v,c) for u,v in zip(L[nm],L[nm][1:])]
    for x,y in L['discovery_spots']: dot(x,y,(255,230,0),4)
    for x in range(math.ceil(x0),int(x1)+1):
        for y in range(math.ceil(y0),int(y1)+1):
            dot(x,y,(255,255,255),1 if x%5==0 and y%5==0 else 0)
    png(a[1],im.transpose(1,0,2)[::-1].clip(0,255).astype('u1'))
