# Draws the flat plans as SVG. Run with Blender's Python (used only as an interpreter); PNGs are made by headless Chrome.
import os; D=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
D_FILE=D+'check.py'; __name__='x'; exec(open(D+'check.py').read().replace('__file__','D_FILE'))
OUT=D+'../maps/'
FILL={1:'#ead9bd',2:'#d9b48c',3:'#c08e6a',4:'#a87355'}; FIN={1:'#ffe9a8',2:'#f7cf6b',3:'#e9b33f'}
def trace(m):
    """boundary loops of a boolean mask (0.1 m cells), simplified"""
    M=np.pad(m,1); E={}
    I,J=np.nonzero(M)
    for i,j in zip(I,J):
        for a,b,ok in(((i,j),(i+1,j),M[i,j-1]),((i+1,j),(i+1,j+1),M[i+1,j]),((i+1,j+1),(i,j+1),M[i,j+1]),((i,j+1),(i,j),M[i-1,j])):
            if not ok: E.setdefault(a,[]).append(b)
    loops=[]
    while E:
        s=next(iter(E)); p=[s]; c=s
        while True:
            n=E[c].pop(); 
            if not E[c]: del E[c]
            if n==s: break
            p.append(n); c=n
        if len(p)>12: loops.append([((x-1)/10,(y-1)/10) for x,y in p])
    return [dp(l+[l[0]],.16) for l in loops]
def dp(p,e):
    k=max(range(len(p)),key=lambda i:math.dist(p[0],p[i])); 
    return _dp(p[:k+1],e)[:-1]+_dp(p[k:],e) if 0<k<len(p)-1 else _dp(p,e)
def _dp(p,e):
    if len(p)<3: return p
    a,b=p[0],p[-1]; L=math.dist(a,b) or 1e-9
    d=[abs((b[0]-a[0])*(a[1]-q[1])-(a[0]-q[0])*(b[1]-a[1]))/L for q in p]; i=max(range(len(p)),key=d.__getitem__)
    return p[:1]+p[-1:] if d[i]<e else _dp(p[:i+1],e)[:-1]+_dp(p[i:],e)
SF=SURF[::2,::2]; ROAD=trace((SF==1)|(SF==2)); PATH=trace((SF==3)|(SF==4)); STAIR=trace(SF==5)
own0=build(A,False)[1]
EX={}
for k in sorted(set(own0.ravel())-{''}):
    m=own0==k; l=trace(m)
    if l: ii=np.nonzero(m); EX[k]=(l,int(np.median(ii[0]))/10,int(np.median(ii[1]))/10,B0[k]['est_storeys'])
class Map:
    def __init__(s,x0,y0,x1,y1,k,w,h,ox,oy): s.b=(x0,y0,x1,y1); s.k=k; s.o=[]; s.w,s.h,s.ox,s.oy=w,h,ox,oy
    def p(s,x,y): return s.ox+(x-s.b[0])*s.k, s.oy+(s.b[3]-y)*s.k
    def pts(s,q): return ' '.join('%.1f,%.1f'%s.p(*a[:2]) for a in q)
    def poly(s,q,f,st='none',w=1,ex=''): s.o.append(f'<polygon points="{s.pts(q)}" fill="{f}" stroke="{st}" stroke-width="{w}" {ex}/>')
    def loops(s,L,f,st='none',w=1,ex=''): s.o.append('<path d="'+' '.join('M'+' L'.join('%.1f %.1f'%s.p(*a) for a in l)+'Z' for l in L)+f'" fill="{f}" fill-rule="evenodd" stroke="{st}" stroke-width="{w}" {ex}/>')
    def line(s,q,st,w=2,ex=''): s.o.append(f'<polyline points="{s.pts(q)}" fill="none" stroke="{st}" stroke-width="{w}" {ex}/>')
    def text(s,x,y,t,z=15,c='#222',an='middle',b=0,halo=1,dx=0,dy=0):
        a,d=s.p(x,y); raw(s,a+dx,d+dy,t,z,c,an,b,halo)
