# ---- v3 story, staging and shots (exec'd inside scene_xmas_v3.py after the rigs exist) ----
# v3 (Samira 2026-12-18): characters LOOK AT what they do / who they talk to (no cheat-to-camera while working; at most a
# small V-cheat in conversation), cameras moved to the front 3/4 of face + object instead. Real snowman + gifts, cheek
# tears, restaged kiss / explosion / lantern heart / cake flight, CU headroom, girl expressions + wink, button gag.
exec(open(os.path.join(D, "xmas_v3_anim_sys.py")).read())
OFF = {"JJ": (40, -40, 0), "Mikey": (44, -40, 0), "Girl": (48, -40, 0)}
def off(c, f): K(c, f, "hold", loc=OFF[c.name], pose="idle", pitch=0, roll=0)
def fwd2(yaw): v = fwd(yaw); return (v.x, v.y)
def lvec(yaw): return Vector((math.cos(R(yaw)), math.sin(R(yaw)), 0))      # character's LEFT (+X when facing -Y)
def wrap(a):
    while a > 180: a -= 360
    while a < -180: a += 360
    return a
def cheat(p, q, cam, maxdeg=30):
    """CONVERSATION ONLY: look toward q, turned at most maxdeg toward the camera (V-staging). Work/actions use face_yaw."""
    y1 = face_yaw(p, q); yc = face_yaw(p, cam); d = wrap(yc - y1); d = max(-maxdeg, min(maxdeg, d)); return y1 + d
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
BLUSH_R = {}
def blush(c, f0, f1): BLUSH_R.setdefault(c.name, []).append((f0, f1))
def apply_blush():
    for c in CHARS:
        rr = sorted(BLUSH_R.get(c.name, [])); mg = []
        for a, b in rr:
            if mg and a <= mg[-1][1] + 1: mg[-1][1] = max(mg[-1][1], b)
            else: mg.append([a, b])
        for o in c.blush.values():
            key(o, -300, hide=True, scale=0.001)
            for a, b in mg:
                key(o, a - 1, hide=True, scale=0.001); key(o, a, hide=False, scale=1.0); key(o, b, hide=False, scale=1.0); key(o, b + 1, hide=True, scale=0.001)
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
_cream = flat_mat("frosting", srgb("fbf3e6")); _cherry = flat_mat("cherry", srgb("d81f2a"), emit=0.2)
SMEAR = [] if MOCK else [JJ._headbox("JJ_frost" + n, c_, sz, m_) for n, c_, sz, m_ in (
    ("F", (0.02, -0.266, 1.84), (0.26, 0.012, 0.07), _cream), ("R", (-0.15, -0.266, 1.52), (0.13, 0.012, 0.08), _cream),
    ("L", (0.16, -0.266, 1.53), (0.11, 0.012, 0.07), _cream), ("N", (0.04, -0.267, 1.79), (0.08, 0.012, 0.05), _cream),
    ("C", (0.08, -0.272, 1.885), (0.05, 0.02, 0.05), _cherry))]
for o in SMEAR: o.scale = (0.001, 0.001, 0.001); o.hide_render = True
MAXL = 38.0                                  # v3: CU lens cap (headroom)
def shot2(name, f0, f1, path, lens=30, fstop=None, shake=(), punch=False):
    L = lens
    if punch: L = [(f0, lens*0.72), (f0 + 3, min(MAXL, lens*1.07)), (f0 + 6, lens)]
    shot(name, f0, f1, path, lens=L, fstop=fstop, shake=shake)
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
def CU(name, f0, f1, c, fr, dist=1.45, side=0.0, up=0.05, lens=40, push=0.12, punch=True, shake=0.03, fstop=4.0, tz=0.03, follow=True, win=7):
    """close-up in front of c's face. Direction = c's face at frame fr (+side degrees); v3: position FOLLOWS the smoothed head
    every frame so recoils / leans never crop the head, and the lens is capped for headroom."""
    dist = dist*1.3; lens = min(MAXL/1.07, lens*0.92)
    def p(f):
        h0, fw = head_frame(c, fr)
        if follow:
            ks = range(max(f0, f - win), min(f1, f + win) + 1); h = Vector((0, 0, 0))
            for k_ in ks: h += head_frame(c, k_)[0]
            h /= len(ks)
        else: h = h0
        fwh = Vector((fw.x, fw.y, 0)); fwh = fwh.normalized() if fwh.length > 1e-3 else Vector((0, -1, 0))
        a = math.radians(side); d = Vector((fwh.x*math.cos(a) - fwh.y*math.sin(a), fwh.x*math.sin(a) + fwh.y*math.cos(a), 0))
        t = (f - f0)/max(1, f1 - f0); dd = dist*(1 - push*ease(t))
        loc = h + d*dd + Vector((0, 0, up)); return (tuple(loc), (h.x, h.y, h.z + tz))
    shot2(name, f0, f1, p, lens=lens, fstop=fstop, shake=[(f0, f0 + 9, shake)] if (punch and shake) else (), punch=punch)
def cam34(p, q, side=1, ang=48, dist=2.8, h=1.55):
    """camera at the front 3/4 of a character at p looking at q (face + object both readable)"""
    y = face_yaw(p, q); f = fwd(y); a = R(ang*side)
    d = Vector((f.x*math.cos(a) - f.y*math.sin(a), f.x*math.sin(a) + f.y*math.cos(a), 0))
    return (p[0] + d.x*dist, p[1] + d.y*dist, h)

# ---------------- v3 expressions / eyes ----------------
EXPR.update({
    "smile":     ((1.05, 1.0), 1.05, (0.0, 0), 0.2, (0.9, 2.3, 0.0), (0.035, -4), 0),     # warm closed-ish smile, cheeks up
    "giggle2":   ((1.0, 1.0), 1.0, (0.12, 0), 0.45, (1.7, 2.4, 0.0), (0.04, -8), 0),     # laughing squint (lower lids up), open grin
    "surprised": ((1.3, 1.15), 0.55, (-0.5, 0), 0.0, (2.3, 1.0, 0.3), (0.055, 0), 0),     # wide eyes, small O mouth
    "annoyed":   ((1.0, 1.0), 0.9, (0.42, 16), 0.15, (0.55, 1.6, 0.0), (-0.012, 20), 0),   # half lids, angled brows, flat mouth
    "pucker":    ((1.0, 1.0), 1.0, (0.0, 0), 0.25, (0.9, 0.7, 0.0), (0.03, -6), 0),        # kiss lips
    "flirty":    ((1.05, 1.0), 1.1, (0.18, -6), 0.22, (1.0, 2.2, 0.0), (0.03, -10), 0),     # soft lids + smile
})
FACE_LOG = {}
_face0 = face
def face(c, kind, f):
    _face0(c, kind, f); FACE_LOG.setdefault(c.name, []).append((f, kind))
def face_at(c, f):
    best = "neutral"
    for fk, kd in sorted(FACE_LOG.get(c.name, [])):
        if fk <= f: best = kd
    return best
CLOSED = {"R": set(), "L": set()}           # girl's closed-eye frames (for the lash swap)
_blink0 = blink
def blink(c, f):
    _blink0(c, f)
    if c is GL:
        for s_ in "RL": CLOSED[s_].update({f + 1, f + 2})
def gl_closed(f0, f1):
    eyes(GL, f0 - 2, False); eyes(GL, f0, True); eyes(GL, f1, True); eyes(GL, f1 + 2, False)
    for s_ in "RL": CLOSED[s_].update(range(f0, f1 + 1))
WINKS = []
def wink(c, f0, f1, side="L"):
    """one eye closes (upper lid down, lower lid up) from f0 to f1"""
    WINKS.append((c, f0, f1, side))
    if c is GL: CLOSED[side].update(range(f0 + 1, f1 + 1))
def apply_winks():
    if MOCK: return
    for c, f0, f1, s_ in WINKS:
        P = c.P; kd = face_at(c, f1 + 1); es, pup, ul, ll, lip, brow, tears = EXPR[kd]
        pkey(P[f"{s_}_Upper_Eyelid"], f0, loc=(ul[0], 0, 0), rot=(0, R(ul[1]), 0))
        pkey(P[f"{s_}_Upper_Eyelid"], f0 + 1, loc=(1.15, 0, 0), rot=(0, 0, 0)); pkey(P[f"{s_}_Lower_Eyelid"], f0 + 1, loc=(0.55, 0, 0))
        pkey(P[f"{s_}_Upper_Eyelid"], f1 + 1, loc=(ul[0], 0, 0), rot=(0, R(ul[1]), 0)); pkey(P[f"{s_}_Lower_Eyelid"], f1 + 1, loc=(ll, 0, 0))
def apply_lashes():
    if MOCK: return
    for o in GL_LASH_OPEN + GL_LASH_CLOSED:
        s_ = "R" if o.name.rstrip("0123456789").endswith("R") else "L"
        closed_obj = o in GL_LASH_CLOSED
        key(o, 1, hide=(not closed_obj) == (1 in CLOSED[s_]))
        prev = 1 in CLOSED[s_]
        for f in range(2, END + 1):
            cur = f in CLOSED[s_]
            if cur != prev: key(o, f, hide=(cur != closed_obj))
            prev = cur

