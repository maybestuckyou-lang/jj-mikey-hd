# v4 thumbnails, exec'd from scene_island.py when --thumb v4A|v4B|v4C|v4D (module globals available).
# Sign held UP above the heads (big), chunky Luckiest Guy sign texture, auto-framing, fin placed by screen position,
# punchy day / sunset looks with rim lights, plus a silhouette mask render (characters + sign) for outlines in post.
from bpy_extras.object_utils import world_to_camera_view as w2c
V = THUMB[2:]
F = END
CFG = {
    # hold: over = both raise both arms and hold the board's lower edge overhead; post = inner hands hold the stick high
    "A": dict(tod="day", tree="hide", hold="over", sp=0.60, cy=1.0, cam=(0.25, 6.0, 1.05), zcut=0.80, fill=(0.80, 0.90),
              fin=(0.12, 0.20, 0.13), raft=(0.87, 0.26), vbias=0.02),
    "B": dict(tod="day", tree="hide", hold="over", sp=0.60, cy=0.25, cam=(1.4, 9.8, 1.25), zcut=None, fill=(0.84, 0.88),
              fin=(0.13, 0.30, 0.10), raft=(0.86, 0.30), vbias=0.0),
    "C": dict(tod="day", tree="hide", hold="post", sp=0.50, cy=1.0, cam=(1.5, 6.4, WL + 0.45), zcut="front", fill=(0.80, 0.88),
              fin=(0.74, 0.13, 0.27), raft=None, vbias=0.0),
    "D": dict(tod="sunset", tree="back", hold="over", sp=0.60, cy=0.7, cam=(-1.7, 6.4, 0.80), zcut=0.15, fill=(0.80, 0.90),
              fin=(0.12, 0.27, 0.12), raft=(0.88, 0.30), vbias=0.0, sun=(0.80, 0.10)),
}[V]
sc.timeline_markers.clear()
for o in list(bpy.data.objects):
    if o.name.startswith(("boat", "oar", "paddle", "ripple", "torch")) or o.name == "p": key(o, F, hide=True); key(o, F - 1, hide=True)
for o in CLOUDS: key(o, F, hide=True)
for o in (SUN_DISC, MOON_DISC): key(o, F, hide=True)
if CFG["tree"] == "hide":
    for o in I2_TREE: key(o, F, hide=True)
else:
    for o in I2_TREE: key(o, F, loc=(o.location.x - 1.0, o.location.y, o.location.z))
sp, cyy = CFG["sp"], CFG["cy"]
TJ = (sp, I2Y + cyy, 0); TM = (-sp, I2Y + cyy, 0)
CAM = Vector((CFG["cam"][0], I2Y + CFG["cam"][1], CFG["cam"][2]))
yj = yaw_to(TJ, CAM); ym = yaw_to(TM, CAM)
SHK = dict(lean=-8, head=(-10, 0, 0))
if CFG["hold"] == "over":
    # JJ (screen-left, +x): right hand = outer, left = inner. Mikey mirrored. Above the shoulder negative 'outward' opens the arm.
    Pz(JJ, F, TJ, yj, rarm=(166, -24), larm=(170, -6), relb=10, lelb=10, **SHK)
    Pz(MK, F, TM, ym, larm=(166, -24), rarm=(170, -6), relb=10, lelb=10, **SHK)
else:
    Pz(JJ, F, TJ, yj, larm=(172, -2), lelb=6, rarm=(55, 80), relb=45, **SHK)
    Pz(MK, F, TM, ym, rarm=(172, -2), relb=6, larm=(55, 80), lelb=45, **SHK)
for c in (JJ, MK):
    face(c, "tshock", F); look(c, F, 0, 0); eyes(c, F, False)
if not MOCK:   # JJ's mouth: open it as wide as Mikey's (it read as a dot in v3)
    pkey(JJ.P["Lip"], F, scale=(3.4, 1, 1.4), loc=(0.35, 0, 0))
for d_ in JJ.drops["R"] + JJ.drops["L"] + MK.drops["R"] + MK.drops["L"]: key(d_, F, hide=True)
sc.frame_set(F)

def hand(c, s): return c.arm.matrix_world @ c.P[f"{s}_Arm_Item"].head
heads = {}
for c in (JJ, MK):
    if MOCK: heads[c.name] = c.root.matrix_world @ Vector((0, 0, 1.71)); continue
    M = c.arm.matrix_world @ c.P["head"].matrix; up = M.to_3x3().normalized().col[1].normalized()
    heads[c.name] = M.translation + up*0.244
