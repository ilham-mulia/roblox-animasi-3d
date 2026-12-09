"""Props for 'Monster Takut Pada Kucing': house-style cats (rounded toy cats, five coats, sitting or standing), Si Putih
(the 101st cat: a monster in a white cat suit, its tail bent the wrong way, eyes that never blink), its reveal, Si
Pengendap (the thin creature from beyond the fence, a head that is mostly mouth, four small eyes, very long arms), a long
arm reaching over the fence, the town fence with the dark forest, a phone, sandals and the empty white fur.
Everything uses the town kit (projects/studi-gaya/world2.py): Frame, items, surfaces. Models face +Z. A person is
about 5.2 studs tall; a sitting cat about 1.45."""
import math, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "studi-gaya"))
import world2 as W
from world2 import Frame

PINK, NOSE, DARK = "#f2a8b0", "#e07a88", "#1a1418"
COATS = {   # base, patch 1, patch 2 / bib, eye colour
    "calico": ("#f6f1e8", "#e8862a", "#2a2422", "#c8d840"),
    "orange": ("#e8862a", "#c86a1a", "#f6f1e8", "#7ac85a"),
    "tabby":  ("#9a9690", "#5a5652", "#eae6de", "#d8c040"),
    "black":  ("#2e2a2c", "#2e2a2c", "#f0ece4", "#e8d040"),
    "white":  ("#fbf9f4", "#fbf9f4", "#ffffff", "#5ab0e8"),
}