# ================= positions =================
JC = (-0.55, 0.75); GC = (0.75, 1.0)            # cake gag: JJ + girl by the big tree (presents behind them)
BUMP_P = (-1.9, 0.3)
SLED_Y = 0.3
BUMP.location = (BUMP_P[0], BUMP_P[1], 0.0); BUMP.scale = (0.7, 0.75, 0.75)
show(BUMP, 1, 356)
GT = (1.9, 2.25); YGT = face_yaw(GT, (0.9, 3.6))   # decorating the big tree (looks at the branch she decorates)
GS = (4.2, -1.65); ORN_P = (4.0, -0.93, 1.56)      # 03b: she hangs an ornament on the small tree
SM0 = (-4.0, -1.0); DV = (0.876, 0.483); YD = face_yaw((0, 0), DV)
J4 = (-3.1, -2.4)
ROCK_P = add(SM0, DV, 3.6)
LT_ = LT
JL = (3.3, -1.5); MLP = (5.7, -2.4); PLUG_P = (6.1, -3.35); MSIT = (5.0, -3.9)
TB = (-4.4, -1.5)
JBN = (BENCH[0] - 0.35, BENCH[1] - 0.05)
JH = (-0.55, HEART_Y - 1.3); GH = (0.75, HEART_Y - 1.3)

# ---------- reusable cake gag: Mikey 'delivers' the cake on a sled, hits the bump, the cake arcs into JJ's face ----------
FLY = 18                                         # v3: longer, readable flight (was 12)
def cake_gag(FI, girl_turn=True, pre=50, cake_show=True):
    FS = FI - FLY
    s_stop = (BUMP_P[0] - 0.7 - 0.92, SLED_Y)
    v = min(0.21, 5.6/pre)                         # v3: never start inside the house at x < -9.5
    f_start = FS - pre
    for f in range(f_start, FS + 1):
        x = s_stop[0] - v*(FS - f)
        key(SLED, f, loc=(x, SLED_Y, 0), rot=(0, 0, R(90)))
    for f in range(FS + 1, FS + 7):
        t = (f - FS)/6
        key(SLED, f, loc=(s_stop[0] + 0.12*t, SLED_Y, 0.1*math.sin(math.pi*t)), rot=(R(-12*math.sin(math.pi*t)), 0, R(90)))
    key(SLED, FS + 40, loc=(s_stop[0] + 0.12, SLED_Y, 0), rot=(0, 0, R(90)))
    show_tree(SLED, f_start, FS + 40)
    K(MK, f_start, "hold", loc=(s_stop[0] - v*pre, SLED_Y, 0.38 + SIT_Z), yaw=90, pose="sled_cake", pitch=0, roll=0)
    K(MK, FS, "lin", loc=(s_stop[0], SLED_Y, 0.38 + SIT_Z), yaw=90, pose="sled_cake")
    face(MK, "joy", f_start); face(MK, "shock", FS - 3)
    if cake_show: show(CAKE_M, f_start, FS)
    # v3: Mikey pitches forward a short way and faceplants INTO the bump (out of the cake's path)
    land = (BUMP_P[0] - 0.15, SLED_Y + 0.05)
    K(MK, FS + 3, "snap", loc=(s_stop[0] + 0.6, SLED_Y, 0.75), pose="fly", pitch=35)
    K(MK, FS + 8, "in", loc=(land[0], land[1], 0.3 + 0.13), pose="sprawl", pitch=90, yaw=90)
    K(MK, FS + 10, "snap", sq=0.85); K(MK, FS + 13, "back", sq=1.0)
    face(MK, "hurt", FS + 8)
    puff(FS, (BUMP_P[0] - 0.6, BUMP_P[1], 0.3), 0.8, seed=FS); puff(FS + 8, (land[0], land[1], 0.4), 0.9, seed=FS + 1)
    # JJ: shy with the girl, turns at Mikey's shout, sees the cake coming, gets it in the face
    yJ0 = cheat(JC, GC, (0.9, -3.6), 30); yJ1 = face_yaw(JC, (-3.0, 0.9))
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
    # flying cake: high readable arc, one slow tumble, lands frosting-first
    p0 = Vector((s_stop[0] + 0.6, SLED_Y, 1.05))
    for f in range(FS, FI + 1):
        t = (f - FS)/(FI - FS)
        p = p0.lerp(hit, t) + Vector((0, 0, 1.5*4*t*(1 - t)))
        key(CAKE_F, f, loc=tuple(p), rot=(R(-90*t), R(360*t), R(yJ1)))
    for f in range(FI + 1, FI + 4):
        hp = hit.lerp(jjhit, (f - FI)/3); key(CAKE_F, f, loc=tuple(hp), rot=(R(-90), 0, R(yJ1)), scale=(1.15, 1.15, 0.6))
    key(CAKE_F, FI + 3, loc=tuple(jjhit), rot=(R(-90), 0, R(yJ1)), scale=(1.1, 1.1, 0.7))
    for f in range(FI + 4, FI + 13):
        t = (f - FI - 4)/8
        key(CAKE_F, f, loc=tuple(jjhit + Vector((0, 0, -0.35*t - 1.0*t*t)) + fwd(yJ1)*0.12*t), rot=(R(-90 + 60*t), R(20*t), R(yJ1)), scale=1.0)
    key(CAKE_F, FI + 44, loc=tuple(jjhit + Vector((0, 0, -1.43)) + fwd(yJ1)*0.12), rot=(R(-30), R(20), R(yJ1)))
    show(CAKE_F, FS, FI + 44)
    particles(FI, tuple(hit), n=22, up=(1.5, 3.4), spread=1.3, size=0.09, mat=_cream, life=20, floor=0.0, seed=FI + 9)
    particles(FI, tuple(hit), n=10, up=(1.0, 2.5), spread=1.0, size=0.07, mat=crumb_m, life=18, floor=0.0, seed=FI + 19)
    smear(FI + 4, FI + 110)
    # girl: smiling at JJ (V-cheat, conversation), surprised at the shout, shocked at the splat
    yG = cheat(GC, JC, (0.9, -3.6), 30)
    K(GL, FI - 60, "hold", loc=(GC[0], GC[1], 0), yaw=yG, pose="love"); face(GL, "flirty", FI - 60); blush(GL, FI - 60, FI - 2)
    face(GL, "smile", FI - 40)
    if girl_turn:
        TURN(GL, FI - 13, face_yaw(GC, (-3.0, 0.9)), n=4); face(GL, "surprised", FI - 11)
    ACT(GL, FI + 1, 5, pose="hands_mouth", lean=-8); face(GL, "shock", FI + 2)
    return dict(FS=FS, land=land, yJ1=yJ1, f_start=f_start)

# ======================= S1 HOOK 1-100 =======================
FIH = 36
gH = cake_gag(FIH)
SHOT("01a_hook_wide", 1, 20, (0.9, -3.6, 1.5), (-1.2, 0.6, 1.3), (0.8, -3.4, 1.5), (-1.3, 0.6, 1.3), lens=24)
SHOT("01a2_hook_hit", 21, FIH + 2, (-2.9, -3.3, 1.5), (-1.3, 0.6, 1.3), (-2.8, -3.2, 1.5), (-1.1, 0.6, 1.3), lens=24, shake=[(FIH, FIH + 2, 0.05)])
CU("01b_hook_cu", FIH + 3, 100, JJ, FIH + 14, dist=1.6, side=40, lens=36, push=0.12, punch=False, shake=0)
SHOTS[-1]["shake"] = [(FIH + 3, FIH + 10, 0.05)]
SHOTS[-1]["lens"] = [(FIH + 3, 28), (FIH + 6, 35), (FIH + 9, 32), (FIH + 16, 32), (FIH + 19, 37), (FIH + 22, 35)]
K(JJ, FIH + 30, "smooth"); HOLD(JJ, FIH + 30, 34)
face(GL, "annoyed", FIH + 30)
off(MK, 70)

# ======================= S2 CHRISTMAS EVE 101-148 =======================
off(JJ, 101); off(MK, 101); off(GL, 101)
K(JJ, 101, "hold", loc=(-6.5, -8.0, 0), yaw=face_yaw((-6.5, -8.0), (-1.8, -1.6)), pose="idle")
K(MK, 101, "hold", loc=(-7.6, -8.3, 0), yaw=face_yaw((-7.6, -8.3), (-3.0, -1.9)), pose="idle")
MOVE(JJ, 101, 172, (-1.8, -1.9)); steps(JJ, 101, 172)
MOVE(MK, 101, 172, (-3.0, -2.2)); steps(MK, 101, 172)
face(JJ, "happy", 101); face(MK, "happy", 101)
YGS = face_yaw(GS, ORN_P)
K(GL, 101, "hold", loc=(GS[0], GS[1], 0), yaw=YGS, pose="idle", ra0=95, ra1=-5, relb=15)
hammer(GL, 101, 184, period=12, arm="r", amp=-14)
face(GL, "smile", 101)
SHOT("02_drone", 101, 148, (2.0, -26.0, 12.5), (0.0, 4.0, 3.0), (1.4, -19.0, 8.5), (0.0, 3.5, 2.4), lens=28)

