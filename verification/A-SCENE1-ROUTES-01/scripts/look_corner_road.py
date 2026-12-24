# Worn lane surface: relief, colour and wetness painted on a 5 mm grid; relief also in the mesh (2 cm grid)
X0,X1,Y0,Y1=8.0,15.6,32.4,48.0; PX=.005; W,Hh=int(round((X1-X0)/PX)),int(round((Y1-Y0)/PX))
rg=np.random.default_rng(7); gx,gy=np.meshgrid(X0+(np.arange(W)+.5)*PX,Y0+(np.arange(Hh)+.5)*PX); gx=gx.astype('f4'); gy=gy.astype('f4')
def vn(cell,seed,x=None,y=None):
    x=gx if x is None else x; y=gy if y is None else y; r=np.random.default_rng(seed); G=r.random((256,256)).astype('f4'); u=x/cell+100; v=y/cell+100; i=np.floor(u).astype(int); j=np.floor(v).astype(int); a=u-i; b=v-j; a=a*a*(3-2*a); b=b*b*(3-2*b); i%=255; j%=255
    return ((G[j,i]*(1-a)+G[j,i+1]*a)*(1-b)+(G[j+1,i]*(1-a)+G[j+1,i+1]*a)*b).astype('f4')
def fb(cell,seed,o=4):
    s=0.;t=0.
    for k in range(o): s=s+vn(cell/2**k,seed+k)*.55**k; t+=.55**k
    return s/t
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def inside(P):
    m=np.zeros(gx.shape,bool); P=np.array(P)
    for (ax,ay),(bx,by_) in zip(P,np.roll(P,-1,0)):
        if ay!=by_: m^=((ay>gy)!=(by_>gy))&(gx<(bx-ax)*(gy-ay)/(by_-ay)+ax)
    return m
def blur(m,r):
    m=m.astype('f4')
    for ax in(0,1):
        c=np.cumsum(np.pad(m,[(r+1,r) if k==ax else (0,0) for k in(0,1)],mode='edge'),axis=ax,dtype='f8'); n=m.shape[ax]
        m=((np.take(c,np.arange(2*r+1,2*r+1+n),ax)-np.take(c,np.arange(n),ax))/(2*r+1)).astype('f4') if ax==0 else ((c[:,2*r+1:2*r+1+n]-c[:,:n])/(2*r+1)).astype('f4')
    return m
walls=[[(5.4,39.2),(9.2,39.2),(9.2,45.9),(5.6,42.4)],[(11.7,38.1),(15.6,38.1),(15.6,41.6),(11.7,41.6)],[(15.6,34.3),(18.9,38.6),(18.9,41.6),(15.6,41.6),(15.6,38.1),(12.9,38.1),(13.35,36.75)],[(9.6,30.4),(12.7,30.4),(13.1,32.4),(11.3,34.6),(9.9,34.2)],[(8.5,37.1),(2.9,40.7),(0,36),(5.7,32.6)],[(6.4,33.6),(9.3,33.4),(9.3,36.0),(8.2,36.6)],[(11.55,41.6),(16.2,41.6),(16.2,47.7),(11.55,47.3)]]
wm=np.zeros(gx.shape,bool)
for P in walls: wm|=inside(P)
near=np.where(wm,1,np.clip(np.maximum(blur(blur(wm,14),14)*2,blur(blur(wm,60),60)*1.9),0,1))   # 1 at a wall, 0 far away
del wm
w1,w2,wf=fb(.9,11)-.5,fb(.9,21)-.5,fb(.09,31,3)-.5
# --- concrete poured in pieces over the years: every piece has its own tone and level
tone=np.full(gx.shape,.50,'f4'); warm=np.zeros(gx.shape,'f4'); h=(fb(.8,41,3)-.5)*.045
cuts=[(35.6,.52,.5,.0),(37.75,.45,.8,.010),(40.3,.54,.4,-.008),(43.1,.44,.9,.012),(45.6,.51,.5,-.006)]; q=gy+w1*.95+wf*.10+(gx-10.4)*.22; edge=np.zeros(gx.shape,'f4')
for y0,t,wa,lv in cuts: m=ss(-.006,.006,q-y0); tone=tone*(1-m)+t*m; warm=warm*(1-m)+wa*m; h=h+(lv*m); edge=np.maximum(edge,np.exp(-((q-y0)/.022)**2)*ss(.45,.65,fb(.30,int(y0*10),2))*.7)
def blob(cx,cy,rx,ry,an,ir,seed):
    c,s=math.cos(an),math.sin(an); u=((gx-cx)*c+(gy-cy)*s)/rx; v=(-(gx-cx)*s+(gy-cy)*c)/ry; return 1-(np.abs(u)**2.6+np.abs(v)**2.6)**(1/2.6)+(fb(.45,seed,5)-.5)*ir
