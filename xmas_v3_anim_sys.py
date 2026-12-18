# ---- v2 animation system (exec'd inside scene_xmas_v2.py) ----
# Per-character timelines of partial key poses with per-key easing (snap / back overshoot / smooth / in / lin / hold),
# auto anticipation, additive layers (speed-matched step cycles = no foot sliding, sobs, tremble), baked every frame.
def fwd(yaw): return Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0))
CH = ("x", "y", "z", "yaw", "pitch", "roll", "ra0", "ra1", "la0", "la1", "relb", "lelb", "rleg", "lleg", "rknee", "lknee", "hn", "ht", "hl", "lean", "sq")
LIMBS = ("ra0", "ra1", "la0", "la1", "relb", "lelb", "rleg", "lleg", "rknee", "lknee", "hn", "ht", "hl", "lean")
NEUTRAL = dict(ra0=4, ra1=6, la0=4, la1=6, relb=12, lelb=12, rleg=0, lleg=0, rknee=0, lknee=0, hn=0, ht=0, hl=0, lean=0, sq=1.0, pitch=0, roll=0)
def PZ(**kw):
    """pose dict in the old vocabulary -> channel dict (rarm=(fwd,out) etc.)"""
    d = {}
    for k, v in kw.items():
        if k == "rarm": d["ra0"], d["ra1"] = v
        elif k == "larm": d["la0"], d["la1"] = v
        elif k == "head": d["hn"], d["ht"], d["hl"] = v
        elif k == "squash": d["sq"] = v
        else: d[k] = v
    return d
POSES = {
    "idle": PZ(), "hold_cake": PZ(rarm=(68, 6), larm=(68, 6), relb=38, lelb=38), "carry": PZ(rarm=(62, 4), larm=(62, 4), relb=45, lelb=45),
    "cheer": PZ(rarm=(155, -40), larm=(155, -40), relb=8, lelb=8), "fists": PZ(rarm=(70, 30), larm=(70, 30), relb=95, lelb=95),
    "shock": PZ(rarm=(70, 65), larm=(70, 65), relb=50, lelb=50, lean=-8), "hands_mouth": PZ(rarm=(118, 18), larm=(118, 18), relb=125, lelb=125),
    "love": PZ(rarm=(40, 10), larm=(40, 10), relb=95, lelb=95), "point": PZ(rarm=(85, 2), relb=4),
    "thumbs": PZ(rarm=(75, 12), relb=95, larm=(10, 8), lelb=20), "idea": PZ(rarm=(150, -30), relb=15),
    "hips": PZ(rarm=(25, 40), larm=(25, 40), relb=95, lelb=95), "facepalm": PZ(rarm=(122, -4), relb=112, hn=15),
    "scratch": PZ(rarm=(140, 10), relb=120, larm=(10, 6)), "sled": PZ(rleg=110, lleg=110, rknee=60, lknee=60, rarm=(45, 8), larm=(45, 8), relb=30, lelb=30, lean=8),
    "sled_cake": PZ(rleg=110, lleg=110, rknee=60, lknee=60, rarm=(62, 4), larm=(62, 4), relb=45, lelb=45, lean=8),
    "sit": PZ(rleg=88, lleg=88, rknee=84, lknee=84, rarm=(18, 2), larm=(18, 2), relb=30, lelb=30),
    "pull": PZ(rarm=(-35, 10), relb=10, larm=(30, 8), lelb=40, lean=16), "reach": PZ(rarm=(95, 0), relb=8, larm=(95, 0), lelb=8),
    "fly": PZ(rarm=(160, -10), larm=(160, -10), relb=5, lelb=5, rleg=-20, lleg=10, rknee=30, lknee=30),
    "sprawl": PZ(rarm=(170, -20), larm=(170, -20), relb=10, lelb=10, rleg=0, lleg=0),
    "lie": PZ(rarm=(35, 70), larm=(35, 70), relb=10, lelb=10), "wave": PZ(rarm=(150, -28), relb=30),
    "shrug": PZ(rarm=(40, 50), larm=(40, 50), relb=100, lelb=100, hl=12),
    "tangled": PZ(rarm=(20, 20), larm=(20, 20), relb=20, lelb=20, hn=-4),
}
class TL:
    def __init__(self, c): self.c = c; self.k = []; self._n = -1   # (f, dict, ease)
    def state(self, f):
        """full channel state at frame f from the keys so far"""
        if not self.k: return dict(NEUTRAL, x=0, y=0, z=0, yaw=0)
        if self._n != len(self.k):
            ks = sorted(self.k, key=lambda a: a[0])
            st = dict(NEUTRAL, x=0, y=0, z=0, yaw=0); full = []
            for fk, d, e in ks:
                st = dict(st); st.update(d); full.append((fk, st, e))
            self._full = full; self._n = len(self.k)
        full = self._full
        if f <= full[0][0]: return dict(full[0][1])
        for (fa, sa, ea), (fb, sb, eb) in zip(full, full[1:]):
            if fa <= f < fb:
                t = (f - fa)/(fb - fa); w = EASE[eb](t)
                return {ch: sa[ch] + (sb[ch] - sa[ch])*w for ch in CH}
        return dict(full[-1][1])
