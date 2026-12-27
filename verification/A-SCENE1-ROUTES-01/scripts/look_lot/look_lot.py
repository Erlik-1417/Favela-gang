# Proposal for the lot with its houses and the market (2026-12-27). Builds on look_paint_edge.py; reads the delivery of A-SCENE1-LANE-05, read-only. A drawing, not a production asset: its boxes overlap and touch.
# blender -b --factory-startup --python look_lot.py -- <out> <before|after> arrive,market,window,north,east,south,over [fast]
import sys
sys.argv0=list(sys.argv)
HERE_='C:/Users/erlik/Desktop/Favela-gang/verification/A-SCENE1-ROUTES-01/scripts/look_lot/'
p_=open(HERE_+'../look_paint_edge/look_paint_edge.py',encoding='utf8').read()
def rq(s,a,b): assert s.count(a)==1,(s.count(a),a[:60]); return s.replace(a,b)
LV=dict(arrive=((31.5,38.35,4.3),(37.6,34.3,4.35),66,1.5),market=((25.0,38.75,4.3),(28.6,36.3,4.35),68,1.6),window=((38.6,32.6,4.25),(31.0,34.4,4.7),62,1.3),north=((37.6,29.7,4.25),(38.6,41,5.7),68,1.3),
  east=((33.4,33.6,4.25),(44.5,33.0,4.9),66,1.3),south=((38.6,38.9,4.4),(37.8,29.5,4.7),66,1.4),shop=((28.7,38.7,4.3),(28.2,34.5,4.35),66,1.3),fiado=((26.9,38.6,4.25),(26.4,36.9,4.35),58,1.7),kick=((40.4,31.2,4.25),(31.0,32.6,4.5),60,1.3),miss=((37.2,30.4,4.25),(31.0,33.0,4.35),62,1.3),plan=((36.2,32.6,32),(36.2,32.61,3.2),26,.6),over=((38.5,13,27),(38.6,36.5,3.2),42,.35),front=((32.6,39.0,4.35),(27.5,36.6,4.5),64,1.6))
i=p_.index("V_=dict("); p_=p_[:i]+"V_=LV"+p_[p_.index("\n",i):]
p_=rq(p_,"def HOOK(k,t,lab):\n","def HOOK(k,t,lab):\n    t,lab=LOTHOOK(k,t,lab)\n    if not len(t): return t,lab\n")
p_=rq(p_,"if NEW_: edge()","if NEW_: edge(); LOTPARTS()")
p_=rq(p_,"IMG={}\n","if NEW_: LOTGROUND()\nIMG={}\n")
p_=rq(p_,"C.update(UPCOL)\")\nexec(m_)","C.update(UPCOL); C.update(LOTCOL)\")\nexec(m_)\nif NEW_: LOTMATS()")
def LOTHOOK(k,t,lab): return t,lab
p_=rq(p_,"\nL_=[]\n","\nif 'export' in sys.argv0: exec(open(HERE_+'lot_export.py',encoding='utf8').read())\nL_=[]\n")
LOTCOL={}
if 'after' in sys.argv: exec(open(HERE_+'lot_parts.py',encoding='utf8').read())
exec(p_)