# --- repairs: newer cement put on top, trowelled by hand
for cx,cy,rx,ry,an,t,wa,k in((11.05,39.0,.62,.50,.4,.62,.2,1),(9.75,37.2,.60,.34,-.5,.38,.6,2),(10.05,41.6,.50,1.0,.12,.60,.4,3),(11.0,43.9,.34,.62,-.2,.37,.5,4),(9.9,45.2,.5,.42,.3,.61,.3,5),(12.0,36.9,.5,.30,.9,.40,.4,6)):
    b=blob(cx,cy,rx,ry,an,.75,50+7*k); m=ss(-.01,.07,b); tone=tone*(1-m)+(t+(vn(.3,60+k)-.5)*.10)*m; warm=warm*(1-m)+wa*m; h=h+m*.012+m*(vn(.12,70+k)-.5)*.006; edge*=1-m*.8; edge=np.maximum(edge,np.exp(-((b+.02)/.022)**2)*.55*ss(.42,.66,fb(.22,90+k,3)))
# --- broken places: the top coat is gone, stones and earth show
stone=vn(.013,81)*.5+vn(.021,82)*.35+vn(.05,83)*.15; brk=np.zeros(gx.shape,'f4')
for cx,cy,rx,ry,an,k in((9.75,39.7,.42,.75,.1,1),(11.3,40.9,.26,.62,-.1,2),(10.6,42.75,.60,.34,.3,3),(11.15,37.3,.55,.26,.6,4),(10.3,46.7,.7,.40,.2,6),(9.3,36.5,.5,.36,.2,7)):
    b=blob(cx,cy,rx,ry,an,1.9,150+9*k); m=ss(-.04,.22,b); brk=np.maximum(brk,m)
brk=np.maximum(brk,ss(.50,.78,near*.62+(fb(.30,171,5)-.5)*1.5)*.85)   # crumbled along the walls
h=h-brk*.022+brk*ss(.4,.7,stone)*.009
# --- two long cracks that wander, and short branches; no regular lines
def crack(P,w,seed):
    r=np.random.default_rng(seed); P=np.array(P,float)
    for amp in(.13,.07,.035,.016,.008):
        M=(P[1:]+P[:-1])/2+r.normal(0,amp,(len(P)-1,2))*.62; Q=np.empty((len(P)*2-1,2)); Q[::2]=P; Q[1::2]=M; P=Q
    out=np.zeros(gx.shape,'f4')
    for a,b in zip(P,P[1:]):
        i0,i1=[int(np.clip((f(a[0],b[0])+d-X0)/PX,0,W)) for f,d in((min,-.06),(max,.06))]; j0,j1=[int(np.clip((f(a[1],b[1])+d-Y0)/PX,0,Hh)) for f,d in((min,-.06),(max,.06))]
        if i1<=i0 or j1<=j0: continue
        sx,sy=gx[j0:j1,i0:i1]-a[0],gy[j0:j1,i0:i1]-a[1]; d=b-a; t=np.clip((sx*d[0]+sy*d[1])/max(d@d,1e-9),0,1); dist=np.hypot(sx-t*d[0],sy-t*d[1]); ww=w*(.45+1.1*r.random()); out[j0:j1,i0:i1]=np.maximum(out[j0:j1,i0:i1],1-ss(ww*.5,ww,dist))
    return out