def raw(s,x,y,t,z=15,c='#222',an='middle',b=0,halo=0):
    for i,l in enumerate(t.split('\n')):
        s.o.append(f'<text x="{x:.1f}" y="{y+i*z*1.2:.1f}" font-size="{z}" fill="{c}" text-anchor="{an}" font-weight="{700 if b else 400}" '+('stroke="#fff" stroke-width="4" paint-order="stroke" stroke-linejoin="round"' if halo else '')+f'>{l}</text>')
def box(s,x,y,t,z=15,c='#fff',bg='#222',an='middle'):
    ls=t.split('\n'); w=max(len(l) for l in ls)*z*.56+12; h=len(ls)*z*1.2+7; X=x-w/2 if an=='middle' else x
    s.o.append(f'<rect x="{X:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{bg}"/>'); raw(s,X+w/2,y-h/2+z*1.08,t,z,c,'middle',1)
def cone(s,x,y,a0,a1,L,c):
    q=[(x,y)]+[(x+L*math.cos(math.radians(a)),y+L*math.sin(math.radians(a))) for a in np.linspace(a0,a1,14)]
    s.poly(q,c,'none',1,'fill-opacity=".26"'); m=math.radians((a0+a1)/2); arrow(s,x,y,x+L*.93*math.cos(m),y+L*.93*math.sin(m),c,5)
def arrow(s,x0,y0,x1,y1,c,w=4,dash=''):
    a,b=s.p(x0,y0); e,f=s.p(x1,y1); t=math.atan2(f-b,e-a); z=w*3.2
    s.o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{e-z*.7*math.cos(t):.1f}" y2="{f-z*.7*math.sin(t):.1f}" stroke="{c}" stroke-width="{w}" {dash}/><polygon points="{e:.1f},{f:.1f} {e-z*math.cos(t-.42):.1f},{f-z*math.sin(t-.42):.1f} {e-z*math.cos(t+.42):.1f},{f-z*math.sin(t+.42):.1f}" fill="{c}"/>')
def disc(s,x,y,t,c,r=17):
    a,b=s.p(x,y); s.o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="3"/>'); raw(s,a,b+r*.38,t,r*1.15,'#fff','middle',1)
def ground(s):
    s.poly(R(0,0,60,60),'#ecebe0'); s.loops(PATH,'#d3d0c8'); s.loops([l for l in STAIR if not(48<l[0][0]<54 and 16<l[0][1]<20)],'#c4beb1'); s.loops(ROAD,'#aeb2b8')
def houses(s,o,lab=1,z=13):
    for k,(l,x,y,st) in EX.items():
        if k in (o or {}).get('removed',REMOVED): continue
        n=LOWERED[k][0] if k in LOWERED else st
        s.loops(l,FILL[n],'#7a5b45',1.4)
        if lab and (s.b[0]<x<s.b[2]) and (s.b[1]<y<s.b[3]) and k not in NOLAB: s.text(x,y,f'{n} kat',z,'#4a3527','middle',0,0)
    if o:
        for i,p,st,h,zb in o['new']:
            s.poly(p,'#bfe0f5' if i=='mkt' else FIN[st],'#1c5f8a' if i=='mkt' else '#8a6400',2.6)
            if lab and i!='mkt': s.text(sum(a[0] for a in p)/len(p),sum(a[1] for a in p)/len(p)-.2,f'yeni\n{st} kat' if min(abs(p[0][0]-p[2][0]),abs(p[0][1]-p[2][1]))>2.4 else f'{st} kat',z,'#5a4200','middle',1,0,0,-z*.5)
        for w in o['walls']: s.line(w,'#6b5b50',5)
