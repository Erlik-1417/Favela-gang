# materials of the two gates, used by look_lane_fix.py
def fixmat(k):
    m=bpy.data.materials.new('f_'+k); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; b=N['Principled BSDF']; geo=N.new('ShaderNodeNewGeometry').outputs['Position']; uv=N.new('ShaderNodeUVMap'); uv.uv_map='UV'
    def noise(sc_,det=6,ro=.6,st=(1,1,1)): mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; K(geo,mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; K(mp.outputs[0],n.inputs[0]); return n.outputs[0]
    def rng(v,a,c,lo=0.,hi=1.): n=N.new('ShaderNodeMapRange'); K(v,n.inputs[0]); [setattr(n.inputs[j+1],'default_value',x) for j,x in enumerate((a,c,lo,hi))]; return n.outputs[0]
    def mix(f,a,c,mode='MIX'):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for s_,v in((0,f),(6,a),(7,c)):
            if isinstance(v,(tuple,float,int)): n.inputs[s_].default_value=v if s_==0 else (*v[:3],1)
            else: K(v,n.inputs[s_])
        return n.outputs[2]
    def add_(a,c,op='ADD'):
        n=N.new('ShaderNodeMath'); n.operation=op
        for j,v in enumerate((a,c)): (K(v,n.inputs[j]) if not isinstance(v,(int,float)) else setattr(n.inputs[j],'default_value',v))
        return n.outputs[0]
    z=N.new('ShaderNodeSeparateXYZ'); K(geo,z.inputs[0]); z=z.outputs[2]
    rust=mix(rng(noise(24,8,.7),.35,.65),(.085,.028,.012),(.25,.095,.035)); ht=None; b.inputs['Roughness'].default_value=.8
    if k in('Gate_Blue','Gate_Primer'):
        c=(.17,.27,.30) if k=='Gate_Blue' else (.30,.15,.105)
        base=mix(rng(noise(1.6,6,.6),.38,.68),c,tuple(x*1.45+.03 for x in c)); base=mix(rng(noise(5,6,.65,(1,1,.06)),.52,.78,0,.6),base,tuple(x*.45 for x in c))      # sun-bleached, rain streaks
        q=add_(noise(7,10,.70),rng(z,2.85,3.35,.115,0.)); worn=rng(q,.605,.618); streak=add_(rng(noise(9,7,.7,(1,1,.05)),.60,.72,0,.75),rng(z,2.9,4.6,1,.25),'MULTIPLY'); base=mix(streak,base,(.20,.085,.04)); base=mix(worn,base,rust); K(rng(worn,0,1,.55,.92),b.inputs['Roughness']); ht=add_(1,worn,'SUBTRACT')
    elif k=='Gate_Rust': base=mix(rng(noise(9,7,.7),.52,.58,0,.8),rust,(.055,.05,.05))
    elif k in('Gate_Bolt','Gate_Chain','Gate_Lock'): base=mix(rng(noise(60,5,.6),.45,.62),(.33,.32,.30) if k!='Gate_Lock' else (.42,.31,.12),(.13,.07,.04)); b.inputs['Metallic'].default_value=.75; b.inputs['Roughness'].default_value=.45
    elif k=='Gate_Sheet': base=mix(rng(noise(3,6,.6),.35,.7),(.30,.30,.29),(.42,.42,.40)); q=add_(noise(6,9,.7),rng(z,4.15,4.55,.12,0.)); base=mix(rng(q,.56,.62),base,rust); base=mix(rng(noise(8,6,.7,(1,1,.05)),.58,.75,0,.6),base,(.17,.08,.045)); b.inputs['Metallic'].default_value=.25; b.inputs['Roughness'].default_value=.6
    elif k.startswith('Plank'):
        t=N.new('ShaderNodeTexImage'); t.image=img('T_WoodWeathered_BaseColor'); mp=N.new('ShaderNodeMapping'); j=int(k[-1]); mp.inputs['Scale'].default_value=(1/.9,1/.9,1); mp.inputs['Location'].default_value=(.23*j,.37*j,0); K(uv.outputs[0],mp.inputs[0]); K(mp.outputs[0],t.inputs[0])
        base=mix(1.,t.outputs[0],((.98,.88,.76),(.72,.62,.52),(.60,.55,.50),(.84,.72,.56))[j],'MULTIPLY'); grain=noise(26,8,.7,(1,1,.045)); base=mix(rng(grain,.42,.66,0,.65),base,(.075,.055,.042)); base=mix(rng(noise(4,5,.6,(1,1,.2)),.5,.72,0,.45),base,(.30,.285,.265))
        if j==1: base=mix(rng(noise(6,8,.7,(1,1,.25)),.50,.53),base,(.20,.31,.30))      # one board still carries old paint
        base=mix(rng(z,4.12,4.5,.75,0.),base,(.05,.042,.03)); ht=grain; b.inputs['Roughness'].default_value=.95
    elif k=='Step_Conc':
        def bx(f,sz,nc=False): mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/sz,)*3; K(geo,mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=img(f,nc); t.projection='BOX'; t.projection_blend=.25; K(mp.outputs[0],t.inputs[0]); return t.outputs[0]
        base=mix(1.,(.80,.76,.68),bx('T_ConcreteCast_BaseColor',1.3),'MULTIPLY'); base=mix(rng(noise(5,8,.65),.48,.66,0,.6),base,(.19,.17,.145)); base=mix(rng(noise(45,3,.6),.60,.72,0,.35),base,(.09,.08,.07)); base=mix(rng(z,5.70,5.84,.45,0.),base,(.11,.095,.075)); ht=noise(38,8,.7); b.inputs['Roughness'].default_value=.93
    else: base=mix(.0,(.012,.011,.010),(.012,.011,.010))
    K(base,b.inputs['Base Color'])
    if ht is not None: bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; bp.inputs['Strength'].default_value=.7; K(ht,bp.inputs['Height']); K(bp.outputs[0],b.inputs['Normal'])
    return m
for o in list(sc.objects):
    if o.type=='MESH' and (o.name.startswith('Plank_') or o.name in('Step_Conc','Gate_Blue','Gate_Primer','Gate_Rust','Gate_Bolt','Gate_Chain','Gate_Lock','Gate_Sheet','Gate_Back')): o.data.materials.clear(); o.data.materials.append(fixmat(o.name))