TLS = {}
def tl(c):
    if c.name not in TLS: TLS[c.name] = TL(c)
    return TLS[c.name]
def _back(t, s=1.9): t -= 1; return t*t*((s + 1)*t + s) + 1
EASE = {"lin": lambda t: t, "smooth": lambda t: t*t*(3 - 2*t), "snap": lambda t: 1 - (1 - t)**3, "back": _back,
        "in": lambda t: t*t, "hold": lambda t: 0.0, "soft_back": lambda t: _back(t, 1.0)}
def _expand(kw):
    d = {}
    pose_name = kw.pop("pose", None)
    if pose_name:
        d.update({k: NEUTRAL[k] for k in LIMBS}); d.update(POSES[pose_name])
    loc = kw.pop("loc", None)
    if loc is not None:
        d["x"], d["y"] = loc[0], loc[1]
        if len(loc) > 2: d["z"] = loc[2]
    d.update(PZ(**kw)); return d
def K(c, f, ease="snap", **kw):
    """set a key pose at frame f (partial; channels not given carry over)"""
    tl(c).k.append((f, _expand(kw), ease))
def HOLD(c, f, n=None):
    """hold the current pose from f (to f+n)"""
    st = tl(c).state(f); d = {ch: st[ch] for ch in CH}
    tl(c).k.append((f, d, "smooth"))
    if n: tl(c).k.append((f + n, dict(d), "smooth"))
def ACT(c, f, n=6, antic=0.22, ease="back", sq=0.93, settle=None, **kw):
    """pose-to-pose move starting at f: hold -> anticipation (opposite, squash) -> overshoot -> settle on the target at f+n"""
    cur = tl(c).state(f); tgt = dict(cur); tgt.update(_expand(dict(kw)))
    tl(c).k.append((f, {ch: cur[ch] for ch in CH}, "smooth"))
    na = max(2, int(round(n*0.38)))
    if antic > 0:
        an = {ch: cur[ch] - antic*(tgt[ch] - cur[ch]) for ch in LIMBS}
        an["sq"] = sq
        tl(c).k.append((f + na, an, "smooth"))
    d = {ch: tgt[ch] for ch in CH}; d["sq"] = tgt.get("sq", 1.0) if "sq" in kw or "squash" in kw else 1.0
    tl(c).k.append((f + n, d, ease))
def TURN(c, f, yaw, n=4, **kw):
    """snappy head-led turn (3-5 frames): head leads by 1-2 frames"""
    cur = tl(c).state(f)
    dy = yaw - cur["yaw"]
    while dy > 180: dy -= 360
    while dy < -180: dy += 360
    K(c, f, "smooth", hn=cur["hn"]); K(c, f + 2, "snap", ht=max(-35, min(35, dy*0.5)))
    K(c, f + n, "back", yaw=cur["yaw"] + dy, ht=kw.pop("ht", 0), **kw)
def MOVE(c, f0, f1, p1, yaw=None, ease="smooth", **kw):
    """travel to p1 between f0 and f1 (step cycles are added from the actual speed)"""
    cur = tl(c).state(f0)
    K(c, f0, "smooth", x=cur["x"], y=cur["y"])
    if yaw is None:
        yaw = math.degrees(math.atan2(p1[0] - cur["x"], -(p1[1] - cur["y"])))
    K(c, f1, ease, loc=p1, yaw=yaw, **kw)
def face_yaw(p, q, off=0.0): return math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1]))) + off

# ---- additive layers ----
LAYERS = {}   # name -> list of (f0, f1, fn(f, st) -> None mutating st)
def layer(c, f0, f1, fn): LAYERS.setdefault(c.name, []).append((f0, f1, fn))
STEPS = {}    # name -> list of (f0, f1, run, arms)
def steps(c, f0, f1, run=False, arms=True, amp=None):
    STEPS.setdefault(c.name, []).append((f0, f1, run, arms, amp))
FOOTFALLS = {"JJ": [], "Mikey": [], "Girl": []}
def sob(c, f0, f1, period=14, amp=1.0):
    def fn(f, st):
        u = (f - f0)/period*2*math.pi
        st["hn"] += amp*(4*max(0, math.sin(u))); st["lean"] += amp*3*max(0, math.sin(u)); st["sq"] *= 1 - amp*0.02*max(0, math.sin(u))
        st["ra1"] += amp*3*math.sin(u)
    layer(c, f0, f1, fn)