NOLAB={'H1_PlayerHome','M1_Mercadinho','H3_CasaRosa'}
def steps(s,a,b,n,w=2.0,lab=''):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; px,py=-uy*w/2,ux*w/2
    s.poly([(a[0]+px,a[1]+py),(b[0]+px,b[1]+py),(b[0]-px,b[1]-py),(a[0]-px,a[1]-py)],'#fff','#444',1.5)
    for i in range(1,n): t=i/n; s.line([(a[0]+dx*t+px,a[1]+dy*t+py),(a[0]+dx*t-px,a[1]+dy*t-py)],'#444',1.3)
def gate(s,x,y,a,L=2.2):
    c,d=math.cos(math.radians(a))*L/2,math.sin(math.radians(a))*L/2; s.line([(x-c,y-d),(x+c,y+d)],'#c0392b',6,'stroke-dasharray="7 4"')
def dim(s,o,T,own,x,y,z,az,lab=(0,0)):
    c,d=math.cos(math.radians(az)),math.sin(math.radians(az)); r=width(T,own,x,y,z,c,d); px,py=-d,c
    a=(x+px*r[0][0],y+py*r[0][0]); b=(x-px*r[1][0],y-py*r[1][0]); s.line([a,b],'#0b3d91',2.5)
    for q in(a,b): s.line([(q[0]-c*.25,q[1]-d*.25),(q[0]+c*.25,q[1]+d*.25)],'#0b3d91',2.5)
    s.text((a[0]+b[0])/2+lab[0],(a[1]+b[1])/2+lab[1],('%.1f m'%(r[0][0]+r[1][0])).replace('.',','),15,'#0b3d91','middle',1)
def wrap(s,name,w,h,title,sub,body=''):
    t=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Segoe UI,Arial"><rect width="{w}" height="{h}" fill="#fff"/><defs><clipPath id="c"><rect x="{s.ox}" y="{s.oy}" width="{s.w}" height="{s.h}"/></clipPath></defs><text x="24" y="38" font-size="27" font-weight="700" fill="#1b1b1b">{title}</text><text x="24" y="64" font-size="16" fill="#555">{sub}</text><g clip-path="url(#c)">'+''.join(s.o)+f'</g><rect x="{s.ox}" y="{s.oy}" width="{s.w}" height="{s.h}" fill="none" stroke="#777" stroke-width="1.5"/>'+body+'</svg>'
    open(OUT+name+'.svg','w',encoding='utf-8').write(t)
def north(s,x,y): 
    s.o.append(f'<g transform="translate({x},{y})"><rect x="-24" y="-34" width="48" height="66" rx="5" fill="#fff" stroke="#888"/><polygon points="0,-26 11,4 0,-3 -11,4" fill="#222"/><text y="25" font-size="17" font-weight="700" text-anchor="middle">K</text></g>')
def scale(s,x,y,k): 
    s.o.append(f'<g transform="translate({x},{y})"><rect x="-10" y="-22" width="{10*k+52}" height="36" fill="#fff" stroke="#888" rx="4"/><rect width="{5*k}" height="7" fill="#222"/><rect x="{5*k}" width="{5*k}" height="7" fill="#fff" stroke="#222"/><text y="-6" font-size="13">0</text><text x="{5*k}" y="-6" font-size="13" text-anchor="middle">5</text><text x="{10*k}" y="-6" font-size="13" text-anchor="middle">10 m</text></g>')
