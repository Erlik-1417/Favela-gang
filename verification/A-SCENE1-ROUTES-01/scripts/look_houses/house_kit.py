# parts for house_parts.py: window and door types, grilles, roofs, add-ons. Frame of a wall: s along it, n outward, z up. All sizes are assumptions of the director.
RG=np.random.default_rng(29); UP=np.array([0,0,1.])
HB=HBOX=[]                                   # what stands out from a wall: (house, thing, s0, s1, depth, z0) for the checks
def tri(m,a,b,c,d): add(m,[(a,b,c),(a,c,d)])
def out(kind,f,s0,s1,d,z0): HBOX.append((HN[0],kind,f.w((s0+s1)/2,d,z0).round(2).tolist(),round(s1-s0,2),round(d,2),round(z0,2)))
def reveal(f,o,m,R=-.16):
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']
    for s,t in((a-.001,a+.001),(b-.001,b+.001)): f.box(m,s,t,R,0,c,d)
    f.box(m,a,b,R,0,d-.001,d+.001); f.box(m,a,b,R,0,c-.001,c+.001)
def surround(f,o,m,w=.09,door=False):
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; lo=c-(0 if door else w)
    for q in((a-w,a,lo,d+w),(b,b+w,lo,d+w),(a,b,d,d+w)): f.box(m,q[0],q[1],-.01,.014,q[2],q[3])
def frame(f,m,a,b,c,d,n0,n1,e=.045):
    for q in((a,a+e,c,d),(b-e,b,c,d),(a+e,b-e,c,c+e),(a+e,b-e,d-e,d)): f.box(m,q[0],q[1],n0,n1,q[2],q[3])
def sill(f,o,w=.06,d=.06): f.box('Concrete_Sill',o['s0']-w,o['s1']+w,-.1,d,o['z0']-.05,o['z0'])
def curtain(f,a,b,c,d,m,n=-.137):
    x=a
    while x<b-.01: w=min(.07,b-x); f.box(m,x,x+w,n-.004,n+.008*(int((x-a)/.07)%2),c,d); x+=w
def bar(f,m,s0,z0,s1,z1,n,r=.007): rod(m,f.w(s0,n,z0),f.w(s1,n,z1),r,5)
def grille(f,o,kind,m='Grille',n=.02):
    a,b,c,d=o['s0']-.02,o['s1']+.02,o['z0']-.02,o['z1']+.02; k=max(3,round((b-a)/.12))
    if kind=='box':                          # stands out like a basket
        N=.17; out('grille',f,a,b,N,c)
        for i in range(k+1): x=a+(b-a)*i/k; bar(f,m,x,c,x,d,N)
        for z in(c,(c+d)/2,d): bar(f,m,a,z,b,z,N,.009); [rod(m,f.w(s,0,z),f.w(s,N,z),.009,5) for s in(a,b)]
        for s in(a,b): bar(f,m,s,c,s,d,N/2)
        return
    frame(f,m,a,b,c,d,n-.008,n+.008,.018)
    if kind=='v': [bar(f,m,a+(b-a)*i/k,c,a+(b-a)*i/k,d,n) for i in range(1,k)]; bar(f,m,a,(c+d)/2,b,(c+d)/2,n)
    if kind=='h':
        q=max(3,round((d-c)/.13)); [bar(f,m,a,c+(d-c)*i/q,b,c+(d-c)*i/q,n) for i in range(1,q)]; bar(f,m,(a+b)/2,c,(a+b)/2,d,n)
    if kind=='dia':                          # lozenges
        p=.20; i=-int((d-c)/p)-1
        while a+i*p<b:
            for sg in(1,-1):
                x0,z0=a+i*p,(c if sg>0 else d); L=d-c; x1,z1=x0+L,z0+sg*L; t0,t1=max(0,(a-x0)/L),min(1,(b-x0)/L)
                if t1>t0+.02: bar(f,m,x0+t0*L,z0+sg*t0*L,x0+t1*L,z0+sg*t1*L,n,.006)
            i+=1
    if kind=='sun':                          # rays from the middle of the foot
        mid=(a+b)/2; [bar(f,m,mid+.16*math.cos(t),c+.16*math.sin(t),*(lambda R:(mid+R*math.cos(t),c+R*math.sin(t)))(min((b-a)/2/max(abs(math.cos(t)),1e-6),(d-c)/max(math.sin(t),1e-6))),n) for t in np.linspace(.22,math.pi-.22,9)]
        P=[(mid+.16*math.cos(t),c+.16*math.sin(t)) for t in np.linspace(0,math.pi,9)]; [bar(f,m,*p,*q,n) for p,q in zip(P,P[1:])]
