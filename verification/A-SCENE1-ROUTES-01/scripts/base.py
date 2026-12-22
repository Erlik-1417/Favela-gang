import json,math,numpy as np,re
P='C:/Users/erlik/Desktop/archer/Favela-gang-a-stagea2-plan-01/verification/A-STAGEA2-PLAN-01/'
R='C:/Users/erlik/Desktop/Favela-gang/'
ras=np.load(P+'data/site_rasters.npz'); H=ras['h_ground'].astype(float); SURF=ras['surf']; B=json.load(open(P+'data/site_survey.json'))['buildings_all']
src=open(R+'verification/A-STAGEB-ATMOS-01/scripts/gen_stageb1_backdrop.py',encoding='utf-8').read()
a=src.index('KEEP = ('); b=src.index('def favela_mask'); seg=src[a:b]
seg=re.sub(r'probe = .*','probe = json.loads(open(R+"verification/A-STAGEB-ATMOS-01/data/probe_r7_site.json",encoding="utf-8").read())',seg); seg=re.sub(r'assert .*','',seg)
seg=re.sub(r'(?s)PAL = \{.*?\n\}\n','',seg); seg=re.sub(r'(?s)WALLS = \[.*?\]\n','',seg)
exec(seg)
def hill(x,y): return height(*polar(x,y))
