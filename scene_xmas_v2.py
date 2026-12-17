# "JJ's Christmas CRUSH?!" v2  (unofficial Maizen fan animation)
# v2: re-cut + re-animated, ~85 s @24 fps, 1920x1080. R-G MC Rig v1.0 (MIT, Ra-gu) for JJ & Mikey, Blender 5.x.
# blender -b -P scene_xmas.py -- [--stills 1,30] [--frames S E] [--engine EEVEE|CYCLES] [--samples N] [--res P]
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
FPS = 24; END = 2002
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

# ---------------- world: snowy village at blue hour ----------------
TOD_SOCKETS = {}
def tod_socket(name, sock): TOD_SOCKETS.setdefault(name, []).append(sock)

def tile_plane(name, size, tex, loc=(0, 0, 0), tint=None, tiles=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    o = bpy.context.object; o.name = name
    m, t = tex_mat(name + "_m", os.path.join(T, tex), tint)
    nt = m.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    o.data.materials.append(m); return o, m
GROUND, GROUND_M = tile_plane("ground", 220, "snow.png", (0, 0, 0))
# slightly bluish snow in shadow comes from the fill; keep the snow bright
for n in GROUND_M.node_tree.nodes:
    if n.type == "BSDF_PRINCIPLED": n.inputs["Roughness"].default_value = 0.75

def sblock(x, y, z, tex="snow.png", side=None, bottom=None, name="snow", size=1.0):
    return block(x, y, z, tex, side or tex, bottom, name=name, size=size)

# sky: horizon peach -> deep blue, stars
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links
bg = wn["Background"]
wtc = wn.new("ShaderNodeTexCoord"); sep = wn.new("ShaderNodeSeparateXYZ"); wl.new(wtc.outputs["Generated"], sep.inputs[0])
grad = wn.new("ShaderNodeMapRange"); grad.inputs["From Min"].default_value = -0.02; grad.inputs["From Max"].default_value = 0.6
wl.new(sep.outputs["Z"], grad.inputs["Value"])
gpow = wn.new("ShaderNodeMath"); gpow.operation = "POWER"; gpow.inputs[1].default_value = 0.6; wl.new(grad.outputs[0], gpow.inputs[0])
shz = wn.new("ShaderNodeRGB"); shz.outputs[0].default_value = (*srgb("ffb79a"), 1); tod_socket("horizon", shz.outputs[0])
szn = wn.new("ShaderNodeRGB"); szn.outputs[0].default_value = (*srgb("27357a"), 1); tod_socket("zenith", szn.outputs[0])
smix = wn.new("ShaderNodeMix"); smix.data_type = "RGBA"; wl.new(gpow.outputs[0], smix.inputs["Factor"])
wl.new(shz.outputs[0], smix.inputs[6]); wl.new(szn.outputs[0], smix.inputs[7])
vor = wn.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 260; wl.new(wtc.outputs["Generated"], vor.inputs["Vector"])
st_ = wn.new("ShaderNodeMath"); st_.operation = "LESS_THAN"; st_.inputs[1].default_value = 0.04; wl.new(vor.outputs["Distance"], st_.inputs[0])
above = wn.new("ShaderNodeMath"); above.operation = "GREATER_THAN"; above.inputs[1].default_value = 0.18; wl.new(sep.outputs["Z"], above.inputs[0])
stm = wn.new("ShaderNodeMath"); stm.operation = "MULTIPLY"; wl.new(st_.outputs[0], stm.inputs[0]); wl.new(above.outputs[0], stm.inputs[1])
star_amt = wn.new("ShaderNodeValue"); star_amt.outputs[0].default_value = 0.7; tod_socket("stars", star_amt.outputs[0])
stm2 = wn.new("ShaderNodeMath"); stm2.operation = "MULTIPLY"; wl.new(stm.outputs[0], stm2.inputs[0]); wl.new(star_amt.outputs[0], stm2.inputs[1])
sadd = wn.new("ShaderNodeMix"); sadd.data_type = "RGBA"; sadd.blend_type = "ADD"; wl.new(stm2.outputs[0], sadd.inputs["Factor"])
wl.new(smix.outputs[2], sadd.inputs[6]); sadd.inputs[7].default_value = (1, 1, 1, 1)
wl.new(sadd.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0

def disc(name, rgb, size, strength):
    bpy.ops.mesh.primitive_plane_add(size=size); o = bpy.context.object; o.name = name
    m = flat_mat(name, rgb, emit=strength); o.data.materials.append(m); o.visible_shadow = False
    try: o.visible_diffuse = False; o.visible_glossy = False
    except Exception: pass
    return o
MOON = disc("moon_disc", srgb("f4f2ff"), 22, 3.0)
d_ = Vector((math.cos(R(70))*math.cos(R(30)), math.sin(R(70))*math.cos(R(30)), math.sin(R(30))))
MOON.location = d_*400; MOON.rotation_euler = (-d_).to_track_quat("Z", "Y").to_euler()

# lights: low warm sun (from behind-left), cool blue fill, warm village points
bpy.ops.object.light_add(type="SUN"); SUN = bpy.context.object; SUN.data.angle = R(4)
SUN.rotation_euler = Vector((-0.6, 0.55, 0.42)).to_track_quat("Z", "Y").to_euler(); SUN.data.energy = 1.6; SUN.data.color = srgb("ffc8a0")
bpy.ops.object.light_add(type="SUN"); FILL = bpy.context.object; FILL.data.angle = R(30); FILL.data.use_shadow = False
FILL.rotation_euler = Vector((0.3, -1.0, 0.9)).to_track_quat("Z", "Y").to_euler(); FILL.data.energy = 1.1; FILL.data.color = srgb("b9c8ff")
def plight(loc, energy=60, col="ffbe6e", r=0.2, shadow=True):
    bpy.ops.object.light_add(type="POINT", location=loc); L = bpy.context.object
    L.data.energy = energy; L.data.color = srgb(col); L.data.shadow_soft_size = r; L.data.use_shadow = shadow; return L

glow_w = flat_mat("window", srgb("ffcf7a"), emit=3.0)
glow_l = flat_mat("lamp", srgb("ffd890"), emit=6.0)
def house(cx, cy, wdt=5, dep=4, hgt=3, yaw=0):
    """little spruce cabin with a snowy roof and glowing windows; front faces -Y (toward the square) unless yaw=180"""
    g = empty("house", (cx, cy, 0))
    tbox("house_wall", (cx, cy, hgt/2), (wdt, dep, hgt), "spruce_planks.png", None)
    for i in range(2):
        tbox("house_roof", (cx, cy, hgt + 0.25 + 0.5*i), (wdt + 0.6 - 1.4*i, dep + 0.6 - 1.4*i, 0.5), "spruce_planks.png")
        box("house_snow", (cx, cy, hgt + 0.52 + 0.5*i), (wdt + 0.7 - 1.4*i, dep + 0.7 - 1.4*i, 0.08), flat_mat("roofsnow", srgb("f4f8ff")))
    for c in (-1, 1):
        for x in (cx - wdt*0.28, cx + wdt*0.28):
            box("win", (x, cy + c*(dep/2 + 0.01), 1.6), (0.8, 0.04, 0.8), glow_w)
    box("door", (cx, cy - dep/2 - 0.02, 0.95), (0.9, 0.06, 1.9), flat_mat("door", srgb("5a3a20")))
    tbox("chimney", (cx + wdt*0.3, cy + 0.6, hgt + 1.4), (0.6, 0.6, 1.6), "cobblestone.png")
    plight((cx, cy - dep/2 - 1.2, 1.8), 40, "ffb868", 0.5, shadow=False)
for (hx, hy) in ((-9, 7), (9, 8), (-12, -1), (12, 0), (-4, 13), (5, 13.5)):
    house(hx, hy)
def lamp(x, y):
    tbox("lamp_post", (x, y, 1.0), (0.18, 0.18, 2.0), "spruce_planks.png")
    box("lamp_glow", (x, y, 2.15), (0.4, 0.4, 0.4), glow_l)
    plight((x, y, 2.2), 55, "ffc878", 0.25, shadow=False)
for (lx, ly) in ((-7.2, -3.2), (9.6, -1.0), (-5, 3), (5.5, 3.5), (7.5, -3.5)):   # v2: front lamps moved out of the gag sightlines
    lamp(lx, ly)
# far snowy hills ring
rr = random.Random(9)
for i in range(40):
    a = 2*math.pi*i/40; rd = rr.uniform(38, 55)
    box("far_hill", (rd*math.cos(a), rd*math.sin(a), 0), (rr.uniform(8, 16), rr.uniform(8, 16), rr.uniform(4, 11)), flat_mat("farsnow", srgb("e8eeff")))
for i in range(60):   # spruce silhouettes on the ring
    a = rr.uniform(0, 2*math.pi); rd = rr.uniform(24, 34); x, y = rd*math.cos(a), rd*math.sin(a)
    if abs(x) < 8 and -6 < y < 0: continue
    h = rr.choice([3, 4, 5])
    for k in range(h):
        s = max(1, (h - k)) * 0.55
        box("far_spruce", (x, y, 0.9 + k*0.9), (s*1.6, s*1.6, 0.9), flat_mat("sprucedark", srgb("2f5a3c")))

# ---- the big Christmas tree in the square ----
TREE = (0.0, 6.0)
def xtree(cx, cy, layers, tag, trunk=2):
    parts = []
    for z in range(trunk): parts.append(block(cx - 0.5, cy - 0.5, z, "spruce_log_top.png", "spruce_log.png", name=tag + "_log"))
    for k, rad in enumerate(layers):
        for a in range(-rad, rad + 1):
            for b in range(-rad, rad + 1):
                if abs(a) + abs(b) > rad + (1 if rad >= 2 else 0): continue
                parts.append(block(cx - 0.5 + a, cy - 0.5 + b, trunk + k, "spruce_leaves_t.png", "spruce_leaves_t.png", name=tag + "_leaf", alpha=True))
    return parts
TREE_P = xtree(TREE[0], TREE[1], [3, 3, 2, 2, 1, 1, 0], "bigtree", 2)
STAR_M = flat_mat("star", srgb("ffd84a"), emit=8.0)
STAR = empty("star", (TREE[0], TREE[1], 9.55))
for ang in (0, 45):
    s_ = box("star_arm", (0, 0, 0), (0.9, 0.16, 0.16), STAR_M, STAR); s_.rotation_euler = (0, R(ang), 0)
    s_ = box("star_arm", (0, 0, 0), (0.16, 0.16, 0.9), STAR_M, STAR); s_.rotation_euler = (0, R(ang), 0)
BULB_COL = ["ff3b3b", "3bff6a", "ffd23b", "3b9bff", "ff6ad5"]
BULB_M = {c: flat_mat("bulb" + c, srgb(c), emit=6.0) for c in BULB_COL}
def bulbs_on_tree(cx, cy, layers, trunk, n_per, tag, mats_=None, seed=1):
    rr = random.Random(seed); out = []
    for k, rad in enumerate(layers):
        if rad == 0: continue
        for i in range(n_per*rad):
            a = 2*math.pi*i/(n_per*rad) + rr.uniform(-0.2, 0.2); r_ = rad + 0.52
            x = cx + r_*math.cos(a)*0.92; y = cy + r_*math.sin(a)*0.92
            col = BULB_COL[(i + k) % len(BULB_COL)]
            out.append(box(tag + "_bulb", (x, y, trunk + k + rr.uniform(0.25, 0.75)), (0.16, 0.16, 0.16), (mats_ or BULB_M)[col]))
    return out
TREE_BULBS = bulbs_on_tree(TREE[0], TREE[1], [3, 3, 2, 2, 1, 1, 0], 2, 3, "bigtree")
plight((TREE[0], TREE[1] - 3.6, 3.2), 140, "ffd9a0", 1.5)
plight((TREE[0], TREE[1], 9.6), 60, "ffe070", 0.3)
# presents under the big tree
for i, (dx, dy, col) in enumerate(((-2.4, -2.2, "d62839"), (2.2, -2.6, "2e9e4f"), (-1.2, -3.2, "3b6fd6"), (1.0, -3.4, "f0c419"))):
    box("present", (TREE[0] + dx, TREE[1] + dy, 0.3), (0.6, 0.6, 0.6), flat_mat("pres" + col, srgb(col)))
    box("ribbon", (TREE[0] + dx, TREE[1] + dy, 0.61), (0.64, 0.12, 0.04), flat_mat("ribbon", srgb("ffffff")))

# ---- small tree that JJ decorates (lights) ----
LT = (4.2, 0.6)
LT_P = xtree(LT[0], LT[1], [1, 1, 0], "smalltree", 1)
LBULB_M = {c: flat_mat("lbulb" + c, srgb(c), emit=6.0) for c in BULB_COL}
LT_BULBS = bulbs_on_tree(LT[0], LT[1], [1, 1, 0], 1, 6, "smalltree", LBULB_M, seed=4)

# ---- bench ----
BENCH = (6.8, -3.0)
tbox("bench_seat", (BENCH[0], BENCH[1], 0.5), (2.0, 0.6, 0.12), "spruce_planks.png")
tbox("bench_back", (BENCH[0], BENCH[1] + 0.3, 0.95), (2.0, 0.1, 0.6), "spruce_planks.png")
for dx in (-0.85, 0.85): tbox("bench_leg", (BENCH[0] + dx, BENCH[1], 0.22), (0.12, 0.5, 0.44), "spruce_log.png")
box("bench_snow", (BENCH[0] + 0.55, BENCH[1], 0.58), (0.8, 0.5, 0.05), flat_mat("benchsnow", srgb("f4f8ff")))

# ---- hill with the lantern heart ----
HILL_Y = 19.0; HILL_Z = 3.0
for k in range(3):
    box("hill", (0, HILL_Y + 1 + k*0.6, (k + 1)*0.5), (16 - 3*k, 9 - 1.2*k, 1.0*(k + 1)), GROUND_M)
box("hill_top", (0, HILL_Y + 2.0, HILL_Z - 0.75), (8.5, 7, 1.5), GROUND_M)
for k in range(6):   # snowy steps up from the square
    box("step", (0, HILL_Y - 4.5 + k*0.6, 0.25*(k + 1)), (2.2, 0.6, 0.5*(k + 1)), GROUND_M)
# v2: an OUTLINE heart of Minecraft lanterns (dark caps, warm glow), readable silhouette, not blown out
_HP = ["00110001100", "01001010010", "10000100001", "10000000001", "01000000010", "00100000100", "00010001000", "00001010000", "00000100000"]
HEART_CELLS = []
for r_, row in enumerate(_HP):
    for c_, ch in enumerate(row):
        if ch == "1": HEART_CELLS.append((c_ - 5, len(_HP) - 1 - r_))
LANT_M = flat_mat("lantern", srgb("ffa64a"), emit=2.2)
LANT_FR = flat_mat("lantern_frame", srgb("2e2e36"))
HEART = []
HEART_Y = HILL_Y + 3.6; HSP = 0.72
for (hx, hz) in HEART_CELLS:
    o = box("lantern", (hx*HSP, HEART_Y, HILL_Z + 0.45 + hz*HSP), (0.34, 0.34, 0.36), LANT_M)
    for zc in (0.2, -0.2):
        cp = box("lantern_cap", (0, 0, 0), (0.42, 0.42, 0.07), LANT_FR, o); cp.location = (0, 0, zc); cp.visible_shadow = False
    o.visible_shadow = False
    HEART.append(o)
HEART_L = plight((0, HEART_Y - 1.8, HILL_Z + 2.8), 110, "ffb060", 2.5)

# ---- snowfall (particles) ----
FLAKE = box("flake", (0, 0, -50), (0.06, 0.06, 0.06), flat_mat("flake", srgb("ffffff"), emit=0.6))
def snowfall(center, size, count, name):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center[0], center[1], 11))
    em = bpy.context.object; em.name = name; em.scale = (size, size, 1)
    em.hide_render = True
    ps = em.modifiers.new("snow", "PARTICLE_SYSTEM").particle_system; s = ps.settings
    s.count = count; s.frame_start = -300; s.frame_end = END; s.lifetime = 420
    s.emit_from = "FACE"; s.normal_factor = -0.4; s.factor_random = 0.15
    s.render_type = "OBJECT"; s.instance_object = FLAKE; s.particle_size = 1.0; s.size_random = 0.6
    s.effector_weights.gravity = 0.03; s.brownian_factor = 0.25
    s.use_rotations = True; s.rotation_factor_random = 1.0
    em.show_instancer_for_render = False
    return em