TY={}
def ty(fn): TY[fn.__name__[1:]]=fn; return fn
@ty
def _slide(f,o,wm):                          # wide sliding window, aluminium
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o.get('fr','Frame_Alu'); k=o.get('n',2 if b-a<1.3 else 3 if b-a<1.75 else 4); w=(b-a)/k; f.quad('Glass',a,b,c,d,-.145)
    if o.get('cu'): x0=a+(b-a)*o.get('c0',0); x1=a+(b-a)*o.get('c1',.45); curtain(f,x0,x1,c+.03,d-.03,o['cu'])
    frame(f,m,a,b,c,d,-.15,-.07,.035)
    for i in range(k): n=-.125 if i%2 else -.10; frame(f,m,a+w*i,a+w*(i+1),c+.03,d-.03,n,n+.022,.035)
    sill(f,o)
@ty
def _pane(f,o,wm):                           # one fixed pane or a casement
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; f.quad('Glass',a,b,c,d,-.13); frame(f,o.get('fr','Frame_Wood'),a,b,c,d,-.13,-.07,.06)
    if d-c>1.: f.box(o.get('fr','Frame_Wood'),a,b,-.13,-.075,d-.32,d-.28)
    if o.get('cu'): curtain(f,a+.05,b-.05,c+.05,c+(d-c)*.62,o['cu'],-.12)
    sill(f,o)
@ty
def _basc(f,o,wm):                           # narrow tilting panes, as in kitchens and bathrooms
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o.get('fr','Frame_Alu'); f.quad('Black',a,b,c,d,-.15); k=max(1,round((b-a)/.55)); w=(b-a)/k; r=max(3,round((d-c)/.145)); h=(d-c-.05)/r
    for i in range(k):
        frame(f,m,a+w*i,a+w*(i+1),c,d,-.11,-.05,.028)
        for j in range(r): z=c+.025+h*j; p=[f.w(a+w*i+.03,-.045,z),f.w(a+w*(i+1)-.03,-.045,z),f.w(a+w*(i+1)-.03,-.11,z+h*1.05),f.w(a+w*i+.03,-.11,z+h*1.05)]; tri('Glass_Frost',*p); bar(f,m,a+w*i+.03,z,a+w*(i+1)-.03,z,-.045,.007)
    sill(f,o,.03,.03)
def leaf(f,m,a,b,c,d,n,t=.03,z=True):       # plank leaf with two battens
    k=max(2,round((b-a)/.14)); w=(b-a)/k
    for i in range(k): f.box(m,a+w*i+.004,a+w*(i+1)-.004,n,n+t+.002*(i%2),c,d)
    for q in((c+.12*(d-c)),(c+.78*(d-c))): f.box(m,a+.02,b-.02,n+t,n+t+.022,q,q+.08)
@ty
def _wood(f,o,wm):                           # solid wooden shutters: open to the wall, one open, or closed
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o.get('sm','Shutter_Green'); w=(b-a)/2; op=o.get('op',2); f.quad('Glass',a,b,c,d,-.14); frame(f,'Frame_Wood',a,b,c,d,-.14,-.06,.05); f.box('Frame_Wood',(a+b)/2-.03,(a+b)/2+.03,-.14,-.07,c,d); f.box('Frame_Wood',a,b,-.14,-.08,(c+d)/2-.02,(c+d)/2+.02)
    if o.get('cu'): curtain(f,a+.05,b-.05,c+.05,d-.05,o['cu'],-.13)
    leaf(f,m,*((a-w,a) if op>=1 else (a,a+w)),c,d,.012 if op>=1 else -.05); leaf(f,m,*((b,b+w) if op>=2 else (b-w,b)),c,d,.012 if op>=2 else -.05); sill(f,o,.05)
@ty
def _flap(f,o,wm):                           # one wooden flap, hinged at the top, propped up with a stick
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; f.quad('Black',a,b,c,d,-.15); frame(f,'Frame_Wood',a,b,c,d,-.12,-.02,.05); L=d-c; an=math.radians(o.get('an',58)); k=max(3,round((b-a)/.16)); w=(b-a+.06)/k; e=lambda s,t,q:f.w(s,.02+t*math.sin(an)+q*math.cos(an),d+.02-t*math.cos(an)+q*math.sin(an)); out('flap',f,a,b,L*math.sin(an),d-L*math.cos(an))
    for i in range(k):
        x0,x1=a-.03+w*i+.004,a-.03+w*(i+1)-.004; P=[e(x,t,q) for x in(x0,x1) for t in(0,L) for q in(0,.028)]
        for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): tri(o.get('sm','Shutter_Blue'),*[P[j] for j in q])
    rod('Frame_Wood',f.w((a+b)/2+.2,-.02,c+.02),e((a+b)/2+.2,L*.93,0),.012,6); sill(f,o,.04)
@ty
def _venez(f,o,wm):                          # white aluminium: louvres on one side, glass on the other
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o.get('fr','Frame_White'); f.quad('Glass',a,b,c,d,-.14); frame(f,m,a,b,c,d,-.15,-.05,.04); k=o.get('n',2 if b-a<1.4 else 4); w=(b-a)/k
    for i in range(k):
        x0,x1=a+w*i,a+w*(i+1); frame(f,m,x0,x1,c+.03,d-.03,-.11,-.08,.03)
        if i in((0,) if k==2 else (0,3)):
            z=c+.07
            while z<d-.09: f.box(m,x0+.03,x1-.03,-.105,-.075,z,z+.030); z+=.047
    sill(f,o)
