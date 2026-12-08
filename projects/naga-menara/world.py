"""Props for 'naga-menara': the town around the clock tower, the dragon (any pose), and the small story objects.
Imported by make_story.py. Coordinates: tower at the origin, clock face to the south (+Z)."""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# the town (and box/cyl/seg/cone/tower/clock_hands) from the town preview generator
_src = open(os.path.join(ROOT, "projects", "naga-dunia", "make_story.py"), encoding="utf-8").read().split("\nGRASS =")[0]
_ns = {"__file__": os.path.join(ROOT, "projects", "naga-dunia", "make_story.py")}
exec(_src, _ns)
_pv = _ns["ns"]                                   # the tower preview's namespace, loaded by the town generator
box, cyl, seg, cone, tower, clock_hands = (_pv[k] for k in ("box", "cyl", "seg", "cone", "tower", "clock_hands"))
_ns["CLOCK_Y"], _ns["FRONT"] = _pv["CLOCK_Y"], _pv["FRONT"]
TOWN = list(_ns["items"])
CLOCK_Y, FRONT = _ns["CLOCK_Y"], _ns["FRONT"]
TOWER = tower()

RED, RED_D, BELLY, GOLD, HORN = "#b4281e", "#7e1a14", "#e8a04a", "#f0c040", "#f0e4c8"
HEAD_REST = (0.0, 43.25, 8.3)
HEAD_UP = (0.0, 48.5, 9.6)


def head(c, s=1.0, eyes="closed", eye_color="#ffd23a", yawn=False, glow=1.3):
    """the dragon's head centred at c, facing +Z, scaled by s. eyes: closed, one, both, half"""
    hx, hy, hz = c
    P = lambda dx, dy, dz: (hx + dx * s, hy + dy * s, hz + dz * s)
    S = lambda w, h, d: (w * s, h * s, d * s)
    it = [box(P(0, 0, 0), S(4.0, 2.6, 3.8), RED), box(P(0, -0.35, 3.0), S(2.8, 1.5, 2.8), RED), box(P(0, 1.35, -0.2), S(2.4, 0.3, 2.6), RED_D)]
    if yawn:
        it += [box(P(0, -1.9, 2.2), S(2.7, 0.55, 3.2), BELLY, (28, 0, 0)), box(P(0, -1.1, 2.6), S(2.3, 1.0, 2.4), "#3a0606", glow=0.4)]
    else:
        it.append(box(P(0, -1.35, 2.4), S(2.7, 0.55, 3.2), BELLY))
    for sx in (-1, 1):
        it.append(cone(P(sx * 1.3, 1.2, -1.0), P(sx * 2.6, 3.6, -3.6), 0.45 * s, HORN))
        it.append(box(P(sx * 0.75, 0.15, 4.42), S(0.42, 0.3, 0.06), "#2a0a08"))
        for k in range(2):
            fy = -1.08 if not yawn else -0.75
            it.append(cone(P(sx * (0.55 + k * 0.6), fy, 3.9), P(sx * (0.55 + k * 0.6), fy - 0.77, 3.95), 0.14 * s, "#ffffff"))
        ex, ey, ez = sx * 1.15, 0.55, 1.93
        it.append(box(P(ex + sx * 0.05, ey + 0.62, ez + 0.06), S(1.25, 0.26, 0.12), RED_D, (0, 0, sx * 18)))
        open_ = eyes == "both" or (eyes == "one" and sx < 0)
        if open_:
            it += [box(P(ex, ey, ez), S(1.0, 0.75, 0.08), eye_color, glow=glow), box(P(ex, ey, ez + 0.05), S(0.16, 0.7, 0.06), "#120404")]
        elif eyes == "half":
            it += [box(P(ex, ey - 0.1, ez), S(1.0, 0.3, 0.08), eye_color, glow=glow * 0.7), box(P(ex, ey + 0.1, ez + 0.03), S(1.05, 0.2, 0.08), RED_D)]
        else:
            it.append(box(P(ex, ey - 0.05, ez), S(0.95, 0.14, 0.08), "#3a0a08"))
    return it