head_top = max(h.z for h in heads.values()) + 0.30
if CFG["hold"] == "over":
    hs = [hand(JJ, "R"), hand(JJ, "L"), hand(MK, "R"), hand(MK, "L")]
    print("THUMB_HANDS", [[round(v, 3) for v in h] for h in hs], "head_top", round(head_top, 3), flush=True)
    x0 = min(h.x for h in hs) - 0.16; x1 = max(h.x for h in hs) + 0.16
    BW = x1 - x0; BH = BW/2.4; bx = (x0 + x1)/2
    # board held just BEHIND the heads (hands grip its lower edge in front), bottom edge level with the hair top
    bz0 = max(min(h.z for h in hs) - 0.04, max(h.z for h in heads.values()) + 0.25 - 0.03)
    by_ = (TJ[1] + TM[1])/2 - 0.30
    signtex = "sign_v4_wide.png"
else:
    hs = [hand(JJ, "L"), hand(MK, "R")]
    print("THUMB_HANDS", [[round(v, 3) for v in h] for h in hs], "head_top", round(head_top, 3), flush=True)
    BW = 2.15; BH = BW/2.1; bx = (hs[0].x + hs[1].x)/2
    bz0 = max(sum(h.z for h in hs)/2 + 0.16, head_top + 0.10)
    by_ = sum(h.y for h in hs)/2 - 0.02
    signtex = "sign_v4_post.png"
bz = bz0 + BH/2
post_bot = (sum(h.z for h in hs)/len(hs)) - 0.75
post = tbox("sign_post", (bx, by_ - 0.08, (bz0 + post_bot)/2), (0.12, 0.12, bz0 - post_bot + 0.1), "oak_log.png")
board = tbox("sign_board", (bx, by_ - 0.02, bz), (BW, 0.08, BH), "oak_planks.png")
sm, stx = tex_mat("sign_face", os.path.join(A, signtex))
for n in sm.node_tree.nodes:
    if n.type == "TEX_IMAGE": n.interpolation = "Linear"
    if n.type == "BSDF_PRINCIPLED":
        try: n.inputs["Roughness"].default_value = 0.55
        except Exception: pass
bpy.ops.mesh.primitive_plane_add(size=1, rotation=(R(90), 0, R(180)))
fp = bpy.context.object; fp.name = "sign_face"; fp.scale = (BW*0.99, BH*0.98, 1)
fp.location = (bx, by_ - 0.02 + 0.04 + 0.003, bz); fp.data.materials.append(sm)
SIGN_OBS = [post, board, fp]
print("THUMB_SIGN", round(BW, 3), round(BH, 3), round(bz0, 3), flush=True)

# ---------------- camera with auto-framing ----------------
cd = bpy.data.cameras.new("thumbcam"); cd.lens = 35; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"; cd.clip_start = 0.05; cd.clip_end = 1500
co = bpy.data.objects.new("thumbcam", cd); sc.collection.objects.link(co); sc.camera = co
r.resolution_x = 2560; r.resolution_y = 1440
co.location = CAM
pts = []
for h in heads.values():
    for d in ((0.32, 0, 0), (-0.32, 0, 0), (0, 0, 0.34), (0, 0, -0.30)): pts.append(h + Vector(d))
for sx in (-0.5, 0.5):
    for sz in (-0.5, 0.5): pts.append(Vector((bx + sx*BW, by_, bz + sz*BH)))
if CFG["zcut"] == "front":
    for dx in (-1.5, 1.5): pts.append(Vector((dx, I2Y + 1.5, 0.0))); pts.append(Vector((dx, I2Y + 1.5, WL + 0.05)))
elif CFG["zcut"] is not None:
    for p in (TJ, TM):
        for dx in (-0.45, 0.45): pts.append(Vector((p[0] + dx, p[1], CFG["zcut"])))
else:   # the whole island must show (top front edge + the dirt layer)
    for dx in (-1.5, 1.5):
        for dy in (-1.5, 1.5): pts.append(Vector((dx, I2Y + dy, 0.0)))
        pts.append(Vector((dx, I2Y + 1.5, -1.0)))
