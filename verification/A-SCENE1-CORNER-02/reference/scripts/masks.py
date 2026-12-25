# Masks of one real wall: old = the delivered shader's formula, new = sharp broken edges at the same places. u runs along the wall (x or y in Blender metres).
import sys,math,numpy as np; D,n=sys.argv[1:3]; sys.path.insert(0,D); from noise import *
WL=dict(E3S=("y",39.2,5.4,9.2,4.2,11.5,1.23,.645,.72,5.75,lambda u:4.72+0*u),E3E=("x",9.2,39.2,45.9,4.2,11.5,1.23,.645,.72,5.75,lambda u:4.6+(u-39.2)*.12),C3W=("x",11.7,38.1,41.6,4.2,7.5,1.9,.63,.80,5.62,lambda u:4.55+(u-38.1)*.12),C3S=("y",38.1,11.7,15.6,4.2,7.5,1.9,.63,.80,5.62,lambda u:4.5+0*u))
ax,c0,U0,U1,Z0,Z1,SC,TH,TD,BAND,GR=WL[n]; R=400; W,H=round((U1-U0)*R),round((Z1-Z0)*R); us=U0+(np.arange(W)+.5)/R; zs=Z0+(np.arange(H)+.5)/R
a,b=np.arange(U0-.1,U1+.12,.01),np.arange(Z0-.1,Z1+.12,.01); X,Z=np.meshgrid(a,b); P=(-X,Z,np.full_like(X,-c0)) if ax=="y" else (np.full_like(X,-c0),Z,-X)
def at(F,x,z,sep=False):
    i,j=(x-a[0])/.01,(z-b[0])/.01
    if sep: i,j=i[None,:],j[:,None]
    i0,j0=np.clip(i.astype(int),0,len(a)-2),np.clip(j.astype(int),0,len(b)-2); p,q=i-i0,j-j0; return ((F[j0,i0]*(1-p)+F[j0,i0+1]*p)*(1-q)+(F[j0+1,i0]*(1-p)+F[j0+1,i0+1]*p)*q).astype("f4")
up=lambda F:at(F,us,zs,True); v3=lambda s,o:vn(P[0]*s+o,P[1]*s+o,P[2]*s+o); lin=lambda c:((np.array(c)+.055)/1.055)**2.4; mix=lambda p,q,t:p*(1-t[...,None])+q*t[...,None]; one=np.ones(3)
m=v3(.18,0)*.65+v3(.558,17)*.35; h=Z-GR(X); g=np.clip(ss(.52,.86,vn(X*1.6,Z*.22,3.7))*(.55+.45*vn(X*.592,Z*.6,11.3))*.3*(.75+.5*m),0,1); th=ss(.56,.86,vn(X*3.5,Z*.35,29.1))*ss(.3,.7,vn(X*.6,Z*.5,47.3))*ss(.6,2.6,h)*.62
e=np.maximum(.5*(.45+1.1*fbm(P[0]*.9+3.1,3.1,P[2]*.9+3.1))*(.7+.6*vn(X*1.7,0,19.)),.05); t=(h-(fbm(X*3.2,Z*2.2,61.)-.5)*.3)/e; dm=np.clip(((1-ss(.55,1,t))*(1-.3*np.clip(t,0,1))*(.65+.35*v3(3.7,5))*.95+(1-ss(0,.25,h))*(.55+.45*v3(9,0))*.45+ss(.75,.95,t)*(1-ss(.95,1.1,t))*.15)*.4,0,1); mold=ss(.5,.72,fbm(P[0]*1.7+17,P[1]*1.7+17,P[2]*1.7+17))
wea=mix(one,lin([.7,.62,.52]),g)*mix(one,lin([.5,.45,.4]),th)*mix(one,mix(lin([.42,.37,.3]),lin([.33,.36,.27])*np.ones((*X.shape,3)),mold),dm)*(1+(m*2-1)*.11)[...,None]; WE=np.stack([up(wea[...,k]) for k in range(3)],-1); f=peel(*P,SC); L=up(f)
d=L-np.where(zs>BAND,TH,TD)[:,None]; aa=.008; mw=.014*(.45+1.1*up(v3(2.3,3.3))); un=ss(-aa,aa,d); br=ss(mw-aa,mw+aa,d); lip=np.clip(ss(-.022,-.004,d)-un,0,1); np.savez(f"{D}/house/{n}_old.npz",a=np.stack([un,br,un*0],-1).astype("f4"),w=(WE*(1-.2*lip)[...,None]).astype("f4"),h=np.zeros((2,2),"f4"),box=[U0,U1,Z0,Z1])
F=f+(fbm(X*9,Z*9,5.)-.5)*.035*SC/1.23; gx,gz=np.meshgrid(us,zs)
def cell(c,sd):
    J=np.random.default_rng(sd).random((int((Z1-Z0)/c)+6,int((U1-U0)/c)+6,2)); bx,bz=U0-2*c,Z0-2*c; i=((gx-bx)/c).astype(int); j=((gz-bz)/c).astype(int); d1=np.full(gx.shape,9.,"f4"); px=np.zeros(gx.shape,"f4"); pz=px.copy()
    for q in(-1,0,1):
        for p in(-1,0,1): o=J[j+q,i+p]; cx=bx+(i+p+o[...,0])*c; cz=bz+(j+q+o[...,1])*c; r=np.hypot(gx-cx,gz-cz).astype("f4"); k=r<d1; d1=np.where(k,r,d1); px=np.where(k,cx,px); pz=np.where(k,cz,pz)
    return at(F,px,pz)
