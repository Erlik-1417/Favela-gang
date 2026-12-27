# Approved look of the upper narrow lane of Scene 1 (Owner, 2026-12-27, second version). Reads the geometry dump of A-SCENE1-LANE-02 (read-only). A drawing, not a production asset: its boxes overlap and touch.
# blender -b --factory-startup --python look_lane_up.py -- <out> <before|after> north,turn,down,upst,south,market,stub,over [fast]     renders
# blender -b --factory-startup --python look_lane_up.py -- <out> after export                                                       writes lane_up_layout.json
import sys,bpy,re,numpy as np
OUT,MODE,VIEWS=sys.argv[sys.argv.index('--')+1:][:3]; FASTQ='fast' in sys.argv; NEWH=MODE!='before'
R0='C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/'
s=open(R0+'look_stair_concrete.py',encoding='utf8').read()
def rp(s,a,b): assert s.count(a)>=1,a[:60]; return s.replace(a,b,1)
HERE=__file__.replace('\\','/').rsplit('/',1)[0]+'/'
# hooks: skip the grey boxes, add the new parts before the materials are made, own cameras
s=rp(s,"OUT,MODE,VIEWS=sys.argv[sys.argv.index('--')+1:][:3]; FASTQ='fast' in sys.argv","")
s=rp(s,"DENT=MODE=='after'; sys.argv=['x','--',OUT,MODE,VIEWS]","DENT=True; sys.argv=['x','--',OUT,MODE,VIEWS]")
s=rp(s,"MODE=='after')\nsc.cycles","True)\nsc.cycles")
s=rp(s,"i=s.index(\"for v in VIEWS:","""s=rp(s,"        for m in np.unique(lab): add(str(m),t[lab==m])","        t,lab=UPHOOK(k,t,lab)\\n        for m in np.unique(lab): add(str(m),t[lab==m])")
s=rp(s,"if CHG: broken_stairs(); upper()\\n","UPPARTS()\\n")
s=rp(s,"if EXPORT:","V_=UPVIEWS\\nif EXPORT: exec(open(HERE+'up_export.py',encoding='utf8').read())\\nif EXPORT:")
s=rp(s,"exec(M[:M.index(\\"IM={}\\")])","M=UPMAT(M)\\nexec(M[:M.index(\\"IM={}\\")]); C.update(UPCOL)")
i=s.index("for v in VIEWS:""")
UPVIEWS=dict(north=((10.35,41.2,6.45),(10.35,48.5,6.35),62,2.1),turn=((10.3,48.7,7.25),(16.5,49.35,6.75),64,1.7),down=((15.6,49.5,7.15),(21.5,48.9,4.9),62,1.6),
  upst=((21.9,48.6,5.5),(16.5,49.5,5.75),62,1.6),south=((23.3,47.3,5.45),(24.2,40.5,4.6),64,1.6),market=((24.05,43.0,5.1),(25.3,37.2,4.6),62,1.6),backn=((24.7,38.6,4.8),(23.7,46.0,5.0),62,1.6),
  stub=((14.6,49.9,7.0),(16.9,47.9,5.7),60,1.7),stubup=((18.9,49.3,6.1),(16.0,48.1,6.0),55,1.6),
  over=((33,33,24),(17.5,47.5,5.5),42,.35),top=((16.5,46.5,45),(16.5,46.6,0),30,.35))
UPCOL={}
def UPMAT(M): return M
def UPHOOK(k,t,lab): return t,lab
def UPPARTS(): pass
if NEWH: exec(open(HERE+'up_parts.py',encoding='utf8').read())
s=rp(s,"sc.cycles.samples=28; exec(tail)","W0=W; UPSTAIR() if NEWH else None; sc.cycles.samples=28; exec(open(HERE+'brick.py',encoding='utf8').read()); exec(tail)")
if not NEWH:
    OLD=re.compile('S5B_C0[134]_|CL08_D0[24]_|CL08_Wedge')
    def UPHOOK(k,t,lab): return t,(np.array([str(q)+('_was' if str(q).startswith('Plaster') else '') for q in lab]) if OLD.match(k) else lab)
s=rp(s,'def stairmat(broken,after):',"W='C:/Users/erlik/Desktop/archer/Favela-gang-a-scene1-lane-02/'\ndef stairmat(broken,after):")
exec(s)
