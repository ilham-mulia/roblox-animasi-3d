"""The town of 'naga-menara': an old town around a square (alun-alun) with the dragon's clock tower in the middle.
Six views on one sheet. usage: .venv/Scripts/python projects/naga-dunia/make_story.py
Map (tower at the origin, its clock faces south = +Z):
  north  z<0 : town hall (Pak Wali) on the square, fire station up the north road
  east   x>0 : market stalls (pedagang) on the square
  south  z>0 : shop row with the ice-cream shop (Bang Ojan's spot)
  west   x<0 : houses; the narrator's house is the one with the green roof at (-46, 14); the ice-cream shop is at (10, 46)"""
import json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R = random.Random(11)

# reuse the tower and dragon from the preview, moved to the origin
src = open(os.path.join(ROOT, "projects", "naga-preview", "make_story.py"), encoding="utf-8").read().split("\ndef A(")[0]
src = src.replace("TX, TZ = 3.0, -58.0", "TX, TZ = 0.0, 0.0")
ns = {"__file__": os.path.join(ROOT, "projects", "naga-preview", "make_story.py")}
exec(src, ns)
box, cyl, tower, clock_hands, dragon_on_tower, nose_smoke = (ns[k] for k in ("box", "cyl", "tower", "clock_hands", "dragon_on_tower", "nose_smoke"))
json.dump(json.load(open(os.path.join(ROOT, "projects", "naga-menara", "cast.json"), encoding="utf-8-sig")),
          open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)

COBBLE, PAVE, PAVE2, GRASSC = "#8a8378", "#cbbd9e", "#b3a586", "#5aa848"
items = []
SQ = 34  # half size of the square

# ---------------------------------------------------------------- square, roads
items += [box((0, 0.07, 0), (2 * SQ, 0.14, 2 * SQ), PAVE)]
for k in range(-SQ + 4, SQ, 8):                       # paving pattern
    items.extend([box((k, 0.15, 0), (0.4, 0.04, 2 * SQ - 2), PAVE2), box((0, 0.15, k), (2 * SQ - 2, 0.04, 0.4), PAVE2)])
items.append(cyl((0, 0.2, 0), 11, 0.2, PAVE2))        # ring around the tower
for sx in (-1, 1):
    for sz in (-1, 1):
        cx, cz = sx * 22, sz * 22
        items.append(box((cx, 0.2, cz), (14, 0.2, 14), GRASSC))
        items.append(box((cx - sx * 8, 0.5, cz), (1.5, 0.8, 4), "#7a5236"))   # bench


def road(x0, z0, x1, z1, w=10):
    if x0 == x1:
        items.append(box((x0, 0.05, (z0 + z1) / 2), (w, 0.1, abs(z1 - z0)), COBBLE))
    else:
        items.append(box(((x0 + x1) / 2, 0.05, z0), (abs(x1 - x0), 0.1, w), COBBLE))


for d in (1, -1):
    road(0, d * (SQ if d > 0 else 54), 0, d * 135); road(d * SQ, 0, d * 135, 0)
road(-135, 70, 135, 70, 8); road(-135, -70, 135, -70, 8); road(70, -135, 70, 135, 8); road(-70, -135, -70, 135, 8)


def house(x, z, face, wall, roof, w=10.0, d=9.0, h=6.5, along_x=True):
    items.append(box((x, h / 2, z), (w, h, d) if along_x else (d, h, w), wall))
    s = d / math.sqrt(2) * 1.06
    items.append(box((x, h, z), (w + 0.8, s, s), roof, (45, 0, 0)) if along_x else box((x, h, z), (s, s, w + 0.8), roof, (0, 0, 45)))
    if along_x:
        items.append(box((x, 1.6, z + face * (d / 2 + 0.06)), (1.6, 3.2, 0.12), "#5a3a24"))
        for dx in (-3, 3):
            items.append(box((x + dx, 3.6, z + face * (d / 2 + 0.06)), (1.8, 1.6, 0.12), "#f0d890", glow=0.3))
    else:
        items.append(box((x + face * (d / 2 + 0.06), 1.6, z), (0.12, 3.2, 1.6), "#5a3a24"))
        for dz in (-3, 3):
            items.append(box((x + face * (d / 2 + 0.06), 3.6, z + dz), (0.12, 1.6, 1.8), "#f0d890", glow=0.3))


def tree(x, z):
    items.append(cyl((x, 1.5, z), 0.35, 3.0, "#6a4a2a"))
    g = R.choice(["#4a9a3a", "#5aa848", "#3e8a34"])
    items.extend([box((x, 4.6, z), (3.4, 2.6, 3.4), g), box((x, 6.2, z), (2.2, 1.4, 2.2), g)])


