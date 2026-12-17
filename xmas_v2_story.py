# ---- v2 story, staging and shots (exec'd inside scene_xmas_v2.py after the rigs exist) ----
# Mikey tries to HELP each plan and his help causes the disaster. Every shot < 3 s; every gag front-quarter; CU reaction after each gag.
exec(open(os.path.join(D, "xmas_v2_anim_sys.py")).read())
OFF = {"JJ": (40, -40, 0), "Mikey": (44, -40, 0), "Girl": (48, -40, 0)}
def off(c, f): K(c, f, "hold", loc=OFF[c.name], pose="idle", pitch=0, roll=0)
def fwd2(yaw): v = fwd(yaw); return (v.x, v.y)
def wrap(a):
    while a > 180: a -= 360
    while a < -180: a += 360
    return a
def cheat(p, q, cam, maxdeg=50):
    """yaw that looks toward q but never more than maxdeg away from the camera (faces stay readable)"""
    y1 = face_yaw(p, q); yc = face_yaw(p, cam); d = max(-maxdeg, min(maxdeg, wrap(y1 - yc))); return yc + d
def add(p, v, k=1.0): return (p[0] + v[0]*k, p[1] + v[1]*k)
def show_tree(o, f0, f1=None):
    show(o, f0, f1)
    for ch in o.children: show_tree(ch, f0, f1)
VIS = {}
def show(ob, f0, f1=None):
    VIS.setdefault(ob.name, (ob, []))[1].append((f0, f1 if f1 is not None else 10**6))
def apply_vis():
    for name, (ob, rr) in VIS.items():
        rr = sorted(rr); mg = []
        for a, b in rr:
            if mg and a <= mg[-1][1] + 2: mg[-1][1] = max(mg[-1][1], b)
            else: mg.append([a, b])
        key(ob, -300, hide=True)
        for a, b in mg:
            key(ob, a - 1, hide=True); key(ob, a, hide=False)
            if b < END + 5: key(ob, b + 1, hide=True)
def _rng_keys(objs, f0, f1, sc_on=1.0):
    for o in objs:
        key(o, -300, hide=True, scale=0.001); key(o, f0 - 1, hide=True, scale=0.001); key(o, f0, hide=False, scale=sc_on)
        key(o, f1, hide=False, scale=sc_on); key(o, f1 + 1, hide=True, scale=0.001)
def blush(c, f0, f1): _rng_keys(list(c.blush.values()), f0, f1)
def smear(f0, f1): _rng_keys(SMEAR, f0, f1)
def bone_attach(c, bone, ob, off=(0, 0, 0)):
    if MOCK:
        ob.parent = c.root; ob.matrix_parent_inverse = Matrix.Identity(4); ob.location = (-0.31 + off[0], off[1], 0.75 + off[2]); return
    bpy.context.view_layer.update()
    pt = c.arm.matrix_world @ c.P[bone].tail
    pv = bpy.data.objects.new(ob.name + "_pv", None); sc.collection.objects.link(pv)
    pv.parent = c.arm; pv.parent_type = "BONE"; pv.parent_bone = bone
    bpy.context.view_layer.update(); pv.matrix_world = Matrix.Translation(pt + Vector(off))
    ob.parent = pv; ob.matrix_parent_inverse = Matrix.Identity(4); ob.location = (0, 0, 0)
bone_attach(MK, "R_Arm_Bottom", PLUGH, (0, -0.06, 0.02))
# v2 frosting: cream patches + a cherry on JJ's face (replaces the textured smear)
_cream = flat_mat("frosting", srgb("fbf3e6")); _cherry = flat_mat("cherry", srgb("d81f2a"), emit=0.2)
SMEAR = [] if MOCK else [JJ._headbox("JJ_frost" + n, c_, sz, m_) for n, c_, sz, m_ in (
    ("F", (0.02, -0.266, 1.84), (0.26, 0.012, 0.07), _cream), ("R", (-0.15, -0.266, 1.57), (0.13, 0.012, 0.1), _cream),
    ("L", (0.16, -0.266, 1.6), (0.11, 0.012, 0.08), _cream), ("N", (0.04, -0.267, 1.66), (0.08, 0.012, 0.06), _cream),
    ("C", (0.08, -0.272, 1.885), (0.05, 0.02, 0.05), _cherry))]
for o in SMEAR: o.scale = (0.001, 0.001, 0.001); o.hide_render = True
def shot2(name, f0, f1, path, lens=30, fstop=None, shake=(), punch=False):
    L = lens
    if punch: L = [(f0, lens*0.72), (f0 + 3, lens*1.07), (f0 + 6, lens)]
    shot(name, f0, f1, path, lens=L, fstop=fstop, shake=shake)
def dolly(a_loc, a_tgt, b_loc=None, b_tgt=None):
    b_loc = b_loc or a_loc; b_tgt = b_tgt or a_tgt
    def p(f, _a=a_loc, _b=b_loc, _ta=a_tgt, _tb=b_tgt):
        return None
    return (a_loc, a_tgt, b_loc, b_tgt)
def SHOT(name, f0, f1, a_loc, a_tgt, b_loc=None, b_tgt=None, **kw):
    b_loc = b_loc or a_loc; b_tgt = b_tgt or a_tgt
    shot2(name, f0, f1, PK([(f0, a_loc, a_tgt), (f1, b_loc, b_tgt)]), **kw)
HEADF = {}
def head_frame(c, fr):
    k = (c.name, fr)
    if k not in HEADF:
        sc.frame_set(fr)
        if MOCK:
            Mw = c.root.matrix_world; hc = Mw @ Vector((0, 0, 1.71)); fw = (Mw.to_3x3() @ Vector((0, -1, 0))).normalized()
        else:
            M = c.arm.matrix_world @ c.P["head"].matrix; R3 = M.to_3x3().normalized()
            up = R3.col[1].normalized(); ax, sg = c.fwd_axis; fw = (R3.col[ax]*sg).normalized(); hc = M.translation + up*0.244
        HEADF[k] = (Vector(hc), Vector(fw))
    return HEADF[k]
def CU(name, f0, f1, c, fr, dist=1.45, side=0.0, up=0.05, lens=40, push=0.12, punch=True, shake=0.03, fstop=4.0, tz=-0.04, follow=False):
    """close-up in front of c's face (evaluated at frame fr, or every frame if follow), side = degrees around the head"""
    dist = dist*1.3; lens = lens*0.92                     # QA: CUs a bit looser so the whole head + shoulders read
    def p(f):
        h, fw = head_frame(c, f if follow else fr)
        fwh = Vector((fw.x, fw.y, 0)); fwh = fwh.normalized() if fwh.length > 1e-3 else Vector((0, -1, 0))
        a = math.radians(side); d = Vector((fwh.x*math.cos(a) - fwh.y*math.sin(a), fwh.x*math.sin(a) + fwh.y*math.cos(a), 0))
        t = (f - f0)/max(1, f1 - f0); dd = dist*(1 - push*ease(t))
        loc = h + d*dd + Vector((0, 0, up)); return (tuple(loc), (h.x, h.y, h.z + tz))
    shot2(name, f0, f1, p, lens=lens, fstop=fstop, shake=[(f0, f0 + 9, shake)] if (punch and shake) else (), punch=punch)

# ================= positions =================
JC = (-0.55, 0.75); GC = (0.75, 1.0)            # cake gag: JJ + girl by the big tree
BUMP_P = (-1.9, 0.3)
SLED_Y = 0.3
GT = (1.9, 2.25); YGT = face_yaw(GT, TREE)
YGT_C = YGT - 140                                # decorating, cheated toward the -Y cameras
SM0 = (-4.0, -1.0); DV = (0.876, 0.483); YD = face_yaw((0, 0), DV)   # snowman sled + pull direction (toward the girl)
J4 = (-2.75, -1.55)
ROCK_P = add(SM0, DV, 3.6)
JL = (3.05, 0.2); PLUG_P = (6.0, -0.35); MLP = (5.35, -0.95)
TB = (-4.4, -1.5)
JBN = (BENCH[0] - 0.35, BENCH[1] - 0.05)
JH = (-0.62, HEART_Y - 2.1); GH = (0.62, HEART_Y - 2.1)