# ======================= S3 CRUSH 149-356 =======================
JA = (-1.8, -1.9); MA = (-3.0, -2.2)
K(JJ, 173, "back", loc=JA, sq=1.0)
TURN(JJ, 176, face_yaw(JA, GS), n=4, pose="idle"); face(JJ, "shock", 178); look(JJ, 176, 0, -0.15)
K(MK, 173, "back", loc=MA)
SHOT("03a_walk_stop", 149, 184, (0.9, 1.9, 1.6), (-3.0, -3.4, 1.3), (0.6, 1.6, 1.6), (-2.5, -2.2, 1.35), lens=30)
# 3b v3: the girl HANGS AN ORNAMENT on the small tree (looks at it), smiles, notices JJ, turns, waves + winks
ORN_H = box("orn_hand", (0, 0, 0), (0.15, 0.15, 0.15), flat_mat("orn", srgb("e0182d"), rough=0.3))
box("orn_cap", (0, 0, 0), (0.06, 0.06, 0.05), flat_mat("orncap", srgb("ffd23b"), emit=0.5), ORN_H).location = (0, 0, 0.1)
bone_attach(GL, "R_Arm_Bottom", ORN_H, (0, -0.05, -0.08))
ORN_T = box("orn_tree", (ORN_P[0], ORN_P[1], ORN_P[2] - 0.1), (0.15, 0.15, 0.15), flat_mat("orn", srgb("e0182d"), rough=0.3))
box("orn_tcap", (0, 0, 0), (0.06, 0.06, 0.05), flat_mat("orncap", srgb("ffd23b"), emit=0.5), ORN_T).location = (0, 0, 0.1)
box("orn_tstr", (0, 0, 0), (0.012, 0.012, 0.1), flat_mat("ornstr", srgb("ffd23b")), ORN_T).location = (0, 0, 0.17)
FHANG = 199
show_tree(ORN_H, 101, FHANG - 1); show_tree(ORN_T, FHANG, 700)
K(GL, 185, "hold", loc=(GS[0], GS[1], 0), yaw=YGS, pose="idle", ra0=98, ra1=-4, relb=12, hn=-6)
K(GL, 192, "smooth", ra0=104, hn=-8); K(GL, FHANG - 1, "snap", ra0=96)
face(GL, "smile", 185); blush(GL, 186, 300)
ACT(GL, FHANG + 1, 6, pose="love", loc=(GS[0], GS[1] - 0.12), antic=0.15); face(GL, "giggle2", FHANG + 2)
TURN(GL, 207, face_yaw(GS, JA), n=5, pose="idle"); face(GL, "surprised", 208); face(GL, "smile", 213)
K(GL, 214, "back", ra0=150, ra1=-28, relb=30); wave_layer(GL, 215, 230, period=8)
wink(GL, 222, 229, "L"); face(GL, "flirty", 222)
sparkle(FHANG, ORN_P, n=8, seed=11)
CAM3b = cam34(GS, ORN_P, side=1, ang=50, dist=2.6, h=1.62)
SHOT("03b_girl_wave", 185, 232, CAM3b, (4.0, -1.3, 1.55), (CAM3b[0] + 0.2, CAM3b[1] - 0.1, 1.62), (4.0, -1.4, 1.6), lens=34, fstop=5.6)
# 3c JJ melts: love face, blush, hearts
face(JJ, "love", 233); blush(JJ, 233, 330)
ACT(JJ, 233, 6, pose="love", sq=0.9); sway(JJ, 240, 280, period=28, deg=6)
hearts(236, (JA[0] + 0.25, JA[1], 2.1), n=8, life=40, seed=1)
CU("03c_jj_love", 233, 280, JJ, 250, dist=1.35, side=10, lens=40, push=0.14)
# 3d Mikey sees it, grins: thumbs up "I'll help!"  (conversation: V-cheat <= 30 deg)
K(JJ, 281, "smooth"); HOLD(JJ, 281, 12)
TURN(JJ, 296, cheat(JA, MA, (0.6, -3.4), 30), n=4); face(JJ, "neutral", 298)
TURN(MK, 281, cheat(MA, JA, (0.6, -3.4), 30), n=4); face(MK, "smug", 283)
ACT(MK, 290, 6, pose="thumbs", sq=0.9); face(MK, "joy", 292); bob(MK, 298, 318, period=8, amp=0.06)
SHOT("03d_mikey_help", 281, 318, (0.6, -3.4, 1.6), (-2.4, -2.0, 1.4), (0.45, -3.25, 1.6), (-2.4, -2.0, 1.4), lens=30)
# 3e JJ: idea!
TURN(JJ, 319, face_yaw(JA, (-2.3, -5.0)), n=4, pose="idle"); face(JJ, "neutral", 319)
ACT(JJ, 326, 5, pose="idea", sq=0.88); face(JJ, "determined", 328)
CU("03e_jj_idea", 319, 356, JJ, 334, dist=1.5, side=-6, lens=38, push=0.1)
HOLD(MK, 319)

# ======================= S4 SNOWMAN 357-576 =======================
YS = YD
CAM4a = cam34(J4, SM0, side=1, ang=45, dist=4.0, h=1.65)
_fw = Vector((CAM4a[0] - SM0[0], CAM4a[1] - SM0[1], 0)).normalized()
SMG.rotation_euler = (0, 0, math.atan2(_fw.y, _fw.x) - R(YS) - math.pi)   # the snowman's face looks at the 4a camera
key(SLED2, 357, loc=(SM0[0], SM0[1], 0), rot=(0, 0, R(YS)))
show_tree(SLED2, 357, 500); show(ROCK, 357, 576); ROCK.location = (ROCK_P[0], ROCK_P[1], 0.375)
show(ROPE, 430, 482)
BT = [360, 368, 376]
for i, o in enumerate(SM_BLOCKS[:3]):
    popin(o, BT[i]); puff(BT[i], (SM0[0], SM0[1], SM_Z[i] + 0.4), 0.4, seed=BT[i])
for k, o in enumerate(SM_FACE): popin(o, 382 + (k % 5)*2)
sparkle(392, (SM0[0], SM0[1], 2.4), n=14, seed=3)
yJ4 = face_yaw(J4, SM0)
off(GL, 357); K(GL, 357, "hold", loc=(GT[0], GT[1], 0), yaw=YGT, pose="idle", ra0=120, ra1=-20, relb=30)
hammer(GL, 357, 470, period=12, arm="r", amp=-20); face(GL, "smile", 357)
K(JJ, 357, "hold", loc=J4, yaw=yJ4, pose="reach", ra0=55, la0=55, ra1=-8, la1=-8, relb=30, lelb=30, hn=10); face(JJ, "happy", 357)
hammer(JJ, 357, 390, period=8, arm="b", amp=24)
ACT(JJ, 394, 5, pose="hips", hn=0, sq=0.9); face(JJ, "joy", 396); bob(JJ, 400, 414, period=7, amp=0.05)
off(MK, 357)
SHOT("04a_build", 357, 414, CAM4a, (-3.45, -1.6, 1.6), (CAM4a[0] + 0.15, CAM4a[1] + 0.25, 1.75), (-3.45, -1.6, 1.62), lens=28)   # headroom for the caption
# 4b Mikey runs in: "I'll take it to her!" (thumbs up to JJ), grabs the rope
MR0 = add(SM0, DV, 2.0)
CAM4b = (0.2, -2.6, 1.5)
K(MK, 414, "hold", loc=(-6.0, 0.4, 0), yaw=face_yaw((-6.0, 0.4), MR0), pose="idle", pitch=0, roll=0)
MOVE(MK, 415, 431, MR0, ease="lin"); steps(MK, 415, 431, run=True)
K(MK, 433, "back", yaw=cheat(MR0, J4, CAM4b, 30))
ACT(MK, 434, 5, pose="thumbs", sq=0.9); face(MK, "joy", 434)
TURN(JJ, 418, cheat(J4, MR0, CAM4b, 30), n=4, pose="idle"); face(JJ, "neutral", 420)
ACT(JJ, 438, 5, pose="shock"); face(JJ, "shock", 440)
TURN(MK, 444, YD, n=4, pose="pull")
SHOT("04b_mikey_takes", 415, 450, CAM4b, (-2.8, -1.25, 1.3), (0.05, -2.45, 1.5), (-2.75, -1.2, 1.35), lens=26)
# 4c pull: Mikey sprints toward the girl, hops the rock, the sled slams into it, the snowman BURSTS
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
    key(SLED2, f, loc=(sp[0] if sp[0] > SM0[0] else SM0[0], sp[1] if sp[0] > SM0[0] else SM0[1], 0), rot=(0, 0, R(YS)))
key(SLED2, FH + 1, loc=(add(SM0, DV, 2.305)[0], add(SM0, DV, 2.305)[1], 0), rot=(R(10), 0, R(YS)))
key(SLED2, FH + 6, loc=(add(SM0, DV, 2.305)[0], add(SM0, DV, 2.305)[1], 0), rot=(0, 0, R(YS)))
for f in range(430, 483):
    st = tl(MK).state(f); hand = Vector((st["x"], st["y"], 0)) - Vector((DV[0], DV[1], 0))*0.15 + Vector((0, 0, 0.9))
    if f <= 450: sp = (SM0[0], SM0[1])
    elif f <= FH:
        sp = add((st["x"], st["y"]), DV, -2.42); sp = sp if sp[0] > SM0[0] else SM0
    else: sp = add(SM0, DV, 2.305)
    tip = Vector((sp[0], sp[1], 0)) + Vector((DV[0], DV[1], 0))*0.92 + Vector((0, 0, 0.3))
    if f > FH: hand = tip + Vector((DV[0], DV[1], 0))*1.0 + Vector((0, 0, -0.25))
    mid_ = (hand + tip)/2; dv = hand - tip; L = max(0.05, dv.length)
    key(ROPE, f, loc=tuple(mid_), rot=(0, -math.atan2(dv.z, math.hypot(dv.x, dv.y)), math.atan2(dv.y, dv.x)), scale=(L, 1, 1))
