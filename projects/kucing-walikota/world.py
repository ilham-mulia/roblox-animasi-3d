"""Props for 'Kucing Adalah Wali Kota Di Sini': cats (Si Belang, street cats, kittens), mice, the giant bird and the town.
Every builder returns a list of prop items (box / cyl). Units: studs; a person is about 5 studs tall.
Map (y up; +Z is south):
  north z<0 : balai kota at z -44, Si Belang lying on its flat roof, looking south over the market
  centre    : the fish market on the square (stalls, fish crates, the fish cart)
  west  x<0 : the wedding tent on the west street, Pak Broto's house (orange door) at (-46, 14)
  east  x>0 : houses; the police post at (40, -14)
  south     : the sea beyond z 120 (a water effect in the story)"""
import math, random

R = random.Random(7)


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
    v = [p2[i] - p1[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in v))
    vx, vy, vz = (x / L for x in v)
    rz = math.acos(max(-1, min(1, vy)))
    ry = math.atan2(vz, -vx) if math.sin(rz) > 1e-6 else 0
    return (0, math.degrees(ry), math.degrees(rz)), L, [(p1[i] + p2[i]) / 2 for i in range(3)]


def seg(p1, p2, t, color, round_=False, t2=None, glow=0):
    rot, L, mid = orient(p1, p2)
    if round_:
        return cyl(mid, t2 if t2 is not None else t, L, color, rot, r2=t, glow=glow)
    return box(mid, (t, L, t), color, rot, glow)


def cone(base, tip, r, color, glow=0):
    return seg(base, tip, r, color, round_=True, t2=0.01, glow=glow)


def local(x, z, yaw, lx, lz):
    a = math.radians(yaw)
    return x + lx * math.cos(a) + lz * math.sin(a), z - lx * math.sin(a) + lz * math.cos(a)


class Frame:
    """places parts given in a unit model (facing +Z) at (x, y, z), turned by yaw and scaled by s"""
    def __init__(self, x, y, z, yaw=0, s=1.0):
        self.x, self.y, self.z, self.yaw, self.s = x, y, z, yaw, s

    def p(self, lx, ly, lz):
        wx, wz = local(self.x, self.z, self.yaw, lx * self.s, lz * self.s)
        return (wx, self.y + ly * self.s, wz)

    def box(self, c, size, color, glow=0):
        return box(self.p(*c), [v * self.s for v in size], color, (0, self.yaw, 0), glow)

    def seg(self, a, b, t, color, round_=False, t2=None):
        return seg(self.p(*a), self.p(*b), t * self.s, color, round_, None if t2 is None else t2 * self.s)

    def cone(self, a, b, r, color, glow=0):
        return cone(self.p(*a), self.p(*b), r * self.s, color, glow)


# ================================================================ cats
WHITE, ORANGE, BLACK, PINK = "#f4efe6", "#e8862a", "#2a2422", "#f0a0a8"
EYE = "#c8e040"


def cat_face(F, hy, hz, eyes, mouth, glow, hw=0.7, patches=None):
    """eyes, nose, muzzle and whiskers on a head whose front is at z = hz, centre height hy"""
    it = [F.box((0, hy - 0.13, hz + 0.02), (0.32, 0.2, 0.06), WHITE), F.box((0, hy - 0.04, hz + 0.05), (0.09, 0.07, 0.03), PINK)]
    if patches:   # calico face: an orange patch round the left eye, a black one on the right brow
        it += [F.box((-hw * 0.27, hy + 0.1, hz + 0.012), (hw * 0.42, hw * 0.4, 0.02), patches[0]),
               F.box((hw * 0.3, hy + 0.22, hz + 0.012), (hw * 0.3, hw * 0.16, 0.02), patches[1])]
    for sx in (-1, 1):
        ex = sx * hw * 0.25
        if eyes == "open":
            it += [F.box((ex, hy + 0.08, hz + 0.03), (0.17, 0.15, 0.03), EYE, glow), F.box((ex, hy + 0.08, hz + 0.045), (0.04, 0.14, 0.02), "#111111")]
        elif eyes == "angry":
            it += [F.box((ex, hy + 0.06, hz + 0.03), (0.17, 0.11, 0.03), EYE, glow), F.box((ex, hy + 0.06, hz + 0.045), (0.04, 0.1, 0.02), "#111111"),
                   F.box((ex, hy + 0.17, hz + 0.045), (0.2, 0.04, 0.02), BLACK)]
        else:   # closed: a soft curve
            it.append(F.box((ex, hy + 0.06, hz + 0.03), (0.17, 0.035, 0.03), "#3a2a24"))
        for k in (-1, 1):
            it.append(F.box((sx * 0.3, hy - 0.1 + k * 0.035, hz + 0.04), (0.32, 0.012, 0.012), "#fafafa"))
    if mouth:
        it += [F.box((0, hy - 0.22, hz + 0.05), (0.16, 0.12, 0.03), "#5a1a1a"), F.box((0, hy - 0.25, hz + 0.06), (0.1, 0.05, 0.02), PINK)]
    return it