def cat(x, z, yaw=0, s=1.0, y=0.0, coat="calico", pose="sit", eyes="open", glow=0.0, fat=1.0, tail="up", pupils="slit", head_turn=0, head_only=False):
    """a rounded toy cat. pose sit | stand. eyes open | closed | wide. glow: eye glow (night). fat widens the body.
    tail up (a happy curl) | down | wrong (bent forward over its own back: Si Putih). pupils slit | round (uncanny)"""
    base, p1, p2, eye = COATS[coat]
    F, it = Frame(x, y, z, yaw, s), []
    if pose == "stand":   # on four legs, body level
        it += [F.box((0, 0.62, -0.05), (0.56 * fat, 0.5, 1.15), base, bevel=0.2, rough=0.8)]
        for sx in (-1, 1):
            for lz in (0.38, -0.42):
                it += [F.box((sx * 0.17 * fat, 0.22, lz), (0.15, 0.46, 0.17), base, bevel=0.06, rough=0.8),
                       F.sphere((sx * 0.17 * fat, 0.05, lz + 0.04), (0.1, 0.06, 0.12), p2 if coat in ("orange", "black") else base, rough=0.8)]
        hy, hz, tail0 = 1.05, 0.62, (0, 0.72, -0.62)
    else:                 # sitting upright
        it += [F.box((0, 0.48, -0.12), (0.56 * fat, 0.78, 0.66), base, bevel=0.22, rough=0.8)]
        for sx in (-1, 1):
            it += [F.sphere((sx * 0.25 * fat, 0.24, -0.1), (0.22 * fat, 0.24, 0.36), base, rough=0.8),          # haunches
                   F.box((sx * 0.13, 0.25, 0.18), (0.14, 0.5, 0.14), base, bevel=0.06, rough=0.8),             # front legs
                   F.sphere((sx * 0.13, 0.04, 0.24), (0.09, 0.05, 0.11), p2 if coat in ("orange", "black", "tabby") else base, rough=0.8)]
        hy, hz, tail0 = 1.16, 0.12, (0, 0.14, -0.44)
        if coat != "white":   # chest bib
            it.append(F.sphere((0, 0.6, 0.2 * fat), (0.18, 0.24, 0.06), p2, rough=0.8))
    # markings
    if coat == "calico":
        it += [F.sphere((0.2 * fat, 0.68, -0.3), (0.2, 0.18, 0.2), p1, rough=0.8), F.sphere((-0.24 * fat, 0.5, -0.32), (0.14, 0.16, 0.16), p2, rough=0.8)]
    if coat == "tabby":
        for k in range(4):
            it.append(F.box((0, 0.86 - k * 0.16 if pose == "sit" else 0.88, -0.12 - (0 if pose == "sit" else 0.25 * k - 0.35)),
                            (0.58 * fat, 0.045, 0.7 if pose == "sit" else 0.08), p1))
    if coat == "white" and pose == "sit":   # a fluffy ruff under the chin
        it.append(F.sphere((0, 0.86, 0.12), (0.3 * fat, 0.14, 0.26), base, rough=0.95))
    # head: a rounded cube, turned by head_turn degrees
    h0 = len(it)
    H = Frame(*F.p(0, hy, hz), yaw + head_turn, s)
    it += [H.box((0, 0, 0), (0.64, 0.52, 0.5), base, bevel=0.18, rough=0.8)]
    if coat == "calico":
        it += [H.sphere((-0.17, 0.12, 0.2), (0.15, 0.14, 0.07), p1, rough=0.8), H.sphere((0.2, 0.2, 0.12), (0.12, 0.08, 0.12), p2, rough=0.8)]
    if coat == "tabby":
        for k in (-0.1, 0, 0.1):
            it.append(H.box((k, 0.24, 0.1), (0.04, 0.05, 0.2), p1))
    if coat == "white":
        for sx in (-1, 1):
            it.append(H.sphere((sx * 0.31, -0.08, 0.08), (0.1, 0.12, 0.1), base, rough=0.9))
    for sx in (-1, 1):   # muzzle, ears, eyes, whiskers
        it += [H.sphere((sx * 0.075, -0.1, 0.25), (0.1, 0.075, 0.06), p2 if coat != "white" else "#ffffff", rough=0.8),
               H.seg((sx * 0.2, 0.2, -0.02), (sx * 0.27, 0.5, -0.05), 0.13, base, r2=0.015, rough=0.8),
               H.seg((sx * 0.2, 0.22, 0.02), (sx * 0.255, 0.44, -0.0), 0.07, PINK, r2=0.01, rough=0.8)]
        ex = sx * 0.15
        if eyes == "closed":
            it.append(H.box((ex, 0.04, 0.25), (0.14, 0.025, 0.02), "#3a2a24"))
        else:
            big = 1.18 if eyes == "wide" else 1.0
            it += [H.sphere((ex, 0.05, 0.235), (0.095 * big, 0.11 * big, 0.04), eye, glow=glow or None, rough=0.25)]
            if pupils == "round":
                it.append(H.sphere((ex, 0.05, 0.262), (0.062 * big, 0.062 * big, 0.02), "#060406", rough=0.2))
            else:
                it.append(H.sphere((ex, 0.05, 0.262), (0.025, 0.085 * big, 0.02), "#060406", rough=0.2))
            it.append(H.sphere((ex + 0.035, 0.1, 0.275), (0.022, 0.022, 0.01), "#ffffff", rough=0.1))
        for k in (-1, 1):
            it.append(H.seg((sx * 0.13, -0.09 + k * 0.025, 0.27), (sx * 0.42, -0.06 + k * 0.05, 0.27), 0.008, "#fafafa", r2=0.004))
    it.append(H.sphere((0, -0.035, 0.28), (0.045, 0.032, 0.025), NOSE, rough=0.4))
    if head_only:
        return it[h0:]
    # tail
    t0 = tail0
    if tail == "up":
        pts = [t0, (0.06, t0[1] + 0.25, t0[2] - 0.2), (0.12, t0[1] + 0.65, t0[2] - 0.24), (0.06, t0[1] + 0.95, t0[2] - 0.1)]
    elif tail == "down":
        pts = [t0, (0.25, t0[1] - 0.05, t0[2] - 0.15), (0.48, 0.05, t0[2] + 0.1), (0.5, 0.05, t0[2] + 0.45)]
    else:   # wrong: straight up, then folded sharply forward and down over the back, then kinked again
        pts = [t0, (0, t0[1] + 0.85, t0[2] - 0.12), (0, t0[1] + 1.05, t0[2] + 0.35), (0.18, t0[1] + 0.8, t0[2] + 0.55)]
    for a, b in zip(pts, pts[1:]):
        it += [F.seg(a, b, 0.085, base, r2=0.075, rough=0.8), F.sphere(b, 0.08, base, rough=0.8)]
    return it