SNOW = snowfall((0, 2), 46, 9000, "snow_em")
SNOW2 = snowfall((0, HILL_Y), 22, 2500, "snow_em2")

# ---- props ----
def cake_obj(name):
    c = block(0, 0, 0, "cake_top.png", "cake_side.png", "cake_bottom.png", name=name, size=0.55, center=True)
    c.scale = (1, 1, 0.55); return c
CAKE_H = cake_obj("cake_held"); CAKE_F = cake_obj("cake_fly")
CANDLE = box("candle", (0, 0, 0), (0.05, 0.05, 0.16), flat_mat("candle", srgb("e0322f")), CAKE_H); CANDLE.location = (0, 0, 0.27)
FLAME = box("flame", (0, 0, 0), (0.05, 0.05, 0.07), flat_mat("cflame", srgb("ffb030"), emit=6.0), CAKE_H); FLAME.location = (0, 0, 0.39)
SLED = empty("sled", (0, 0, 0))
tbox("sled_deck", (0, 0, 0.32), (0.8, 1.6, 0.12), "spruce_planks.png", SLED)
for dx in (-0.36, 0.36):
    box("sled_run", (dx, 0, 0.1), (0.07, 1.8, 0.07), flat_mat("runner", srgb("c2202c")), SLED)
    box("sled_tip", (dx, -0.92, 0.25), (0.07, 0.08, 0.32), flat_mat("runner", srgb("c2202c")), SLED)
