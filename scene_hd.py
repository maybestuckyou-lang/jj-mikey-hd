# "Diamond Thief" HD rebuild: R-G MC Rig (MIT, Ra-gu) for JJ & Mikey, Blender 5.x.
# 240 frames @24fps, 1080x1920. Timing identical to v1 so audio/mix.wav still syncs.
# blender -b -P scene_hd.py -- [--stills 30,88,120] [--frames S E] [--engine CYCLES|EEVEE] [--samples N] [--res P] [--out DIR] [--save f.blend]
import bpy, bmesh, math, os, sys, time, random
from mathutils import Vector, Matrix

D = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(D, "assets"); T = os.path.join(D, "tex")
RIG = os.path.join(D, "rig/R-G_MC_Rig_v1.0/R-G_Rig_v1.0.blend")
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
def arg(k, n=1, default=None):
    if k in argv:
        i = argv.index(k); v = argv[i+1:i+1+n]
        return v if n > 1 else v[0]
    return default
OUT = arg("--out", default=os.path.join(D, "frames"))
RES = int(arg("--res", default="100"))
SAMPLES = int(arg("--samples", default="24"))
ENGINE = arg("--engine", default="CYCLES")
FPS = 24; END = 240
R = math.radians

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
def flat_mat(name, rgb, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    if emit: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    return m
def srgb(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c)

# ---------------- world blocks (same layout as v1) ----------------
mats = {}
def blockmat(key, path, tint=None, alpha=False):
    if key not in mats: mats[key] = tex_mat(key, path, tint, alpha)[0]
    return mats[key]
def block(x, y, z, top, side, bottom=None, name="blk", tint_top=None, alpha=False):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    c = [(x, y, z), (x+1, y, z), (x+1, y+1, z), (x, y+1, z), (x, y, z+1), (x+1, y, z+1), (x+1, y+1, z+1), (x, y+1, z+1)]
    v = [bm.verts.new(p) for p in c]
    fs = [((4, 5, 6, 7), 0), ((3, 2, 1, 0), 2), ((0, 1, 5, 4), 1), ((1, 2, 6, 5), 1), ((2, 3, 7, 6), 1), ((3, 0, 4, 7), 1)]
    for idx, mi in fs:
        f = bm.faces.new([v[i] for i in idx]); f.material_index = mi
        for loop, u in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): loop[uvl].uv = u
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    me.materials.append(blockmat(top+str(tint_top), os.path.join(T, top), tint_top, alpha))
    me.materials.append(blockmat(side+str(tint_top if alpha else None), os.path.join(T, side), tint_top if alpha else None, alpha))
    me.materials.append(blockmat((bottom or top)+"b", os.path.join(T, bottom or top), tint_top if alpha else None, alpha))
    return ob

for x in range(-7, 10):
    for y in range(-6, 12):
        block(x, y, -1, "grass_block_top_t.png", "grass_block_side.png", "dirt.png")
ORE = block(0, 0, 0, "diamond_ore.png", "diamond_ore.png", name="ore")
for z in range(0, 5): block(5, 0, z, "oak_log_top.png", "oak_log.png", name="log")
for (dx, dy, dz) in [(a, b, c) for a in range(-2, 3) for b in range(-2, 3) for c in (3, 4) if abs(a)+abs(b) < 4] + [(a, b, 5) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
    if (dx, dy) == (0, 0) and dz < 5: continue
    block(5+dx, dy, dz, "oak_leaves_t.png", "oak_leaves_t.png", name="leaf", alpha=True)
for (tx, ty) in [(-5, 8), (8, 9), (1, 10), (-3, 11)]:
    for z in range(0, 4): block(tx, ty, z, "oak_log_top.png", "oak_log.png", name="log")
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in (3, 4):
                if (a, b) == (0, 0) and c == 3: continue
                block(tx+a, ty+b, c, "oak_leaves_t.png", "oak_leaves_t.png", name="leaf", alpha=True)
def cross_plant(x, y, tex):
    m = blockmat(tex+"x", os.path.join(T, tex), None, True)
    for ang in (45, 135):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x+0.5, y+0.5, 0.5), rotation=(R(90), 0, R(ang)))
        bpy.context.object.data.materials.append(m)
