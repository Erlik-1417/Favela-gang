# Sheet for the approved revision 6. Usage: python draw_r6d.py <folder with map6d.png and r6d_street/door/lot/yard.png> ; writes sheet6d.svg there
import json,sys,os,base64
I=sys.argv[-1]; H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); ns={'dict':dict}
for l in open(H+'/plan_r6d.py',encoding='utf8').read().split('def wy')[0].split('PIECES=')[1].join(['PIECES=','']).split('PILLARS=')[:1]: exec(l,ns)
for l in open(H+'/plan_r6d.py',encoding='utf8').read().split('\n'):
    if l.startswith(('WALL_Y=','STAIR=','RAIL_H=','WALL_END=','CADDE=','TRENCH0=','FENCE_HOME2=','TANK=','YARD=')): exec(l,ns)
L=json.load(open(H+'/../../A-SCENE1-MOCKUP-04/data/mockup_layout.json',encoding='utf8')); fc=L['father_call']; rw=L['roadworks']
b64=lambda f:base64.b64encode(open(I+'/'+f,'rb').read()).decode()
X=lambda x:(x-3)*20+20; Y=lambda y:(60-y)*20+90; pts=lambda q:' '.join('%.1f,%.1f'%(X(a[0]),Y(a[1])) for a in q); o=[]
o.append('<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="1440" font-family="Segoe UI,Arial" font-size="15"><rect width="1700" height="1440" fill="#f4f2ee"/><defs><clipPath id="c"><rect x="20" y="90" width="1020" height="1040"/></clipPath></defs><text x="20" y="38" font-size="25" font-weight="700" fill="#222">Sahne 1: düz ana yol, parça parça teras, bantlı kazı (6. plan, onaylandı)</text><text x="20" y="66" fill="#555">3 yaşındaki hali. Bilgisayar modelinde ölçüldü; Unity’de henüz kurulmadı. Görünüşler taslaktır.</text><g clip-path="url(#c)"><image x="20" y="90" width="1020" height="1040" href="data:image/png;base64,%s"/>'%b64('map6d.png'))
P=lambda q,f,op=1:o.append('<polygon points="%s" fill="%s" fill-opacity="%s"/>'%(pts(q),f,op)); C=lambda q,s,w,d='':o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/>'%(pts(q),s,w,d))
P([(3,8),(54,8),(54,10.4),(54,12.4),(37.2,12.5),(20.2,12.5),(14,12.8),(3,12.8)],'#8d8f94',.35)
P([(20.2,12.6),(37.2,12.6),(37.2,17.4),(20.2,16.4)],'#d9c7a3',.8)
t=ns['CADDE']['turn']; P(t+[(26.4,12.5),(26.4,13.8),(24.5,13.8),(24.5,12.5)],'#f2c230',.8)
P([(22.75,53.2),(25.95,53.2),(26.85,56),(22.25,56)],'#f2c230',.8); P([(48.2,38.6),(50.3,38.6),(50.3,35.3),(51.5,36.1),(51.5,42.4),(48.2,42.4)],'#f2c230',.8)
for q in(t,fc['ust']['turn_line'],fc['dogu']['turn_line']): C(q,'#b07800',4,'4 5')
P(L['lot']['polygon_xy'],'#9a6236'); x0,x1=ns['STAIR']['x']; y0,y1=ns['STAIR']['y']; P([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],'#fff')
for i in range(9): C([(x0,y0+.3*i),(x1,y0+.3*i)],'#777',1.5)
for q in[ns['TRENCH0']]+[[(30.84,14.8),(31.84,14.8),(31.95,18),(30.95,18)]]+rw['trench'][1:]: P(q,'#6b3413')
for q in(rw['fence_home'][:2],ns['FENCE_HOME2']): C(q,'#ff5a00',5)
C(ns['TAPE'],'#111',8); C(ns['TAPE'],'#ffd000',8,'6 5')
x,y=ns['SIGN']['at']; o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#ff7a00" stroke="#111" stroke-width="2"/>'%(X(x)-9,Y(y)-5,X(x),Y(y)+4,X(x)+9,Y(y)-5,X(x),Y(y)-14))
K={'r6Plaster':'#b98a4e','r6Block':'#b5452a','r6Cement':'#7d7770','r6Stone':'#4a3f38'}
for a,b,m,k,h in ns['PIECES']: C([a,b],K[m],7)
C([(37.2,12.6),(38.7,12.6)],K['r6Stone'],4); C(ns['YARD'],'#7a1fa2',7)
a,b,c,e,_=ns['BRICKS'][0]; P([(a,b),(c,b),(c,e),(a,e)],K['r6Block']); C(ns['LINE'],'#1f6fd0',3)
o.append('<circle cx="%.1f" cy="%.1f" r="10" fill="#1f5fc0"/>'%(X(ns['TANK'][0]),Y(ns['TANK'][1])))
for c in L['closures']: C(c['ends_xy'],'#222',6)
C(L['route_out']+L['route_into_lot'][1:],'#d6204e',4,'9 6'); o.append('</g>')
def lab(x,y,s,bg='#333'): w=len(s)*7.7+12; o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="22" rx="4" fill="%s"/><text x="%.1f" y="%.1f" fill="#fff" text-anchor="middle">%s</text>'%(X(x)-w/2,Y(y)-11,w,bg,X(x),Y(y)+5,s))
def num(cx,cy,k): o.append('<circle cx="%.1f" cy="%.1f" r="15" fill="#1f4fd8" stroke="#fff" stroke-width="2"/><text x="%.1f" y="%.1f" fill="#fff" font-weight="700" text-anchor="middle">%s</text>'%(cx,cy,cx,cy+5,k))
lab(25.8,21,'Ev'); lab(26,33,'Market'); lab(37.4,31.2,'Toprak arsa','#5d3517'); lab(45,10.2,'Ana yol: düz','#55585e'); lab(33.9,13.9,'Kazı','#6b3413')
num(X(17.6),Y(10.2),1); num(X(22.6),Y(14.2),2); num(X(32.9),Y(30.6),3); num(X(29.9),Y(40.4),4)
for i,(f,h,s) in enumerate((('street','Ana yoldan:','tümsek yok; duvar farklı zamanlarda yapılmış parçalardan'),('door','Kapının önünden:','yamalı zemin, her parça ayrı; aşağı manzara açık'),('lot','Arsadan:','bant çekili, önünde turuncu çalışma tabelası'),('yard','Marketin yanı:','yeni duvar iki evi birleştirir, boşluk yok'))):
    y=90+i*336; o.append('<image x="1070" y="%d" width="610" height="299" href="data:image/png;base64,%s"/>'%(y,b64('r6d_%s.png'%f))); num(1092,y+22,i+1); o.append('<text x="1070" y="%d" fill="#222"><tspan font-weight="700">%s</tspan> %s</text>'%(y+320,h,s))