def breeze(f,a,b,c,d,n0=-.10,n1=0.,m='Cobogo',cell=.20,back=None):      # breeze blocks: square cells with a small cross
    k,r=max(1,round((b-a)/cell)),max(1,round((d-c)/cell)); w,h=(b-a)/k,(d-c)/r
    for i in range(k+1): f.box(m,a+w*i-.017*(i>0),a+w*i+.017*(i<k),n0,n1,c,d)
    for j in range(r+1): f.box(m,a,b,n0+.002,n1-.002,c+h*j-.017*(j>0),c+h*j+.017*(j<r))
    for i in range(k):
        for j in range(r):
            x,z=a+w*(i+.5),c+h*(j+.5); P=[(x+.5*w*.98,z),(x,z+.5*h*.98),(x-.5*w*.98,z),(x,z-.5*h*.98)]
            for (p,q),(u,v) in zip(P,P[1:]+P[:1]):
                l=math.hypot(u-p,v-q); e=((v-q)/l*.010,-(u-p)/l*.010); A=[f.w(p+s_*e[0],n,q+s_*e[1]) for n in(n0+.01,n1-.01) for s_ in(1,-1)]+[f.w(u+s_*e[0],n,v+s_*e[1]) for n in(n0+.01,n1-.01) for s_ in(1,-1)]
                for t in((0,1,5,4),(3,2,6,7),(2,0,4,6),(1,3,7,5)): tri(m,*[A[g] for g in t])
    if back: f.quad(back,a,b,c,d,n0-.05)
@ty
def _cobo(f,o,wm): breeze(f,o['s0'],o['s1'],o['z0'],o['z1'],-.11,-.01,back='Black')
@ty
def _hole(f,o,wm):                           # not finished: no frame, boards nailed across
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; f.quad('Black',a,b,c,d,-.6); [f.box(wm,x,x+.002,-.6,0,c,d) for x in(a-.002,b)]
    for z,t in o.get('bo',((.25,.03),(.62,-.04))): p=[f.w(a-.10,.004,c+z*(d-c)),f.w(b+.08,.004,c+z*(d-c)+t),f.w(b+.08,.004,c+z*(d-c)+t+.13),f.w(a-.10,.004,c+z*(d-c)+.13)]; q=[v+f.n*.024 for v in p]; tri('Plank_3',*q); [tri('Plank_3',p[i],p[(i+1)%4],q[(i+1)%4],q[i]) for i in range(4)]
@ty
def _shut(f,o,wm): f.box('Brick',o['s0'],o['s1'],-.2,-.035,o['z0'],o['z1']); f.box('Concrete_Sill',o['s0']-.05,o['s1']+.05,-.1,.03,o['z0']-.05,o['z0'])      # an old window, bricked up
# ---------------------------------------------------------------- doors
def knob(f,s,z,n): f.box('Frame_Alu',s-.012,s+.012,n,n+.045,z-.07,z+.07); f.box('Frame_Alu',s-.055,s+.055,n+.04,n+.055,z-.012,z+.012)
def dframe(f,o,m,e=.05): a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; [f.box(m,*q[:2],-.15,-.06,*q[2:]) for q in((a,a+e,c,d),(b-e,b,c,d),(a+e,b-e,d-e,d))]; f.box('Concrete_Sill',a-.04,b+.04,-.15,.04,c-.04,c+.005)
@ty
def _dglass(f,o,wm):                         # iron door with rows of small panes
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o['m']; dframe(f,o,m); f.box(m,a+.05,b-.05,-.135,-.11,c,c+.62); f.quad('Glass_Frost',a+.05,b-.05,c+.62,d-.05,-.125); k=3; r=6; w=(b-a-.1)/k; h=(d-.05-c-.62)/r
    for i in range(k+1): f.box(m,a+.05+w*i-.014,a+.05+w*i+.014,-.125,-.095,c+.62,d-.05)
    for j in range(r+1): f.box(m,a+.05,b-.05,-.125,-.095,c+.62+h*j-.014,c+.62+h*j+.014)
    frame(f,m,a+.12,b-.12,c+.12,c+.52,-.112,-.098,.02); knob(f,b-.10,c+.98,-.095)
@ty
def _dtwo(f,o,wm):                           # two narrow painted leaves with panels
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o['m']; dframe(f,o,m); mid=(a+b)/2
    for x0,x1 in((a+.05,mid-.005),(mid+.005,b-.05)):
        f.box(m,x0,x1,-.13,-.10,c,d-.05)
        for z0,z1 in((c+.12,c+.62),(c+.74,c+1.24),(c+1.36,d-.19)): frame(f,m,x0+.06,x1-.06,z0,z1,-.10,-.08,.025); f.box(m,x0+.12,x1-.12,-.10,-.09,z0+.06,z1-.06)
    f.box(m,mid-.02,mid+.02,-.10,-.075,c,d-.05); knob(f,mid+.09,c+.98,-.10)
