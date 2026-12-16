# "JJ and Mikey TRAPPED on a TINY Island?!"  (unofficial Maizen fan animation)
# 2160 frames @24 fps (90 s), 1920x1080. R-G MC Rig v1.0 (MIT, Ra-gu) for JJ & Mikey, Blender 5.x.
# blender -b -P scene_island.py -- [--stills 1,30] [--frames S E] [--engine EEVEE|CYCLES] [--samples N] [--res P]
#                                  [--out DIR] [--track out.json] [--save f.blend]
# Without the rig file (e.g. Blender 4.3 test) characters become grey proxy boxes (MOCK mode).
import bpy, bmesh, math, os, sys, time, random, json
from mathutils import Vector, Matrix, Euler, Quaternion

D = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(D, "assets"); T = os.path.join(D, "tex")
RIG = os.path.join(D, "rig/R-G_MC_Rig_v1.0/R-G_Rig_v1.0.blend")
MOCK = not os.path.exists(RIG)
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
def arg(k, n=1, default=None):
    if k in argv:
        i = argv.index(k); v = argv[i+1:i+1+n]
        return v if n > 1 else v[0]
    return default
OUT = arg("--out", default=os.path.join(D, "frames"))
RES = int(arg("--res", default="100"))
SAMPLES = int(arg("--samples", default="8"))
ENGINE = arg("--engine", default="EEVEE")
FPS = 24; END = 2160
R = math.radians
WL = -1.125          # water surface (Minecraft water block = 14/16 high)
SWIM_Z = WL - 1.51   # root z of a swimming character (shoulders just at the surface)
SIT_Z = -0.61        # root z offset of a character sitting on a flat surface
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = END