k=SC/1.23; CUT=(TH+(TD-TH)*np.clip((BAND+.02-zs)/.22,0,1))[:,None]; l=up(F); c1,c2=cell(.045,1),cell(.016,2); gr=up(fbm(X*40,Z*40,9.)-.5)*.012; s=.004; un=ss(-s,s,.45*c1+.3*c2+.25*l+gr-CUT+.010*k); br=ss(-s,s,.55*c1+.15*c2+.3*l+gr-CUT-.012*k)*un
crack=np.zeros(gx.shape,"f4"); r=np.random.default_rng(7); gzv,gxv=np.gradient(f); thr=np.where(Z>BAND,TH,TD); jj,ii=np.where(np.abs(f-thr+.012*k)<.004); N=int((U1-U0)*(Z1-Z0)/2.2)
for c in r.permutation(len(jj))[:N]:
    j,i=jj[c],ii[c]; an=math.atan2(-gzv[j,i],-gxv[j,i])+r.normal(0,.5); x,z=a[i],b[j]; tr=an; q=[(x,z)]; ln=int(r.uniform(.18,.6)/.02)
    for _ in range(ln): tr+=r.normal(0,.2)+(an-tr)*.12; e=tr+r.normal(0,.42); q.append((q[-1][0]+math.cos(e)*.02,q[-1][1]+math.sin(e)*.02))
    for o in range(ln):
        (ax_,az),(bx,bz)=q[o],q[o+1]; w=.0022*(1-o/ln)+.0008; i0,i1=int((min(ax_,bx)-.008-U0)*R),int((max(ax_,bx)+.008-U0)*R)+1; j0,j1=int((min(az,bz)-.008-Z0)*R),int((max(az,bz)+.008-Z0)*R)+1
        if i0<0 or j0<0 or i1>W or j1>H: continue
        A,B=gx[j0:j1,i0:i1],gz[j0:j1,i0:i1]; vx,vz=bx-ax_,bz-az; tt=np.clip(((A-ax_)*vx+(B-az)*vz)/(vx*vx+vz*vz),0,1); crack[j0:j1,i0:i1]=np.maximum(crack[j0:j1,i0:i1],1-ss(w*.5,w*.5+.002,np.hypot(A-ax_-tt*vx,B-az-tt*vz)))
crack*=(1-un)*.8; he=-.004*un-.009*br-.0015*crack
def blur(q,n):
    for x in(0,1): c=np.cumsum(np.concatenate([np.repeat(np.take(q,[0],x),n+1,x),q,np.repeat(np.take(q,[-1],x),n,x)],x),x,dtype="f8"); q=(np.take(c,range(2*n+1,c.shape[x]),x)-np.take(c,range(0,c.shape[x]-2*n-1),x))/(2*n+1)
    return q
sh=(1-np.clip((np.roll(blur(he,4),-2,0)-he)/.009,0,1)*.62)*(1-.75*crack); np.savez(f"{D}/house/{n}_new.npz",a=np.stack([un,br,crack],-1).astype("f4"),w=(WE*sh[...,None]).astype("f4"),h=he.astype("f4"),box=[U0,U1,Z0,Z1]); print(n,W,H,"brick share old/new %.3f %.3f"%(float(ss(mw-aa,mw+aa,d).mean()),float(br.mean())),"cracks",N)