def tremble(c, f0, f1, amp=1.5):
    rr = random.Random(f0)
    J = {f: (rr.uniform(-1, 1), rr.uniform(-1, 1)) for f in range(f0, f1 + 1)}
    def fn(f, st):
        a, b = J[f]; st["ht"] += amp*a; st["hl"] += amp*b; st["x"] += 0.006*amp*a
    layer(c, f0, f1, fn)
def bob(c, f0, f1, period=10, amp=0.07, lift=0.0):
    """happy bounce: squash on each landing, small hop if lift"""
    def fn(f, st):
        u = ((f - f0) % period)/period
        st["sq"] *= 1 - amp*max(0, math.cos(2*math.pi*u)); st["z"] += lift*max(0, math.sin(2*math.pi*u))
    layer(c, f0, f1, fn)
def sway(c, f0, f1, period=36, deg=6):
    def fn(f, st):
        s_ = math.sin(2*math.pi*(f - f0)/period); st["hl"] += deg*1.6*s_; st["yaw"] += deg*s_*0.6; st["lean"] += 2*s_
    layer(c, f0, f1, fn)
def wave_layer(c, f0, f1, period=8, arm="r"):
    def fn(f, st):
        e = 25 + 30*(0.5 + 0.5*math.sin(2*math.pi*(f - f0)/period))
        st["relb" if arm == "r" else "lelb"] = e; st["ra1" if arm == "r" else "la1"] += 12*math.sin(2*math.pi*(f - f0)/period)
    layer(c, f0, f1, fn)
def hammer(c, f0, f1, period=6, arm="r", amp=28):
    """placing / building action: quick chops of the arm"""
    def fn(f, st):
        u = ((f - f0) % period)/period; k = math.sin(math.pi*u)**2
        if arm in "rb": st["ra0"] += amp*k; st["relb"] += 20*k
        if arm in "lb": st["la0"] += amp*k; st["lelb"] += 20*k
        st["hn"] += 3*k
    layer(c, f0, f1, fn)

LEG = 0.73
def bake(chars, end):
    for c in chars:
        T = tl(c)
        base = [None] + [T.state(f) for f in range(1, end + 2)]
        st_all = [None] + [dict(b) for b in base[1:]]
        # step cycles from real speed
        for (f0, f1, run, arms, amp_) in STEPS.get(c.name, []):
            amp = amp_ or (42 if run else 28); ph = 0.0; stride = 2*LEG*math.sin(math.radians(amp))
            last_side = None
            for f in range(f0, min(f1, end) + 1):
                a, b = base[f], base[min(end, f + 1)]
                v = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
                ph += math.pi*v/stride
                fade = min(1.0, (f - f0 + 1)/3, (f1 - f + 1)/3)
                s, co = math.sin(ph), math.cos(ph)
                st = st_all[f]; A = amp*fade
                st["rleg"] += A*s; st["lleg"] -= A*s
                st["rknee"] += fade*(8 + (62 if run else 34)*max(0, co)); st["lknee"] += fade*(8 + (62 if run else 34)*max(0, -co))
                if arms:
                    st["ra0"] += -A*0.85*s; st["la0"] += A*0.85*s
                    if run: st["relb"] = max(st["relb"], 70*fade); st["lelb"] = max(st["lelb"], 70*fade)
                st["z"] += fade*(0.07 if run else 0.035)*abs(co)
                st["lean"] += fade*(14 if run else 3); st["hl"] += fade*2.5*s
                side = s > 0
                if last_side is not None and side != last_side and v > 0.01: FOOTFALLS[c.name].append(f)
                last_side = side
        for (f0, f1, fn) in LAYERS.get(c.name, []):
            for f in range(max(1, f0), min(f1, end) + 1): fn(f, st_all[f])
        for f in range(1, end + 1):
            st = st_all[f]
            pose(c, f, (st["x"], st["y"], st["z"]), st["yaw"], rarm=(st["ra0"], st["ra1"]), larm=(st["la0"], st["la1"]), relb=st["relb"], lelb=st["lelb"],
                 rleg=st["rleg"], lleg=st["lleg"], rknee=st["rknee"], lknee=st["lknee"], head=(st["hn"], st["ht"], st["hl"]), lean=st["lean"], squash=st["sq"],
                 root_rot=(R(st["pitch"]), R(st["roll"]), R(st["yaw"])))

SHOTS = []
def shot(name, f0, f1, path, lens=35, fstop=None, shake=(), focus=None):
    SHOTS.append(dict(name=name, f0=f0, f1=f1, path=path, lens=lens, fstop=fstop, shake=shake, focus=focus))
def PK(keys): return [(f, (tuple(l), tuple(t))) for f, l, t in keys]
