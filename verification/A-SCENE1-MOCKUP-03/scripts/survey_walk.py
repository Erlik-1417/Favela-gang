import math
def walk(pts,step=.8):
    s=0
    for a,b in zip(pts,pts[1:]):
        l=math.dist(a[:2],b[:2]); n=max(1,round(l/step))
        for i in range(n):
            t=i/n; yield s+l*t,[a[k]+(b[k]-a[k])*t for k in range(3)],math.atan2(b[1]-a[1],b[0]-a[0])
        s+=l
    yield s,pts[-1],math.atan2(b[1]-a[1],b[0]-a[0])
