"""Episode 1 shared library: stylised procedural 3D anime characters, props, camera and render helpers.
Run inside the bpy 4.2 python module. Everything is built by code.
"""
import bpy, bmesh, math, random, os, time
from mathutils import Vector, Euler

# ----------------------------------------------------------------- colour helpers
def srgb(r, g, b, a=1.0):
    return (r, g, b, a)

PAL = {
    "ren":      dict(skin=(1.0, 0.80, 0.68), hair=(0.03, 0.03, 0.045), eye=(0.24, 0.13, 0.08), top=(0.08, 0.11, 0.24), bottom=(0.10, 0.10, 0.13), accent=(0.95, 0.95, 0.98), shoe=(0.06, 0.05, 0.05)),
    "ren_world":dict(skin=(1.0, 0.80, 0.68), hair=(0.03, 0.03, 0.045), eye=(0.24, 0.13, 0.08), top=(0.93, 0.92, 0.87), bottom=(0.14, 0.13, 0.16), accent=(0.45, 0.28, 0.14), shoe=(0.22, 0.15, 0.10)),
    "ereya":    dict(skin=(1.0, 0.84, 0.76), hair=(1.0, 0.55, 0.72), eye=(0.93, 0.52, 0.36), top=(0.97, 0.95, 0.96), bottom=(0.93, 0.62, 0.72), accent=(0.95, 0.76, 0.30), shoe=(0.95, 0.80, 0.85)),
    "elaria":   dict(skin=(1.0, 0.88, 0.80), hair=(0.93, 0.95, 1.0), eye=(0.90, 0.78, 0.36), top=(0.97, 0.96, 0.92), bottom=(0.97, 0.96, 0.92), accent=(0.95, 0.80, 0.35), shoe=(0.95, 0.80, 0.35)),
    "keeper":   dict(skin=(0.98, 0.80, 0.66), hair=(0.75, 0.74, 0.72), eye=(0.20, 0.14, 0.10), top=(0.86, 0.84, 0.77), bottom=(0.30, 0.26, 0.22), accent=(0.93, 0.92, 0.88), shoe=(0.15, 0.12, 0.10)),
    "goblin":   dict(skin=(0.42, 0.62, 0.26), hair=(0.12, 0.14, 0.08), eye=(0.95, 0.85, 0.25), top=(0.35, 0.25, 0.14), bottom=(0.25, 0.19, 0.12), accent=(0.55, 0.40, 0.22), shoe=(0.2, 0.15, 0.1)),
}

def mat(name, color, rough=0.85, emit=0.22, metal=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = color if len(color) == 4 else (*color, 1.0)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    return m


def emit_mat(name, color, strength=4.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color[:3], 1.0)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def glow_mat(name, color, strength=3.0):
    """Emission material whose strength can be keyframed through the returned material node."""
    m = emit_mat(name, color, strength)
    return m

# ----------------------------------------------------------------- object helpers
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    e.empty_display_size = 0.1
    if parent:
        e.parent = parent
    return e


def sphere(name, loc, scale, material, par=None, seg=20, ring=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=seg, ring_count=ring, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if par:
        o.parent = par
    return o


def cyl(name, loc, radius, depth, material, par=None, rot=(0, 0, 0), scale=None, verts=16, radius2=None):
    if radius2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=radius, radius2=radius2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if scale:
        o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if par:
        o.parent = par
    return o


def box(name, loc, scale, material, par=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    if bevel > 0:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
    if par:
        o.parent = par
    return o


def torus(name, loc, major, minor, material, par=None, rot=(0, 0, 0), scale=(1, 1, 1), major_seg=32, minor_seg=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=major_seg, minor_segments=minor_seg, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if par:
        o.parent = par
    return o


def plane(name, loc, scale, material, par=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    if par:
        o.parent = par
    return o

# ----------------------------------------------------------------- animation helpers
def key(ob, path, frame, value, index=-1):
    if index >= 0:
        getattr(ob, path)[index] = value
    else:
        setattr(ob, path, value)
    ob.keyframe_insert(data_path=path, frame=frame, index=index)


def anim(ob, path, fn, f0, f1, step=1, index=-1):
    for f in range(f0, f1 + 1, step):
        key(ob, path, f, fn(f), index)


def linear_all():
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
            for fc in m.node_tree.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t

# ----------------------------------------------------------------- camera
def make_cam(lens=35.0, name="CAM"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def look_at(cam, loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def cam_move(cam, f0, f1, loc_fn, tgt_fn, step=1, roll_fn=None):
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / max(1, (f1 - f0))
        look_at(cam, loc_fn(t), tgt_fn(t))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        if roll_fn:
            cam.rotation_euler.rotate_axis("Z", roll_fn(t))
            cam.keyframe_insert("rotation_euler", frame=f)

# ----------------------------------------------------------------- render
def setup_render(res=(480, 270), samples=12, exposure=0.0, max_bounces=4):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = max_bounces
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 6.0
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 2
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = exposure
    return sc


def world_color(color, strength=1.0):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    return w


def world_gradient(top, bottom, strength=1.0):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (*top, 1)
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = -0.05
    mp.inputs["From Max"].default_value = 0.6
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def sun(dir_to=(0.4, 0.5, -0.6), energy=4.0, color=(1.0, 0.9, 0.75), angle=0.03):
    ld = bpy.data.lights.new("SUN", "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = angle
    o = bpy.data.objects.new("SUN", ld)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector(dir_to).to_track_quat("-Z", "Y").to_euler()
    return o


def area_light(loc, target, energy=200.0, color=(1, 1, 1), size=1.0, name="AREA"):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    look_at(o, loc, target)
    return o


def point_light(loc, energy=100.0, color=(1, 1, 1), radius=0.1, name="POINT"):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def render_frames(sc, f0, f1, outdir, prefix, log=True):
    os.makedirs(outdir, exist_ok=True)
    times = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(outdir, "%s_%04d.png" % (prefix, f))
        t = time.time()
        bpy.ops.render.render(write_still=True)
        times.append(round(time.time() - t, 2))
        if log:
            print("FRAME", prefix, f, times[-1], "s", flush=True)
    print("SHOT_DONE", prefix, f0, f1, "avg", round(sum(times) / max(1, len(times)), 2), "s", flush=True)