MF = add(SM0, DV, 5.2)
K(MK, FH + 2, "snap", loc=add(M_hit, DV, 0.2), pose="fly", pitch=35)
K(MK, FH + 9, "in", loc=(MF[0], MF[1], 0.13), pose="sprawl", pitch=90, yaw=YD)
K(MK, FH + 11, "snap", sq=0.85); K(MK, FH + 14, "back", sq=1.0); face(MK, "hurt", FH + 2)
puff(FH + 9, (MF[0] + DV[0]*0.9, MF[1] + DV[1]*0.9, 0.1), 0.8, seed=FH + 3)
# the snowman bursts: body balls break into snow chunks in front of the girl, the HEAD (hat + carrot) arcs onto her head
FL = FH + 16
for o in SM_ALL: key(o, FH, hide=False); key(o, FH + 1, hide=True)
s0w = add(SM0, DV, 2.305)
LSM = (GT[0] - 1.3, GT[1] + 0.35)
rrs = random.Random(5)
for i, o in enumerate(SM_FLY[:2]):
    z0 = 0.38 + SM_Z[i]; p0 = Vector((s0w[0], s0w[1], z0)); p1 = Vector((LSM[0] + rrs.uniform(-0.3, 0.3), LSM[1] + rrs.uniform(-0.3, 0.3), 0.3))
    fe = FH + 9 + 3*i
    for f in range(FH + 1, fe + 1):
        t = (f - FH - 1)/(fe - FH - 1); p = p0.lerp(p1, t) + Vector((0, 0, (1.4 + 0.5*i)*4*t*(1 - t)))
        key(o, f, loc=tuple(p), rot=(t*(4 + i), t*(2 + i), R(YS)))
    show(o, FH + 1, fe)
    puff(fe, (p1.x, p1.y, 0.3), 1.0, seed=fe)
    particles(fe, (p1.x, p1.y, 0.4), n=12, up=(2.5, 4.5), spread=1.4, size=0.16, mat=blockmat("snow.png", os.path.join(T, "snow.png")), life=22, seed=fe + 3)
HEADT = Vector((GT[0], GT[1], 2.05))
p0 = Vector((s0w[0], s0w[1], 0.38 + SM_Z[2]))
for f in range(FH + 1, FL + 1):
    t = (f - FH - 1)/(FL - FH - 1); p = p0.lerp(HEADT, t) + Vector((0, 0, 2.6*4*t*(1 - t)))
    key(SM_FLYHEAD, f, loc=tuple(p), rot=(R(20*t), R(-25*t), R(YS) + t*R(160)))
show_tree(SM_FLYHEAD, FH + 1, FL)
particles(FL, tuple(HEADT + Vector((0, 0, 0.1))), n=20, up=(1.5, 3.5), spread=1.3, size=0.13, mat=splash_m, life=22, seed=FL + 3)
particles(FL, tuple(HEADT), n=8, up=(2.0, 3.5), spread=1.0, size=0.18, mat=blockmat("snow.png", os.path.join(T, "snow.png")), life=22, seed=FL + 5)
show_tree(PILE, FL, 576); key(PILE, FL - 1, scale=(1.4, 1.4, 0.5)); key(PILE, FL + 1, scale=(1.25, 1.25, 0.7)); key(PILE, FL + 3, scale=(0.95, 0.95, 1.08)); key(PILE, FL + 5, scale=1.0)
# girl: decorating (looks at the tree), turns at the noise, sees it coming, SPLAT, annoyed
TURN(GL, FH - 2, face_yaw(GT, s0w), n=4, pose="idle"); face(GL, "neutral", FH); face(GL, "surprised", FH + 6)
ACT(GL, FL - 1, 4, pose="shock", sq=0.86, antic=0.0, hn=10); face(GL, "shock", FL + 1)
TURN(GL, FL + 7, face_yaw(GT, J4), n=5, pose="hips", hn=4); face(GL, "annoyed", FL + 9)    # glares at JJ (his idea)
tremble(GL, FL + 4, FL + 18, 1.0)
SHOT("04c_pull_crash", 451, FH + 6, (0.6, -4.6, 1.8), (-2.6, -0.2, 1.0), (0.7, -4.4, 1.8), (-0.3, 1.0, 1.1), lens=24, shake=[(FH, FH + 6, 0.05)])
CU("04d_girl_snow", FH + 7, FH + 40, GL, FH + 4, dist=2.0, side=60, up=0.05, lens=30, push=0.08, punch=True, shake=0.05, fstop=None, tz=0.15)
# JJ reaction CU (he looks at the girl)
F4R = FH + 41
K(JJ, 450, "smooth"); TURN(JJ, 452, face_yaw(J4, GT), n=4, pose="idle")
ACT(JJ, FL, 4, pose="hands_mouth", sq=0.9); face(JJ, "shock", FL + 1)
CU("04e_jj_horror", F4R, F4R + 31, JJ, F4R + 10, dist=1.35, side=12, lens=40, push=0.1)
F4M = F4R + 32
K(MK, F4M - 8, "smooth"); K(MK, F4M - 2, "back", loc=(MF[0], MF[1], 0.0), pitch=0, yaw=face_yaw(MF, (MF[0] + 0.5, MF[1] - 4.0)), pose="scratch")
face(MK, "oops", F4M - 2); tremble(MK, F4M + 4, F4M + 18, 0.6)
CU("04f_mikey_oops", F4M, F4M + 27, MK, F4M + 10, dist=1.6, side=0, lens=38, push=0.08)
E4 = F4M + 27

# ======================= S5 LIGHTS (restaged, everything in frame) =======================
S5 = E4 + 1
off(GL, S5); off(MK, S5)
yJL = face_yaw(JL, (4.0, -0.6))                   # JJ LOOKS AT the tree he decorates
K(JJ, S5, "hold", loc=JL, yaw=yJL, pose="reach", ra0=35, ra1=10, relb=70, la0=112, la1=-10, lelb=10, hn=-4, pitch=0, roll=0); face(JJ, "happy", S5)
hammer(JJ, S5, S5 + 32, period=7, arm="l", amp=18)
for i, b in enumerate(LT_BULBS):
    f = S5 + 3 + int(i*28/len(LT_BULBS)); show(b, f); popin(b, f, 1.0)
sparkle(S5 + 34, (LT[0], LT[1], 2.4), n=14, seed=9)
ACT(JJ, S5 + 34, 5, pose="cheer", sq=0.9); face(JJ, "joy", S5 + 36); bob(JJ, S5 + 40, S5 + 52, period=6, amp=0.05)
CAM5a = (5.95, -1.2, 1.6)
SHOT("05a_lights", S5, S5 + 51, CAM5a, (3.95, -0.85, 1.45), (5.85, -1.35, 1.62), (3.95, -0.85, 1.5), lens=30)
# 5b Mikey runs in with a giant extra string: "MORE LIGHTS!" (to JJ), then throws it on the tree (looks at the tree)
S5b = S5 + 52
CAM5b = (4.3, -5.8, 1.75)
K(MK, S5b, "hold", loc=(9.0, -1.6, 0), yaw=face_yaw((9.0, -1.6), MLP), pose="carry", pitch=0, roll=0); face(MK, "joy", S5b)
MOVE(MK, S5b + 1, S5b + 12, MLP, ease="lin", pose="carry"); steps(MK, S5b + 1, S5b + 12, run=True, arms=False)
K(MK, S5b + 14, "back", yaw=cheat(MLP, JL, CAM5b, 30))
TURN(MK, S5b + 16, face_yaw(MLP, LT), n=3)
ACT(MK, S5b + 19, 5, pose="cheer", sq=0.88)
for i, b in enumerate(GARL_TREE):
    f = S5b + 22 + i//2; show(b, f, None); popin(b, f, 1.0)
TURN(JJ, S5b + 14, cheat(JL, MLP, CAM5b, 30), n=4, pose="idle"); face(JJ, "surprised", S5b + 16)
ACT(JJ, S5b + 26, 5, pose="shock"); face(JJ, "shock", S5b + 27)
K(MK, S5b + 32, "smooth"); TURN(MK, S5b + 32, cheat(MLP, JL, CAM5b, 30), n=4, pose="thumbs"); face(MK, "joy", S5b + 32)
show_tree(PLUG, S5, S5 + 236); PLUG.location = (PLUG_P[0], PLUG_P[1], 0.275)
show(PCABLE, S5, S5 + 236); PCABLE.location = ((PLUG_P[0] + LT[0])/2, (PLUG_P[1] + LT[1])/2, 0.04)
PCABLE.scale = (math.hypot(PLUG_P[0] - LT[0], PLUG_P[1] - LT[1]), 1, 1); PCABLE.rotation_euler = (0, 0, math.atan2(PLUG_P[1] - LT[1], PLUG_P[0] - LT[0]))
SHOT("05b_more_lights", S5b, S5b + 41, CAM5b, (4.6, -1.0, 1.5), (4.3, -5.5, 1.75), (4.6, -1.0, 1.55), lens=26)
# 5c plug in (Mikey looks at the plug), lights blaze, tree FLASHES, sparks, BOOM, the garland drops onto JJ
S5c = S5b + 42
FB = S5c + 26
CAM5c = (6.2, -7.3, 2.7)
show(PLUGH, S5b, FB + 30)
K(MK, S5c, "smooth"); TURN(MK, S5c, face_yaw(MLP, PLUG_P), n=4, pose="idle", ra0=60, ra1=-10, relb=20)
face(MK, "determined", S5c + 2)
ACT(MK, S5c + 7, 5, ra0=40, relb=10, lean=28, hn=12, antic=0.35); face(MK, "joy", S5c + 13)
K(MK, S5c + 16, "smooth"); TURN(MK, S5c + 17, cheat(MLP, JL, CAM5c, 30), n=4, pose="cheer"); face(MK, "joy", S5c + 18)
TURN(JJ, S5c + 4, cheat(JL, MLP, CAM5c, 20), n=4, pose="idle"); face(JJ, "surprised", S5c + 14)   # watches Mikey plug in, worried
for m in list(LBULB_M.values()) + list(BIGB_M.values()):
    b = m.node_tree.nodes["Principled BSDF"]; sock = b.inputs["Emission Strength"]
    for f, en in ((S5c + 12, 6.0), (S5c + 16, 11.0), (S5c + 18, 7.0), (S5c + 21, 15.0), (S5c + 23, 9.0), (FB - 1, 22.0), (FB, 0.0)):
        sock.default_value = en; sock.keyframe_insert("default_value", frame=f)
