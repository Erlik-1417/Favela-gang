# writes the data file of the brief A-SCENE1-HOUSES-01 from the walls file: blender -b --factory-startup --python export_layout.py -- <walls_after.json> <houses_layout.json>
import json,sys,re
a,b=sys.argv[-2:]; A=json.load(open(a,encoding='utf8')); s=open(__file__.replace('export_layout.py','look_houses.py'),encoding='utf8').read(); E0=-.35
i=s.index('LV=dict('); exec(s[i:s.index('\nfor k in LV')])
V=dict(arrive=1,north=1,east=1,south=1,back=1,a4=1,over_n=1,over=1,far=1,c1=1,c4=1,turn=1,turn2=1,row=0,f1=0,f23=0,f7=0,n2=0,market=0,window=0)
D=dict(task='A-SCENE1-HOUSES-01',source='verification/A-SCENE1-ROUTES-01/scripts/look_houses (house_parts.py)',frame='Blender metres, +X east, +Y north and uphill, +Z up. Unity = (-X, Z, -Y)',
 fields={'s0,s1':'opening along the wall from wall_from, m','z0,z1':'height, m','k':'win, door, hole (no leaf, the open veranda)','ty':'type; the function of that name in house_kit.py draws it','m':'look of the door leaf','fr':'look of the frame','surr':'painted surround','sm':'look of the shutters or flap','op':'open shutter leaves: 0, 1, 2','cu,c0,c1':'curtain and the part of the width it covers','gr,gm':'grille type and look','n':'number of panes or slats fields','an':'opening angle of the flap, degrees'},
 houses=A['houses'],stands_out={'note':'house, part, centre x y and underside z, width m, depth in front of the wall m, underside z','parts':A['stands_out']},
 views=[dict(name=k,position=[round(v,3) for v in LV[k][0]],look_at=[round(v,3) for v in LV[k][1]],vertical_fov_deg=LV[k][2],approved_picture=f'approved_{k}.jpg' if p else None) for k,p in V.items()])
json.dump(D,open(b,'w',encoding='utf8'),indent=1,ensure_ascii=False)
print('EXPORT',[h['id'] for h in A['houses']],sum(len(w['openings']) for h in A['houses'] for w in h['walls']))