def cat(x, z, yaw=0, s=1.0, y=0.0, pose="sit", eyes="open", coat="calico", mouth=False, glow=0, look_up=False):
    """a cat, unit size about 1.3 studs tall sitting. pose: sit (upright, front legs straight), loaf (lying, paws tucked).
    coat: calico (white, orange and black patches), orange, black, grey, tabby. look_up: the head tilted to the sky"""
    F = Frame(x, y, z, yaw, s)
    base = {"calico": WHITE, "orange": ORANGE, "black": "#34302e", "grey": "#9a9698", "tabby": "#b08a5a"}[coat]
    p1 = {"calico": ORANGE, "orange": "#c86a1a", "black": "#34302e", "grey": "#7a7678", "tabby": "#6a4a2a"}[coat]
    p2 = {"calico": BLACK, "orange": WHITE, "black": WHITE, "grey": WHITE, "tabby": "#e8d8b8"}[coat]
    it = []
    if pose == "loaf":
        hy, hz = 0.78, 1.03
        it += [F.box((0, 0.36, 0), (0.85, 0.72, 1.35), base),                      # body
               F.box((0.18, 0.725, -0.22), (0.46, 0.02, 0.62), p1), F.box((-0.25, 0.62, 0.28), (0.36, 0.2, 0.5), p2),
               F.box((0.43, 0.4, -0.3), (0.02, 0.3, 0.5), p1),
               F.box((0, hy, 0.75), (0.72, 0.6, 0.56), base),                       # head
               F.box((-0.17, hy + 0.305, 0.75), (0.36, 0.02, 0.5), p1)]
        for sx in (-1, 1):
            it.append(F.box((sx * 0.22, 0.08, 0.72), (0.2, 0.16, 0.3), base))      # tucked front paws
        it.append(F.seg((0.3, 0.2, -0.62), (0.52, 0.1, 0.3), 0.14, base, True))    # tail round the side
        it.append(F.box((0.52, 0.1, 0.3), (0.15, 0.14, 0.15), p2))
    else:
        hy, hz = 1.12 + (0.06 if look_up else 0), 0.38
        it += [F.box((0, 0.5, -0.12), (0.6, 0.82, 0.62), base),                     # body, upright
               F.box((0.15, 0.7, -0.43), (0.3, 0.4, 0.02), p1), F.box((-0.302, 0.55, -0.1), (0.02, 0.34, 0.4), p2),
               F.box((0, hy, 0.13 + (0.02 if look_up else 0)), (0.62, 0.52, 0.5), base),   # head
               F.box((0.16, hy + 0.265, 0.13), (0.3, 0.02, 0.44), p1)]
        for sx in (-1, 1):
            it.append(F.box((sx * 0.15, 0.25, 0.2), (0.14, 0.5, 0.14), base))       # front legs
            it.append(F.box((sx * 0.26, 0.12, -0.05), (0.16, 0.24, 0.42), base))    # haunches
        it.append(F.seg((0, 0.1, -0.45), (0.45, 0.06, 0.2), 0.11, p1 if coat == "calico" else base, True))
        hz = 0.38
    hw = 0.72 if pose == "loaf" else 0.62
    for sx in (-1, 1):                                                              # ears
        ex = sx * hw * 0.32
        top = hy + (0.3 if pose == "loaf" else 0.26)
        it.append(F.cone((ex, top - 0.02, hz - 0.28), (ex + sx * 0.06, top + 0.3, hz - 0.3), 0.13, base))
        it.append(F.cone((ex, top, hz - 0.255), (ex + sx * 0.05, top + 0.2, hz - 0.27), 0.07, PINK))
    if look_up:   # the face turned to the sky: tip the face plate up by placing it higher and further back
        it += cat_face(F, hy + 0.05, hz - 0.01, eyes, mouth, glow, hw, (p1, p2) if coat == "calico" else None)
    else:
        it += cat_face(F, hy, hz, eyes, mouth, glow, hw, (p1, p2) if coat == "calico" else None)
    return it


