# share of raw brick per picture: rays through a 192 x 108 grid, by material name (broken plaster not counted)
import collections
def share(v):
    from bpy_extras.object_utils import world_to_camera_view
    e,t,fov,ex=V_[v]; q=(Vector(t)-Vector(e)).to_track_quat('-Z','Y'); h=math.tan(math.radians(fov)/2); dg=bpy.context.evaluated_depsgraph_get(); n=collections.Counter()
    for j in range(108):
        for i in range(192):
            d=q@Vector(((2*(i+.5)/192-1)*h*16/9,(2*(j+.5)/108-1)*h,-1)).normalized(); r=sc.ray_cast(dg,Vector(e)+d*.05,d)
            n[r[4].name if r[0] else 'sky']+=1
    return round(100*sum(c for k,c in n.items() if 'Brick' in k)/sum(n.values()),1),round(100*sum(c for k,c in n.items() if 'LightGrey' in k)/sum(n.values()),1)
bpy.context.view_layer.update()
for v in VIEWS: print('SHARE',MODE,v,'brick %s %%, grey box %s %%'%share(v))