# ---------- reusable cake gag: Mikey 'delivers' the cake on a sled, hits the bump, cake flies into JJ's face ----------
def cake_gag(FI, girl_turn=True, pre=50, cake_show=True):
    FS = FI - 12                                    # sled hits the bump
    s_stop = (BUMP_P[0] - 0.7 - 0.92, SLED_Y)
    v = 0.21
    f_start = FS - pre
    for f in range(f_start, FS + 1):
        x = s_stop[0] - v*(FS - f)
        key(SLED, f, loc=(x, SLED_Y, 0), rot=(0, 0, R(90)))
    for f in range(FS + 1, FS + 9):                # sled kicks up and settles
        t = (f - FS)/8
        key(SLED, f, loc=(s_stop[0] + 0.25*t, SLED_Y, 0.18*math.sin(math.pi*t)), rot=(R(-18*math.sin(math.pi*t)), 0, R(90)))
    key(SLED, FS + 40, loc=(s_stop[0] + 0.25, SLED_Y, 0), rot=(0, 0, R(90)))
    show_tree(SLED, f_start, FS + 40)
    # Mikey rides with the cake
    K(MK, f_start, "hold", loc=(s_stop[0] - v*pre, SLED_Y, 0.38 + SIT_Z), yaw=90, pose="sled_cake", pitch=0, roll=0)
    K(MK, FS, "lin", loc=(s_stop[0], SLED_Y, 0.38 + SIT_Z), yaw=90, pose="sled_cake")
    face(MK, "joy", f_start); face(MK, "shock", FS - 3)
    if cake_show: show(CAKE_M, f_start, FS)
    # launch: Mikey flips over the bump and faceplants
    land = (s_stop[0] + 2.0, SLED_Y - 1.05)
    K(MK, FS + 3, "snap", loc=(s_stop[0] + 0.5, SLED_Y - 0.2, 0.9), pose="fly", pitch=40)
    K(MK, FS + 10, "in", loc=(land[0], land[1], 0.13), pose="sprawl", pitch=90, yaw=100)
    K(MK, FS + 12, "snap", sq=0.85); K(MK, FS + 15, "back", sq=1.0)
    face(MK, "hurt", FS + 10)
    puff(FS, (BUMP_P[0], BUMP_P[1], 0.3), 1.0, seed=FS); puff(FS + 10, (land[0] - 0.8, land[1], 0.1), 0.9, seed=FS + 1)
    # JJ: shy with the girl, turns at the shout, gets the cake in the face
    yJ0 = cheat(JC, GC, (-3.4, -3.9), 50); yJ1 = face_yaw(JC, (-3.6, -1.9))
    K(JJ, FI - 60, "hold", loc=(JC[0], JC[1], 0), yaw=yJ0, pose="love"); face(JJ, "shy", FI - 60); blush(JJ, FI - 60, FI - 1)
    sway(JJ, FI - 60, FI - 17, period=30, deg=4)
    K(JJ, FI - 16, "smooth", yaw=yJ0, pose="love")
    TURN(JJ, FI - 15, yJ1, n=4, pose="shock"); face(JJ, "shock", FI - 13)
    HOLD(JJ, FI - 10)
    hit = Vector((JC[0], JC[1], 0)) + fwd(yJ1)*0.33 + Vector((0, 0, 1.70))
    K(JJ, FI, "smooth", pose="shock")
    K(JJ, FI + 3, "snap", loc=add(JC, fwd2(yJ1), -0.25), hn=-22, lean=-18, rarm=(60, 80), larm=(60, 80), relb=20, lelb=20, sq=0.94)
    K(JJ, FI + 9, "back", loc=add(JC, fwd2(yJ1), -0.3), hn=-6, lean=-6, sq=1.0)
    K(JJ, FI + 16, "smooth", hn=0, lean=0)
    face(JJ, "hurt", FI); face(JJ, "shock", FI + 12)
    tremble(JJ, FI + 16, FI + 30, 1.0)
    jjhit = Vector((JC[0], JC[1], 0)) + Vector((*fwd2(yJ1), 0))*(-0.25) + fwd(yJ1)*0.33 + Vector((0, 0, 1.68))
    # flying cake
    p0 = Vector((s_stop[0] + 0.5, SLED_Y, 1.0))
    for f in range(FS, FI + 1):
        t = (f - FS)/(FI - FS)
        p = p0.lerp(hit, t) + Vector((0, 0, 0.9*4*t*(1 - t)))
        key(CAKE_F, f, loc=tuple(p), rot=(R(-90*t), R(360*t), R(yJ1)))
    for f in range(FI + 1, FI + 4):
        hp = hit.lerp(jjhit, (f - FI)/3); key(CAKE_F, f, loc=tuple(hp), rot=(R(-90), 0, R(yJ1)), scale=(1.0, 1.0, 0.7))
    key(CAKE_F, FI + 9, loc=tuple(jjhit), rot=(R(-90), 0, R(yJ1)), scale=(0.95, 0.95, 0.8))
    for f in range(FI + 10, FI + 20):                  # slides down and drops off
        t = (f - FI - 10)/9
        key(CAKE_F, f, loc=tuple(jjhit + Vector((0, 0, -0.35*t - 1.0*t*t)) + fwd(yJ1)*0.12*t), rot=(R(-90 + 60*t), R(20*t), R(yJ1)), scale=1.0)
    key(CAKE_F, FI + 44, loc=tuple(jjhit + Vector((0, 0, -1.43)) + fwd(yJ1)*0.12), rot=(R(-30), R(20), R(yJ1)))
    show(CAKE_F, FS, FI + 44)
    particles(FI, tuple(hit), n=16, up=(1.5, 3.2), spread=1.2, size=0.08, mat=crumb_m, life=20, floor=0.0, seed=FI + 9)
    smear(FI + 10, FI + 110)
    # girl
    yG = cheat(GC, JC, (-3.4, -3.9), 45)
    K(GL, FI - 60, "hold", loc=(GC[0], GC[1], 0), yaw=yG, pose="love"); face(GL, "happy", FI - 60); blush(GL, FI - 60, FI - 2)
    blinks(GL, FI - 60, FI - 4, seed=FI)
    if girl_turn:
        TURN(GL, FI - 13, face_yaw(GC, (-3.0, -1.0)), n=4)
    ACT(GL, FI + 1, 5, pose="hands_mouth", lean=-8); face(GL, "shock", FI + 2)
    return dict(FS=FS, land=land, yJ1=yJ1, f_start=f_start)

# ======================= S1 HOOK 1-100 =======================
FIH = 36
gH = cake_gag(FIH)
SHOT("01a_hook_wide", 1, 31, (-2.9, -3.1, 1.4), (-1.0, 0.6, 1.1), (-2.7, -2.9, 1.4), (-0.9, 0.6, 1.15), lens=26)
CU("01b_hook_cu", 32, 100, JJ, FIH + 14, dist=1.6, side=20, lens=36, push=0.16, punch=False, shake=0)
for (a, b, am) in ((FIH, FIH + 8, 0.06),): SHOTS[-1]["shake"] = [(a, b, am)]
SHOTS[-1]["lens"] = [(32, 31), (FIH, 31), (FIH + 3, 40), (FIH + 6, 36), (FIH + 16, 36), (FIH + 19, 45), (FIH + 22, 42)]   # punch on impact + on the freeze
K(JJ, FIH + 30, "smooth"); HOLD(JJ, FIH + 30, 34)
off(MK, 70)