def kitten(x, z, yaw=0, y=0.0, coat="orange", eyes="open", s=0.7):
    return cat(x, z, yaw, s, y, "sit", eyes, coat)


def belang(x, y, z, yaw=0, s=10.0, eyes="closed", mouth=False):
    """Si Belang, the giant calico mayor, lying on the town hall roof (about 13 studs tall at s 10)"""
    return cat(x, z, yaw, s, y, "loaf", eyes, "calico", mouth, glow=0.9 if eyes != "closed" else 0)


# ================================================================ mice
def mouse(x, z, yaw=0, y=0.0, s=1.6, mustache=False, coat="#8a8682"):
    """a mouse about 0.8 studs long at s 1.6; mustache = Pak Broto's thick black moustache"""
    F = Frame(x, y, z, yaw, s)
    it = [F.box((0, 0.14, 0), (0.3, 0.26, 0.46), coat), F.box((0, 0.17, 0.3), (0.22, 0.2, 0.2), coat),
          F.box((0, 0.15, 0.43), (0.08, 0.07, 0.07), PINK)]
    for sx in (-1, 1):
        it += [F.box((sx * 0.1, 0.32, 0.26), (0.13, 0.13, 0.03), "#d89a9a"), F.box((sx * 0.06, 0.21, 0.405), (0.04, 0.05, 0.02), "#111111"),
               F.box((sx * 0.1, 0.03, 0.16), (0.06, 0.06, 0.1), PINK)]
    it.append(F.seg((0, 0.1, -0.22), (0.25, 0.04, -0.6), 0.03, PINK, True))
    if mustache:
        it.append(F.box((0, 0.12, 0.44), (0.26, 0.05, 0.03), "#141414"))
    return it


def mice(n, area, y=0.0, seed=3):
    """n mice scattered in area [x0, z0, x1, z1], all facing roughly the camera side (+Z)"""
    r = random.Random(seed)
    it = []
    for _ in range(n):
        it += mouse(r.uniform(area[0], area[2]), r.uniform(area[1], area[3]), r.uniform(-40, 40), y)
    return it


# ================================================================ the giant bird
BROWN, BROWN_D, CREAM, BEAK = "#5a3a22", "#3a2414", "#ece0c4", "#f0b020"


