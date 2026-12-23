import bpy, math, os
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
def rgb(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
_m={}
BOB=[]; EYES=[]; PULSE=[]; HOT={}
def mat(col,rough=.35,metal=0,glow=0,coat=0,glass=0,alpha=1):
    k=(col,rough,metal,glow,coat,glass,alpha)
    if k in _m: return _m[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=rgb(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    b.inputs['Transmission Weight'].default_value=glass; b.inputs['Alpha'].default_value=alpha
    if glass: b.inputs['IOR'].default_value=1.04
    if glow: b.inputs['Emission Color'].default_value=rgb(col); b.inputs['Emission Strength'].default_value=glow
    _m[k]=m; return m
WHITE=lambda: mat('#f3f4fb',.28,coat=.6)
GREY=lambda: mat('#aab0cc',.4)
DARK=lambda: mat('#0d1030',.12,coat=1)
def add(o,m,parent=None):
    o.data.materials.clear(); o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
def box(size,loc=(0,0,0),r=.1,m=None,parent=None,rot=(0,0,0),seg=8):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size
    bpy.context.view_layer.update(); o.data.transform(o.matrix_basis.to_3x3().inverted().to_4x4()@__import__('mathutils').Matrix.Rotation(0,4,'X')) if False else None
    for v in o.data.vertices: v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
    o.scale=(1,1,1); b=o.modifiers.new('b','BEVEL'); b.width=min(r,min(size)*.499); b.segments=seg; b.limit_method='NONE'
    w=o.modifiers.new('w','WEIGHTED_NORMAL'); smooth(o); return add(o,m or WHITE(),parent)
def ball(r,loc=(0,0,0),m=None,parent=None,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=loc); o=bpy.context.object; o.scale=scale; smooth(o); return add(o,m or WHITE(),parent)
def rod(r,a,b,m=None,parent=None,cap=True):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); o=bpy.context.object
    w=o.modifiers.new('b','BEVEL'); w.width=r*.35; w.segments=5; w.limit_method='ANGLE'; smooth(o); return add(o,m or WHITE(),parent)
def ring(R,r,loc=(0,0,0),m=None,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=72,minor_segments=20); o=bpy.context.object; smooth(o); return add(o,m or WHITE(),parent)
def words(s,size,loc,m,depth=.08,bevel=.012,parent=None,rot=(math.pi/2,0,0),font='title',align='CENTER',track=1):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=depth; c.bevel_depth=bevel; c.bevel_resolution=4; c.align_x=align; c.align_y='BOTTOM_BASELINE' if False else 'CENTER'; c.space_character=track; c.resolution_u=16
    c.font=bpy.data.fonts.get(font) or bpy.data.fonts.load(f'{HERE}/{font}.ttf'); c.font.name=font
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(m)
    if parent: o.parent=parent
    return o
def group(loc=(0,0,0),rot=(0,0,0),s=1):
    o=bpy.data.objects.new('g',None); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3; return o
def robot(loc,face=0,s=1,eye='#5ff2ff',accent='#5a4bff',look=(0,0),armL=None,armR=None,eyes='open',tilt=0):
    """A hovering helper. Faces -Y. armL and armR are elbow and hand positions."""
    g=group(loc,(0,0,face),s)
    # body
    box((1.0,.78,.95),(0,0,1.0),.3,parent=g)
    ball(.4,(0,0,.58),mat(accent,.3,coat=.5),g,(1,.85,.55)); ring(.27,.045,(0,0,.4),mat(eye,.4,glow=1.3),g)
    box((.52,.06,.3),(0,-.385,1.08),.09,DARK(),g)
    rod(.16,(0,0,1.4),(0,0,1.62),GREY(),g)
    # head
    h=group((0,0,2.1),(look[1],tilt,look[0])); h.parent=g
    box((1.62,1.12,1.08),(0,0,0),.42,parent=h,seg=12)
    box((1.3,.3,.74),(0,-.45,0),.145,DARK(),h,seg=10)
    E=mat(eye,.4,glow=1.35)
    for x in (-.3,.3):
        if eyes=='open': EYES.append(box((.17,.05,.34),(x,-.6,.01),.085,E,h))
        elif eyes=='wide': q=ring(.14,.045,(0,0,0),E,None,(math.pi/2,0,0)); w=group((x,-.6,.01)); w.parent=h; q.parent=w; EYES.append(w)
        else:
            ring_=rod(.035,(x-.11,-.6,-.03),(x,-.6,.07),E,h); rod(.035,(x,-.6,.07),(x+.11,-.6,-.03),E,h)
        rod(.2,(x/.3*.78,0,0),(x/.3*.93,0,0),mat(accent,.3,coat=.5),h)
    rod(.03,(0,.05,.5),(0,.05,.8),GREY(),h); ball(.09,(0,.05,.86),E,h)
    for sx,arm in ((-1,armL),(1,armR)):
        sh=Vector((sx*.6,0,1.25)); el,ha=arm or ((sx*.85,-.1,.95),(sx*.8,-.4,.72))
        el,ha=Vector(el),Vector(ha)
        ball(.17,sh,mat(accent,.3,coat=.5),g); rod(.09,sh,el,GREY(),g); ball(.12,el,GREY(),g); rod(.12,el+(ha-el)*.12,ha,WHITE(),g); ball(.17,ha+(ha-el).normalized()*.08,mat(accent,.3,coat=.5),g)
    BOB.append((g,g.location.z,.09*s,len(BOB)*2.1)); return g
def title(s,size,y,z,side):
    words(s,size,(0,y,z),mat('#ffffff',.3,glow=.6),.015,.02,track=1.05); words(s,size,(0,y+.26,z),mat(side,.45),.22,.012,track=1.05)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); BOB.clear(); EYES.clear(); PULSE.clear()
def studio(floor,cam,target,lens=50,sun=3.2,fill='#ffffff',world='#dfe4ff',wstr=.38):
    # seamless backdrop: floor curving into a wall
    pr=[(-9,0)]+[(6+3*math.sin(a*math.pi/40),3-3*math.cos(a*math.pi/40)) for a in range(21)]+[(9,16)]
    v=[];f=[]
    for i,(y,z) in enumerate(pr):
        v+=[(-30,y,z),(30,y,z)]
        if i: f.append((2*i-2,2*i-1,2*i+1,2*i))
    me=bpy.data.meshes.new('s'); me.from_pydata(v,[],f); o=bpy.data.objects.new('s',me); bpy.context.collection.objects.link(o); smooth(o); add(o,mat(floor,.55))
    def area(loc,size,power,col='#ffffff'):
        l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=rgb(col)[:3]; q=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(q); q.location=loc; q.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    area((-5,-6,7),4,900*sun/3.2); area((7,-3,4),3,260,fill); area((0,4.5,9),7,900,world)
    area((0,-7,9.5),6,420)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=rgb(world); w.node_tree.nodes['Background'].inputs[1].default_value=wstr
    c=bpy.data.cameras.new('c'); c.lens=lens; q=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(q); q.location=cam; q.rotation_euler=(Vector(target)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=q
def setup(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.render.use_persistent_data=True
    s.view_settings.view_transform='Standard'; s.view_settings.exposure=-.12; s.render.resolution_x=w; s.render.resolution_y=h; s.render.image_settings.file_format='PNG'
def shot(path,border=None):
    r=bpy.context.scene.render; r.use_border=bool(border); r.use_crop_to_border=False
    if border: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border[0],border[2],1-border[3],1-border[1]
    r.filepath=path; bpy.ops.render.render(write_still=True)
def pose(t,blink=False):
    for g,z,a,p in BOB: g.location.z=z+a*math.sin(2*math.pi*t+p)
    for e in EYES: e.scale.z=.12 if blink else 1
def pulse(k):
    for m,hi,lo in PULSE: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=lo+(hi-lo)*k
def at(p):
    from bpy_extras.object_utils import world_to_camera_view as f
    v=f(bpy.context.scene,bpy.context.scene.camera,Vector(p)); return v.x,1-v.y