GIFT = box("gift", (0, 0, 0), (0.42, 0.42, 0.42), flat_mat("giftred", srgb("d62839")))
box("gift_rib", (0, 0, 0.22), (0.45, 0.1, 0.03), flat_mat("ribbon", srgb("ffffff")), GIFT); GIFT.children[0].location = (0, 0, 0.22)
def attach(o, parent, loc, rot=None):
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.location = loc
    if rot is not None: o.rotation_euler = rot
    return o
def sled_obj(name):
    g = empty(name, (0, 0, -30))
    tbox(name + "_deck", (0, 0, 0.32), (0.8, 1.6, 0.12), "spruce_planks.png", g)
    for dx in (-0.36, 0.36):
        box(name + "_run", (dx, 0, 0.1), (0.07, 1.8, 0.07), flat_mat("runner", srgb("c2202c")), g)
        box(name + "_tip", (dx, -0.92, 0.25), (0.07, 0.08, 0.32), flat_mat("runner", srgb("c2202c")), g)
    return g
SLED2 = sled_obj("sled2")
# v2 snowman of the girl, built ON a sled (0.7 blocks), face on the sled's local -X side
SMG = empty("snowman", (0, 0, 0)); attach(SMG, SLED2, (0, 0, 0.38))
SMB = 0.7
SM_SPEC = [("snow.png", "snow.png", 0.35), ("snow.png", "snow.png", 0.35 + SMB), ("pink_wool.png", "pink_wool.png", 0.35 + 2*SMB)]
SM_BLOCKS = []
for i, (t_, s_, z_) in enumerate(SM_SPEC):
    o = block(0, 0, 0, t_, s_, name=f"sm_b{i}", size=SMB, center=True); attach(o, SMG, (0, 0, z_)); SM_BLOCKS.append(o)