@ty
def _dhalf(f,o,wm):                          # stable door: lower half shut, upper half open, dark room behind
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o['m']; dframe(f,o,'Frame_Wood'); f.quad('Black',a,b,c,d,-.45); [f.box('Render_Grey',x,x+.002,-.45,-.15,c,d) for x in(a,b-.002)]; h=c+1.02; leaf(f,m,a+.05,b-.05,c,h,-.13); f.box(m,a+.04,b-.04,-.13,-.07,h,h+.04)
    t=.62; p0,p1=f.w(b-.05,-.10,0),f.w(b-.05-.35*(b-a),-.10-.55*(b-a),0); g=F(p0[:2],p1[:2]); leaf(g,m,0,g.L,h+.05,d-.06,-.015)
@ty
def _dgate(f,o,wm):                          # iron gate in front of a deep dark entrance with the real door inside
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; D=.75; [f.box(wm,x,x+.002,-D,-.165,c,d) for x in(a-.002,b)]; f.box('Concrete',a+.003,b-.003,-D+.03,.03,c-.05,c+.006); f.box(wm,a,b,-D,-.17,d,d+.002); f.quad('Door_Wood',a+.06,b-.06,c,d-.10,-D+.02); f.quad(wm,a,b,c,d,-D); m=o['m']
    frame(f,m,a+.01,b-.01,c+.02,d-.01,-.07,-.03,.035); f.box(m,a+.03,b-.03,-.065,-.035,c+.92,c+.96); k=round((b-a)/.105); [bar(f,m,a+(b-a)*i/k,c+.04,a+(b-a)*i/k,d-.02,-.05,.008) for i in range(1,k)]; f.box(m,a+.04,b-.04,-.055,-.045,c+.04,c+.45); f.box('Gate_Lock',b-.14,b-.05,-.03,.0,c+.96,c+1.07)
@ty
def _dflush(f,o,wm):                         # plain plywood door, a repair plate at the foot
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; dframe(f,o,'Frame_Wood'); f.box(o['m'],a+.05,b-.05,-.13,-.10,c,d-.05); f.box('Corrugated',a+.09,b-.09,-.10,-.094,c+.04,c+.34); knob(f,a+.12,c+.98,-.10); f.box('Gate_Lock',a+.08,a+.16,-.10,-.08,c+1.25,c+1.31)
@ty
def _dplank(f,o,wm): dframe(f,o,o.get('fr','Frame_Wood')); leaf(f,o['m'],o['s0']+.05,o['s1']-.05,o['z0'],o['z1']-.05,-.13); knob(f,o['s1']-.12,o['z0']+.98,-.10)
@ty
def _dbars(f,o,wm): o2={**o,'k':'door'}; OLDOPEN(f,o2,.0,wm)
@ty
def _roller(f,o,wm):                         # roll-up shutter, shut for years
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o.get('m','Shutter_LotGrey'); f.box(m,a-.05,b+.05,0,.22,d-.02,d+.28); [f.box('Metal_Dark',s,s+.05,-.09,-.02,c,d) for s in(a,b-.05)]; z=c+.02
    while z<d-.01: f.box(m,a+.04,b-.04,-.075,-.06,z,z+.08); f.box(m,a+.04,b-.04,-.06,-.045,z+.018,z+.056); z+=.08
    f.box('Metal_Dark',a+.04,b-.04,-.085,-.035,c,c+.05); f.box('Gate_Lock',(a+b)/2-.04,(a+b)/2+.04,-.04,0,c+.01,c+.09)
@ty
def _garage(f,o,wm):                         # two sheet-metal leaves in an angle-iron frame, vent bars at the top, a small door cut into one leaf
    a,b,c,d=o['s0'],o['s1'],o['z0'],o['z1']; m=o['m']; f.quad('Black',a,b,c,d,-.16); frame(f,'Metal_Dark',a,b,c-.02,d,-.12,-.02,.05); mid=(a+b)/2
    for x0,x1 in((a+.05,mid-.01),(mid+.01,b-.05)):
        f.box(m,x0,x1,-.09,-.075,c+.03,d-.42); frame(f,m,x0,x1,c+.03,d-.05,-.09,-.045,.045); f.box(m,x0,x1,-.09,-.045,d-.44,d-.40); f.box(m,x0,x1,-.09,-.045,c+1.02,c+1.065); n=round((x1-x0)/.13); [bar(f,m,x0+(x1-x0)*i/n,d-.42,x0+(x1-x0)*i/n,d-.07,-.07,.009) for i in range(1,n)]
        k=round((x1-x0)/.19); [f.box(m,x0+(x1-x0)*i/k-.012,x0+(x1-x0)*i/k+.012,-.076,-.062,c+.07,d-.44) for i in range(1,k)]
    g=mid+.20; frame(f,'Metal_Dark',g,g+.68,c+.10,c+1.78,-.075,-.055,.018); f.box('Gate_Bolt',mid-.16,mid+.18,-.045,-.02,c+1.03,c+1.06); f.box('Gate_Lock',mid-.03,mid+.04,-.03,.005,c+.93,c+1.03)