# ======================= S2 CHRISTMAS EVE 101-148 =======================
off(JJ, 101); off(MK, 101)
K(JJ, 101, "hold", loc=(-6.5, -8.0, 0), yaw=face_yaw((-6.5, -8.0), (-1.8, -1.6)), pose="idle")
K(MK, 101, "hold", loc=(-7.6, -8.3, 0), yaw=face_yaw((-7.6, -8.3), (-3.0, -1.9)), pose="idle")
MOVE(JJ, 101, 172, (-1.8, -1.9)); steps(JJ, 101, 172)
MOVE(MK, 101, 172, (-3.0, -2.2)); steps(MK, 101, 172)
face(JJ, "happy", 101); face(MK, "happy", 101)
K(GL, 101, "hold", loc=(GT[0], GT[1], 0), yaw=YGT_C, pose="idle", ra0=150, ra1=-20, relb=20)
hammer(GL, 101, 230, period=12, arm="r", amp=-30)
face(GL, "happy", 101); blinks(GL, 101, 230, seed=8)
SHOT("02_drone", 101, 148, (2.0, -26.0, 12.5), (0.0, 4.0, 3.0), (1.4, -19.0, 8.5), (0.0, 3.5, 2.4), lens=28)

# ======================= S3 CRUSH 149-366 =======================
# 3a JJ & Mikey walk in, JJ stops, head snaps to the girl
JA = (-1.8, -1.9); MA = (-3.0, -2.2)
K(JJ, 173, "back", loc=JA, sq=1.0)
TURN(JJ, 176, face_yaw(JA, GT), n=4, pose="idle"); face(JJ, "shock", 178); look(JJ, 176, 0, -0.15)
K(MK, 173, "back", loc=MA)
SHOT("03a_walk_stop", 149, 184, (0.9, 1.9, 1.6), (-3.0, -3.4, 1.3), (0.6, 1.6, 1.6), (-2.5, -2.2, 1.35), lens=30)
# 3b girl turns from the tree, smiles, waves
TURN(GL, 190, face_yaw(GT, JA) + 15, n=5, pose="idle"); face(GL, "happy", 192)
K(GL, 197, "back", ra0=150, ra1=-28, relb=30); wave_layer(GL, 198, 226, period=8)
K(GL, 228, "snap", pose="love"); face(GL, "giggle", 224); blush(GL, 200, 300)
SHOT("03b_girl_wave", 185, 232, (0.4, -1.2, 1.85), (1.9, 2.2, 1.75), (0.55, -0.7, 1.85), (1.9, 2.2, 1.75), lens=36, fstop=5.6)
# 3c JJ melts: love face, blush, hearts
face(JJ, "love", 233); blush(JJ, 233, 330)
ACT(JJ, 233, 6, pose="love", sq=0.9); sway(JJ, 240, 280, period=28, deg=6)
hearts(236, (JA[0], JA[1] - 0.3, 2.1), n=8, life=40, seed=1)
CU("03c_jj_love", 233, 280, JJ, 250, dist=1.35, side=10, lens=40, push=0.14)
# 3d Mikey sees it, grins: thumbs up "I'll help!"
K(JJ, 281, "smooth"); HOLD(JJ, 281, 12)
TURN(JJ, 296, cheat(JA, MA, (0.6, -3.4), 35), n=4); face(JJ, "neutral", 298)
TURN(MK, 281, face_yaw(MA, JA) - 20, n=4); face(MK, "smug", 283)
ACT(MK, 290, 6, pose="thumbs", sq=0.9); face(MK, "joy", 292); bob(MK, 298, 318, period=8, amp=0.06)
SHOT("03d_mikey_help", 281, 318, (0.6, -3.4, 1.6), (-2.4, -2.0, 1.4), (0.45, -3.25, 1.6), (-2.4, -2.0, 1.4), lens=30)
# 3e JJ: idea!
TURN(JJ, 319, face_yaw(JA, (-2.3, -5.0)), n=4, pose="idle"); face(JJ, "neutral", 319)
ACT(JJ, 326, 5, pose="idea", sq=0.88); face(JJ, "determined", 328)
CU("03e_jj_idea", 319, 356, JJ, 334, dist=1.5, side=-6, lens=38, push=0.1)
HOLD(MK, 319)

# ======================= S4 SNOWMAN 357-576 =======================
YS = YD                                            # sled faces the pull direction
key(SLED2, 357, loc=(SM0[0], SM0[1], 0), rot=(0, 0, R(YS)))
show_tree(SLED2, 357, 500); show(ROCK, 357, 576); ROCK.location = (ROCK_P[0], ROCK_P[1], 0.375)
for o in (ROPE,): show(o, 430, 482)
BT = [360, 368, 376]
for i, o in enumerate(SM_BLOCKS[:3]):
    popin(o, BT[i]); puff(BT[i], (SM0[0], SM0[1], 0.4 + 0.7*i + 0.4), 0.4, seed=BT[i])
hat = SM_BLOCKS[3]
key(hat, 383, scale=(0.001, 0.001, 0.001)); key(hat, 384, scale=(0.35, 0.35, 0.16)); key(hat, 386, scale=(1.18, 1.18, 0.53)); key(hat, 388, scale=(1, 1, 0.45))
for o in SM_FACE: popin(o, 390)
sparkle(392, (SM0[0], SM0[1], 2.4), n=14, seed=3)
yJ4 = cheat(J4, SM0, (-0.9, -4.9), 45)
off(GL, 357); K(GL, 357, "hold", loc=(GT[0], GT[1], 0), yaw=YGT_C, pose="idle", ra0=130, ra1=-20, relb=35)
hammer(GL, 357, 470, period=12, arm="r", amp=-25)
K(JJ, 357, "hold", loc=J4, yaw=yJ4, pose="reach"); face(JJ, "happy", 357)
hammer(JJ, 357, 390, period=8, arm="b", amp=30)
ACT(JJ, 394, 5, pose="hips", sq=0.9); face(JJ, "joy", 396); bob(JJ, 400, 414, period=7, amp=0.05)
off(MK, 357)
SHOT("04a_build", 357, 414, (-0.9, -4.9, 1.55), (-3.4, -1.0, 1.25), (-1.1, -4.5, 1.55), (-3.4, -1.0, 1.3), lens=30)
# 4b Mikey runs in: "I'll take it to her!"  (thumbs up), grabs the rope
MR0 = add(SM0, DV, 2.0)
K(MK, 414, "hold", loc=(-6.0, 0.4, 0), yaw=face_yaw((-6.0, 0.4), MR0), pose="idle", pitch=0, roll=0)
MOVE(MK, 415, 431, MR0, ease="lin"); steps(MK, 415, 431, run=True)
K(MK, 433, "back", yaw=cheat(MR0, J4, (-2.2, -5.0), 40))
ACT(MK, 434, 5, pose="thumbs", sq=0.9); face(MK, "joy", 434)
TURN(JJ, 418, cheat(J4, MR0, (-2.2, -5.0), 50), n=4, pose="idle"); face(JJ, "neutral", 420)
ACT(JJ, 438, 5, pose="shock"); face(JJ, "shock", 440)
TURN(MK, 444, YD, n=4, pose="pull")
SHOT("04b_mikey_takes", 415, 450, (-2.2, -5.0, 1.5), (-2.9, -0.8, 1.2), (-2.3, -4.6, 1.5), (-2.8, -0.8, 1.25), lens=30)
# 4c pull: Mikey sprints toward the girl, hops the rock, the sled slams into it, snowman launches
FH = 476
M_hit = add(SM0, DV, 4.725)
K(MK, 450, "smooth", loc=MR0)
MOVE(MK, 451, FH, M_hit, yaw=YD, ease="in", pose="pull"); steps(MK, 451, FH, run=True, arms=False)
face(MK, "joy", 450)
fhop = 451 + int((FH - 451)*0.78)
layer(MK, fhop - 5, fhop + 5, lambda f, st: st.__setitem__("z", st["z"] + 0.45*math.sin(math.pi*(f - fhop + 5)/10)))
for f in range(451, FH + 1):
    st = tl(MK).state(f); m = (st["x"], st["y"])
    sp = add(m, DV, -2.42)
    key(SLED2, f, loc=(max(SM0[0], sp[0]) if sp[0] > SM0[0] else SM0[0], sp[1] if sp[0] > SM0[0] else SM0[1], 0), rot=(0, 0, R(YS)))