for o in LT_P:                                     # the little tree shakes as the lights overload
    p0_ = o.location.copy()
    rq = random.Random(hash(o.name) & 0xffff)
    for f in range(S5c + 14, FB + 8, 2):
        a_ = 0.02 + 0.05*(f >= FB)
        key(o, f, loc=(p0_.x + rq.uniform(-a_, a_), p0_.y + rq.uniform(-a_, a_), p0_.z))
    key(o, FB + 9, loc=tuple(p0_))
FLASH = plight((LT[0], LT[1] - 1.2, 2.4), 0, "fff2c0", 1.0, shadow=False)
for f, en in ((S5c + 12, 0), (S5c + 21, 120), (S5c + 23, 40), (FB - 1, 300), (FB, 4000), (FB + 2, 1500), (FB + 5, 300), (FB + 9, 0)):
    FLASH.data.energy = en; FLASH.data.keyframe_insert("energy", frame=f)
flashm = flat_mat("flashcore", srgb("fffbe8"), emit=25.0)
FCORE = box("flash_core", (LT[0], LT[1], 2.2), (1.0, 1.0, 1.0), flashm); FCORE.visible_shadow = False
key(FCORE, FB - 1, scale=0.001); key(FCORE, FB, scale=2.4); key(FCORE, FB + 2, scale=1.6); key(FCORE, FB + 4, scale=0.001); show(FCORE, FB, FB + 4)
ALLB = LT_BULBS + GARL_TREE
for b in ALLB:
    key(b, FB - 1, scale=1.0); key(b, FB + 1, scale=1.7); key(b, FB + 2, hide=False); key(b, FB + 3, hide=True)
for k in range(5): sparkle(FB + k, (LT[0] + random.uniform(-0.8, 0.8), LT[1] + random.uniform(-0.8, 0.8), 1.0 + k*0.7), n=12, seed=FB + k, up=(2.5, 5.0), spread=2.2)
for k in range(4): sparkle(S5c + 14 + 3*k, (LT[0] + random.uniform(-0.9, 0.9), LT[1] - 0.9, 1.2 + random.uniform(0, 1.8)), n=4, seed=S5c + k, up=(0.8, 2.0), spread=0.6)
puff(FB, (LT[0], LT[1], 1.6), 1.6, seed=FB)
particles(FB, (LT[0], LT[1], 2.0), n=18, up=(2.0, 4.0), spread=1.6, size=0.2, mat=smoke_m, life=26, g=-1.5, seed=FB + 7, shrink=True, floor=-99)
# the garland drops from the tree top onto JJ's shoulders (in frame)
gtop = Vector((LT[0], LT[1], 3.9)); JLB = add(JL, fwd2(yJL), -0.25)
for f in range(FB + 1, FB + 13):
    t = (f - FB - 1)/11; p = gtop.lerp(Vector((JLB[0], JLB[1], 1.35)), t) + Vector((0, 0, 0.8*4*t*(1 - t)))
    key(GARL_F, f, loc=tuple(p), rot=(R(30*(1 - t)), R(20*(1 - t)), R(yJL)))
key(GARL_F, FB + 14, loc=(JLB[0], JLB[1], 1.28), rot=(R(-8), R(6), R(yJL))); key(GARL_F, FB + 17, loc=(JLB[0], JLB[1], 1.33), rot=(R(-8), R(6), R(yJL)))
show_tree(GARL_F, FB + 1, FB + 116)
YJL2 = face_yaw(JL, (4.6, -5.6))                   # after the blast JJ stumbles back, dazed, toward the camera side
K(JJ, FB, "smooth"); ACT(JJ, FB + 1, 4, pose="shock", antic=0.0, sq=0.85, loc=add(JL, fwd2(yJL), -0.25)); face(JJ, "shock", FB + 1)
K(JJ, FB + 13, "snap", pose="tangled", yaw=YJL2, sq=0.88); K(JJ, FB + 17, "back", sq=1.0); face(JJ, "hurt", FB + 13)
tremble(JJ, FB + 18, FB + 40, 0.8)
particles(FB + 14, (JL[0], JL[1], 2.1), n=12, up=(0.6, 1.4), spread=0.4, size=0.13, mat=smoke_m, life=30, g=-0.8, seed=FB + 11, shrink=True, floor=-99)
K(MK, FB, "smooth"); K(MK, FB + 4, "snap", loc=(MLP[0] - 0.1, MLP[1] - 0.7, 0.4), pose="fly", lean=-20)
K(MK, FB + 9, "in", loc=(MSIT[0], MSIT[1], SIT_Z + 0.02), yaw=face_yaw(MSIT, (3.6, -6.2)), pose="sled", lean=-10); K(MK, FB + 11, "snap", sq=0.85); K(MK, FB + 14, "back", sq=1.0)
face(MK, "shock", FB + 1)
SHOT("05c_boom", S5c, FB + 16, CAM5c, (4.6, -0.6, 1.8), (6.1, -7.0, 2.65), (4.5, -0.6, 1.8), lens=24, shake=[(FB, FB + 10, 0.08)])
F5R = FB + 17
face(JJ, "angry", F5R + 10)
CU("05d_jj_tangled", F5R, F5R + 35, JJ, F5R + 12, dist=1.5, side=0, lens=36, push=0.1)
F5M = F5R + 36
K(MK, F5M - 4, "smooth"); ACT(MK, F5M - 2, 5, rarm=(140, 10), relb=120, antic=0.1); face(MK, "oops", F5M)
CU("05e_mikey_oops", F5M, F5M + 27, MK, F5M + 10, dist=1.55, side=-12, lens=36, push=0.08, up=0.1)
F5G = F5M + 28
CAM5f = (2.3, -5.4, 1.6)
K(JJ, F5G - 2, "smooth"); TURN(JJ, F5G + 1, cheat(JL, MSIT, CAM5f, 30), n=4, pose="fists"); face(JJ, "angry", F5G + 3)
K(MK, F5G - 2, "smooth"); ACT(MK, F5G + 4, 6, loc=(MSIT[0], MSIT[1], 0), pose="shrug", yaw=cheat(MSIT, JL, CAM5f, 30), antic=0.1); face(MK, "oops", F5G + 6)
SHOT("05f_glare", F5G, F5G + 35, CAM5f, (4.3, -2.6, 1.35), (2.45, -5.1, 1.6), (4.3, -2.6, 1.35), lens=28)
E5 = F5G + 35

