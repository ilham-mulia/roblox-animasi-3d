"""Example city built from `props` on a grass field, seen from six angles (one shot per view).
usage: .venv/Scripts/python projects/kota/make_story.py"""
import json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R = random.Random(7)

cast = {}
for g in ("g1", "g2", "g3", "g4"):
    cast.update(json.load(open(os.path.join(ROOT, "projects", "karakter", g, "cast.json"), encoding="utf-8-sig")))
json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)


# ---------------------------------------------------------------- primitives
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


# ---------------------------------------------------------------- city pieces
ASPHALT, LINE, WALK = "#3a3a3e", "#f0d050", "#b8b4aa"
items = []


def road_x(z, w, x0, x1):  # a road running along X
    items.append(box(((x0 + x1) / 2, 0.06, z), (x1 - x0, 0.12, w), ASPHALT))
    for x in range(int(x0) + 2, int(x1) - 2, 6):
        items.append(box((x + 1.5, 0.13, z), (3, 0.04, 0.35), LINE))


def road_z(x, w, z0, z1):  # a road running along Z
    items.append(box((x, 0.06, (z0 + z1) / 2), (w, 0.12, z1 - z0), ASPHALT))
    for z in range(int(z0) + 2, int(z1) - 2, 6):
        items.append(box((x, 0.13, z + 1.5), (0.35, 0.04, 3), LINE))


def tower(x, z, w, d, h, wall, glass, round_=False):
    if round_:
        items.append(cyl((x, h / 2, z), w / 2, h, wall))
    else:
        items.append(box((x, h / 2, z), (w, h, d), wall))
    items.append(box((x, 1.6, z), (w + 0.3, 3.2, d + 0.3), "#2a2a30") if not round_ else cyl((x, 1.6, z), w / 2 + 0.15, 3.2, "#2a2a30"))
    y = 5.0
    while y < h - 2:
        if round_:
            items.append(cyl((x, y, z), w / 2 + 0.08, 1.7, glass, glow=0.08))
        else:
            items.extend([box((x, y, z + d / 2 + 0.05), (w * 0.88, 1.7, 0.12), glass, glow=0.08), box((x, y, z - d / 2 - 0.05), (w * 0.88, 1.7, 0.12), glass, glow=0.08),
                          box((x + w / 2 + 0.05, y, z), (0.12, 1.7, d * 0.88), glass, glow=0.08), box((x - w / 2 - 0.05, y, z), (0.12, 1.7, d * 0.88), glass, glow=0.08)])
        y += 3.4
    items.append(box((x, h + 1.0, z), (w * 0.5, 2.0, d * 0.5), "#7a7a80"))
    if R.random() < 0.6:
        items.append(cyl((x + w * 0.15, h + 2 + 3, z), 0.15, 6, "#c0c0c8", r2=0.25))
        items.append(box((x + w * 0.15, h + 8.1, z), (0.4, 0.4, 0.4), "#ff3a2a", glow=2))


def house(x, z, face, wall, roof, w=10.0, d=9.0, h=6.5):
    f = face
    items.append(box((x, h / 2, z), (w, h, d), wall))
    s = d / math.sqrt(2) * 1.06
    items.append(box((x, h, z), (w + 0.8, s, s), roof, (45, 0, 0)))
    items.append(box((x, 1.6, z + f * (d / 2 + 0.06)), (1.6, 3.2, 0.12), "#5a3a24"))
    for dx in (-3, 3):
        items.append(box((x + dx, 3.6, z + f * (d / 2 + 0.06)), (1.8, 1.6, 0.12), "#8ab4d8"))
    items.append(box((x + w * 0.3, h + 2.6, z - f * 1.2), (1.2, 2.6, 1.2), "#6a4a3a"))