o = block(0, 0, 0, "red_wool.png", "red_wool.png", name="sm_hat", size=0.76, center=True); attach(o, SMG, (0, 0, 0.35 + 3*SMB - 0.12)); o.scale = (1, 1, 0.45); SM_BLOCKS.append(o)
coal = flat_mat("coal", srgb("1a1a1a")); smbl = flat_mat("smblush", srgb("ff8fa8"))
SM_FACE = []
fz = 0.35 + 2*SMB
for dy in (-0.15, 0.15): SM_FACE.append(attach(box("sm_eye", (0, 0, 0), (0.03, 0.09, 0.1), coal), SMG, (-SMB/2 - 0.01, dy, fz + 0.08)))
SM_FACE.append(attach(box("sm_smile", (0, 0, 0), (0.03, 0.28, 0.06), coal), SMG, (-SMB/2 - 0.01, 0, fz - 0.14)))
for dy in (-0.25, 0.25): SM_FACE.append(attach(box("sm_blush", (0, 0, 0), (0.03, 0.1, 0.05), smbl), SMG, (-SMB/2 - 0.01, dy, fz - 0.05)))
SM_ALL = SM_BLOCKS + SM_FACE
# loose copies that fly apart when the sled hits the rock
SM_FLY = []
for i, (t_, s_, z_) in enumerate(SM_SPEC):
    SM_FLY.append(block(0, 0, -40, t_, s_, name=f"smf_b{i}", size=SMB, center=True))