def lamp(x, z):
    items.extend([cyl((x, 2.6, z), 0.12, 5.2, "#2a2a30"), box((x, 5.4, z), (0.7, 0.8, 0.7), "#ffe0a0", glow=1.6)])


def stall(x, z, awning):
    items.extend([box((x, 0.9, z), (4.5, 1.8, 3), "#9a6a3e"), box((x, 2.5, z - 1.2), (0.2, 3.4, 0.2), "#6a4a2a"),
              box((x, 4.2, z), (5.2, 0.25, 4.2), awning, (0, 0, 8)),
              box((x - 1, 2.05, z + 0.5), (1.2, 0.5, 1), R.choice(["#e05a2a", "#f0c040", "#6ab040"]))])


# north: town hall
items += [box((0, 6, -48), (34, 12, 12), "#efe8da"), box((0, 12.6, -48), (36, 1.2, 14), "#c8bca4"),
          cyl((0, 15.5, -48), 0.01, 5, "#3a5a8a", r2=9), box((0, 2.5, -41.5), (8, 5, 0.2), "#5a3a24")]
for k in range(-3, 4):
    items.append(cyl((k * 4.4, 5.5, -41.4), 0.6, 11, "#f8f4ea"))
# fire station up the north road
items += [box((16, 5, -62), (16, 10, 12), "#b8322a"), box((16, 10.4, -62), (17, 0.8, 13), "#7a1e18")]
for dx in (-4, 4):
    items.append(box((16 + dx, 3, -55.9), (5.5, 6, 0.15), "#e8e0d0"))
items.append(box((16, 8.4, -55.9), (9, 1.2, 0.15), "#f2c230", glow=0.5))
# east: market stalls on the square
for i, z in enumerate(range(-24, 25, 8)):
    stall(28, z, ["#d04a3a", "#3a8ad0", "#f0c040", "#4a9a4a", "#e85a8a", "#d04a3a", "#3a8ad0"][i])
# south: shop row facing the square, ice-cream shop in the middle
for i, x in enumerate((-30, -20, -10, 10, 20, 30)):
    wall = "#fbe0f0" if x == 10 else R.choice(["#e8d8b8", "#c8e0e8", "#f0e4c8", "#d8e8c8"])
    items.extend([box((x, 4, 46), (9.4, 8, 10), wall), box((x, 2.2, 40.9), (7, 3.2, 0.12), "#9ac8e8", glow=0.15),
              box((x, 4.6, 39.8), (9.4, 0.2, 2.6), "#e85a8a" if x == 10 else R.choice(["#d04a3a", "#3a8ad0", "#4a9a4a"]), (-18, 0, 0))])
items += [box((10, 7.0, 40.8), (6, 1.2, 0.2), "#ffffff", glow=0.6), cyl((13, 9.6, 46), 1.1, 2.2, "#f8e0b0"),
          cyl((13, 11.2, 46), 1.25, 1.4, "#f4a0c8")]                       # giant ice-cream sign
# west: houses facing the square; narrator's house has the green roof
for i, z in enumerate((-26, -14, 14, 26)):
    house(-46, z, 1, R.choice(["#f2e8d8", "#e8d0b0", "#d8e4ea"]), "#3e8a3a" if z == 14 else R.choice(["#b0402e", "#6a3a2a", "#8a5a3a"]), along_x=False)

# outer town
WALLS = ["#f2e8d8", "#e8d0b0", "#d8e4ea", "#f0d8d8", "#e0ead0", "#f4f0e0"]
ROOFS = ["#b0402e", "#3a5a8a", "#6a3a2a", "#8a5a3a", "#a0482e"]
for gx in range(-126, 127, 15):
    for gz in range(-126, 127, 15):
        if max(abs(gx), abs(gz)) < 58:
            continue
        if any(abs(gx - r) < 9 for r in (0, 70, -70)) or any(abs(gz - r) < 9 for r in (0, 70, -70)):
            continue
        if 6 < gx < 26 and -70 < gz < -54:
            continue
        if R.random() < 0.85:
            house(gx, gz, 1 if gz < 0 else -1, R.choice(WALLS), R.choice(ROOFS))
        elif R.random() < 0.8:
            tree(gx, gz)
for k in range(4):
    a = k / 4 * 2 * math.pi + 0.4
for sx in (-1, 1):
    for sz in (-1, 1):
        for t in range(3):
            tree(sx * (17 + t * 5), sz * (17 + (2 - t) * 5))