def shop(x, z, face, wall, awning, sign):
    w, d, h = 9.0, 8.0, 7.0
    items.append(box((x, h / 2, z), (w, h, d), wall))
    items.append(box((x, 2.0, z + face * (d / 2 + 0.06)), (w * 0.75, 3.0, 0.12), "#9ac8e8", glow=0.15))
    items.append(box((x, 4.2, z + face * (d / 2 + 1.2)), (w, 0.2, 2.6), awning, (face * 18, 0, 0)))
    items.append(box((x, 6.0, z + face * (d / 2 + 0.08)), (w * 0.6, 1.2, 0.15), sign, glow=0.8))


def apartment(x, z, h, wall):
    w, d = 12.0, 10.0
    items.append(box((x, h / 2, z), (w, h, d), wall))
    y = 3.0
    while y < h - 1:
        for dx in (-3.5, 0, 3.5):
            items.append(box((x + dx, y, z + d / 2 + 0.06), (1.8, 1.6, 0.12), "#6a8aa8"))
            items.append(box((x + dx, y - 1.0, z + d / 2 + 0.7), (2.6, 0.2, 1.3), "#d8d4cc"))
        y += 3.2
    items.append(box((x, h + 0.25, z), (w + 0.4, 0.5, d + 0.4), "#7a5a4a"))


def tree(x, z, pine=None):
    pine = R.random() < 0.45 if pine is None else pine
    items.append(cyl((x, 1.5, z), 0.35, 3.0, "#6a4a2a"))
    if pine:
        items.append(cyl((x, 4.5, z), 0.01, 4.0, "#2e6a3a", r2=2.2))
        items.append(cyl((x, 6.6, z), 0.01, 3.0, "#3a7a44", r2=1.6))
    else:
        g = R.choice(["#4a9a3a", "#5aa848", "#3e8a34"])
        items.append(box((x, 4.6, z), (3.4, 2.6, 3.4), g))
        items.append(box((x, 6.2, z), (2.2, 1.4, 2.2), g))


def car(x, z, along_z, color):
    L, W = 4.4, 2.2
    sx, sz = (W, L) if along_z else (L, W)
    items.append(box((x, 0.9, z), (sx, 1.0, sz), color))
    items.append(box((x, 1.8, z), (sx * 0.9 if along_z else sx * 0.55, 0.9, sz * 0.55 if along_z else sz * 0.9), "#2a3440"))
    for a in (-1, 1):
        for b in (-1, 1):
            if along_z:
                items.append(cyl((x + a * W / 2, 0.45, z + b * L * 0.32), 0.45, 0.4, "#141414", (0, 0, 90)))
            else:
                items.append(cyl((x + a * L * 0.32, 0.45, z + b * W / 2), 0.45, 0.4, "#141414", (90, 0, 0)))


def lamp(x, z):
    items.append(cyl((x, 3.0, z), 0.12, 6.0, "#3a3a40"))
    items.append(box((x, 6.1, z), (0.8, 0.3, 0.8), "#fff0c0", glow=1.5))


# roads (the north-south roads stop at the river and cross it on bridges)
RIVER_Z, RIVER_W = -75.0, 10.0
for zz, ww in ((0, 12), (50, 8), (-50, 8)):
    road_x(zz, ww, -100, 100)
for xx, ww in ((0, 12), (50, 8), (-50, 8)):
    road_z(xx, ww, -100, RIVER_Z - RIVER_W / 2 - 1)
    road_z(xx, ww, RIVER_Z + RIVER_W / 2 + 1, 100)
    items.append(box((xx, 0.5, RIVER_Z), (ww + 1, 1.0, RIVER_W + 3), "#9a948a"))
    for sx in (-1, 1):
        items.append(box((xx + sx * (ww / 2 + 0.3), 1.5, RIVER_Z), (0.4, 1.2, RIVER_W + 3), "#7a746a"))
for bz in (RIVER_Z - RIVER_W / 2 - 0.4, RIVER_Z + RIVER_W / 2 + 0.4):
    items.append(box((0, 0.3, bz), (220, 0.6, 0.8), "#8a847a"))