# ======================= S6 CAKE =======================
S6 = E5 + 1
off(MK, S6); off(GL, S6)
TABLE.location = (TB[0], TB[1], 0.425); show(TABLE, S6, S6 + 140)
JT = (TB[0] + 0.75, TB[1] - 0.55)
CAM6 = cam34(JT, TB, side=-1, ang=50, dist=2.9, h=1.6)
K(JJ, S6, "hold", loc=JT, yaw=face_yaw(JT, TB), pose="hold_cake", pitch=0, roll=0); face(JJ, "happy", S6)
show(CAKE_H, S6, S6 + 5); CAKE_H.hide_render = False
CAKE_H.parent = JJ.root; CAKE_H.location = (0, -0.5, 1.08)
ACT(JJ, S6 + 4, 5, pose="reach", lean=10)
CAKE_T.location = (TB[0], TB[1], 0.85 + 0.15); show(CAKE_T, S6 + 6, S6 + 77)
K(JJ, S6 + 12, "snap", pose="scratch", lean=0); face(JJ, "shy", S6 + 12)
TURN(JJ, S6 + 22, face_yaw(JT, JC), n=4, pose="idle")
MOVE(JJ, S6 + 26, S6 + 70, JC); steps(JJ, S6 + 26, S6 + 70)
SHOT("06a_cake_table", S6, S6 + 47, (CAM6[0], CAM6[1], 1.75), (-4.0, -1.75, 1.45), (CAM6[0] + 0.15, CAM6[1] - 0.1, 1.75), (-3.8, -1.75, 1.5), lens=26)   # headroom for the caption
S6b = S6 + 48
MT = (TB[0] - 0.8, TB[1] - 0.5)
K(MK, S6b, "hold", loc=(-7.5, -3.0, 0), yaw=face_yaw((-7.5, -3.0), MT), pose="idle", pitch=0, roll=0); face(MK, "happy", S6b)
MOVE(MK, S6b + 1, S6b + 12, MT); steps(MK, S6b + 1, S6b + 12, run=True)
CAM6b = (-2.7, 0.3, 1.6)
K(MK, S6b + 13, "back", yaw=face_yaw(MT, TB))
face(MK, "shock", S6b + 15); ACT(MK, S6b + 15, 4, pose="shock", sq=0.9)
TURN(MK, S6b + 24, cheat(MT, JC, CAM6b, 20), n=4); look(MK, S6b + 24, 0, 0.2)
K(MK, S6b + 30, "snap", pose="carry")
SHOT("06b_mikey_finds", S6b, S6b + 37, CAM6b, (-5.0, -2.0, 1.3), (-2.85, 0.1, 1.6), (-4.9, -1.9, 1.35), lens=30)
S6c = S6b + 38
face(MK, "joy", S6c); bob(MK, S6c, S6c + 28, period=8, amp=0.05)
CU("06c_mikey_deliver", S6c, S6c + 29, MK, S6c + 10, dist=1.7, side=-5, lens=34, push=0.06)
FI2 = S6c + 30 + 30 + FLY + 6
gC = cake_gag(FI2, pre=36, cake_show=False); show(BUMP, S6, E6 if False else FI2 + 80)
show(CAKE_M, S6b + 30, FI2 - FLY)
SHOT("06d_sled_ride", S6c + 30, S6c + 59, (-5.6, -1.25, 0.9), (-8.6, 0.4, 0.75), (-5.2, -1.2, 0.95), (-6.0, 0.4, 0.8), lens=26)
# 6e v3: the cake flight seen side-on (perpendicular to the arc): launch, cake high in the air, splat on JJ's face
SHOT("06e_cake_wide", S6c + 60, FI2 + 2, (-3.7, -4.6, 1.75), (-1.9, 0.6, 1.55), (-3.5, -4.4, 1.75), (-1.5, 0.6, 1.6), lens=24, shake=[(FI2, FI2 + 2, 0.05)])
CU("06f_cake_cu", FI2 + 3, FI2 + 40, JJ, FI2 + 14, dist=1.6, side=-40, lens=38, push=0.1, punch=False, shake=0)
SHOTS[-1]["shake"] = [(FI2 + 3, FI2 + 10, 0.05)]; SHOTS[-1]["lens"] = [(FI2 + 3, 29), (FI2 + 6, 36), (FI2 + 9, 33), (FI2 + 16, 33), (FI2 + 19, 37), (FI2 + 22, 35)]
K(JJ, FI2 + 30, "smooth"); HOLD(JJ, FI2 + 30, 30)
F6G = FI2 + 41
face(GL, "shock", F6G); face(GL, "annoyed", F6G + 14)
K(GL, F6G - 3, "smooth"); TURN(GL, F6G - 2, cheat(GC, JC, (GC[0] - 2.0, GC[1] - 2.6), 45), n=3, pose="hands_mouth", lean=-6)   # still looks at JJ, V-cheat
CU("06g_girl_shock", F6G, F6G + 29, GL, F6G + 8, dist=1.55, side=22, lens=36, push=0.06, punch=True, shake=0.02)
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
SHOT("07a_lonely", S7, S7 + 47, (JBN[0] + 2.1, JBN[1] - 3.5, 2.25), (JBN[0], JBN[1], 0.95), (JBN[0] + 1.85, JBN[1] - 3.15, 2.1), (JBN[0], JBN[1], 0.95), lens=30)
S7b = S7 + 48
face(JJ, "cry", S7b); tear_stream(JJ, S7b, S7b + 60); sob(JJ, S7b, S7b + 60, period=14)
CU("07b_cry", S7b, S7b + 59, JJ, S7b + 20, dist=1.45, side=8, up=-0.05, lens=36, push=0.14, punch=False, shake=0)
S7c = S7b + 60
MW = (JBN[0] - 2.6, JBN[1] - 1.6)
K(MK, S7c, "hold", loc=MW, yaw=cheat(MW, JBN, (MW[0], MW[1] - 4.0), 25), pose="idle", rarm=(20, 8), larm=(20, 8), relb=60, lelb=60, hn=12, pitch=0, roll=0)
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
K(MK, S8u, "hold", loc=(0.2, 13.0, 0), yaw=180, pose="idle", pitch=0, roll=0); face(MK, "determined", S8u)
for f in range(S8u + 1, S8u + 36):
    t = (f - S8u)/35; y = 13.0 + 5.2*t
    K(MK, f, "lin", loc=(0.2, y, stair_z(y)), yaw=180)
steps(MK, S8u + 1, S8u + 35, run=True)
SHOT("08u_run_up", S8u, S8u + 35, (0.9, 18.6, 5.4), (0.2, 15.3, 2.3), (0.8, 18.6, 5.4), (0.2, 16.5, 2.9), lens=32)
# 8a v3: Mikey hangs the lanterns BY HAND on the posts, quick left-to-right; camera close, in front of his face
S8 = S8u + 36
MKY = HEART_Y + 0.62
XA, XB = -2.25, 2.25; PF0, PF1 = S8 + 2, S8 + 62
K(MK, S8, "hold", loc=(XA, MKY, HILL_Z), yaw=0, pose="reach", ra0=125, la0=40, relb=10, lelb=30, pitch=0, roll=0); face(MK, "effort", S8)
MOVE(MK, PF0, PF1, (XB, MKY, HILL_Z), yaw=0, ease="lin", pose="reach", ra0=125, la0=40, relb=10, lelb=30); steps(MK, PF0, PF1, run=False, arms=False)
hammer(MK, PF0, PF1, period=5, arm="r", amp=22)
ORDER = sorted(HEART, key=lambda o: (HEART_TOP[o.name][0], -HEART_TOP[o.name][2]))
POST_OF = {}
for po in POSTS:
    best = min(HEART, key=lambda o: (HEART_TOP[o.name][0] - po.location.x)**2 + (HEART_TOP[o.name][2] - (po.location.z + po.dimensions.z/2))**2)
    POST_OF[best.name] = po
PLACE = {}
for o in ORDER:
    tx = HEART_TOP[o.name][0]
    fi = int(round(PF0 + (tx + 0.12 - XA)/(XB - XA)*(PF1 - PF0)))
    while fi in PLACE.values(): fi += 1
    PLACE[o.name] = fi
for o in HEART:
    fi = PLACE[o.name]; tgt = Vector(HEART_TOP[o.name])
    st = tl(MK).state(fi - 4); hand = Vector((st["x"] - 0.3, st["y"] - 0.6, HILL_Z + 1.82))
    for k in range(0, 5):
        t = k/4; p = hand.lerp(tgt, t) + Vector((0, 0, 0.25*4*t*(1 - t)))
        key(o, fi - 4 + k, loc=tuple(p), rot=(0, 0, R(25*(1 - t))))
    key(o, fi + 1, scale=(1.15, 1.15, 0.85)); key(o, fi, scale=1.0); key(o, fi + 3, scale=1.0)
    show_tree(o, fi - 4, END)
    po = POST_OF.get(o.name)
    if po is not None:
        z1 = po.location.z; hh = po.dimensions.z
        key(po, fi - 4, scale=(1, 1, 0.001), loc=(po.location.x, po.location.y, HILL_Z)); key(po, fi, scale=(1, 1, 1), loc=(po.location.x, po.location.y, z1)); show(po, fi - 4, END)
    if PLACE[o.name] % 3 == 0: sparkle(fi, tuple(tgt), n=4, seed=fi)
HEART_L.data.energy = 0.0; HEART_L.data.keyframe_insert("energy", frame=S8)
HEART_L.data.energy = 40.0; HEART_L.data.keyframe_insert("energy", frame=PF1)
HEART_L.data.energy = 90.0; HEART_L.data.keyframe_insert("energy", frame=PF1 + 20)
def _cam8a(f):
    st = tl(MK).state(f); x = max(XA + 0.4, min(XB - 0.4, st["x"]))
    return ((x + 1.35, HEART_Y - 2.6, HILL_Z + 1.8), (x - 0.15, HEART_Y + 0.3, HILL_Z + 1.6))
