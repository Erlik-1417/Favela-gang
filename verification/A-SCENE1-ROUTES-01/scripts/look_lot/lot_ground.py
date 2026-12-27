# ground of the lot: bare earth in the approved outline with a ragged edge, broken concrete around it; signs and glass
def LOTGROUND():
    X0,X1,Y0,Y1,PX=30.4,50.6,28.2,44.2,.0125; W_,H_=round((X1-X0)/PX),round((Y1-Y0)/PX); xx,yy=np.meshgrid(X0+(np.arange(W_)+.5)*PX,Y0+(np.arange(H_)+.5)*PX)
    def vn(cell,seed):      # smooth value noise, -1..1
        g=np.random.default_rng(seed).uniform(-1,1,(int((Y1-Y0)/cell)+4,int((X1-X0)/cell)+4)); u,v=(xx-X0)/cell,(yy-Y0)/cell; i,j=u.astype(int),v.astype(int); u,v=u-i,v-j; u=u*u*(3-2*u); v=v*v*(3-2*v)
        return (g[j,i]*(1-u)+g[j,i+1]*u)*(1-v)+(g[j+1,i]*(1-u)+g[j+1,i+1]*u)*v
    fb=lambda c,s,o=4:sum(vn(c/2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
    def sd(P,x,y):
        d=np.full(x.shape,9e9); ins=np.zeros(x.shape,bool)
        for (a,b),(c,e) in zip(P,P[1:]+P[:1]):
            t=np.clip(((x-a)*(c-a)+(y-b)*(e-b))/((c-a)**2+(e-b)**2),0,1); d=np.minimum(d,np.hypot(x-a-t*(c-a),y-b-t*(e-b))); k=(b>y)!=(e>y); ins^=k&(x<(c-a)*(y-b)/((e-b) if e!=b else 1e-9)+a)
        return np.where(ins,d,-d)
    s_=sd(LOT_,xx,yy); q=s_+.20*fb(1.3,1)+.09*fb(.35,9)+.03*fb(.08,20,2); q=np.where((s_>-1.7)&(s_<0),np.maximum(q,(fb(.7,31)-.42+s_*.12)*1.2),q); earth=np.clip(q/.03+.5,0,1)
    r=np.random.default_rng(4); C=np.stack([r.uniform(X0,X1,30),r.uniform(Y0,Y1,30)],1); wx,wy=xx+.35*fb(1.1,41),yy+.35*fb(1.1,51); d1=np.full(xx.shape,9e9); d2=d1.copy(); tone=np.zeros(xx.shape); tv=r.uniform(-1,1,30)
    for (a,b),t in zip(C,tv): d=np.hypot(wx-a,(wy-b)*1.2); k=d<d1; d2=np.where(k,d1,np.minimum(d2,d)); tone=np.where(k,t,tone); d1=np.where(k,d,d1)
    seam=np.clip(1-(d2-d1)/(.011+.009*fb(.5,61)),0,1)*np.clip(fb(1.4,71)*4+.5,0,1)
    seam*=np.clip(fb(.45,72)*5+.55,0,1); tone=tone*.55      # repairs: each one another batch of cement, another age
    for a,b,rx,ry,an,t in((32.6,37.6,1.15,.62,.25,.95),(34.9,36.9,.75,1.05,-.2,-.9),(37.2,38.3,1.5,.55,.08,.7),(39.6,36.2,.7,.6,.5,-1.),(41.9,38.9,1.2,.8,-.3,.9),(44.4,36.6,.75,1.25,.1,-.8),(44.0,41.2,1.3,.6,.2,.75),(37.6,40.0,.9,.38,.0,-.75),(32.3,33.0,.6,1.1,.1,.85),(32.2,30.6,.7,.6,.3,-.7),(43.6,33.6,.9,.55,.6,.8),(47.5,40.4,1.1,.7,.1,-.8),(34.0,38.7,.7,.34,.1,-.95)):
        ca,sa=math.cos(an),math.sin(an); u_=(xx-a)*ca+(yy-b)*sa+.10*fb(.6,int(a*10)); v_=-(xx-a)*sa+(yy-b)*ca+.10*fb(.6,int(b*10)+7); e=1-np.maximum(np.abs(u_)/rx,np.abs(v_)/ry); e=(e*min(rx,ry)+.035*fb(.16,int(a*7),3))/.018; k=np.clip(e+.5,0,1); tone=tone*(1-k)+t*k; seam=np.maximum(seam*(1-k),np.clip(1.3-np.abs(e)*.55,0,1)*np.clip(fb(.5,int(a*3))*3+.6,0,1))
    dust=np.clip(np.exp(np.minimum(s_,0)/.55)*(1.0+.9*fb(.6,81))-.18,0,1)*(1-earth); lip=.55*np.clip(1-np.abs(q+.02)/.025,0,1)*np.clip(fb(.4,77)*3+.6,0,1)
    im=bpy.data.images.new('lotmask',W_,H_,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.stack([earth,tone*.5+.5,np.maximum(np.clip(seam*1.6-.75,0,1)*.42,lip),dust],-1).astype('f4').ravel()); im.pack(); print('LOT m2 bare earth %.1f'%(earth.sum()*PX*PX))
    V=np.concatenate(TERL).astype('f4'); lo,hi=V.min(1),V.max(1); V=V[(hi[:,0]>X0-1)&(lo[:,0]<X1+1)&(hi[:,1]>Y0-1)&(lo[:,1]<Y1+1)]; B=BVHTree.FromPolygons([tuple(map(float,p)) for p in V.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(V))])
    st=.04; gx=np.arange(X0,X1,st); gy=np.arange(Y0,Y1,st); GX,GY=np.meshgrid(gx,gy); cx=np.arange(X0,X1+.3,.25); cy=np.arange(Y0,Y1+.3,.25); Z=np.array([[max(3.2+max(0,min(y,43.6)-38)*.0625,(h[0].z if (h:=B.ray_cast(Vector((x,y,6)),Vector((0,0,-1)),9))[0] else 0)) if x<46.4 else (h[0].z if (h:=B.ray_cast(Vector((x,y,6)),Vector((0,0,-1)),9))[0] else 3.2) for x in cx] for y in cy])
    u,v=(GX-X0)/.25,(GY-Y0)/.25; i,j=u.astype(int),v.astype(int); u,v=u-i,v-j; z=(Z[j,i]*(1-u)+Z[j,i+1]*u)*(1-v)+(Z[j+1,i]*(1-u)+Z[j+1,i+1]*u)*v
    pj,pi=np.clip(((GY-Y0)/PX).astype(int),0,H_-1),np.clip(((GX-X0)/PX).astype(int),0,W_-1); z=z+.028-.018*earth[pj,pi]+.006*fb(.5,91)[pj,pi]*(1+earth[pj,pi])
    z=z-.045*np.clip((31.35-GX)/.3,0,1)*(GY>36.7); k=sd(OPEN_,GX,GY)>-.02; k=k[:-1,:-1]&k[1:,1:]; idx=np.arange(GX.size).reshape(GX.shape); Q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1)[k]
    me=bpy.data.meshes.new('lot'); P=np.stack([GX,GY,z],-1).reshape(-1,3).astype('f4'); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index',Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(len(Q))*4); me.polygons.foreach_set('loop_total',np.full(len(Q),4)); me.update(); me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool)); ob=bpy.data.objects.new('lot',me); sc.collection.objects.link(ob)
    m,N,L,nz,rng,mix,geo=tools('lot'); b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=im; t.extension='EXTEND'; mp=N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-X0/(X1-X0),-Y0/(Y1-Y0),0); mp.inputs['Scale'].default_value=(1/(X1-X0),1/(Y1-Y0),1); L(geo,mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); se=N.new('ShaderNodeSeparateColor'); L(t.outputs[0],se.inputs[0]); E_,T_,S_=se.outputs; D_=t.outputs[1]
    def tx(f,sz): q=N.new('ShaderNodeTexImage'); q.image=img(f); q_=N.new('ShaderNodeMapping'); q_.inputs['Scale'].default_value=(1/sz,)*3; q_.inputs['Rotation'].default_value=(0,0,.4); L(geo,q_.inputs[0]); L(q_.outputs[0],q.inputs[0]); return q.outputs[0]
    con=mix(1.,(.84,.79,.70),tx('T_ConcreteCast_BaseColor',2.3),'MULTIPLY'); con=mix(rng(T_,.0,.5,.72,0),con,(.17,.15,.125)); con=mix(rng(T_,.5,1,0,.55),con,(.44,.41,.35)); con=mix(rng(nz(1.7,9,.72),.545,.575,0,.6),con,mix(rng(nz(70,3,.6),.42,.6),(.10,.088,.072),(.33,.29,.235))); con=mix(rng(nz(.9,8),.50,.66,0,.65),con,(.13,.115,.095)); con=mix(rng(nz(3.1,8,.7),.55,.62,0,.45),con,(.36,.335,.29)); con=mix(rng(nz(55,3),.58,.72,0,.4),con,(.08,.07,.06)); con=mix(S_,con,(.055,.045,.035))
    ear=mix(1.,(1.36,1.0,.74),tx('T_DirtGround_BaseColor',2.1),'MULTIPLY'); ear=mix(rng(nz(.7,7),.42,.66,0,.65),ear,(.31,.205,.125)); ear=mix(rng(nz(2.2,8,.7),.55,.68,0,.6),ear,(.105,.058,.034)); ear=mix(rng(nz(42,4),.60,.70,0,.55),ear,(.36,.27,.19)); ear=mix(rng(nz(90,2),.58,.70,0,.4),ear,(.07,.045,.03))
    base=mix(rng(D_,0,1,0,.72),con,ear); base=mix(E_,base,ear); ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.35; base=mix(rng(ao.outputs['AO'],.95,.45,0,.6),base,(.10,.07,.05)); L(base,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95
    h1=nz(38,8,.7); h2=nz(7,6,.6); ma=N.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; L(h2,ma.inputs[0]); ma.inputs[1].default_value=2.2; L(h1,ma.inputs[2]); mb=N.new('ShaderNodeMath'); mb.operation='MULTIPLY_ADD'; L(E_,mb.inputs[0]); mb.inputs[1].default_value=-3.; L(ma.outputs[0],mb.inputs[2]); bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.007; bp.inputs['Strength'].default_value=.75; L(mb.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); me.materials.append(m)
    l=bpy.data.lights.new('shop','AREA'); l.energy=52; l.size=2.6; l.color=(1,.90,.74); o=bpy.data.objects.new('shop',l); o.location=(27.6,34.2,6.5); sc.collection.objects.link(o)
def tools(n):
    m=bpy.data.materials.new('l_'+n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links.new; geo=N.new('ShaderNodeNewGeometry').outputs['Position']
    def nz(s,d=6,ro=.6,st=(1,1,1)): mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; L(geo,mp.inputs[0]); q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=ro; L(mp.outputs[0],q.inputs[0]); return q.outputs[0]
    def rng(v,a,c,lo=0.,hi=1.): q=N.new('ShaderNodeMapRange'); L(v,q.inputs[0]); [setattr(q.inputs[j+1],'default_value',x) for j,x in enumerate((a,c,lo,hi))]; return q.outputs[0]
    def mix(f,a,c,mode='MIX'):
        q=N.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=mode
        for s_,v in((0,f),(6,a),(7,c)):
            if isinstance(v,(tuple,float,int)): q.inputs[s_].default_value=v if s_==0 else (*v[:3],1)
            else: L(v,q.inputs[s_])
        return q.outputs[2]
    return m,N,L,nz,rng,mix,geo
def LOTMATS():
    for k,c,w in(('SignRed',(.50,.07,.045),.60),('SignBlue',(.07,.14,.34),.60),('PaintLine',(.75,.72,.64),.575),('BoardRed',(.50,.07,.045),.62),('BoardBlue',(.07,.14,.34),.62),('PaintBand',(.07,.14,.34),.58)):      # brush paint, worn through
        if k not in bpy.data.objects: continue
        m,N,L,nz,rng,mix,geo=tools(k); b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.85; L(mix(rng(nz(2.5,6),.4,.7,0,.5),c,tuple(x*.7+.12 for x in c)),b.inputs['Base Color']); a_=rng(nz(13,9,.72),w,w+.02,1,0); q_=N.new('ShaderNodeMath'); q_.operation='MULTIPLY_ADD'; L(nz(9,3,.6),q_.inputs[0]); q_.inputs[1].default_value=.05; L(nz(.85,9,.62),q_.inputs[2]); on=N.new('ShaderNodeMath'); on.operation='MULTIPLY'; L(a_,on.inputs[0]); L(rng(q_.outputs[0],.633,.635,1,0),on.inputs[1]) if k[0]!='B' and k!='PaintLine' else setattr(on.inputs[1],'default_value',1); L(on.outputs[0],b.inputs['Alpha']); o=bpy.data.objects[k]; o.data.materials.clear(); o.data.materials.append(m)
    m,N,L,nz,rng,mix,geo=tools('pane'); b=N['Principled BSDF']; b.inputs['Alpha'].default_value=.16; b.inputs['Roughness'].default_value=.05; b.inputs['Base Color'].default_value=(.5,.55,.55,1); o=bpy.data.objects['PaneClear']; o.data.materials.clear(); o.data.materials.append(m)
    for k,c in(('SignBoard',(.72,.66,.50)),('Glass_Brown',(.10,.045,.015))): m,N,L,nz,rng,mix,geo=tools(k); b=N['Principled BSDF']; L(mix(rng(nz(6,7,.7),.5,.75,0,.6),c,tuple(x*.5 for x in c)),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8 if k=='SignBoard' else .25; o=bpy.data.objects[k]; o.data.materials.clear(); o.data.materials.append(m)