OLDOPEN=opening
def opening(f,o,ins,wm):
    if 'ty' not in o: return OLDOPEN(f,o,ins,wm)
    door=o['ty'][0]=='d' or o['ty'] in('garage','roller'); reveal(f,o,o.get('rev','Concrete_Sill' if wm=='Brick' else wm))
    if wm=='Brick' and o['ty'] not in('shut',): f.box('Concrete',o['s0']-.15,o['s1']+.15,-.1,.004,o['z1'],o['z1']+.12)
    TY[o['ty']](f,o,wm)
    if o.get('surr'): surround(f,o,o['surr'],o.get('sw',.09),door)
    if o.get('gr'): grille(f,o,o['gr'],o.get('gm','Grille'))
WN=lambda ty,s0,w,z0,h,**k: O(s0,s0+w,z0,z0+h,ty=ty,k='win',**k)
D_=lambda ty,s0,w,z0,h,**k: O(s0,s0+w,z0,z0+h,ty=ty,k='door',**k)
# ---------------------------------------------------------------- roofs
def wsheet(P,z,axis='x',m='Corrugated',o=.2,pitch=.09,amp=.013,lay=.95):       # corrugated sheets over the box P=(x0,y0,x1,y1); z(x,y); the waves run along the slope, axis = direction across the waves
    x0,y0,x1,y1=P[0]-o,P[1]-o,P[2]+o,P[3]+o; A0,A1,B0,B1=(x0,x1,y0,y1) if axis=='x' else (y0,y1,x0,x1); n=int((A1-A0)/pitch*4); S_=np.linspace(A0,A1,n+1); pt=lambda a,b,d:(np.array([a,b,0]) if axis=='x' else np.array([b,a,0]))+UP*(z(*((a,b) if axis=='x' else (b,a)))+d)
    for a,b in zip(S_,S_[1:]):
        j=int((a-A0)/lay); e=(j*7%5-2)*.022; dz=.004*(j%2)+.0; h=lambda s:amp*math.sin((s-A0)/pitch*2*math.pi)+dz; mm=m if (j*5+3)%7 else {'Corrugated':'Corrugated_New'}.get(m,m); p=[pt(a,B0+e,h(a)),pt(b,B0+e,h(b)),pt(b,B1+e,h(b)),pt(a,B1+e,h(a))]
        if axis!='x': p=p[::-1]
        tri(mm,*p); q=[v-UP*.006 for v in p][::-1]; tri(mm,*q)
def tiles(A,B,zA,h,run,rise,over=.0):       # clay tiles on one slope: eave from A to B (left to right, seen from outside), h = horizontal unit vector uphill
    A,B=np.array([*A,zA]),np.array([*B,zA]); a=B-A; L=np.linalg.norm(a); a/=L; S_=np.array([*h,0])*run+UP*rise; M_=np.linalg.norm(S_); S_/=M_; N=np.cross(a,S_); rows,cols=max(2,round(M_/.34)),max(3,round(L/.20)); w,g=L/cols,M_/rows
    for r in range(rows):
        for c in range(cols):
            m='RoofTile_%d'%(int(RG.integers(0,12))%4 if RG.random()<.5 else 1); j=float(RG.normal(0,.004)); sl=float(RG.normal(0,.008))
            for k in range(6):
                q=lambda i,t:A+a*(w*(c+i/6))+S_*(g*(r+t)-(.05 if t==0 else 0)+sl*(t==0))+N*(.034*math.cos(2*math.pi*i/6)+(.030 if t==0 else .004)+j)
                tri(m,q(k,0),q(k+1,0),q(k+1,1),q(k,1)); u,v=q(k,0),q(k+1,0); tri(m,u-N*.022,v-N*.022,v,u)
    p=[A-N*.05,B-N*.05,B+S_*M_-N*.05,A+S_*M_-N*.05]; tri('Frame_Wood',*p[::-1])
    for i in range(int(L/.55)+1): x=A+a*min(L-.03,.03+i*.55); rod('Frame_Wood',x-N*.085-S_*.02,x+S_*.5-N*.085,.032,4)
def ridge(p,q,r=.095):
    p,q=np.array(p,float),np.array(q,float); n=round(np.linalg.norm(q-p)/.36); [rod('RoofTile_%d'%(i%3),p+(q-p)*i/n+UP*.012*(i%2),p+(q-p)*(i+1.12)/n+UP*.012*(i%2),r,8) for i in range(n)]
def poly(m,f,pts,n=0.):                      # flat piece of wall from points (s,z), counter-clockwise seen from outside
    P=[f.w(s,n,z) for s,z in pts]; add(m,[(P[0],P[i],P[i+1]) for i in range(1,len(P)-1)])