o = block(0, 0, -40, "red_wool.png", "red_wool.png", name="smf_hat", size=0.76, center=True); o.scale = (1, 1, 0.45); SM_FLY.append(o)
ROPE = box("rope", (0, 0, 0), (1, 0.035, 0.035), flat_mat("rope", srgb("8a6a3a")))
ROCK = block(0, 0, 0, "cobblestone.png", "cobblestone.png", name="rock", size=0.75, center=True)
BUMP = box("bump", (0, 0, 0), (1.4, 0.9, 0.32), flat_mat("bumpsnow", srgb("f2f6ff")))
TABLE = tbox("cake_table", (0, 0, 0), (0.85, 0.85, 0.85), "spruce_planks.png")
CAKE_T = cake_obj("cake_table_c")
CAKE_M = cake_obj("cake_mikey")
SNOWHAT = box("snow_on_girl", (0, 0, 0), (0.56, 0.56, 0.3), flat_mat("snowhat", srgb("f6f9ff")))
# lights gag: giant extra string (big bulbs) on the small tree, plug block, falling garland
BIGB_M = {c: flat_mat("bigb" + c, srgb(c), emit=6.0) for c in BULB_COL}
GARL_TREE = []
for i in range(22):
    t = i/21; a = 2*math.pi*2.3*t; rad = 1.75 - 0.95*t
    GARL_TREE.append(box("garl_bulb", (4.2 + rad*math.cos(a), 0.6 + rad*math.sin(a), 1.25 + 2.6*t), (0.3, 0.3, 0.36), BIGB_M[BULB_COL[i % 5]]))