for z in range(-126, 127, 16):
    if abs(z) > SQ + 2:
        lamp(6.2, z); lamp(-6.2, z + 8); lamp(z, 6.2); lamp(z + 8, -6.2)
for k in range(-28, 29, 14):
    lamp(k, SQ - 2); lamp(k, -SQ + 2); lamp(SQ - 2, k + 7); lamp(-SQ + 2, k + 7)


def car(x, z, along_z, color):
    L, W = 4.4, 2.2
    sx, sz = (W, L) if along_z else (L, W)
    items.extend([box((x, 0.9, z), (sx, 1.0, sz), color), box((x, 1.8, z), (sx * 0.9 if along_z else sx * 0.55, 0.9, sz * 0.55 if along_z else sz * 0.9), "#2a3440")])


for i, (x, z, az) in enumerate(((2.5, 60, True), (-2.5, 95, True), (2.5, -90, True), (60, -2.5, False), (-85, 2.5, False), (100, 2.5, False))):
    car(x, z, az, ["#d03a2a", "#2a6ad0", "#f0f0f0", "#f0c020", "#3a9a5a", "#2a2a2a"][i])

GRASS = {"houses": {"count": 0}, "ground": {"dark": "#3a6a2a", "light": "#6a9a4a", "straw": "#8ab060", "strawCount": 300, "repeat": 60}}
SHADOW = {"focus": [0, 0, 0], "extent": 140}
DAY = items + tower() + clock_hands(3, 0) + dragon_on_tower("closed")
NIGHT = items + tower() + clock_hands(12, 0) + dragon_on_tower("both")


def A(ch, x, z, yaw=0, face="neutralTalk", look=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    if look:
        a["look"] = look
    return a


def cam(pos, target, fov=47):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": pos, "target": target, "ease": "linear"}]}


CROWD = [{"palette": "water", "count": 18, "area": [-24, 8, 20, 22], "facing": 180, "mood": "calm", "walk": 0.5, "bothWays": True, "seed": 2},
         {"palette": "fire", "count": 14, "area": [-24, -30, 20, -14], "facing": 0, "mood": "calm", "walk": 0.5, "bothWays": True, "seed": 5}]
PEOPLE = [A("ojan", 8, 30, 180, "bigHappy"), A("eskrim", 12, 31, 190, "happyArcs"), A("pedagang", 24, -2, 270, "neutralTalk"),
          A("aku", -38, 16, 90, "neutralTalk"), A("ibu", -39, 19, 100, "dotSmile")]
FAR = {"fog": {"color": "#c4d2ec", "density": 0.0011}}
NEAR = {"fog": {"color": "#c4d2ec", "density": 0.003}}
views = [
    ("Dari atas (peta kota)", "DAY_SUN", FAR, DAY, [], cam([0, 290, 2], [0, 0, 0], 47)),
    ("Atas miring: alun-alun & menara", "DAY_SUN", FAR, DAY, [], cam([95, 95, 120], [0, 14, 0], 47)),
    ("Di alun-alun (siang)", "DAY_SUN", NEAR, DAY, [], cam([-5, 3.2, 33], [0, 22, 0], 60)),
    ("Jalan selatan menuju menara (senja)", "DUSK_MAGENTA", None, DAY, [], cam([-3, 4, 125], [0, 24, 0], 45)),
    ("Dari rumah Aku (atap hijau)", "DAY_SUN", NEAR, DAY, [], cam([-62, 14, 38], [0, 20, -4], 50)),
    ("Malam: jam mati, naga bangun", "NIGHT_EMBER", None, NIGHT, None, cam([60, 22, 85], [0, 34, 0], 47)),
]
story = {"audio": "audio/kota.wav", "names": [], "sfx": [], "endHoldFrames": 1, "width": 960, "height": 720, "shots": []}
for i, (label, look, fog, props, crowds, camera) in enumerate(views):
    shot = {"id": f"{i + 1:02d}", "cue": i, "set": "nightField", "setParams": GRASS, "look": look, "actors": PEOPLE,
            "crowds": CROWD if crowds is not None else [], "vfx": [{"type": "props", "items": props}] + (nose_smoke() if props is NIGHT else []),
            "shadow": SHADOW, "camera": camera}
    if fog:
        shot["lookOverrides"] = fog
    story["shots"].append(shot)
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"))
words = [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(views))]
json.dump({"speech_end": float(len(views)), "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([v[0] for v in views], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(views)} views, {len(DAY)} props")