def kitten(x, z, yaw=0, y=0.0, coat="orange", **kw):
    return cat(x, z, yaw, 0.62, y, coat, **kw)


def carried(x, z, yaw, coat="tabby", s=0.72, **kw):
    """a cat held in front of the chest of an actor standing at (x, z) facing yaw, with the `carry` clip"""
    a = math.radians(yaw)
    fx, fz = math.sin(a), math.cos(a)
    return cat(x + fx * 1.0, z + fz * 1.0, yaw, s, 2.75, coat, **kw)


def si_putih(x, z, yaw=0, s=1.05, y=0.0, glow=0.0, pose="sit", split=0.0, head_turn=0):
    """the 101st cat. Fluffy white, eyes wide with round pupils (it never blinks), its tail bent the wrong way.
    split 0..1: the fur tears open down the front, a dark gap with teeth showing"""
    it = cat(x, z, yaw, s, y, "white", pose, "wide", glow, 1.12, "wrong", "round", head_turn)
    if split > 0:
        F = Frame(x, y, z, yaw, s)
        g = 0.12 + 0.3 * split
        it += [F.box((0, 0.6, 0.18), (g, 0.95, 0.12), DARK, rough=0.9)]
        for k in range(5):   # teeth along both lips of the tear
            ty = 0.25 + k * 0.17
            for sx in (-1, 1):
                it.append(F.seg((sx * g / 2, ty, 0.25), (sx * (g / 2 - 0.09), ty - 0.05, 0.27), 0.04, "#fbf8ee", r2=0.008))
        if split > 0.5:   # a glowing eye in the dark
            it.append(F.sphere((0, 0.95, 0.24), (0.05, 0.05, 0.03), "#f4f0ff", glow=2.0))
    return it


BODY, BODY2 = "#3e2e58", "#5a4678"


def _arm(F, sh, el, wr, r=0.28, fingers=4, spread=1.0, color=BODY):
    """a thin jointed arm with long knuckled fingers, given shoulder, elbow and wrist points in the model's frame"""
    it = [F.seg(sh, el, r, color, r2=r * 0.8, rough=0.6), F.sphere(el, r * 0.85, color, rough=0.6),
          F.seg(el, wr, r * 0.8, color, r2=r * 0.6, rough=0.6), F.sphere(wr, r * 0.7, color, rough=0.6)]
    d = [wr[i] - el[i] for i in range(3)]
    L = math.sqrt(sum(v * v for v in d)) or 1
    d = [v / L for v in d]
    for k in range(fingers):
        o = (k - (fingers - 1) / 2) * 0.32 * spread
        mid = (wr[0] + d[0] * 0.9 + o, wr[1] + d[1] * 0.9 + abs(o) * 0.2, wr[2] + d[2] * 0.9)
        tip = (mid[0] + d[0] * 0.8 + o * 0.6, mid[1] + d[1] * 0.8 - 0.25, mid[2] + d[2] * 0.8)
        it += [F.seg(wr, mid, r * 0.28, color, r2=r * 0.22, rough=0.6), F.sphere(mid, r * 0.24, color, rough=0.6),
               F.seg(mid, tip, r * 0.22, color, r2=0.012, rough=0.6)]
    return it