# ---------------- materials ----------------
def img(path): return bpy.data.images.load(path, check_existing=True)
def tex_mat(name, path, tint=None, alpha=False, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.2
    t = n.new("ShaderNodeTexImage"); t.image = img(path); t.interpolation = "Closest"
    col = t.outputs["Color"]
    if tint:
        mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        l.new(col, mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1)
        col = mix.outputs[2]
    l.new(col, b.inputs["Base Color"])
    if alpha: l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit:
        l.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m, t
def flat_mat(name, rgb, emit=0.0, alpha=1.0, rough=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.0
    if emit: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    return m
def srgb(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c)

mats = {}
def blockmat(key, path, tint=None, alpha=False):
    if key not in mats: mats[key] = tex_mat(key, path, tint, alpha)[0]
    return mats[key]
def block(x, y, z, top, side, bottom=None, name="blk", alpha=False, size=1.0, center=False):
    """Textured cube. (x,y,z) = min corner, or the centre if center=True."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    s = size; o = -s/2 if center else 0.0
    c = [(o, o, o), (o+s, o, o), (o+s, o+s, o), (o, o+s, o), (o, o, o+s), (o+s, o, o+s), (o+s, o+s, o+s), (o, o+s, o+s)]
    v = [bm.verts.new(p) for p in c]
    fs = [((4, 5, 6, 7), 0), ((3, 2, 1, 0), 2), ((0, 1, 5, 4), 1), ((1, 2, 6, 5), 1), ((2, 3, 7, 6), 1), ((3, 0, 4, 7), 1)]
    for idx, mi in fs:
        f = bm.faces.new([v[i] for i in idx]); f.material_index = mi
        for loop, u in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): loop[uvl].uv = u
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.location = (x, y, z)
    me.materials.append(blockmat(top, os.path.join(T, top), None, alpha))
    me.materials.append(blockmat(side, os.path.join(T, side), None, alpha))
    me.materials.append(blockmat(bottom or top, os.path.join(T, bottom or top), None, alpha))
    return ob
def box(name, center, size, mat, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if parent: o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.location = Vector(center)
    return o
def tbox(name, center, size, tex, parent=None):
    """Box with a texture tiled 1 tile per unit (planks etc), UVs via cube projection."""
    o = box(name, center, size, blockmat(tex+"_tile", os.path.join(T, tex)), parent)
    me = o.data; uvl = me.uv_layers.new()
    for poly in me.polygons:
        nrm = poly.normal
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(nrm.z) > 0.5: uv = (co.x, co.y)
            elif abs(nrm.x) > 0.5: uv = (co.y, co.z)
            else: uv = (co.x, co.z)
            uvl.data[li].uv = uv
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

# ---------------- keyframe helpers ----------------
def key(ob, f, loc=None, rot=None, scale=None, hide=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: ob.scale = scale if hasattr(scale, "__len__") else (scale,)*3; ob.keyframe_insert("scale", frame=f)
    if hide is not None:
        ob.hide_render = hide; ob.keyframe_insert("hide_render", frame=f)
        ob.hide_viewport = hide; ob.keyframe_insert("hide_viewport", frame=f)
def show(ob, f0, f1=None):
    """visible from f0 to f1 (inclusive), hidden otherwise"""
    key(ob, 1, hide=True) if f0 > 1 else None
    key(ob, f0, hide=False)
    if f1 is not None and f1 < END: key(ob, f1+1, hide=True)
    if f0 > 1:
        key(ob, f0-1, hide=True)
def popin(ob, f, s=1.0):
    key(ob, f-1, scale=0.001); key(ob, f, scale=0.3*s); key(ob, f+2, scale=1.18*s); key(ob, f+4, scale=s)
def popout(ob, f):
    key(ob, 1, hide=False); key(ob, f-1, scale=1.0); key(ob, f+1, scale=1.25); key(ob, f+3, scale=0.001); key(ob, f+4, hide=True)
def ease(t): t = max(0.0, min(1.0, t)); return t*t*(3-2*t)
def lerp(a, b, t): return a + (b-a)*t
def vlerp(a, b, t): return tuple(vlerp(x, y, t) if hasattr(x, "__len__") else lerp(x, y, t) for x, y in zip(a, b))
def kf(keys, f):
    """piecewise eased interpolation of (frame, value) keys; value = number or tuple"""
    if f <= keys[0][0]: return keys[0][1]
    for (fa, va), (fb, vb) in zip(keys, keys[1:]):
        if fa <= f <= fb:
            t = ease((f-fa)/max(1, fb-fa))
            return vlerp(va, vb, t) if hasattr(va, "__len__") else lerp(va, vb, t)
    return keys[-1][1]

# ---------------- world: islands, ocean, sky ----------------
def island(cx, cy, tree_dy, tag):
    blocks = []
    for i in range(3):
        for j in range(3):
            x = cx-1.5+i; y = cy-1.5+j
            blocks.append(block(x, y, -1, "grass_block_top_t.png", "grass_block_side.png", "dirt.png", name=tag+"_grass"))
            blocks.append(block(x, y, -2, "dirt.png", "dirt.png", name=tag+"_dirt"))
    tree = []
    tx, ty = cx-0.5, cy+tree_dy-0.5
    for z in range(0, 5): tree.append(block(tx, ty, z, "oak_log_top.png", "oak_log.png", name=tag+"_log"))
    cells = [(a, b, z) for z in (3, 4) for a in range(-2, 3) for b in range(-2, 3) if not (abs(a) == 2 and abs(b) == 2) and (a, b) != (0, 0)]
    cells += [(a, b, 5) for a in (-1, 0, 1) for b in (-1, 0, 1)] + [(0, 0, 6), (1, 0, 6), (-1, 0, 6), (0, 1, 6), (0, -1, 6)]
    for (a, b, z) in cells:
        tree.append(block(tx+a, ty+b, z, "oak_leaves_t.png", "oak_leaves_t.png", name=tag+"_leaf", alpha=True))
    # foam rim where the island meets the water
    return blocks, tree
I1_BLOCKS, I1_TREE = island(0, 0, +1, "isl1")     # tree on the north (back) row
I2Y = -96.0
I2_BLOCKS, I2_TREE = island(0, I2Y, -1, "isl2")   # the second tiny island (far south), tree on its south row
I2 = Vector((0, I2Y, 0))

# animated colour sockets (sky + ocean) keyed per time of day
TOD_SOCKETS = {}   # name -> list of sockets
def tod_socket(name, sock):
    TOD_SOCKETS.setdefault(name, []).append(sock)

def fog_sockets(nt, top_res=None):
    """v3 mist factor nodes: mist * smoothstep(d0, d1, view distance) [* height factor] -> returns factor output"""
    N, L = nt.nodes, nt.links
    camd = N.new("ShaderNodeCameraData")
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    L.new(camd.outputs["View Distance"], mr.inputs["Value"])
    tod_socket("fd0", mr.inputs["From Min"]); tod_socket("fd1", mr.inputs["From Max"])
    mist = N.new("ShaderNodeValue"); mist.outputs[0].default_value = 0.0; tod_socket("mist", mist.outputs[0])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(mr.outputs[0], m1.inputs[0]); L.new(mist.outputs[0], m1.inputs[1])
    if top_res is None: return m1.outputs[0]
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sp.inputs[0])
    hr = N.new("ShaderNodeMapRange"); hr.interpolation_type = "SMOOTHSTEP"
    hr.inputs["From Min"].default_value = 2.0; hr.inputs["From Max"].default_value = 5.2
    hr.inputs["To Min"].default_value = 1.0; hr.inputs["To Max"].default_value = top_res
    L.new(sp.outputs["Z"], hr.inputs["Value"])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs[0], m2.inputs[0]); L.new(hr.outputs[0], m2.inputs[1])
    return m2.outputs[0]
def fog_color(nt):
    """v3: the sky's own colour in this view direction (same gradient as the world), so fogged blocks melt into the sky"""
    N, L = nt.nodes, nt.links
    geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Incoming"], sp.inputs[0])
    neg = N.new("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1.0; L.new(sp.outputs["Z"], neg.inputs[0])
    g = N.new("ShaderNodeMapRange"); g.inputs["From Min"].default_value = -0.02; g.inputs["From Max"].default_value = 0.55; L.new(neg.outputs[0], g.inputs["Value"])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 0.7; L.new(g.outputs[0], pw.inputs[0])
    hz = N.new("ShaderNodeRGB"); hz.outputs[0].default_value = (*srgb("e8e4dc"), 1); tod_socket("horizon", hz.outputs[0])
    zn = N.new("ShaderNodeRGB"); zn.outputs[0].default_value = (*srgb("b4c6d8"), 1); tod_socket("zenith", zn.outputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(pw.outputs[0], mx.inputs["Factor"]); L.new(hz.outputs[0], mx.inputs[6]); L.new(zn.outputs[0], mx.inputs[7])
    return mx.outputs[2]
def add_fog(m, top_res=0.15):
    nt = m.node_tree; N, L = nt.nodes, nt.links
    out = [n for n in N if n.type == "OUTPUT_MATERIAL"][0]; src = out.inputs["Surface"].links[0].from_socket
    fac = fog_sockets(nt, top_res)
    em = N.new("ShaderNodeEmission"); L.new(fog_color(nt), em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    fogsh = em.outputs[0]
    tex = [n for n in N if n.type == "TEX_IMAGE"]
    b = [n for n in N if n.type == "BSDF_PRINCIPLED"][0]
    if b.inputs["Alpha"].links:   # leaves: keep the holes transparent inside the fog too
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
        L.new(b.inputs["Alpha"].links[0].from_socket, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); fogsh = mx.outputs[0]
    fm = N.new("ShaderNodeMixShader"); L.new(fac, fm.inputs[0]); L.new(src, fm.inputs[1]); L.new(fogsh, fm.inputs[2])
    L.new(fm.outputs[0], out.inputs["Surface"])

# ocean
bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, -20, WL))
OCEAN = bpy.context.object; OCEAN.name = "ocean"
om = bpy.data.materials.new("ocean"); om.use_nodes = True; nt = om.node_tree; N_ = nt.nodes; L_ = nt.links
bsdf = N_["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = 0.22; bsdf.inputs["Specular IOR Level"].default_value = 0.35
tc = N_.new("ShaderNodeTexCoord"); mp = N_.new("ShaderNodeMapping"); L_.new(tc.outputs["Object"], mp.inputs["Vector"])
wt = N_.new("ShaderNodeTexImage"); wt.image = img(os.path.join(T, "water_tile.png")); wt.interpolation = "Closest"
L_.new(mp.outputs["Vector"], wt.inputs["Vector"])
ocol = N_.new("ShaderNodeRGB"); ocol.outputs[0].default_value = (*srgb("3f76e4"), 1); tod_socket("ocean", ocol.outputs[0])
mul = N_.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
L_.new(wt.outputs["Color"], mul.inputs[6]); L_.new(ocol.outputs[0], mul.inputs[7])
bright = N_.new("ShaderNodeMath"); bright.operation = "MULTIPLY"  # not used for colour; keep simple
camd = N_.new("ShaderNodeCameraData")
near = N_.new("ShaderNodeMapRange"); near.inputs["From Min"].default_value = 10; near.inputs["From Max"].default_value = 45
L_.new(camd.outputs["View Distance"], near.inputs["Value"])
flat = N_.new("ShaderNodeMix"); flat.data_type = "RGBA"; L_.new(near.outputs[0], flat.inputs["Factor"])
L_.new(mul.outputs[2], flat.inputs[6]); L_.new(ocol.outputs[0], flat.inputs[7])
far = N_.new("ShaderNodeMapRange"); far.inputs["From Min"].default_value = 60; far.inputs["From Max"].default_value = 420
L_.new(camd.outputs["View Distance"], far.inputs["Value"])
hz = N_.new("ShaderNodeRGB"); hz.outputs[0].default_value = (*srgb("bcd8ff"), 1); tod_socket("horizon", hz.outputs[0])
fog = N_.new("ShaderNodeMix"); fog.data_type = "RGBA"; L_.new(far.outputs[0], fog.inputs["Factor"])
L_.new(flat.outputs[2], fog.inputs[6]); L_.new(hz.outputs[0], fog.inputs[7])
L_.new(fog.outputs[2], bsdf.inputs["Base Color"])
# fade the far ocean to the horizon colour through emission too, so the horizon line melts into the sky
emf = N_.new("ShaderNodeMath"); emf.operation = "MULTIPLY"; emf.inputs[1].default_value = 0.9
L_.new(far.outputs[0], emf.inputs[0]); L_.new(hz.outputs[0], bsdf.inputs["Emission Color"]); L_.new(emf.outputs[0], bsdf.inputs["Emission Strength"])
OCEAN.data.materials.append(om)
# v3: mist layer over the ocean (inactive while mist = 0, so clear-weather shots are unchanged)
_oo = [n for n in N_ if n.type == "OUTPUT_MATERIAL"][0]; _osrc = _oo.inputs["Surface"].links[0].from_socket
_ofac = fog_sockets(nt)
_ohz = N_.new("ShaderNodeRGB"); _ohz.outputs[0].default_value = (*srgb("e8e4dc"), 1); tod_socket("horizon", _ohz.outputs[0])
_oem = N_.new("ShaderNodeEmission"); L_.new(_ohz.outputs[0], _oem.inputs["Color"])
_omx = N_.new("ShaderNodeMixShader"); L_.new(_ofac, _omx.inputs[0]); L_.new(_osrc, _omx.inputs[1]); L_.new(_oem.outputs[0], _omx.inputs[2]); L_.new(_omx.outputs[0], _oo.inputs["Surface"])
for f, x in ((1, 0.0), (END, 9.0)):
    mp.inputs["Location"].default_value = (x, x*0.6, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=f)
try:
    for fc in nt.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
except Exception: pass

# sky (own gradient: horizon -> zenith, stars, square sun + moon)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links
bg = wn["Background"]
wtc = wn.new("ShaderNodeTexCoord"); sep = wn.new("ShaderNodeSeparateXYZ"); wl.new(wtc.outputs["Generated"], sep.inputs[0])
grad = wn.new("ShaderNodeMapRange"); grad.inputs["From Min"].default_value = -0.02; grad.inputs["From Max"].default_value = 0.55
wl.new(sep.outputs["Z"], grad.inputs["Value"])
gpow = wn.new("ShaderNodeMath"); gpow.operation = "POWER"; gpow.inputs[1].default_value = 0.7; wl.new(grad.outputs[0], gpow.inputs[0])
shz = wn.new("ShaderNodeRGB"); shz.outputs[0].default_value = (*srgb("bcd8ff"), 1); tod_socket("horizon", shz.outputs[0])
szn = wn.new("ShaderNodeRGB"); szn.outputs[0].default_value = (*srgb("5e9df0"), 1); tod_socket("zenith", szn.outputs[0])
smix = wn.new("ShaderNodeMix"); smix.data_type = "RGBA"; wl.new(gpow.outputs[0], smix.inputs["Factor"])
wl.new(shz.outputs[0], smix.inputs[6]); wl.new(szn.outputs[0], smix.inputs[7])
vor = wn.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 260; wl.new(wtc.outputs["Generated"], vor.inputs["Vector"])
st_ = wn.new("ShaderNodeMath"); st_.operation = "LESS_THAN"; st_.inputs[1].default_value = 0.045; wl.new(vor.outputs["Distance"], st_.inputs[0])
star_amt = wn.new("ShaderNodeValue"); star_amt.outputs[0].default_value = 0.0; tod_socket("stars", star_amt.outputs[0])
stm = wn.new("ShaderNodeMath"); stm.operation = "MULTIPLY"; wl.new(st_.outputs[0], stm.inputs[0]); wl.new(star_amt.outputs[0], stm.inputs[1])
above = wn.new("ShaderNodeMath"); above.operation = "GREATER_THAN"; above.inputs[1].default_value = 0.05; wl.new(sep.outputs["Z"], above.inputs[0])
stm2 = wn.new("ShaderNodeMath"); stm2.operation = "MULTIPLY"; wl.new(stm.outputs[0], stm2.inputs[0]); wl.new(above.outputs[0], stm2.inputs[1])
sadd = wn.new("ShaderNodeMix"); sadd.data_type = "RGBA"; sadd.blend_type = "ADD"; wl.new(stm2.outputs[0], sadd.inputs["Factor"])
wl.new(smix.outputs[2], sadd.inputs[6]); sadd.inputs[7].default_value = (1, 1, 1, 1)
wl.new(sadd.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0

def disc(name, rgb, size, strength):
    bpy.ops.mesh.primitive_plane_add(size=size); o = bpy.context.object; o.name = name
    m = flat_mat(name, rgb, emit=strength); o.data.materials.append(m); o.visible_shadow = False
    try: o.visible_diffuse = False; o.visible_glossy = False
    except Exception: pass
    return o
SUN_DISC = disc("sun_disc", srgb("fff3b0"), 34, 6.0)
MOON_DISC = disc("moon_disc", srgb("e8eeff"), 26, 3.0)
def place_disc(o, az, el, f, dist=420):
    d = Vector((math.cos(R(az))*math.cos(R(el)), math.sin(R(az))*math.cos(R(el)), math.sin(R(el))))
    o.location = d*dist; o.keyframe_insert("location", frame=f)
    o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler(); o.keyframe_insert("rotation_euler", frame=f)

# blocky clouds
cm = flat_mat("cloud", srgb("ffffff"), rough=1.0)
CLOUDS = []
rnd = random.Random(3)
for i in range(34):
    a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(40, 260)
    c = (r*math.cos(a), -20 + r*math.sin(a), rnd.uniform(34, 40))
    o = box("cloud", c, (rnd.choice([6, 8, 10, 12, 16]), rnd.choice([4, 6, 8, 10]), 1.2), cm); o.visible_shadow = False; CLOUDS.append(o)

# lights
bpy.ops.object.light_add(type="SUN"); SUN = bpy.context.object; SUN.data.angle = R(3)
bpy.ops.object.light_add(type="SUN"); FILL = bpy.context.object; FILL.data.angle = R(25); FILL.data.use_shadow = False
FILL.rotation_euler = Vector((0.25, -1.0, 0.8)).to_track_quat("Z", "Y").to_euler()

# time-of-day presets: horizon, zenith, ocean (sRGB hex), stars, sun(az, el, energy, colour), fill(energy, colour), world strength, exposure
TODP = {
    "day":     dict(horizon="bcd8ff", zenith="5e9df0", ocean="3f76e4", stars=0.0, sun=(-62, 52, 3.2, "fff1dc"), fill=(0.8, "e8eeff"), ws=1.0, exp=-0.3, disc="sun"),
    "sunset":  dict(horizon="ff9a5a", zenith="4d5aa6", ocean="2f56a8", stars=0.0, sun=(-150, 9, 2.4, "ffb070"), fill=(0.45, "b8a0ff"), ws=1.0, exp=-0.15, disc="sun"),
    "night":   dict(horizon="22356a", zenith="060b22", ocean="13275a", stars=1.0, sun=(-115, 42, 1.0, "9db8ff"), fill=(0.75, "8098ff"), ws=0.9, exp=0.6, disc="moon"),
    "predawn": dict(horizon="7a6aa6", zenith="1b2a62", ocean="1f3a7a", stars=0.35, sun=(-115, 42, 1.3, "b5c4ff"), fill=(0.6, "9aa8ff"), ws=1.0, exp=0.3, disc="moon"),
    "morning": dict(horizon="ffd9b0", zenith="6aa6f0", ocean="3f76e4", stars=0.0, sun=(-35, 28, 3.0, "ffe2bc"), fill=(0.75, "e8eeff"), ws=1.0, exp=-0.25, disc="sun"),
    # v3: morning sea mist (fog on the sea + low-lying height fog on island blocks; only a tree top pokes out)
    "haze":    dict(horizon="f3dcc0", zenith="8db4e4", ocean="4679d4", stars=0.0, sun=(-35, 28, 2.4, "ffe6c8"), fill=(0.9, "eef0ff"), ws=1.0, exp=-0.2, disc="sun", mist=0.55, fd=(8.0, 45.0)),
    "mist":    dict(horizon="e8e4dc", zenith="b4c6d8", ocean="4f7fc4", stars=0.0, sun=(-35, 28, 1.7, "fff2e0"), fill=(1.15, "eef2ff"), ws=1.0, exp=-0.15, disc="none", mist=1.0, fd=(2.5, 11.0)),
}
TOD = [(1, "day"), (912, "day"), (913, "sunset"), (985, "sunset"), (1060, "night"), (1300, "night"), (1584, "predawn"), (1585, "morning"),
       (1680, "haze"), (1700, "mist"), (2022, "mist"), (2068, "morning"), (END, "morning")]
def apply_tod():
    for f, name in TOD:
        p = TODP[name]
        for s in TOD_SOCKETS["horizon"]: s.default_value = (*srgb(p["horizon"]), 1); s.keyframe_insert("default_value", frame=f)
        for s in TOD_SOCKETS["zenith"]: s.default_value = (*srgb(p["zenith"]), 1); s.keyframe_insert("default_value", frame=f)
        for s in TOD_SOCKETS["ocean"]: s.default_value = (*srgb(p["ocean"]), 1); s.keyframe_insert("default_value", frame=f)
        for s in TOD_SOCKETS["stars"]: s.default_value = p["stars"]; s.keyframe_insert("default_value", frame=f)
        for s in TOD_SOCKETS.get("mist", []): s.default_value = p.get("mist", 0.0); s.keyframe_insert("default_value", frame=f)
        for s in TOD_SOCKETS.get("fd0", []): s.default_value = p.get("fd", (20.0, 120.0))[0]; s.keyframe_insert("default_value", frame=f)
        for s in TOD_SOCKETS.get("fd1", []): s.default_value = p.get("fd", (20.0, 120.0))[1]; s.keyframe_insert("default_value", frame=f)
        az, el, en, col = p["sun"]
        d = Vector((math.cos(R(az))*math.cos(R(el)), math.sin(R(az))*math.cos(R(el)), math.sin(R(el))))
        SUN.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); SUN.keyframe_insert("rotation_euler", frame=f)
        SUN.data.energy = en; SUN.data.keyframe_insert("energy", frame=f)
        SUN.data.color = srgb(col); SUN.data.keyframe_insert("color", frame=f)
        FILL.data.energy = p["fill"][0]; FILL.data.keyframe_insert("energy", frame=f)
        FILL.data.color = srgb(p["fill"][1]); FILL.data.keyframe_insert("color", frame=f)
        bg.inputs["Strength"].default_value = p["ws"]; bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
        sc.view_settings.exposure = p["exp"]; sc.view_settings.keyframe_insert("exposure", frame=f)
        place_disc(SUN_DISC, az, max(el, 4), f); place_disc(MOON_DISC, -115, 42, f)
        key(SUN_DISC, f, hide=(p["disc"] != "sun")); key(MOON_DISC, f, hide=(p["disc"] != "moon"))

# ---------------- props ----------------
def item(name, tex, size=0.5, side=False):
    m = blockmat(tex+"item", os.path.join(T, tex), None, True)
    bpy.ops.mesh.primitive_plane_add(size=size, rotation=(R(90), 0, R(-90) if side else 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = size/16
    return o
AXE = item("axe", "iron_axe.png", 0.62, side=True)
PLANK_H = block(0, 0, 0, "oak_planks.png", "oak_planks.png", name="plank_hand", size=0.26, center=True)
FISH = item("fish", "cod.png", 0.85)

# torch (night)
TORCH = empty("torch", (-1.2, 0.9, 0.0))
box("torch_stick", (0, 0, 0.3), (0.12, 0.12, 0.6), flat_mat("stick", srgb("6b4a2b")), TORCH)
box("torch_flame", (0, 0, 0.64), (0.14, 0.14, 0.12), flat_mat("flame", srgb("ff9a1f"), emit=2.5), TORCH)
bpy.ops.object.light_add(type="POINT", location=(0, 0, 0.75)); TL = bpy.context.object; TL.parent = TORCH
TL.data.energy = 45; TL.data.color = srgb("ffb45a"); TL.data.shadow_soft_size = 0.15
for o in [TORCH] + list(TORCH.children): show(o, 1001, 1584)

# raft: 3x2 plank slabs on the +X side of island 1
RAFT = []
RAFT_TOP = WL + 0.2
for i in range(3):
    for j in range(2):
        c = (2.0 + i, -0.5 + j, RAFT_TOP - 0.125)
        RAFT.append(tbox("raft", c, (0.98, 0.98, 0.25), "oak_planks.png"))
# boat (built at the front of island 1, sails to island 2)
BOAT_Z0 = WL + 0.12
BOAT = empty("boat", (0, -3.25, BOAT_Z0))
bt = "oak_planks.png"
BOAT_PARTS = [
    tbox("boat_floor", (0, 0, -0.14), (1.3, 2.6, 0.14), bt, BOAT),
    tbox("boat_side_l", (-0.59, 0, 0.12), (0.12, 2.6, 0.5), bt, BOAT),
    tbox("boat_side_r", (0.59, 0, 0.12), (0.12, 2.6, 0.5), bt, BOAT),
    tbox("boat_front", (0, -1.24, 0.12), (1.06, 0.12, 0.5), bt, BOAT),
    tbox("boat_back", (0, 1.24, 0.12), (1.06, 0.12, 0.5), bt, BOAT),
]
PADDLES = []
for sgn in (-1, 1):
    pv = empty(f"paddle_pv{sgn}", (sgn*0.68, -0.1, 0.32), BOAT)
    stick = box("paddle_stick", (sgn*0.28, 0, -0.32), (0.07, 0.07, 0.95), flat_mat("pstick", srgb("8a6a3e")), pv)
    stick.rotation_euler = (0, R(-sgn*40), 0)
    blade = tbox("paddle_blade", (sgn*0.58, 0, -0.68), (0.06, 0.32, 0.42), bt, pv)
    blade.rotation_euler = (0, R(-sgn*40), 0)
    PADDLES.append(pv)
# shark fin + shadow
FIN = empty("fin", (6.5, 2.5, WL - 0.8))
finm = flat_mat("fin", srgb("4b5966"), rough=0.6)
def fin_mesh():
    me = bpy.data.meshes.new("finm"); bm = bmesh.new()
    prof = [(0.38, 0.0), (-0.34, 0.0), (-0.22, 0.30), (-0.30, 0.66)]   # front-bottom, back-bottom, back notch, tip
    th = 0.045
    vf = [bm.verts.new((x, -th, z)) for x, z in prof]; vb = [bm.verts.new((x, th, z)) for x, z in prof]
    bm.faces.new([vf[0], vf[3], vf[2], vf[1]]); bm.faces.new([vb[0], vb[1], vb[2], vb[3]])
    for i in range(4):
        j = (i+1) % 4; bm.faces.new([vf[i], vf[j], vb[j], vb[i]])
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("finv", me); sc.collection.objects.link(o); me.materials.append(finm)
    o.parent = FIN; return o
fin_mesh()
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=0.01)
SHADOW = bpy.context.object; SHADOW.name = "shark_shadow"; SHADOW.scale = (1.05, 0.38, 1.0)
SHADOW.data.materials.append(flat_mat("sshadow", srgb("0b1830"), alpha=0.35)); SHADOW.visible_shadow = False
# splash / sparkle particles
splash_m = flat_mat("splash", srgb("d8f0ff"), emit=0.25)
spark_m = flat_mat("spark", srgb("b8ff4a"), emit=4.0)
gold_m = flat_mat("gold", srgb("ffe066"), emit=4.0)
def particles(f0, pos, n=16, up=(3.0, 5.0), spread=1.6, size=0.13, mat=splash_m, life=20, g=14.0, seed=0, shrink=False, floor=WL):
    rr = random.Random(seed or f0)
    for i in range(n):
        o = box("p", pos, (size, size, size), mat); o.visible_shadow = False
        a = rr.uniform(0, 2*math.pi); sp = rr.uniform(0.3, 1.0)*spread
        vx, vy, vz = math.cos(a)*sp, math.sin(a)*sp, rr.uniform(*up)
        last = f0
        for k in range(0, life+1):
            t = k/FPS; z = pos[2] + vz*t - 0.5*g*t*t
            if z < floor and k > 2: break
            key(o, f0+k, loc=(pos[0]+vx*t, pos[1]+vy*t, z), rot=(t*6, t*4, 0))
            if shrink: key(o, f0+k, scale=max(0.01, 1-k/life))
            last = f0+k
        show(o, f0, last)
def splash(f0, pos, big=1.0, seed=0):
    particles(f0, (pos[0], pos[1], WL+0.05), n=int(18*big), up=(2.5*big, 4.5*big), spread=1.4*big, size=0.12+0.04*big, seed=seed)
def sparkle(f0, pos, n=14, mat=spark_m, up=(1.5, 3.5), spread=1.2):
    particles(f0, pos, n=n, up=up, spread=spread, size=0.1, mat=mat, life=22, g=3.0, shrink=True, floor=-99)

# ---------------- characters: R-G rig ----------------
class Char:
    def __init__(self, name, skin, iris, sclera=(1, 1, 1), eye_h=1.0, eye_dy=0.0, mouth=None, brow="3a2016", pup=(1.0, 1.0), lipb=(1.0, 1.0), reflect=True):
        self.name = name
        self.root = bpy.data.objects.new(name, None); sc.collection.objects.link(self.root)
        if MOCK:
            self._mock(name); return
        with bpy.data.libraries.load(RIG, link=False) as (src, dst):
            dst.collections = ["R-G MC Rig v1.0"]
        col = dst.collections[0]; col.name = name + "_rig"; sc.collection.children.link(col)
        for ch in col.children:
            if "カスタム" in ch.name: ch.hide_render = True
        obs = list(col.all_objects)
        import re
        base = lambda o: re.sub(r"\.\d{3}$", "", o.name)
        self.ob = {}
        for o in obs:
            b = base(o); self.ob.setdefault(b, o)
        for b, o in self.ob.items(): o.name = f"{name}~{b}"
        self.arm = self.ob["R-G MC Rig v1.0"]
        im = img(skin); im.name = name + "_skin"
        for o in obs:
            if o.type == 'MESH':
                for m in o.data.materials:
                    if m and m.node_tree:
                        for n in m.node_tree.nodes:
                            if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] == 64:
                                n.image = im; n.interpolation = "Closest"
        self.arm.parent = self.root; self.arm.matrix_parent_inverse = Matrix.Identity(4)
        self.s0 = self.arm.scale.copy()
        self.P = self.arm.pose.bones
        for n in ("R_Arm", "L_Arm", "R_Arm_Bottom", "L_Arm_Bottom", "R_Leg", "L_Leg", "R_Leg_Bottom", "L_Leg_Bottom", "Chest", "Pelvis", "R_Upper_Eyelid", "L_Upper_Eyelid", "R_Lower_Eyelid", "L_Lower_Eyelid", "Lip", "head"):
            self.P[n].rotation_mode = "XYZ"
        for ib, sb in (("R_eye_edit.001", "R_eye_edit"), ("L_eye_edit", "L_eye_edit.001")):
            self.P[ib]["カラー"] = list(iris); self.P[sb]["カラー"] = list(sclera)
            if "反射光" in self.P[ib].keys(): self.P[ib]["反射光"] = reflect
        self.pup = pup; self.lipb = lipb
        if mouth: self.P["Mouse_edit"]["カラー"] = list(mouth)
        self.eye_h = eye_h; self.eye_dy = eye_dy
        bpy.context.view_layer.update()
        bm_ = flat_mat(name+"_brow", srgb(brow))
        tm_ = flat_mat(name+"_tear", srgb("4fb4ec"), emit=0.45)   # v2: dimmer wet streak so the moving drops read on top
        self.brow = {}; self.tear = {}
        for s, x in (("R", -0.115), ("L", 0.115)):
            self.brow[s] = self._headbox(f"{name}_brow{s}", (x, -0.2603, 1.678 + (0.061*eye_h)/2 + 0.018 - 0.061*eye_dy), (0.12, 0.006, 0.022), bm_)
            self.tear[s] = self._headbox(f"{name}_tear{s}", (x - 0.02*(1 if s == "R" else -1), -0.2606, 1.60), (0.045, 0.006, 0.11), tm_)
            self.tear[s].scale = (1, 1, 0.001); self.tear[s].hide_render = True
        # v2: animated tear drops (3 per eye) that slide down the cheek and drip off the chin
        dm_ = flat_mat(name+"_tear_drop", srgb("9fe8ff"), emit=1.0); hm_ = flat_mat(name+"_tear_hi", srgb("ffffff"), emit=1.5)
        self.drops = {}
        for s, x in (("R", -0.115), ("L", 0.115)):
            self.drops[s] = []
            for i in range(3):
                d = self._headbox(f"{name}_tear_drop{s}{i}", (x - 0.02*(1 if s == "R" else -1), -0.272, 1.635), (0.042, 0.012, 0.052), dm_)
                hl = box(f"{name}_tear_drophi{s}{i}", (0, 0, 0), (0.013, 0.006, 0.016), hm_, d); hl.location = (-0.008, -0.008, 0.01); hl.visible_shadow = False
                d.scale = (0.001, 0.001, 0.001); d.hide_render = True
                self.drops[s].append(d)
        for s in ("R", "L"):
            pb = self.P[f"{s}_Eye"]; pb.scale = (eye_h, 1, 1); pb.location = (eye_dy, 0, 0)
        # which head-bone axis points out of the face (rest pose, character faces -Y)
        M = (self.arm.matrix_world @ self.P["head"].matrix).to_3x3().normalized()
        best = max(((i, s) for i in range(3) for s in (1, -1)), key=lambda a: (M.col[a[0]]*a[1]).dot(Vector((0, -1, 0))))
        self.fwd_axis = best

    def _mock(self, name):
        bpy.ops.object.armature_add(); self.arm = bpy.context.object; self.arm.name = name+"_arm"
        bpy.ops.object.mode_set(mode="EDIT")
        eb = self.arm.data.edit_bones; eb.remove(eb[0])
        names = ["R_Arm", "L_Arm", "R_Arm_Bottom", "L_Arm_Bottom", "R_Leg", "L_Leg", "R_Leg_Bottom", "L_Leg_Bottom", "Chest", "Pelvis", "R_Upper_Eyelid", "L_Upper_Eyelid", "R_Lower_Eyelid", "L_Lower_Eyelid", "Lip", "head", "R_Eye", "L_Eye", "Pupils_Position", "Eye_Open", "R_Arm_Item", "L_Arm_Item"]
        for n in names:
            b = eb.new(n); b.head = (0, 0, 1.5); b.tail = (0, 0, 1.8)
        bpy.ops.object.mode_set(mode="OBJECT")
        self.arm.parent = self.root; self.s0 = self.arm.scale.copy(); self.P = self.arm.pose.bones
        for pb in self.P: pb.rotation_mode = "XYZ"
        col = srgb("c03030") if name == "JJ" else srgb("40c040")
        box(name+"_proxy_body", (0, 0, 0.98), (0.49, 0.25, 1.46), flat_mat(name+"px", col), self.root)
        box(name+"_proxy_head", (0, 0, 1.71), (0.49, 0.49, 0.49), flat_mat(name+"ph", srgb("e0b090")), self.root)
        box(name+"_proxy_face", (0, -0.25, 1.71), (0.3, 0.02, 0.15), flat_mat(name+"pf", srgb("202020")), self.root)
        mb = flat_mat("pb", (1, 1, 1))
        self.brow = {s: box(f"{name}_brow{s}", (0, 0, 0), (0.01, 0.01, 0.01), mb) for s in "RL"}
        self.tear = {s: box(f"{name}_tear{s}", (0, 0, 0), (0.01, 0.01, 0.01), mb) for s in "RL"}
        self.drops = {s: [box(f"{name}_tear_drop{s}{i}", (0, 0, 0), (0.01, 0.01, 0.01), mb) for i in range(3)] for s in "RL"}
        self.eye_h = 1; self.eye_dy = 0; self.pup = (1, 1); self.lipb = (1, 1); self.fwd_axis = (0, 1)

    def _headbox(self, n, center_w, size, mat):
        pv = bpy.data.objects.new(n + "_pv", None); sc.collection.objects.link(pv)
        pv.parent = self.arm; pv.parent_type = "BONE"; pv.parent_bone = "head"
        bpy.context.view_layer.update()
        pv.matrix_world = Matrix.Translation(center_w)
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object; o.name = n; o.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.data.materials.append(mat)
        o.parent = pv; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0)
        o.visible_shadow = False
        return o

def pkey(pb, f, rot=None, loc=None, scale=None):
    if rot is not None: pb.rotation_euler = rot; pb.keyframe_insert("rotation_euler", frame=f)
    if loc is not None: pb.location = loc; pb.keyframe_insert("location", frame=f)
    if scale is not None: pb.scale = scale; pb.keyframe_insert("scale", frame=f)

def pose(c, f, loc, yaw, rarm=(0, 0), larm=(0, 0), relb=0, lelb=0, rleg=0, lleg=0, rknee=0, lknee=0,
         head=(0, 0, 0), lean=0, squash=1.0, root_rot=None):
    """Angles in degrees. arm=(forward raise, outward). leg: forward +. knee/elbow: bend +.
    head=(nod down, turn left, tilt). lean: chest forward. squash: <1 squashes (volume kept)."""
    key(c.root, f, loc=loc, rot=root_rot if root_rot is not None else (0, 0, R(yaw)))
    s = squash; k = 1/math.sqrt(s); key(c.arm, f, scale=(c.s0[0]*k, c.s0[1]*k, c.s0[2]*s))
    P = c.P
    pkey(P["R_Arm"], f, rot=(R(-rarm[0]), 0, R(rarm[1])))
    pkey(P["L_Arm"], f, rot=(R(-larm[0]), 0, R(-larm[1])))
    pkey(P["R_Arm_Bottom"], f, rot=(R(-max(0.2, relb)), 0, 0))
    pkey(P["L_Arm_Bottom"], f, rot=(R(-max(0.2, lelb)), 0, 0))
    pkey(P["R_Leg"], f, rot=(R(-rleg), 0, 0)); pkey(P["L_Leg"], f, rot=(R(-lleg), 0, 0))
    pkey(P["R_Leg_Bottom"], f, rot=(R(max(0.2, rknee)), 0, 0)); pkey(P["L_Leg_Bottom"], f, rot=(R(max(0.2, lknee)), 0, 0))
    pkey(P["head"], f, rot=(R(head[2]), R(head[1]), R(-head[0])))
    pkey(P["Chest"], f, rot=(0, 0, R(-lean)))

BASE = dict(rarm=(4, 6), larm=(4, 6), relb=12, lelb=12, rleg=0, lleg=0, rknee=0, lknee=0, head=(0, 0, 0), lean=0, squash=1.0, root_rot=None)
def Pz(c, f, loc, yaw=0, **kw):
    d = dict(BASE); d.update(kw); pose(c, f, loc, yaw, **d)
SITP = dict(rleg=88, lleg=88, rknee=84, lknee=84, rarm=(18, 2), larm=(18, 2), relb=30, lelb=30)       # sitting on an edge, shins hanging
BOATP = dict(rleg=110, lleg=110, rknee=60, lknee=60)                                                   # sitting on a floor, knees up
CHEER = dict(rarm=(155, -40), larm=(155, -40), relb=8, lelb=8)
FISTS = dict(rarm=(70, 30), larm=(70, 30), relb=95, lelb=95)
SHOCKA = dict(rarm=(70, 65), larm=(70, 65), relb=50, lelb=50)
def yaw_to(p, cpos, off=0.0):
    return math.degrees(math.atan2(cpos[0]-p[0], -(cpos[1]-p[1]))) + off
def orient(U, F):
    """root rotation so the body's up = U and the face points along F"""
    U = Vector(U).normalized(); F = Vector(F); F = (F - U*F.dot(U)).normalized()
    Y = -F; Z = U; X = Y.cross(Z)
    m = Matrix((X, Y, Z)).transposed()
    return m.to_euler("XYZ")
LYING = lambda headdir_yaw: (R(-90), 0, R(headdir_yaw))   # on the back, face up; head toward yaw dir (0 = +Y)

EXPR = {
    "neutral": ((1.0, 1.0), 1.0, (0.0, 0), 0.0, (1.0, 1.0, 0.0), (0.0, 0), 0),
    "happy":   ((1.0, 1.0), 1.0, (0.28, 0), 0.26, (0.9, 2.0, 0.0), (0.022, -8), 0),
    "shock":   ((1.25, 1.1), 0.5, (-0.5, 0), 0.0, (1.8, 1.1, 0.3), (0.035, 0), 0),
    "angry":   ((1.0, 1.0), 0.9, (0.45, 22), 0.2, (0.7, 1.4, 0.0), (-0.015, 24), 0),
    "smug":    ((1.0, 1.0), 1.0, (0.55, -6), 0.25, (0.7, 1.6, 0.0), (0.010, -14), 0),
    "cry":     ((1.0, 1.0), 1.1, (0.35, -20), 0.3, (1.6, 1.4, 0.3), (0.025, -22), 1),
    "hurt":    ((0.4, 1.2), 0.8, (0.6, 0), 0.6, (1.5, 1.2, 0.3), (0.0, 18), 0),
    "sad":     ((1.0, 1.0), 1.05, (0.3, -18), 0.15, (0.75, 1.0, 0.0), (0.028, -20), 0),
    "determined": ((1.0, 1.0), 0.95, (0.32, 14), 0.12, (0.7, 1.6, 0.0), (-0.008, 16), 0),
    "joy":     ((1.12, 1.05), 1.05, (0.0, 0), 0.1, (2.1, 2.4, 0.0), (0.045, 0), 0),   # wide open eyes, raised level brows, big open grin
    "joy_row": ((1.12, 1.05), 1.05, (0.0, 0), 0.1, (1.5, 2.3, 0.0), (0.045, 0), 0),   # v3: same open happy eyes/brows, calmer grin while rowing
    "tshock":  ((1.45, 1.25), 1.1, (-0.6, 0), 0.0, (3.0, 1.2, 0.35), (0.06, 0), 0),     # v3 thumbnail: very wide eyes with readable pupils, big O mouth
    "effort":  ((1.12, 1.05), 1.0, (0.0, 0), 0.1, (1.3, 2.4, 0.0), (0.03, 10), 0),     # v3: hard rowing: open eyes, slightly set brows, gritted wide grin
}
def face(c, kind, f):
    if MOCK: return
    es, pup, ul, ll, lip, brow, tears = EXPR[kind]
    P = c.P
    for s in ("R", "L"):
        sg = 1 if s == "R" else -1
        pkey(P[f"{s}_Eye"], f, scale=(c.eye_h*es[0], 1, es[1]), loc=(c.eye_dy, 0, 0))
        pkey(P[f"{s}_Upper_Eyelid"], f, loc=(ul[0], 0, 0), rot=(0, R(ul[1]), 0))
        pkey(P[f"{s}_Lower_Eyelid"], f, loc=(ll, 0, 0))
        b = c.brow[s]
        key(b, f, loc=(0, 0, brow[0] + 0.061*c.eye_h*(es[0]-1)/2), rot=(0, R(sg*brow[1]), 0))
        key(c.tear[s], f, scale=(1, 1, 1.0 if tears else 0.001), hide=not tears)
    pkey(P["Pupils_Position"], f, scale=(pup*c.pup[0], 1, pup*c.pup[1]))
    pkey(P["Lip"], f, scale=(lip[0]*c.lipb[0], 1, lip[1]*c.lipb[1]), loc=(lip[2], 0, 0))
def tear_stream(c, f0, f1, period=24):
    """looping tear drops: each slides from the lower eyelid down the cheek (accelerating), then drips off the chin"""
    for s in ("R", "L"):
        for i, d in enumerate(c.drops[s]):
            key(d, 1, hide=True, scale=0.001); key(d, f0-1, hide=True, scale=0.001); key(d, f0, hide=False)
            off = i*period//3 + (period//6 if s == "L" else 0)
            for f in range(f0, f1+1):
                u = ((f - f0 + off) % period)/period
                if u < 0.72:   # slide down the cheek
                    v = u/0.72; dz = -0.175*(v**1.5); dy = 0.0
                    sc_ = (1.0, 1.0, 0.85 + 0.35*v) if v > 0.06 else (0.5, 1.0, 0.5)
                else:          # drip off the chin and fall
                    v = (u-0.72)/0.28; dz = -0.175 - 0.32*v*v - 0.05*v; dy = -0.05*v
                    sc_ = (0.85*(1-0.5*v), 1.0, 1.0*(1-0.5*v))
                key(d, f, loc=(0, dy, dz), scale=sc_)
            key(d, f1+1, hide=True, scale=0.001)
def eyes(c, f, closed):
    pkey(c.P["Eye_Open"], f, loc=(2 if closed else 0, 0, 0))
def blink(c, f):
    pb = c.P["Eye_Open"]
    pkey(pb, f-1, loc=(0, 0, 0)); pkey(pb, f+1, loc=(2, 0, 0)); pkey(pb, f+2, loc=(2, 0, 0)); pkey(pb, f+4, loc=(0, 0, 0))
def blinks(c, start, end, every=(50, 84), seed=1, avoid=()):
    rnd = random.Random(seed); f = start + rnd.randint(12, 36)
    while f < end - 5:
        if not any(a-3 <= f <= b+3 for a, b in avoid): blink(c, f)
        f += rnd.randint(*every)
def look(c, f, x=0.0, z=0.0):  # pupils: x down+, z = character's right+
    pkey(c.P["Pupils_Position"], f, loc=(x, 0, z))

JJ = Char("JJ", os.path.join(A, "jj_skin_noeyes.png"), iris=srgb("2f9fe0"), sclera=srgb("f4f4ff"), eye_h=2.0, eye_dy=0.5, brow="3b2119", pup=(0.8, 0.62), lipb=(0.55, 0.6), mouth=srgb("6b3a2e"))
MK = Char("Mikey", os.path.join(A, "mikey_skin_noface.png"), iris=srgb("101010"), sclera=srgb("ffffff"), eye_h=1.0, eye_dy=0.0, mouth=srgb("3a0d08"), brow="1f5a12", pup=(0.75, 0.75), lipb=(0.9, 1.0))

# hand props on JJ's right hand bone (rest pose: arm hangs, hand at z~0.76)
bpy.context.view_layer.update()
for o in (AXE, PLANK_H):
    if MOCK: o.parent = JJ.root; o.location = (-0.366, -0.19, 0.95); continue
    o.parent = JJ.arm; o.parent_type = "BONE"; o.parent_bone = "R_Arm_Item"
    bpy.context.view_layer.update()
    o.matrix_world = (Matrix.Translation((-0.366, -0.19, 0.95)) @ Matrix.Rotation(R(90), 4, 'X')) if o is AXE else Matrix.Translation((-0.366, -0.06, 0.66))
show(AXE, 577, 621)
show(PLANK_H, 651, 730); show(PLANK_H, 1381, 1470)

# ================= ANIMATION =================
# helper motions --------------------------------------------------------------
def hold(c, f0, f1, loc, yaw=0, **kw):
    Pz(c, f0, loc, yaw, **kw); Pz(c, f1, loc, yaw, **kw)
def swim(c, f0, f1, p0, p1, yaw, head=(0, 0, 0), period=14, seed=0, yaw1=None):
    for f in range(f0, f1+1):
        t = (f-f0)/max(1, f1-f0); ph = 2*math.pi*(f-f0)/period
        x, y = lerp(p0[0], p1[0], ease(t)), lerp(p0[1], p1[1], ease(t))
        Pz(c, f, (x, y, SWIM_Z + 0.04*math.sin(ph*2)), yaw if yaw1 is None else lerp(yaw, yaw1, ease(t)),
           rarm=(35 + 20*math.sin(ph), 40), larm=(35 - 20*math.sin(ph), 40), relb=30, lelb=30,
           rleg=20*math.sin(ph), lleg=-20*math.sin(ph), rknee=20, lknee=20, head=head, lean=10)
def jump(c, f0, f1, p0, p1, h, yaw0, yaw1, start_pose=None, arms=CHEER, rot_fn=None):
    """ballistic hop from p0 to p1 (root positions) between f0 and f1"""
    for f in range(f0, f1+1):
        t = (f-f0)/(f1-f0)
        p = (lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t), lerp(p0[2], p1[2], t) + 4*h*t*(1-t))
        kw = dict(arms); kw.update(rleg=25, lleg=-10, rknee=50, lknee=50)
        if rot_fn: kw["root_rot"] = rot_fn(t)
        Pz(c, f, p, lerp(yaw0, yaw1, ease(t)), **kw)
def run(c, f, loc, yaw, period=10, amp=45, lean=14, head=(0, 0, 0)):
    ph = 2*math.pi*f/period; s = math.sin(ph); co = math.cos(ph)
    bob = 0.06*abs(co)
    Pz(c, f, (loc[0], loc[1], loc[2]+bob), yaw, rarm=(-amp*0.9*s, 8), larm=(amp*0.9*s, 8), relb=70, lelb=70,
       rleg=amp*s, lleg=-amp*s, rknee=10+70*max(0, co), lknee=10+70*max(0, -co), lean=lean, head=head)

# camera positions are needed for 'face the camera' yaws: shot table first (pure data), cameras built later
SHOTS = []
def shot(name, f0, f1, path, lens=35, fstop=None, shake=(), focus=None):
    SHOTS.append(dict(name=name, f0=f0, f1=f1, path=path, lens=lens, fstop=fstop, shake=shake, focus=focus))
def cam_at(f):
    for s in SHOTS:
        if s["f0"] <= f <= s["f1"]:
            p = s["path"]; return kf(p, f)[0] if isinstance(p, list) else p(f)[0]
    return (0, -6, 2)
def PK(keys):  # camera path from [(f, loc, target)] keys -> list form [(f, (loc, target))]
    return [(f, (tuple(l), tuple(t))) for f, l, t in keys]

J1 = (-0.62, -0.55, 0); M1 = (0.62, -0.55, 0)   # standing spots on island 1

# ---- S1 HOOK 1-96 ----------------------------------------------------------------------------
# JJ & Mikey asleep on their backs, heads toward +Y
JJ_LIE = (-0.8, 0.42, 0.125); MK_LIE = (0.8, 0.42, 0.125)
hold(JJ, 1, 30, JJ_LIE, root_rot=LYING(180), rarm=(0, 3), larm=(0, 3))
face(JJ, "neutral", 1); eyes(JJ, 1, True); eyes(JJ, 9, True); eyes(JJ, 11, False); face(JJ, "shock", 12); look(JJ, 1, 0, 0)
look(JJ, 16, 0, 0.5); look(JJ, 22, 0, -0.5)
shot("1a_eyes", 1, 30, PK([(1, (-0.8, -0.79, 0.95), (-0.8, -1.29, 0.3)), (30, (-0.8, -0.72, 1.05), (-0.8, -1.29, 0.3))]), lens=40, fstop=8)
hold(MK, 1, 150, MK_LIE, root_rot=LYING(180), rarm=(0, 3), larm=(0, 3))
face(MK, "neutral", 1); eyes(MK, 1, True)
for f in range(1, 151, 12):  # snoring belly bob
    Pz(MK, f, (MK_LIE[0], MK_LIE[1], MK_LIE[2]+0.03), root_rot=LYING(180), rarm=(0, 3), larm=(0, 3), squash=1.03)
    Pz(MK, f+6, MK_LIE, root_rot=LYING(180), rarm=(0, 3), larm=(0, 3))
# 1b: cut - JJ jumps up screaming, drone pulls back fast to reveal the tiny island
for f in range(31, 97):
    t = ease((f-31)/6); sh = math.sin(f*2.1)*0.05 if f < 60 else 0
    Pz(JJ, f, (J1[0], J1[1], 0.12*math.sin(math.pi*min(1, (f-31)/8)) if f < 39 else 0), yaw_to(J1, (-0.2, -6, 0), 0),
       rarm=(lerp(20, 160, t), lerp(10, 30, t)), larm=(lerp(20, 160, t), lerp(10, 30, t)), relb=25, lelb=25,
       head=(-12, 6*math.sin(f*0.9), sh*40), squash=0.92 if f in (31, 32) else 1.0)
face(JJ, "shock", 31); look(JJ, 31, 0, 0)
blinks(JJ, 31, 96, seed=2)
def drone(f):
    t = (f-31)/65; e = 1-(1-t)**3
    loc = (lerp(-0.6, -9, e), lerp(-2.6, -18, e), lerp(1.75, 12.5, e))
    tgt = (lerp(-0.62, 0, e), lerp(-0.55, 0, e), lerp(1.65, 0.4, e))
    return (loc, tgt)
shot("1b_drone", 31, 96, lambda f: drone(f), lens=30, shake=[(31, 46, 0.05)])

# ---- S2 4-12s 97-288: Mikey asleep, JJ shakes him, both look around, look at camera ? -------------
# 2a (97-150): JJ leans over sleeping Mikey and shakes him
JJ_SH = (-0.15, -0.55, 0)
for f in range(97, 151):
    shaking = f >= 112
    jit = 0.05*math.sin(f*1.7) if shaking else 0
    Pz(JJ, f, JJ_SH, 105, lean=32, rarm=(70+12*math.sin(f*1.7) if shaking else 60, 8), larm=(70-12*math.sin(f*1.7) if shaking else 60, 8),
       relb=20, lelb=20, rknee=18, lknee=18, head=(18, 0, 0))
    if shaking:
        Pz(MK, f, (MK_LIE[0]+jit, MK_LIE[1], MK_LIE[2]), root_rot=(R(-90), R(jit*120), R(180)), rarm=(0, 18), larm=(0, 18))
face(JJ, "angry", 97); face(JJ, "determined", 112); look(JJ, 97, 0.4, 0)
shot("2a_shake", 97, 150, PK([(97, (3.7, -2.0, 2.0), (0.3, -0.5, 0.7)), (150, (3.45, -1.8, 1.95), (0.3, -0.5, 0.7))]), lens=25)
# 2b (151-190): CU Mikey, eyes snap open, shock
hold(MK, 151, 190, MK_LIE, root_rot=LYING(180), rarm=(0, 3), larm=(0, 3))
eyes(MK, 160, True); eyes(MK, 162, False); face(MK, "neutral", 151); face(MK, "shock", 163); look(MK, 163, 0, -0.4); look(MK, 175, 0, 0.4)
shot("2b_mikey_wakes", 151, 190, PK([(151, (0.8, -0.79, 0.98), (0.8, -1.29, 0.3)), (190, (0.8, -0.74, 1.05), (0.8, -1.29, 0.3))]), lens=36, fstop=8, shake=[(163, 170, 0.03)])
hold(JJ, 151, 190, JJ_SH, 105, lean=10, rarm=(20, 8), larm=(20, 8), relb=30, lelb=30)
# 2c (191-240): both standing, look left, right (pupils lead)
CAM2C = (0, -5.2, 1.55)
J2 = (-0.8, -0.55, 0); M2 = (0.8, -0.55, 0)
yj = yaw_to(J2, CAM2C, 12); ym = yaw_to(M2, CAM2C, -12)
for c, p, y in ((JJ, J2, yj), (MK, M2, ym)):
    Pz(c, 191, p, y)
    Pz(c, 203, p, y); Pz(c, 208, p, y, head=(0, 50, 0)); Pz(c, 217, p, y, head=(0, 50, 0))
    Pz(c, 223, p, y, head=(0, -50, 0)); Pz(c, 232, p, y, head=(0, -50, 0)); Pz(c, 236, p, y, head=(0, 0, 0)); Pz(c, 240, p, y)
for c in (JJ, MK):
    face(c, "shock", 191); look(c, 191, 0, 0); look(c, 200, 0, -0.7); look(c, 214, 0, 0.7); look(c, 230, 0, 0)
shot("2c_look_around", 191, 240, PK([(191, (0, -5.4, 1.6), (0, -0.4, 1.25)), (240, (0, -4.9, 1.55), (0, -0.4, 1.3))]), lens=34)
# 2d (241-288): both look at the camera, shrug  (? bubbles in post)
for c, p, y in ((JJ, J2, yj), (MK, M2, ym)):
    Pz(c, 241, p, y); Pz(c, 246, p, y, rarm=(25, 35), larm=(25, 35), relb=70, lelb=70, head=(-4, 0, 10 if c is JJ else -10), squash=0.97)
    Pz(c, 288, p, y, rarm=(25, 35), larm=(25, 35), relb=70, lelb=70, head=(-4, 0, 10 if c is JJ else -10))
for c in (JJ, MK): face(c, "neutral", 241); look(c, 241, 0, 0)
blink(JJ, 262); blink(MK, 270)
shot("2d_camera", 241, 288, PK([(241, (0, -3.9, 1.65), (0, -0.4, 1.55)), (288, (0, -3.3, 1.65), (0, -0.4, 1.6))]), lens=36, fstop=8)

# ---- S3 12-24s 289-576: attempt 1 - swim, shark fin, leap back into JJ's arms ------------------
MK_EDGE = (1.12, -0.5, 0)
for f in range(289, 312):   # Mikey walks to the east edge, confident
    t = ease((f-289)/18)
    Pz(MK, f, (lerp(M2[0], MK_EDGE[0], t), lerp(M2[1], MK_EDGE[1], t), 0), lerp(ym, 70, t), rarm=(15, 8), larm=(15, 8), relb=20, lelb=20, head=(-6, 0, 0))
face(MK, "smug", 289); look(MK, 289, 0, 0)
Pz(MK, 312, MK_EDGE, 70, rarm=(-30, 10), larm=(-30, 10), relb=10, lelb=10, rknee=40, lknee=40, lean=25, squash=0.9)
Pz(MK, 318, MK_EDGE, 70, rarm=(-40, 10), larm=(-40, 10), relb=10, lelb=10, rknee=55, lknee=55, lean=30, squash=0.86)
MK_SPL = (3.1, -0.4)
def dive_rot(t):
    return Euler((0, 0, 0)).to_quaternion().slerp(orient((1, 0, -0.4), (0, -0.6, -1)).to_quaternion(), ease(t)).to_euler("XYZ")
for f in range(319, 331):
    t = (f-319)/11
    Pz(MK, f, (lerp(MK_EDGE[0], MK_SPL[0], t), lerp(-0.5, MK_SPL[1], t), lerp(0, SWIM_Z, t) + 4*1.4*t*(1-t)), 70,
       rarm=(170, 10), larm=(170, 10), relb=5, lelb=5, rleg=-10, lleg=-10, rknee=5, lknee=5)
splash(330, MK_SPL, 1.2)
# JJ watches from island (doubtful)
hold(JJ, 289, 336, J1, yaw_to(J1, (4.6, -4.0, 1.5), -10), rarm=(10, 10), larm=(10, 10), relb=60, lelb=60)
face(JJ, "neutral", 289); look(JJ, 289, 0, -0.5); blinks(JJ, 289, 336, seed=4)
shot("3a_dive", 289, 336, PK([(289, (4.8, -4.2, 1.6), (1.4, -0.4, 0.9)), (336, (5.4, -4.4, 1.4), (2.4, -0.4, 0.2))]), lens=28)
# 3b (337-400): Mikey swims toward camera happily; a fin rises behind him
swim(MK, 331, 400, MK_SPL, (5.0, -0.92), 85, head=(-12, 0, 0), yaw1=40)
face(MK, "happy", 337); look(MK, 337, 0, 0); blinks(MK, 337, 400, seed=5)
hold(JJ, 337, 400, J1, 75, rarm=(12, 10), larm=(12, 10), relb=60, lelb=60)
FINK = [(365, (6.3, 1.9)), (400, (5.6, 1.2)), (440, (4.9, 0.7)), (470, (4.4, 0.35))]
def fin_path(f):
    if f < 365: return (6.3, 1.9, WL - 0.9), 225
    if f <= 470:
        p = kf(FINK, f); p2 = kf(FINK, f+1)
        yw = math.degrees(math.atan2(p2[1]-p[1], p2[0]-p[0])) + 180 if p2 != p else 225
        return (p[0], p[1], WL - 0.02 - max(0, 0.9*(1-(f-365)/10))), yw
    if f <= 576:
        a = math.atan2(0.35, 4.4) + (f-470)*0.035; r = lerp(4.4, 3.4, ease((f-470)/40))
        return (r*math.cos(a), r*math.sin(a), WL - 0.02), math.degrees(a) + 90 + 180
    return (8, 8, WL - 2), 0
for f in range(337, 577):
    p, yw = fin_path(f)
    key(FIN, f, loc=p, rot=(0, 0, R(yw)))
    key(SHADOW, f, loc=(p[0], p[1], WL + 0.004), rot=(0, 0, R(yw)))
key(FIN, 336, loc=(8, 8, WL-2)); key(SHADOW, 336, loc=(8, 8, WL-2)); key(FIN, 577, loc=(8, 8, WL-2)); key(SHADOW, 577, loc=(8, 8, WL-2))
show(FIN, 337, 576); show(SHADOW, 337, 576)
for o in FIN.children: show(o, 337, 576)
splash(366, (6.0, 2.0), 0.6)
shot("3b_swim_fin", 337, 400, PK([(337, (8.6, -2.7, 0.55), (4.5, 0.2, 0.0)), (400, (8.2, -2.5, 0.5), (4.8, 0.0, -0.3))]), lens=24)
# 3c (401-436): CU Mikey hears something, pupils first, then turns his head back -> sees the fin
HK3C = [(401, (0, 0, 0)), (411, (0, 0, 0)), (416, (0, 35, 0)), (422, (0, 35, 0)), (426, (-8, 0, 0))]
for f in range(401, 441):
    Pz(MK, f, (5.0, -0.92, SWIM_Z + 0.03*math.sin(f*0.3)), 25, rarm=(40, 40), larm=(40, 40), relb=30, lelb=30, rknee=20, lknee=20, head=kf(HK3C, f), lean=10)
face(MK, "happy", 401); look(MK, 401, 0, 0); look(MK, 408, 0, -0.75); face(MK, "neutral", 408); face(MK, "shock", 418); look(MK, 425, 0, 0)
shot("3c_mikey_cu", 401, 436, PK([(401, (6.05, -3.3, -0.5), (5.0, -0.92, -0.72)), (436, (5.95, -3.1, -0.52), (5.0, -0.92, -0.72))]), lens=38, fstop=8)
# 3d (437-470): CU shock scream, shake; fin close behind
for f in range(441, 471):
    Pz(MK, f, (5.05 + 0.03*math.sin(f*2.5), -0.92, SWIM_Z + 0.08), 25, rarm=(160, -30), larm=(160, -30), relb=15, lelb=15,
       rknee=20, lknee=20, head=(-14, 0, 6*math.sin(f*1.3)))
face(MK, "shock", 437); look(MK, 437, 0, 0)
shot("3d_scream", 437, 470, PK([(437, (6.4, -3.75, -0.3), (5.05, -0.92, -0.55)), (444, (6.25, -3.45, -0.35), (5.05, -0.92, -0.55)), (470, (6.2, -3.38, -0.35), (5.05, -0.92, -0.55))]),
     lens=34, fstop=8, shake=[(437, 452, 0.05)])
# 3e (471-530): Mikey rockets out of the water and lands in JJ's arms
JJC = (0.05, -0.5, 0)   # JJ catching spot
ycatch = 8
CARRY_ROT = orient((-1, 0.1, 0.25), (0.0, -0.75, 0.66))
def carry_root(jp):
    U = Vector((-1, 0.1, 0.25)).normalized()
    hips = Vector((jp[0] + 0.12, jp[1] - 0.55, 0.95))
    return tuple(hips - U*0.732)
CR = carry_root(JJC)
q0 = Euler((0, 0, R(25))).to_quaternion(); q1 = CARRY_ROT.to_quaternion()
prev = None
for f in range(471, 499):
    t = (f-471)/27
    if f < 476:  # anticipation: sink
        Pz(MK, f, (5.05, -0.92, SWIM_Z - 0.15*ease((f-471)/5)), 25, rarm=(30, 20), larm=(30, 20), relb=40, lelb=40); continue
    t = (f-476)/22
    p = (lerp(5.05, CR[0], t), lerp(-0.92, CR[1], t), lerp(SWIM_Z, CR[2], t) + 4*3.2*t*(1-t))
    rr = q0.slerp(q1, ease(t)).to_euler("XYZ", prev) if prev else q0.slerp(q1, ease(t)).to_euler("XYZ"); prev = rr
    Pz(MK, f, p, 0, root_rot=rr, rarm=(150, 40), larm=(150, 40), relb=20, lelb=20, rleg=10, lleg=0, rknee=50, lknee=40)
splash(477, (5.05, -0.92), 1.3)
CARRY_MK = dict(rarm=(5, 5), larm=(5, 5), relb=10, lelb=10, rleg=5, lleg=0, rknee=85, lknee=80, head=(-10, 0, 0))
for f in range(499, 577):
    tremble = 0.012*math.sin(f*3.1)
    Pz(MK, f, (CR[0]+tremble, CR[1], CR[2] + (0.0 if f > 502 else -0.06*(503-f)/4)), 0, root_rot=CARRY_ROT, **CARRY_MK)
face(MK, "shock", 471); look(MK, 499, 0, 0)
# JJ: worried, opens arms, catches (squash), holds
for f in range(471, 577):
    if f < 486: Pz(JJ, f, JJC, ycatch, rarm=(30, 20), larm=(30, 20), relb=40, lelb=40, head=(-6, 0, 0))
    elif f < 498:
        t = ease((f-486)/8); Pz(JJ, f, JJC, ycatch, rarm=(lerp(30, 32, t), 12), larm=(lerp(30, 32, t), 12), relb=lerp(40, 45, t), lelb=lerp(40, 45, t), head=(-8, 0, 0))
    else:
        sq = 0.9 if f in (499, 500) else 1.0
        Pz(JJ, f, JJC, ycatch, rarm=(30, 8), larm=(30, 8), relb=45, lelb=45,
           rknee=12 if sq < 1 else 0, lknee=12 if sq < 1 else 0, head=(-6, 0, 0), squash=sq)
face(JJ, "shock", 471); look(JJ, 471, 0, -0.5); look(JJ, 499, 0, 0); blink(JJ, 520)
shot("3e_leap", 471, 530, PK([(471, (2.9, -5.9, 1.9), (2.6, -0.6, 0.4)), (530, (2.0, -5.0, 1.8), (0.6, -0.6, 1.1))]), lens=28, shake=[(499, 506, 0.03)])
# 3f (531-576): two-shot CU, both shocked, fin circling behind
face(JJ, "shock", 531); face(MK, "cry", 545); look(JJ, 531, 0, 0); look(MK, 531, 0, 0); blink(JJ, 556)
shot("3f_carry_cu", 531, 576, PK([(531, (0.45, -3.4, 2.15), (-0.2, -0.75, 1.3)), (576, (0.4, -3.15, 2.1), (-0.2, -0.75, 1.32))]), lens=32, fstop=9)

# ---- S4 24-38s 577-912: attempt 2 - chop tree, build raft, it breaks ---------------------------
JJ_CHOP = (0.0, -0.15, 0)
JJ_AXE = (1.0, 0.0, 0); JJ_AXE_YAW = yaw_to((1.0, 0.0), (0.5, 0.5), 0)   # v2: chops the trunk's south-east corner diagonally
for f in range(577, 621):
    raise_, elb, lean = 30, 25, 4
    for hit in (590, 603, 616):
        if hit-7 <= f < hit-2: t = ease((f-(hit-7))/5); raise_, elb, lean = lerp(30, 160, t), lerp(25, 60, t), lerp(4, -6, t)
        if hit-2 <= f <= hit: t = ease((f-(hit-2))/2); raise_, elb, lean = lerp(160, 70, t), lerp(60, 15, t), lerp(-6, 12, t)
        if hit < f <= hit+4: t = ease((f-hit)/4); raise_, elb, lean = lerp(70, 30, t), lerp(15, 25, t), lerp(12, 4, t)
    Pz(JJ, f, JJ_AXE, JJ_AXE_YAW, rarm=(raise_, 6), larm=(20, 10), relb=elb, lelb=20, rleg=8, lleg=-6, head=(4, 0, 0), lean=lean)
face(JJ, "determined", 577); look(JJ, 577, 0, 0)
hold(MK, 577, 620, (-1.1, 0.9, 0), yaw_to((-1.1, 0.9), JJ_AXE, 0), rarm=(20, 10), larm=(20, 10), relb=70, lelb=70, head=(-8, 0, 0))
face(MK, "happy", 577); look(MK, 577, 0, 0.5); blinks(MK, 577, 620, seed=8)
for hit in (590, 603, 616):
    particles(hit, (0.56, 0.44, 1.0), n=6, up=(1.5, 3), spread=1.0, size=0.08, mat=blockmat("oak_log.png", os.path.join(T, "oak_log.png")), life=12, g=9, floor=0)
shot("4a_chop", 577, 620, PK([(577, (-1.95, -0.52, 1.6), (0.75, 0.2, 1.42)), (620, (-1.8, -0.5, 1.6), (0.75, 0.2, 1.44))]), lens=32, shake=[(590, 593, 0.02), (603, 606, 0.02), (616, 619, 0.03)])
# 4b (621-650): tree pops into log items that fly to JJ
for i, o in enumerate(I1_TREE): popout(o, 622 + (i % 5))
LOGS = []
for i in range(6):
    o = block(0, 0, 0, "oak_log_top.png", "oak_log.png", name="logitem", size=0.28, center=True); LOGS.append(o)
    src = (rnd.uniform(-0.8, 0.8), rnd.uniform(0.6, 1.6), rnd.uniform(0.8, 4.0))
    for f in range(623, 645):
        t = (f-623)/21; e = ease(t)
        p = (lerp(src[0], JJ_CHOP[0]-0.6, e), lerp(src[1], JJ_CHOP[1]-0.1, e), lerp(src[2], 0.9, e) + 0.8*math.sin(math.pi*t))   # v2: land at JJ's side, not across his face
        key(o, f, loc=p, rot=(f*0.3+i, f*0.2, 0))
    show(o, 623, 644)
particles(622, (0, 1.0, 3.8), n=24, up=(1, 3), spread=2.5, size=0.16, mat=blockmat("oak_leaves_t.png", os.path.join(T, "oak_leaves_t.png"), alpha=True), life=22, g=6, floor=WL)
for f in range(621, 651):
    t = ease((f-621)/6); w = ease((f-626)/12)
    jp = (lerp(JJ_AXE[0], JJ_CHOP[0], w), lerp(JJ_AXE[1], JJ_CHOP[1], w), 0.07*abs(math.sin(math.pi*(f-626)/6)) if 626 <= f <= 638 else 0)
    Pz(JJ, f, jp, lerp(JJ_AXE_YAW, yaw_to(JJ_CHOP, (-0.6, -5.2), 0), ease((f-626)/10)), rarm=(lerp(30, 150, ease((f-640)/5)), lerp(25, -25, ease((f-640)/5))), larm=(lerp(20, 150, ease((f-640)/5)), lerp(25, -25, ease((f-640)/5))),
       relb=20, lelb=20, head=(-15, 0, 0))
face(JJ, "shock", 622); face(JJ, "happy", 640); look(JJ, 622, -0.6, 0); look(JJ, 640, 0, 0)
hold(MK, 621, 650, (-1.05, -1.0, 0), 20, rarm=(30, 30), larm=(30, 30), relb=40, lelb=40, head=(-25, 0, 0))   # v2: left side so he never hides JJ walking over from the trunk
face(MK, "shock", 622); look(MK, 622, -0.6, 0); face(MK, "joy", 640); look(MK, 640, 0, 0)
hold(MK, 651, 680, (0.85, -0.35, 0), yaw_to((0.85, -0.35), (-0.35, -2.45), -20), rarm=(20, 10), larm=(20, 10), relb=60, lelb=60, head=(-10, 25, 0))
shot("4b_tree_pop", 621, 650, PK([(621, (-0.6, -6.2, 2.3), (0, 0.2, 2.2)), (650, (-0.5, -5.4, 2.0), (0, -0.2, 1.6))]), lens=28)
sparkle(641, (JJ_CHOP[0]-0.6, JJ_CHOP[1]-0.15, 0.55), n=10, up=(0.4, 1.0), spread=0.45)   # v3: low beside JJ at the log pile, never across his face
# 4c (651-680): CU JJ crafting: plank pops into his hand
for f in range(651, 681):
    Pz(JJ, f, JJ_CHOP, yaw_to(JJ_CHOP, (-0.35, -2.45), 0), rarm=(150, -20), larm=(20, 10), relb=20, lelb=20, head=(-6, 0, 0))
face(JJ, "happy", 651); look(JJ, 651, -0.6, 0.4); look(JJ, 668, 0, 0)
PS0 = PLANK_H.scale.copy(); key(PLANK_H, 651, scale=tuple(PS0*0.01)); key(PLANK_H, 655, scale=tuple(PS0*1.2)); key(PLANK_H, 658, scale=tuple(PS0))
sparkle(655, (-0.45, -0.45, 2.3), n=8, mat=gold_m, up=(0.3, 0.9))
shot("4c_craft_cu", 651, 680, PK([(651, (-0.35, -2.6, 1.75), (0.1, -0.3, 1.65)), (680, (-0.3, -2.4, 1.75), (0.1, -0.3, 1.68))]), lens=34, fstop=8)
# 4d (681-730): high angle, raft slabs pop in one by one, JJ places them from the east edge
JJ_PL = (1.15, 0.0, 0)
for i, o in enumerate(RAFT):
    key(o, 1, hide=True); key(o, 683 + i*7, hide=False); popin(o, 684 + i*7)
for f in range(681, 731):
    ph = ((f-681) % 7)/7
    Pz(JJ, f, JJ_PL, 90 - 25, rarm=(lerp(120, 50, ease(ph*2)) if ph < 0.5 else lerp(50, 120, ease((ph-0.5)*2)), 6), larm=(15, 10), relb=20, lelb=20, lean=12, head=(15, 0, 0))
face(JJ, "determined", 681); look(JJ, 681, 0.4, 0); blink(JJ, 705)
hold(MK, 681, 730, (-0.75, -0.6, 0), 60, rarm=(20, 10), larm=(20, 10), relb=60, lelb=60)
face(MK, "happy", 681)
def orbit(c, r, h, a0, a1, f0, f1, tgt):
    return lambda f: ((c[0] + r*math.cos(R(lerp(a0, a1, (f-f0)/(f1-f0)))), c[1] + r*math.sin(R(lerp(a0, a1, (f-f0)/(f1-f0)))), h), tgt)
shot("4d_build_raft", 681, 730, orbit((2.0, 0, 0), 6.2, 6.0, -100, -55, 681, 730, (2.0, -0.1, -0.4)), lens=30)
# 4e (731-760): JJ proudly on the raft
JJ_RAFT = (3.5, 0.0, RAFT_TOP)
CAM4E = (3.9, -4.6, 1.3)
for f in range(731, 761):
    Pz(JJ, f, JJ_RAFT, yaw_to(JJ_RAFT, CAM4E, 10), rarm=(20, 15) if f < 745 else (155, -25), larm=(20, 15), relb=30 if f < 745 else 10, lelb=30, head=(-8, 0, 0), squash=0.95 if f in (745, 746) else 1)
face(JJ, "smug", 731); look(JJ, 731, 0, 0); face(JJ, "happy", 745)
hold(MK, 731, 760, (0.9, 0.6, 0), yaw_to((0.9, 0.6), (3.9, -4.6), 15), rarm=(20, 10), larm=(20, 10), relb=60, lelb=60)
face(MK, "happy", 731)
shot("4e_proud", 731, 760, PK([(731, CAM4E, (2.9, -0.1, 0.6)), (760, (3.8, -4.2, 1.2), (2.9, -0.1, 0.65))]), lens=32, fstop=9)
# 4f (761-790): Mikey runs and jumps onto the raft - it breaks, both splash
for f in range(761, 768): run(MK, f, (lerp(0.45, 0.95, (f-761)/7), -0.35, 0), 90, period=8, amp=50, lean=16)
Pz(MK, 768, (1.0, -0.35, 0), 90, rarm=(-30, 10), larm=(-30, 10), rknee=50, lknee=50, lean=25, squash=0.88)
jump(MK, 769, 780, (1.0, -0.35, 0), (2.35, -0.35, RAFT_TOP), 0.75, 90, 40)
Pz(MK, 781, (2.35, -0.35, RAFT_TOP), 40, **CHEER, rknee=30, lknee=30, squash=0.85)
for f in range(761, 783):
    Pz(JJ, f, JJ_RAFT, yaw_to(JJ_RAFT, (1.6, -6.4), 0 if f < 772 else 35), rarm=(30, 30), larm=(30, 30), relb=40, lelb=40, head=(0, 0, 0))
face(JJ, "happy", 761); face(JJ, "shock", 772); look(JJ, 772, 0, 0.6)
face(MK, "happy", 761); face(MK, "shock", 783)
for i, o in enumerate(RAFT):   # break apart
    c0 = Vector(o.location) if False else Vector((2.0 + i//2, -0.5 + i % 2, RAFT_TOP - 0.125))
    dirv = Vector((c0.x - 3.0, c0.y + 0.0, 0)).normalized() if (c0.x-3.0, c0.y) != (0, 0) else Vector((1, 0, 0))
    dirv = (dirv + Vector((random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), 0))).normalized()
    key(o, 782, loc=c0, rot=(0, 0, 0))
    for f in range(783, 800):
        t = (f-782)/FPS
        z = c0.z + 4.0*t - 7*t*t
        key(o, f, loc=(c0.x + dirv.x*2.2*t*3, c0.y + dirv.y*2.2*t*3, max(WL - 0.05, z)), rot=(t*5*dirv.y, -t*5*dirv.x, t*2))
    fin_p = (c0.x + dirv.x*2.2*0.708*3, c0.y + dirv.y*2.2*0.708*3)
    FLOAT_POS = fin_p
    for f in range(800, 1361, 8):
        key(o, f, loc=(fin_p[0] + 0.05*math.sin(f*0.05+i), fin_p[1], WL - 0.05 + 0.04*math.sin(f*0.08+i)), rot=(0.05*math.sin(f*0.1+i), 0.05*math.cos(f*0.1+i), i*0.5))
    o["float"] = fin_p
for f in range(783, 791):
    t = ease((f-783)/6)
    Pz(JJ, f, (JJ_RAFT[0], JJ_RAFT[1], lerp(RAFT_TOP, SWIM_Z, t)), yaw_to(JJ_RAFT, (1.6, -6.4), 35), **SHOCKA)
    Pz(MK, f, (2.35, -0.35, lerp(RAFT_TOP, SWIM_Z, t)), 40, **SHOCKA)
splash(784, (3.5, 0.0), 1.5); splash(785, (2.35, -0.35), 1.2, seed=99)
shot("4f_raft_breaks", 761, 790, PK([(761, (1.6, -6.4, 2.0), (1.9, -0.3, 0.5)), (790, (2.0, -6.0, 1.7), (2.8, -0.2, 0.0))]), lens=26, shake=[(783, 790, 0.05)])
# 4g (791-850): both bobbing in the water, wet; Mikey sheepish, JJ glares at him
CAM4G = (2.9, -4.2, 0.4); CAM4H = (4.35, -1.9)
JW = (3.45, -0.1); MW = (2.0, -0.5)
for f in range(791, 913):
    b = (0.04 if f < 851 else 0.012)*math.sin(f*0.25)
    Pz(JJ, f, (JW[0], JW[1], SWIM_Z + b - (0.04 if f >= 851 else 0)), yaw_to(JW, CAM4G, 15 if f < 815 else -20) if f < 851 else yaw_to(JW, CAM4H, 0), rarm=(20, 10), larm=(20, 10), relb=30, lelb=30, rknee=20, lknee=20,
       head=(0, 0 if f < 815 else -25, 0) if f < 851 else (-4, 0, 0))
    Pz(MK, f, (MW[0] if f < 851 else 1.55, MW[1] if f < 851 else -0.65, SWIM_Z + 0.04*math.sin(f*0.25+1)), yaw_to(MW, CAM4G, -10), rarm=(40, 40), larm=(40, 40), relb=30, lelb=30, rknee=20, lknee=20,
       head=(0, 0, 8))
face(JJ, "hurt", 791); face(JJ, "angry", 812); look(JJ, 791, 0, 0); look(JJ, 811, 0, 0.8)
face(MK, "hurt", 791); face(MK, "happy", 806); look(MK, 806, 0, -0.8); blink(MK, 832)
shot("4g_wet", 791, 850, PK([(791, CAM4G, (2.9, -0.4, -0.75)), (850, (2.9, -3.8, 0.35), (2.9, -0.4, -0.7))]), lens=34, fstop=9)
# 4h (851-912): CU JJ angry (anger mark in post), shake
face(JJ, "angry", 851); look(JJ, 851, 0, 0); blink(JJ, 880)
face(MK, "happy", 851)
shot("4h_angry_cu", 851, 912, PK([(851, (4.45, -2.15, -0.55), (3.45, -0.1, -0.8)), (855, (4.38, -1.95, -0.58), (3.45, -0.1, -0.8)), (912, (4.35, -1.9, -0.58), (3.45, -0.1, -0.8))]),
     lens=40, fstop=9, shake=[(852, 864, 0.035)])

# ---- S5 38-52s 913-1248: sunset -> night, the low point -----------------------------------------
JS = (-0.52, -1.25, SIT_Z); MS = (0.52, -1.25, SIT_Z)
for f in range(913, 1249, 12):
    pass
def sitk(c, f, p, yaw=0, head=(0, 0, 0), **kw):
    d = dict(SITP); d.update(kw); Pz(c, f, p, yaw, head=head, **d)
sitk(JJ, 913, JS, 0, head=(15, 0, 0)); sitk(MK, 913, MS, 0, head=(22, 0, 0))
sitk(JJ, 1000, JS, 0, head=(15, 0, 0)); sitk(MK, 1000, MS, 0, head=(25, 0, 0))
face(JJ, "sad", 913); face(MK, "sad", 913); look(JJ, 913, 0.3, 0); look(MK, 913, 0.4, 0)
blinks(JJ, 913, 1000, every=(40, 60), seed=12); blinks(MK, 913, 1000, every=(40, 60), seed=13)
shot("5a_sunset", 913, 1000, orbit((0, -1.0, 0), 7.5, 2.6, -120, -80, 913, 1000, (0, -1.0, 0.6)), lens=28)
# 5b (1001-1120): night, high angle slow dolly in
sitk(JJ, 1001, JS, 0, head=(20, 0, 0)); sitk(MK, 1001, MS, 0, head=(30, 0, 0))
sitk(JJ, 1060, JS, 0, head=(-25, 10, 0)); sitk(JJ, 1100, JS, 0, head=(-25, 10, 0)); sitk(JJ, 1120, JS, 0, head=(10, -20, 0))
sitk(MK, 1120, MS, 0, head=(30, 0, 0))
face(JJ, "sad", 1001); face(MK, "sad", 1001); look(JJ, 1055, -0.7, 0); look(JJ, 1100, 0, 0)
blinks(JJ, 1001, 1120, every=(40, 60), seed=14); blinks(MK, 1001, 1120, every=(40, 60), seed=15)
shot("5b_night_high", 1001, 1120, PK([(1001, (0, -7.2, 5.6), (0, -1.0, 0.5)), (1120, (0, -5.0, 3.9), (0, -1.1, 0.7))]), lens=30)
# 5c (1121-1190): CU Mikey cries a tear, slow dolly in
for f in range(1121, 1191, 6):
    sitk(MK, f, (MS[0], MS[1], SIT_Z + 0.015*math.sin(f*0.9)), -8, head=(8, 0, 6))
sitk(JJ, 1121, JS, 0, head=(10, -25, 0)); sitk(JJ, 1190, JS, 0, head=(10, -25, 0))
face(MK, "cry", 1121); look(MK, 1121, 0.3, 0); blink(MK, 1150); blink(MK, 1176)
tear_stream(MK, 1121, 1248)
shot("5c_mikey_cries", 1121, 1190, PK([(1121, (0.4, -4.0, 1.25), (0.12, -1.25, 1.05)), (1190, (0.38, -3.85, 1.23), (0.14, -1.25, 1.06))]), lens=38, fstop=8)
# 5d (1191-1248): CU JJ sad, looks at Mikey, then down at the water
sitk(JJ, 1191, JS, 8, head=(8, -28, 0)); sitk(JJ, 1215, JS, 8, head=(8, -28, 0)); sitk(JJ, 1225, JS, 8, head=(16, 5, 0)); sitk(JJ, 1248, JS, 8, head=(16, 5, 0))
sitk(MK, 1191, MS, -8, head=(15, 0, 6)); sitk(MK, 1248, MS, -8, head=(15, 0, 6))
face(JJ, "sad", 1191); look(JJ, 1191, 0, -0.6); look(JJ, 1219, 0.7, 0); blink(JJ, 1206)
shot("5d_jj_sad", 1191, 1248, PK([(1191, (-0.4, -4.0, 1.25), (-0.12, -1.25, 1.05)), (1248, (-0.38, -3.85, 1.23), (-0.14, -1.25, 1.06))]), lens=38, fstop=8)

# ---- S6 52-66s 1249-1584: the idea - fish jumps, JJ builds a boat ------------------------------
FJ0 = (-3.9, -2.5); FJ1 = (-2.7, -3.1)
for f in range(1249, 1291):
    t = (f-1256)/22
    if 0 <= t <= 1:
        key(FISH, f, loc=(lerp(FJ0[0], FJ1[0], t), lerp(FJ0[1], FJ1[1], t), WL + 4*1.8*t*(1-t)), rot=(0, R(lerp(-55, 55, t)), R(-15)))
key(FISH, 1255, loc=(FJ0[0], FJ0[1], WL-0.6)); key(FISH, 1279, loc=(FJ1[0], FJ1[1], WL-0.6))
show(FISH, 1255, 1279)
splash(1256, FJ0, 0.7); splash(1279, FJ1, 0.6)
sitk(JJ, 1249, JS, 0, head=(25, 0, 0)); sitk(JJ, 1262, JS, 0, head=(25, 0, 0)); sitk(JJ, 1268, JS, 0, head=(5, -15, 0)); sitk(JJ, 1290, JS, 0, head=(10, -20, 0))
sitk(MK, 1249, MS, 0, head=(20, 0, 0)); sitk(MK, 1290, MS, 0, head=(20, 0, 0))
face(JJ, "sad", 1249); face(JJ, "neutral", 1262); look(JJ, 1258, 0.3, 0.5); look(JJ, 1270, 0.5, -0.6); face(MK, "sad", 1249)
shot("6a_fish", 1249, 1290, PK([(1249, (-3.4, -7.0, 0.7), (-1.0, -2.6, 0.4)), (1290, (-3.2, -6.6, 0.75), (-1.0, -2.6, 0.5))]), lens=30)
# 6b (1291-1330): ECU JJ - eyes widen, idea (bulb in post)
sitk(JJ, 1291, JS, 10, head=(-5, 0, 0)); sitk(JJ, 1330, JS, 10, head=(-8, 0, 0))
sitk(MK, 1291, (1.2, -1.25, SIT_Z), 0, head=(20, 0, 0)); sitk(MK, 1330, (1.2, -1.25, SIT_Z), 0, head=(20, 0, 0))
face(JJ, "neutral", 1291); face(JJ, "shock", 1298); face(JJ, "happy", 1312); look(JJ, 1291, 0, 0)
shot("6b_idea", 1291, 1330, PK([(1291, (-1.25, -2.4, 1.2), (-0.65, -1.25, 1.12)), (1298, (-1.2, -2.22, 1.2), (-0.65, -1.25, 1.12)), (1330, (-1.18, -2.18, 1.2), (-0.65, -1.25, 1.12))]),
     lens=34, fstop=8, shake=[(1298, 1304, 0.02)])
# 6c (1331-1380): low heroic angle; JJ stands determined, the floating planks fly to him; level-up sparkle
JJH = (-0.2, -0.9, 0)
for f in range(1331, 1381):
    t = ease((f-1345)/12)
    Pz(JJ, f, JJH, yaw_to(JJH, (0.6, -4.2), 0), rarm=(lerp(10, 155, t), lerp(20, -25, t)), larm=(lerp(10, 40, t), 30), relb=lerp(20, 10, t), lelb=70, head=(-12, 0, 0), lean=-4, squash=0.94 if f in (1345, 1346) else 1)
face(JJ, "determined", 1331); look(JJ, 1331, 0, 0); face(JJ, "happy", 1360); blink(JJ, 1338)
for i, o in enumerate(RAFT):
    fp = o["float"]
    for f in range(1345, 1360):
        t = ease((f-1345)/14)
        key(o, f, loc=(lerp(fp[0], JJH[0], t), lerp(fp[1], JJH[1], t), lerp(WL, 2.9, t) + 1.2*math.sin(math.pi*t)), rot=(f*0.2, f*0.1, i), scale=lerp(1.0, 0.35, t))
    key(o, 1360, hide=True)
hold(MK, 1331, 1380, (1.0, -0.35, 0), yaw_to((1.0, -0.35), (0.9, -4.4), -25), rarm=(20, 10), larm=(20, 10), relb=60, lelb=60, head=(-10, 20, 0))
face(MK, "neutral", 1331); look(MK, 1331, -0.4, -0.5)
sparkle(1360, (JJH[0], JJH[1]-0.2, 2.4), n=18); sparkle(1362, (JJH[0], JJH[1]-0.2, 1.4), n=12, mat=gold_m)
shot("6c_heroic", 1331, 1380, PK([(1331, (0.9, -4.4, 0.35), (-0.2, -0.9, 1.55)), (1380, (0.7, -3.9, 0.3), (-0.2, -0.9, 1.6))]), lens=26)
# 6d (1381-1470): build montage - boat pieces pop in
BOAT_T = [1388, 1398, 1408, 1418, 1428]
for o, f in zip(BOAT_PARTS, BOAT_T): key(o, 1, hide=True); key(o, f-1, hide=False); popin(o, f)
for pv, f in zip(PADDLES, (1440, 1446)):
    for o in [pv] + list(pv.children):
        if o.type == "MESH": key(o, 1, hide=True); key(o, f-1, hide=False)
    popin(pv, f)
for o in [BOAT] + BOAT_PARTS: pass
JJB = (0.0, -1.15, 0)
for f in range(1381, 1471):
    ph = ((f-1381) % 10)/10
    arm = lerp(130, 60, ease(ph*2)) if ph < 0.5 else lerp(60, 130, ease((ph-0.5)*2))
    Pz(JJ, f, JJB, yaw_to(JJB, (0.0, -3.25), 0) if f < 1441 else yaw_to(JJB, (1.6, -5.0), 0), rarm=(arm, 8), larm=(20, 15), relb=25, lelb=30, lean=18, head=(20, 0, 0))
face(JJ, "determined", 1381); look(JJ, 1381, 0.5, 0); blinks(JJ, 1381, 1470, seed=21)
hold(MK, 1381, 1470, (1.0, -0.6, 0), yaw_to((1.0, -0.6), (0.3, -3.4), 0), rarm=(25, 20), larm=(25, 20), relb=80, lelb=80, head=(10, 0, 0))
face(MK, "happy", 1381); look(MK, 1381, 0.4, 0); blinks(MK, 1381, 1470, seed=22)
for f in BOAT_T: sparkle(f, (0, -3.25, WL+0.3), n=6, mat=gold_m)
splash(1389, (0, -3.25), 0.5)
shot("6d1_build_high", 1381, 1410, PK([(1381, (-3.6, -8.2, 5.0), (0, -2.3, 0.2)), (1410, (-3.0, -8.4, 4.7), (0, -2.3, 0.2))]), lens=30)
shot("6d2_build_side", 1411, 1440, PK([(1411, (4.6, -6.0, 1.5), (0, -2.3, 0.4)), (1440, (4.3, -6.3, 1.5), (0, -2.3, 0.4))]), lens=30)
shot("6d3_build_jj", 1441, 1470, PK([(1441, (1.6, -5.0, 1.0), (0, -1.6, 0.9)), (1470, (1.5, -4.6, 1.1), (0, -1.5, 1.0))]), lens=30)
# 6e (1471-1530): both cheer, boat done, low angle, level-up
for f in range(1471, 1585):
    hopj = max(0, math.sin(math.pi*((f-1474) % 14)/14))*0.3 if 1474 <= f < 1530 else 0
    hopm = max(0, math.sin(math.pi*((f-1478) % 14)/14))*0.3 if 1478 <= f < 1530 else 0
    if f < 1531:
        Pz(JJ, f, (J1[0], -0.9, hopj), yaw_to((J1[0], -0.9), (0.4, -5.0), 10), **CHEER, rknee=30 if hopj > 0.05 else 0, lknee=30 if hopj > 0.05 else 0)
        Pz(MK, f, (M1[0], -0.9, hopm), yaw_to((M1[0], -0.9), (0.4, -5.0), -10), **CHEER, rknee=30 if hopm > 0.05 else 0, lknee=30 if hopm > 0.05 else 0)
    else:   # look at each other and laugh, then back to camera
        lj = 25*ease((f-1533)/6) - 25*ease((f-1566)/6); nod = 8*math.sin((f-1531)*0.9) if 1540 <= f <= 1566 else 0
        Pz(JJ, f, (J1[0], -0.9, 0), yaw_to((J1[0], -0.9), (0.4, -5.0), 10), rarm=(5, 3), larm=(5, 3), relb=20, lelb=20, head=(nod - 4, lj, 0), lean=-4)
        Pz(MK, f, (M1[0], -0.9, 0), yaw_to((M1[0], -0.9), (0.4, -5.0), -10), rarm=(5, 3), larm=(5, 3), relb=20, lelb=20, head=(nod*0.8 - 4, -lj, 0), lean=-4)
face(JJ, "joy", 1471); face(MK, "joy", 1471); face(JJ, "happy", 1531); face(MK, "joy", 1531); look(JJ, 1471, 0, 0); look(MK, 1471, 0, 0)
look(JJ, 1531, 0, -0.8); look(MK, 1531, 0, 0.8); look(JJ, 1563, 0, 0); look(MK, 1563, 0, 0)
blinks(JJ, 1471, 1584, seed=23); blinks(MK, 1471, 1584, seed=24)
# v2: both level-up bursts (1472 at the boat, 1474 at Mikey's head) removed - the boat burst sat right in front of this low camera as a glowing blob
shot("6e_cheer_low", 1471, 1530, orbit((0, -1.6, 0), 4.6, 0.25, -110, -70, 1471, 1530, (0, -1.4, 1.2)), lens=24)
# 6f (1531-1584): CU two-shot happy
shot("6f_happy_cu", 1531, 1584, PK([(1531, (0, -3.6, 1.7), (0, -0.9, 1.55)), (1584, (0, -3.3, 1.7), (0, -0.9, 1.6))]), lens=34, fstop=9)

# ---- S7 v3 66-82s 1585-1950: morning sea mist. Mikey rows with real oars, JJ is the lookout at the bow ----------
# The boat only moves when a blade is in the water: its speed is integrated from the oar blades' backward sweep.
# Mikey lets go (oars shipped) while both cheer -> the boat drifts and slows; he grabs them again and rows hard.
P1, P2 = 24, 14                     # stroke periods (frames): steady / hard
F_REL1 = 1841                       # Mikey lets go of the oars (both cheer, boat drifts)
F_GRAB2 = 1879; F_ROW2 = 1884       # grabs them again, rows hard
F_REL2 = 1961; F_BUMP = 1966        # ships the oars, glides, bumps the island
JBOW = (-0.3, -0.56); MROW = (0.0, 0.30)
CAMI = (2.2, I2Y - 1.0, 1.25)
JL = (-0.4, I2Y + 0.45, 0); ML = (0.38, I2Y + 1.25, 0)   # spread across the landing/reveal view so neither hides the other
BY = I2Y + 2.85
CAMK = (2.05, I2Y - 0.85, 1.72)   # same side they face after landing: empty sea behind them

def row_state(f):
    """-> (phase u or None, grip 0..1, mode)"""
    if f < F_REL1: return ((f - 1585)/P1) % 1.0, 1.0, "row1"
    if f < F_REL1 + 4: return None, 1 - (f - F_REL1 + 1)/4, "release1"
    if f < F_GRAB2: return None, 0.0, "cheer"
    if f < F_ROW2: return None, (f - F_GRAB2 + 1)/5, "grab"
    if f < F_REL2: return ((f - F_ROW2)/P2) % 1.0, 1.0, "row2"
    if f < F_REL2 + 4: return None, 1 - (f - F_REL2 + 1)/4, "release2"
    return None, 0.0, "off"

# rowing cycle (forward-facing, Minecraft style): catch = hands back at chest & high (blade forward, dipped)
# -> drive = push the handles forward staying high (blade sweeps back through the water) -> lift = hands drop (blade out)
# -> recovery = hands back low (blade travels forward in the air) -> dip = hands rise (blade enters)
ROWK = [(0.00, 24, 112, -6), (0.25, 58, 45, 4), (0.45, 92, 8, 12), (0.55, 62, 18, 10), (0.75, 15, 80, 0), (0.92, 20, 104, -5), (1.00, 24, 112, -6)]
def _rowk(u):
    u %= 1.0
    for (ua, *a), (ub, *b) in zip(ROWK, ROWK[1:]):
        if ua <= u <= ub:
            t = (u - ua)/(ub - ua); return [lerp(x, y, t) for x, y in zip(a, b)]
    return ROWK[0][1:]
def row_pose(u, hard=False):
    vals = [0.0, 0.0, 0.0]
    for du in (-0.04, -0.02, 0.0, 0.02, 0.04):   # light smoothing of the piecewise-linear cycle
        vals = [v + w/5 for v, w in zip(vals, _rowk(u + du))]
    th, el, ln = vals
    if hard: ln *= 1.5
    return dict(rarm=(th, 8), larm=(th, 8), relb=el, lelb=el, lean=ln, head=(-3 - 0.6*ln, 0, 0))
def blend_pose(a, b, t):
    out = {}
    for k in a:
        if k in b and isinstance(a[k], tuple): out[k] = tuple(lerp(x, y, t) for x, y in zip(a[k], b[k]))
        elif k in b and isinstance(a[k], (int, float)): out[k] = lerp(a[k], b[k], t)
        else: out[k] = a[k]
    return out
CHEER_B = dict(rarm=(155, -40), larm=(155, -40), relb=8, lelb=8, lean=0, head=(-10, 0, 0))
REST_B = dict(rarm=(30, 10), larm=(30, 10), relb=60, lelb=60, lean=0, head=(-6, 0, 0))
def mikey_arms(f):
    u, g, mode = row_state(f)
    if mode == "row1": return row_pose(u)
    if mode == "row2": return row_pose(u, hard=True)
    if mode == "release1": return blend_pose(row_pose(((F_REL1 - 1585)/P1) % 1.0), CHEER_B, ease((f - F_REL1 + 1)/5))
    if mode == "cheer": return dict(CHEER_B)
    if mode == "grab": return blend_pose(CHEER_B, row_pose(0.0, hard=True), ease((f - F_GRAB2 + 1)/5))
    if mode == "release2": return blend_pose(row_pose(((F_REL2 - F_ROW2)/P2) % 1.0, hard=True), REST_B, ease((f - F_REL2 + 1)/5))
    return dict(REST_B)

def boat_z(f): return BOAT_Z0 + 0.03*math.sin(f*0.12)
def boat_rot(f): return (R(1.2*math.sin(f*0.09)), R(1.5*math.sin(f*0.07)), 0)
BYF = {}
def boat_y(f):
    if f <= 1584: return -3.25
    return BYF.get(f, -3.25 - 0.05*(f - 1585))      # provisional until the oar pass fills BYF

def seat_root(seat, f, dz=0.0): return (seat[0], boat_y(f) + seat[1], boat_z(f) - 0.07 + SIT_Z + dz)
def jj_boat_pose(f):
    """JJ (non-rower) at the bow"""
    if f < 1791:   # lookout: leans forward peering ahead, small head turns
        return dict(rarm=(28, 12), larm=(28, 12), relb=55, lelb=55, lean=8, head=(-6, 12*math.sin((f - 1585)*0.035), 0))
    if f <= 1840:  # spots the tree top -> points ahead
        t = ease((f - 1800)/6)
        return dict(rarm=(lerp(28, 95, t), lerp(12, 5, t)), relb=lerp(55, 5, t), larm=(28, 12), lelb=55, lean=8, head=(-8, 0, 0))
    JCH = dict(rarm=(155, -40), relb=8, larm=(65, 35), lelb=75, lean=0, head=(-10, 0, 0))   # his arm on Mikey's side stays low so it never crosses Mikey's face
    if f < F_GRAB2: return dict(JCH)                     # both cheer
    if f < F_REL2:  # pumps his fists: go go go! (the non-rower may cheer while Mikey rows)
        up = (f // 7) % 2 == 0   # both arms stay high and outward (never across his face); elbows pump alternately
        return dict(rarm=(155, -40), relb=8 if up else 55, larm=(45 if up else 30, 30), lelb=20 if up else 45, lean=4, head=(-8, 0, 0))
    return dict(JCH)

def key_boat_section():
    for f in range(1585, 2161):
        key(BOAT, f, loc=(0, boat_y(f), boat_z(f)), rot=boat_rot(f))
    for f in range(1585, 1968):
        bounce = 0.05*max(0, math.sin(math.pi*((f - 1845) % 12)/12)) if F_REL1 + 4 <= f < F_GRAB2 else 0
        jolt = 14*max(0, 1 - abs(f - F_BUMP - 1)/3) if F_BUMP - 1 <= f <= F_BUMP + 3 else 0
        kj = dict(BOATP); kj.update(rleg=118, lleg=118, rknee=88, lknee=88); kj.update(jj_boat_pose(f));   # JJ sits more tucked so his shoes stay inside the bow kj["lean"] = kj.get("lean", 0) + jolt
        jb = 0.05*max(0, math.sin(math.pi*((f - 1841) % 12)/12)) if (F_REL1 <= f < F_GRAB2 or f >= F_REL2) else 0
        Pz(JJ, f, seat_root(JBOW, f, jb), 0, **kj)
    for f in range(1585, 1978):
        km = dict(BOATP); km.update(mikey_arms(f)); km["lean"] = km.get("lean", 0) + (14*max(0, 1 - abs(f - F_BUMP - 1)/3) if F_BUMP - 1 <= f <= F_BUMP + 3 else 0)
        bounce = 0.05*max(0, math.sin(math.pi*((f - 1845) % 12)/12)) if F_REL1 + 4 <= f < F_GRAB2 else 0
        Pz(MK, f, seat_root(MROW, f, bounce), 0, **km)

# pass 1: provisional boat path, evaluate Mikey's hands relative to the boat
key_boat_section()
HANDS = {}
if not MOCK:
    for f in range(1585, F_REL2 + 6):
        sc.frame_set(f)
        bt = Vector((0, boat_y(f), boat_z(f)))
        hs = []
        for bn in ("R_Arm_Item", "L_Arm_Item"):
            pb = MK.P[bn]; M = MK.arm.matrix_world
            hd = M @ pb.head; tl = M @ pb.tail
            grip = hd + (hd - tl).normalized()*0.09       # centre of the blocky hand, a little up from the arm's end
            hs.append(grip - bt)
        hs.sort(key=lambda v: v.x)                        # [-x side, +x side]
        HANDS[f] = hs
else:
    for f in range(1585, F_REL2 + 6):
        pr = mikey_arms(f); th = R(pr["rarm"][0]); el = R(pr["relb"])
        fwd = 0.25*math.sin(th) + 0.36*math.sin(th + el); up = -0.25*math.cos(th) - 0.36*math.cos(th + el)
        z = boat_z(f) - 0.07 + SIT_Z + 1.45 - boat_z(f) + up
        HANDS[f] = [Vector((-0.45, MROW[1] - fwd, z)), Vector((0.45, MROW[1] - fwd, z))]

# calibrate the oarlock height + outboard length so blades sit ~0.22 under water mid-drive and ~0.3 above mid-recovery
WLb = lambda f: WL - boat_z(f)        # water level in boat-translation coordinates
drive_f = [f for f in HANDS if row_state(f)[0] is not None and 0.08 <= row_state(f)[0] <= 0.42]
rec_f = [f for f in HANDS if row_state(f)[0] is not None and 0.62 <= row_state(f)[0] <= 0.85]
PY = sum(sum(h.y for h in HANDS[f])/2 for f in drive_f + rec_f)/max(1, len(drive_f + rec_f))
PX = 0.70
def blade_of(h, sgn, pz, lout):
    P = Vector((sgn*PX, PY, pz)); d = (P - h)
    if d.length < 1e-4: d = Vector((sgn, 0, 0))
    return P + d.normalized()*lout, d.normalized(), (P - h).length
best = None
for pz in [0.42 + 0.02*i for i in range(20)]:
    for lout in [0.9 + 0.05*i for i in range(21)]:
        dz = sum(blade_of(HANDS[f][1], 1, pz, lout)[0].z - WLb(f) for f in drive_f)/max(1, len(drive_f))
        rz = sum(blade_of(HANDS[f][1], 1, pz, lout)[0].z - WLb(f) for f in rec_f)/max(1, len(rec_f))
        err = (dz + 0.22)**2 + (rz - 0.30)**2 + 0.02*(lout - 1.2)**2
        if best is None or err < best[0]: best = (err, pz, lout, dz, rz)
_, PZ, LOUT, _dz, _rz = best
print(f"OAR_CAL PY={PY:.3f} PZ={PZ:.3f} LOUT={LOUT:.2f} drive_blade_dz={_dz:+.3f} rec_blade_dz={_rz:+.3f}", flush=True)
SHIP_D = {s: Vector((s*0.2, 0.45, 0.02)).normalized() for s in (-1, 1)}   # shipped: laid along the gunwale, blade trailing aft
SHIP_IN = 0.5

# boat speed from the blades: while a blade is under water and sweeps aft, the boat surges forward; otherwise it glides and slows
BLADE_L = {}
for f in range(1585, F_REL2 + 6):
    u, g, mode = row_state(f)
    if g > 0.99: BLADE_L[f] = blade_of(HANDS[f][1], 1, PZ, LOUT)[0]
v = 0.0; S = {1584: 0.0}; VEL = {}
for f in range(1585, 2161):
    u, g, mode = row_state(f)
    if f < F_BUMP and f in BLADE_L and (f - 1) in BLADE_L and BLADE_L[f].z < WLb(f) - 0.04:
        vrel = BLADE_L[f].y - BLADE_L[f - 1].y
        tgt = 0.9*vrel if vrel > 0 else 0.0
        v = v + (tgt - v)*0.5 if tgt > v else v*0.985
    else:
        v *= 0.985
    if f >= F_BUMP: v = 0.0
    S[f] = S[f - 1] + v; VEL[f] = v
for f in range(1585, 2161):
    if f <= 1920: BYF[f] = -3.25 - S[f]
    elif f <= 1950: BYF[f] = I2Y + 24.0 - (S[f] - S[1921])
    elif f < F_BUMP: BYF[f] = BY + (S[F_BUMP] - S[f])
    else: BYF[f] = BY + 0.07*math.sin(math.pi*min(1, (f - F_BUMP)/8))*(1 if f - F_BUMP < 8 else 0)
print("BOAT_PATH", {f: round(BYF[f], 2) for f in (1585, 1680, 1730, 1790, 1840, 1880, 1920, 1921, 1950, 1951, 1966)}, "speed",
      {f: round(VEL[f], 3) for f in (1600, 1700, 1800, 1860, 1878, 1900, 1940, 1960)}, flush=True)

# pass 2: final boat path
key_boat_section()

# oars: pivot (oarlock) on each gunwale, shaft from Mikey's hand through the oarlock, fixed outboard length
stick_m = flat_mat("ostick", srgb("8a6a3e")); lock_m = flat_mat("olock", srgb("4a3520"))
OARS = {}
for sgn in (-1, 1):
    pv = empty(f"oar_pv{sgn}")
    box(f"oar_out{sgn}", (LOUT/2, 0, 0), (LOUT, 0.07, 0.07), stick_m, pv)
    tbox(f"oar_blade{sgn}", (LOUT - 0.21, 0, 0), (0.44, 0.06, 0.30), "oak_planks.png", pv)
    bpy.ops.mesh.primitive_cube_add(size=1); inb = bpy.context.object; inb.name = f"oar_in{sgn}"
    inb.scale = (1, 0.075, 0.075); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    inb.data.transform(Matrix.Translation((-0.5, 0, 0))); inb.data.materials.append(stick_m)
    inb.parent = pv; inb.matrix_parent_inverse = Matrix.Identity(4); inb.location = (0, 0, 0)
    lk = box(f"oarlock{sgn}", (sgn*PX, PY, PZ - 0.1), (0.09, 0.09, 0.2), lock_m, BOAT)
    for o in [pv, inb, lk] + list(pv.children): show(o, 1585)
    OARS[sgn] = (pv, inb)
for o in [pv for pv in PADDLES] + [c for pv in PADDLES for c in pv.children]:   # the build-montage paddles retire at the cut
    key(o, 1585, hide=True)
def frame_mat(X):
    X = X.normalized(); Z = Vector((0, 0, 1)); Z = (Z - X*Z.dot(X)).normalized(); Y = Z.cross(X)
    return Matrix((X, Y, Z)).transposed()
OARLOG = {}; EVENTS = {"catch": [], "exit": []}
prev_e = {-1: None, 1: None}; prev_z = {}
for f in range(1585, 2161):
    u, g, mode = row_state(f)
    bt = Vector((0, boat_y(f), boat_z(f)))
    ent = {}
    for sgn in (-1, 1):
        pv, inb = OARS[sgn]
        P = Vector((sgn*PX, PY, PZ))
        hs = HANDS.get(min(max(f, 1585), F_REL2 + 5))
        h = hs[0 if sgn < 0 else 1] if hs else P - SHIP_D[sgn]*SHIP_IN
        _, dg, lin = blade_of(h, sgn, PZ, LOUT)
        dsh = SHIP_D[sgn]
        if g >= 1.0: d, li = dg, lin
        elif g <= 0.0 or not hs: d, li = dsh, SHIP_IN
        else:
            t = ease(g); d = (dsh*(1 - t) + dg*t).normalized(); li = lerp(SHIP_IN, lin, t)
        rot = frame_mat(d).to_euler("XYZ", prev_e[sgn]) if prev_e[sgn] else frame_mat(d).to_euler("XYZ"); prev_e[sgn] = rot
        key(pv, f, loc=tuple(bt + P), rot=rot)
        key(inb, f, scale=(li + 0.08, 1, 1))
        bw = bt + P + d*(LOUT - 0.21)
        sub = bw.z < WL - 0.02
        if sgn in prev_z and g >= 1.0 and f < F_BUMP:
            if sub and not prev_z[sgn]: EVENTS["catch"].append((f, sgn, round(bw.x, 3), round(bw.y, 3)))
            if not sub and prev_z[sgn]: EVENTS["exit"].append((f, sgn, round(bw.x, 3), round(bw.y, 3)))
        prev_z[sgn] = sub
        ent[sgn] = dict(blade=[round(c, 3) for c in bw], grip=round(g, 2), hand_gap=round(((bt + P) - d*li - (bt + h)).length, 3) if g >= 1.0 else None)
    ent["vel"] = round(VEL.get(f, 0), 4); ent["mode"] = mode
    OARLOG[f] = ent
print("OAR_EVENTS catches", len(EVENTS["catch"]), "exits", len(EVENTS["exit"]), [e[0] for e in EVENTS["catch"]], flush=True)
# a splash + ripple ring where each blade bites, drips where it leaves
ring_m = flat_mat("ripple", srgb("e8f6ff"), emit=0.15, alpha=0.3)
try: ring_m.surface_render_method = "BLENDED"
except Exception: pass
def ripple(f0, x, y, life=16, r1=0.5):
    me = bpy.data.meshes.new("ripple"); bm = bmesh.new(); n = 20
    outer = [bm.verts.new((math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n), 0)) for i in range(n)]
    inner = [bm.verts.new((0.86*math.cos(2*math.pi*i/n), 0.82*math.sin(2*math.pi*i/n), 0)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n; bm.faces.new([inner[i], inner[j], outer[j], outer[i]])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("ripple", me); sc.collection.objects.link(o); me.materials.append(ring_m); o.visible_shadow = False
    for k in range(0, life + 1, 2):
        s_ = lerp(0.12, r1, 1 - (1 - k/life)**2)
        key(o, f0 + k, loc=(x, y, WL + 0.012), scale=(s_, s_, 1))
    show(o, f0, f0 + life)
for (f, sgn, x, y) in EVENTS["catch"]:
    particles(f, (x, y, WL + 0.04), n=6, up=(1.2, 2.3), spread=0.55, size=0.07, life=14, seed=f*7 + sgn)
    ripple(f, x, y)
for (f, sgn, x, y) in EVENTS["exit"]:
    particles(f, (x, y, WL + 0.1), n=3, up=(0.6, 1.2), spread=0.25, size=0.05, life=10, seed=f*11 + sgn)

# faces / eyes in the boat
face(JJ, "joy_row", 1585); face(MK, "joy_row", 1585); look(JJ, 1585, 0, 0); look(MK, 1585, 0, 0)
blinks(JJ, 1585, 1790, seed=31); blinks(MK, 1585, 1960, seed=32)
face(JJ, "shock", 1800); face(JJ, "joy", 1816); look(JJ, 1791, 0, 0.5); look(JJ, 1800, 0, 0)
face(MK, "joy", 1841); face(JJ, "joy", 1841)
face(MK, "effort", 1884); face(MK, "joy", 1962)

# shots
def boat_orbit(f):
    t = (f - 1585)/95; a = R(lerp(-60, 60, t)); by = boat_y(f)
    return ((9.5*math.sin(a), by - 9.5*math.cos(a) + 1.5, 4.2), (0, by + 0.3, -0.2))
shot("7a_heli", 1585, 1680, boat_orbit, lens=30)
shot("7b_rowing_cu", 1681, 1730, lambda f: ((2.1, boat_y(f) - 2.3, 1.0), (0.3, boat_y(f) + 0.15, -0.4)), lens=28, fstop=9)
shot("7c_mist_pov", 1731, 1790, lambda f: ((0.0, boat_y(f) - 1.9, -0.55), (0.0, I2Y, 3.0)), lens=65)
shot("7d_jj_sees", 1791, 1840, lambda f: ((1.7, boat_y(f) - 2.4, 0.75), (-0.1, boat_y(f) - 0.3, -0.15)), lens=30, fstop=8, shake=[(1800, 1806, 0.02)])
def low_orbit(f):
    t = (f - 1841)/39; a = R(lerp(38, 52, t)); by = boat_y(f)
    return ((4.0*math.sin(a), by - 4.0*math.cos(a), WL + 2.4), (0, by + 0.1, -0.3))
shot("7e_cheer_drift", 1841, 1880, low_orbit, lens=26)
shot("7f_row_hard", 1881, 1920, lambda f: ((2.2, boat_y(f) - 2.4, 0.85), (0.15, boat_y(f) - 0.05, -0.35)), lens=28, fstop=9)
shot("8a_mist_close", 1921, 1950, lambda f: ((0.3, boat_y(f) - 1.0, 0.5), (0.0, I2Y, 3.6)), lens=30)

# ---- S8 v3 82-90s 1951-2160: land in the mist ... mist clears: it's ANOTHER tiny island ---------------------------------
# hops onto the island
Pz(JJ, 1968, (JBOW[0], BY + JBOW[1], boat_z(1968) - 0.07 + SIT_Z + 0.2), 0, rknee=60, lknee=60, rarm=(-30, 10), larm=(-30, 10), lean=20, squash=0.9)
yJ = yaw_to(JL, CAMI, 8); yM = yaw_to(ML, CAMI, -8)
jump(JJ, 1970, 1981, (JBOW[0], BY + JBOW[1], BOAT_Z0 - 0.07 + SIT_Z + 0.2), JL, 0.9, 0, yJ)
Pz(MK, 1978, (MROW[0], BY + MROW[1], boat_z(1978) - 0.07 + SIT_Z + 0.2), 0, rknee=60, lknee=60, rarm=(-30, 10), larm=(-30, 10), lean=20, squash=0.9)
jump(MK, 1980, 1992, (MROW[0], BY + MROW[1], BOAT_Z0 - 0.07 + SIT_Z + 0.2), ML, 0.95, 0, yM)
SU = dict(rarm=(150, -12), larm=(150, -12), relb=35, lelb=35)
for c, p, fl, y in ((JJ, JL, 1982, yJ), (MK, ML, 1993, yM)):
    Pz(c, fl, p, y, **CHEER, rknee=35, lknee=35, squash=0.88); Pz(c, fl + 3, p, y, **CHEER)
    for f in range(fl + 4, 2041):
        hop = max(0, math.sin(math.pi*((f - fl) % 12)/12))*0.28 if f < 2032 else 0
        Pz(c, f, (p[0], p[1], hop), y, **CHEER, rknee=30 if hop > 0.05 else 0, lknee=30 if hop > 0.05 else 0)
    LA = dict(rarm=(40, 20), larm=(40, 20), relb=40, lelb=40)
    Pz(c, 2046, p, y, **LA, head=(0, 50, 0)); Pz(c, 2058, p, y, **LA, head=(0, -50, 0)); Pz(c, 2066, p, y, **LA, head=(0, 0, 0))
    yk = yaw_to(p, CAMK, 8 if c is JJ else -8)
    Pz(c, 2072, p, y, **LA); Pz(c, 2090, p, yk, **LA)
    Pz(c, 2091, p, yk, **SU, squash=0.92); Pz(c, 2094, p, yk, **SU, squash=1.04); Pz(c, 2098, p, yk, **SU)
    Pz(c, 2160, p, yk, **SU)
face(JJ, "joy", 1966); look(JJ, 1966, 0, 0); look(MK, 1966, 0, 0)
for c in (JJ, MK):
    face(c, "neutral", 2042); look(c, 2041, 0, -0.8); look(c, 2053, 0, 0.8); look(c, 2064, 0, 0)
    face(c, "shock", 2091); look(c, 2091, 0, 0)
blink(JJ, 2010); blink(MK, 2018); blink(JJ, 2125); blink(MK, 2137)
splash(F_BUMP, (0.0, BY - 1.35), 0.5, seed=41)
splash(1970, (-0.3, I2Y + 2.0), 0.35, seed=42); splash(1980, (0.2, I2Y + 2.4), 0.35, seed=43)
shot("8b_landing", 1951, 2010, PK([(1951, (2.3, I2Y - 1.1, 1.1), (0.0, I2Y + 2.8, 0.35)), (1982, (2.35, I2Y - 1.15, 1.45), (0.0, I2Y + 1.2, 1.15)),
                                    (2010, (2.35, I2Y - 1.15, 1.5), (0.0, I2Y + 0.85, 1.25))]), lens=21)
def reveal(f):
    t = (f - 2011)/79; e = 1 - (1 - t)**2.2
    a = R(lerp(-20, 40, e)); r_ = lerp(4.0, 22, e)
    return ((r_*math.cos(a), I2Y + r_*math.sin(a), lerp(1.5, 15, e)), (0.0, lerp(I2Y + 0.85, I2Y - 0.1, e), lerp(1.2, 0.2, e)))
shot("8c_reveal", 2011, 2090, reveal, lens=30)
shot("8d_punch", 2091, 2160, PK([(2091, CAMK, (0.0, I2Y + 0.85, 1.62)), (2160, (1.97, I2Y - 0.78, 1.72), (0.0, I2Y + 0.85, 1.62))]), lens=[(2091, 26), (2095, 40), (2160, 41)],
     fstop=9, shake=[(2091, 2102, 0.04)])
# clouds would show through the mist: hidden from the first misty shot until the punch
for o in CLOUDS: key(o, 1, hide=False); key(o, 1681, hide=True); key(o, 2091, hide=False)
# fog on the island blocks (both islands, logs): low-lying mist, tree tops poke out
for kname in ("grass_block_top_t.png", "grass_block_side.png", "dirt.png", "oak_log_top.png", "oak_log.png", "oak_leaves_t.png"):
    if kname in mats: add_fog(mats[kname])
apply_tod()

# keep the two characters out of sight / still where no shot set them (fill gaps with holds handled by bezier)
# constant interpolation for face poses / visibility; snappy face pops
def actions_of(idb):
    ad = getattr(idb, "animation_data", None)
    return [ad.action] if ad and ad.action else []
def fcurves(act):
    try: return list(act.fcurves)
    except Exception:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out
FACEBONES = ("_Eye\"", "Eyelid", "Lip", "Pupils_Position\"].scale")
for idb in list(bpy.data.objects):
    for act in actions_of(idb):
        for fc in fcurves(act):
            p = fc.data_path
            if p.startswith("hide") or any(k in p for k in FACEBONES) or ("brow" in idb.name or "tear" in idb.name):
                if "Eye_Open" in p: continue
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"
            if idb.name.startswith(("p", "ring")) and p == "location" and False: pass

# ---------------- cameras (per shot, every frame keyed) ----------------
CAMS = {}
for s in SHOTS:
    cd = bpy.data.cameras.new(s["name"]); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 1500
    co = bpy.data.objects.new(s["name"], cd); sc.collection.objects.link(co)
    te = bpy.data.objects.new(s["name"]+"_t", None); sc.collection.objects.link(te)
    tr = co.constraints.new("TRACK_TO"); tr.target = te; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    rr = random.Random(s["f0"])
    for f in range(s["f0"], s["f1"]+1):
        p = s["path"]
        loc, tgt = kf(p, f) if isinstance(p, list) else p(f)
        amp = 0.0
        for a, b, am in s["shake"]:
            if a <= f <= b: amp = am*(1 - (f-a)/max(1, b-a+1))
        jit = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))*amp
        co.location = Vector(loc) + jit; co.keyframe_insert("location", frame=f)
        te.location = Vector(tgt) + jit*0.5; te.keyframe_insert("location", frame=f)
    if isinstance(s["lens"], list):
        for f, l in s["lens"]: cd.lens = l; cd.keyframe_insert("lens", frame=f)
    else: cd.lens = s["lens"]
    if s["fstop"]:
        cd.dof.use_dof = True; cd.dof.focus_object = te; cd.dof.aperture_fstop = s["fstop"]
    mk = sc.timeline_markers.new(s["name"], frame=s["f0"]); mk.camera = co
    CAMS[s["name"]] = co
sc.camera = CAMS[SHOTS[0]["name"]]

# ---------------- render settings ----------------
r = sc.render
r.resolution_x = 1920; r.resolution_y = 1080; r.resolution_percentage = RES
try: r.image_settings.media_type = "IMAGE"
except Exception: pass
r.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
try: sc.view_settings.look = "Medium High Contrast"
except Exception: print("look not set")
if ENGINE == "EEVEE":
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: r.engine = eng; break
        except Exception: pass
    e = sc.eevee; e.taa_render_samples = SAMPLES
    for a, v in (("use_shadows", True), ("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 6)):
        try: setattr(e, a, v)
        except Exception: pass
else:
    r.engine = "CYCLES"; cy = sc.cycles
    cy.samples = SAMPLES; cy.use_denoising = not MOCK
r.filepath = os.path.join(OUT, "f_")
os.makedirs(OUT, exist_ok=True)

# ---------------- tracking / QA export ----------------
def head_info(c, camo):
    from bpy_extras.object_utils import world_to_camera_view
    if MOCK:
        hc = c.root.matrix_world @ Vector((0, 0, 1.71)); fwd = (c.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); up = Vector((0, 0, 1))
    else:
        M = c.arm.matrix_world @ c.P["head"].matrix
        R3 = M.to_3x3().normalized()
        up = R3.col[1].normalized(); ax, sg = c.fwd_axis; fwd = (R3.col[ax]*sg).normalized()
        hc = M.translation + up*0.244
    top = hc + up*0.30
    cam_loc = camo.matrix_world.translation
    facing = fwd.dot((cam_loc - hc).normalized())
    pc = world_to_camera_view(sc, camo, hc); pt = world_to_camera_view(sc, camo, top)
    # screen-space head half size (approx: project the 4 side points)
    xs = []; ys = []
    for d in (Vector((0.25, 0, 0)), Vector((-0.25, 0, 0)), Vector((0, 0.25, 0)), Vector((0, -0.25, 0)), Vector((0, 0, 0.25)), Vector((0, 0, -0.25))):
        q = world_to_camera_view(sc, camo, hc + d); xs.append(q.x); ys.append(q.y)
    pts = {}
    if not MOCK:
        for bn in ("R_Leg_Bottom", "L_Leg_Bottom", "R_Arm_Bottom", "L_Arm_Bottom"):
            pts[bn] = list(c.arm.matrix_world @ c.P[bn].tail)
    return dict(c=[round(pc.x, 4), round(pc.y, 4), round(pc.z, 3)], top=[round(pt.x, 4), round(pt.y, 4)],
                box=[round(min(xs), 4), round(min(ys), 4), round(max(xs), 4), round(max(ys), 4)], facing=round(facing, 3),
                hc=[round(v, 3) for v in hc], root=[round(v, 3) for v in c.root.matrix_world.translation], ends={k: [round(v, 3) for v in p] for k, p in pts.items()})
trk = arg("--track")
if trk:
    data = {"shots": [dict(name=s["name"], f0=s["f0"], f1=s["f1"]) for s in SHOTS], "frames": {}}
    step = int(arg("--track-step", default="1"))
    t0 = time.time()
    for f in range(1, END+1, step):
        sc.frame_set(f)
        camo = sc.camera
        ent = {"cam": camo.name}
        for c in (JJ, MK): ent[c.name] = head_info(c, camo)
        if not MOCK:
            ent["axe"] = [round(v, 3) for v in AXE.matrix_world.translation]; ent["plank"] = [round(v, 3) for v in PLANK_H.matrix_world.translation]
            ent["JJ_hand"] = [round(v, 3) for v in (JJ.arm.matrix_world @ JJ.P["R_Arm_Item"].head)]
        if f in OARLOG: ent["oars"] = OARLOG[f]
        data["frames"][f] = ent
    data["oar_events"] = EVENTS; data["oar_cal"] = dict(PY=PY, PZ=PZ, LOUT=LOUT)
    json.dump(data, open(trk, "w"))
    print(f"TRACK_DONE {time.time()-t0:.1f}s")

# ---------------- v3 thumbnail (Cycles, 2560x1440): --thumb sign|clean ----------------
THUMB = arg("--thumb")
if THUMB and THUMB.startswith("v4"):
    exec(open(os.path.join(D, "thumb_v4.py")).read())
if THUMB:
    F = END
    sc.timeline_markers.clear()
    hide_names = ("boat", "oar", "paddle", "ripple", "torch")
    for o in list(bpy.data.objects):
        if o.name.startswith(hide_names) or o.name == "p": key(o, F, hide=True); key(o, F - 1, hide=True)
    for o in CLOUDS: key(o, F, hide=True)   # the thin slab clouds read as glitches in a still
    # JJ screen-left (+x), Mikey screen-right (-x); facing the camera (+y) their inner hands are JJ's LEFT and Mikey's RIGHT
    TJ = (0.85, I2Y + 1.0, 0); TM = (-0.85, I2Y + 1.0, 0)
    TCAM = Vector((0.0, I2Y + 6.3, float(arg("--tcz", default="1.0")))); TTGT = Vector((0.0, I2Y + 0.2, float(arg("--ttz", default="1.45"))))
    for o in I2_TREE:   # tree moved to the back corner behind Mikey (green on brown reads; JJ's brown hair would vanish on the trunk) so the trunk never splits them
        key(o, F, loc=(o.location.x - 1.0, o.location.y, o.location.z))
    SHK = dict(lean=-10, head=(-12, 0, 0))
    if THUMB == "sign":
        WHOA = dict(rarm=(55, 80), relb=45)
        Pz(JJ, F, TJ, 180, larm=(66, 0), lelb=18, **WHOA, **SHK)
        Pz(MK, F, TM, 180, rarm=(66, 0), relb=18, larm=(55, 80), lelb=45, **SHK)
    else:   # hands flung out wide (never in front of the faces)
        for c, p in ((JJ, TJ), (MK, TM)): Pz(c, F, p, 180, rarm=(55, 80), larm=(55, 80), relb=45, lelb=45, **SHK)
    for c in (JJ, MK):
        face(c, "tshock", F); look(c, F, 0, 0); eyes(c, F, False)
    for d_ in JJ.drops["R"] + JJ.drops["L"] + MK.drops["R"] + MK.drops["L"]: key(d_, F, hide=True)
    sc.frame_set(F)
    if THUMB == "sign":
        hj = JJ.arm.matrix_world @ JJ.P["L_Arm_Item"].head; hm = MK.arm.matrix_world @ MK.P["R_Arm_Item"].head
        print("THUMB_HANDS", [round(v, 3) for v in hj], [round(v, 3) for v in hm], flush=True)
        BW = abs(hj.x - hm.x) + 0.10; BH = BW/2
        bx = (hj.x + hm.x)/2; by_ = (hj.y + hm.y)/2 + 0.02; bz = (hj.z + hm.z)/2 - 0.04
        if bz + BH/2 > 1.36: bz = 1.36 - BH/2       # top of the sign stays under their chins
        post = tbox("sign_post", (bx, by_ - 0.03, bz - BH/2 - 0.3), (0.12, 0.12, 0.7), "oak_log.png")
        board = tbox("sign_board", (bx, by_, bz), (BW, 0.08, BH), "oak_planks.png")
        sm, stx = tex_mat("sign_face", os.path.join(A, "sign_trapped.png"))
        bpy.ops.mesh.primitive_plane_add(size=1, rotation=(R(90), 0, R(180)))
        fp = bpy.context.object; fp.name = "sign_face"; fp.scale = (BW*0.985, BH*0.97, 1)
        fp.location = (bx, by_ + 0.04 + 0.002, bz); fp.data.materials.append(sm)
        print("THUMB_SIGN", round(BW, 3), round(bz, 3), flush=True)
    # clickable extras: shark fin circling, a broken raft plank floating, sparkles on the water
    for o in [FIN] + list(FIN.children) + [SHADOW]: key(o, F, hide=False)
    key(FIN, F, loc=(2.9, I2Y - 3.4, WL - 0.02), rot=(0, 0, R(160))); key(SHADOW, F, loc=(2.9, I2Y - 3.4, WL + 0.004), rot=(0, 0, R(160)))
    FIN.scale = (1.3, 1.3, 1.3); FIN.keyframe_insert("scale", frame=F)
    rp = RAFT[0]; key(rp, F, hide=False, loc=(-3.0, I2Y - 2.6, WL - 0.03), rot=(R(4), R(-6), R(28)), scale=1.0)
    rp2 = RAFT[1]; key(rp2, F, hide=False, loc=(-3.9, I2Y - 3.9, WL - 0.05), rot=(R(-5), R(3), R(-12)), scale=0.75)
    starm = flat_mat("glint", srgb("ffffff"), emit=9.0)
    rr = random.Random(11)
    for i in range(16):
        x = rr.choice([-1, 1])*rr.uniform(1.8, 6.0); y = I2Y + rr.uniform(-9.0, -2.0); s_ = rr.uniform(0.04, 0.09)
        for ang in (0, 90):
            o = box("glint", (x, y, WL + 0.03), (s_*1.9, s_*0.28, 0.01), starm); o.rotation_euler = (0, 0, R(ang + 45)); o.visible_shadow = False
    # look: warm sun from the camera side, cool rim from behind, bright cyan sea, soft sky
    sc.view_settings.exposure = float(arg("--texp", default="0.0")); sc.view_settings.keyframe_insert("exposure", frame=F)
    def setk(sock, val): sock.default_value = val; sock.keyframe_insert("default_value", frame=F)
    for s_ in TOD_SOCKETS["horizon"]: setk(s_, (*srgb("c9f0ff"), 1))
    for s_ in TOD_SOCKETS["zenith"]: setk(s_, (*srgb("3d9cff"), 1))
    for s_ in TOD_SOCKETS["ocean"]: setk(s_, (*srgb("12d0f0"), 1))
    for s_ in TOD_SOCKETS["stars"]: setk(s_, 0.0)
    for s_ in TOD_SOCKETS.get("mist", []): setk(s_, 0.0)
    setk(bg.inputs["Strength"], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.12
    SUN.rotation_euler = Vector((-0.45, 0.8, 0.62)).to_track_quat("Z", "Y").to_euler(); SUN.keyframe_insert("rotation_euler", frame=F)
    SUN.data.energy = 3.6; SUN.data.keyframe_insert("energy", frame=F); SUN.data.color = srgb("ffe9c8"); SUN.data.keyframe_insert("color", frame=F); SUN.data.angle = R(6)
    FILL.data.energy = 0.9; FILL.data.keyframe_insert("energy", frame=F); FILL.data.color = srgb("e6f2ff"); FILL.data.keyframe_insert("color", frame=F)
    bpy.ops.object.light_add(type="AREA", location=(1.4, I2Y - 2.6, 3.6)); rim = bpy.context.object; rim.data.energy = 650; rim.data.size = 3.0; rim.data.color = srgb("eaf4ff")
    rim.rotation_euler = (Vector((0, I2Y + 0.6, 1.4)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.light_add(type="AREA", location=(-2.4, I2Y + 4.2, 2.6)); key2 = bpy.context.object; key2.data.energy = 380; key2.data.size = 4.0; key2.data.color = srgb("fff0dc")
    key2.rotation_euler = (Vector((0, I2Y + 0.6, 1.4)) - key2.location).to_track_quat("-Z", "Y").to_euler()
    for o in (SUN_DISC, MOON_DISC): key(o, F, hide=True)
    # soft 'plush' edges: small bevels on the blocky body parts
    for c in (JJ, MK):
        for o in c.arm.children_recursive:
            if o.type == "MESH" and len(o.data.polygons) >= 6 and not o.name.startswith(c.name + "_"):
                sc_ = max(1e-6, o.matrix_world.to_scale()[0])
                bv = o.modifiers.new("plushbevel", "BEVEL"); bv.width = 0.012/sc_; bv.segments = 3; bv.limit_method = "ANGLE"
    cd = bpy.data.cameras.new("thumbcam"); cd.lens = float(arg("--tlens", default="30")); cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 1500
    co = bpy.data.objects.new("thumbcam", cd); sc.collection.objects.link(co)
    co.location = TCAM; co.rotation_euler = (TTGT - TCAM).to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = True; cd.dof.focus_distance = (Vector((0, TJ[1], 1.5)) - TCAM).length; cd.dof.aperture_fstop = float(arg("--fstop", default="3.2"))
    sc.camera = co
    r.resolution_x = 2560; r.resolution_y = 1440
    if ENGINE != "EEVEE":
        cy = sc.cycles; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.01; cy.use_denoising = not MOCK
        try: cy.denoiser = "OPENIMAGEDENOISE"
        except Exception: pass
        cy.max_bounces = 6
    r.filepath = os.path.join(OUT, f"thumb_{THUMB}.png")
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"THUMB_TIME {THUMB} engine={ENGINE} samples={SAMPLES} res={RES} sec={time.time()-t:.1f}", flush=True)
    print("SCENE_DONE"); sys.exit(0)
if arg("--save"): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg("--save")))
stills = arg("--stills"); frames = arg("--frames", 2)
if stills:
    for s in stills.split(","):
        f = int(s); sc.frame_set(f); r.filepath = os.path.join(OUT, f"still_{f:04d}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        print(f"STILL_TIME frame={f} engine={ENGINE} samples={SAMPLES} res={RES} sec={time.time()-t:.1f}", flush=True)
elif frames:
    sc.frame_start, sc.frame_end = int(frames[0]), int(frames[1])
    t = time.time(); bpy.ops.render.render(animation=True)
    print(f"ANIM_TIME frames={frames} sec={time.time()-t:.1f}", flush=True)
print("SCENE_DONE")