PLUG = box("plug_block", (0, 0, 0), (0.55, 0.55, 0.55), flat_mat("plugred", srgb("b3231c")))
box("plug_face", (0, 0, 0), (0.3, 0.02, 0.3), flat_mat("plugface", srgb("2a2a2a")), PLUG).location = (0, -0.29, 0)
PCABLE = box("plug_cable", (0, 0, 0), (1, 0.06, 0.06), flat_mat("wire", srgb("1d3b1d")))
PLUGH = box("plug_hand", (0, 0, 0), (0.16, 0.16, 0.22), flat_mat("plughand", srgb("e8e8e8")))
GARL_F = empty("garl_fall", (0, 0, -30))
GF_BULBS = []
for i in range(12):
    a = 2*math.pi*i/12
    b_ = box("gf_bulb", (0, 0, 0), (0.22, 0.22, 0.26), BIGB_M[BULB_COL[i % 5]], GARL_F); b_.location = (0.52*math.cos(a), 0.36*math.sin(a), 0.06*math.sin(3*a)); GF_BULBS.append(b_)
    w_ = box("gf_wire", (0, 0, 0), (0.3, 0.04, 0.04), flat_mat("wire", srgb("1d3b1d")), GARL_F); w_.location = (0.52*math.cos(a + 0.26), 0.36*math.sin(a + 0.26), 0.0); w_.rotation_euler = (0, 0, a + 0.26 + math.pi/2)
