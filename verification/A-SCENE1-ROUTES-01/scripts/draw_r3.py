# Draws revision 3 as SVG with the helpers of draw.py (its older maps are not rewritten).
import os; D=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; __name__='x'
_s=open(D+'draw.py',encoding='utf-8').read(); exec(_s[:_s.index("option('S1_option_A_west'")]); exec(open(D+'layout_r3.py').read())
K=29; box4=(4,9,56,57); x0,y0,x1,y1=box4; W,HH=(x1-x0)*K,(y1-y0)*K; s=Map(x0,y0,x1,y1,K,W,HH,20,80); o=D3; rt=o['route']; col='#d1495b'
ADD={'D0','D1','E1','E2','E3','E4','E5','F1','F2','F3','F4','F5','F6','F7'}; NF={1:'#f9b98a',2:'#ee8f55'}
ground(s); s.poly(LOT,'#a9d99a','#2e7d32',3)
for q,z in LOW3: s.poly(q,'#d5dfae','#7d8f3a',1.8)
houses(s,dict(o,new=[]))
for i,p,st,h,zb in o['new']:
    s.poly(p,'#bfe0f5' if i=='mkt' else (NF if i in ADD else FIN)[st],'#1c5f8a' if i=='mkt' else '#9a4310' if i in ADD else '#8a6400',2.6)
    if i=='mkt': continue
    a=sum(inp[0] for inp in p)/len(p); b=sum(inp[1] for inp in p)/len(p); a,b={'C1':(20.7,43.4),'C2':(11.2,53.2),'E2':(17.2,39.3),'D1':(13.55,19.6),'E3':(7.9,42.4)}.get(i,(a,b)); s.text(a,b-.2,f'{st} kat',13,'#5a2a00' if i in ADD else '#5a4200','middle',1,0)
for q in OVER3: s.poly(q,'none','#9a4310',2,'stroke-dasharray="3 3"')
for k in ('S5B_E01','S5B_E03','CL08_D03'): s.loops(EX[k][0],'none','#2e7d32',1.6,'stroke-dasharray="8 6" stroke-opacity=".55"')
s.loops(EX['M1_Mercadinho'][0],'#e3ddd0','#8b8171',1.5,'stroke-dasharray="6 5"'); s.text(44.2,16.6,'eski market yeri\n(sonraya kalır)',14,'#665')
s.poly(R(31.3,29.6,32.9,34.9),'#fff3c4','#b58900',1.5,'stroke-dasharray="5 4" fill-opacity=".9"')
s.line([(22.4,36.92),(31.15,36.92)],'#e36209',9); s.line([(31.15,30.2),(31.15,36.92)],'#0096c7',9)
s.text(26.3,33.7,'MERCADINHO',21,'#0f4c75','middle',1,0); s.text(26.3,32.6,'1 kat · 9,7 × 7,8 m',15,'#0f4c75','middle',0,0)
s.text(41.0,30.1,'BOŞ ARSA',19,'#1b5e20','middle',1,0); s.text(41.0,29.3,'10 × 6 m, düz',14,'#1b5e20','middle',0,0)
s.text(26.8,21.6,'EV (oyuncu)',19,'#4a3527','middle',1,0); s.text(26.8,20.6,'3 kat',14,'#4a3527','middle',0,0); s.text(27,27.2,'1 kat',13,'#4a3527','middle',0,0)
s.line([(22,15.35),(37,15.35)],'#7aa35a',5,'stroke-dasharray="3 5"'); s.text(31.6,14.0,'alçak kenar + bitki',14,'#3f6b25'); s.text(33.5,10.0,'RUA PRINCIPAL (geniş kalan tek yol)',17,'#333','middle',1)
s.text(41.6,39.2,'alçak bahçe setleri, en çok 0,8 m',13,'#4d5a1c','middle',1,0)
s.line(o['passage'],'#777',4,'stroke-dasharray="4 7"')
s.line(rt,'#fff',11,'stroke-linejoin="round"'); s.line(rt,col,6,'stroke-linejoin="round"'); s.line([rt[-1]]+A_IN[1:],col,5,'stroke-dasharray="3 9" stroke-linecap="round"')
for i,j,n in o['stairs']: steps(s,rt[i],rt[j],n,1.9); arrow(s,*rt[i][:2],*rt[j][:2],col,4)
steps(s,*ALLEY3,1.4)
CK={'sac':'#5b6770','half':'#b5532d','bars':'#7b2cbf','gate':'#c0392b','brick':'#b5532d'}
for k,a,b,h,v in CLOSE3: s.line([a,b],CK[k],8,'stroke-dasharray="4 4"' if v else '')
for n,x,y,a0,a1,L in((1,25.45,16.2,269.5,282,8.2),(2,19.3,17.5,172,188,4.4),(3,15.4,31.2,95,152,6.6),(4,33.2,35.8,22,62,13.0)): cone(s,x,y,a0,a1,L,CC[n])
def dw(a,b,t,off=(0,0)):
    s.line([a,b],'#0b3d91',2.5); s.text((a[0]+b[0])/2+off[0],(a[1]+b[1])/2+off[1],t,15,'#0b3d91','middle',1)