cr=np.maximum.reduce([crack([(11.35,36.6),(10.75,38.0),(10.55,39.7),(10.75,41.4)],.0048,1),crack([(10.55,39.7),(9.9,40.3),(9.3,40.5)],.0045,2),crack([(10.45,43.3),(10.2,44.6),(10.4,45.6)],.006,3),crack([(10.75,38.0),(11.7,38.0)],.004,4)])*(1-brk*.8)
h=h-cr*.007
# --- water: a washing-water trail that runs down the lane and stands in the low places
path=10.45+.42*np.sin((gy-36)*.85)+w2*.9; trail=np.exp(-((gx-path)/.27)**2)*ss(.32,.52,fb(.8,191,3)+.06); damp=ss(.35,.75,trail+(fb(.3,201,4)-.5)*.5); pud=np.zeros(gx.shape,'f4')
for cx,cy,rx,ry,an,k in((10.25,38.5,.62,.30,.25,1),(10.75,41.15,.30,.80,.1,2),(10.15,43.5,.40,.55,.2,3),(9.95,46.2,.5,.4,.1,4)):
    b=blob(cx,cy,rx,ry,an,1.25,210+11*k); pud=np.maximum(pud,ss(-.02,.16,b)); damp=np.maximum(damp,ss(-.42,.0,b+(wf*.35)))
h=h*(1-pud*.97)-pud*.004
# --- colour
moss=ss(.45,.75,near*.75+(fb(.4,231,5)-.5)*.9)*ss(.4,.62,fb(1.3,241,3)); dirt_=ss(.18,.85,near*.95+(fb(.35,251,5)-.5)*1.3)
f=lambda a:np.array(a,'f4')
col=(tone*(.55+.80*fb(.55,261,6))*(.80+.34*vn(.011,271))*(.84+.30*fb(.07,272,3)))[...,None]*(f((.62,.575,.505))*(1-warm[...,None])+f((.63,.53,.42))*warm[...,None])
spots=ss(.70,.74,fb(.28,281,4)); col*=(1-.45*spots)[...,None]                    # oil and old stains
sc_=stone[...,None]; col=col*(1-brk[...,None])+(f((.115,.092,.070))*(1-ss(.40,.66,sc_))+f((.245,.215,.178))*ss(.40,.66,sc_))*brk[...,None]
col=col*(1-.82*dirt_[...,None])+f((.125,.095,.068))*.82*dirt_[...,None]; col=col*(1-.55*moss[...,None])+f((.085,.10,.04))*.55*moss[...,None]
col*=(1-.55*edge)[...,None]; col=col*(1-cr[...,None])+f((.035,.028,.022))*cr[...,None]; col*=(1-.45*damp)[...,None]; col=col*(1-.45*pud[...,None])
rough=np.clip(.92-.42*damp,0,1)*(1-pud)+.035*pud
def im(name,a,nc):
    i=bpy.data.images.new(name,W,Hh,float_buffer=True,alpha=False); i.colorspace_settings.name='Non-Color' if nc else 'Linear Rec.709'; b=np.ones((Hh,W,4),'f4'); b[...,:3]=a if a.ndim==3 else a[...,None]; i.pixels.foreach_set(b.ravel()); i.update(); i.pack(); return i