key(SLED2, FH + 1, loc=(add(SM0, DV, 2.305)[0], add(SM0, DV, 2.305)[1], 0), rot=(R(10), 0, R(YS)))
key(SLED2, FH + 6, loc=(add(SM0, DV, 2.305)[0], add(SM0, DV, 2.305)[1], 0), rot=(0, 0, R(YS)))
for f in range(430, 483):                                   # rope from Mikey's hand to the sled tip
    st = tl(MK).state(f); hand = Vector((st["x"], st["y"], 0)) - Vector((DV[0], DV[1], 0))*0.15 + Vector((0, 0, 0.9))
    if f <= 450: sp = (SM0[0], SM0[1])
    elif f <= FH:
        sp = add((st["x"], st["y"]), DV, -2.42); sp = sp if sp[0] > SM0[0] else SM0
    else: sp = add(SM0, DV, 2.305)
    tip = Vector((sp[0], sp[1], 0)) + Vector((DV[0], DV[1], 0))*0.92 + Vector((0, 0, 0.3))
    if f > FH: hand = tip + Vector((DV[0], DV[1], 0))*1.0 + Vector((0, 0, -0.25))
    mid_ = (hand + tip)/2; dv = hand - tip; L = max(0.05, dv.length)
    key(ROPE, f, loc=tuple(mid_), rot=(0, -math.atan2(dv.z, math.hypot(dv.x, dv.y)), math.atan2(dv.y, dv.x)), scale=(L, 1, 1))
# Mikey: rope yank -> faceplant
MF = add(SM0, DV, 5.2)
K(MK, FH + 2, "snap", loc=add(M_hit, DV, 0.2), pose="fly", pitch=35)
K(MK, FH + 9, "in", loc=(MF[0], MF[1], 0.13), pose="sprawl", pitch=90, yaw=YD)
K(MK, FH + 11, "snap", sq=0.85); K(MK, FH + 14, "back", sq=1.0); face(MK, "hurt", FH + 2)
puff(FH + 9, (MF[0] + DV[0]*0.9, MF[1] + DV[1]*0.9, 0.1), 0.8, seed=FH + 3)
# snowman: hide the sled copy, loose blocks fly toward the girl and smash in front of her
LSM = add(SM0, DV, 6.0); LSM = (LSM[0] - 0.3, LSM[1] + 0.25)
FL = FH + 16
for o in SM_ALL: key(o, FH, hide=False); key(o, FH + 1, hide=True)
s0w = add(SM0, DV, 2.305)
rrs = random.Random(5)
for i, o in enumerate(SM_FLY):
    z0 = 0.38 + 0.35 + 0.7*i + (0.0 if i < 3 else -0.12)
    p0 = Vector((s0w[0], s0w[1], z0)); p1 = Vector((LSM[0] + rrs.uniform(-0.3, 0.3), LSM[1] + rrs.uniform(-0.2, 0.2), 0.35))
    sc_ = (1, 1, 0.45) if i == 3 else (1, 1, 1)
    for f in range(FH + 1, FL + 1):
        t = (f - FH - 1)/(FL - FH - 1); p = p0.lerp(p1, t) + Vector((0, 0, (2.2 + 0.4*i)*4*t*(1 - t)))
        key(o, f, loc=tuple(p), rot=(t*(4 + i), t*(2 + i), R(YS)), scale=sc_)
    show(o, FH + 1, FL)
puff(FL, (LSM[0], LSM[1], 0.4), 1.3, seed=FL)
particles(FL, (LSM[0], LSM[1], 0.5), n=18, up=(3.0, 5.0), spread=1.3, size=0.12, mat=splash_m, life=24, seed=FL + 3)
particles(FL, (LSM[0], LSM[1], 0.5), n=8, up=(2.0, 4.0), spread=1.6, size=0.16, mat=blockmat("pink_wool.png", os.path.join(T, "pink_wool.png")), life=22, seed=FL + 4)
# girl turns at the noise, gets blasted with snow
TURN(GL, FH - 2, face_yaw(GT, (0.0, -3.5)), n=4, pose="idle"); face(GL, "neutral", FH)
ACT(GL, FL - 1, 4, pose="shock", sq=0.9, antic=0.0); face(GL, "shock", FL + 1)
popin(SNOWHAT, FL + 3); show(SNOWHAT, FL + 3, 576)
tremble(GL, FL + 4, FL + 20, 1.2)
SHOT("04c_pull_crash", 451, FH + 6, (3.0, -1.9, 1.5), (-1.5, 0.3, 0.9), (3.1, -1.7, 1.5), (-1.0, 0.4, 0.95), lens=24, shake=[(FH, FH + 6, 0.05)])
CU("04d_girl_snow", FH + 7, FH + 40, GL, FL + 10, dist=2.2, side=-10, up=0.0, lens=30, push=0.08, punch=True, shake=0.05, fstop=None, tz=-0.15)
# JJ reaction CU
F4R = FH + 41
K(JJ, 450, "smooth"); TURN(JJ, 452, face_yaw(J4, LSM) - 35, n=4, pose="idle")
ACT(JJ, FL, 4, pose="hands_mouth", sq=0.9); face(JJ, "shock", FL + 1)
CU("04e_jj_horror", F4R, F4R + 31, JJ, F4R + 10, dist=1.35, side=12, lens=40, push=0.1)
# Mikey sits up, sheepish
F4M = F4R + 32
K(MK, F4M - 8, "smooth"); K(MK, F4M - 2, "back", loc=(MF[0], MF[1], 0.0), pitch=0, yaw=face_yaw(MF, (MF[0] + 0.5, MF[1] - 4.0)), pose="scratch")
face(MK, "oops", F4M - 2); tremble(MK, F4M + 4, F4M + 18, 0.6)
CU("04f_mikey_oops", F4M, F4M + 27, MK, F4M + 10, dist=1.6, side=0, lens=38, push=0.08)
E4 = F4M + 27

# ======================= S5 LIGHTS =======================
S5 = E4 + 1
off(GL, S5); off(MK, S5)
yJL = face_yaw(JL, (4.6, -3.8))
K(JJ, S5, "hold", loc=JL, yaw=yJL, pose="reach", ra1=-30, la1=-30, pitch=0, roll=0); face(JJ, "happy", S5)
hammer(JJ, S5, S5 + 32, period=7, arm="b", amp=26)
for i, b in enumerate(LT_BULBS):
    f = S5 + 3 + int(i*28/len(LT_BULBS)); show(b, f); popin(b, f, 1.0)
for b in LT_BULBS: pass
sparkle(S5 + 34, (LT[0], LT[1], 2.4), n=14, seed=9)
ACT(JJ, S5 + 34, 5, pose="cheer", sq=0.9); face(JJ, "joy", S5 + 36); bob(JJ, S5 + 40, S5 + 52, period=6, amp=0.05)
SHOT("05a_lights", S5, S5 + 51, (4.5, -3.7, 1.6), (3.7, 0.4, 1.4), (4.4, -3.3, 1.65), (3.7, 0.4, 1.45), lens=30)
# 5b Mikey runs in with a giant extra string: "MORE LIGHTS!" throws it on the tree
S5b = S5 + 52
K(MK, S5b, "hold", loc=(8.0, -1.5, 0), yaw=face_yaw((8.0, -1.5), MLP), pose="carry", pitch=0, roll=0); face(MK, "joy", S5b)
MOVE(MK, S5b + 1, S5b + 12, MLP, ease="lin", pose="carry"); steps(MK, S5b + 1, S5b + 12, run=True, arms=False)
K(MK, S5b + 14, "back", yaw=cheat(MLP, LT, (4.6, -4.6), 45))
ACT(MK, S5b + 16, 5, pose="cheer", sq=0.88)
for i, b in enumerate(GARL_TREE):
    f = S5b + 19 + i//2; show(b, f, None); popin(b, f, 1.0)