smoke_m = flat_mat("smoke", srgb("3a3a3a"))
SMEAR_M = blockmat("cake_top_smear", os.path.join(T, "cake_top.png"))

# particles + hearts
splash_m = flat_mat("snowpuff", srgb("f4f8ff"), emit=0.3)
spark_m = flat_mat("spark", srgb("ffe066"), emit=6.0)
crumb_m = flat_mat("crumb", srgb("f3e9d6"))
def particles(f0, pos, n=16, up=(3.0, 5.0), spread=1.6, size=0.13, mat=splash_m, life=20, g=14.0, seed=0, shrink=False, floor=0.0):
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
def puff(f0, pos, big=1.0, seed=0):
    particles(f0, (pos[0], pos[1], pos[2] if len(pos) > 2 else 0.1), n=int(16*big), up=(2.0*big, 4.0*big), spread=1.6*big, size=0.12 + 0.05*big, seed=seed)
def sparkle(f0, pos, n=14, mat=spark_m, up=(1.5, 3.5), spread=1.2, seed=0):
    particles(f0, pos, n=n, up=up, spread=spread, size=0.09, mat=mat, life=22, g=3.0, shrink=True, floor=-99, seed=seed)
heart_m = flat_mat("heart", srgb("ff3d6e"), emit=2.5)
_HPX = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
def heart_mesh(name, px=0.035):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for r_, row in enumerate(_HPX):
        for c_, ch in enumerate(row):
            if ch != "1": continue
            x0 = (c_ - 3)*px; z0 = (len(_HPX) - 1 - r_)*px - 2.5*px
            bmesh.ops.create_cube(bm, size=px, matrix=Matrix.Translation((x0, 0, z0)))
    bm.to_mesh(me); bm.free(); me.materials.append(heart_m); return me
HEART_ME = heart_mesh("heartme")
def hearts(f0, pos, n=6, life=40, spread=0.5, rise=1.4, seed=0, scale=1.0):
    rr = random.Random(seed or f0 + 77)
    for i in range(n):
        o = bpy.data.objects.new("heart", HEART_ME); sc.collection.objects.link(o); o.visible_shadow = False
        fs = f0 + rr.randint(0, 14); ph = rr.uniform(0, 6.28); dx0 = rr.uniform(-spread, spread); dy0 = rr.uniform(-0.2, 0.2)
        s_ = rr.uniform(0.8, 1.3)*scale
        for k in range(0, life + 1, 2):
            t = k/life
            key(o, fs + k, loc=(pos[0] + dx0 + 0.12*math.sin(ph + k*0.25), pos[1] + dy0, pos[2] + rise*t), rot=(0, R(10*math.sin(ph + k*0.2)), 0),
                scale=s_*(min(1, k/6))*(1 - max(0, t - 0.75)*4))
        show(o, fs, fs + life)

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