tgt = sum(pts, Vector())/len(pts)
fw, fh = CFG["fill"]
for it in range(8):
    co.rotation_euler = (tgt - CAM).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    q = [w2c(sc, co, p) for p in pts]
    xs = [v.x for v in q]; ys = [v.y for v in q]
    w = max(xs) - min(xs); h = max(ys) - min(ys)
    s = max(w/fw, h/fh)
    cx = (max(xs) + min(xs))/2; cyc = (max(ys) + min(ys))/2 + CFG["vbias"]
    dist = (tgt - CAM).length
    Wd = dist*36/cd.lens; Hd = Wd*9/16
    Mr = co.matrix_world.to_3x3()
    tgt = tgt + Mr.col[0]*(cx - 0.5)*Wd + Mr.col[1]*(cyc - 0.5)*Hd
    cd.lens = max(14.0, min(120.0, cd.lens/s))
co.rotation_euler = (tgt - CAM).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
print("THUMB_CAM", [round(v, 2) for v in CAM], "lens", round(cd.lens, 1), flush=True)
cd.dof.use_dof = True; cd.dof.focus_distance = (Vector((0, TJ[1], 1.7)) - CAM).length; cd.dof.aperture_fstop = 4.0 if V != "C" else 2.8

def screen_ray(u, v):
    fr = [co.matrix_world @ p for p in cd.view_frame(scene=sc)]   # tr, br, bl, tl
    tr, br, bl, tl = fr
    p = bl + (br - bl)*u + (tl - bl)*v
    return (p - CAM).normalized()
def water_at(u, v):
    d = screen_ray(u, v)
    if d.z >= -1e-4: return None
    t = (WL - CAM.z)/d.z
    return CAM + d*t

# ---------------- shark fin + wake, raft wreck, glints ----------------
finm.diffuse_color = (*srgb("3e4c5a"), 1)
fin_ok = False
def horizon_v(u):
    lo, hi = 0.0, 1.0
    if screen_ray(u, 0.0).z >= 0: return 0.0
    for _ in range(30):
        m_ = (lo + hi)/2
        if screen_ray(u, m_).z < 0: lo = m_
        else: hi = m_
    return lo
P = None
if CFG.get("finw"):   # foreground fin: metres forward/right of the camera, and a scale
    fwd_, rt_, s = CFG["finw"]
    fh = screen_ray(0.5, 0.5); fh.z = 0; fh.normalize(); rh = Vector((fh.y, -fh.x, 0))
    P = CAM + fh*fwd_ + rh*rt_; P.z = WL; sh = None
elif CFG["fin"]:
    u, v, sh = CFG["fin"]
    hv = horizon_v(u); v = min(v, hv - 0.03)
    P = water_at(u, v) if v > 0 else None
    print("THUMB_HORIZON", round(hv, 3), "fin v", round(v, 3), flush=True)
if P is not None:
    if True:
        dist = (P - CAM).length
        Hd = dist*36/cd.lens*9/16
        if sh is not None: s = max(1.0, sh*Hd/0.66)
        d = (P - CAM); yawf = math.atan2(d.y, d.x) + R(90)
        for o in [FIN] + list(FIN.children) + [SHADOW]: key(o, F, hide=False)
        key(FIN, F, loc=(P.x, P.y, WL - 0.02*s), rot=(0, 0, yawf), scale=s)
        key(SHADOW, F, loc=(P.x, P.y, WL + 0.004), rot=(0, 0, yawf), scale=(0.9*s, 0.32*s, 1.0))
        foam = flat_mat("fin_foam", srgb("ffffff"), emit=0.6, alpha=0.85)
        for k_, (dx, ww, ll) in enumerate(((0.0, 0.18, 0.95), (-0.55, 0.12, 0.7), (-1.0, 0.07, 0.45))):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=0.01)
            fo = bpy.context.object; fo.name = f"fin_foam{k_}"; fo.data.materials.append(foam); fo.visible_shadow = False
            dv = Vector((math.cos(yawf), math.sin(yawf), 0))
            fo.location = P + dv*(dx*s*0.6) + Vector((0, 0, 0.006 + 0.002*k_)); fo.location.z = WL + 0.006 + 0.002*k_
            fo.rotation_euler = (0, 0, yawf); fo.scale = (ll*s*0.55, ww*s*0.9, 1)
        fin_ok = True
        print("THUMB_FIN", [round(x, 2) for x in P], "scale", round(s, 2), flush=True)