# sidewalks along the central avenue and cross street
for sx in (-1, 1):
    items.append(box((sx * 7.5, 0.15, -12 - 33), (3, 0.3, 66) if True else None, WALK))
    items.append(box((sx * 7.5, 0.15, 9 + 34), (3, 0.3, 68), WALK))
    items.append(box((-9 - 36, 0.15, sx * 7.5), (72, 0.3, 3), WALK))
    items.append(box((9 + 36, 0.15, sx * 7.5), (72, 0.3, 3), WALK))

# downtown: two blocks of towers north of the cross street
for bx in (-1, 1):
    spots = [(bx * 18, -18), (bx * 36, -18), (bx * 18, -37), (bx * 36, -37)]
    for i, (tx, tz) in enumerate(spots):
        h = (58 if i == 0 else 30 + R.random() * 22) * (1.0 if bx > 0 else 0.85)
        wall = R.choice(["#c8ccd2", "#8a96a6", "#d8d0c0", "#a8b4c0", "#6a7484"])
        glass = R.choice(["#4a7aa8", "#5a8ab0", "#3a6a90", "#6a9ab8"])
        tower(tx, tz, 13 if i else 15, 13 if i else 15, h, wall, glass, round_=(bx < 0 and i == 3))

# park with a fountain and a clock tower (south-east block)
items += [box((27.5, 0.08, 27.5), (36, 0.16, 36), "#5aa848"),
          box((27.5, 0.12, 27.5), (36, 0.08, 3), WALK), box((27.5, 0.12, 27.5), (3, 0.08, 36), WALK),
          cyl((27.5, 0.6, 27.5), 5.0, 1.2, "#b8b4aa"), cyl((27.5, 0.7, 27.5), 4.4, 1.25, "#5ac8e8", glow=0.35),
          cyl((27.5, 2.0, 27.5), 0.6, 3.0, "#b8b4aa"), cyl((27.5, 3.7, 27.5), 1.6, 0.4, "#b8b4aa"),
          box((40, 13, 14), (5, 26, 5), "#c8a878"), box((40, 27.5, 14), (5.6, 3, 5.6), "#a8885a"),
          cyl((40, 31.5, 14), 0.01, 5, "#5a6a8a", r2=3.6)]
for sx in (-1, 1):
    items.append(cyl((40, 22, 14 + sx * 2.55), 1.6, 0.15, "#f4f0e0", (90, 0, 0)))
for k in range(14):
    a = k / 14 * 2 * math.pi
    tree(27.5 + 13 * math.cos(a), 27.5 + 13 * math.sin(a))

# shops and apartments (south-west block)
for i, (wall, awn, sign) in enumerate((("#e8d8b8", "#d04a3a", "#ffd040"), ("#c8e0e8", "#3a8ad0", "#ffffff"), ("#f0c8d0", "#e85a8a", "#ffe0f0"), ("#d8e8c8", "#4a9a4a", "#fff0a0"))):
    shop(-13 - i * 9.5, 13.5, -1, wall, awn, sign)
for ax, az, h in ((-18, 34, 16), (-36, 34, 13)):
    apartment(ax, az, h, R.choice(["#e0c8a8", "#c8b8d8", "#b8d0c0"]))

# outer ring: houses and trees
WALLS = ["#f2e8d8", "#e8d0b0", "#d8e4ea", "#f0d8d8", "#e0ead0", "#f4f0e0"]
ROOFS = ["#b0402e", "#3a5a8a", "#4a6a3a", "#6a3a2a", "#8a5a3a"]
for gx in range(-90, 91, 16):
    for gz in range(-94, 95, 16):
        if max(abs(gx), abs(gz)) < 56:
            continue
        if any(abs(gx - r) < 9 for r in (0, 50, -50)) or any(abs(gz - r) < 9 for r in (0, 50, -50)):
            continue
        if RIVER_Z - 12 < gz < RIVER_Z + 12:
            continue
        if R.random() < 0.8:
            house(gx, gz, 1 if gz > 0 else -1, R.choice(WALLS), R.choice(ROOFS))
        if R.random() < 0.7:
            tree(gx + R.choice((-7, 7)), gz + R.uniform(-5, 5))