def bird(x, y, z, s=3.2, pitch=0, wings="spread", talons=False):
    """the giant bird of the wind season, facing +Z (fly it toward the camera or past it). pitch > 0 dives nose down.
    At s 3.2 the wings span about 22 studs: as wide as the street."""
    p = math.radians(pitch)
    def P(lx, ly, lz):
        return (x + lx * s, y + (ly * math.cos(p) - lz * math.sin(p)) * s, z + (ly * math.sin(p) + lz * math.cos(p)) * s)
    def B(c, size, color, glow=0):
        return box(P(*c), [v * s for v in size], color, (pitch, 0, 0), glow)
    it = [B((0, 0, 0), (1.15, 0.95, 2.4), BROWN), B((0, -0.25, 0.4), (0.95, 0.5, 1.4), "#8a6a44"),     # body, chest
          B((0, 0.32, 1.5), (0.9, 0.8, 0.85), CREAM),                                                      # head
          B((0, 0.18, 2.02), (0.42, 0.34, 0.36), BEAK), B((0, -0.02, 2.2), (0.3, 0.3, 0.16), BEAK),        # beak + hook
          B((0, -0.18, 2.26), (0.14, 0.16, 0.08), "#b07a10"),
          B((0, 0.05, -1.55), (1.5, 0.14, 1.0), BROWN_D), B((0, 0.06, -2.05), (1.8, 0.12, 0.3), CREAM)]   # tail fan
    for sx in (-1, 1):
        it += [B((sx * 0.4, 0.45, 1.93), (0.26, 0.2, 0.04), "#ffd23a", 0.9), B((sx * 0.4, 0.45, 1.955), (0.09, 0.18, 0.03), "#111111"),
               B((sx * 0.4, 0.62, 1.94), (0.36, 0.08, 0.06), BROWN_D)]                                     # fierce eyes + brow
        if wings == "spread":
            rows = [(1.9, 0.22, 0.2, 2.3, BROWN), (3.6, 0.14, 0.0, 2.0, BROWN), (5.3, 0.04, -0.2, 1.7, BROWN_D)]
            for cx, cy, cz, d, col in rows:
                it.append(B((sx * cx, cy + 0.15, cz), (1.9, 0.3, d), col))
                it.append(B((sx * cx, cy + 0.15, cz - d / 2 - 0.25), (1.8, 0.2, 0.6), CREAM if col == BROWN else "#8a6a44"))   # pale trailing edge
            it.append(B((sx * 3.6, 0.42, 1.05), (5.2, 0.32, 0.35), BROWN_D))                               # leading edge
            for k in range(5):                                                                             # finger feathers
                it.append(B((sx * (6.5 + 0.12 * k), 0.0, 0.55 - k * 0.42), (1.3, 0.16, 0.32), BROWN_D))
        else:   # folded against the body
            it.append(B((sx * 0.66, 0.1, -0.2), (0.2, 0.8, 2.4), BROWN_D))
        if talons:   # legs thrust forward under the body
            it += [B((sx * 0.35, -0.75, 0.9), (0.22, 0.7, 0.22), BEAK)]
            for k in (-1, 0, 1):
                it.append(B((sx * 0.35 + k * 0.12, -1.12, 1.15), (0.07, 0.07, 0.36), "#1a1a1a"))
    return it


def bird_shadow(x, z, s=3.2, y=0.06):
    """the bird's shadow on the ground: a dark cross the size of its wings"""
    return [box((x, y, z), (13.5 * s / 3.2 * 1.6, 0.02, 1.6 * s), "#1a1614"), box((x, y, z), (1.2 * s, 0.02, 4.5 * s), "#1a1614")]


# ================================================================ small story props
def helmet(x, z, y=0.0):
    """Pak Broto's orange courier helmet lying on the asphalt"""
    return [cyl((x, y + 0.3, z), 0.32, 0.6, "#f07a1a", r2=0.6), cyl((x, y + 0.66, z), 0.12, 0.16, "#f07a1a", r2=0.32),
            box((x, y + 0.3, z + 0.52), (0.7, 0.3, 0.06), "#2a2a2e"), box((x, y + 0.5, z), (1.0, 0.08, 0.3), "#f4f2ee")]


def cheese(x, z, y=0.0):
    return [box((x, y + 0.18, z), (0.6, 0.36, 0.45), "#f6c83a"), box((x + 0.12, y + 0.36, z + 0.05), (0.12, 0.01, 0.12), "#d8a020"),
            box((x - 0.1, y + 0.2, z + 0.226), (0.1, 0.1, 0.01), "#d8a020")]


def parcel(x, z, y=0.0, yaw=10):
    return [box((x, y + 0.4, z), (1.0, 0.8, 0.8), "#c8945a", (0, yaw, 0)), box((x, y + 0.81, z), (1.02, 0.02, 0.15), "#e8e0c8", (0, yaw, 0))]


