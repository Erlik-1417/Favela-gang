# Labels the raw map of check_r4.py. Usage: blender -b --factory-startup --python draw_r4.py -- <folder with map.png> ; writes maps/S1_option_A_r4.svg (map embedded)
import json,sys,os,base64
V=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')).replace('\\','/'); I=sys.argv[-1]
L=json.load(open(V+'/../A-SCENE1-MOCKUP-03/data/mockup_layout.json',encoding='utf8'))
X=lambda x:(x-3)*20+20; Y=lambda y:(58-y)*20+90; pts=lambda q:' '.join('%.1f,%.1f'%(X(a[0]),Y(a[1])) for a in q)
o=['<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1110" font-family="Segoe UI,Arial" font-size="15"><rect width="1360" height="1110" fill="#f4f2ee"/><text x="20" y="38" font-size="25" font-weight="700" fill="#222">Sahne 1: yeni düzen (4. plan)</text><text x="20" y="66" fill="#555">Yeşil: oyuncunun görünmez duvar olmadan gezebildiği yer. Ölçüm bilgisayarda yapıldı, Unity’de henüz kurulmadı.</text><image x="20" y="90" width="1020" height="1000" href="data:image/png;base64,%s"/>'%base64.b64encode(open(I+'/map.png','rb').read()).decode()]
o.append('<polygon points="%s" fill="#9a6236"/>'%pts(L['lot']['polygon_xy']))
o.append('<polyline points="%s" fill="none" stroke="#d6204e" stroke-width="4" stroke-dasharray="9 6"/>'%pts(L['route_out']+L['route_into_lot'][1:]))
def t(x,y,s,c='#fff',bg='#333',dx=0,dy=0):
    w=len(s)*7.6+12; o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="22" rx="4" fill="%s"/><text x="%.1f" y="%.1f" fill="%s" text-anchor="middle">%s</text>'%(X(x)+dx-w/2,Y(y)+dy-11,w,bg,X(x)+dx,Y(y)+dy+5,c,s))
num={'g':1,'h':2,'i':3,'j':4,'k':5,'l':6}
for c in L['closures']:
    a,b=c['ends_xy']; n=c['id'] in num; o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="6"/>'%(X(a[0]),Y(a[1]),X(b[0]),Y(b[1]),'#1f4fd8' if n else '#222'))
    if n: x,y=X((a[0]+b[0])/2),Y((a[1]+b[1])/2); dx,dy={'g':(0,-22),'h':(0,24),'i':(-24,14),'j':(-24,-12),'k':(24,0),'l':(0,-24)}[c['id']]; o.append('<circle cx="%.1f" cy="%.1f" r="14" fill="#1f4fd8"/><text x="%.1f" y="%.1f" fill="#fff" font-weight="700" text-anchor="middle">%d</text>'%(x+dx,y+dy,x+dx,y+dy+5,num[c['id']]))
e=L['terrace_curb']; a,b=e['extend_from'],e['extend_to']; o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1f4fd8" stroke-width="5"/><circle cx="%.1f" cy="%.1f" r="14" fill="#1f4fd8"/><text x="%.1f" y="%.1f" fill="#fff" font-weight="700" text-anchor="middle">7</text>'%(X(a[0]),Y(a[1]),X(b[0]),Y(b[1]),X(21.1),Y(14.93)+22,X(21.1),Y(14.93)+27))
t(26.2,20.5,'Ev'); t(26.3,33,'Market'); t(37.4,31.2,'Toprak arsa 38 m²',bg='#5d3517'); t(33.1,41.2,'3 kat'); t(38.3,42.1,'2 kat, tek blok'); t(43.9,29.3,'2 kat'); t(39.5,37.6,'Açık zemin',bg='#3c7a35')
y=110
for h,s in(('Siyah çizgi','ikinci makette zaten olan kapılar'),('Mavi çizgi','yeni kapatmalar'),('Turuncu ev','yeri veya boyu değişen')): o.append('<text x="1065" y="%d" fill="#222"><tspan font-weight="700">%s:</tspan> %s</text>'%(y,h,s) if len(s)<24 else '<text x="1065" y="%d" fill="#222"><tspan font-weight="700">%s:</tspan></text><text x="1065" y="%d" fill="#222">%s</text>'%(y,h,y+20,s)); y+=32 if len(s)<24 else 50
y+=20; o.append('<text x="1065" y="%d" font-size="18" font-weight="700" fill="#1f4fd8">Yeni kapatmalar</text>'%y); y+=30
for n,h,s in((1,'Küçük parmaklıklı kapı','yukarı çıkan merdiven'),(2,'Dar parmaklıklı kapı','arsanın güneydoğusu'),(3,'Küçük sac kapı','ikinci merdivenin üstü'),(4,'Yarım metrelik tuğla duvar','üst sokağın köşesi'),(5,'İki kanatlı sac kapı','ev önü terasının doğu ucu'),(6,'Parmaklıklı kapı','evin yanındaki dar yol'),(7,'Alçak bordürün devamı','teras ile ev arası')): o.append('<circle cx="1077" cy="%d" r="13" fill="#1f4fd8"/><text x="1077" y="%d" fill="#fff" font-weight="700" text-anchor="middle">%d</text><text x="1100" y="%d" fill="#222" font-weight="700">%s</text><text x="1100" y="%d" fill="#555">%s</text>'%(y,y+5,n,y+1,h,y+20,s)); y+=54
o.append('</svg>'); open(V+'/maps/S1_option_A_r4.svg','w',encoding='utf8',newline='\n').write('\n'.join(o))
