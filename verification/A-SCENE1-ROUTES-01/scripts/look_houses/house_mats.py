# materials that the older drawings do not have
def remat(k,fn):
    if k in bpy.data.objects: m,N,L,nz,rng,mix,geo=tools(k); fn(N['Principled BSDF'],N,L,nz,rng,mix,geo); o=bpy.data.objects[k]; o.data.materials.clear(); o.data.materials.append(m)
_g=open(HERE_+'../look_lot/lot_ground.py',encoding='utf8').read(); exec(_g[_g.index('def tools(n):'):_g.index('def LOTMATS():')])
def _corr(b,N,L,nz,rng,mix,geo): L(mix(rng(nz(9,4),.35,.7,0,.35),mix(rng(nz(1.5,8,.68),.50,.62,0,.9),mix(rng(nz(.6),.35,.7),(.36,.36,.35),(.24,.245,.25)),mix(rng(nz(14,6,.7),.4,.6),(.20,.075,.035),(.30,.13,.06))),(.12,.10,.09)),b.inputs['Base Color']); b.inputs['Metallic'].default_value=.25; b.inputs['Roughness'].default_value=.62
remat('Corrugated',_corr)
# light and far hill closer to the delivered Unity scene (compared by eye with captures/lot_north.jpg and lot_east.jpg)
_l=bpy.data.lights['s']; _l.energy=7.; _l.color=(1,.70,.42); _w=sc.world.node_tree.nodes['Background']; _w.inputs[0].default_value=(.50,.56,.68,1); _w.inputs[1].default_value=.52; b2.inputs[0].default_value=(.15,.27,.46,1); b2.inputs[1].default_value=.42
for _k,_c in dict(Brick=(.125,.036,.018),Concrete=(.115,.092,.065),Coral=(.155,.055,.030),Ochre=(.18,.098,.038),OffWhite=(.19,.145,.09),Turquoise=(.085,.11,.085)).items():
    remat('BKD_Wall_'+_k,lambda b,N,L,nz,rng,mix,geo,c=_c: L(mix(rng(nz(.5),.35,.7),c,tuple(x*.7 for x in c)),b.inputs['Base Color']))
for _k,_c in(('M_BKD_FarRidge',(.36,.30,.22)),('M_BKD_Hill_Green',(.10,.13,.04)),('M_BKD_Laje',(.30,.26,.21)),('M_BKD_Hill_Earth',(.26,.16,.09))): remat(_k,lambda b,N,L,nz,rng,mix,geo,c=_c: L(mix(rng(nz(.5),.35,.7),c,tuple(x*.75 for x in c)),b.inputs['Base Color']))
_flat=lambda c,r=.75,k=.7,sp=5.: (lambda b,N,L,nz,rng,mix,geo:(L(mix(rng(nz(sp,6,.65),.42,.7,0,.75),c,tuple(x*k for x in c)),b.inputs['Base Color']),setattr(b.inputs['Roughness'],'default_value',r)))
for _i,_c in enumerate(((.42,.17,.075),(.36,.13,.055),(.47,.23,.115),(.22,.095,.055))): remat('RoofTile_%d'%_i,lambda b,N,L,nz,rng,mix,geo,c=_c: L(mix(rng(nz(2.6,8,.7),.52,.62,0,.65),mix(rng(nz(11,5),.4,.65),c,tuple(x*.62 for x in c)),(.055,.05,.04)),b.inputs['Base Color']))
remat('Fibre',lambda b,N,L,nz,rng,mix,geo: L(mix(rng(nz(1.2,8,.7),.44,.62,0,.85),mix(rng(nz(9,5),.4,.65),(.36,.35,.33),(.27,.265,.25)),(.085,.08,.07)),b.inputs['Base Color']))
remat('Corrugated_New',lambda b,N,L,nz,rng,mix,geo:(L(mix(rng(nz(2.,8,.7),.56,.66,0,.7),(.42,.43,.43),(.26,.12,.06)),b.inputs['Base Color']),setattr(b.inputs['Metallic'],'default_value',.4),setattr(b.inputs['Roughness'],'default_value',.5)))
def _garage_mat(c): 
    def fn(b,N,L,nz,rng,mix,geo): rust=mix(rng(nz(24,8,.7),.35,.65),(.085,.028,.012),(.25,.095,.035)); x=mix(rng(nz(1.6,6),.38,.68),c,tuple(v*1.35+.02 for v in c)); x=mix(rng(nz(5,6,.65,(1,1,.06)),.52,.78,0,.6),x,tuple(v*.45 for v in c)); L(mix(rng(nz(6,10,.7),.605,.62),x,rust),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.65
    return fn
remat('Gate_Garage',_garage_mat((.10,.20,.17))); remat('Gate_Green',_garage_mat((.07,.20,.13))); remat('Rail_White',_garage_mat((.55,.53,.48))); remat('Rail_Rust',_garage_mat((.15,.07,.04)))
remat('Cobogo',lambda b,N,L,nz,rng,mix,geo: L(mix(rng(nz(2.4,8,.7),.45,.68,0,.7),(.50,.46,.39),(.17,.15,.12)),b.inputs['Base Color']))
def _glassf(b,N,L,nz,rng,mix,geo): b.inputs['Base Color'].default_value=(.13,.165,.16,1); b.inputs['Roughness'].default_value=.35
remat('Glass_Frost',_glassf)
def _sign(b,N,L,nz,rng,mix,geo): L(mix(rng(nz(5),.4,.7),(.70,.67,.58),(.45,.42,.36)),b.inputs['Base Color']); L(rng(nz(14,9,.72),.60,.62,1,0),b.inputs['Alpha'])
remat('SignPaint',_sign)
for _k,_c,_r in(('AC_White',(.62,.60,.54),.5),('AC_Fan',(.05,.05,.05),.7),('Dish_Grey',(.42,.42,.41),.5),('Tank_Black',(.03,.032,.035),.45),('Tyre',(.022,.022,.022),.9),('Leaf_A',(.10,.22,.055),.6),('Leaf_B',(.075,.17,.04),.6),('Leaf_C',(.13,.25,.06),.6),('Flower',(.62,.05,.12),.6),('Pot_Clay',(.40,.17,.09),.85),('Pot_White',(.58,.56,.50),.7),('Can_Red',(.45,.06,.04),.5),('Can_Blue',(.07,.16,.38),.5),('Hill_Soil',(.05,.03,.02),1.),('Tarp_Blue',(.035,.11,.30),.55),('Plastic_White',(.66,.65,.60),.45),('Plastic_Blue',(.05,.14,.42),.45),('Cloth_Green',(.12,.30,.16),.95),('Cloth_Pink',(.66,.30,.32),.95),('Cloth_Navy',(.05,.075,.17),.95)): remat(_k,_flat(_c,_r))