def rebar(x,y,z,h=.75,c=.3): bars(x,y,z,h) if c else [cyl('Rebar',x+i,y+j,z,z+h+.05*(i>0),.007,n=5) for i in(-.06,.06) for j in(-.06,.06)]
# ---------------------------------------------------------------- add-ons
def ac(f,s,z,drop=1.4,d=.30):                # outdoor unit of an air conditioner on two brackets
    out('ac',f,s,s+.78,.12+d,z); f.box('AC_White',s,s+.78,.10,.10+d,z,z+.54); [f.box('Metal_Dark',x,x+.03,0,.12+d,z-.04,z) for x in(s+.12,s+.62)]; c=f.w(s+.30,.105+d,z+.27)
    for r_ in(.21,.15,.09): P=[c+f.a*r_*math.cos(t)+UP*r_*math.sin(t) for t in np.linspace(0,2*math.pi,17)]; [rod('Metal_Dark',p,q,.005,4) for p,q in zip(P,P[1:])]
    P=[c+f.a*.225*math.cos(t)+UP*.225*math.sin(t)-f.n*.002 for t in np.linspace(0,2*math.pi,17)]; add('AC_Fan',[(c-f.n*.002,p,q) for p,q in zip(P,P[1:])]); f.box('PVC',s+.68,s+.72,.0,.035,z-drop,z+.12); rod('AC_White',f.w(s+.70,.02,z+.12),f.w(s+.70,.12,z+.12),.02,6); [f.box('AC_Fan',s+.56,s+.75,.10+d,.103+d,z+.08+.07*i,z+.11+.07*i) for i in range(6)]
def acbox(f,s,z): out('ac',f,s,s+.62,.30,z); f.box('AC_White',s,s+.62,-.05,.30,z,z+.42); [f.box('AC_Fan',s+.04,s+.58,.30,.303,z+.05+.055*i,z+.08+.055*i) for i in range(6)]; f.box('Metal_Dark',s-.03,s+.65,0,.33,z-.03,z)      # window type
def dish(p,to,r=.36,post=None):              # satellite dish, mouth towards `to`
    p=np.array(p,float); d=np.array(to,float); d/=np.linalg.norm(d); u=np.cross(d,UP); u/=np.linalg.norm(u); v=np.cross(u,d); Q=lambda t,k:p+(u*math.cos(t)+v*1.08*math.sin(t))*r*k+d*(.32*r*k*k)
    T_=np.linspace(0,2*math.pi,25)
    for k0,k1 in zip((0,.35,.7),(.35,.7,1)):
        for a,b in zip(T_,T_[1:]): q=[Q(a,k0),Q(b,k0),Q(b,k1),Q(a,k1)]; tri('Dish_Grey',*q); tri('Dish_Grey',*[x-d*.004 for x in q][::-1])
    e=p+d*r*1.05-v*r*.25; [rod('Metal_Dark',Q(t,.98),e,.007,5) for t in(-math.pi/2-.5,-math.pi/2+.5)]; rod('AC_White',e-d*.04,e+d*.05,.03,8); rod('Metal_Dark',p,p-d*.12,.02,6)
    if post is not None: rod('Metal_Dark',p-d*.12,np.array(post,float),.02,6)
def wdish(f,s,z,to=(-.75,.55,.55)): p=f.w(s,.42,z+.18); dish(p,to); rod('Metal_Dark',p-np.array(to)/np.linalg.norm(to)*.12,f.w(s,.24,z-.05),.02,6); rod('Metal_Dark',f.w(s,.24,z-.05),f.w(s,0,z-.05),.02,6); out('dish',f,s-.35,s+.35,.75,z-.3)
def awn(f,a,b,z,d=.75,drop=.18,m='Corrugated',wood=False,posts=False):      # sheet awning on brackets
    out('awning',f,a,b,d,z-drop); n=int((b-a)/.09*4); S_=np.linspace(a,b,n+1); h=lambda s:.012*math.sin((s-a)/.09*2*math.pi); mt='Frame_Wood' if wood else 'Metal_Dark'
    for u,v in zip(S_,S_[1:]): p=[f.w(u,0,z+h(u)),f.w(u,d,z-drop+h(u)),f.w(v,d,z-drop+h(v)),f.w(v,0,z+h(v))]; tri(m,*p); tri(m,*[x-UP*.006 for x in p][::-1])
    for s in np.linspace(a+.12,b-.12,max(2,round((b-a)/1.2)+1)): rod(mt,f.w(s,0,z-.05),f.w(s,d-.05,z-drop-.03),.02 if wood else .013,6); rod(mt,f.w(s,0,z-.55),f.w(s,d-.12,z-drop-.02),.018 if wood else .011,6)
    rod(mt,f.w(a+.03,d-.06,z-drop-.02),f.w(b-.03,d-.06,z-drop-.02),.018 if wood else .012,6)