def fish_crate(x, z, y=0.0, yaw=0, n=5):
    F = Frame(x, y, z, yaw)
    it = [F.box((0, 0.3, 0), (1.6, 0.6, 1.0), "#2a7ac8"), F.box((0, 0.61, 0), (1.5, 0.04, 0.9), "#d8eef4")]
    for k in range(n):
        it.append(F.box((-0.55 + k * 0.27, 0.68, 0.05 * (k % 2)), (0.16, 0.1, 0.75), R.choice(["#c8d0d8", "#a8b4c0", "#e0a070"])))
    return it


def fish_cart(x, z, yaw=0, y=0.0):
    """the fish cart (gerobak ikan) with two wheels and a box of fish; the kitten hides under it"""
    F = Frame(x, y, z, yaw)
    it = [F.box((0, 1.4, 0), (3.2, 0.2, 1.8), "#8a5a34"), F.box((0, 1.9, 0), (3.2, 0.8, 0.12), "#2a8a9a"),
          F.box((0, 1.9, 0.86), (3.2, 0.8, 0.1), "#2a8a9a"), F.box((0, 1.9, -0.86), (3.2, 0.8, 0.1), "#2a8a9a"),
          F.box((-1.55, 1.9, 0), (0.1, 0.8, 1.8), "#2a8a9a"), F.box((1.55, 1.9, 0), (0.1, 0.8, 1.8), "#2a8a9a"),
          F.seg((1.6, 1.4, 0.6), (2.9, 1.1, 0.7), 0.1, "#6a4a2a"), F.seg((1.6, 1.4, -0.6), (2.9, 1.1, -0.7), 0.1, "#6a4a2a"),
          F.box((-1.4, 0.55, 0), (0.12, 1.1, 0.12), "#6a4a2a")]
    for sz in (-1, 1):
        wx, wz = local(x, z, yaw, 0.5, sz * 0.98)
        it.append(cyl((wx, y + 0.6, wz), 0.6, 0.14, "#2a2a2a", (90, yaw, 0)))
    for k in range(6):
        it.append(F.box((-1.1 + k * 0.45, 2.3, (k % 2) * 0.3 - 0.15), (0.2, 0.12, 1.1), R.choice(["#c8d0d8", "#a8b4c0"])))
    return it


def whistle(x, y, z):
    return [box((x, y, z), (0.18, 0.12, 0.3), "#d8d8dc")]


def hose_spray(x, z, yaw=0):
    """a fire hose nozzle on the ground pointing at yaw; the water itself is a jet effect in the story"""
    F = Frame(x, 0, z, yaw)
    return [F.seg((0, 0.15, -3), (0, 0.15, 0), 0.25, "#c8322a", True), F.box((0, 0.3, 0.3), (0.3, 0.3, 0.6), "#b0b0b8")]


# ================================================================ the town
COBBLE, PAVE, PAVE2, GRASSC = "#8a8378", "#d0c4a8", "#b8aa8e", "#5aa848"
WALLS = ["#f2e8d8", "#e8d0b0", "#d8e4ea", "#f0d8d8", "#e0ead0", "#f4f0e0"]
ROOFS = ["#b0402e", "#3a5a8a", "#6a3a2a", "#8a5a3a", "#a0482e", "#c8642e"]
SQ = 32