def dragon(eyes="closed", pose="rest", eye_color="#ffd23a", yawn=False, glow=1.3):
    """the dragon coiled on the belfry. pose: rest (chin above the clock) or up (head raised)"""
    it, R, n = [], 6.7, 26
    a0, a1 = -2.55 * math.pi, -0.5 * math.pi
    pts = [(R * math.sin(a0 + (a1 - a0) * i / n), 50.2 - 5.6 * i / n, R * math.cos(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    tail = [(-0.5, 33.0, -7.0), (-2.5, 38.5, -9.0), (-3.5, 44.0, -10.5), (-2.0, 48.5, -9.5), pts[0]]
    for i in range(len(tail) - 1):
        it.append(seg(tail[i], tail[i + 1], 0.2 + 0.25 * i, RED, round_=True, t2=0.45 + 0.25 * i))
    for i in range(n):
        r = 0.95 + 0.6 * i / n
        it.append(seg(pts[i], pts[i + 1], r - 0.03, RED, round_=True, t2=r))
        if i % 2 == 0:
            px, py, pz = pts[i]
            it.append(cone((px, py + r * 0.75, pz), (px, py + r + 1.4, pz), 0.42, GOLD))
    hc = HEAD_REST if pose == "rest" else HEAD_UP
    neck = [pts[-1], (-6.0, 44.6, 4.0), (-3.6, hc[1] + 0.8, 6.6), (-0.6, hc[1] + 0.15, hc[2] - 1.3)]
    for i in range(len(neck) - 1):
        it.append(seg(neck[i], neck[i + 1], 1.55 - 0.1 * i, RED, round_=True, t2=1.45 - 0.1 * i))
    it += head(hc, 1.0, eyes, eye_color, yawn, glow)
    for sx in (-1, 1):
        it.append(box((sx * 5.5, 51.0, -4.5), (0.3, 6.0, 7.5), "#6a1610", (sx * 18, 0, sx * -22)))
    return it


def smoke(pose="rest", n=24, color="#8a8580", op=0.55, size=0.7, rise=0.12):
    hx, hy, hz = HEAD_REST if pose == "rest" else HEAD_UP
    return [{"type": "steam", "pos": [hx + sx * 0.75, hy + 0.2, hz + 4.6], "count": n, "spread": 0.3, "rise": rise, "size": size, "color": color, "opacity": op} for sx in (-1, 1)]


def jet_to(target, pose="rest", start=0, length=None):
    hx, hy, hz = HEAD_REST if pose == "rest" else HEAD_UP
    src = (hx, hy - 0.6, hz + 4.6)
    d = [target[i] - src[i] for i in range(3)]
    L = math.sqrt(sum(v * v for v in d))
    return {"type": "jet", "from": list(src), "dir": [v / L for v in d], "length": length or L, "start": start}


def shift(items, dx=0.0, dz=0.0, dy=0.0):
    out = []
    for it in items:
        it = dict(it); p = it["pos"]; it["pos"] = [p[0] + dx, p[1] + dy, p[2] + dz]; out.append(it)
    return out


def tower_scene(eyes="closed", hour=3, pose="rest", **kw):
    return TOWER + clock_hands(hour, 0) + dragon(eyes, pose, **kw)


# ---------------------------------------------------------------- story objects
def local(x, z, yaw, lx, lz):
    a = math.radians(yaw)
    return x + lx * math.cos(a) + lz * math.sin(a), z - lx * math.sin(a) + lz * math.cos(a)


def scarf_neck(x, z, yaw=0):
    """Ibu's red scarf round her neck, with a hanging end"""
    px, pz = local(x, z, yaw, 0.45, 0.62)
    return [box((x, 3.98, z), (2.15, 0.42, 1.25), "#d02a22", (0, yaw, 0)), box((px, 3.35, pz), (0.5, 1.2, 0.14), "#d02a22", (0, yaw, 0))]


def scarf_mouth(x, z, yaw=0):
    """the scarf held over the narrator's mouth"""
    px, pz = local(x, z, yaw, 0, 0.78)
    return [box((px, 4.28, pz), (1.75, 0.62, 0.22), "#d02a22", (0, yaw, 0))]


def phone_selfie(x, z, yaw=0):
    """Bang Ojan's phone held up in his right hand (handUpQuick)"""
    px, pz = local(x, z, yaw, -1.45, 1.9)
    return [box((px, 5.3, pz), (0.62, 1.1, 0.1), "#1a1a22", (0, yaw + 180, 0)), box((px, 5.65, pz + 0.02), (0.14, 0.14, 0.12), "#ff2a2a", glow=2)]


def phone_ground(x, z):
    return [box((x, 0.07, z), (0.7, 0.1, 1.2), "#1a1a22", (0, 25, 0)), box((x, 0.13, z), (0.56, 0.04, 1.0), "#7ac0ff", (0, 25, 0), glow=1.2),
            box((x - 0.1, 0.17, z - 0.3), (0.14, 0.05, 0.14), "#ff2a2a", glow=2.5)]


def ash_pile(x, z):
    return [cyl((x, 0.6, z), 0.01, 1.2, "#5a5652", r2=1.5), cyl((x + 0.6, 0.3, z + 0.4), 0.01, 0.6, "#6a6662", r2=0.9),
            box((x - 0.55, 0.25, z + 1.3), (0.9, 0.5, 1.4), "#f4f4f4"), box((x + 0.55, 0.25, z + 1.3), (0.9, 0.5, 1.4), "#e8e8e8"),
            cyl((x, 0.03, z), 2.6, 0.05, "#1a1614")]


def ash_smoke(x, z, n=18):
    return {"type": "steam", "pos": [x, 1.2, z + 0.6], "count": n, "spread": 0.8, "rise": 0.05, "size": 1.4, "color": "#3a3634", "opacity": 0.6}


def ice_cream(x, z, yaw=0):
    """held forward in the right hand (presentPlate)"""
    px, pz = local(x, z, yaw, -1.4, 2.0)
    return [cyl((px, 3.55, pz), 0.01, 0.9, "#d8a050", r2=0.32, rot=(180, 0, 0)), cyl((px, 4.15, pz), 0.38, 0.5, "#f4a0c8"), cyl((px, 4.5, pz), 0.26, 0.3, "#fff0f6")]


def burn_marks():
    import random
    r = random.Random(3)
    out = []
    for _ in range(26):
        x, z = r.uniform(-30, 30), r.uniform(-30, 30)
        if abs(x) < 8 and abs(z) < 8:
            continue
        out.append(cyl((x, 0.18, z), r.uniform(1.0, 1.4), 0.04, "#1a1614"))
    return out


def pram(x, z):
    return [box((x, 1.6, z), (1.8, 1.2, 3.0), "#4a7ab0"), cyl((x, 2.3, z - 1.0), 1.0, 1.8, "#3a6aa0", (0, 0, 90)),
            box((x, 2.3, z + 0.3), (0.9, 0.9, 0.9), "#f0c8a8"), box((x, 2.2, z + 0.78), (0.42, 0.42, 0.12), "#ff8ab0"),
            box((x, 2.2, z + 0.86), (0.18, 0.18, 0.18), "#ffffff")] + \
           [cyl((x + sx * 1.0, 0.55, z + sz * 1.1), 0.5, 0.15, "#1a1a1a", (0, 0, 90)) for sx in (-1, 1) for sz in (-1, 1)] + \
           [box((x, 2.6, z + 2.0), (1.6, 0.15, 0.15), "#2a2a2a"), box((x, 2.0, z + 1.75), (0.15, 1.3, 0.15), "#2a2a2a")]


def stall_street(x, z, col):
    return [box((x, 1.3, z), (4.2, 2.6, 2.2), "#7a5a3c"), box((x, 2.75, z), (4.4, 0.3, 2.4), "#c9a878"),
            box((x - 2, 3.6, z - 1), (0.25, 7.2, 0.25), "#5a4030"), box((x + 2, 3.6, z - 1), (0.25, 7.2, 0.25), "#5a4030"),
            box((x, 7.3, z - 0.2), (5.2, 0.35, 3.4), col, (14, 0, 0)), box((x - 1, 3.2, z), (0.9, 0.7, 0.9), "#d84a3a"), box((x + 0.6, 3.2, z), (1.1, 0.6, 0.9), "#e8b83a")]


def car_side(x, z, color):
    return [box((x, 0.9, z), (2.2, 1.0, 4.4), color), box((x, 1.8, z - 0.2), (2.0, 0.9, 2.4), "#2a3440"),
            box((x - 0.7, 0.95, z + 2.22), (0.5, 0.3, 0.06), "#3a3a30"), box((x + 0.7, 0.95, z + 2.22), (0.5, 0.3, 0.06), "#3a3a30")] + \
           [cyl((x + sx * 1.1, 0.45, z + sz * 1.4), 0.45, 0.4, "#141414", (0, 0, 90)) for sx in (-1, 1) for sz in (-1, 1)]


def drum(x, z, burnt=False):
    if burnt:
        return [cyl((x, 0.03, z), 3.6, 0.05, "#141210"), cyl((x, 0.25, z), 1.6, 0.5, "#2a2420"),
                box((x - 0.8, 0.12, z + 1.8), (0.18, 0.18, 2.2), "#3a2a1a", (0, 30, 0)), box((x + 0.9, 0.12, z + 1.6), (0.18, 0.18, 2.2), "#3a2a1a", (0, -20, 0)),
                box((x - 1.25, 0.14, z + 2.75), (0.2, 0.2, 0.3), "#ff6a20", (0, 30, 0), glow=2), box((x + 1.25, 0.14, z + 2.6), (0.2, 0.2, 0.3), "#ff6a20", (0, -20, 0), glow=2)]
    return [cyl((x, 1.9, z), 1.9, 2.6, "#c8302a", (90, 0, 0)), cyl((x, 1.9, z + 1.32), 1.75, 0.08, "#f0e8d8", (90, 0, 0)),
            cyl((x, 1.9, z - 1.32), 1.75, 0.08, "#f0e8d8", (90, 0, 0)), box((x, 1.9, z), (0.2, 3.9, 2.7), "#e0b040"),
            box((x - 1.2, 0.3, z), (0.3, 0.6, 2.0), "#3a2a1a"), box((x + 1.2, 0.3, z), (0.3, 0.6, 2.0), "#3a2a1a")]


def speaker(x, z, melted=False):
    if melted:
        return [box((x, 1.5, z), (0.3, 3.0, 0.3), "#2a2a2e"), box((x, 3.2, z + 0.2), (2.6, 1.6, 2.0), "#3a3a3e", (25, 0, 12)),
                box((x + 0.2, 2.4, z + 1.1), (1.4, 1.6, 0.4), "#ff7a20", (10, 0, -8), glow=2.2), cyl((x + 0.5, 0.05, z + 1.2), 1.0, 0.1, "#ff7a20", glow=1.5),
                box((x + 0.3, 1.6, z + 1.2), (0.3, 1.8, 0.3), "#ff8a30", glow=2)]
    return [box((x, 1.5, z), (0.3, 3.0, 0.3), "#2a2a2e"), box((x, 4.4, z), (2.6, 2.8, 2.0), "#2a2a2e"),
            cyl((x, 4.0, z + 1.02), 0.9, 0.08, "#5a5a62", (90, 0, 0)), cyl((x, 5.2, z + 1.02), 0.4, 0.08, "#5a5a62", (90, 0, 0))]


def gear(x, y, z, r, color="#c8962a", rot=0, teeth=12, broken=False):
    it = [cyl((x, y, z), r, 0.5, color, (90, 0, 0)), cyl((x, y, z + 0.27), 0.3 * r, 0.1, "#5a4020", (90, 0, 0))]
    for k in range(teeth):
        if broken and 2 <= k <= 5:
            continue
        a = math.radians(rot + k * 360 / teeth)
        it.append(box((x + (r + 0.25) * math.sin(a), y + (r + 0.25) * math.cos(a), z), (0.5, 0.6, 0.5), color, (0, 0, -math.degrees(a))))
    return it


def gear_room(broken=False):
    """the clock room, built at ground level: stone walls, the back of the clock face, gears"""
    it = [box((0, 6, -9), (26, 12, 0.6), "#8e7c62"), box((-13, 6, -2), (0.6, 12, 14), "#9e8c72"), box((13, 6, -2), (0.6, 12, 14), "#9e8c72"),
          box((0, 0.05, -2), (26, 0.1, 14), "#6a5a48"), box((0, 12.2, -2), (26, 0.4, 14), "#5a4a38"),
          cyl((7.5, 7.5, -8.6), 3.4, 0.2, "#f4eedc", (90, 0, 0), glow=0.6)]                  # back of the clock face, lit from outside
    it += gear(-2.5, 6.5, -8.2, 2.6, rot=8, broken=broken) + gear(1.9, 4.2, -8.0, 1.6, "#b8862a", rot=20, teeth=9) + gear(-0.5, 9.4, -8.3, 1.2, "#d8a63a", teeth=8) + \
        gear(4.6, 7.4, -8.2, 1.0, "#b8862a", teeth=7) + [box((7.5, 7.5, -8.4), (0.3, 0.3, 0.8), "#2a2420"), box((3, 7.5, -8.3), (9, 0.25, 0.25), "#6a5a40")]
    if broken:
        it += [box((-3.6, 0.3, -5.6), (2.2, 0.4, 1.4), "#c8962a", (0, 30, 0)), box((-2.2, 0.25, -5.0), (1.4, 0.35, 1.0), "#c8962a", (0, -40, 0))]
    it += [box((-8, 1.2, -6), (3, 2.4, 2), "#6a4a30"), box((-8, 2.6, -6), (1, 0.6, 0.6), "#ffe0a0", glow=1.5)]
    return it


def stair_shaft():
    """inside the tower: a square shaft with steps climbing the walls (camera at the bottom looking up)"""
    it, H = [], 70
    for sx, sz, w, d in ((0, -5, 10, 0.5), (0, 5, 10, 0.5), (-5, 0, 0.5, 10), (5, 0, 0.5, 10)):
        it.append(box((sx, H / 2, sz), (w, H, d), "#8e7c62"))
    for k in range(120):
        side, t = (k // 8) % 4, (k % 8) / 8
        y = k * 0.55
        x, z = [(-4 + 8 * t, -3.8), (3.8, -4 + 8 * t), (4 - 8 * t, 3.8), (-3.8, 4 - 8 * t)][side]
        it.append(box((x, y, z), (2.4, 0.35, 2.4), "#b9a688"))
    for k in range(6):
        it.append(box((-4.7, 6 + k * 11, 0), (0.12, 2.6, 1.2), "#ffd890", glow=1.2))
    return it


BS = 2.5                        # the head's scale on the belfry
BHEAD = (0.0, 1.3 * BS + 0.3, -10 - 4.4 * BS)
EYE_L = (BHEAD[0] - 1.15 * BS, BHEAD[1] + 0.55 * BS, BHEAD[2] + 1.93 * BS)


def belfry(eyes="both", eye_color="#ffd23a", s=BS, yawn=False):
    """the top of the tower at ground level: stone floor, pillars, the bell overhead, the giant head beyond the parapet"""
    it = [box((0, 0.05, 0), (22, 0.1, 22), "#b9a688"), box((0, 0.6, -9), (22, 1.2, 0.8), "#cbbd9e"),
          box((-10.6, 0.6, 0), (0.8, 1.2, 22), "#cbbd9e"), box((10.6, 0.6, 0), (0.8, 1.2, 22), "#cbbd9e")]
    for sx in (-1, 1):
        for sz in (-1, 1):
            it.append(box((sx * 10, 7, sz * 9.4), (2.2, 14, 2.2), "#b9a688"))
    it += [cyl((0, 12.5, 2), 3.2, 6, "#c8962a", r2=5.2, glow=0.15), box((0, 14.2, -9), (22, 1.4, 2.4), "#e6dcc4")]
    it += head(BHEAD, s, eyes, eye_color, yawn, glow=1.2)
    # the neck behind the head and a coil passing on each side
    it.append(seg((0, BHEAD[1], BHEAD[2] - 1.5 * s), (-6, BHEAD[1] - 2, BHEAD[2] - 9 * s), 1.4 * s, RED, round_=True, t2=1.6 * s))
    for sx in (-1, 1):
        it.append(seg((sx * 20, -2, -14), (sx * 26, 6, -60), 4.5, RED, round_=True, t2=5.5))
    return it


def kitchen_clock():
    return [cyl((8, 8.5, -10.7), 1.3, 0.2, "#f4eedc", (90, 0, 0)), cyl((8, 8.5, -10.75), 1.5, 0.2, "#5a3a24", (90, 0, 0)),
            box((8, 8.9, -10.55), (0.14, 0.8, 0.06), "#1c1814"), box((8.3, 8.5, -10.55), (0.6, 0.12, 0.06), "#1c1814")]
