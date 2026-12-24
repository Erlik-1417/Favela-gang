# Sheet for the revision 5 proposal: labelled map plus two previews. Usage: blender -b --factory-startup --python draw_r5.py -- <folder with map5.png, r5_door.png, r5_lot.png> ; writes sheet.svg there
import json,sys,os,base64,math
I=sys.argv[-1]; H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); src=open(H+'/plan_r5.py',encoding='utf8').read(); ns={}
for l in src.split('\n'):
    if l.startswith(('TRENCH=','FENCE=','CURB=','FATHER=','ZONES=')): exec(l,ns)
L=json.load(open(H+'/../../A-SCENE1-MOCKUP-03/data/mockup_layout.json',encoding='utf8'))
b64=lambda f:base64.b64encode(open(I+'/'+f,'rb').read()).decode()
X=lambda x:(x-3)*20+20; Y=lambda y:(60-y)*20+90; pts=lambda q:' '.join('%.1f,%.1f'%(X(a[0]),Y(a[1])) for a in q)
o=['<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="1150" font-family="Segoe UI,Arial" font-size="15"><rect width="1700" height="1150" fill="#f4f2ee"/><defs><clipPath id="c"><rect x="20" y="90" width="1020" height="1040"/></clipPath></defs><text x="20" y="38" font-size="25" font-weight="700" fill="#222">Sahne 1: kazı ve açık alanlar (5. plan önerisi)</text><text x="20" y="66" fill="#555">3 yaşındaki hali. Bilgisayarda ölçüldü; Unity’de henüz kurulmadı. Kazı görünüşleri taslaktır.</text><g clip-path="url(#c)"><image x="20" y="90" width="1020" height="1040" href="data:image/png;base64,%s"/>'%b64('map5.png')]
for q in ns['ZONES'].values(): o.append('<polygon points="%s" fill="#f2c230" fill-opacity=".75"/>'%pts(q))
for q in ns['FATHER'].values(): o.append('<polyline points="%s" stroke="#b07800" stroke-width="4" stroke-dasharray="4 5" fill="none"/>'%pts(q))
o.append('<polygon points="%s" fill="#9a6236"/>'%pts(L['lot']['polygon_xy']))
for q in ns['TRENCH']: o.append('<polygon points="%s" fill="#6b3413"/>'%pts(q))
for q in ns['FENCE']: o.append('<polyline points="%s" stroke="#ff5a00" stroke-width="5" fill="none"/>'%pts(q))
for q in ns['CURB']: o.append('<polyline points="%s" stroke="#fff" stroke-width="5" fill="none"/>'%pts(q))
for c in L['closures']:
    if c['id'] not in 'kcf': o.append('<polyline points="%s" stroke="#222" stroke-width="6"/>'%pts(c['ends_xy']))
o.append('<polyline points="%s" fill="none" stroke="#d6204e" stroke-width="4" stroke-dasharray="9 6"/>'%pts(L['route_out']+L['route_into_lot'][1:]))
o.append('<polyline points="25.45,0" fill="none"/><polyline points="%s" fill="none" stroke="#1f4fd8" stroke-width="3.5" stroke-dasharray="3 6"/></g>'%pts([(25.45,16.2),(30.6,16.6),(31.7,19),(31.7,23.4),(31.1,25.5),(31.1,28),(31.45,29.2),(33.2,31.0)]))
def t(x,y,s,bg='#333',c='#fff'): w=len(s)*7.7+12; o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="22" rx="4" fill="%s"/><text x="%.1f" y="%.1f" fill="%s" text-anchor="middle">%s</text>'%(X(x)-w/2,Y(y)-11,w,bg,X(x),Y(y)+5,c,s))
def n(x,y,k,bg='#b07800'): o.append('<circle cx="%.1f" cy="%.1f" r="14" fill="%s"/><text x="%.1f" y="%.1f" fill="#fff" font-weight="700" text-anchor="middle">%s</text>'%(X(x),Y(y),bg,X(x),Y(y)+5,k))
t(25.8,21,'Ev'); t(26,33,'Market'); t(37.4,31.2,'Toprak arsa','#5d3517'); t(34.6,13.4,'Kazı','#6b3413'); t(42,37,'Açık zemin','#3c7a35')
n(25.2,13.8,'1'); n(24.5,54.6,'2'); n(49.8,40.6,'3')
o.append('<image x="1070" y="90" width="610" height="285" href="data:image/png;base64,%s"/><text x="1070" y="398" fill="#222"><tspan font-weight="700">Kapının önünden:</tspan> sac kapı yerine kazı</text>'%b64('r5_door.png'))
o.append('<image x="1070" y="415" width="610" height="285" href="data:image/png;base64,%s"/><text x="1070" y="723" fill="#222"><tspan font-weight="700">Arsadan:</tspan> aynı kazının öbür ucu, marketin yanında</text>'%b64('r5_lot.png'))
y=768
for k,h,s in(('#d6204e','Kırmızı kesikli','bugünkü yol, 74 m'),('#1f4fd8','Mavi noktalı','kazı bitince açılacak kısa yol, yaklaşık 20 m'),('#6b3413','Kahverengi şerit','hendek; turuncu çizgi file'),('#f2c230','Sarı alan','oyuncu girebilir, baba seslenir'),('#b07800','Sarı alanın noktalı çizgisi','çocuk burada geri döner'),('#222','Siyah çizgi','kalan kapı ve duvarlar')): o.append('<rect x="1070" y="%d" width="26" height="10" fill="%s"/><text x="1108" y="%d" fill="#222"><tspan font-weight="700">%s:</tspan> %s</text>'%(y-9,k,y,h,s)); y+=28
y+=14
for k,h,s in((1,'Evin önündeki cadde','“Oğlum, yola çıkma!”'),(2,'Üst sokak','“Oğlum, uzaklaşma!”'),(3,'Arsanın doğusu','“Gel buraya, oğlum!”')): o.append('<circle cx="1084" cy="%d" r="14" fill="#b07800"/><text x="1084" y="%d" fill="#fff" font-weight="700" text-anchor="middle">%d</text><text x="1108" y="%d" fill="#222"><tspan font-weight="700">%s:</tspan> %s</text>'%(y-5,y,k,y,h,s)); y+=36
o.append('</svg>'); open(I+'/sheet.svg','w',encoding='utf8').write('\n'.join(o))