TURN(JJ, S5b + 20, face_yaw(JL, MLP) - 25, n=4, pose="idle"); face(JJ, "shock", S5b + 22)
ACT(JJ, S5b + 26, 5, pose="shock"); 
K(MK, S5b + 30, "smooth"); TURN(MK, S5b + 30, face_yaw(MLP, (4.5, -4.2)), n=4, pose="thumbs"); face(MK, "joy", S5b + 30)
show_tree(PLUG, S5, S5 + 236); PLUG.location = (PLUG_P[0], PLUG_P[1], 0.275)
show(PCABLE, S5, S5 + 236); PCABLE.location = ((PLUG_P[0] + LT[0])/2, (PLUG_P[1] + LT[1])/2, 0.04)
PCABLE.scale = (math.hypot(PLUG_P[0] - LT[0], PLUG_P[1] - LT[1]), 1, 1); PCABLE.rotation_euler = (0, 0, math.atan2(PLUG_P[1] - LT[1], PLUG_P[0] - LT[0]))
SHOT("05b_more_lights", S5b, S5b + 41, (4.6, -4.4, 1.6), (4.5, 0.0, 1.45), (4.6, -4.1, 1.6), (4.5, 0.0, 1.5), lens=26)
# 5c plug in: lights blaze, overload, BOOM, garland drops onto JJ, Mikey blown onto his butt
S5c = S5b + 42
FB = S5c + 26
show(PLUGH, S5b, FB + 30)
K(MK, S5c, "smooth"); TURN(MK, S5c, cheat(MLP, PLUG_P, (4.5, -4.5), 45), n=4, pose="idle", ra0=150, ra1=-10, relb=20)
face(MK, "determined", S5c + 2)
ACT(MK, S5c + 8, 5, ra0=60, relb=10, lean=25, antic=0.35); face(MK, "joy", S5c + 13)
for m in list(LBULB_M.values()) + list(BIGB_M.values()):
    b = m.node_tree.nodes["Principled BSDF"]; sock = b.inputs["Emission Strength"]
    for f, en in ((S5c + 12, 6.0), (S5c + 16, 11.0), (S5c + 18, 7.0), (S5c + 21, 15.0), (S5c + 23, 9.0), (FB - 1, 18.0), (FB, 0.0)):
        sock.default_value = en; sock.keyframe_insert("default_value", frame=f)
for f in range(S5c + 14, FB + 1, 2):                      # the little tree trembles
    pass
ALLB = LT_BULBS + GARL_TREE
for b in ALLB:
    key(b, FB - 1, scale=1.0); key(b, FB + 1, scale=1.7); key(b, FB + 2, hide=False); key(b, FB + 3, hide=True)
for k in range(4): sparkle(FB + k, (LT[0] + random.uniform(-0.8, 0.8), LT[1] + random.uniform(-0.8, 0.8), 1.0 + k*0.8), n=10, seed=FB + k, up=(2.5, 5.0), spread=2.0)
puff(FB, (LT[0], LT[1], 1.6), 1.6, seed=FB)
particles(FB, (LT[0], LT[1], 2.0), n=18, up=(2.0, 4.0), spread=1.6, size=0.2, mat=smoke_m, life=26, g=-1.5, seed=FB + 7, shrink=True, floor=-99)
# garland falls from the tree top onto JJ's shoulders
gtop = Vector((LT[0], LT[1], 4.2)); st = tl(JJ).state(FB)
for f in range(FB + 1, FB + 13):
    t = (f - FB - 1)/11; p = gtop.lerp(Vector((JL[0], JL[1], 1.35)), t) + Vector((0, 0, 0.8*4*t*(1 - t)))
    key(GARL_F, f, loc=tuple(p), rot=(R(30*(1 - t)), R(20*(1 - t)), R(yJL)))
key(GARL_F, FB + 14, loc=(JL[0], JL[1], 1.28), rot=(R(-8), R(6), R(yJL))); key(GARL_F, FB + 17, loc=(JL[0], JL[1], 1.33), rot=(R(-8), R(6), R(yJL)))
show_tree(GARL_F, FB + 1, FB + 116)
for m in BIGB_M.values(): pass
K(JJ, FB, "smooth"); ACT(JJ, FB + 1, 4, pose="shock", antic=0.0, sq=0.85); face(JJ, "shock", FB + 1)
K(JJ, FB + 13, "snap", pose="tangled", sq=0.88); K(JJ, FB + 17, "back", sq=1.0); face(JJ, "hurt", FB + 13)
tremble(JJ, FB + 18, FB + 40, 0.8)
particles(FB + 14, (JL[0], JL[1], 2.1), n=12, up=(0.6, 1.4), spread=0.4, size=0.13, mat=smoke_m, life=30, g=-0.8, seed=FB + 11, shrink=True, floor=-99)
K(MK, FB, "smooth"); K(MK, FB + 4, "snap", loc=(MLP[0] + 0.5, MLP[1] - 0.3, 0.3), pose="fly", lean=-20)
K(MK, FB + 9, "in", loc=(MLP[0] + 0.7, MLP[1] - 0.4, SIT_Z + 0.02), pose="sled", lean=-10); K(MK, FB + 11, "snap", sq=0.85); K(MK, FB + 14, "back", sq=1.0)
face(MK, "shock", FB + 1)
SHOT("05c_boom", S5c, FB + 16, (4.5, -4.5, 1.65), (4.5, 0.0, 1.5), (4.5, -4.3, 1.65), (4.4, 0.0, 1.4), lens=24, shake=[(FB, FB + 10, 0.08)])
F5R = FB + 17
face(JJ, "angry", F5R + 10)
CU("05d_jj_tangled", F5R, F5R + 35, JJ, F5R + 12, dist=1.5, side=8, lens=36, push=0.1)
F5M = F5R + 36
K(MK, F5M - 4, "smooth"); ACT(MK, F5M - 2, 5, rarm=(140, 10), relb=120, antic=0.1); face(MK, "oops", F5M)
CU("05e_mikey_oops", F5M, F5M + 27, MK, F5M + 10, dist=1.55, side=-12, lens=36, push=0.08)
F5G = F5M + 28
K(JJ, F5G - 2, "smooth"); TURN(JJ, F5G + 1, face_yaw(JL, MLP) - 30, n=4, pose="fists"); face(JJ, "angry", F5G + 3)
K(MK, F5G - 2, "smooth"); ACT(MK, F5G + 4, 6, loc=(MLP[0] + 0.7, MLP[1] - 0.4, 0), pose="shrug", yaw=cheat((MLP[0] + 0.7, MLP[1] - 0.4), JL, (4.5, -5.0), 45), antic=0.1); face(MK, "oops", F5G + 6)
SHOT("05f_glare", F5G, F5G + 35, (4.5, -5.0, 1.6), (4.5, -0.5, 1.45), (4.5, -4.7, 1.6), (4.5, -0.5, 1.45), lens=28)
E5 = F5G + 35
for b in ALLB: pass