# widths copied from check_r3_output.txt (measured on the real walls, not on roof edges)
dw((18.1,16.4),(18.2,19.0),'2,6 m',(0,.05)); dw((14.5,20.7),(16.9,20.7),'2,4 m',(0,-.75)); dw((14.2,28.4),(16.8,28.4),'2,6 m',(0,-.75)); dw((9.2,42.8),(11.56,42.8),'2,4 m',(0,-.75)); dw((14.5,50.4),(14.4,47.6),'2,8 m',(-.0,-.1)); dw((22.7,45.2),(24.95,45.2),'2,3 m',(0,.3)); dw((29.3,36.92),(29.3,39.04),'2,1 m',(0,.35))
for x,y,t in((20.9,20.0,'7 basamak iner'),(7.0,31.6,'11 basamak çıkar'),(18.4,54.5,'10 basamak iner')): box(s,*s.p(x,y),t,14,'#fff','#444')
for i,(x,y) in enumerate(SPOTS3): a,b=s.p(x,y); s.o.append(f'<circle cx="{a}" cy="{b}" r="17" fill="#ffd400" stroke="#7a5c00" stroke-width="3" stroke-dasharray="6 4"/>'); raw(s,a,b+8,'?',21,'#5a4200','middle',1)
for x,y,t in((15.1,14.6,'a'),(12.1,24.5,'b'),(24.4,54.1,'c'),(18.6,36.0,'d'),(48.0,33.1,'e'),(49.2,40.5,'f'),(42.4,49.0,'g')):
    a,b=s.p(x,y); s.o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="13" fill="#fff" stroke="#222" stroke-width="2.5"/>'); raw(s,a,b+5.5,t,17,'#111','middle',1)
for n,x,y in((1,27.9,12.4),(2,17.6,15.4),(3,17.6,29.6),(4,33.6,34.4)): disc(s,x,y,str(n),CC[n])
a,b=s.p(*rt[0][:2]); s.o.append(f'<circle cx="{a}" cy="{b}" r="9" fill="{col}" stroke="#fff" stroke-width="3"/>'); north(s,s.ox+W-40,s.oy+48); scale(s,s.ox+22,s.oy+HH-24,K)
q=Map(0,0,1,1,1,0,0,0,0); Y=80+HH+34
raw(q,24,Y,'Kapalı yerlere ne geliyor',18,'#222','start',1)
for i,(l,t) in enumerate((('a','sac kapı, iki evin arasında'),('b','yarım tuğla duvar ve demir kapı, arkası görünür'),('c','parmaklıklı kapı, arkasında yokuş'),('d','kapılı dar geçit (gidişte kapalı)'),('e','tuğla duvar, iki evin arasında'),('f','parmaklıklı kapı, arkasında sokak'),('g','yukarı çıkan dar merdiven (yalnızca görünür)'))):
    q.o.append(f'<circle cx="37" cy="{Y+27+i*29}" r="12" fill="#fff" stroke="#222" stroke-width="2"/>'); raw(q,37,Y+32+i*29,l,16,'#111','middle',1); raw(q,60,Y+32+i*29,t,15,'#222','start')
raw(q,540,Y,'Sokak genişliği, ev önü hariç',18,'#222','start',1)
for r,(nm,v) in enumerate((('2. sürüm (yürüdüğün)',(20,24,56)),('3. sürüm',(66,18,16)))):
    x=540; y=Y+48+r*62; raw(q,540,y-9,nm,15,'#222','start')
    for p,c in zip(v,('#2a9d8f','#e9c46a','#e76f51')): q.o.append(f'<rect x="{x}" y="{y}" width="{p*3.7:.0f}" height="26" fill="{c}"/>'); raw(q,x+p*1.85,y+19,f'%{p}',15,'#111','middle',1); x+=p*3.7
for i,(c,t) in enumerate((('#2a9d8f','3,5 m ve altı'),('#e9c46a','3,5–5 m'),('#e76f51','5 m üstü'))): q.o.append(f'<rect x="{540+i*125}" y="{Y+162}" width="16" height="16" fill="{c}"/>'); raw(q,561+i*125,Y+175,t,14,'#222','start')
raw(q,540,Y+206,'Ölçüler gerçek duvarlardan; harita çatı çıkıntılarını da gösterir.',12.5,'#555','start')
sw=lambda f,c,e='':f'<rect width="36" height="17" fill="{f}" stroke="{c}" stroke-width="2" {e}/>'
L=[(sw(NF[2],'#9a4310'),'bu sürümde eklenen ev'),(sw(FIN[2],'#8a6400'),'2. sürümden kalan yeni ev'),(sw(FILL[3],'#7a5b45'),'mevcut ev'),(sw('none','#9a4310','stroke-dasharray="3 3"'),'sokağa taşan üst kat (0,5 m)'),(sw('none','#2e7d32','stroke-dasharray="7 5"'),'2. sürümde kaldırılan ev'),('<line x2="36" y1="9" y2="9" stroke="#0b3d91" stroke-width="3"/>','duvardan duvara genişlik'),('<circle cx="18" cy="8" r="11" fill="#ffd400" stroke="#7a5c00" stroke-width="2" stroke-dasharray="4 3"/>','boş bırakılan keşif yeri')]
for i,(v,t) in enumerate(L): q.o.append(f'<g transform="translate(1010,{Y-14+i*31})">{v}</g>'); raw(q,1058,Y+i*31,t,15,'#222','start')
wrap(s,'S1_option_A_r3',W+40,80+HH+260,'Seçenek A, 3. sürüm — aynı yol, daha sıkı mahalle','Yaklaşık 74 m. Sokaklar daraldı, evler birbirine değiyor, arsanın kuzeyi doldu. Ölçüler plan önerisidir.',''.join(q.o))