shot2("08a_build_heart", S8, S8 + 41, _cam8a, lens=30)
S8b = S8 + 42
K(MK, S8b + 24, "smooth"); MOVE(MK, S8b + 25, S8b + 40, (2.7, HEART_Y - 1.0, HILL_Z), yaw=face_yaw((XB, MKY), (2.7, HEART_Y - 1.0))); steps(MK, S8b + 25, S8b + 40, run=True)
K(MK, S8b + 42, "back", yaw=face_yaw((2.7, HEART_Y - 1.0), (0.0, HEART_Y - 6.0)) - 15)
ACT(MK, S8b + 44, 4, pose="cheer", sq=0.85); face(MK, "joy", S8b + 44)
SHOT("08b_heart_wide", S8b, S8b + 55, (0.4, HEART_Y - 6.2, HILL_Z + 1.9), (0.2, HEART_Y, HILL_Z + 1.65), (0.3, HEART_Y - 5.6, HILL_Z + 1.85), (0.2, HEART_Y, HILL_Z + 1.65), lens=32)
# 8c Mikey leads the girl by the hand (walking toward the camera)
S8c = S8b + 56
P0 = (-4.4, 2.0); P1 = (-4.4, 6.2)
K(MK, S8c, "hold", loc=(P0[0] - 0.45, P0[1], 0), yaw=180, pose="idle", larm=(40, -10), lelb=10, pitch=0, roll=0); face(MK, "joy", S8c)
K(GL, S8c, "hold", loc=(P0[0] + 0.45, P0[1] - 0.25, 0), yaw=180, pose="idle", rarm=(40, -10), relb=10, pitch=0, roll=0); face(GL, "surprised", S8c)
MOVE(MK, S8c + 1, S8c + 47, (P1[0] - 0.45, P1[1], 0), yaw=180, ease="lin"); steps(MK, S8c + 1, S8c + 47, arms=False)
MOVE(GL, S8c + 1, S8c + 47, (P1[0] + 0.45, P1[1] - 0.25, 0), yaw=180, ease="lin"); steps(GL, S8c + 1, S8c + 47, arms=False)
TURN(GL, S8c + 14, 180 - 30, n=4); face(GL, "giggle2", S8c + 18); blush(GL, S8c + 18, S8c + 47)
TURN(MK, S8c + 22, 180 + 25, n=4); face(MK, "joy", S8c + 24)
SHOT("08c_lead_girl", S8c, S8c + 47, (-4.3, 10.4, 1.6), (-4.4, 3.6, 1.35), (-4.3, 10.4, 1.6), (-4.4, 5.2, 1.4), lens=34)
# 8d Mikey drags sad JJ off the bench
S8d = S8c + 48
off(GL, S8d)
K(JJ, S8d, "hold", loc=(JBN[0], JBN[1], 0.56 + SIT_Z), yaw=0, pose="sit", hn=18, pitch=0, roll=0); face(JJ, "sad", S8d)
MB = (JBN[0] - 1.0, JBN[1] - 0.45)
CAM8d = (JBN[0] - 0.85, JBN[1] - 4.55, 1.55)
K(MK, S8d, "hold", loc=MB, yaw=cheat(MB, JBN, CAM8d, 30), pose="reach", pitch=0, roll=0); face(MK, "joy", S8d)
TURN(JJ, S8d + 8, cheat(JBN, MB, CAM8d, 20), n=4, pose="sit", hn=0); face(JJ, "neutral", S8d + 10)
K(JJ, S8d + 16, "smooth", loc=(JBN[0], JBN[1], 0.56 + SIT_Z))
ACT(JJ, S8d + 17, 5, loc=(JBN[0] - 0.2, JBN[1] - 0.3, 0), pose="idle", rarm=(70, -10), relb=10, antic=0.1)
face(JJ, "sad", S8d + 22)
MOVE(MK, S8d + 22, S8d + 47, (MB[0] - 2.6, MB[1] + 0.2), yaw=-45, ease="lin", pose="idle", larm=(-30, 10), lelb=10); steps(MK, S8d + 22, S8d + 47, arms=False)
MOVE(JJ, S8d + 24, S8d + 47, (MB[0] - 1.4, MB[1] + 0.1), yaw=-40, ease="lin", pose="idle", rarm=(70, -10), relb=10); steps(JJ, S8d + 24, S8d + 47, arms=False)
SHOT("08d_drag_jj", S8d, S8d + 47, CAM8d, (JBN[0] - 1.05, JBN[1] - 0.05, 1.0), (JBN[0] - 1.45, JBN[1] - 4.35, 1.55), (JBN[0] - 1.75, JBN[1] + 0.05, 1.05), lens=28)
E8 = S8d + 47

# ======================= S9 PAYOFF =======================
S9 = E8 + 1
off(MK, S9)
CAMH = (0.0, HEART_Y - 6.4, HILL_Z + 1.5)
YGH = cheat(GH, JH, CAMH, 30)
K(GL, S9, "hold", loc=(GH[0], GH[1], HILL_Z), yaw=YGH, pose="love", pitch=0, roll=0); face(GL, "smile", S9); blush(GL, S9, END)
K(JJ, S9, "hold", loc=(JH[0] - 2.6, JH[1] + 0.3, HILL_Z), yaw=face_yaw((JH[0] - 2.6, JH[1] + 0.3), JH), pose="idle", pitch=0, roll=0); face(JJ, "neutral", S9)
YJH = cheat(JH, GH, CAMH, 30)
MOVE(JJ, S9 + 1, S9 + 30, JH, yaw=YJH); steps(JJ, S9 + 1, S9 + 30)
K(JJ, S9 + 32, "back", loc=JH)
ACT(JJ, S9 + 33, 5, pose="shock", sq=0.88); face(JJ, "shock", S9 + 35)
SHOT("09a_reveal", S9, S9 + 59, (-1.2, HEART_Y - 7.6, HILL_Z + 1.6), (0.0, HEART_Y - 0.6, HILL_Z + 1.75), CAMH, (0.05, HEART_Y - 0.6, HILL_Z + 1.8), lens=28)
S9b = S9 + 60
face(JJ, "love", S9b + 3); ACT(JJ, S9b + 2, 5, pose="love", sq=0.88); blush(JJ, S9b, END)
hearts(S9b + 4, (JH[0], JH[1] - 0.3, HILL_Z + 2.1), n=7, life=36, seed=5)
CU("09b_jj_love", S9b, S9b + 35, JJ, S9b + 12, dist=1.4, side=-35, lens=40, push=0.12)
S9c = S9b + 36
K(GL, S9c, "smooth", hn=10); face(GL, "flirty", S9c); K(GL, S9c + 14, "snap", hn=-6, ht=8); face(GL, "giggle2", S9c + 16)
CU("09c_girl_shy", S9c, S9c + 41, GL, S9c + 10, dist=1.45, side=-10, lens=40, push=0.1, punch=False, shake=0)
# 9d v3 KISS: both front 3/4, camera on the girl's face side; she leans in and kisses JJ's NEAR cheek
S9d = S9c + 42
FK = S9d + 30
YJK = 22.0; YGK = -58.0
HJ = Vector((JH[0], JH[1], HILL_Z + 1.71))
CK = HJ + fwd(YJK)*0.17 + lvec(YJK)*0.285 + Vector((0, 0, -0.1))          # JJ's left cheek (just outside the face edge)
HG = CK - fwd(YGK)*0.255 + Vector((0, 0, 0.12))
LEANK = 10.0
GKR = (HG.x - fwd(YGK).x*0.98*math.sin(R(LEANK)), HG.y - fwd(YGK).y*0.98*math.sin(R(LEANK)))
GKZ = HG.z - (1.71 - 0.98*(1 - math.cos(R(LEANK))))
GK0 = add(GKR, fwd2(YGK), -0.32)                                             # one step back before leaning in
K(JJ, S9d, "hold", pose="love", ra0=20, la0=20, relb=40, lelb=40, hn=4, yaw=YJK)
K(GL, S9d, "smooth", loc=(GH[0], GH[1], HILL_Z))
MOVE(GL, S9d + 4, S9d + 20, (GK0[0], GK0[1], HILL_Z), yaw=YGK, pose="love"); steps(GL, S9d + 4, S9d + 20, arms=False)
face(GL, "flirty", S9d + 6)
K(GL, FK - 7, "smooth", loc=(GK0[0], GK0[1], HILL_Z), lean=0)
K(GL, FK - 1, "smooth", loc=(GKR[0], GKR[1], max(HILL_Z, min(HILL_Z + 0.06, GKZ))), lean=LEANK, rarm=(40, 10), larm=(40, 10), relb=60, lelb=60, rleg=0, lleg=-25, lknee=40)
HOLD(GL, FK - 1, 9)
gl_closed(FK - 6, FK + 9); face(GL, "pucker", FK - 6)
ACT(GL, FK + 10, 6, loc=(GK0[0] + 0.1, GK0[1], HILL_Z), lean=0, lleg=0, lknee=0, pose="hands_mouth", antic=0.1); face(GL, "giggle2", FK + 12)
wink(GL, FK + 24, FK + 29, "L")
hearts(FK + 1, (HJ.x + 0.3, HJ.y - 0.2, HILL_Z + 1.95), n=12, life=46, spread=0.7, seed=21, scale=1.3)
sparkle(FK, tuple(CK), n=18, seed=22, mat=heart_m)
face(JJ, "tshock", FK + 1); ACT(JJ, FK + 1, 3, sq=1.08, hn=-6, antic=0.0, ease="snap"); blush(JJ, FK + 1, END)
_rng_keys(LIPMARK, FK + 1, END)
CAMK = (0.5*(HJ.x + HG.x) + 0.3, 0.5*(HJ.y + HG.y) - 2.45, HILL_Z + 1.78)
SHOT("09d_kiss", S9d, S9d + 59, (CAMK[0] + 0.1, CAMK[1] - 0.35, CAMK[2]), (0.5*(HJ.x + HG.x), 0.5*(HJ.y + HG.y), HILL_Z + 1.6), CAMK, (0.5*(HJ.x + HG.x), 0.5*(HJ.y + HG.y), HILL_Z + 1.62), lens=34, fstop=4)
S9e = S9d + 60
face(JJ, "love", S9e); K(JJ, S9e, "snap", sq=1.0, hn=0)
tremble(JJ, S9e + 2, S9e + 46, 0.9)
hearts(S9e + 2, (HJ.x, HJ.y - 0.35, HILL_Z + 2.1), n=8, life=40, seed=23)
CU("09e_jj_frozen", S9e, S9e + 47, JJ, S9e + 10, dist=1.3, side=-40, lens=42, push=0.12, shake=0.03)
# 9f faint: JJ goes stiff and topples sideways (TIMBER) to his right, landing on his side, face to camera
S9f = S9e + 48
LIEP = (JH[0], JH[1], HILL_Z + 0.47)
K(JJ, S9f + 4, "smooth", loc=(JH[0], JH[1], HILL_Z), pitch=0, roll=0, yaw=YJK)
K(JJ, S9f + 8, "smooth", roll=7, ra0=5, la0=5, relb=5, lelb=5, ra1=2, la1=2)                       # wobble (anticipation)
K(JJ, S9f + 19, "in", loc=LIEP, roll=-90, ra0=10, la0=10, ra1=4, la1=4, relb=5, lelb=5)
K(JJ, S9f + 21, "snap", sq=0.88); K(JJ, S9f + 25, "back", sq=1.0)
HEADL = (JH[0] - 1.72*math.cos(R(YJK)), JH[1] - 1.72*math.sin(R(YJK)))
puff(S9f + 19, (HEADL[0] + 0.6, HEADL[1], HILL_Z + 0.1), 1.4, seed=S9f)
face(JJ, "love", S9f + 19)
SHOT("09f_faint", S9f, S9f + 47, (JH[0] - 0.5, JH[1] - 3.6, HILL_Z + 1.45), (JH[0] - 0.4, JH[1], HILL_Z + 0.95), (JH[0] - 0.55, JH[1] - 3.7, HILL_Z + 1.45), (JH[0] - 0.7, JH[1], HILL_Z + 0.95), lens=26, shake=[(S9f + 19, S9f + 27, 0.04)])
S9f2 = S9f + 48
GKE = (GK0[0] + 0.1, GK0[1])
CAMG = (GKE[0] - 0.6, GKE[1] - 3.0)
K(GL, S9f2 - 4, "smooth"); TURN(GL, S9f2 - 3, cheat(GKE, HEADL, CAMG, 35), n=4, pose="hands_mouth", hn=18); face(GL, "giggle2", S9f2)
bob(GL, S9f2 + 2, S9f2 + 29, period=8, amp=0.05)
CU("09f2_girl_giggle", S9f2, S9f2 + 29, GL, S9f2 + 8, dist=1.5, side=-10, lens=38, push=0.06, punch=False, shake=0)
S9g = S9f2 + 30
MPk = (2.5, HEART_Y - 2.2)
K(MK, S9g - 6, "hold", loc=(MPk[0] + 0.3, MPk[1] + 0.4, HILL_Z - 2.4), yaw=face_yaw(MPk, CAMH), pose="idle", pitch=0, roll=0)
K(MK, S9g, "snap", loc=(MPk[0], MPk[1], HILL_Z), pose="cheer")
ACT(MK, S9g + 8, 5, pose="thumbs", sq=0.88); face(MK, "joy", S9g)
bob(MK, S9g + 16, S9g + 47, period=10, amp=0.06)
CU("09g_mikey_thumbs", S9g, S9g + 47, MK, S9g + 16, dist=1.6, side=0, lens=36, push=0.08)
# 9h dreamy (shortened to 1.25 s) + 9h2 Mikey laughs at the fainted JJ
S9h = S9g + 48
hearts(S9h + 2, (HEADL[0] + 0.15, HEADL[1] - 0.1, HILL_Z + 0.95), n=7, life=40, spread=0.45, rise=0.7, seed=31, scale=0.8)
def _dream(f):
    h, fw = head_frame(JJ, S9h + 10); k = (f - S9h)/29
    return (tuple(h + Vector((0.55, -2.2 + 0.25*k, 0.95))), tuple(h + Vector((0.35, 0, 0.25))))