# ======================= S6 CAKE =======================
S6 = E5 + 1
off(MK, S6); off(GL, S6)
for o in (GARL_F,): pass
TABLE.location = (TB[0], TB[1], 0.425); show(TABLE, S6, S6 + 140)
JT = (TB[0] + 0.75, TB[1] - 0.55)
CAM6 = (-1.9, 0.9, 1.6)
K(JJ, S6, "hold", loc=JT, yaw=cheat(JT, TB, CAM6, 55), pose="hold_cake", pitch=0, roll=0); face(JJ, "happy", S6)
show(CAKE_H, S6, S6 + 5); CAKE_H.hide_render = False
CAKE_H.parent = JJ.root; CAKE_H.location = (0, -0.5, 1.08)
ACT(JJ, S6 + 4, 5, pose="reach", lean=10)
CAKE_T.location = (TB[0], TB[1], 0.85 + 0.15); show(CAKE_T, S6 + 6, S6 + 77)
K(JJ, S6 + 12, "snap", pose="scratch", lean=0); face(JJ, "shy", S6 + 12)
TURN(JJ, S6 + 22, face_yaw(JT, JC), n=4, pose="idle")
MOVE(JJ, S6 + 26, S6 + 70, JC); steps(JJ, S6 + 26, S6 + 70)
SHOT("06a_cake_table", S6, S6 + 47, CAM6, (-4.0, -1.8, 1.15), (-2.0, 0.7, 1.6), (-3.6, -1.6, 1.2), lens=28)
# 6b Mikey finds the forgotten cake
S6b = S6 + 48
MT = (TB[0] - 0.8, TB[1] - 0.5)
K(MK, S6b, "hold", loc=(-7.5, -3.0, 0), yaw=face_yaw((-7.5, -3.0), MT), pose="idle", pitch=0, roll=0); face(MK, "happy", S6b)
MOVE(MK, S6b + 1, S6b + 12, MT); steps(MK, S6b + 1, S6b + 12, run=True)
CAM6b = (-2.7, 0.3, 1.6)
K(MK, S6b + 13, "back", yaw=cheat(MT, TB, CAM6b, 45))
face(MK, "shock", S6b + 15); ACT(MK, S6b + 15, 4, pose="shock", sq=0.9)
TURN(MK, S6b + 24, cheat(MT, JC, CAM6b, 30), n=4); look(MK, S6b + 24, 0, 0.2)
K(MK, S6b + 30, "snap", pose="carry")
SHOT("06b_mikey_finds", S6b, S6b + 37, CAM6b, (-5.0, -2.0, 1.3), (-2.85, 0.1, 1.6), (-4.9, -1.9, 1.35), lens=30)
S6c = S6b + 38
face(MK, "joy", S6c); bob(MK, S6c, S6c + 28, period=8, amp=0.05)
CU("06c_mikey_deliver", S6c, S6c + 29, MK, S6c + 10, dist=1.7, side=-5, lens=34, push=0.06)
# 6d sled ride (front, low) -> 6e impact (same staging as the hook)
FI2 = S6c + 30 + 30 + 12 + 6
gC = cake_gag(FI2, pre=36, cake_show=False)
show(CAKE_M, S6b + 30, FI2 - 12)
off(JJ, S6 + 71) if False else None
SHOT("06d_sled_ride", S6c + 30, S6c + 59, (-6.0, -1.7, 0.9), (-9.0, 0.4, 0.75), (-4.6, -1.6, 0.95), (-6.0, 0.4, 0.8), lens=26)
SHOT("06e_cake_wide", S6c + 60, FI2 - 4, (-3.4, -3.9, 1.45), (-1.0, 0.6, 1.05), (-3.2, -3.7, 1.45), (-0.9, 0.6, 1.1), lens=26)
CU("06f_cake_cu", FI2 - 3, FI2 + 40, JJ, FI2 + 14, dist=1.6, side=20, lens=38, push=0.12, punch=False, shake=0)
SHOTS[-1]["shake"] = [(FI2, FI2 + 8, 0.06)]; SHOTS[-1]["lens"] = [(FI2 - 3, 33), (FI2, 33), (FI2 + 3, 42), (FI2 + 6, 38), (FI2 + 16, 38), (FI2 + 19, 47), (FI2 + 22, 44)]
K(JJ, FI2 + 30, "smooth"); HOLD(JJ, FI2 + 30, 30)
F6G = FI2 + 41
CU("06g_girl_shock", F6G, F6G + 29, GL, F6G + 8, dist=1.6, side=12, lens=36, push=0.06, punch=True, shake=0.02)
F6L = F6G + 30
TURN(GL, F6L + 2, face_yaw(GC, (2.9, -1.6)), n=5, pose="idle", hn=10); face(GL, "sad", F6L + 3)
MOVE(GL, F6L + 9, F6L + 36, (2.9, -1.6), yaw=face_yaw(GC, (2.9, -1.6))); steps(GL, F6L + 9, F6L + 36)
K(JJ, F6L, "smooth"); ACT(JJ, F6L + 12, 6, pose="reach", larm=(10, 6), lelb=20, ra0=75, antic=0.1); face(JJ, "sad", F6L + 10)
SHOT("06h_girl_leaves", F6L, F6L + 35, (-0.6, -4.4, 1.55), (0.6, 1.2, 1.25), (-0.4, -4.1, 1.55), (1.0, 1.4, 1.25), lens=28)
E6 = F6L + 35

# ======================= S7 LOW POINT =======================
S7 = E6 + 1
off(MK, S7); off(GL, S7)
K(JJ, S7, "hold", loc=(JBN[0], JBN[1], 0.56 + SIT_Z), yaw=0, pose="sit", hn=18, pitch=0, roll=0)
face(JJ, "sad", S7); blinks(JJ, S7, S7 + 40, seed=11)
SHOT("07a_lonely", S7, S7 + 47, (11.8, -9.8, 6.2), (JBN[0], JBN[1], 0.8), (11.2, -9.2, 5.8), (JBN[0], JBN[1], 0.8), lens=30)
S7b = S7 + 48
face(JJ, "cry", S7b); tear_stream(JJ, S7b, S7b + 60); sob(JJ, S7b, S7b + 60, period=14)
CU("07b_cry", S7b, S7b + 59, JJ, S7b + 20, dist=1.45, side=8, up=-0.12, lens=36, push=0.14, punch=False, shake=0)
S7c = S7b + 60
MW = (3.9, -4.7); yMW = face_yaw(MW, JBN)
K(MK, S7c, "hold", loc=MW, yaw=yMW - 25, pose="idle", rarm=(20, 8), larm=(20, 8), relb=60, lelb=60, hn=12, pitch=0, roll=0)
face(MK, "sad", S7c); blinks(MK, S7c, S7c + 40, seed=12)
CU("07c_mikey_guilt", S7c, S7c + 41, MK, S7c + 10, dist=1.55, side=-8, lens=36, push=0.1, punch=False, shake=0)
S7d = S7c + 42
ACT(MK, S7d + 2, 5, pose="idea", hn=-4, sq=0.88); face(MK, "determined", S7d + 4)
ACT(MK, S7d + 18, 5, pose="fists", sq=0.9)
CU("07d_mikey_idea", S7d, S7d + 35, MK, S7d + 12, dist=1.6, side=-8, lens=34, push=0.08)
E7 = S7d + 35

# ======================= S8 MIKEY'S PLAN =======================
S8u = E7 + 1
off(JJ, S8u); off(GL, S8u)
def stair_z(y): return max(0.0, min(HILL_Z, (y - 14.2)/0.6*0.5))
K(MK, S8u, "hold", loc=(0.2, 13.0, 0), yaw=180, pose="carry", pitch=0, roll=0); face(MK, "determined", S8u)
for f in range(S8u + 1, S8u + 36):
    t = (f - S8u)/35; y = 13.0 + 5.2*t
    K(MK, f, "lin", loc=(0.2, y, stair_z(y)), yaw=180)
steps(MK, S8u + 1, S8u + 35, run=True, arms=False)
for i in range(3):
    if i == 2: continue
    lo = box("stack_lantern", (0, 0, 0), (0.34, 0.34, 0.36), LANT_M); attach(lo, MK.root, (0, -0.52, 0.95 + 0.38*i)); show(lo, S8u, S8u + 35)