for (x, y, t_) in [(-3, -2, "poppy.png"), (2, -3, "dandelion.png"), (-5, 2, "poppy.png"), (3, 3, "dandelion.png"), (-2, 4, "short_grass_t.png"), (1, -4, "short_grass_t.png"), (4, -2, "short_grass_t.png"), (-4, -4, "short_grass_t.png"), (7, 2, "poppy.png")]:
    cross_plant(x, y, t_)

def item(name, tex, size=0.5, side=False):
    m = blockmat(tex+"item", os.path.join(T, tex), None, True)
    bpy.ops.mesh.primitive_plane_add(size=size, rotation=(R(90), 0, R(-90) if side else 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = size/16
    return o
DIA = item("diamond", "diamond.png", 0.5)
PICK = item("pickaxe", "iron_pickaxe.png", 0.62, side=True)

# ---------------- characters: R-G rig ----------------
class Char:
    def __init__(self, name, skin, iris, sclera=(1, 1, 1), eye_h=1.0, eye_dy=0.0, mouth=None, brow="3a2016", pup=(1.0, 1.0), lipb=(1.0, 1.0), reflect=True):
        with bpy.data.libraries.load(RIG, link=False) as (src, dst):
            dst.collections = ["R-G MC Rig v1.0"]
        col = dst.collections[0]; col.name = name + "_rig"; sc.collection.children.link(col)
        for ch in col.children:
            if "カスタム" in ch.name:  # controller shapes: never render
                ch.hide_render = True
        obs = list(col.all_objects)
        import re
        base = lambda o: re.sub(r"\.\d{3}$", "", o.name)
        self.ob = {}
        for o in obs:
            b = base(o); self.ob.setdefault(b, o)
        print("RIGOBJS", name, sorted(o.name for o in obs))
        for b, o in self.ob.items(): o.name = f"{name}~{b}"
        self.arm = self.ob["R-G MC Rig v1.0"]; self.name = name
        self.set = self.ob["_設定"]
        # skin
        im = img(skin); im.name = name + "_skin"
        for o in obs:
            if o.type == 'MESH':
                for m in o.data.materials:
                    if m and m.node_tree:
                        for n in m.node_tree.nodes:
                            if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] == 64:
                                n.image = im; n.interpolation = "Closest"
        # root empty for placement / yaw / fall; armature keeps its own -90 deg rest rotation
        self.root = bpy.data.objects.new(name, None); sc.collection.objects.link(self.root)
        self.arm.parent = self.root; self.arm.matrix_parent_inverse = Matrix.Identity(4)
        self.s0 = self.arm.scale.copy()
        print("ARMXF", name, tuple(self.arm.location), tuple(self.arm.rotation_euler), tuple(self.arm.scale), tuple(self.arm.delta_location), tuple(self.arm.delta_rotation_euler), tuple(self.arm.delta_scale))
        self.P = self.arm.pose.bones
        for n in ("R_Arm", "L_Arm", "R_Arm_Bottom", "L_Arm_Bottom", "R_Leg", "L_Leg", "R_Leg_Bottom", "L_Leg_Bottom", "Chest", "Pelvis", "R_Upper_Eyelid", "L_Upper_Eyelid", "R_Lower_Eyelid", "L_Lower_Eyelid", "Lip"):
            self.P[n].rotation_mode = "XYZ"
        self.P["head"].rotation_mode = "XYZ"
        # eye colours (iris = R/L_eye_edit.001 'カラー', sclera = R/L_eye_edit 'カラー')
        # rig naming: iris = R_eye_edit.001 / L_eye_edit ; sclera = R_eye_edit / L_eye_edit.001
        for ib, sb in (("R_eye_edit.001", "R_eye_edit"), ("L_eye_edit", "L_eye_edit.001")):
            self.P[ib]["カラー"] = list(iris); self.P[sb]["カラー"] = list(sclera)
            if "反射光" in self.P[ib].keys(): self.P[ib]["反射光"] = reflect
        self.pup = pup; self.lipb = lipb
        if mouth: self.P["Mouse_edit"]["カラー"] = list(mouth)
        self.eye_h = eye_h; self.eye_dy = eye_dy
        # eyebrows + tears: small boxes parented to the head bone
        bpy.context.view_layer.update()
        bm_ = flat_mat(name+"_brow", srgb(brow))
        tm_ = flat_mat(name+"_tear", srgb("7fd6ff"), emit=0.6)
        self.brow = {}; self.tear = {}
        for s, x in (("R", -0.115), ("L", 0.115)):
            self.brow[s] = self._headbox(f"{name}_brow{s}", (x, -0.2603, 1.678 + (0.061*eye_h)/2 + 0.018 - 0.061*eye_dy), (0.12, 0.006, 0.022), bm_)
            self.tear[s] = self._headbox(f"{name}_tear{s}", (x - 0.02*(1 if s == "R" else -1), -0.2606, 1.60), (0.045, 0.006, 0.11), tm_)
            self.tear[s].scale = (1, 1, 0.001)
        # default eye shape/position for this skin
        for s in ("R", "L"):
            pb = self.P[f"{s}_Eye"]; pb.scale = (eye_h, 1, 1); pb.location = (eye_dy, 0, 0)

    def _headbox(self, n, center_w, size, mat):
        # pivot empty carries the bone-space compensation; the box itself has world-aligned local axes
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

C_ = {}
def key(ob, f, loc=None, rot=None, scale=None, hide=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: ob.scale = scale; ob.keyframe_insert("scale", frame=f)
    if hide is not None:
        ob.hide_render = hide; ob.keyframe_insert("hide_render", frame=f)
        ob.hide_viewport = hide; ob.keyframe_insert("hide_viewport", frame=f)
def pkey(pb, f, rot=None, loc=None, scale=None):
    if rot is not None: pb.rotation_euler = rot; pb.keyframe_insert("rotation_euler", frame=f)
    if loc is not None: pb.location = loc; pb.keyframe_insert("location", frame=f)
    if scale is not None: pb.scale = scale; pb.keyframe_insert("scale", frame=f)

def pose(c, f, loc, yaw, rarm=(0, 0), larm=(0, 0), relb=0, lelb=0, rleg=0, lleg=0, rknee=0, lknee=0,
         head=(0, 0, 0), lean=0, squash=1.0, root_rot=None):
    """Angles in degrees. arm=(forward raise, outward). leg: forward +. knee/elbow: bend +.
    head=(nod down, turn left, tilt). lean: chest forward. squash: <1 squashes (volume kept)."""
    key(c.root, f, loc=loc, rot=root_rot if root_rot else (0, 0, R(yaw)))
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

# ---- expressions: eyes (rig), eyelids (rig), mouth (rig Lip), brows + tears (own planes) ----
EXPR = {
    #          eye scale(v,h) pupil  upperlid(x,slant) lowerlid  lip(scale v, w, y-off)  brow(dz, slant)  tears
    "neutral": ((1.0, 1.0), 1.0, (0.0, 0), 0.0, (1.0, 1.0, 0.0), (0.0, 0), 0),
    "happy":   ((1.0, 1.0), 1.0, (0.28, 0), 0.26, (0.9, 2.0, 0.0), (0.022, -8), 0),
    "shock":   ((1.25, 1.1), 0.5, (-0.5, 0), 0.0, (1.8, 1.1, 0.3), (0.035, 0), 0),
    "angry":   ((1.0, 1.0), 0.9, (0.45, 22), 0.2, (0.7, 1.4, 0.0), (-0.015, 24), 0),
    "smug":    ((1.0, 1.0), 1.0, (0.55, -6), 0.25, (0.7, 1.6, 0.0), (0.010, -14), 0),
    "cry":     ((1.0, 1.0), 1.1, (0.35, -20), 0.3, (1.6, 1.4, 0.3), (0.025, -22), 1),
    "hurt":    ((0.4, 1.2), 0.8, (0.6, 0), 0.6, (1.5, 1.2, 0.3), (0.0, 18), 0),
}
def face(c, kind, f):
    es, pup, ul, ll, lip, brow, tears = EXPR[kind]
    P = c.P
    for s in ("R", "L"):
        sg = 1 if s == "R" else -1
        pkey(P[f"{s}_Eye"], f, scale=(c.eye_h*es[0], 1, es[1]), loc=(c.eye_dy, 0, 0))
        pkey(P[f"{s}_Upper_Eyelid"], f, loc=(ul[0], 0, 0), rot=(0, R(ul[1]), 0))  # rig mirrors L/R tilt itself
        pkey(P[f"{s}_Lower_Eyelid"], f, loc=(ll, 0, 0))
        b = c.brow[s]
        key(b, f, loc=(0, 0, brow[0] + 0.061*c.eye_h*(es[0]-1)/2), rot=(0, R(sg*brow[1]), 0))
        t = c.tear[s]
        key(t, f, scale=(1, 1, 1.0 if tears else 0.001))
    pkey(P["Pupils_Position"], f, scale=(pup*c.pup[0], 1, pup*c.pup[1]))
    pkey(P["Lip"], f, scale=(lip[0]*c.lipb[0], 1, lip[1]*c.lipb[1]), loc=(lip[2], 0, 0))
    C_.setdefault(c.name, []).append(f)

def blink(c, f):
    pb = c.P["Eye_Open"]
    pkey(pb, f-1, loc=(0, 0, 0)); pkey(pb, f+1, loc=(2, 0, 0)); pkey(pb, f+2, loc=(2, 0, 0)); pkey(pb, f+4, loc=(0, 0, 0))
def blinks(c, start, end, every=(48, 90), seed=1):
    rnd = random.Random(seed); f = start + rnd.randint(10, 40)
    while f < end - 5: blink(c, f); f += rnd.randint(*every)
def look(c, f, x=0.0, z=0.0):  # pupils: x down+, z = character's right+
    pkey(c.P["Pupils_Position"], f, loc=(x, 0, z))

JJ = Char("JJ", os.path.join(A, "jj_skin_noeyes.png"), iris=srgb("2f9fe0"), sclera=srgb("f4f4ff"), eye_h=2.0, eye_dy=0.5, brow="3b2119", pup=(0.8, 0.62), lipb=(0.55, 0.6), mouth=srgb("6b3a2e"))
MK = Char("Mikey", os.path.join(A, "mikey_skin_noface.png"), iris=srgb("101010"), sclera=srgb("ffffff"), eye_h=1.0, eye_dy=0.0, mouth=srgb("3a0d08"), brow="1f5a12", pup=(0.75, 0.75), lipb=(0.9, 1.0))

# pickaxe in JJ's right hand (bone R_Arm_Item), rest pose: arm hangs, hand at z~0.76
bpy.context.view_layer.update()
PICK.parent = JJ.arm; PICK.parent_type = "BONE"; PICK.parent_bone = "R_Arm_Item"
bpy.context.view_layer.update()
PICK.matrix_world = Matrix.Translation((-0.366, -0.19, 0.95))

# ---------------- animation ----------------
def ease(t): t = max(0, min(1, t)); return t*t*(3-2*t)
def lerp(a, b, t): return a + (b-a)*t
def run_pose(c, f, loc, yaw, period=10, amp=45, lean=14, head=(0, 0, 0), arms=None):
    ph = 2*math.pi*f/period; s = math.sin(ph); co = math.cos(ph)
    bob = 0.06*abs(co)
    rk = 10 + 70*max(0, co); lk = 10 + 70*max(0, -co)
    pose(c, f, (loc[0], loc[1], loc[2] + bob), yaw,
         rarm=arms[0] if arms else (-amp*0.9*s, 8), larm=arms[1] if arms else (amp*0.9*s, 8),
         relb=arms[2] if arms else 70, lelb=arms[3] if arms else 70,
         rleg=amp*s, lleg=-amp*s, rknee=rk, lknee=lk, lean=lean, head=head)

JJP = (-0.75, 0.5, 0)
def mk_x(f):
    if f < 67: return 9.0
    if f <= 83: t = (f-67)/16; return lerp(5.5, 1.2, ease(t)*0.9 + t*0.1)
    if f <= 92: return 1.2
    if f <= 110: return lerp(1.2, 2.6, ease((f-92)/18))
    if f <= 164: return lerp(2.6, 4.45, (f-110)/54)
    return lerp(4.45, 3.6, ease((f-165)/10))

# ===== Shot A 1-66: JJ mines the ore (3 hits: 8, 22, 36), ore pops at 41, JJ cheers & hops 50-60 =====
for f in range(1, 67):
    raise_, elb, lean, sq, nod = 30, 25, 6, 1.0, 14
    for hit in (8, 22, 36):
        if hit-6 <= f < hit-2: t = ease((f-(hit-6))/4); raise_, elb, lean = lerp(30, 165, t), lerp(25, 60, t), lerp(6, -4, t)
        if hit-2 <= f <= hit: t = ease((f-(hit-2))/2); raise_, elb, lean = lerp(165, 35, t), lerp(60, 10, t), lerp(-4, 14, t)
        if hit < f <= hit+4: t = ease((f-hit)/4); raise_, elb, lean = lerp(35, 30, t), lerp(10, 25, t), lerp(14, 6, t); sq = 1 - 0.06*(1-t)
    if f > 40: t = ease((f-40)/8); raise_, elb, lean, nod = lerp(30, 10, t), lerp(25, 15, t), lerp(6, -4, t), lerp(14, -18, t)
    hop = math.sin(math.pi*(f-50)/10)*0.35 if 50 <= f <= 60 else 0.0
    pre = 47 <= f < 50; up = 50 <= f <= 62
    if pre: sq = 0.9
    if f == 61 or f == 62: sq = 0.92
    if up:
        pose(JJ, f, (JJP[0], JJP[1], hop), 90, rarm=(170, 25), larm=(170, 25), relb=15, lelb=15,
             rleg=20 if hop > 0.05 else 0, lleg=-10 if hop > 0.05 else 0, rknee=40 if hop > 0.05 else 0, lknee=40 if hop > 0.05 else 0, head=(-18, 0, 0), squash=1.06 if hop > 0.1 else sq)
    else:
        pose(JJ, f, (JJP[0], JJP[1], 0), 90, rarm=(raise_, 6), larm=(15, 8), relb=elb, lelb=20,
             rleg=8, lleg=-6, rknee=12 if pre else 6, lknee=12 if pre else 6, head=(nod, 0, 0), lean=lean + (6 if pre else 0), squash=sq)
face(JJ, "neutral", 1); blinks(JJ, 1, 40, seed=3); face(JJ, "happy", 42); look(JJ, 1, 0.5, 0); look(JJ, 41, -0.6, 0)
key(ORE, 1, hide=False); key(ORE, 40, hide=False); key(ORE, 41, hide=True)
key(DIA, 1, hide=True); key(DIA, 40, hide=True); key(DIA, 41, hide=False)
for f in range(41, 84):
    key(DIA, f, loc=(0.5, 0.5, 0.25 + 0.6*ease((f-41)/8) + 0.06*math.sin(f/4)), rot=(0, 0, f*0.12))

# ===== Shot B 67-110: Mikey sprints in, grabs diamond 84-92, runs off =====
for f in range(1, 111):
    x = mk_x(f)
    if f < 67:
        pose(MK, f, (x, 0.5, 0), -90)
    elif f <= 83:
        run_pose(MK, f, (x, 0.5, 0), -90, period=10, amp=50, lean=16)
    elif f <= 92:
        t = ease((f-84)/3)
        yw = lerp(-90, -35, ease((f-83)/3))
        pose(MK, f, (x, 0.5, 0), yw, rarm=(lerp(20, 80, t), 5), larm=(lerp(20, 80, t), 5), relb=lerp(40, 25, t), lelb=lerp(40, 25, t),
             rleg=10, lleg=-10, rknee=15, lknee=15, head=(4, 8, 0), lean=lerp(16, 4, t), squash=0.94 if f in (84, 85) else 1.0)
    else:
        yaw = lerp(-90, 90, ease(min(1, (f-92)/4)))
        run_pose(MK, f, (x, 0.5, 0), yaw, period=8, amp=55, lean=18, arms=((95, 5), (-40, 8), 80, 60))
face(MK, "happy", 1); face(MK, "smug", 86); face(MK, "happy", 95); blinks(MK, 60, 110, seed=7); look(MK, 84, 0.4, 0)
for f in range(84, 166):
    if f <= 92:
        hp = (1.2 - 0.33, 0.5 - 0.47, 0.98); t = ease((f-84)/3)
        p = (lerp(0.5, hp[0], t), lerp(0.5, hp[1], t), lerp(1.12, hp[2], t))
    else: p = (mk_x(f)+0.38, 0.5, 1.05 + 0.04*math.sin(f/3))
    key(DIA, f, loc=p, rot=(0, 0, f*0.2))
for f in range(61, 111):
    yaw = lerp(90, 30, ease((f-86)/6)) if f > 86 else 90
    jolt = 0.94 if f in (88, 89) else 1.0
    pose(JJ, f, (JJP[0], JJP[1], 0), yaw, rarm=(12, 6), larm=(10, 8), relb=15, lelb=15, head=(-8 if f < 86 else 2, 0 if f < 86 else 12, 0), squash=jolt)
face(JJ, "happy", 61); face(JJ, "shock", 88); look(JJ, 88, 0, 0.5)

# ===== Shot C 111-140: close-up JJ shocked -> angry =====
for f in range(111, 141):
    shake = 3*math.sin(f*2.3) if f < 119 else 0
    ang = f >= 128
    pose(JJ, f, (JJP[0], JJP[1], 0), 30, rarm=(35 if not ang else 20, 35 if not ang else 10), larm=(35 if not ang else 20, 35 if not ang else 10),
         relb=95 if not ang else 110, lelb=95 if not ang else 110, head=(-6, shake, 0), lean=-6 if not ang else 8, squash=1.04 if f < 114 else 1.0)
face(JJ, "shock", 111); face(JJ, "angry", 128); blink(JJ, 124); look(JJ, 111, 0, 0.3)

# ===== Shot D 111-190: Mikey runs (looks back laughing), bonks the tree at 165, falls =====
for f in range(111, 241):
    x = mk_x(f)
    if f <= 164:
        run_pose(MK, f, (x, 0.5, 0), 90, period=8, amp=55, lean=18, head=(0, -40 if 132 < f < 150 else 0, 0),
                 arms=((95, 5), (-40, 8), 80, 60))
    elif f <= 168:  # impact squash against the trunk
        t = (f-165)/3
        pose(MK, f, (x, 0.5, 0.0), lerp(90, 70, t), rarm=(150, 30), larm=(150, 30), relb=10, lelb=10, head=(-5, -55, 0), lean=-20, squash=lerp(0.72, 1.0, t))
    else:
        t = ease((f-168)/9)          # drop onto the bottom, turning to face the camera
        hop = 0.18*math.sin(math.pi*min(1, (f-168)/6)) if f < 174 else 0.0
        sob = 0.03*math.sin((f-178)*1.3) if f >= 178 else 0.0
        pose(MK, f, (x, 0.5, lerp(0, -0.62, t) + hop + sob), lerp(70, 10, t),
             rarm=(lerp(150, 25, t), lerp(30, 30, t)), larm=(lerp(150, 25, t), lerp(30, 30, t)), relb=lerp(10, 40, t), lelb=lerp(10, 40, t),
             rleg=lerp(0, 88, t), lleg=lerp(0, 80, t), rknee=lerp(0, 10, t), lknee=lerp(0, 18, t), head=(lerp(-5, -12, t), lerp(-55, 0, t), 6 if f >= 178 else 0),
             lean=lerp(-20, 0, t), squash=1.0 if f != 175 else 0.9)
face(MK, "happy", 111); face(MK, "smug", 140); face(MK, "hurt", 165); face(MK, "cry", 178); look(MK, 140, 0, 0.7); look(MK, 165, 0, 0)
for f in range(166, 201):
    t = (f-166)/34.0
    key(DIA, f, loc=(lerp(4.6, JJP[0]+0.1, t), lerp(0.5, 0.1, t), 1.05 + 3.0*math.sin(math.pi*t) + t*1.0), rot=(f*0.5, 0, f*0.3))

# ===== Shot E 141-240: JJ watches, diamond lands back, JJ celebrates =====
for f in range(141, 241):
    if f < 199:
        yaw = lerp(30, 70, ease((f-145)/8)) if f < 185 else lerp(70, 15, ease((f-185)/6))
        pose(JJ, f, (JJP[0], JJP[1], 0), yaw, rarm=(20, 10), larm=(20, 10), relb=60, lelb=60, head=(-25 if 185 < f else 4, 0, 0), lean=4)
    else:
        hop = math.sin(math.pi*(f-204)/10)*0.3 if 204 <= f <= 214 else 0
        sq = 0.9 if f in (202, 203) else (1.06 if hop > 0.1 else (0.93 if f in (215, 216) else 1.0))
        pose(JJ, f, (JJP[0], JJP[1], hop), 15, rarm=(172, 8), larm=(25, 25), relb=8, lelb=50,
             rleg=15 if hop > 0.05 else 0, lleg=-8 if hop > 0.05 else 0, rknee=35 if hop > 0.05 else (12 if sq < 1 else 0), lknee=35 if hop > 0.05 else (12 if sq < 1 else 0),
             head=(-10, 0, 0), squash=sq)
face(JJ, "angry", 141); face(JJ, "shock", 186); face(JJ, "happy", 200); face(JJ, "smug", 224); blinks(JJ, 141, 240, seed=11)
look(JJ, 141, 0, -0.4); look(JJ, 186, -0.7, 0); look(JJ, 200, 0, 0)
for f in range(201, 241):
    hop = math.sin(math.pi*(f-204)/10)*0.3 if 204 <= f <= 214 else 0
    key(DIA, f, loc=(JJP[0]-0.33, JJP[1]-0.05, 2.45 + hop + 0.03*math.sin(f/3)), rot=(0, 0, f*0.15))

# constant interpolation for face poses / visibility; snappy face pops are the genre look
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
FACEBONES = ("_Eye\"", "Eyelid", "Lip", "Pupils_Position")
for idb in list(bpy.data.objects):
    for act in actions_of(idb):
        for fc in fcurves(act):
            p = fc.data_path
            if p.startswith("hide") or any(k in p for k in FACEBONES) or ("brow" in idb.name or "tear" in idb.name):
                if "Eye_Open" in p: continue
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"

# ---------------- cameras (same as v1) ----------------
def cam(name, loc, target, lens):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 24
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc
    tr = o.constraints.new("TRACK_TO"); e = bpy.data.objects.new(name+"_t", None); sc.collection.objects.link(e); e.location = target
    tr.target = e; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    return o, e, c
camA, tA, cA = cam("camA", (2.9, -2.7, 2.1), (-0.3, 0.5, 1.1), 30)
camB, tB, cB = cam("camB", (0.6, -5.0, 1.6), (0.3, 0.5, 1.0), 24)
camC, tC, cC = cam("camC", (-0.15, -1.75, 1.72), (JJP[0], JJP[1], 1.68), 35)
camD, tD, cD = cam("camD", (3.0, -6.8, 1.7), (3.6, 0.5, 1.2), 24)
camE, tE, cE = cam("camE", (0.6, -3.6, 1.6), (JJP[0]+0.4, JJP[1], 1.3), 32)
cC.lens = 28; cC.keyframe_insert("lens", frame=111); cC.lens = 42; cC.keyframe_insert("lens", frame=114); cC.lens = 40; cC.keyframe_insert("lens", frame=140)
cC.dof.use_dof = True; cC.dof.focus_object = tC; cC.dof.aperture_fstop = 9.0
camA.location = (2.9, -2.7, 2.1); camA.keyframe_insert("location", frame=1); camA.location = (2.4, -2.2, 2.0); camA.keyframe_insert("location", frame=66)
tD.location = (3.4, 0.5, 1.2); tD.keyframe_insert("location", frame=141); tD.location = (4.3, 0.5, 1.35); tD.keyframe_insert("location", frame=164)
tD.location = (4.0, 0.5, 1.0); tD.keyframe_insert("location", frame=172); tD.location = (3.65, 0.5, 0.85); tD.keyframe_insert("location", frame=178)
tD.location = (3.6, 0.5, 0.95); tD.keyframe_insert("location", frame=190)
camD.location = (3.0, -6.8, 1.7); camD.keyframe_insert("location", frame=141)
camD.location = (3.9, -3.6, 1.6); camD.keyframe_insert("location", frame=164)
for f in range(165, 172):
    camD.location = (3.9 + 0.06*math.sin(f*3), -3.5, 1.5 + 0.06*math.cos(f*4)); camD.keyframe_insert("location", frame=f)
camD.location = (3.6, -2.6, 1.25); camD.keyframe_insert("location", frame=178)
camD.location = (3.55, -2.35, 1.2); camD.keyframe_insert("location", frame=190)
for (f, c) in [(1, camA), (67, camB), (111, camC), (141, camD), (191, camE)]:
    mk = sc.timeline_markers.new(c.name, frame=f); mk.camera = c
sc.camera = camA

# ---------------- light / world / render ----------------
bpy.ops.object.light_add(type="SUN", rotation=(R(50), R(10), R(-35)))
sun = bpy.context.object.data; sun.energy = 2.6; sun.angle = R(3); sun.color = (1.0, 0.95, 0.85)
bpy.ops.object.light_add(type="SUN", rotation=(R(70), R(0), R(150)))
fill = bpy.context.object.data; fill.energy = 0.5; fill.color = (0.75, 0.85, 1.0); fill.angle = R(20)
fill.use_shadow = False
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
sky = w.node_tree.nodes.new("ShaderNodeTexSky")
try: sky.sky_type = "NISHITA"
except Exception: pass
try: sky.sun_elevation = R(40); sky.sun_rotation = R(200)
except Exception: pass
w.node_tree.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.25

r = sc.render
r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = RES
try: r.image_settings.media_type = "IMAGE"
except Exception: pass
r.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
try: sc.view_settings.look = "Medium High Contrast"
except Exception: print("look not set")
sc.view_settings.exposure = -0.25 if ENGINE == 'EEVEE' else -0.7
if ENGINE == "EEVEE":
    r.engine = "BLENDER_EEVEE"
    e = sc.eevee; e.taa_render_samples = SAMPLES
    for a, v in (("use_shadows", True), ("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 6)):
        try: setattr(e, a, v)
        except Exception: pass
else:
    r.engine = "CYCLES"; cy = sc.cycles
    cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
    cy.use_denoising = True
    try: cy.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8
    cy.caustics_reflective = False; cy.caustics_refractive = False
    try: cy.use_fast_gi = True
    except Exception: pass
    r.use_persistent_data = True
r.filepath = os.path.join(OUT, "f_")
os.makedirs(OUT, exist_ok=True)

if arg("--facetest"):
    kinds = list(EXPR.keys()) + ["blink"]
    for i, k in enumerate(kinds):
        f = 1000 + i*3
        pose(JJ, f, (-0.32, -3.0, 0), 0); pose(MK, f, (0.32, -3.0, 0), 0)
        if k == "blink":
            face(JJ, "neutral", f); face(MK, "neutral", f)
            for c in (JJ, MK): pkey(c.P["Eye_Open"], f-1, loc=(0, 0, 0)); pkey(c.P["Eye_Open"], f, loc=(2, 0, 0)); pkey(c.P["Eye_Open"], f+1, loc=(0, 0, 0))
        else:
            face(JJ, k, f); face(MK, k, f)
        look(JJ, f, 0, 0); look(MK, f, 0, 0)
        key(DIA, f, hide=True)
    for idb in list(bpy.data.objects):
        for act in actions_of(idb):
            for fc in fcurves(act):
                p = fc.data_path
                if p.startswith("hide") or any(kk in p for kk in FACEBONES) or ("brow" in idb.name or "tear" in idb.name):
                    if "Eye_Open" in p: continue
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    fc_ = bpy.data.cameras.new("fcam"); fc_.lens = 50; fc_.sensor_fit = "VERTICAL"; fc_.sensor_height = 24
    fo = bpy.data.objects.new("fcam", fc_); sc.collection.objects.link(fo); fo.location = (0, -5.0, 1.68); fo.rotation_euler = (R(90), 0, 0)
    sc.timeline_markers.clear(); sc.camera = fo; r.resolution_x = 1080; r.resolution_y = 540
    for i, k in enumerate(kinds):
        sc.frame_set(1000 + i*3); r.filepath = os.path.join(OUT, f"face_{i}_{k}.png"); bpy.ops.render.render(write_still=True)
    print("SCENE_DONE"); sys.exit(0)
if arg("--save"): bpy.ops.wm.save_as_mainfile(filepath=arg("--save"))
stills = arg("--stills"); frames = arg("--frames", 2)
if stills:
    for s in stills.split(","):
        f = int(s); sc.frame_set(f); r.filepath = os.path.join(OUT, f"still_{f:04d}_{ENGINE.lower()}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        print(f"STILL_TIME frame={f} engine={ENGINE} samples={SAMPLES} res={RES} sec={time.time()-t:.1f}", flush=True)
elif frames:
    sc.frame_start, sc.frame_end = int(frames[0]), int(frames[1])
    t = time.time(); bpy.ops.render.render(animation=True)
    print(f"ANIM_TIME frames={frames} sec={time.time()-t:.1f}", flush=True)
print("SCENE_DONE")