def pengendap(x, z, yaw=0, s=1.0, y=0.0, mouth=0.8, fur=True, reach=0.5):
    """Si Pengendap: the creature in the cat suit. About 10 studs tall at s 1: thin, hunched, dark violet, a head that is
    mostly mouth (mouth 0..1), four small white eyes in a row, very long arms (reach 0..1 pushes the hands forward).
    fur: torn white fur still hanging from its shoulders, and the cat's face hanging at its chest like a mask"""
    F, it = Frame(x, y, z, yaw, s), []
    for sx in (-1, 1):   # legs bent backwards
        hip, knee, ank = (sx * 0.55, 4.6, -0.2), (sx * 0.75, 2.6, 0.7), (sx * 0.65, 0.7, -0.35)
        it += [F.seg(hip, knee, 0.34, BODY, r2=0.28, rough=0.6), F.sphere(knee, 0.3, BODY, rough=0.6),
               F.seg(knee, ank, 0.26, BODY, r2=0.2, rough=0.6), F.sphere(ank, 0.2, BODY, rough=0.6),
               F.seg(ank, (sx * 0.65, 0.12, 0.55), 0.18, BODY, r2=0.1, rough=0.6)]
    it += [F.sphere((0, 5.1, -0.1), (0.85, 0.8, 0.6), BODY, rough=0.6),                  # hips
           F.sphere((0, 6.6, 0.25), (1.15, 1.35, 0.85), BODY, rough=0.6),                # chest, hunched forward
           F.sphere((0, 6.9, 0.95), (0.75, 0.9, 0.2), BODY2, rough=0.7)]                 # chest plate
    for k in range(5):   # spine knobs
        it.append(F.sphere((0, 5.3 + k * 0.55, -0.55 - 0.1 * math.sin(k)), 0.16, BODY2, rough=0.6))
    for sx in (-1, 1):
        r = reach
        it += _arm(F, (sx * 1.05, 7.4, 0.3), (sx * 2.2, 5.4, 0.6 + 0.8 * r), (sx * 1.9, 3.2 + 1.4 * r, 1.8 + 1.8 * r), 0.26)
    # head: mostly mouth
    hy, hz = 8.8, 1.25
    it += [F.sphere((0, hy, hz), (1.25, 1.15, 1.0), BODY, rough=0.6)]
    mh = 0.25 + 0.8 * mouth
    my = hy - 0.15
    it += [F.sphere((0, my, hz + 0.45), (1.0, mh, 0.62), "#120810", rough=0.9),
           F.sphere((0, my - mh * 0.6, hz + 0.75), (0.5, mh * 0.25, 0.3), "#b04a6a", rough=0.5)]
    for row, n in ((1, 9), (-1, 8)):
        for k in range(n):
            u = (k - (n - 1) / 2) * (1.7 / n)
            ry = my + row * mh * 0.9 * math.sqrt(max(0.0, 1 - (u / 1.0) ** 2))
            L = (0.28 + 0.25 * mouth) * (1.25 if k in (0, n - 1) else 1.0)
            it.append(F.seg((u, ry, hz + 0.95), (u * 0.95, ry - row * L, hz + 1.0), 0.07, "#f4f0e2", r2=0.012, rough=0.35))
    for k in range(4):   # four small eyes in a row above the mouth
        ex = (k - 1.5) * 0.36
        it.append(F.sphere((ex, hy + 0.72 - abs(ex) * 0.12, hz + 0.82), (0.09, 0.07, 0.05), "#f6f2ff", glow=2.2))
    if fur:   # the torn cat suit
        WHT = "#fbf9f4"
        it += [F.sphere((-1.1, 7.6, 0.1), (0.7, 0.45, 0.6), WHT, rough=0.9), F.sphere((1.2, 7.4, -0.1), (0.55, 0.5, 0.55), WHT, rough=0.9),
               F.sphere((0.6, 5.4, 0.45), (0.5, 0.6, 0.35), WHT, rough=0.9), F.sphere((-0.4, 4.8, -0.4), (0.45, 0.5, 0.4), WHT, rough=0.9)]
        it += cat(0.25, 1.35, 8, 1.1, 5.1, "white", "sit", "wide", 0.0, 1.0, "down", "round", head_only=True)   # the cat face, hanging like a mask
    return it


def long_arm(p0, p1, s=1.0, fingers=4):
    """a long thin arm reaching from p0 (behind the fence) to p1 (the hand), bending up and over like a crane"""
    mid = ((p0[0] + p1[0]) / 2, max(p0[1], p1[1]) + 3.0, (p0[2] + p1[2]) / 2)
    F = Frame(0, 0, 0, 0, 1)
    return _arm(F, p0, mid, p1, 0.48 * s, fingers, 1.6, BODY2)