y=1168
for i,(k,h,s) in enumerate((('#b5452a','Teras kenarı','kiremit: tuğla, gri: beton, koyu: taş, hardal: sıva'),('#1f5fc0','Mavi','su deposu ve çamaşır ipi'),('#7a1fa2','Mor çizgi','market yanındaki yeni duvar'),('#ffd000','Sarı-siyah','kazı bandı; turuncu baklava: çalışma tabelası'),('#d9c7a3','Bej alan','evin önündeki teras, yoldan yaklaşık 1,5 m yüksek'),('#d6204e','Kırmızı kesikli','bugünkü yol, 74 m; değişmiyor'),('#f2c230','Sarı alan','oyuncu girebilir, baba seslenir'),('#b07800','Noktalı çizgi','çocuk burada geri döner'),('#6b3413','Kahverengi','kazı hendeği; turuncu çizgi file'),('#222','Siyah çizgi','kalan kapı ve duvarlar'))): o.append('<rect x="20" y="%d" width="26" height="12" fill="%s"/><text x="58" y="%d" fill="#222"><tspan font-weight="700">%s:</tspan> %s</text>'%(y+i*24-11,k,y+i*24,h,s))
o.append('</svg>'); open(I+'/sheet6d.svg','w',encoding='utf8').write('\n'.join(o))
