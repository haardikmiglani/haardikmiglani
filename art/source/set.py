import bpy, math, os, random, sys
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); GROUPS={}
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); GROUPS.clear(); w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
def own(o,m,parent=None):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def P(name): m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def metal(col=(.03,.034,.042),rough=.32,panel=0,m_=1,coat=0,bump=.25):
    m,t,b=P('metal'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=m_; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    n=t.nodes; l=t.links; tc=n.new('ShaderNodeTexCoord')
    noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=5; noise.inputs['Detail'].default_value=10; l.new(tc.outputs['Object'],noise.inputs['Vector'])
    r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.75; r.inputs[3].default_value=rough*.8; r.inputs[4].default_value=min(1,rough*1.3); l.new(noise.outputs['Fac'],r.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness'])
    if panel:
        br=n.new('ShaderNodeTexVoronoi'); br.distance='CHEBYCHEV'; br.inputs['Scale'].default_value=panel; br.inputs['Randomness'].default_value=.75; l.new(tc.outputs['Object'],br.inputs['Vector'])
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03; 
        sep=n.new('ShaderNodeSeparateColor'); l.new(br.outputs['Color'],sep.inputs[0]); l.new(sep.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def glow(col,power,group='base'):
    m=bpy.data.materials.new('glow'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=power; GROUPS.setdefault(group,[]).append((e.inputs[1],'default_value',power)); return m
def area(loc,to,size,power,col=(1,1,1),group='base',sy=None,spread=180):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col; l.spread=math.radians(spread)
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); GROUPS.setdefault(group,[]).append((l,'energy',power)); return o
def sun(direction,power,col=(1,1,1),group='base',angle=.01):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.color=col; l.angle=angle; o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler(); GROUPS.setdefault(group,[]).append((l,'energy',power)); return o
def smooth(o): 
    for p in o.data.polygons: p.use_smooth=True
    return o
def box(size,loc=(0,0,0),r=.03,m=None,parent=None,rot=(0,0,0),seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object
    for v in o.data.vertices: v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
    if r: b=o.modifiers.new('b','BEVEL'); b.width=min(r,min(size)*.49); b.segments=seg; b.limit_method='NONE'; o.modifiers.new('w','WEIGHTED_NORMAL'); smooth(o)
    return own(o,m,parent)
def ball(r,loc=(0,0,0),m=None,parent=None,scale=(1,1,1),seg=128):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc); o=bpy.context.object
    for v in o.data.vertices: v.co=Vector((v.co.x*scale[0],v.co.y*scale[1],v.co.z*scale[2]))
    return own(smooth(o),m,parent)
def ring(R,r,loc=(0,0,0),m=None,parent=None,rot=(0,0,0),seg=192):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=seg,minor_segments=24); return own(smooth(bpy.context.object),m,parent)
def rod(r,a,b,m=None,parent=None):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); return own(smooth(bpy.context.object),m,parent)
def group(loc=(0,0,0),rot=(0,0,0),s=1,parent=None):
    o=bpy.data.objects.new('g',None); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3; o.parent=parent; return o
def words(s,size,loc,m,depth=.05,bevel=.01,parent=None,rot=(math.pi/2,0,0),font='jost600',align='CENTER',track=1):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=depth; c.bevel_depth=bevel; c.bevel_resolution=3; c.align_x=align; c.align_y='CENTER'; c.space_character=track; c.resolution_u=24; c.font=bpy.data.fonts.load(f'{HERE}/{font}.ttf',check_existing=True)
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(m); o.parent=parent; return o
def cracked(col=(.045,.05,.06),hot=(1,.13,.02),power=30,scale=1.7,group='core'):
    m=metal(col,.36,0); t=m.node_tree; n=t.nodes; l=t.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord')
    w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=2.2; w.inputs['Detail'].default_value=8; l.new(tc.outputs['Object'],w.inputs['Vector'])
    mx=n.new('ShaderNodeMix'); mx.data_type='VECTOR'; mx.inputs[0].default_value=.22; l.new(tc.outputs['Object'],mx.inputs[4]); l.new(w.outputs['Color'],mx.inputs[5])
    v=n.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale; l.new(mx.outputs[1],v.inputs['Vector'])
    r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.006; r.inputs[2].default_value=.028; r.inputs[3].default_value=1; r.inputs[4].default_value=0; l.new(v.outputs['Distance'],r.inputs[0])
    k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; l.new(r.outputs[0],k.inputs[0]); k.inputs[1].default_value=power; GROUPS.setdefault(group,[]).append((k.inputs[1],'default_value',power))
    b.inputs['Emission Color'].default_value=(*hot,1); l.new(k.outputs[0],b.inputs['Emission Strength']); return m
def planet(R,loc,tilt=0,sea=(.004,.012,.03),land=(.03,.03,.028),air=(.12,.42,1),airp=2.2):
    m,t,b=P('planet'); n=t.nodes;l=t.links; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(.5,tilt,.3); l.new(tc.outputs['Object'],mp.inputs[0])
    def noise(sc,det,dist=0): q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc/R; q.inputs['Detail'].default_value=det; q.inputs['Distortion'].default_value=dist; l.new(mp.outputs[0],q.inputs['Vector']); return q
    def ramp(src,a,c0,bb,c1): q=n.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position=a; q.color_ramp.elements[0].color=(*c0,1); q.color_ramp.elements[1].position=bb; q.color_ramp.elements[1].color=(*c1,1); l.new(src,q.inputs[0]); return q
    ld=ramp(noise(4,12).outputs['Fac'],.5,sea,.56,land); cl=ramp(noise(9,14,1.2).outputs['Fac'],.47,(0,0,0),.72,(1,1,1))
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(cl.outputs[0],mx.inputs[0]); l.new(ld.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.55,.6,.68,1); l.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.55
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=R*.004; l.new(cl.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    ball(R,loc,m,seg=256)
def cam(loc,to,lens=50,dof=None,f=2.8):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=5000; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=f
    return o
def setup(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.use_persistent_data=True; s.render.film_transparent=True
    s.view_settings.view_transform='Raw' if False else 'Standard'; s.render.resolution_x=w; s.render.resolution_y=h; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'
def shoot(path,only=None):
    for g,L in GROUPS.items():
        for o,a,p in L: setattr(o,a,p if only is None or g==only else 0)
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