else: print("THUMB_FIN_MISS", flush=True)
for o in RAFT: key(o, F, hide=True)
if CFG["raft"]:
    P = water_at(*CFG["raft"])
    if P is not None:
        rp = RAFT[0]; key(rp, F, hide=False, loc=(P.x, P.y, WL - 0.03), rot=(R(4), R(-6), R(28)), scale=1.0)
        rp2 = RAFT[1]; key(rp2, F, hide=False, loc=(P.x - 1.1, P.y - 1.3, WL - 0.05), rot=(R(-5), R(3), R(-12)), scale=0.8)
starm = flat_mat("glint", srgb("ffffff"), emit=9.0)
rr = random.Random(11)
for i in range(22):
    P = water_at(rr.uniform(0.03, 0.97), rr.uniform(0.02, 0.45))
    if P is None or abs(P.x) < 2.2 and abs(P.y - I2Y) < 2.2: continue
    dist = (P - CAM).length; s_ = 0.012*dist*rr.uniform(0.7, 1.3)
    for ang in (0, 90):
        o = box("glint", (P.x, P.y, WL + 0.03), (s_*1.9, s_*0.28, 0.01), starm); o.rotation_euler = (0, 0, R(ang + 45)); o.visible_shadow = False

# ---------------- look ----------------
def setk(sock, val): sock.default_value = val; sock.keyframe_insert("default_value", frame=F)
LOOK = {"day": dict(hz="c4f1ff", zn="268bff", oc="0fd2f2", exp=0.05),
        "sunset": dict(hz="ffa25a", zn="5a4fd0", oc="16b3df", exp=0.15)}[CFG["tod"]]
for s_ in TOD_SOCKETS["horizon"]: setk(s_, (*srgb(LOOK["hz"]), 1))
for s_ in TOD_SOCKETS["zenith"]: setk(s_, (*srgb(LOOK["zn"]), 1))
for s_ in TOD_SOCKETS["ocean"]: setk(s_, (*srgb(LOOK["oc"]), 1))
for s_ in TOD_SOCKETS["stars"]: setk(s_, 0.0)
for s_ in TOD_SOCKETS.get("mist", []): setk(s_, 0.0)
setk(bg.inputs["Strength"], 1.0)
bsdf.inputs["Roughness"].default_value = 0.10
sc.view_settings.exposure = LOOK["exp"]; sc.view_settings.keyframe_insert("exposure", frame=F)
def aim(o, p): o.rotation_euler = (Vector(p) - o.location).to_track_quat("-Z", "Y").to_euler()
mid = Vector((0, I2Y + cyy, 1.8))
camdir = (CAM - mid); camdir.z = 0; camdir.normalize()
side = Vector((-camdir.y, camdir.x, 0))
def area(loc, energy, size, col, tgt=mid):
    bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object
    l.data.energy = energy; l.data.size = size; l.data.color = srgb(col); aim(l, tgt); return l
if CFG["tod"] == "day":
    sv = (camdir*0.8 + side*0.45 + Vector((0, 0, 0.62))).normalized()
    SUN.rotation_euler = sv.to_track_quat("Z", "Y").to_euler(); SUN.keyframe_insert("rotation_euler", frame=F)
    SUN.data.energy = 3.4; SUN.data.color = srgb("ffeccc"); SUN.data.angle = R(8)
    FILL.data.energy = 0.9; FILL.data.color = srgb("e3f2ff")
    area(mid + camdir*4.2 - side*2.2 + Vector((0, 0, 1.4)), 420, 4.0, "fff2e0")             # big soft key from the camera side
    area(mid - camdir*2.8 + side*1.8 + Vector((0, 0, 2.2)), 900, 2.5, "e8f6ff")             # cool-white rim, back right
    area(mid - camdir*2.8 - side*1.8 + Vector((0, 0, 2.2)), 700, 2.5, "fff6e6")             # warm rim, back left