SHOT("08u_run_up", S8u, S8u + 35, (0.9, 18.6, 5.4), (0.2, 15.3, 2.3), (0.8, 18.6, 5.4), (0.2, 16.5, 2.9), lens=32)
S8 = S8u + 36
ORDER = sorted(HEART, key=lambda o: (round(o.location.x, 2), -o.location.z))   # left-to-right sweep, follows Mikey
HB = HEART_Y + 1.0
for i, o in enumerate(ORDER):
    f = S8 + 4 + int(i*70/len(ORDER)); show_tree(o, f); popin(o, f)
    if i % 3 == 0: sparkle(f, tuple(o.location), n=5, seed=f)
HEART_L.data.energy = 0.0; HEART_L.data.keyframe_insert("energy", frame=S8)
HEART_L.data.energy = 30.0; HEART_L.data.keyframe_insert("energy", frame=S8 + 60)
HEART_L.data.energy = 110.0; HEART_L.data.keyframe_insert("energy", frame=S8 + 84)
K(MK, S8, "hold", loc=(-3.2, HB, HILL_Z), yaw=30, pose="reach", pitch=0, roll=0); face(MK, "effort", S8)
MOVE(MK, S8 + 2, S8 + 74, (3.2, HB, HILL_Z), yaw=30, ease="lin", pose="reach"); steps(MK, S8 + 2, S8 + 74, run=False, arms=False)
hammer(MK, S8 + 2, S8 + 74, period=8, arm="b", amp=25)
SHOT("08a_build_heart", S8, S8 + 41, (-1.2, HEART_Y - 4.4, HILL_Z + 2.0), (-1.0, HEART_Y + 0.6, HILL_Z + 2.4), (-0.2, HEART_Y - 4.4, HILL_Z + 2.0), (0.0, HEART_Y + 0.6, HILL_Z + 2.4), lens=26)
S8b = S8 + 42
K(MK, S8b + 33, "smooth"); MOVE(MK, S8b + 34, S8b + 44, (4.6, HEART_Y - 1.0, HILL_Z), yaw=-20); steps(MK, S8b + 34, S8b + 44, run=True)
ACT(MK, S8b + 45, 4, pose="cheer", sq=0.85); face(MK, "joy", S8b + 45)
SHOT("08b_heart_wide", S8b, S8b + 55, (0.0, HEART_Y - 9.5, HILL_Z + 2.2), (0.0, HEART_Y, HILL_Z + 2.9), (0.0, HEART_Y - 8.6, HILL_Z + 2.1), (0.0, HEART_Y, HILL_Z + 2.9), lens=30)
# 8c Mikey leads the girl by the hand (walking toward the camera)
S8c = S8b + 56
P0 = (-4.4, 2.0); P1 = (-4.4, 6.2)
K(MK, S8c, "hold", loc=(P0[0] - 0.45, P0[1], 0), yaw=180, pose="idle", larm=(40, -10), lelb=10, pitch=0, roll=0); face(MK, "joy", S8c)
K(GL, S8c, "hold", loc=(P0[0] + 0.45, P0[1] - 0.25, 0), yaw=180, pose="idle", rarm=(40, -10), relb=10, pitch=0, roll=0); face(GL, "neutral", S8c)
MOVE(MK, S8c + 1, S8c + 47, (P1[0] - 0.45, P1[1], 0), yaw=180, ease="lin"); steps(MK, S8c + 1, S8c + 47, arms=False)
MOVE(GL, S8c + 1, S8c + 47, (P1[0] + 0.45, P1[1] - 0.25, 0), yaw=180, ease="lin"); steps(GL, S8c + 1, S8c + 47, arms=False)
TURN(GL, S8c + 14, 180 - 30, n=4); face(GL, "giggle", S8c + 18); blush(GL, S8c + 18, S8c + 47)
TURN(MK, S8c + 22, 180 + 25, n=4); face(MK, "giggle", S8c + 24)
SHOT("08c_lead_girl", S8c, S8c + 47, (-4.3, 10.4, 1.6), (-4.4, 3.6, 1.35), (-4.3, 10.4, 1.6), (-4.4, 5.2, 1.4), lens=34)
# 8d Mikey drags sad JJ off the bench
S8d = S8c + 48
off(GL, S8d)
K(JJ, S8d, "hold", loc=(JBN[0], JBN[1], 0.56 + SIT_Z), yaw=0, pose="sit", hn=18, pitch=0, roll=0); face(JJ, "sad", S8d)
MB = (JBN[0] - 1.0, JBN[1] - 0.45)
K(MK, S8d, "hold", loc=MB, yaw=cheat(MB, JBN, (5.6, -7.6), 45), pose="reach", pitch=0, roll=0); face(MK, "joy", S8d)
TURN(JJ, S8d + 8, face_yaw(JBN, MB) + 20, n=4, pose="sit", hn=0); face(JJ, "neutral", S8d + 10)
K(JJ, S8d + 16, "smooth", loc=(JBN[0], JBN[1], 0.56 + SIT_Z))
ACT(JJ, S8d + 17, 5, loc=(JBN[0] - 0.2, JBN[1] - 0.3, 0), pose="idle", rarm=(70, -10), relb=10, antic=0.1)
face(JJ, "sad", S8d + 22)
MOVE(MK, S8d + 22, S8d + 47, (MB[0] - 2.6, MB[1] + 0.2), yaw=-45, ease="lin", pose="idle", larm=(-30, 10), lelb=10); steps(MK, S8d + 22, S8d + 47, arms=False)
MOVE(JJ, S8d + 24, S8d + 47, (MB[0] - 1.4, MB[1] + 0.1), yaw=-40, ease="lin", pose="idle", rarm=(70, -10), relb=10); steps(JJ, S8d + 24, S8d + 47, arms=False)
SHOT("08d_drag_jj", S8d, S8d + 47, (5.6, -7.6, 1.55), (5.4, -3.1, 1.0), (5.0, -7.4, 1.55), (4.7, -3.0, 1.05), lens=28)
E8 = S8d + 47