def house(items, x, z, face, wall, roof, w=10.0, d=9.0, h=6.5, along_x=True, door="#5a3a24", roof_cats=0, cat_look_up=False):
    items.append(box((x, h / 2, z), (w, h, d) if along_x else (d, h, w), wall))
    sl = d / math.sqrt(2) * 1.06
    items.append(box((x, h, z), (w + 0.8, sl, sl), roof, (45, 0, 0)) if along_x else box((x, h, z), (sl, sl, w + 0.8), roof, (0, 0, 45)))
    if along_x:
        items.append(box((x, 1.6, z + face * (d / 2 + 0.06)), (1.6, 3.2, 0.12), door))
        for dx in (-3, 3):
            items.append(box((x + dx, 3.6, z + face * (d / 2 + 0.06)), (1.8, 1.6, 0.12), "#f0d890", glow=0.3))
    else:
        items.append(box((x + face * (d / 2 + 0.06), 1.6, z), (0.12, 3.2, 1.6), door))
        for dz in (-3, 3):
            items.append(box((x + face * (d / 2 + 0.06), 3.6, z + dz), (0.12, 1.6, 1.8), "#f0d890", glow=0.3))
    ridge = h + d * 1.06 / 2 - 0.15
    for k in range(roof_cats):   # cats along the ridge, facing out from the house front
        t = (k + 0.5) / roof_cats - 0.5
        cx, cz = (x + t * w * 0.8, z) if along_x else (x, z + t * w * 0.8)
        yaw = (0 if face > 0 else 180) if along_x else (90 if face > 0 else -90)
        rc = random.Random(int(cx * 1000 + cz * 7))
        items.extend(cat(cx, cz, yaw + rc.uniform(-25, 25), 1.25, ridge, "sit", "open", rc.choice(["orange", "black", "grey", "tabby", "calico"]), look_up=cat_look_up))


def tree(items, x, z):
    items.append(cyl((x, 1.5, z), 0.35, 3.0, "#6a4a2a"))
    g = R.choice(["#4a9a3a", "#5aa848", "#3e8a34"])
    items.extend([box((x, 4.6, z), (3.4, 2.6, 3.4), g), box((x, 6.2, z), (2.2, 1.4, 2.2), g)])


def lamp(items, x, z):
    items.extend([cyl((x, 2.6, z), 0.12, 5.2, "#2a2a30"), box((x, 5.4, z), (0.7, 0.8, 0.7), "#ffe0a0", glow=1.6)])


def stall(items, x, z, awning, yaw=0, fish=True):
    F = Frame(x, 0, z, yaw)
    items.extend([F.box((0, 0.9, 0), (4.5, 1.8, 2.6), "#9a6a3e"), F.box((-2.1, 2.5, -1.1), (0.2, 3.4, 0.2), "#6a4a2a"),
                  F.box((2.1, 2.5, -1.1), (0.2, 3.4, 0.2), "#6a4a2a"), F.box((0, 4.15, 0), (5.2, 0.25, 3.6), awning),
                  F.box((0, 4.3, 0), (5.2, 0.06, 0.8), "#f4f2ee")])
    if fish:
        for k in range(5):
            items.append(F.box((-1.6 + k * 0.8, 1.88, 0.3 * ((k % 2) - 0.5)), (0.6, 0.14, 0.25), R.choice(["#c8d0d8", "#a8b4c0", "#e0a070", "#d06060"])))


def town_hall(items, cats_on_roof=True):
    """balai kota on the north side of the square; the flat roof top is at y 14"""
    z = -44
    items.extend([box((0, 6.5, z), (38, 13, 14), "#efe8da"), box((0, 13.5, z), (40, 1.0, 16), "#c8bca4"),
                  box((0, 14.2, z - 7.4), (40, 1.4, 0.6), "#c8bca4"), box((-19.7, 14.2, z), (0.6, 1.4, 16), "#c8bca4"),
                  box((19.7, 14.2, z), (0.6, 1.4, 16), "#c8bca4"),
                  box((0, 2.5, z + 7.05), (8, 5, 0.2), "#5a3a24"), box((0, 7.8, z + 7.05), (14, 1.6, 0.2), "#2a5a8a"),
                  box((0, 7.8, z + 7.17), (10, 0.8, 0.06), "#f2d040", glow=0.4)])
    for k in range(-4, 5):
        if k:
            items.append(cyl((k * 4.2, 5.5, z + 7.4), 0.6, 11, "#f8f4ea"))
        for row in (4, 9.5):
            items.append(box((k * 4.2 + 2.1, row, z + 7.03), (1.8, 2.4, 0.1), "#9ac8e8", glow=0.15))
    items.extend([box((0, 0.3, z + 9), (12, 0.6, 3), "#d8d0c0"), box((0, 0.15, z + 10.8), (12, 0.3, 1.2), "#d8d0c0")])   # steps
    # a paw-print banner on each side of the door
    for sx in (-1, 1):
        items.extend([box((sx * 9, 8.5, z + 7.1), (2.4, 5, 0.08), "#c8243a"), cyl((sx * 9, 8.0, z + 7.16), 0.6, 0.04, "#f4f2ee", (90, 0, 0))])
        for k in (-1, 0, 1):
            items.append(cyl((sx * 9 + k * 0.5, 9.0 + (0.15 if k == 0 else 0), z + 7.16), 0.2, 0.04, "#f4f2ee", (90, 0, 0)))


