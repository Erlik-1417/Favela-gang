# Counts how often windows, doors, ground floors and roofs repeat. Reads the four layout files of the finished houses (A-SCENE1-LOT-01 worktree, read-only) or a walls file written by look_houses.py.
# blender -b --factory-startup --python count_repeats.py -- [walls_after.json]
import json,sys,collections
W='C:/Users/erlik/Desktop/archer/Favela-gang-a-scene1-lot-01/verification/'
G=dict(lot='A-SCENE1-LOT-01/data/lot_layout.json',corner='A-SCENE1-CORNER-01/data/corner_layout.json',lane_low='A-SCENE1-LANE-01/data/lane_low_layout.json',lane_up='A-SCENE1-LANE-04/data/lane_up_layout.json')
def rows(H):
    for h in H:
        if h['id']=='S1_mkt': continue
        for w in h['walls']:
            for o in w['openings']: yield h['id'],o.get('k') or o.get('kind') or ('door' if 'm' in o or 'leaf' in o else 'win'),round(o['s1']-o['s0'],2),round(o['z1']-o['z0'],2),o
def count(n,H):
    R=list(rows(H)); w=[r for r in R if r[1]=='win']; d=[r for r in R if r[1]=='door']; o=[r for r in R if r[1] not in('win','door')]
    ids=[h['id'] for h in H if h['id']!='S1_mkt']
    print(f'== {n}: {len(ids)} houses, {len(w)} windows, {len(d)} doors, {len(o)} other')
    f=lambda c:', '.join(f'{k}: {v}' for k,v in c.most_common())
    print('  window sizes:',f(collections.Counter(f'{r[2]:.2f}x{r[3]:.2f}' for r in w)))
    print('  window frames:',f(collections.Counter((r[4].get('fr') or r[4].get('frame') or 'Frame_Alu') for r in w)),'| with grille',sum(bool(r[4].get('gr') or r[4].get('grille')) for r in w),'| shutters',sum(bool(r[4].get('sh') or r[4].get('shutters')) for r in w))
    print('  window types:',f(collections.Counter(r[4].get('ty','two panes') for r in w)))
    print('  door sizes:',f(collections.Counter(f'{r[2]:.2f}x{r[3]:.2f}' for r in d)),'| leaves:',f(collections.Counter(r[4].get('ty') or (r[4].get('m') or r[4].get('leaf') or '?') for r in d)))
    if o: print('  other openings:',f(collections.Counter(f"{r[4].get('ty',r[1])} {r[2]:.2f}x{r[3]:.2f}" for r in o)))
    for i in ids: print('   ',i,'win',[f'{r[2]:.2f}x{r[3]:.2f}' for r in w if r[0]==i],'door',[f'{r[2]:.2f}x{r[3]:.2f}' for r in d if r[0]==i])
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if A:
        L=json.load(open(A[0],encoding='utf8'))['houses']; K=('S1_C1','S1_C2','S1_C4'); count('after, lot',[h for h in L if h['id'] not in K]); count('after, three lane houses',[h for h in L if h['id'] in K])
    else:
        L=[]
        for n,p in G.items(): H=json.load(open(W+p,encoding='utf8'))['houses']; count(n,H); L+=H if n!='lot' else []
        count('all lane houses',L)
