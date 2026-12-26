"""CINEMATIC UPGRADE library for REBORN EP01.
Shared helpers: render setup with compositor bloom, procedural PBR materials,
mesh/curve builders. Runs inside the bpy 4.2 python module. Everything is code-built.
"""
import bpy, bmesh, math, random, os, time
from mathutils import Vector, Euler, noise

# --------------------------------------------------------------------- scene
def new_scene(res=(960, 540), samples=64, exposure=-0.25):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.volume_bounces = 1
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.sample_clamp_indirect = 8.0
    sc.cycles.sample_clamp_direct = 0.0
    sc.cycles.blur_glossy = 1.0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.use_light_tree = True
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
    sc.render.fps = 12
    return sc


def enable_compositor(bloom_threshold=1.05, bloom_size=7, bloom_mix=-0.75, kval=0.6):
    """Filmic-style finishing: controlled fog-glow bloom + soft glare, nothing else baked."""
    sc = bpy.context.scene
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "HIGH"
    gl.threshold = bloom_threshold
    gl.size = bloom_size
    gl.mix = bloom_mix
    # soft highlight rolloff (bloom added lightly, controlled)
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], comp.inputs["Image"])
    return gl


# --------------------------------------------------------------------- simple object helpers
def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def empty(name, loc=(0, 0, 0), par=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    link(e)
    e.location = loc
    e.rotation_euler = rot
    e.empty_display_size = 0.08
    if par:
        e.parent = par
    return e


def mesh_obj(name, verts, faces, material=None, par=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, subsurf=0, bevel=0.0, recalc=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    link(o)
    o.location = loc
    o.rotation_euler = rot
    if par:
        o.parent = par
    if material:
        me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if subsurf:
        m = o.modifiers.new("subsurf", "SUBSURF")
        m.levels = subsurf
        m.render_levels = subsurf
    if bevel > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel; b.segments = 2
        b.limit_method = "ANGLE"; b.angle_limit = math.radians(40)
    return o


def lathe(name, profile, segs=64, material=None, par=None, loc=(0, 0, 0), rot=(0, 0, 0),
          yscale=1.0, swirl=0.0, fold=None, cap_top=False, cap_bottom=False, subsurf=1):
    """Surface of revolution: profile = [(z, radius), ...]. fold(theta, t) adds radius offset."""
    verts = []; faces = []
    n = len(profile)
    for i, (z, r) in enumerate(profile):
        t = i / max(1, n - 1)
        for j in range(segs):
            th = 2 * math.pi * j / segs
            off = fold(th, t) if fold else 0.0
            rr = max(0.0005, r + off)
            th2 = th + swirl * t
            verts.append((rr * math.cos(th2), rr * math.sin(th2) * yscale, z))
    for i in range(n - 1):
        for j in range(segs):
            a = i * segs + j; b = i * segs + (j + 1) % segs
            c = (i + 1) * segs + (j + 1) % segs; d = (i + 1) * segs + j
            faces.append((a, b, c, d))
    if cap_top:
        zt, rt = profile[-1]
        verts.append((0, 0, zt)); c = len(verts) - 1
        for j in range(segs):
            faces.append(((n - 1) * segs + j, (n - 1) * segs + (j + 1) % segs, c))
    if cap_bottom:
        zb, rb = profile[0]
        verts.append((0, 0, zb)); c = len(verts) - 1
        for j in range(segs):
            faces.append(((j + 1) % segs, j, c))
    return mesh_obj(name, verts, faces, material, par, loc, rot, subsurf=subsurf)


def sphere(name, loc, scale, material, par=None, seg=24, ring=14, rot=(0, 0, 0), subsurf=0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=seg, ring_count=ring, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    if par:
        o.parent = par
    if subsurf:
        m = o.modifiers.new("subsurf", "SUBSURF"); m.levels = subsurf; m.render_levels = subsurf
    return o


def torus(name, loc, major, minor, material, par=None, rot=(0, 0, 0), scale=(1, 1, 1), mseg=64, nseg=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=mseg, minor_segments=nseg, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    if par:
        o.parent = par
    return o


def tube_curve(name, pts, radius, material, par=None, loc=(0, 0, 0), radii=None, res=12, bevel_res=4, cyclic=False, fill_caps=True):
    """Smooth tube through points (list of xyz). radii = per point radius multipliers."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = res
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = fill_caps
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]
        bp.co = Vector(p)
        bp.handle_left_type = "AUTO"; bp.handle_right_type = "AUTO"
        bp.radius = (radii[i] if radii else 1.0)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    link(o); o.location = loc
    if material:
        cu.materials.append(material)
    if par:
        o.parent = par
    return o


def key(ob, path, frame, value, index=-1):
    if index >= 0:
        getattr(ob, path)[index] = value
    else:
        setattr(ob, path, value)
    ob.keyframe_insert(data_path=path, frame=frame, index=index)


def key_node(node, input_name, frame, value):
    node.inputs[input_name].default_value = value
    node.inputs[input_name].keyframe_insert("default_value", frame=frame)


def sine_sway(ob, path, f0, f1, base, amp, freq, phase=0.0, step=2):
    for f in range(f0, f1 + 1, step):
        key(ob, path, f, base + amp * math.sin(f * freq + phase))


# --------------------------------------------------------------------- procedural PBR materials
def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _nt(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def _mix(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMixRGB")
    n.inputs["Fac"].default_value = fac
    for src, nm in ((a, "Color1"), (b, "Color2")):
        if isinstance(src, (tuple, list)):
            n.inputs[nm].default_value = (src[0], src[1], src[2], 1.0)
        else:
            nt.links.new(src, n.inputs[nm])
    return n.outputs["Color"]


def pbr(name, base, rough=0.5, metal=0.0, sss=0.0, sss_radius=(1.0, 0.35, 0.2), sss_scale=0.05,
        emission=None, emit_strength=0.0, noise_var=0.10, rough_var=0.18, bump_scale=18.0, bump_strength=0.25,
        bump_detail=6.0, scale_noise=7.0, coat=0.0, sheen=0.0, aniso=0.0, ior=1.45, spec=0.5, stretch=(1, 1, 1)):
    """Principled BSDF with layered procedural noise: colour variation, roughness map and bump."""
    m, nt, out = _nt(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    # ---- broad colour variation noise
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = scale_noise
    n1.inputs["Detail"].default_value = 6.0
    n1.inputs["Roughness"].default_value = 0.55
    n1.inputs["Distortion"].default_value = 0.25
    nt.links.new(mp.outputs[0], n1.inputs["Vector"])
    dark = tuple(max(0.0, c * (1.0 - noise_var * 1.8)) for c in base[:3])
    lite = tuple(min(1.0, c * (1.0 + noise_var)) for c in base[:3])
    cmix = nt.nodes.new("ShaderNodeMixRGB")
    cmix.inputs["Color1"].default_value = (*dark, 1.0)
    cmix.inputs["Color2"].default_value = (*lite, 1.0)
    nt.links.new(n1.outputs["Fac"], cmix.inputs["Fac"])
    nt.links.new(cmix.outputs["Color"], b.inputs["Base Color"])
    # ---- roughness variation map
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = scale_noise * 3.1
    n2.inputs["Detail"].default_value = 8.0
    n2.inputs["Roughness"].default_value = 0.62
    nt.links.new(mp.outputs[0], n2.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.25; rr.inputs["From Max"].default_value = 0.75
    rr.inputs["To Min"].default_value = max(0.02, rough - rough_var)
    rr.inputs["To Max"].default_value = min(1.0, rough + rough_var)
    nt.links.new(n2.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    # ---- layered micro bump: fine noise + second scale
    n3 = nt.nodes.new("ShaderNodeTexNoise")
    n3.inputs["Scale"].default_value = bump_scale
    n3.inputs["Detail"].default_value = bump_detail
    n3.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs[0], n3.inputs["Vector"])
    n4 = nt.nodes.new("ShaderNodeTexNoise")
    n4.inputs["Scale"].default_value = bump_scale * 5.3
    n4.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs[0], n4.inputs["Vector"])
    hsum = nt.nodes.new("ShaderNodeMath"); hsum.operation = "MULTIPLY_ADD"
    hsum.inputs[1].default_value = 0.35
    nt.links.new(n4.outputs["Fac"], hsum.inputs[0])
    nt.links.new(n3.outputs["Fac"], hsum.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(hsum.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # ---- base values
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    b.inputs["Specular IOR Level"].default_value = spec
    if sss > 0:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_radius
        b.inputs["Subsurface Scale"].default_value = sss_scale
    if coat > 0:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if sheen > 0:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.4
    if aniso > 0:
        b.inputs["Anisotropic"].default_value = aniso
    if emission is not None and emit_strength > 0:
        b.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


def _node_input(nt, socket, input_name):
    """Return the input socket that feeds socket (the MixRGB node) so we can attach a Fac link."""
    for l in nt.links:
        if l.to_socket == socket:
            return l.from_node.inputs[l.to_socket.name]
    return None


def emit(name, color, strength=6.0, noise_scale=0.0, noise_amount=0.0, gradient=False, transparent_mix=0.0, facing_power=0.0):
    """Emission shader for magical energy. Optional animated fractal noise, radial gradient, fresnel aura."""
    m, nt, out = _nt(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "Emission"
    em.inputs["Color"].default_value = (*color[:3], 1.0)
    em.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if noise_amount > 0:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.name = "FractalNoise"
        n.inputs["Scale"].default_value = noise_scale
        n.inputs["Detail"].default_value = 9.0
        n.inputs["Roughness"].default_value = 0.68
        n.inputs["Distortion"].default_value = 1.2
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.72
        mr.inputs["To Min"].default_value = 1.0 - noise_amount
        mr.inputs["To Max"].default_value = 1.0 + noise_amount * 0.6
        nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        mm.inputs[1].default_value = strength
        nt.links.new(mr.outputs["Result"], mm.inputs[0])
        nt.links.new(mm.outputs[0], em.inputs["Strength"])
        # colour modulation with noise too
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (color[0] * 0.65, color[1] * 0.55, color[2] * 0.35, 1)
        cr.color_ramp.elements[1].color = (min(1, color[0] * 1.0), min(1, color[1] * 1.0), min(1, color[2] * 1.0), 1)
        nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    if gradient:
        g = nt.nodes.new("ShaderNodeTexGradient")
        g.gradient_type = "SPHERICAL"
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (-0.5, -0.5, -0.5)
        mp.inputs["Scale"].default_value = (2, 2, 2)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], g.inputs["Vector"])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        mm.inputs[1].default_value = strength
        nt.links.new(g.outputs["Fac"], mm.inputs[0])
        nt.links.new(mm.outputs[0], em.inputs["Strength"])
    if facing_power > 0:
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"
        pw.inputs[1].default_value = facing_power
        nt.links.new(lw.outputs["Facing"], pw.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        mm.inputs[1].default_value = strength
        nt.links.new(pw.outputs[0], mm.inputs[0])
        nt.links.new(mm.outputs[0], em.inputs["Strength"])
    if transparent_mix > 0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = transparent_mix
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


# --------------------------------------------------------------------- lights and camera
def look_at(o, loc, target):
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def area(name, loc, target, energy, color=(1, 1, 1), size=1.0, shape="RECTANGLE", size_y=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy; ld.color = color; ld.shape = shape
    ld.size = size
    if size_y:
        ld.size_y = size_y
    o = bpy.data.objects.new(name, ld); link(o)
    look_at(o, loc, target)
    return o


def point(name, loc, energy, color=(1, 1, 1), radius=0.15):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); link(o); o.location = loc
    return o


def spot(name, loc, target, energy, color=(1, 1, 1), angle=0.5, blend=0.6, radius=0.25):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy; ld.color = color; ld.spot_size = angle; ld.spot_blend = blend; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); link(o)
    look_at(o, loc, target)
    return o


def make_cam(lens=50.0, fstop=2.2, focus_dist=3.5, name="CAM"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens; cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.focus_distance = focus_dist
    cam = bpy.data.objects.new(name, cd); link(cam)
    bpy.context.scene.camera = cam
    return cam


def cam_keys(cam, f0, f1, loc_fn, tgt_fn, step=1, focus_fn=None):
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / max(1, (f1 - f0))
        l = loc_fn(t); g = tgt_fn(t)
        look_at(cam, l, g)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        if focus_fn:
            cam.data.dof.focus_distance = focus_fn(t)
            cam.data.dof.keyframe_insert("focus_distance", frame=f)


def burst_light(o, frames_energy):
    for f, e in frames_energy:
        o.data.energy = e
        o.data.keyframe_insert("energy", frame=f)


# --------------------------------------------------------------------- render
def render_still(path, frame=1):
    sc = bpy.context.scene
    sc.frame_set(frame)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("STILL_DONE", path, round(time.time() - t, 1), "s", flush=True)
    return time.time() - t


def render_range(outdir, prefix, f0, f1):
    sc = bpy.context.scene
    os.makedirs(outdir, exist_ok=True)
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(outdir, "%s_%04d.png" % (prefix, f))
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print("FRAME", prefix, f, round(time.time() - t, 1), "s", flush=True)
