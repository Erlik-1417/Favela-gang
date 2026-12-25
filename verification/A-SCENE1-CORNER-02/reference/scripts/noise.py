import numpy as np
def h13(x,y,z):
    x,y,z=[np.mod(q*np.float32(.1031),1) for q in(x,y,z)]; d=x*(z+31.32)+y*(y+31.32)+z*(x+31.32); x,y,z=x+d,y+d,z+d; return np.mod((x+y)*z,1)
def vn(x,y,z):
    x,y,z=[np.asarray(q,"f8") for q in np.broadcast_arrays(x,y,z)]; i,j,k=np.floor(x),np.floor(y),np.floor(z); f=[q*q*(3-2*q) for q in(x-i,y-j,z-k)]; r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+h13(i+a,j+b,k+c)*(f[0] if a else 1-f[0])*(f[1] if b else 1-f[1])*(f[2] if c else 1-f[2])
    return r
def fbm(x,y,z): return (.5*vn(x,y,z)+.25*vn(x*2.03+5.1,y*2.03+5.1,z*2.03+5.1)+.125*vn(x*4.01+11.7,y*4.01+11.7,z*4.01+11.7)+.0625*vn(x*8.07+23.3,y*8.07+23.3,z*8.07+23.3))/.9375
def peel(x,y,z,s):
    a,b,c=x*s,y*s,z*s; w=[(vn(a*.5+o,b*.5+o,c*.5+o)-.5)*1.2 for o in(40.2,71.9,13.4)]; return fbm(a+w[0],b+w[1],c+w[2])+(vn(x*.07+91.7,y*.07+91.7,z*.07+91.7)-.5)*.18
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
