from shots import *; import json
from bpy_extras.object_utils import world_to_camera_view as f
def at(o,p): bpy.context.view_layer.update(); v=f(bpy.context.scene,bpy.context.scene.camera,o.matrix_world@Vector(p)); return [v.x,1-v.y]
R={}
gate(); setup(1440,600,1); c=[o for o in bpy.data.objects if o.type=='EMPTY' and abs(o.rotation_euler.x-.12)<1e-4][0]
R['parcel']=[at(c,p) for p in ((-.86,-.76,1.36),(.86,-.76,1.36),(.86,-.76,-1.36),(-.86,-.76,-1.36))]
face(); setup(1440,600,1); h=[o for o in bpy.data.objects if o.name.startswith('Sphere')][0].parent
R['visor']=[at(h,p) for p in ((-.6,-.98,.42),(.6,-.98,.42),(.6,-.98,-.2),(-.6,-.98,-.2))]
json.dump(R,open('points.json','w')); print(R)
