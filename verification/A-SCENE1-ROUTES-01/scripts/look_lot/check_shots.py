# Straight shots from random points of the lot, aimed at the goal in front of the market: how many reach the market wall and the width of its window. Height and strength of the shot are not modelled.
import numpy as np
r=np.random.default_rng(1); n=200000
P=[(33.45,29.35),(35.6,28.95),(38.4,29.1),(40.9,28.85),(41.35,30.6),(41.2,32.4),(41.35,33.7),(38.9,34.15),(36.3,33.95),(33.85,34.3),(33.6,32.0)]
x=r.uniform(33,41.5,n); y=r.uniform(28.8,34.4,n); ins=np.zeros(n,bool)
for (a,b),(c,e) in zip(P,P[1:]+P[:1]): k=(b>y)!=(e>y); ins^=k&(x<(c-a)*(y-b)/((e-b) or 1e-9)+a)
def run(gx,g0,g1,w0,w1,lab):
    k=ins&(x>gx+1.8); X,Y=x[k],y[k]; t=r.uniform(g0+.11,g1-.11,k.sum()); wy=Y+(t-Y)*(X-30.85)/(X-gx); m=r.uniform(g0-.8,g1+.8,k.sum()); wm=Y+(m-Y)*(X-30.85)/(X-gx)
    wall=lambda v:(v>29.16)&(v<36.92); win=lambda v:(v>w0)&(v<w1)
    gap=100*((wy>28.0)&(wy<29.16)).mean(); beh=100*((wy>29.45)&(wy<31.95)).mean()
    print('gap beside the market %.0f%%, cage and crates %.0f%%'%(gap,beh)); print('%-34s through the goal: market %.0f%%, window width %.0f%% | with misses up to 0.8 m: market %.0f%%, window %.0f%%'%(lab,100*wall(wy).mean(),100*win(wy).mean(),100*wall(wm).mean(),100*win(wm).mean()))
run(34.38,29.75,31.81,34.3,36.4,'goal y 29.75-31.81, window as drawn')