def canvas(f,a,b,z,d=.9,drop=.5,ms=('Cloth_White','Cloth_Blue')):            # striped cloth awning
    out('canvas',f,a,b,d,z-drop-.14); k=round((b-a)/.17); w=(b-a)/k
    for i in range(k):
        u,v=a+w*i,a+w*(i+1); m=ms[i%2]; sg=lambda t:-.05*math.sin(t*math.pi); R_=[(d*t,z-drop*t+sg(t)) for t in np.linspace(0,1,7)]
        for (n0,z0),(n1,z1) in zip(R_,R_[1:]): p=[f.w(u,n0,z0),f.w(u,n1,z1),f.w(v,n1,z1),f.w(v,n0,z0)]; tri(m,*p); tri(m,*[x-UP*.004 for x in p][::-1])
        p=[f.w(u,d,z-drop),f.w(u,d+.01,z-drop-.13),f.w(v,d+.01,z-drop-.13),f.w(v,d,z-drop)]; tri(m,*p); tri(m,*[x-f.n*.004 for x in p][::-1])
    for s in(a+.04,b-.04): rod('Metal_Dark',f.w(s,0,z-drop+.02),f.w(s,d,z-drop+.0),.011,6)
def slab(f,a,b,z,d=.55,t=.10,m='Concrete'): out('slab',f,a,b,d,z); f.box(m,a,b,-.02,d,z,z+t)
def plant(p,kind=0,s=1.):
    p=np.array(p,float); m=('Leaf_A','Leaf_B','Leaf_C')[kind%3]
    if kind==0:                              # sword plant
        for _ in range(11): a=RG.uniform(0,6.28); d=np.array([math.cos(a),math.sin(a),0]); w=np.array([-d[1],d[0],0])*.022*s; q=p+d*RG.uniform(0,.05)*s; h=RG.uniform(.35,.62)*s; t=q+d*.10*s*RG.uniform(.3,1.4)+UP*h; mm=(q+t)/2; add(m,[(q-w,q+w,mm+w*1.1),(q-w,mm+w*1.1,mm-w*1.1),(mm-w*1.1,mm+w*1.1,t),(q+w,q-w,mm+w*1.1),(mm+w*1.1,q-w,mm-w*1.1),(mm+w*1.1,mm-w*1.1,t)])
    else:                                    # bushy; kind 2 hangs down
        for _ in range(90 if kind==1 else 80):
            v=RG.normal(0,1,3); v/=np.linalg.norm(v); c=p+(v*np.array([.17,.17,.17])*RG.uniform(.5,1.05)+UP*.20 if kind==1 else np.array([v[0]*.15,v[1]*.15,-abs(v[2])*.42+.06]))*s; e=RG.normal(0,1,3); e/=np.linalg.norm(e); g=np.cross(e,v); g/=max(np.linalg.norm(g),1e-6); l=.045*s; add(m,[(c-e*l,c+g*l*.6,c+e*l),(c-e*l,c+e*l,c-g*l*.6),(c+g*l*.6,c-e*l,c+e*l),(c+e*l,c-e*l,c-g*l*.6)])
        if kind==1 and RG.random()<.7: [add('Flower',[(q,q+[.02,0,.012],q+[0,.02,.018]),(q+[.02,0,.012],q,q+[0,.02,.018])]) for q in(p+UP*.24*s+(lambda v:v/np.linalg.norm(v)*.18*s)(RG.normal(0,1,3)*[1,1,.6]) for _ in range(9))]
def pot(x,y,z,kind=0,s=1.,m='Pot_Clay'): r=.11*s; cyl(m,x,y,z,z+.19*s,r*.75,r,n=14); cyl('Hill_Soil',x,y,z+.17*s,z+.185*s,r*.93,n=14); plant((x,y,z+.18*s),kind,s)
def cloth(f,s,w,h,z,m,seed=0,shirt=False):   # one piece of washing on a line, frame f along the line
    k=8; r=4; N=lambda i,j:.018*math.sin(i*1.7+seed)*(j/r)+.05*(j/r)**2*math.sin(seed*1.3)
    P=[[f.w(s+w*i/k,N(i,j),z-h*j/r-.012*math.sin(math.pi*i/k)) for i in range(k+1)] for j in range(r+1)]
    for j in range(r):
        for i in range(k): q=[P[j+1][i],P[j+1][i+1],P[j][i+1],P[j][i]]; tri(m,*q); tri(m,*[x-f.n*.003 for x in q][::-1])
    if shirt:
        for sg,x in((-1,s),(1,s+w)): q=[f.w(x,0,z),f.w(x,0,z-.20),f.w(x+sg*.14,.02,z-.27),f.w(x+sg*.20,.02,z-.14)]; q=q if sg<0 else q[::-1]; tri(m,*q); tri(m,*[v-f.n*.003 for v in q][::-1])