EXPR.update({
    "love":   ((1.15, 1.1), 1.35, (0.0, 0), 0.12, (1.4, 2.0, 0.0), (0.05, -6), 0),    # starry wide eyes, big pupils, soft open smile
    "shy":    ((1.0, 1.0), 1.1, (0.22, 0), 0.25, (0.7, 1.6, 0.0), (0.03, -10), 0),
    "oops":   ((1.05, 1.0), 0.9, (0.1, 0), 0.1, (0.6, 1.9, 0.0), (0.04, -12), 0),
    "giggle": ((1.0, 1.0), 1.0, (0.3, 0), 0.3, (1.3, 2.2, 0.0), (0.03, -8), 0),
})
JJ = Char("JJ", os.path.join(A, "jj_skin_noeyes.png"), iris=srgb("2f9fe0"), sclera=srgb("f4f4ff"), eye_h=2.0, eye_dy=0.5, brow="3b2119", pup=(0.8, 0.62), lipb=(0.55, 0.6), mouth=srgb("6b3a2e"))
MK = Char("Mikey", os.path.join(A, "mikey_skin_noface.png"), iris=srgb("101010"), sclera=srgb("ffffff"), eye_h=1.0, eye_dy=0.0, mouth=srgb("3a0d08"), brow="1f5a12", pup=(0.75, 0.75), lipb=(0.9, 1.0))
GL = Char("Girl", os.path.join(A, "girl_skin_noeyes.png"), iris=srgb("9b5cf0"), sclera=srgb("ffffff"), eye_h=2.0, eye_dy=0.5, brow="d7609a", pup=(0.8, 0.62), lipb=(0.5, 0.55), mouth=srgb("c0506a"))
CHARS = (JJ, MK, GL)
blm = flat_mat("blush", srgb("ff6f8f"), emit=0.6)
for c in CHARS:
    c.blush = {}
    if MOCK: continue
    for s, x in (("R", -0.15), ("L", 0.15)):
        b = c._headbox(f"{c.name}_blush{s}", (x, -0.2612, 1.585), (0.085, 0.006, 0.04), blm)
        b.scale = (0.001, 0.001, 0.001); b.hide_render = True; c.blush[s] = b
def blush(c, f0, f1):
    for b in c.blush.values():
        key(b, 1, hide=True, scale=0.001); key(b, f0 - 1, hide=True, scale=0.001); key(b, f0, hide=False, scale=1.0)
        key(b, f1, hide=False, scale=1.0); key(b, f1 + 1, hide=True, scale=0.001)
# cake smear on JJ's cheeks (frosting)
SMEAR = [] if MOCK else [JJ._headbox("JJ_smear" + s, (x, -0.264, 1.55), (0.17, 0.012, 0.1), SMEAR_M) for s, x in (("R", -0.13), ("L", 0.14))]
for o in SMEAR: o.scale = (0.001, 0.001, 0.001); o.hide_render = True
def smear(f0, f1):
    for o in SMEAR:
        key(o, 1, hide=True, scale=0.001); key(o, f0 - 1, hide=True, scale=0.001); key(o, f0, hide=False, scale=1.0)
        key(o, f1, hide=False, scale=1.0); key(o, f1 + 1, hide=True, scale=0.001)
# held cake rides on JJ's root, in front of his chest (characters face -Y in root space)
GIFT.hide_render = True; GIFT.children[0].hide_render = True; CAKE_H.hide_render = True
for o in (CANDLE, FLAME): o.hide_render = True
CAKE_M.parent = MK.root; CAKE_M.location = (0, -0.5, 1.0)       # Mikey carries the cake in front of his chest
PLUGH.parent = MK.root; PLUGH.location = (-0.32, -0.55, 1.05)   # plug in Mikey's right hand
if not MOCK:
    SNOWHAT.parent = None
    _sh = GL._headbox("snowhat_pv", (0, 0, 2.08), (0.001, 0.001, 0.001), flat_mat("x", (1, 1, 1)))
    _sh.hide_render = True; SNOWHAT.parent = _sh.parent; SNOWHAT.matrix_parent_inverse = Matrix.Identity(4); SNOWHAT.location = (0, 0, 0)


# ================= ANIMATION v2 =================
exec(open(os.path.join(D, "xmas_v2_story.py")).read())
# characters not in a scene stay off stage
for c, rngs in ((GL, [(97, 97)]),):
    pass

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
            if p.startswith("hide") or any(k in p for k in FACEBONES) or ("brow" in idb.name or "tear" in idb.name or "blush" in idb.name or "smear" in idb.name):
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
    data = {"shots": [dict(name=s["name"], f0=s["f0"], f1=s["f1"]) for s in SHOTS], "frames": {}, "events": EV, "footfalls": FOOTFALLS}
    step = int(arg("--track-step", default="1")); t0 = time.time()
    for f in range(1, END + 1, step):
        sc.frame_set(f); camo = sc.camera
        ent = {"cam": camo.name}
        for c in CHARS: ent[c.name] = head_info(c, camo)
        data["frames"][f] = ent
    json.dump(data, open(trk, "w")); print(f"TRACK_DONE {time.time()-t0:.1f}s")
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