else:
    u_, v_ = CFG["sun"]; sd = screen_ray(u_, 0.5); sd.z = 0; sd.normalize()
    el = R(7); sdir = Vector((sd.x*math.cos(el), sd.y*math.cos(el), math.sin(el)))
    SUN_DISC.location = sdir*420; SUN_DISC.rotation_euler = (-sdir).to_track_quat("Z", "Y").to_euler()
    key(SUN_DISC, F, hide=False, loc=tuple(SUN_DISC.location), rot=tuple(SUN_DISC.rotation_euler))
    SUN.rotation_euler = sdir.to_track_quat("Z", "Y").to_euler(); SUN.keyframe_insert("rotation_euler", frame=F)
    SUN.data.energy = 4.0; SUN.data.color = srgb("ffa860"); SUN.data.angle = R(4)
    SUN_DISC.scale = (0.55, 0.55, 0.55)
    for n in SUN_DISC.active_material.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (*srgb("ffd36a"), 1); n.inputs["Emission Color"].default_value = (*srgb("ffc04a"), 1); n.inputs["Emission Strength"].default_value = 2.2
    FILL.data.energy = 0.6; FILL.data.color = srgb("c9b8ff")
    area(mid + camdir*4.2 - side*1.6 + Vector((0, 0, 1.2)), 520, 4.5, "ffd2b0")             # warm peach key so faces never go dark
    area(mid - camdir*2.6 - side*2.0 + Vector((0, 0, 2.0)), 1100, 2.5, "ff9a50")            # hot orange rim
    area(mid - camdir*2.6 + side*2.0 + Vector((0, 0, 2.0)), 800, 2.5, "ff7ab8")             # pink rim
for l in (SUN.data, FILL.data):
    l.keyframe_insert("energy", frame=F); l.keyframe_insert("color", frame=F)
for c in (JJ, MK):
    for o in c.arm.children_recursive:
        if o.type == "MESH" and len(o.data.polygons) >= 6 and not o.name.startswith(c.name + "_"):
            sc_ = max(1e-6, o.matrix_world.to_scale()[0])
            bv = o.modifiers.new("plushbevel", "BEVEL"); bv.width = 0.012/sc_; bv.segments = 3; bv.limit_method = "ANGLE"
sc.frame_set(F)

# ---------------- QA export: heads + sign in pixels (top-left origin, 2560x1440) ----------------
def pix(p):
    q = w2c(sc, co, p); return (q.x*2560, (1 - q.y)*1440)
qa = {"variant": V, "lens": cd.lens}
for n_, h in heads.items():
    ps = [pix(h + Vector(d)) for d in ((0.25, 0, 0), (-0.25, 0, 0), (0, 0, 0.27), (0, 0, -0.25), (0, 0.25, 0), (0, -0.25, 0))]
    qa[n_] = [min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)]
ps = [pix(Vector((bx + sx*BW, by_, bz + sz*BH))) for sx in (-0.5, 0.5) for sz in (-0.5, 0.5)]
qa["sign"] = [min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)]
def overlap(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0]))*max(0, min(a[3], b[3]) - max(a[1], b[1]))
qa["overlap_px"] = {n_: overlap(qa[n_], qa["sign"]) for n_ in ("JJ", "Mikey")}
os.makedirs(OUT, exist_ok=True)
json.dump(qa, open(os.path.join(OUT, f"qa_{V}.json"), "w"))
print("THUMB_QA", json.dumps(qa), flush=True)

if ENGINE != "EEVEE":
    cy = sc.cycles; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.01; cy.use_denoising = not MOCK
    try: cy.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    cy.max_bounces = 6
r.filepath = os.path.join(OUT, f"thumb_v4_{V}.png")
t = time.time(); bpy.ops.render.render(write_still=True)
print(f"THUMB_TIME {V} engine={ENGINE} samples={SAMPLES} res={RES} sec={time.time()-t:.1f}", flush=True)
# ---------------- silhouette mask (characters + sign) for the outline pass ----------------
keep = set(SIGN_OBS)
for c in (JJ, MK):
    if not MOCK:
        for o in c.arm.children_recursive:
            if o.type == "MESH": keep.add(o)
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE") and o not in keep:
        try: o.is_holdout = True          # still occludes (island block in front of legs), but renders transparent
        except Exception: o.visible_camera = False
r.film_transparent = True
r.image_settings.color_mode = "RGBA"
if ENGINE != "EEVEE":
    sc.cycles.samples = 16; sc.cycles.use_denoising = False
r.filepath = os.path.join(OUT, f"mask_v4_{V}.png")
bpy.ops.render.render(write_still=True)
print("SCENE_DONE"); sys.exit(0)