def fence(x0, x1, z, h=4.2, yaw_face=0):
    """the town fence: dark iron bars with stone posts every 6 studs and spiked tops, running along x at depth z"""
    it = []
    n = int(abs(x1 - x0) / 6)
    for k in range(n + 1):
        px = x0 + k * 6 * (1 if x1 > x0 else -1)
        it += [W.item("box", (px, h / 2 + 0.3, z), (0.9, h + 0.6, 0.9), "#9a968c", "stoneBase", bevel=0.05),
               W.item("box", (px, h + 0.75, z), (1.1, 0.3, 1.1), "#c8c2b4", "concrete", bevel=0.05)]
        if k == n:
            break
        for b in range(1, 12):
            bx = px + b * 0.5 * (1 if x1 > x0 else -1)
            it += [W.item("cyl", (bx, h / 2, z), (0.06, h, 0.06), "#26282e", "metal"),
                   W.item("cone", (bx, h + 0.15, z), (0.1, 0.3), "#26282e", "metal")]
        mx = px + 3 * (1 if x1 > x0 else -1)
        for yy in (0.6, h - 0.5):
            it.append(W.item("box", (mx, yy, z), (6, 0.12, 0.1), "#26282e", "metal"))
    return it


def forest(x0, x1, z0, z1, n=40, seed=9):
    """the dark forest beyond the fence: voxel trees with deep green leaves"""
    import random
    R, it = random.Random(seed), []
    for _ in range(n):
        it += W.tree(R.uniform(x0, x1), R.uniform(z0, z1), 1.1 + R.random() * 0.7, seed=R.randint(1, 50), leaf="#2f5a34")
    return it


def phone(x, y, z, yaw=0, lit=True):
    F = Frame(x, y, z, yaw, 1)
    it = [F.box((0, 0, 0), (0.34, 0.62, 0.05), "#1a1a1e", bevel=0.03)]
    if lit:
        it.append(F.box((0, 0.02, 0.03), (0.28, 0.5, 0.01), "#6ab0ff", glow=1.6))
        it.append(F.sphere((0.08, 0.22, 0.04), 0.025, "#ff3a3a", glow=3))   # the red recording dot
    return it


def sandals(x, z, n=5, seed=2):
    import random
    R, it = random.Random(seed), []
    cols = ["#e8485a", "#3a7ac8", "#f2c230", "#2f9a6a", "#e8762a", "#8a4ab8"]
    for k in range(n):
        F = Frame(x + R.uniform(-0.8, 0.8), 0.05, z + R.uniform(-0.6, 0.6), R.uniform(0, 360), 1)
        c = cols[k % len(cols)]
        it += [F.box((0, 0, 0), (0.32, 0.07, 0.75), c, bevel=0.03), F.box((0, 0.07, 0.15), (0.3, 0.05, 0.06), "#f6f3ec")]
    return it


def empty_fur(x, z, yaw=0):
    """the empty white cat suit lying flat on the road, like an old jacket, its face looking up"""
    F, it = Frame(x, 0, z, yaw, 1), []
    WHT = "#f6f3ec"
    it.append(F.sphere((0, 0.1, 0), (0.75, 0.11, 1.0), WHT, rough=0.95))                  # the flat, empty body
    for sx in (-1, 1):                                                                     # four flat legs
        it += [F.sphere((sx * 0.85, 0.07, 0.75), (0.45, 0.07, 0.24), WHT, rough=0.95),
               F.sphere((sx * 0.85, 0.07, -0.75), (0.45, 0.07, 0.26), WHT, rough=0.95)]
    it += [F.seg((0, 0.07, -0.95), (0.5, 0.06, -1.8), 0.12, WHT, r2=0.1, rough=0.95),         # the limp tail
           F.seg((0.5, 0.06, -1.8), (1.2, 0.06, -2.0), 0.1, WHT, r2=0.08, rough=0.95)]
    it += [F.box((0.05, 0.12, -0.1), (0.08, 0.03, 1.3), "#d8d2c6")]                          # the torn seam
    H = cat(0, 0, 0, 1.0, -0.9, "white", "sit", "wide", 0, 1.0, "down", "round", head_only=True)
    for h in H:   # the empty head lying at the front, still staring
        px, py, pz = h["pos"]
        lx, lz = px, pz + 1.05
        a = math.radians(yaw)
        h["pos"] = [round(x + lx * math.cos(a) + lz * math.sin(a), 3), py, round(z - lx * math.sin(a) + lz * math.cos(a), 3)]
        h["rotY"] = round(h.get("rotY", 0) + yaw, 2)
        it.append(h)
    return it