fine=h+((vn(.010,291)-.5)*.0030+(vn(.026,292)-.5)*.0045)*(1-pud)
ROAD_IM=dict(col=im('road_col',col,True),rough=im('road_rough',rough,True),h=im('road_h',(fine+.08)*5,True))
# --- mesh: old ground height plus the relief; smooth concrete cheeks beside the stair
st=4; hx,hy,hh=gx[::st,::st],gy[::st,::st],blur(h,1)[::st,::st]; tt=np.concatenate(TER); tt=tt[(tt[...,0].max(1)>X0)&(tt[...,0].min(1)<X1)&(tt[...,1].max(1)>Y0)&(tt[...,1].min(1)<Y1)]
bv=BVHTree.FromPolygons(tt.reshape(-1,3).tolist(),np.arange(len(tt)*3).reshape(-1,3).tolist()); c2=slice(None,None,5)
def hit(x,y): r=bv.ray_cast((x,y,12),(0,0,-1),30); return r[0][2] if r[0] else np.nan
z=np.array([[hit(x,y) for x in hx[0]] for y in hy[:,0]],'f8'); z=np.where(np.isnan(z),np.nanmin(z),z)
a_,b_=np.array([14.8,33.3]),np.array([12.3,36.0]); d_=(b_-a_)/np.linalg.norm(b_-a_); LS=np.linalg.norm(b_-a_); t_=(hx-a_[0])*d_[0]+(hy-a_[1])*d_[1]; p_=np.abs((hx-a_[0])*d_[1]-(hy-a_[1])*d_[0])
on=(t_>-.1)&(t_<LS+.02)&(p_<1.9); z=np.where(on&(p_>.94),2.5+1.8*np.clip(t_/LS,0,1)-.015,z); flat=np.where(on,0,1); z=z+hh*flat*ss(0,.3,np.minimum.reduce([hx-X0,X1-hx,hy-Y0,Y1-hy])); z=np.where(on&(p_<=.94),np.minimum(z,2.5+1.8*np.clip(t_/LS,0,1)-.25),z)
V=np.stack([hx,hy,z],-1); a,b,c,d=V[:-1,:-1],V[:-1,1:],V[1:,1:],V[1:,:-1]; add('RoadWorn',np.concatenate([np.stack([a,b,c],-2).reshape(-1,3,3),np.stack([a,c,d],-2).reshape(-1,3,3)]))
for i,t in enumerate(by['Ground']): 
    m=(t[...,0].min(1)>X0)&(t[...,0].max(1)<X1)&(t[...,1].min(1)>Y0)&(t[...,1].max(1)<Y1); t[m]-=[0,0,.6]
print('road mesh',V.shape,'relief',float(hh.min()),float(hh.max()),'puddle share',float(pud.mean()))

by['StairWorn']=by.pop('Stair_NearWhite',[])

rw=np.random.default_rng(5); zat=lambda x,y: V[int(np.clip((y-Y0)/(PX*st),0,V.shape[0]-1)),int(np.clip((x-X0)/(PX*st),0,V.shape[1]-1)),2]; spots_=[(9.23,y) for y in(39.35,40.9,41.2,43.4,43.55,45.6)]+[(11.66,y) for y in(38.5,40.7,41.1,41.35)]+[(x,39.17) for x in(6.9,7.4,8.3,8.9)]+[(12.0,38.06),(12.75,37.9),(13.0,37.3),(11.75,34.15),(9.95,34.35),(10.7,34.55),(8.2,37.45)]
for x,y in spots_:
    for i in range(rw.integers(9,18)):
        bx,by2=x+rw.normal(0,.035),y+rw.normal(0,.045); an=rw.random()*6.28; hgt=rw.uniform(.035,.13); le=hgt*rw.uniform(.2,.7); p=np.array([bx,by2,zat(bx,by2)-.01]); wv_=np.array([-math.sin(an),math.cos(an),0])*.004; mid=p+[math.cos(an)*le*.4,math.sin(an)*le*.4,hgt*.65]; tip=p+[math.cos(an)*le,math.sin(an)*le,hgt]; add('Weed',[(p-wv_,p+wv_,mid+wv_),(p-wv_,mid+wv_,mid-wv_),(mid-wv_,mid+wv_,tip)])
