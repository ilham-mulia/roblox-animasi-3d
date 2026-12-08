"""Monster preview: 12 original monsters built from avatars + `props` primitives, one shot each.
usage: .venv/Scripts/python projects/monster/make_story.py"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

cast = {}
for g in ("g1", "g2", "g3", "g4"):
    cast.update(json.load(open(os.path.join(ROOT, "projects", "karakter", g, "cast.json"), encoding="utf-8-sig")))
BLACK = "#0c0c10"
cast.update({
    "zombi1": {"skin": "#8fb070", "hair": {"style": "tufts", "color": "#3a3a2a"},
               "outfit": {"torso": {"kind": "plaid", "color": "#6a6a5a", "color2": "#3a3a30"},
                          "sleeves": {"color": "#6a6a5a", "length": 0.4}, "legs": {"color": "#4a4a5a", "length": 0.7, "shoes": "#2a2a2a"}}},
    "zombi2": {"skin": "#7aa060", "hair": {"style": "long", "color": "#2a2a20"},
               "outfit": {"torso": {"kind": "stripes", "color": "#7a5a7a", "color2": "#b8b0a0", "bands": 5},
                          "sleeves": {"color": "#7a5a7a", "length": 0.6}, "legs": {"color": "#3a3040", "shoes": "#2a2a2a"}}},
    "zombi3": {"skin": "#9ab878", "hair": {"style": "bald", "color": "#3a3a2a"},
               "outfit": {"torso": {"kind": "plain", "color": "#a09a80"},
                          "sleeves": {"color": "#a09a80", "length": 0.5}, "legs": {"color": "#5a5040", "length": 0.8, "shoes": "#2a2a2a"}}},
    "bayangan": {"skin": BLACK, "hair": {"style": "bald", "color": BLACK},
                 "outfit": {"torso": {"kind": "plain", "color": BLACK}, "legs": {"color": BLACK, "shoes": BLACK}}},
})
json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)


# ---------------------------------------------------------------- primitive helpers
def box(pos, size, color, rot=(0, 0, 0), glow=0):
    d = {"shape": "box", "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "color": color}
    if any(rot):
        d["rotX"], d["rotY"], d["rotZ"] = [round(r, 2) for r in rot]
    if glow:
        d["glow"] = glow
    return d


def cyl(pos, r, h, color, rot=(0, 0, 0), r2=None, glow=0):
    d = box(pos, (r, h, r if r2 is None else r2), color, rot, glow)
    d["shape"] = "cyl"
    return d


def orient(p1, p2):
    """rotation (degrees) that turns the +Y axis from p1 toward p2, the length and the midpoint"""
    v = [p2[i] - p1[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in v))
    vx, vy, vz = (x / L for x in v)
    rz = math.acos(max(-1, min(1, vy)))
    ry = math.atan2(vz, -vx) if math.sin(rz) > 1e-6 else 0
    mid = [(p1[i] + p2[i]) / 2 for i in range(3)]
    return (0, math.degrees(ry), math.degrees(rz)), L, mid


def seg(p1, p2, t, color, round_=False, t2=None, glow=0):
    """a limb from p1 to p2: a box of thickness t, or a cylinder (radius t at p1, t2 at p2)"""
    rot, L, mid = orient(p1, p2)
    if round_:
        return cyl(mid, t2 if t2 is not None else t, L, color, rot, r2=t, glow=glow)
    return box(mid, (t, L, t), color, rot, glow)


def humanoid(x, z, s, c, reach=False):
    """a blocky giant facing the camera (+Z), 5.4*s tall"""
    it = [box((x - 0.5 * s, s, z), (0.95 * s, 2 * s, s), c["legs"]),
          box((x + 0.5 * s, s, z), (0.95 * s, 2 * s, s), c["legs"]),
          box((x, 3 * s, z), (2 * s, 2 * s, s), c["torso"]),
          box((x, 4.7 * s, z), (1.4 * s, 1.4 * s, 1.4 * s), c["head"]),
          box((x - 0.35 * s, 4.9 * s, z + 0.71 * s), (0.3 * s, 0.3 * s, 0.05 * s), c["eye"], glow=c.get("eyeGlow", 0)),
          box((x + 0.35 * s, 4.9 * s, z + 0.71 * s), (0.3 * s, 0.3 * s, 0.05 * s), c["eye"], glow=c.get("eyeGlow", 0)),
          box((x, 4.35 * s, z + 0.71 * s), (0.7 * s, 0.16 * s, 0.05 * s), c["mouth"], glow=c.get("mouthGlow", 0))]
    for sx in (-1, 1):
        if reach:
            it.append(seg((x + sx * 1.5 * s, 3.6 * s, z - 0.3 * s), (x + sx * 1.4 * s, 3.9 * s, z + 2.2 * s), s, c["arms"]))
        else:
            it.append(box((x + sx * 1.5 * s, 3 * s, z), (s, 2 * s, s), c["arms"]))
    return it


def A(ch, x, z, yaw=0, face="neutralTalk", clip=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    if clip:
        a["clips"] = [{"clip": clip, "at": -30}]
    return a


def cam(pos, target, fov=47):
    d = [target[i] - pos[i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in d))
    step = min(0.04 * n, 0.6) / n
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target},
                                 {"u": 1, "pos": [pos[i] + d[i] * step for i in range(3)], "target": target, "ease": "linear"}]}


def props(items):
    return {"type": "props", "items": items}



STONE = {"legs": "#6e6c68", "torso": "#7e7c76", "arms": "#74726c", "head": "#8a8880", "eye": "#ffb030", "eyeGlow": 3, "mouth": "#2a2a2a"}
LAVA = {"legs": "#2a2422", "torso": "#332a26", "arms": "#2e2622", "head": "#3a302a", "eye": "#ffd040", "eyeGlow": 4, "mouth": "#ff6a20", "mouthGlow": 3}
MARBLE = {"legs": "#e8e4dc", "torso": "#eeeae2", "arms": "#e4e0d8", "head": "#f2eee6", "eye": "#2ae0e0", "eyeGlow": 2.5, "mouth": "#2a2a30"}


def cracks(x, z, s, color, glow, pieces):
    return [box((x + dx * s, y * s, z + 0.52 * s), (w * s, h * s, 0.04 * s), color, (0, 0, r), glow) for dx, y, w, h, r in pieces]


def cube():
    x, y, z, s = 0.0, 8.0, -12.0, 5.0
    it = [box((x, y, z), (s, s, s), "#1a1a24"),
          box((x, y, z + s / 2 + 0.02), (2.8, 1.7, 0.1), "#f4f4f4"), box((x, y, z + s / 2 + 0.06), (1.3, 1.3, 0.1), "#2ae0e0", glow=2),
          box((x, y, z + s / 2 + 0.1), (0.55, 0.55, 0.1), "#050505")]
    h = s / 2
    for a in (-h, h):
        for b in (-h, h):
            it += [box((x, y + a, z + b), (s + 0.3, 0.18, 0.18), "#2ae0e0", glow=2.5),
                   box((x + a, y, z + b), (0.18, s + 0.3, 0.18), "#2ae0e0", glow=2.5),
                   box((x + a, y + b, z), (0.18, 0.18, s + 0.3), "#2ae0e0", glow=2.5)]
    for k in range(6):
        ang = k / 6 * 2 * math.pi
        it.append(box((x + 5.5 * math.cos(ang), y + 1.5 * math.sin(ang * 2), z + 5.5 * math.sin(ang)), (0.9, 0.9, 0.9), "#2ae0e0", (30 * k, 45, 20), glow=1.5))
    return it

# ---------------------------------------------------------------- the monsters (v2: spikes, glow, "something wrong")
def cone(base, tip, r, color, glow=0):
    """a spike: radius r at base, a point at tip"""
    return seg(base, tip, r, color, round_=True, t2=0.01, glow=glow)


def worm():
    it, n, x0, z0 = [], 18, -2.0, -13.0
    pts = [(x0, 23 * math.sin(t * math.pi / 2) - 2, z0 + 10 * (1 - math.cos(t * math.pi / 2))) for t in (i / n for i in range(n + 1))]
    for i in range(n):
        r = 3.2 - 0.6 * i / n
        it.append(seg(pts[i], pts[i + 1], r, "#c47a6a" if i % 2 else "#9a5248", round_=True, t2=r - 0.03))
        if i % 2 == 0 and i > 1:
            px, py, pz = pts[i]
            for sx in (-1, 1):
                it.append(cone((px + sx * r * 0.8, py, pz - 0.5), (px + sx * (r + 2.2), py + 1.2, pz - 1.6), 0.55, "#3a2220"))
            it.append(cone((px, py, pz - r * 0.8), (px, py + 1.0, pz - r - 2.0), 0.6, "#3a2220"))
    hx, hy, hz = pts[-1]
    it.append(cyl((hx, hy, hz + 0.9), 2.7, 0.7, "#9a5248", (90, 0, 0)))
    it.append(cyl((hx, hy, hz + 1.3), 2.1, 0.2, "#ff3a1a", (90, 0, 0), glow=1.2))
    it.append(cyl((hx, hy, hz + 1.35), 1.0, 0.2, "#1a0404", (90, 0, 0)))
    for k in range(14):
        a = k / 14 * 2 * math.pi
        it.append(cone((hx + 2.3 * math.cos(a), hy + 2.3 * math.sin(a), hz + 1.4), (hx + 1.1 * math.cos(a), hy + 1.1 * math.sin(a), hz + 2.2), 0.3, "#f4f0e0"))
    for k in range(10):
        a = k / 10 * 2 * math.pi
        it.append(box((x0 + 4.5 * math.cos(a), 0.5, z0 + 4.5 * math.sin(a)), (2.6, 1.0 + (k % 3) * 0.5, 2.2), "#6a5444", (0, math.degrees(a), 14)))
    return it


def giant():
    x, z, s = 1.0, -30.0, 3.6
    it = humanoid(x, z, s, STONE, reach=True)
    for sx in (-1, 1):
        for dx, h in ((0.2, 3.5), (0.7, 2.6), (-0.3, 2.2)):
            base = (x + sx * (1.5 + dx * 0.4) * s, 4.0 * s, z)
            it.append(cone(base, (base[0] + sx * dx * 2, base[1] + h, base[2] - 0.5), 1.0, "#5ad0f0", glow=1.2))
    for dx in (-0.4, 0, 0.4):
        it.append(cone((x + dx * s, 5.35 * s, z), (x + dx * s * 1.6, 5.35 * s + 2.6 - abs(dx) * 2, z), 0.7, "#5ad0f0", glow=1.2))
    it += cracks(x, z, s, "#5ad0f0", 1.5, [(-0.4, 3.3, 0.08, 1.2, 25), (0.35, 2.6, 0.07, 0.9, -30), (-0.5, 1.0, 0.08, 1.0, 10)])
    it += [box((x - 1.0 * s, 3.9 * s, z + 0.3), (1.2, 2.2, 3.7), "#4a6a3a"), box((x + 0.4 * s, 5.45 * s, z), (3, 0.6, 3), "#4a6a3a")]
    return it


def shadow_man(x, z, s=1.35):
    c = "#08080a"
    it = [box((x - 0.45 * s, 1.1 * s, z), (0.7 * s, 2.2 * s, 0.8 * s), c), box((x + 0.45 * s, 1.1 * s, z), (0.7 * s, 2.2 * s, 0.8 * s), c),
          box((x, 3.2 * s, z), (1.7 * s, 2.0 * s, 0.8 * s), c), box((x, 4.9 * s, z), (1.3 * s, 1.4 * s, 1.2 * s), c),
          box((x - 0.3 * s, 5.05 * s, z + 0.61 * s), (0.2 * s, 0.2 * s, 0.04), "#ffffff", glow=3),
          box((x + 0.3 * s, 5.05 * s, z + 0.61 * s), (0.2 * s, 0.2 * s, 0.04), "#ffffff", glow=3),
          box((x, 4.55 * s, z + 0.61 * s), (1.05 * s, 0.1 * s, 0.04), "#ffffff", glow=2.5)]
    for sx in (-1, 1):
        it.append(box((x + sx * 1.15 * s, 2.5 * s, z), (0.55 * s, 3.4 * s, 0.6 * s), c))
        for f in (-0.15, 0.15):
            it.append(cone((x + sx * 1.15 * s + f * s, 0.85 * s, z), (x + sx * 1.2 * s + f * s * 1.5, 0.15 * s, z + 0.2), 0.08 * s, c))
    return it


def spider():
    it, cz = [], -13.0
    it += [box((0, 6.2, cz - 4), (7, 5, 8), "#2a1e2e"), box((0, 8.75, cz - 4), (2.2, 0.15, 5), "#c02a2a", glow=0.8),
           box((0, 5, cz + 1.5), (5, 3.5, 5), "#34263a")]
    for k in range(4):
        zz = cz - 1 - k * 2
        it.append(cone((0, 8.6, zz), (0, 11.2 - k * 0.3, zz - 0.8), 0.6, "#c02a2a", glow=0.6))
    for ex, ey, s in ((-0.9, 5.8, 0.75), (0.9, 5.8, 0.75), (-1.9, 6.1, 0.4), (1.9, 6.1, 0.4), (-0.5, 6.6, 0.35), (0.5, 6.6, 0.35), (-1.5, 5.2, 0.3), (1.5, 5.2, 0.3)):
        it.append(box((ex, ey, cz + 4.05), (s, s, 0.12), "#ff2a2a", glow=2.5))
    for sx in (-1, 1):
        it.append(cone((sx * 0.8, 4.1, cz + 3.8), (sx * 0.4, 2.2, cz + 4.8), 0.5, "#e8e0d0"))
        for i in range(4):
            hip = (sx * 2.3, 5, cz + 2.5 - i * 1.6)
            knee = (sx * 8, 10.5, cz + (1.5 - i) * 4.2)
            foot = (sx * 12, 0, cz + (1.5 - i) * 6.5)
            it += [seg(hip, knee, 0.85, "#2a1e2e"), cone(knee, foot, 0.6, "#2a1e2e"),
                   cone(knee, (knee[0] + sx * 0.6, knee[1] + 1.6, knee[2]), 0.35, "#c02a2a")]
    return it


def slime():
    x, z, c = 3.0, -22.0, "#6ed05a"
    it = [box((x, 3, z), (12, 6, 10), c, glow=0.25), box((x, 7.9, z), (9, 3.8, 8), c, glow=0.25),
          box((x, 10.8, z), (6, 2.2, 5.4), c, glow=0.25)]
    for ex in (-1.8, 1.8):
        it += [box((x + ex, 8.6, z + 4.05), (1.8, 2.2, 0.12), "#ffffff"), box((x + ex * 0.8, 8.3, z + 4.13), (0.8, 1.0, 0.1), "#101010")]
    it.append(box((x, 11.2, z + 2.75), (1.2, 1.2, 0.12), "#ffffff"))
    it.append(box((x, 11.1, z + 2.83), (0.5, 0.6, 0.1), "#101010"))
    it.append(box((x, 5.4, z + 5.05), (6.5, 1.8, 0.12), "#1e4a18"))
    for k in range(6):
        tx = x - 2.8 + k * 1.1
        it.append(cone((tx, 6.25, z + 5.1), (tx, 5.3, z + 5.15), 0.3, "#f4f0e0"))
    for dx, h in ((-4.5, 1.6), (-1.0, 2.2), (2.6, 1.3), (5.2, 1.9)):
        it.append(cone((x + dx, 6.0, z + 5.0), (x + dx, 6.0 - h, z + 5.0), 0.4, c, glow=0.25))
    for bx, by in ((-2.5, 2.2), (3.4, 3.4), (0.4, 10.6), (-3.6, 7.2)):
        it.append(box((x + bx, by, z + 5.03), (0.7, 0.7, 0.1), "#c8f8b8", glow=0.6))
    it += [box((x + 4.2, 3.0, z + 5.02), (1.6, 0.4, 0.08), "#e8e0d0"), box((x + 4.2, 2.4, z + 5.02), (0.4, 1.4, 0.08), "#e8e0d0")]
    return it


def sea_beast():
    it = []
    for xb, zb, lean, h in ((-12, -30, 1, 17), (-5, -38, 1, 22), (5, -38, -1, 23), (12, -30, -1, 16), (0, -24, 1, 12)):
        n, pts = 14, []
        for i in range(n + 1):
            t = i / n
            pts.append((xb + lean * 5 * math.sin(t * math.pi * 0.9), h * t - 1, zb + 4 * math.sin(t * math.pi)))
        for i in range(n - 1):
            r = 2.0 * (1 - i / n) + 0.3
            it.append(seg(pts[i], pts[i + 1], r, "#7a2a7a", round_=True, t2=r - 0.12))
            if 2 <= i and i % 2 == 0:
                px, py, pz = pts[i]
                it.append(cyl((px, py, pz + r * 0.95), r * 0.35, 0.2, "#f0a0d0", (90, 0, 0)))
        it.append(cone(pts[n - 1], pts[n], 0.45, "#7a2a7a"))
    it += [box((0, 1.5, -34), (11, 6, 8), "#4a1a4a"), box((0, 2.6, -29.9), (4.2, 2.4, 0.2), "#ffd040", glow=2.5),
           box((0, 2.6, -29.75), (0.6, 2.2, 0.2), "#050505")]
    for sx in (-1, 1):
        it.append(cone((sx * 4, 4.4, -34), (sx * 6, 8.5, -35), 1.0, "#4a1a4a"))
    return it


def tall_one():
    x, z, c = 0.0, -14.0, "#e8e2d8"
    it = [seg((x - 0.5, 0, z), (x - 0.5, 9, z), 0.55, c), seg((x + 0.5, 0, z), (x + 0.5, 9, z), 0.55, c),
          box((x, 11.5, z), (1.6, 5, 0.8), c), box((x, 14.6, z), (0.35, 1.2, 0.35), c), box((x, 16.0, z), (1.3, 1.9, 1.2), c),
          box((x - 0.3, 16.3, z + 0.61), (0.28, 0.55, 0.05), "#050505"), box((x + 0.3, 16.3, z + 0.61), (0.28, 0.55, 0.05), "#050505"),
          box((x, 15.5, z + 0.61), (0.12, 0.7, 0.05), "#050505")]
    for sx in (-1, 1):
        for sy, spread, low in ((13.8, 1.6, 4.5), (11.2, 2.6, 3.4)):
            elbow, hand = (x + sx * spread, sy - 5.2, z + 0.4), (x + sx * (spread - 0.1), low, z + 1.2)
            it += [seg((x + sx * 0.9, sy, z), elbow, 0.4, c), seg(elbow, hand, 0.35, c)]
            for f in (-0.25, 0, 0.25):
                it.append(cone(hand, (hand[0] + f, hand[1] - 1.8, hand[2] + 0.3), 0.1, "#2a2a2a"))
    return it


GOLEM_SPIKES = []
for sx in (-1, 1):
    GOLEM_SPIKES += [((sx * 0.55, 5.35), (sx * 1.0, 6.4)), ((sx * 1.6, 4.0), (sx * 2.3, 5.0)), ((sx * 1.3, 4.0), (sx * 1.6, 5.3))]


def golem():
    x, z, s = 0.0, -24.0, 3.2
    it = humanoid(x, z, s, LAVA) + cracks(x, z, s, "#ff7a20", 3, [(-0.4, 3.3, 0.12, 1.2, 20), (0.3, 2.7, 0.1, 1.0, -30), (0.5, 3.6, 0.6, 0.1, 10),
                                                              (-0.5, 1.2, 0.1, 1.2, 15), (0.5, 0.8, 0.1, 0.9, -10), (-0.1, 4.55, 0.06, 0.5, 30)])
    for (bx, by), (tx, ty) in GOLEM_SPIKES:
        it.append(cone((x + bx * s, by * s, z), (x + tx * s, ty * s, z - 0.5), 0.5 * s, "#1e1816"))
        it.append(cone((x + bx * s, by * s, z + 0.1), (x + (bx + (tx - bx) * 0.5) * s, (by + (ty - by) * 0.5) * s, z), 0.25 * s, "#ff7a20", glow=2))
    return it


def dragon():
    it, n = [], 18
    pts = [(36 - 37 * t, 28 + 5 * math.sin(t * math.pi * 2) - 16 * t, -72 + 56 * t) for t in (i / n for i in range(n + 1))]
    for i in range(n):
        r = 0.5 + 1.9 * i / n
        it.append(seg(pts[i], pts[i + 1], r - 0.1, "#b02a20", round_=True, t2=r))
        if i % 2 == 0:
            px, py, pz = pts[i]
            it.append(cone((px, py + r * 0.7, pz), (px, py + r + 1.6, pz - 0.6), 0.45, "#f0c040"))
    hx, hy, hz = pts[-1]
    it += [box((hx, hy, hz + 1.6), (3.6, 2.6, 3.8), "#b02a20"),
           box((hx, hy + 0.1, hz + 4.3), (2.6, 1.1, 2.6), "#b02a20"),
           box((hx, hy - 1.5, hz + 4.0), (2.4, 0.7, 2.4), "#8a1e16", (-20, 0, 0)),
           box((hx, hy - 0.6, hz + 4.2), (2.0, 0.8, 1.8), "#ff7a20", glow=2),
           box((hx - 1.0, hy + 0.7, hz + 3.52), (0.7, 0.45, 0.1), "#ffd040", glow=3), box((hx + 1.0, hy + 0.7, hz + 3.52), (0.7, 0.45, 0.1), "#ffd040", glow=3)]
    for sx in (-1, 1):
        it.append(cone((hx + sx * 1.1, hy + 1.2, hz + 1.0), (hx + sx * 2.4, hy + 4.2, hz - 1.0), 0.45, "#f0e0c0"))
        for k in range(3):
            tx = hx + sx * (0.4 + k * 0.4)
            it.append(cone((tx, hy - 0.45, hz + 5.4), (tx, hy - 1.3, hz + 5.5), 0.15, "#ffffff"))
    wx, wy, wz = pts[n - 6]
    for sx in (-1, 1):
        it.append(box((wx + sx * 7, wy + 3, wz), (13, 0.3, 7), "#7a1a14", (0, sx * -10, sx * 25)))
        it.append(cone((wx + sx * 1.5, wy + 1, wz), (wx + sx * 13, wy + 9, wz), 0.4, "#f0c040"))
    return it


DUSK_FOG = {"fog": {"color": "#3a2030", "density": 0.012}}
statue = humanoid(-1, -6, 1.6, MARBLE, reach=True) + cracks(-1, -6, 1.6, "#2ae0e0", 2, [(-0.3, 3.4, 0.08, 1.1, 25), (0.4, 2.8, 0.07, 0.9, -35), (0.1, 5.05, 0.06, 0.5, 30), (-0.25, 4.6, 0.05, 0.4, -20)])
statue.append(box((-1, 5.25 * 1.6, -6 + 0.71 * 1.6), (0.3 * 1.6, 0.3 * 1.6, 0.05), "#2ae0e0", glow=2.5))
zombies = [("zombi1", -4.5, -9, 15), ("zombi2", -1.5, -6, 5), ("zombi3", 1.5, -10, -10), ("zombi1", 4, -7, -20), ("zombi3", -2.5, -13, 0), ("zombi2", 2.5, -14, -5)]

shots = [
    ("Cacing Raksasa", {"set": "tabletPlaza", "look": "DAY_COOL", "actors": [A("rafi", 6, 3, -30, "scream", "armsUp")],
        "vfx": [props(worm())], "shadow": {"focus": [0, 0, -6], "extent": 40}, "camera": cam([9, 4, 24], [-1, 12, -8], 55)}),
    ("Raksasa Kristal", {"set": "fireStreet", "look": "DAY_SUN", "lookOverrides": {"fog": {"color": "#c4d2ec", "density": 0.0028}}, "setParams": {"flames": False},
        "actors": [A("rafi", 6.5, -6, 200, "hollowShock")], "vfx": [props(giant())],
        "shadow": {"focus": [0, 0, -20], "extent": 60}, "camera": cam([4, 3.5, 14], [1, 12, -30], 55)}),
    ("Gerombolan Zombi", {"set": "fireStreet", "look": "NIGHT_EMBER", "setParams": {"houses": {"lit": 0.1}},
        "actors": [A(c, x, z, y, "hollowShock" if i % 2 else "grittedAngry", "reachForward") for i, (c, x, z, y) in enumerate(zombies)],
        "shadow": {"focus": [0, 0, -8], "extent": 30}, "camera": cam([1.5, 4.2, 9], [0, 3.8, -8])}),
    ("Manusia Bayangan", {"set": "nightField", "look": "NIGHT_EMBER", "actors": [A("adik", 3.5, 0, 200, "worried")],
        "vfx": [props(shadow_man(-5, -12) + shadow_man(0, -16) + shadow_man(5, -11) + shadow_man(-1.5, -22))],
        "shadow": {"focus": [0, 0, -12], "extent": 30}, "camera": cam([1, 4.5, 14], [0, 5, -12])}),
    ("Patung Bermata Tiga", {"set": "waterCourtyard", "look": "PEACH_HIGHKEY", "actors": [A("lala", 3, 1, 15, "hollowShock")],
        "vfx": [props(statue)], "shadow": {"focus": [0, 0, -4], "extent": 25}, "camera": cam([2, 4.6, 15], [0, 5, -4])}),
    ("Laba-laba Raksasa", {"set": "nightField", "look": "NIGHT_EMBER", "actors": [A("bima", 7, 1, -30, "scream", "armsUp")],
        "vfx": [props(spider())], "shadow": {"focus": [0, 0, -10], "extent": 35}, "camera": cam([3, 3.5, 17], [0, 6.5, -12], 55)}),
    ("Slime Pemakan", {"set": "fireStreet", "look": "DAY_SUN", "setParams": {"flames": False},
        "actors": [A("sinta", -0.5, 0, 20, "scream", "armsUp")], "vfx": [props(slime())],
        "shadow": {"focus": [1, 0, -14], "extent": 35}, "camera": cam([5, 4.5, 16], [2, 6, -18])}),
    ("Monster Laut", {"set": "volcano", "look": "DUSK_MAGENTA", "setParams": {"houses": None},
        "actors": [A("kapten", -3.5, 4, 160, "hollowShock"), A("penjuales", -1.5, 4.5, 170, "scream", "armsUp")],
        "vfx": [{"type": "water", "pos": [0, 0.06, -152], "size": [900, 300]}, props(sea_beast())],
        "shadow": {"focus": [0, 0, -25], "extent": 60}, "camera": cam([1, 4, 18], [0, 8, -30], 55)}),
    ("Golem Lava", {"set": "volcano", "look": "NIGHT_EMBER", "setParams": {"lavaGlow": 3, "houses": {"lit": 0.6}},
        "actors": [A("pemadam", 6, -4, 210, "scream")], "vfx": [props(golem())],
        "shadow": {"focus": [0, 0, -15], "extent": 50}, "camera": cam([2, 3.5, 14], [0, 10.5, -24], 55)}),
    ("Si Jangkung Bertangan 4", {"set": "nightField", "look": "DUSK_MAGENTA", "lookOverrides": DUSK_FOG,
        "actors": [A("rafi", 4, 0, 205, "hollowShock")], "vfx": [props(tall_one())],
        "shadow": {"focus": [0, 0, -8], "extent": 30}, "camera": cam([1, 5, 10], [0, 10, -14], 55)}),
    ("Kubus Anomali", {"set": "tabletPlaza", "look": "DUSK_MAGENTA",
        "actors": [A("dodo", -3.5, -3, 165, "blank"), A("tomi", 3.5, -2, 200, "blank")], "vfx": [props(cube())],
        "shadow": {"focus": [0, 0, -8], "extent": 30}, "camera": cam([1, 4, 15], [0, 7, -12])}),
    ("Naga Merah", {"set": "fireStreet", "look": "NIGHT_EMBER", "setParams": {"houses": {"lit": 0.4}},
        "actors": [A("tukangroti", 4, -4, 200, "scream", "armsUp")],
        "crowds": [{"palette": "fire", "count": 25, "area": [-8, -40, 6, -10], "facing": 0, "mood": "panic", "walk": 0.6, "run": True, "seed": 3}],
        "vfx": [props(dragon()), {"type": "embers", "count": 200, "box": [40, 20, 40], "centre": [0, 10, -20], "size": 0.16}],
        "shadow": {"focus": [0, 0, -20], "extent": 60}, "camera": cam([5, 3.5, 14], [0, 11, -16], 58)}),
]

story = {"audio": "audio/monster.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, s) in enumerate(shots):
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, **s})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
words = [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(shots))]
json.dump({"speech_end": float(len(shots)), "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([label for label, _ in shots], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots written")