def cart(x, z, yaw=0, cat_coat="orange"):
    """a meatball-soup cart (gerobak bakso): a glass-topped cabinet on two bicycle wheels, a roof, a cat sitting on top"""
    F, it = Frame(x, 0, z, yaw, 1), []
    it += [F.box((0, 1.6, 0), (3.2, 1.6, 1.5), "#e8e2d2", "wood", bevel=0.06), F.box((0, 2.75, 0), (3.0, 0.7, 1.3), "#bfe0f0", "glass"),
           F.box((0, 4.3, 0), (3.6, 0.15, 1.9), "#d8463a", bevel=0.05), F.box((0, 1.6, 0.76), (2.6, 0.5, 0.02), "#d8463a")]
    for sx in (-1.2, 1.2):
        it.append(F.cyl((sx, 3.55, 0.8), 0.06, 1.4, "#c8c2b4"))
        it.append(F.cyl((sx, 3.55, -0.8), 0.06, 1.4, "#c8c2b4"))
    for sz in (-0.8, 0.8):
        it.append(W.item("cyl", F.p(-0.9, 0.7, sz), (0.7, 0.12, 0.7), "#26282e", rot=(90, yaw, 0)))
    it.append(F.seg((1.6, 1.2, 0), (2.6, 1.3, 0), 0.06, "#8a6a4a"))
    it += cat(x, z, yaw, 0.85, 3.12, cat_coat, eyes="closed")
    return it


def gate(z, w=12):
    """the closed iron gate across the main road, with a guard booth on the town side"""
    it = []
    for k in range(int(w / 0.5)):
        bx = -w / 2 + 0.25 + k * 0.5
        it += [W.item("cyl", (bx, 2.4, z), (0.07, 4.8, 0.07), "#26282e", "metal"), W.item("cone", (bx, 4.95, z), (0.11, 0.3), "#c8a040", "metal")]
    it += [W.item("box", (0, 0.6, z), (w, 0.14, 0.12), "#26282e", "metal"), W.item("box", (0, 4.2, z), (w, 0.14, 0.12), "#26282e", "metal")]
    it += [W.item("box", (12.0, 1.6, z - 4), (3, 3.2, 3), "#f2ead8", "plaster", bevel=0.08), W.item("box", (12.0, 3.35, z - 4), (3.6, 0.3, 3.6), "#2a3a5a", bevel=0.05),
           W.item("box", (10.48, 1.9, z - 4), (0.05, 1.0, 1.8), "#bfe0f0", "glass")]
    return it


def bridge(x, z, yaw=0, L=10.0):
    """a small footbridge over a dry ditch: stone abutments, a plank deck, railings; room underneath to crouch"""
    F, it = Frame(x, 0, z, yaw, 1), []
    it += [F.box((0, -0.3, 0), (3.6, 0.4, L - 2), "#6a5a44", "stoneBase"),                     # the ditch floor (sunk)
           F.box((0, 2.6, 0), (3.2, 0.3, L), "#a07850", "wood", bevel=0.04)]
    for sz in (-1, 1):
        it.append(F.box((0, 1.2, sz * (L / 2 - 0.6)), (3.6, 2.4, 1.2), "#9a968c", "stoneBase", bevel=0.05))
    for sx in (-1, 1):
        it.append(F.box((sx * 1.55, 3.55, 0), (0.12, 0.12, L), "#7a5a3a", "wood"))
        for k in range(6):
            it.append(F.box((sx * 1.55, 3.15, -L / 2 + 0.5 + k * (L - 1) / 5), (0.14, 0.9, 0.14), "#7a5a3a", "wood"))
    return it


def eyes_in_dark(cx, cz, n=8, seed=5, y=(1.0, 4.0), spread=(30, 20)):
    """pairs of glowing eyes among the trees"""
    import random
    R, it = random.Random(seed), []
    for _ in range(n):
        x, yy, z = cx + R.uniform(-spread[0], spread[0]), R.uniform(*y), cz + R.uniform(-spread[1], spread[1])
        for sx in (-0.25, 0.25):
            it.append(W.item("sphere", (x + sx, yy, z), (0.12, 0.08, 0.05), "#f4f0ff", glow=2.5))
    return it
