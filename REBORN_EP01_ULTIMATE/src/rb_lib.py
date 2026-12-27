"""REBORN EP01 ULTIMATE - core helpers (Blender 4.2, EEVEE Next, procedural)."""
import bpy, bmesh, math, random, colorsys
from mathutils import Vector, Euler, Matrix

FPS = 24
TOTAL_FRAMES = 1020

# ----------------------------------------------------------------- colours
def srgb(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    def l(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (l(r), l(g), l(b), a)

# ----------------------------------------------------------------- materials
_MATS = {}
def mat(name, color, rough=0.55, metal=0.0, emit=None, emit_strength=0.0, alpha=1.0,
        blend=False, backface=True, spec=0.5, coat=0.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = spec
    if coat and 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
    if emit is not None:
        bsdf.inputs['Emission Color'].default_value = emit
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED' if blend else 'DITHERED'
        m.use_transparent_shadow = False
        m.use_transparency_overlap = False
        m.use_backface_culling = not backface
        if hasattr(m, 'show_transparent_back'):
            m.show_transparent_back = False
    _MATS[name] = m
    return m

def emat(name, color, strength=5.0, alpha=1.0, blend=False):
    """Emissive material (uses emission shader directly for clean glow)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = color
    em.inputs['Strength'].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs['Surface'])
        m.surface_render_method = 'BLENDED' if blend else 'DITHERED'
        m.use_transparent_shadow = False
        m.use_transparency_overlap = False
        m.use_backface_culling = False
        if hasattr(m, 'show_transparent_back'):
            m.show_transparent_back = False
    else:
        nt.links.new(em.outputs[0], out.inputs['Surface'])
    _MATS[name] = m
    return m

def grad_mat(name, c1, c2, emit_strength=0.0, alpha=1.0, top=True, blend=True):
    """Vertical gradient material (object Z local 0..1) for sky panels / fog / light shafts."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = c1 if not top else c2
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = c2 if not top else c1
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = emit_strength if emit_strength else 1.0
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    if alpha < 1.0:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs['Surface'])
        m.surface_render_method = 'BLENDED' if blend else 'DITHERED'
        m.use_transparent_shadow = False
        m.use_transparency_overlap = False
        m.use_backface_culling = False
    else:
        nt.links.new(em.outputs[0], out.inputs['Surface'])
    _MATS[name] = m
    return m

# ----------------------------------------------------------------- mesh primitives
def _finish(name, bm, coll, m=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    if m is not None:
        me.materials.append(m)
    coll.objects.link(ob)
    return ob

def sphere(coll, name, loc, size, m, segs=20, rings=12, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    if isinstance(size, (int, float)):
        size = (size, size, size)
    return _finish(name, bm, coll, m, loc, rot, size)

def ico(coll, name, loc, size, m, subdiv=1, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    if isinstance(size, (int, float)):
        size = (size, size, size)
    return _finish(name, bm, coll, m, loc, rot, size, smooth)

def cone(coll, name, loc, r1, r2, depth, m, segs=16, rot=(0, 0, 0), scale=(1, 1, 1), smooth=True):
    """Cone/cylinder along Z, centered at loc."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    return _finish(name, bm, coll, m, loc, rot, scale, smooth)

def box(coll, name, loc, size, m, rot=(0, 0, 0), bevel=0.0, segs=1, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bevel, segments=segs,
                        profile=0.5, affect='EDGES')
    return _finish(name, bm, coll, m, loc, rot, (1, 1, 1), smooth)

def torus(coll, name, loc, R, r, m, rot=(0, 0, 0), major=36, minor=10, scale=(1, 1, 1)):
    bm = bmesh.new()
    verts = []
    for i in range(major):
        a = 2 * math.pi * i / major
        ring = []
        for j in range(minor):
            b = 2 * math.pi * j / minor
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        verts.append(ring)
    for i in range(major):
        for j in range(minor):
            a = verts[i][j]; b = verts[(i + 1) % major][j]
            c = verts[(i + 1) % major][(j + 1) % minor]; d = verts[i][(j + 1) % minor]
            bm.faces.new((a, b, c, d))
    bm.normal_update()
    return _finish(name, bm, coll, m, loc, rot, scale, True)

def plane(coll, name, loc, size, m, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]
    return _finish(name, bm, coll, m, loc, rot, (1, 1, 1), False)

def disc(coll, name, loc, r, m, segs=32, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=False, segments=segs, radius=r)
    return _finish(name, bm, coll, m, loc, rot, (1, 1, 1), False)

def capsule(coll, name, p1, p2, r1, r2, m, segs=14):
    """Tapered capsule between two world points p1 (top, radius r1) and p2 (bottom, radius r2)."""
    p1 = Vector(p1); p2 = Vector(p2)
    d = p1 - p2
    L = d.length
    mid = (p1 + p2) / 2
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ob = cone(coll, name, mid, r2, r1, L, m, segs=segs)
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = q
    return ob

def text_mesh(coll, name, body, loc, size, m, rot=(0, 0, 0), extrude=0.002, align='CENTER', font=None, local=False):
    cu = bpy.data.curves.new(name + '_c', 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    if font is not None:
        cu.font = font
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = rot
    coll.objects.link(ob)
    # convert to mesh for reliability and speed
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.materials.append(m)
    ob2 = bpy.data.objects.new(name, me)
    if local:
        ob2.location = loc; ob2.rotation_euler = rot
    else:
        ob2.matrix_world = ob.matrix_world.copy()
    bpy.data.objects.remove(ob)
    coll.objects.link(ob2)
    return ob2

# ----------------------------------------------------------------- collections
def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c

def link(ob, c):
    for uc in list(ob.users_collection):
        uc.objects.unlink(ob)
    c.objects.link(ob)
    return ob

# ----------------------------------------------------------------- animation helpers
def set_interp(ob_or_id, data_path=None, interp='BEZIER'):
    ad = ob_or_id.animation_data
    if not ad or not ad.action:
        return
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = interp

def key(ob, path, frame, value=None, index=-1):
    if value is not None:
        if index >= 0:
            getattr(ob, path)[index] = value
        else:
            setattr(ob, path, value)
    ob.keyframe_insert(data_path=path, frame=frame, index=index)

def keyloc(ob, frame, loc):
    ob.location = loc
    ob.keyframe_insert('location', frame=frame)

def keyrot(ob, frame, rot):
    ob.rotation_euler = rot
    ob.keyframe_insert('rotation_euler', frame=frame)

def keyscale(ob, frame, s):
    ob.scale = s if not isinstance(s, (int, float)) else (s, s, s)
    ob.keyframe_insert('scale', frame=frame)

def keyease(ob, path, frame, value, index=-1):
    key(ob, path, frame, value, index)
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            if fc.data_path == path and (index < 0 or fc.array_index == index):
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - frame) < 0.01:
                        kp.interpolation = 'BEZIER'
                        kp.handle_left_type = 'AUTO_CLAMPED'
                        kp.handle_right_type = 'AUTO_CLAMPED'

# ----------------------------------------------------------------- armature / pose helpers
def make_armature(coll, name, bones):
    """bones: list of (name, head, tail, parent|None)."""
    arm_data = bpy.data.armatures.new(name + '_arm')
    arm = bpy.data.objects.new(name + '_rig', arm_data)
    coll.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bname, head, tail, parent in bones:
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(head); b.tail = Vector(tail)
        b.roll = 0.0
        if parent:
            b.parent = eb[parent]
            b.use_connect = False
        eb[bname] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    return arm

def attach(ob, arm, bone):
    """Bind object rigidly to one bone with weight 1 and parent it to the armature object."""
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('Armature', 'ARMATURE')
    md.object = arm
    if ob.parent is None:
        ob.parent = arm
        ob.matrix_parent_inverse = arm.matrix_world.inverted()
    return ob

def pose(arm, bone, frame, rot=None, loc=None, scale=None):
    pb = arm.pose.bones[bone]
    if rot is not None:
        pb.rotation_euler = rot
        pb.keyframe_insert('rotation_euler', frame=frame)
    if loc is not None:
        pb.location = loc
        pb.keyframe_insert('location', frame=frame)
    if scale is not None:
        pb.scale = scale
        pb.keyframe_insert('scale', frame=frame)

def pose_rest(arm, bones, frame):
    for b in bones:
        pb = arm.pose.bones[b]
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
        pb.keyframe_insert('rotation_euler', frame=frame)
        pb.keyframe_insert('location', frame=frame)
        pb.keyframe_insert('scale', frame=frame)

def smooth_action(ob_or_arm, interp='BEZIER'):
    ad = ob_or_arm.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'

# ----------------------------------------------------------------- lights / camera
def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def add_sun(coll, loc, rot_deg, energy, color, angle=3.0, shadow=True, name='Sun'):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = energy; ld.color = color[:3]; ld.angle = math.radians(angle)
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot_deg]
    coll.objects.link(ob)
    return ob

def add_point(coll, name, loc, energy, color, radius=0.3, shadow=False):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = energy; ld.color = color[:3]; ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    coll.objects.link(ob)
    return ob

def add_area(coll, name, loc, target, energy, color, size=2.0, shadow=False):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy; ld.color = color[:3]; ld.size = size
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    look_at(ob, target)
    coll.objects.link(ob)
    return ob

def add_spot(coll, name, loc, target, energy, color, angle=40, blend=0.6, shadow=False, radius=0.2):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = energy; ld.color = color[:3]
    ld.spot_size = math.radians(angle); ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    look_at(ob, target)
    coll.objects.link(ob)
    return ob

def add_camera(coll, name, lens=35.0, fstop=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.05; cd.clip_end = 500
    cam = bpy.data.objects.new(name, cd)
    coll.objects.link(cam)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
    return cam

def cam_rig(coll, name, cam):
    rig = bpy.data.objects.new(name + '_rig', None)
    rig.empty_display_size = 0.3
    coll.objects.link(rig)
    tgt = bpy.data.objects.new(name + '_target', None)
    tgt.empty_display_size = 0.2
    coll.objects.link(tgt)
    cam.parent = rig
    c = cam.constraints.new('TRACK_TO')
    c.target = tgt
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    return rig, tgt

# ----------------------------------------------------------------- world / render / compositor
def set_world(scene, top_color, horizon_color, strength=1.0, zenith=None):
    w = bpy.data.worlds.new(scene.name + '_world')
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = 0.42; e[0].color = horizon_color
    e[1].position = 0.80; e[1].color = top_color
    mid = e.new(0.55); mid.color = zenith or ((horizon_color[0] * 0.45 + top_color[0] * 0.55),
                                              (horizon_color[1] * 0.45 + top_color[1] * 0.55),
                                              (horizon_color[2] * 0.45 + top_color[2] * 0.55), 1.0)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    scene.world = w
    return w

def setup_render(scene, samples=4, resx=1920, resy=1080):
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.render.resolution_x = resx
    scene.render.resolution_y = resy
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.image_settings.file_format = 'JPEG'; scene.render.image_settings.quality = 95
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.compression = 10
    scene.render.film_transparent = False
    scene.render.use_motion_blur = False
    scene.render.filter_size = 1.2
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    ee = scene.eevee
    ee.taa_render_samples = samples
    ee.use_shadows = True
    ee.shadow_ray_count = 1
    ee.shadow_step_count = 4
    ee.use_raytracing = False
    ee.use_gtao = False
    ee.use_bloom = False
    ee.use_volumetric_lights = False
    ee.use_ssr = False
    ee.use_soft_shadows = True
    ee.light_threshold = 0.01

def setup_compositor(scene, bloom=0.55, threshold=1.0, saturation=1.08, contrast=1.04, lift=(1.0, 1.0, 1.0)):
    """Compositor grade: bloom (Fog Glow), colour balance, subtle lens distortion."""
    scene.use_nodes = True
    nt = scene.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new('CompositorNodeRLayers')
    glare = nt.nodes.new('CompositorNodeGlare')
    glare.glare_type = 'FOG_GLOW'
    glare.quality = 'MEDIUM'
    glare.threshold = threshold
    glare.size = 7
    try:
        glare.mix = 0.0
    except Exception:
        pass
    cb = nt.nodes.new('CompositorNodeColorBalance')
    cb.correction_method = 'LIFT_GAMMA_GAIN'
    cb.lift = lift
    cb.gamma = (1.0, 1.0, 1.0)
    cb.gain = (saturation, saturation, saturation)
    comp = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs['Image'], glare.inputs['Image'])
    nt.links.new(glare.outputs['Image'], cb.inputs['Image'])
    nt.links.new(cb.outputs['Image'], comp.inputs['Image'])
    scene.render.use_compositing = True
    scene.render.use_sequencer = False

# ----------------------------------------------------------------- particles
def add_particles(coll, name, loc, count, f0, f1, life, size, m, vel=(0, 0, 0.3), spread=0.5,
                  emit_from='VOLUME', area=1.0, gravity=0.0, brownian=0.3, seed=1, radius=None, normal=0.0):
    """Real Blender particle system: emits small emissive spheres (shared mesh)."""
    # shared emitter mesh (invisible in render)
    em = sphere(coll, name + '_emit', loc, area if radius is None else radius, mat('invisible', (0, 0, 0, 0), rough=1.0, alpha=0.0, blend=True), segs=8, rings=6)
    em.display_type = 'WIRE'
    if radius is None:
        em.scale = (area, area, area)
    ps = em.modifiers.new(name + '_ps', 'PARTICLE_SYSTEM')
    p = ps.particle_system
    p.seed = seed
    s = p.settings
    s.type = 'EMITTER'
    s.count = count
    s.frame_start = f0
    s.frame_end = f1
    s.lifetime = life
    s.lifetime_random = 0.5
    s.emit_from = emit_from
    s.use_emit_random = True
    s.distribution = 'RAND'
    s.physics_type = 'NEWTON'
    s.normal_factor = normal
    s.factor_random = spread
    s.object_align_factor = vel
    s.brownian_factor = brownian
    s.drag_factor = 0.05
    s.effector_weights.gravity = gravity
    s.render_type = 'OBJECT'
    s.instance_object = ob_ico(coll, name + '_inst', m, 1)
    # keep the instance source object far away from the set (instances still render)
    s.instance_object.location = (0, 0, -1000)
    s.particle_size = size
    s.size_random = 0.6
    s.use_rotation_instance = False
    s.display_method = 'RENDER'
    return em

_INST = {}
def ob_ico(coll, name, m, subdiv=1):
    key_ = (name, m.name)
    if key_ in _INST:
        return _INST[key_]
    me = bpy.data.meshes.new(name + '_me')
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    _INST[key_] = ob
    return ob

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    _INST.clear()