for k in range(16):
    tree(R.uniform(-95, 95), RIVER_Z + R.choice((-10, 10)))

# street furniture and traffic
for z in range(-90, 91, 18):
    if abs(z - RIVER_Z) > 8:
        lamp(7.5, z + 4)
        lamp(-7.5, z - 4)
CARS = ["#d03a2a", "#2a6ad0", "#f0f0f0", "#2a2a2a", "#f0c020", "#3a9a5a"]
for i, z in enumerate((-90, -58, -30, -14, 18, 34, 60, 86)):
    car(3 if i % 2 else -3, z, True, CARS[i % len(CARS)])
for i, x in enumerate((-80, -60, -26, 20, 34, 72)):
    car(x, 3 if i % 2 else -3, False, CARS[(i + 2) % len(CARS)])
for i, z in enumerate((-30, 20, 70)):
    car(50 + (2 if i % 2 else -2), z, True, CARS[(i + 4) % len(CARS)])

CITY = [{"type": "props", "items": items}, {"type": "water", "pos": [0, 0.08, RIVER_Z], "size": [220, RIVER_W]}]
GRASS = {"houses": {"count": 0}, "ground": {"dark": "#3a6a2a", "light": "#6a9a4a", "straw": "#8ab060", "strawCount": 300, "repeat": 60}}
FOG_FAR = {"fog": {"color": "#c4d2ec", "density": 0.0009}}
FOG_NEAR = {"fog": {"color": "#c4d2ec", "density": 0.002}}
SHADOW = {"focus": [0, 0, 0], "extent": 110}


def A(ch, x, z, yaw=0, face="neutralTalk", clip=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    if clip:
        a["clips"] = [{"clip": clip, "at": -30}]
    return a


def cam(pos, target, fov=47):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": pos, "target": target, "ease": "linear"}]}


PEOPLE = [A("rafi", 9.5, -10, 200, "bigHappy", "walk"), A("sinta", 10.5, -13, 160, "happyArcs"), A("papa", -9, -11, 20, "neutralTalk"),
          A("adik", -10, -14, 10, "bigHappy", "wave")]
CROWDS = [{"palette": "water", "count": 10, "area": [6.5, -46, 9, -16], "facing": 0, "walk": 0.7, "bothWays": True, "seed": 1},
          {"palette": "fire", "count": 10, "area": [-9, -46, -6.5, -16], "facing": 180, "walk": 0.7, "bothWays": True, "seed": 2},
          {"palette": "water", "count": 8, "area": [10, 6.5, 44, 9], "facing": 90, "walk": 0.6, "bothWays": True, "seed": 3}]

views = [
    ("Dari atas", cam([0, 235, 2], [0, 0, 0], 47), FOG_FAR),
    ("Atas miring (pemandangan kota)", cam([105, 85, 105], [0, 4, -5], 47), FOG_FAR),
    ("Dari bawah (lihat gedung)", cam([2.5, 1.4, 2], [16, 34, -30], 64), FOG_NEAR),
    ("Samping kiri", cam([-165, 22, 0], [0, 14, 0], 42), FOG_FAR),
    ("Samping kanan", cam([165, 22, 0], [0, 14, 0], 42), FOG_FAR),
    ("Depan (jalan utama)", cam([1.5, 7, 98], [0, 10, 0], 47), FOG_NEAR),
]
story = {"audio": "audio/kota.wav", "names": [], "sfx": [], "endHoldFrames": 1, "width": 960, "height": 720, "shots": []}
for i, (label, camera, fog) in enumerate(views):
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, "set": "nightField", "setParams": GRASS, "look": "DAY_SUN", "lookOverrides": fog,
                           "actors": PEOPLE, "crowds": CROWDS, "vfx": CITY, "shadow": SHADOW, "camera": camera})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"))
words = [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(views))]
json.dump({"speech_end": float(len(views)), "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([v[0] for v in views], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(views)} views, {len(items)} props")