CC={1:'#6a3d9a',2:'#0077b6',3:'#b8430f',4:'#1a7f37'}
def option(name,o,title,sub,col,moments,dims,gates,extra,mkfaces,h0=2.43,box4=(8,9,60,47),K=30,vz=62):
    x0,y0,x1,y1=box4; W,HH=(x1-x0)*K,(y1-y0)*K; s=Map(x0,y0,x1,y1,K,W,HH,20,80); T,own=build(o)
    ground(s)
    s.poly(LOT,'#a9d99a','#2e7d32',3); houses(s,o)
    for k in [q for q in o.get('removed',REMOVED) if q!='M1_Mercadinho']:
        s.loops(EX[k][0],'none','#2e7d32',2.2,'stroke-dasharray="8 6"')
    s.text(51.6,40.0,'ev kalkıyor\n(manzara açılır)',14,'#1f6b2b'); s.text(52.6,45.6,'ev kalkıyor',14,'#1f6b2b')
    if o is C: s.text(35.6,42.6,'ev kalkıyor\n(arsanın kuzeyi açık avlu)',14,'#1f6b2b')
    else: s.text(35.3,40.6,'(bugün 2 kat, 1 kata iner)',12.5,'#4a3527','middle',0,0,0,18)
    if o is not B: s.loops(EX['M1_Mercadinho'][0],'#e3ddd0','#8b8171',1.5,'stroke-dasharray="6 5"'); s.text(44.2,16.6,'eski market yeri\n(bu seçenekte sonraya kalır)',14,'#665')
    s.poly(R(31.3,29.6,32.9,34.9),'#fff3c4','#b58900',1.5,'stroke-dasharray="5 4" fill-opacity=".9"')
    for f,c in mkfaces: s.line(f,c,9)
    s.text(26.3,33.7,'MERCADINHO',21,'#0f4c75','middle',1,0); s.text(26.3,32.6,'1 kat · 9,7 × 7,8 m',15,'#0f4c75','middle',0,0)
    lx,ly=(41.15,30.1) if o is not B else (38.6,32.2); s.text(lx,ly,'BOŞ ARSA',19 if o is not B else 20,'#1b5e20','middle',1,0); s.text(lx,ly-.8,'10 × 6 m, düz',14,'#1b5e20','middle',0,0)
    s.text(26.8,21.6,'EV (oyuncu)',19,'#4a3527','middle',1,0); s.text(26.8,20.6,'3 kat',14,'#4a3527','middle',0,0); s.text(27,27.2,'1 kat',13,'#4a3527','middle',0,0)
    if o is A: s.line([(22,15.35),(37,15.35)],'#6b5b50',5)
    elif o is C: s.line([(22,15.35),(37,15.35)],'#7aa35a',5,'stroke-dasharray="3 5"'); s.text(31.6,14.0,'duvar kalkıyor: alçak kenar + bitki',14,'#3f6b25')
    else: s.line([(22,15.35),(25.9,15.35),(25.9,14.3),(37,14.3)],'#6b5b50',5)
    s.text(33.5,10.0,'RUA PRINCIPAL (geniş kalan tek yol)',17,'#333','middle',1)
    for g in gates: gate(s,*g)
    rt=o['route']
    if o is C:
        s.line(o['passage'],'#777',4,'stroke-dasharray="4 7"'); s.text(17.0,37.6,'kapılı geçit\n1,5 m',13,'#444','middle',1)
    s.line(rt,'#fff',11,'stroke-linejoin="round"'); s.line(rt,col,6,'stroke-linejoin="round"')
    inn=[rt[-1]]+(B_IN if o is B else A_IN)[1:]; s.line(inn,col,5,'stroke-dasharray="3 9" stroke-linecap="round"')
    for i,j,n in o['stairs']: steps(s,rt[i],rt[j],n,1.9)
    for i,j,n in o['stairs']: arrow(s,*rt[i][:2],*rt[j][:2],col,4)
    for m in moments: 
        n,x,y,a0,a1,L,lx,ly=m; cone(s,x,y,a0,a1,L,CC[n])
    for d in dims: dim(s,o,T,own,*d)
    for x,y,t,z,c in extra: box(s,*s.p(x,y),t,z,'#fff',c)
    if o is C:
        for x,y in POCKETS: a,b=s.p(x,y); s.o.append(f'<circle cx="{a}" cy="{b}" r="19" fill="#ffd400" stroke="#7a5c00" stroke-width="3" stroke-dasharray="6 4"/>'); raw(s,a,b+8,'?',23,'#5a4200','middle',1)
    for m in moments: disc(s,m[6],m[7],str(m[0]),CC[m[0]]) 
    a,b=s.p(*rt[0][:2]); s.o.append(f'<circle cx="{a}" cy="{b}" r="9" fill="{col}" stroke="#fff" stroke-width="3"/>'); 
    north(s,s.ox+W-40,s.oy+48); scale(s,s.ox+22,s.oy+HH-24,K)
    # bottom strip: height profile + legend
    q=Map(0,0,1,1,1,0,0,0,0); X0,Y0=95,80+HH+205; PL=sum(math.dist(a[:2],b[:2]) for a,b in zip(rt,rt[1:])); px=lambda d:X0+d*min(14.6,700/PL); py=lambda z:Y0-(z-1)*vz
    acc=[0]; 
    for a,b in zip(rt,rt[1:]): acc.append(acc[-1]+math.dist(a[:2],b[:2]))
    raw(q,24,80+HH+34,'Yürüyüş boyunca yükseklik (ev kapısı = 0)',17,'#222','start',1)
    for z,t in((h0,'0'),*(((max(r[2] for r in rt),'+3,3 m'),) if o is C else ()),(LOTZ,'+0,8 m'),(min(r[2] for r in rt),('%.1f m'%(min(r[2] for r in rt)-h0)).replace('.',',').replace('-','−'))):
        q.o.append(f'<line x1="{X0}" x2="{px(acc[-1])}" y1="{py(z)}" y2="{py(z)}" stroke="#ccc" stroke-dasharray="4 4"/>'); raw(q,X0-8,py(z)+5,t,14,'#444','end')
    pr=' '.join('%.1f,%.1f'%(px(d),py(r[2])) for d,r in zip(acc,rt)); q.o.append(f'<polygon points="{X0},{Y0+8} {pr} {px(acc[-1]):.1f},{Y0+8}" fill="{col}" fill-opacity=".12"/><polyline points="{pr}" fill="none" stroke="{col}" stroke-width="4"/>')
    for i,j,n in o['stairs']:
        q.o.append(f'<line x1="{px(acc[i]):.1f}" y1="{py(rt[i][2]):.1f}" x2="{px(acc[j]):.1f}" y2="{py(rt[j][2]):.1f}" stroke="#222" stroke-width="6"/>'); raw(q,px((acc[i]+acc[j])/2),py(max(rt[i][2],rt[j][2]))-12,f'{n} basamak',13,'#222')
    for d in range(0,90,10):
        if d<=acc[-1]: raw(q,px(d),Y0+25,f'{d} m',13,'#555')
    LX=880; LY=80+HH+30
    def item(i,sv,t): 
        x=LX+(i%2)*350; y=LY+(i//2)*31; q.o.append(f'<g transform="translate({x},{y-13})">{sv}</g>'); raw(q,x+48,y,t,15,'#222','start')
    sw=lambda f,c:f'<rect width="36" height="17" fill="{f}" stroke="{c}" stroke-width="2"/>'
    item(0,''.join(f'<rect x="{i*12}" width="12" height="17" fill="{FILL[i+1]}" stroke="#7a5b45"/>' for i in range(3)),'mevcut ev (1 / 2 / 3 kat)'); item(1,sw(FIN[2],'#8a6400'),'yeni ya da ek ev')
    item(2,f'<line x1="0" x2="36" y1="9" y2="9" stroke="{col}" stroke-width="6"/>','yürüme çizgisi'); item(3,'<line x1="0" x2="36" y1="9" y2="9" stroke="#0b3d91" stroke-width="3"/>','duvardan duvara genişlik')
    item(4,'<path d="M0 17L36 3L36 17Z" fill="#1a7f37" fill-opacity=".4"/>','1–4: bakış anı ve yönü'); item(5,'<line x1="0" x2="36" y1="9" y2="9" stroke="#c0392b" stroke-width="6" stroke-dasharray="7 4"/>','kapalı geçiş (kapı, eşya, duvar)')
    item(6,'<line x1="0" x2="36" y1="9" y2="9" stroke="#e36209" stroke-width="8"/>','market dükkân cephesi'); item(7,'<line x1="0" x2="36" y1="9" y2="9" stroke="#0096c7" stroke-width="8"/>','market penceresi (top buraya)')
    item(8,'<rect width="36" height="17" fill="#fff3c4" stroke="#b58900" stroke-dasharray="5 4"/>','konuşma alanı (3 kişi)'); item(9,'<rect width="36" height="17" fill="none" stroke="#2e7d32" stroke-width="2" stroke-dasharray="6 4"/>','kaldırılan ev')
    if o is C: item(10,'<circle cx="18" cy="8" r="11" fill="#ffd400" stroke="#7a5c00" stroke-width="2" stroke-dasharray="4 3"/>','boş bırakılan keşif yeri')
    wrap(s,name,W+40,80+HH+250,title,sub,''.join(q.o))
option('S1_option_A_west',A,'Seçenek A — Batı kıvrımı','Evden batıya çık, komşu evlerin arasından tırman, marketin önünden geçip arsaya gir. Yaklaşık 45 m. Ölçüler plan önerisidir.','#d1495b',
 [(1,23.4,16.45,165,195,2.6,24.0,14.2),(2,21.1,16.3,291,299,7.2,22.6,11.6),(3,15.4,30.2,95,152,6.6,13.7,31.0),(4,38.3,30.0,30,75,13.5,36.6,28.95)],
 [(24.4,16.4,2.43,180,(0,1.55)),(18.2,17.6,1.35,180,(0,1.75)),(15.05,21.9,1.6,92,(-.2,.45)),(14.75,28.3,2.05,80,(-.4,-.75)),(23.3,37.9,3.2,0,(.0,.0)),(28.0,37.85,3.2,0,(0,0))],
 [(15.0,13.3,0,2.8),(11.9,16.0,90,2.2),(13.4,25.1,90,1.0),(13.2,34.6,-50,2.4),(43.4,37.6,55,3.0),(46.8,32.2,0,3.4)],
 [(20.9,19.7,'7 basamak iner\n−1,1 m',14,'#444'),(19.9,32.55,'7 basamak çıkar\n+1,1 m',14,'#444')],
 [([(22.4,36.92),(31.15,36.92)],'#e36209'),([(31.15,30.2),(31.15,36.92)],'#0096c7')])
option('S1_option_B_east',B,'Seçenek B — Doğu merdiveni','Evden doğuya çık, merdivenle in, eski market yerindeki dar geçitten geç, tırmanıp arsaya alttan gir. Yaklaşık 47 m. Ölçüler plan önerisidir.','#6f2dbd',
 [(1,28.4,15.65,-14,14,4.6,26.6,13.2),(2,48.4,19.2,262,281,9.4,48.4,21.35),(3,53.2,21.3,82,112,8.2,54.9,21.9),(4,43.6,30.6,40,95,13.5,44.0,29.1)],
 [(29.4,15.65,2.43,0,(.0,-2.1)),(35.9,15.65,2.43,0,(0,-1.9)),(42.6,19.4,1.05,0,(0,0)),(53.15,22.4,1.7,90,(-1.5,.5)),(51.4,27.1,2.8,130,(-1.5,-.4))],
 [(22.1,16.4,90,2.2),(38.35,14.5,0,2.4),(48.4,17.2,0,2.6),(53.95,16.9,0,1.6),(31.6,37.9,90,2.0),(43.4,37.6,55,3.0),(56.4,29.6,-45,2.4)],
 [(38.3,12.1,'9 basamak iner\n−1,4 m',14,'#444'),(57.1,25.7,'6 basamak\n+1,0 m',14,'#444'),(47.7,26.9,'6 basamak\n+1,0 m',14,'#444')],
 [([(31.15,29.2),(31.15,32.4)],'#0096c7'),([(31.15,32.4),(31.15,36.92),(28.6,36.92)],'#e36209')])
POCKETS=[(13.35,25.05),(9.0,38.3),(21.3,49.6)]
option('S1_option_A_long_r2',C,'Seçenek A, 2. sürüm — Batı kıvrımı, uzun yol','Üst setten dolaşır. Yaklaşık 76 m (ilk A: 45 m). Evin önündeki duvar yok. Ölçüler plan önerisidir.','#d1495b',
 [(1,25.45,16.2,269.5,282,8.2,27.9,12.4),(2,19.9,17.45,172,188,4.6,17.9,19.75),(3,15.0,31.8,95,152,7.4,16.6,29.6),(4,33.2,35.8,25,65,14.0,33.6,34.4)],
 [(18.0,17.6,1.35,180,(0,.0)),(15.05,21.9,1.6,92,(-.2,.45)),(10.05,46.8,5.5,100,(.2,-.55)),(13.6,49.45,5.6,0,(0,.0)),(22.95,44.2,3.6,-88,(.2,.5)),(27.8,37.8,3.2,0,(0,0))],
 [(15.0,13.3,0,2.8),(11.9,16.0,90,2.2),(13.0,24.2,90,1.0),(17.8,35.95,-38,1.5),(8.0,41.6,90,1.8),(23.6,50.6,0,2.6),(43.4,37.6,55,3.0),(46.8,32.2,0,3.4)],
 [(20.9,19.7,'7 basamak iner\n−1,1 m',14,'#444'),(10.6,33.4,'11 basamak çıkar\n+1,8 m',14,'#444'),(18.9,51.0,'10 basamak iner\n−1,6 m',14,'#444')],
 [([(22.4,36.92),(31.15,36.92)],'#e36209'),([(31.15,30.2),(31.15,36.92)],'#0096c7')],box4=(4,9,56,57),K=29,vz=31)
# ------------------------------------------------ master map
K=17; s=Map(-1,-1,61,61,K,62*K,62*K,20,80); ground(s); s.poly(LOT,'#a9d99a','#2e7d32',2.5)
for k,(l,x,y,st) in EX.items():
    if k in C['removed']: s.loops(l,'none','#2e7d32',2,'stroke-dasharray="7 5"'); continue
    fx=k[:2] in('H1','H2','H3','H4'); s.loops(l,'#f3c6a5' if fx else '#cfcac0','#a34d12' if fx else '#8b857a',2.5 if fx else 1.2)
s.poly(MARKET,'#bfe0f5','#1c5f8a',2.5)
cone(s,33.2,35.8,25,65,25,'#1a7f37'); cone(s,25.45,16.2,269.5,282,16,'#0077b6'); cone(s,15.0,31.8,95,152,14,'#b8430f')
for o,c in((C,'#d1495b'),): s.line(o['route'],'#fff',8); s.line(o['route'],c,4.5,'stroke-dasharray="11 6"')
s.text(26.6,20.6,'EV BLOĞU\n(sabit kalsın: öneri)',15,'#7a3407','middle',1); s.text(26.3,32.6,'MARKET',17,'#0f4c75','middle',1); s.text(38.4,31.5,'ARSA',16,'#1b5e20','middle',1)
s.text(30,9.4,'RUA PRINCIPAL · tek geniş yol',15,'#222','middle',1)
s.text(52.5,56,'YUKARI YAMAÇ\nana manzara yönü',16,'#14602a','middle',1); s.text(27.2,3.6,'AŞAĞI MANZARA',15,'#005b8c','middle',1); s.text(8,50,'ÜST SET\nüst üste evler',15,'#8a3109','middle',1)
s.text(11.2,28.6,'SEÇİLEN YOL\n(batı, uzun)',15,'#b0303f','middle',1)
for x,y,t in((6,11,'−1,5'),(29,14.6,'0'),(44,16,'−1,4'),(37.5,33.6,'+0,8 (öneri)'),(12.6,40.2,'+2,4'),(29.5,57.8,'+2,1'),(58,52.4,'+3,6')): box(s,*s.p(x,y),t+(' m' if '(' not in t else ''),12,'#fff','#555')
north(s,s.ox+62*K-36,s.oy+44); scale(s,s.ox+20,s.oy+62*K-22,K)
q=Map(0,0,1,1,1,0,0,0,0); X=1110
raw(q,X,112,'Üç katmanlı yamaç',21,'#222','start',1)
cx,cy=X+225,350
for r,f in((215,'#dfe6da'),(150,'#d9c3a8'),(62,'#f0a873')): q.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{f}" stroke="#fff" stroke-width="2"/>')
def wedge(a0,a1,r,c):
    p=[(cx,cy)]+[(cx+r*math.cos(math.radians(a)),cy-r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,16)]; q.o.append('<polygon points="'+' '.join('%.1f,%.1f'%z for z in p)+f'" fill="{c}" fill-opacity=".38" stroke="{c}" stroke-width="2"/>')
wedge(25,80,215,'#1a7f37'); wedge(268,284,215,'#0077b6'); wedge(95,152,215,'#b8430f'); q.o.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="#222"/>')
raw(q,cx,cy+38,'0–40 m',15,'#222','middle',1,1); raw(q,cx-62,cy+108,'40–120 m',15,'#222','middle',1,1); raw(q,cx-92,cy+172,'120 m +',15,'#222','middle',1,1)
raw(q,cx+72,cy-140,'ana\nmanzara',14,'#0f5223','middle',1,1); raw(q,cx-84,cy-132,'üst set\nevleri',14,'#8a3109','middle',1,1); raw(q,cx+34,cy+196,'aşağı',14,'#005b8c','middle',1,1)
T1=[('0–40 m','gerçek evler','#f0a873'),('40–120 m','sade, birbirine değen evler; toprak görünmez','#d9c3a8'),('120 m +','basit ev dokusu, orman, kaya, pus','#dfe6da')]
for i,(a,b,c) in enumerate(T1): q.o.append(f'<rect x="{X}" y="{592+i*31}" width="26" height="18" fill="{c}" stroke="#888"/>'); raw(q,X+36,606+i*31,a+': '+b,15,'#222','start')
raw(q,X,694,'Ayrıntı yalnızca renkli yönlerde yapılır. Halkalar ölçekli değil.',14,'#555','start')
raw(q,X,742,'Harita işaretleri',21,'#222','start',1)
L=[('<rect width="34" height="17" fill="#f3c6a5" stroke="#a34d12" stroke-width="2"/>','sabit kalması önerilen ev bloğu (karar açık)'),('<rect width="34" height="17" fill="#cfcac0" stroke="#8b857a"/>','bugünkü evler: girilmez, gerekirse taşınır'),('<rect width="34" height="17" fill="none" stroke="#2e7d32" stroke-width="2" stroke-dasharray="6 4"/>','kalkan ev ya da eski market'),
 ('<line x2="34" y1="9" y2="9" stroke="#d1495b" stroke-width="5" stroke-dasharray="9 5"/>','seçilen yol (A, 2. sürüm)'),('<rect width="34" height="17" rx="3" fill="#555"/>','zemin yüksekliği (ev kapısı = 0)')]
for i,(a,b) in enumerate(L): q.o.append(f'<g transform="translate({X},{762+i*32})">{a}</g>'); raw(q,X+46,776+i*32,b,15,'#222','start')
raw(q,X,990,'Sonraki sahnelere ayrılan yerler',21,'#222','start',1)
raw(q,X,1018,'Henüz tanımlı sahne yok. Gri evlerin olduğu alanlar serbest\nduruyor; doğu tarafı ve eski market yeri ilk yedek alan.\nBu harita hikâye büyüdükçe değişebilir.',15,'#333','start')
wrap(s,'S1_master_map',1600,80+62*K+20,'Ana harita — ortak mahalle (hafif taslak)','60 × 60 m çekirdek. Yukarısı kuzey ve yokuş yukarı. Yalnızca ana yollar, yükseklikler, işaret noktaları ve bakış yönleri.',''.join(q.o))