# ======================= S9 PAYOFF =======================
S9 = E8 + 1
off(MK, S9)
YJH = face_yaw(JH, GH) - 40; YGH = face_yaw(GH, JH) + 40
K(GL, S9, "hold", loc=(GH[0], GH[1], HILL_Z), yaw=YGH, pose="love", pitch=0, roll=0); face(GL, "shy", S9); blush(GL, S9, END)
blinks(GL, S9, S9 + 150, seed=16)
K(JJ, S9, "hold", loc=(JH[0] - 2.6, JH[1] + 0.5, HILL_Z), yaw=face_yaw((JH[0] - 2.6, JH[1] + 0.5), JH), pose="idle", pitch=0, roll=0); face(JJ, "neutral", S9)
MOVE(JJ, S9 + 1, S9 + 30, JH, yaw=YJH); steps(JJ, S9 + 1, S9 + 30)
K(JJ, S9 + 32, "back", loc=JH)
ACT(JJ, S9 + 33, 5, pose="shock", sq=0.88); face(JJ, "shock", S9 + 35)
CAMH = (0.0, HEART_Y - 6.8, HILL_Z + 1.45)
SHOT("09a_reveal", S9, S9 + 59, (-1.2, HEART_Y - 8.0, HILL_Z + 1.6), (0.0, HEART_Y - 0.6, HILL_Z + 2.35), CAMH, (0.0, HEART_Y - 0.6, HILL_Z + 2.45), lens=28)
S9b = S9 + 60
face(JJ, "love", S9b + 3); ACT(JJ, S9b + 2, 5, pose="love", sq=0.88); blush(JJ, S9b, END)
hearts(S9b + 4, (JH[0], JH[1] - 0.3, HILL_Z + 2.1), n=7, life=36, seed=5)
CU("09b_jj_love", S9b, S9b + 35, JJ, S9b + 12, dist=1.4, side=10, lens=40, push=0.12)
S9c = S9b + 36
K(GL, S9c, "smooth", hn=10); face(GL, "shy", S9c); K(GL, S9c + 14, "snap", hn=-6, ht=8); face(GL, "giggle", S9c + 16)
CU("09c_girl_shy", S9c, S9c + 41, GL, S9c + 10, dist=1.45, side=-10, lens=40, push=0.1, punch=False, shake=0)
S9d = S9c + 42
GK = (JH[0] + 0.5, JH[1] - 0.06)
FK = S9d + 30
K(JJ, S9d, "hold", pose="love", ra0=20, la0=20, relb=40, lelb=40, hn=6, yaw=face_yaw(JH, (-0.3, JH[1] - 2.7)) + 12)
K(GL, S9d, "smooth", loc=(GH[0], GH[1], HILL_Z))
MOVE(GL, S9d + 4, S9d + 22, GK, yaw=cheat(GK, JH, (-0.3, JH[1] - 2.7), 55), pose="love"); steps(GL, S9d + 4, S9d + 22, arms=False)
K(GL, FK - 2, "smooth", lean=14, ht=12, hl=-14)
eyes(GL, FK - 4, True); eyes(GL, FK + 10, False)
ACT(GL, FK + 12, 5, loc=(GK[0] + 0.25, GK[1], HILL_Z), yaw=YGH, pose="hands_mouth", lean=0, antic=0.1); face(GL, "giggle", FK + 14)
hearts(FK, (JH[0] + 0.2, JH[1] - 0.2, HILL_Z + 1.9), n=12, life=46, spread=0.7, seed=21, scale=1.3)
sparkle(FK, (JH[0] + 0.25, JH[1], HILL_Z + 1.8), n=18, seed=22, mat=heart_m)
face(JJ, "shock", FK + 1); ACT(JJ, FK + 1, 3, sq=1.08, antic=0.0, ease="snap")
SHOT("09d_kiss", S9d, S9d + 59, (-0.3, JH[1] - 2.9, HILL_Z + 1.75), (-0.2, JH[1], HILL_Z + 1.66), (-0.25, JH[1] - 2.5, HILL_Z + 1.75), (-0.2, JH[1], HILL_Z + 1.68), lens=32, fstop=4)
S9e = S9d + 60
face(JJ, "love", S9e); K(JJ, S9e, "snap", sq=1.0)
tremble(JJ, S9e + 2, S9e + 46, 0.9)
hearts(S9e + 2, (JH[0], JH[1] - 0.35, HILL_Z + 2.1), n=8, life=40, seed=23)
CU("09e_jj_frozen", S9e, S9e + 47, JJ, S9e + 10, dist=1.3, side=-30, lens=42, push=0.12, shake=0.03)
S9f = S9e + 48
LIE = (JH[0] + 0.12*fwd2(YJH)[0], JH[1] + 0.12*fwd2(YJH)[1], HILL_Z + 0.125)
HEADL = (LIE[0] - 1.7*fwd2(YJH)[0], LIE[1] - 1.7*fwd2(YJH)[1])
K(JJ, S9f + 4, "smooth", loc=(JH[0], JH[1], HILL_Z), pitch=0)
K(JJ, S9f + 7, "smooth", pitch=8, ra0=40, la0=40)                # wobble forward (anticipation)
K(JJ, S9f + 18, "in", loc=LIE, pitch=-90, pose="lie")
K(JJ, S9f + 20, "snap", sq=0.85); K(JJ, S9f + 24, "back", sq=1.0)
puff(S9f + 18, (LIE[0], LIE[1], HILL_Z + 0.1), 1.4, seed=S9f)
face(JJ, "love", S9f + 18)
SHOT("09f_faint", S9f, S9f + 47, (-3.0, JH[1] - 2.7, HILL_Z + 1.5), (JH[0] - 0.3, JH[1] + 0.5, HILL_Z + 0.9), (-2.8, JH[1] - 2.5, HILL_Z + 1.55), (JH[0] - 0.4, JH[1] + 0.7, HILL_Z + 0.6), lens=28, shake=[(S9f + 18, S9f + 26, 0.04)])
S9f2 = S9f + 48
K(GL, S9f2 - 4, "smooth"); TURN(GL, S9f2 - 3, face_yaw((GK[0] + 0.25, GK[1]), HEADL) - 20, n=4, pose="hands_mouth", hn=22); face(GL, "giggle", S9f2)
bob(GL, S9f2 + 2, S9f2 + 29, period=8, amp=0.05)
CU("09f2_girl_giggle", S9f2, S9f2 + 29, GL, S9f2 + 8, dist=1.5, side=-15, lens=38, push=0.06, punch=False, shake=0)
S9g = S9f2 + 30
MPk = (2.2, HEART_Y - 2.9)
K(MK, S9g - 6, "hold", loc=(MPk[0] + 0.6, MPk[1] + 0.8, HILL_Z - 2.4), yaw=face_yaw(MPk, CAMH), pose="idle")
K(MK, S9g, "snap", loc=(MPk[0], MPk[1], HILL_Z), pose="cheer")
ACT(MK, S9g + 8, 5, pose="thumbs", sq=0.88); face(MK, "joy", S9g)
bob(MK, S9g + 16, END, period=10, amp=0.06)
eyes(MK, S9g + 22, True) if False else None
CU("09g_mikey_thumbs", S9g, S9g + 47, MK, S9g + 16, dist=1.6, side=0, lens=36, push=0.08)
S9h = S9g + 48
hearts(S9h + 60, (HEADL[0], HEADL[1], HILL_Z + 0.6), n=8, life=56, spread=0.5, rise=0.9, seed=31)
hearts(S9h + 90, (HEADL[0], HEADL[1], HILL_Z + 0.6), n=6, life=40, spread=0.5, rise=0.9, seed=32)
def _dream(f):
    h, fw = head_frame(JJ, S9h + 10); k = (f - S9h)/59
    bk = Vector((fwd2(YJH)[0], fwd2(YJH)[1], 0))
    return (tuple(h + bk*(0.55 - 0.08*k) + Vector((0, 0, 1.6 - 0.12*k))), tuple(h))
shot2("09h_dreamy", S9h, S9h + 59, _dream, lens=30)
S9i = S9h + 60
TURN(GL, S9i + 2, face_yaw((GK[0] + 0.25, GK[1]), (0.4, HEART_Y - 7.6)), n=5, pose="hands_mouth"); face(GL, "giggle", S9i + 4)
SHOT("09i_final", S9i, S9i + 69, (0.0, HEART_Y - 7.6, HILL_Z + 1.9), (0.0, HEART_Y - 0.8, HILL_Z + 1.8), (0.0, HEART_Y - 8.8, HILL_Z + 2.3), (0.0, HEART_Y - 0.8, HILL_Z + 2.1), lens=28)
E9 = S9i + 69
print("STORY_END", E9, "END", END)
assert E9 == END, f"story ends at {E9}, END={END}"

# blinks during dialogue-free acting
for c, seg in ((JJ, [(149, 230), (281, 356), (357, 470), (S5, S5 + 90), (S6, S6 + 60), (S9, S9 + 30)]), (MK, [(281, 356), (414, 450), (S6b, S6c + 28), (S7d, E7), (S9g, END)]), (GL, [(185, 232), (S8c, S8c + 47)])):
    for a, b in seg: blinks(c, a, b, every=(46, 80), seed=a)
bake(CHARS, END)
apply_vis()
EV = {k: v for k, v in list(globals().items()) if isinstance(v, int) and not isinstance(v, bool) and k[:1].isupper() and len(k) <= 8}
EV.update(dict(FB_=FB, FL_=FL, FH_=FH))
print("EVENTS", json.dumps(EV))