CL=['Cloth_White','Cloth_Blue','Cloth_Red','Cloth_Yellow','Cloth_Green','Cloth_Pink','Cloth_Navy','Cloth_White']
def wash(p,q,z,seed=0,a=.12,b=.12):
    rod('Cable',(*p,z),(*q,z),.004,4); f=F(p,q); r=np.random.default_rng(100+seed); s=a+.05
    while True:
        t=int(r.integers(0,4)); w,h=((.75,1.0),(.42,.55),(.30,.42),(.36,.80))[t]; w*=float(r.uniform(.9,1.15)); g=.17 if t==1 else 0
        if s+w+g*2>f.L-b: break
        cloth(f,s+g,w,h*float(r.uniform(.85,1.1)),z,CL[int(r.integers(8))],float(r.uniform(0,6)),t==1); s+=w+g*2+float(r.uniform(.03,.10))
def chair(x,y,z,an=0.,m='Plastic_White'):
    g=F((x-.22*math.cos(an),y-.22*math.sin(an)),(x+.22*math.cos(an),y+.22*math.sin(an))); [g.box(m,s,s+.04,n,n+.04,z,z+.42) for s in(0,.40) for n in(-.2,.18)]; g.box(m,0,.44,-.2,.22,z+.40,z+.43); [g.box(m,s,s+.05,-.22,-.19,z+.43,z+.86) for s in(0,.1,.2,.3,.39)]; g.box(m,0,.44,-.22,-.19,z+.80,z+.88); [g.box(m,s,s+.04,-.2,.2,z+.62,z+.65) for s in(0,.40)]
def tank_box(x,y,z,w=.9,h=.65): f=F((x-w/2,y-w/2),(x+w/2,y-w/2)); [f.box('Concrete',s,s+.12,-w,0,z,z+.25) for s in(0,w-.12)]; f.box('Fibre',0,w,-w,0,z+.25,z+.25+h); f.box('Fibre',-.04,w+.04,-w-.04,.04,z+.25+h,z+.31+h)
def tank_black(x,y,z): cyl('Tank_Black',x,y,z+.12,z+.95,.44,.46,24); cyl('Tank_Black',x,y,z+.95,z+1.10,.46,.16,24); F((x-.5,y-.5),(x+.5,y-.5)).box('Concrete',0,1,-1,0,z,z+.12)
def tank_tower(x,y,z,h=1.25): [cyl('Concrete',x+i,y+j,z,z+h,.06,n=8) for i in(-.42,.42) for j in(-.42,.42)]; F((x-.55,y-.55),(x+.55,y-.55)).box('Concrete',0,1.1,-1.1,0,z+h,z+h+.08); cyl('Tank_Blue',x,y,z+h+.08,z+h+.85,.46,.54); cyl('Tank_Blue',x,y,z+h+.85,z+h+.98,.57,.28)
def tyre(x,y,z,R=.28,r=.075): 
    P=[np.array([x+R*math.cos(t),y+R*math.sin(t),z+r]) for t in np.linspace(0,2*math.pi,19)]; [rod('Tyre',p,q,r,8) for p,q in zip(P,P[1:])]
def loose(x,y,z,n=5,seed=0):                 # loose hollow bricks
    r=np.random.default_rng(seed)
    for i in range(n): a=float(r.normal(.3,.25)); X=x+float(r.normal(0,.04))+(i%3)*.22; Y=y+float(r.normal(0,.03)); Z=z+(i//3)*.14; g=F((X,Y),(X+.19*math.cos(a),Y+.19*math.sin(a))); g.box('Brick',0,.19,-.10,0,Z,Z+.135)
def rail(f,a,b,n,z,h=.95,m='Grille',p=.115):
    [rod(m,f.w(s,n,z),f.w(s,n,z+h),.007,5) for s in np.arange(a+p/2,b,p)]; [rod(m,f.w(a,n,z+k),f.w(b,n,z+k),.014,6) for k in(.06,h)]
def step2(f,a,b,z,d=.32,h=.05): f.box('Concrete',a,b,0,d,z-.45,z+h)
FNT={}
def paint_text(f,tx,s,z,h,m,font='impact.ttf',n=.006,sp=.13,wear=.0):
    if font not in FNT: FNT[font]=bpy.data.fonts.load('C:/Windows/Fonts/'+font)
    r=np.random.default_rng(len(tx)); x=s
    for ch in tx:
        if ch==' ': x+=h*.42; continue
        cu=bpy.data.curves.new('t','FONT'); cu.body=ch; cu.font=FNT[font]; cu.size=1; ob=bpy.data.objects.new('t',cu); sc.collection.objects.link(ob); bpy.context.view_layer.update(); me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); V=np.array([v.co[:2] for v in me.vertices]); I=[t.vertices[:] for t in me.loop_triangles]
        V=V*h/.79; V[:,0]-=V[:,0].min(); w=V[:,0].max(); a=float(r.normal(0,.02)); V=V@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]); dz=float(r.normal(0,.014*h)); add(m,[[f.w(x+V[i][0],n,z+dz+V[i][1]) for i in t] for t in I]); bpy.data.objects.remove(ob); x+=w+h*sp
    return x