def wedding_tent(items, x, z):
    """the wedding party tent on the west street: poles, a striped roof, the bridal seat (pelaminan), chairs"""
    items.extend([box((x, 6.2, z), (16, 0.3, 12), "#f4f0e6"), box((x, 6.4, z), (16, 0.2, 2), "#f2c230")])
    for sx in (-1, 1):
        for sz in (-1, 1):
            items.append(cyl((x + sx * 7.6, 3.1, z + sz * 5.6), 0.15, 6.2, "#d8c088"))
    items.extend([box((x, 0.4, z - 4.5), (7, 0.8, 2.4), "#c8243a"), box((x, 3, z - 5.7), (8, 5, 0.3), "#f2c230"),
                  box((x, 3, z - 5.5), (6, 3.6, 0.1), "#c8243a")])
    for sx in (-1, 1):
        items.extend([box((x + sx * 1.3, 1.3, z - 4.5), (1.4, 1.0, 1.2), "#f4f0e6"), box((x + sx * 1.3, 2.2, z - 5.1), (1.4, 1.6, 0.2), "#f4f0e6")])
    for i in range(3):
        for j in range(4):
            items.extend([box((x - 4.5 + j * 3, 0.8, z + 0.5 + i * 2.2), (1.0, 0.1, 1.0), "#f4f0e6"), box((x - 4.5 + j * 3, 1.4, z + 0.05 + i * 2.2), (1.0, 1.2, 0.1), "#f4f0e6")])
    items.extend([box((x + 6, 0.9, z + 3), (2.4, 0.1, 1.4), "#f4f0e6"), box((x + 6, 0.45, z + 3), (2.2, 0.9, 1.2), "#c8243a"),
                  cyl((x + 6, 1.6, z + 3), 0.5, 1.2, "#f8e8c8")])   # the cake table


def police_post(items, x, z):
    items.extend([box((x, 2.5, z), (5, 5, 5), "#f4f0e6"), box((x, 5.2, z), (5.6, 0.4, 5.6), "#2a3e6a"),
                  box((x - 2.56, 2.2, z), (0.1, 2.4, 2.2), "#9ac8e8", glow=0.15), box((x - 2.56, 4.4, z), (0.1, 0.6, 3.4), "#2a3e6a")])


def road(items, x0, z0, x1, z1, w=10):
    if x0 == x1:
        items.append(box((x0, 0.05, (z0 + z1) / 2), (w, 0.1, abs(z1 - z0)), COBBLE))
    else:
        items.append(box(((x0 + x1) / 2, 0.05, z0), (abs(x1 - x0), 0.1, w), COBBLE))


def car(items, x, z, along_z, color):
    L, W = 4.4, 2.2
    sx, sz = (W, L) if along_z else (L, W)
    items.extend([box((x, 0.9, z), (sx, 1.0, sz), color), box((x, 1.8, z), (sx * 0.9 if along_z else sx * 0.55, 0.9, sz * 0.55 if along_z else sz * 0.9), "#2a3440")])