shot2("09h_dreamy", S9h, S9h + 29, _dream, lens=32)
S9h2 = S9h + 30
TURN(MK, S9h2 - 2, face_yaw(MPk, HEADL) + 30, n=3, pose="idle"); face(MK, "joy", S9h2)
ACT(MK, S9h2 + 3, 4, rarm=(55, 10), larm=(55, 10), relb=95, lelb=95, lean=12, antic=0.1)        # holds his belly laughing
bob(MK, S9h2 + 4, S9h2 + 29, period=6, amp=0.08)
CU("09h2_mikey_laugh", S9h2, S9h2 + 29, MK, S9h2 + 8, dist=1.6, side=-15, lens=34, push=0.05, punch=False, shake=0)
# 9i final wide + MERRY CHRISTMAS
S9i = S9h2 + 30
TURN(GL, S9i + 2, cheat(GKE, HEADL, (0.0, HEART_Y - 7.0), 40), n=5, pose="hands_mouth"); face(GL, "giggle2", S9i + 4)
K(MK, S9i, "smooth"); TURN(MK, S9i + 1, face_yaw(MPk, (0.0, HEART_Y - 7.0)), n=4, pose="cheer"); face(MK, "joy", S9i + 2)
SHOT("09i_final", S9i, S9i + 59, (0.0, HEART_Y - 6.6, HILL_Z + 1.9), (0.0, HEART_Y - 0.8, HILL_Z + 1.5), (0.0, HEART_Y - 7.8, HILL_Z + 2.3), (0.0, HEART_Y - 0.8, HILL_Z + 1.6), lens=28)
# 9j BUTTON GAG: Mikey winks at us with a thumbs up... a snow clump drops on his head. Blink. Blink.
S9j = S9i + 60
K(MK, S9j, "hold", loc=(MPk[0], MPk[1], HILL_Z), yaw=face_yaw(MPk, (MPk[0] - 0.4, MPk[1] - 4.0)), pose="thumbs", pitch=0, roll=0); face(MK, "smug", S9j)
wink(MK, S9j + 6, S9j + 14, "R")
FSN = S9j + 22
_snm = flat_mat("snowclump", srgb("ffffff"), emit=0.25)
SNOW_SH = box("snowclump_fall", (0, 0, 0), (0.62, 0.62, 0.36), _snm)
for o_ in (SNOWHAT, SNOW_SH):
    o_.data.materials[0] = _snm
    for (sx, sy, sz, dx, dy, dz) in ((0.4, 0.42, 0.2, 0.05, -0.02, 0.24), (0.22, 0.24, 0.14, -0.08, 0.04, 0.38), (0.2, 0.18, 0.16, 0.27, -0.1, -0.06), (0.18, 0.2, 0.14, -0.28, 0.06, -0.1)):
        box("clump_lump", (0, 0, 0), (sx, sy, sz), _snm, o_).location = (dx, dy, dz)
show_tree(SNOW_SH, FSN - 6, FSN - 1); show_tree(SNOWHAT, FSN, END)
key(SNOWHAT, FSN, scale=(1.5, 1.5, 0.55)); key(SNOWHAT, FSN + 2, scale=(1.05, 1.05, 1.2)); key(SNOWHAT, FSN + 4, scale=(1.15, 1.15, 1.0))
ACT(MK, FSN, 3, sq=0.8, antic=0.0, ease="snap", rarm=(10, 8), relb=12, larm=(4, 6), lelb=12); K(MK, FSN + 6, "back", sq=1.0)
face(MK, "oops", FSN + 2)
puff(FSN, (MPk[0], MPk[1] - 0.1, HILL_Z + 2.1), 0.9, seed=FSN)
blink(MK, FSN + 14); blink(MK, FSN + 22)
CU("09j_button", S9j, END, MK, S9j + 4, dist=2.0, side=0, lens=32, push=0.04, punch=False, shake=0, tz=0.28)
SHOTS[-1]["shake"] = [(FSN, FSN + 6, 0.04)]
E9 = END
print("STORY_END", S9j, "END", END)

# blinks: everyone blinks while acting (the girl everywhere she appears)
for c, seg in ((JJ, [(149, 230), (281, 356), (357, 470), (S5, S5 + 90), (S6, S6 + 60), (S9, S9 + 30)]),
               (MK, [(281, 356), (414, 450), (S6b, S6c + 28), (S7d, E7), (S9g, S9g + 47), (S9i, S9i + 59)]),
               (GL, [(1, 30), (101, 220), (357, 470), (FL + 10, 576), (F6G + 16, E6), (S8c, S8c + 47), (S9, S9d + 20), (S9f2, S9f2 + 29), (S9i, S9i + 59)])):
    for a, b in seg: blinks(c, a, b, every=(40, 70), seed=a)
bake(CHARS, END)
# button gag: the falling clump (world) then the clump stuck on Mikey's head (parented); computed after the bake
for k_ in range(0, 7):
    f_ = FSN - 6 + k_
    hp = head_frame(MK, FSN)[0]
    t = k_/6
    key(SNOW_SH, f_, loc=(hp.x, hp.y, hp.z + 0.36 + 3.2*(1 - t*t)), rot=(0, 0, R(30*(1 - t))))
apply_vis(); apply_blush(); apply_winks(); apply_lashes()
EV = {k: v for k, v in list(globals().items()) if isinstance(v, int) and not isinstance(v, bool) and k[:1].isupper() and len(k) <= 8}
EV.update(dict(FB_=FB, FL_=FL, FH_=FH, FLY_=FLY))
print("EVENTS", json.dumps(EV))