def town(roof_cats=1, look_up=False, market=True):
    """the whole town as one prop list. roof_cats: cats per ridge on the houses round the square (0 = none);
    look_up: those cats stare at the sky (the wind season)"""
    R.seed(7)
    items = [box((0, 0.07, 0), (2 * SQ, 0.14, 2 * SQ), PAVE)]
    for k in range(-SQ + 4, SQ, 8):
        items.extend([box((k, 0.15, 0), (0.4, 0.04, 2 * SQ - 2), PAVE2), box((0, 0.15, k), (2 * SQ - 2, 0.04, 0.4), PAVE2)])
    for d in (1, -1):
        road(items, 0, d * (SQ if d > 0 else 51), 0, d * 135)
        road(items, d * SQ, 0, d * 135, 0)
    road(items, -135, 70, 135, 70, 8); road(items, -135, -70, 135, -70, 8); road(items, 70, -135, 70, 135, 8); road(items, -70, -135, -70, 135, 8)
    town_hall(items)
    if market:   # fish market: four rows of stalls on the square, an aisle down the middle (x 0) and across (z 0)
        cols = ["#2a7ac8", "#f4f2ee", "#2a9aa8", "#3a6ab8"]
        for i, x in enumerate((-22, -13, 13, 22)):
            for j, z in enumerate((-22, -14, -6, 6, 14, 22)):
                stall(items, x, z, cols[(i + j) % 4], 90 if x < 0 else -90)
        for (x, z) in ((-6, 9), (6, -9), (-5, -17), (7, 19), (5, 3)):
            items.extend(fish_crate(x, z, 0.14, R.uniform(-30, 30)))
    # houses round the square: west row has Pak Broto's house (orange door) at z 14; wedding tent further west
    for z in (-24, -12, 14, 26):
        house(items, -44, z, 1, R.choice(WALLS), R.choice(ROOFS), along_x=False, door="#e8641a" if z == 14 else "#5a3a24",
              roof_cats=roof_cats, cat_look_up=look_up)
    for z in (-24, -12, 14, 26):
        house(items, 44, z, -1, R.choice(WALLS), R.choice(ROOFS), along_x=False, roof_cats=roof_cats, cat_look_up=look_up)
    for x in (-24, -12, 12, 24):
        house(items, x, 44, -1, R.choice(WALLS), R.choice(ROOFS), roof_cats=roof_cats, cat_look_up=look_up)
    wedding_tent(items, -86, -14)
    police_post(items, 40, -2)
    # outer town
    for gx in range(-111, 112, 15):
        for gz in range(-111, 112, 15):
            if max(abs(gx), abs(gz)) < 56 or (-100 < gx < -72 and -26 < gz < -2):
                continue
            if any(abs(gx - r) < 11 for r in (0, 70, -70)) or any(abs(gz - r) < 11 for r in (0, 70, -70)):   # keep houses off the roads
                continue
            if R.random() < 0.8:
                lucky = R.random() < 0.35
                house(items, gx, gz, 1 if gz < 0 else -1, R.choice(WALLS), R.choice(ROOFS),
                      roof_cats=(1 if lucky else 0) if roof_cats else 0, cat_look_up=look_up)
            elif R.random() < 0.8:
                tree(items, gx, gz)
    for z in range(-126, 127, 16):
        if abs(z) > SQ + 2:
            lamp(items, 6.2, z); lamp(items, -6.2, z + 8); lamp(items, z, 6.2); lamp(items, z + 8, -6.2)
    for k in range(-28, 29, 14):
        lamp(items, k, SQ - 2); lamp(items, SQ - 2, k + 7); lamp(items, -SQ + 2, k + 7)
    for i, (x, z, az) in enumerate(((2.5, 112, True), (-2.5, 95, True), (60, -2.5, False), (-85, 2.5, False), (100, 2.5, False))):
        car(items, x, z, az, ["#d03a2a", "#2a6ad0", "#f0c020", "#3a9a5a", "#2a2a2a"][i])
    return items


TOWN_HALL_ROOF = 14.0
BELANG_POS = (0.0, 14.0, -45.0)   # Si Belang lying on the roof, looking south over the market
BROTO_DOOR = (-39.4, 14.0)        # in front of Pak Broto's orange door (the west row faces +X)
