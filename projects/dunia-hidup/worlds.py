"""Full worlds for stories: town (kota), village (desa), beach (pantai), mountain (gunung) and the inside of a house
(ruang tamu, kamar, dapur). Every world is filled out to the horizon: a ring of buildings, forest, hills and mountains
behind it, so no camera direction ends in empty ground. Uses the town kit (studi-gaya/world2.py) for props and the sculta
models in public/models (make_world.py) for trees, furniture, mountains and village buildings, drawn instanced.
Each builder returns a list of vfx (props, model, animal, water ...) and the ground colours for the nightField set."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "studi-gaya"))
import world2 as W

GRASS = {"houses": {"count": 0}, "ground": {"dark": "#4f9a34", "light": "#6ab84a", "straw": "#8ac860", "strawCount": 0, "repeat": 60}}
SAND = {"houses": {"count": 0}, "ground": {"dark": "#d8bf88", "light": "#efdcaa", "straw": "#c8a870", "strawCount": 300, "repeat": 50}}
SNOW = {"houses": {"count": 0}, "ground": {"dark": "#d6dee8", "light": "#f6f9fc", "straw": "#c8d2de", "strawCount": 200, "repeat": 40}}
BURNT = {"houses": {"count": 0}, "ground": {"dark": "#2e2a1e", "light": "#5a5030", "straw": "#8a6030", "strawCount": 600, "repeat": 40}}


def M(src, x, z, yaw=0, s=1.0, y=0.0, tint=None, **kw):
    d = {"src": src, "pos": [round(x, 2), round(y, 2), round(z, 2)], "yaw": round(yaw, 1), "scale": round(s, 3)}
    if tint:
        d["tint"] = tint
    d.update(kw)
    return d


def scatter(src, n, box, seed, s=(1, 1), avoid=None, y=0.0, tint=None, yaw=True):
    R, out, tries = random.Random(seed), [], 0
    while len(out) < n and tries < n * 30:
        tries += 1
        x, z = R.uniform(box[0], box[2]), R.uniform(box[1], box[3])
        if avoid and avoid(x, z):
            continue
        out.append(M(src, x, z, R.uniform(0, 360) if yaw else 0, R.uniform(*s), y, tint))
    return out


def ring(src, n, r0, r1, seed, s=(1, 1), cx=0, cz=0, arc=(0, 360), tint=None):
    R, out = random.Random(seed), []
    for i in range(n):
        a = math.radians(arc[0] + (arc[1] - arc[0]) * (i + R.random() * 0.8) / n)
        r = R.uniform(r0, r1)
        out.append(M(src, cx + math.cos(a) * r, cz + math.sin(a) * r, R.uniform(0, 360), R.uniform(*s), 0, tint))
    return out


def horizon(seed=1, snow=False, r=380, cx=0, cz=0):
    """the far ring: mountains and hills all round, so the end of every view is land, not empty ground"""
    it = ring("gunung_salju" if snow else "gunung", 14, r, r + 80, seed, (2.0, 3.2), cx, cz)
    it += ring("bukit", 18, r - 120, r - 40, seed + 1, (1.6, 2.6), cx, cz, tint={"main": "#e8eef4"} if snow else None)
    return it


def forest(n, r0, r1, seed, cx=0, cz=0, kinds=("pohon", "cemara"), arc=(0, 360), s=(1.4, 2.2), tint=None):
    it = []
    for k, src in enumerate(kinds):
        it += ring(src, n // len(kinds), r0, r1, seed + k * 7, s, cx, cz, arc, tint)
    return it


def model(items):
    return {"type": "model", "items": items}


def props(items):
    return {"type": "props", "items": items}


def animals(items):
    return {"type": "animal", "items": items}


def An(src, x, z, yaw=0, act="idle", **kw):
    d = {"src": src, "pos": [round(x, 2), round(z, 2)], "yaw": yaw, "act": act}
    d.update(kw)
    return d


# ================================================================== KOTA (town)
def kota(lit=0.0):
    """the house-style town at the origin (roads along x = 0 and z = 0), extended: the roads run on to the horizon,
    a skyline of towers rings the north and east, suburbs of houses and trees the south and west, mountains behind"""
    town = [i for i in W.town() if not (i.get("mat") == "grass" and i["size"][0] > 400)]
    town += W.road(0, -420, 0, -120, along="z") + W.road(0, 120, 0, 420, along="z") + W.road(-420, 0, -120, 0, along="x") + W.road(120, 0, 420, 0, along="x")
    for z in list(range(-400, -120, 24)) + list(range(130, 400, 24)):
        town += W.street_lamp(-8.6, z, 90) + W.street_lamp(8.6, z + 12, 270)
    for (x, z, c) in ((-3, 70, "#2a8a5a"), (3, -70, "#e8e8e8"), (40, -3, "#d8463a"), (-3, -150, "#3a7ad8")):
        town += W.car(x, z, 0 if abs(x) < 5 else 90, c)
    m = []
    # skyline: towers north and east of the centre, closer ones smaller
    R = random.Random(4)
    for k in range(70):
        a = math.radians(R.uniform(-170, 10)); r = R.uniform(140, 330)
        x, z = math.cos(a) * r, math.sin(a) * r
        if abs(x) < 16 or abs(z) < 16:
            continue
        m.append(M(R.choice(["gedung_a", "gedung_b", "gedung_c"]), x, z, R.choice([0, 90]), R.uniform(1.3, 2.4) * (0.7 + r / 330 * 0.6)))
    # suburbs south and west: village houses in rows with trees between
    for k in range(80):
        a = math.radians(R.uniform(15, 255)); r = R.uniform(130, 300)
        x, z = math.cos(a) * r, math.sin(a) * r
        if abs(x) < 18 or abs(z) < 18:
            continue
        m.append(M("rumah_desa", x, z, R.choice([0, 90, 180, 270]), 1.9, tint={"main": R.choice(["#e8d8b8", "#f0e0c8", "#dce6ec", "#f2dcc8"]), "roof": R.choice(["#c8582a", "#b84a2a", "#d86a3a"])}))
    m += forest(120, 110, 340, 8, kinds=("pohon", "pohon", "cemara"))
    m += horizon(3)
    # street life by the main road
    m += [M("pohon", -11, z, 0, 1.3) for z in (-46, -78, 30, 56, 82)] + [M("pohon", 11, z, 0, 1.3) for z in (-34, -58, 22, 60, 94)]
    m += [M("lampu_lalin", -7.6, -7.6, 0, 1.6), M("lampu_lalin", 7.6, 7.6, 180, 1.6), M("halte", 10.8, 40, 270, 1.7),
          M("motor", 7.2, 46, 0, 1.6), M("motor", 7.2, 49, 0, 1.6, tint={"main": "#2a6ad8"}), M("motor", -7.0, -40, 180, 1.6, tint={"main": "#1a1a1a"}),
          M("gerobak", 10.5, 14, 270, 1.6), M("gerobak", 11, -20, 270, 1.6, tint={"main": "#e8a23a"}), M("semak", -11, 40, 0, 1.6), M("semak", 11.5, 70, 0, 1.6),
          M("tanaman", 13.5, -12, 0, 1.6), M("tanaman", 16.5, -12, 0, 1.6)]
    m += scatter("bunga", 40, (40, 35, 64, 75), 5, (1.2, 1.8), avoid=lambda x, z: abs(x - 52) < 3 or abs(z - 55) < 3)
    an = [An("merpati", 3.0, 18, 30, "peck"), An("merpati", 4.2, 19.5, 200, "peck"), An("merpati", 2.2, 20.4, 110, "peck"),
          An("merpati", 4.8, 17.4, 300, "peck", tint={"main": "#e8e8e8"}), An("kucing", 11.8, 46.5, 250, "sit"),
          An("anjing", -6.0, 26, 0, "walk", path=[{"f": 0, "pos": [-6.0, 26]}, {"f": 90, "pos": [-6.0, 14]}]),
          An("kucing", -12, -8, 60, "sit", tint={"main": "#3a3a3a", "accent": "#f2f2f2"}), An("merpati", 50, 50, 0, "peck"), An("merpati", 51, 51.5, 90, "peck")]
    return GRASS, [props(town), model(m), animals(an)]


# ================================================================== DESA (village)
def desa():
    """a village street of wooden houses along a dirt road (x = 0, running along z), rice fields to the east with
    dikes, a hut and a scarecrow, banana, coconut and bamboo clumps by the houses, a forest belt and mountains"""
    p, m = [], []
    p.append(W.item("box", (0, 0.04, 0), (9, 0.08, 520), "#b89a6a", "paver", noShadow=True, tile=4))   # dirt road
    R = random.Random(11)
    walls = ["#c8a070", "#d8b888", "#e6d2b0", "#c89a6a", "#dcc49a"]
    roofs = ["#a8482a", "#8a3a22", "#b85a32", "#6a4a32"]
    for k, z in enumerate(range(-150, 151, 26)):
        m.append(M("rumah_desa", -16, z, 90, 1.9, tint={"main": walls[k % 5], "roof": roofs[k % 4]}))
        if z < -20 or z > 60:
            m.append(M("rumah_desa", 16, z + 9, 270, 1.9, tint={"main": walls[(k + 2) % 5], "roof": roofs[(k + 1) % 4]}))
        m += [M("pisang", -26, z + 9, R.uniform(0, 360), 1.6), M("kelapa", -9.5, z + 12, R.uniform(0, 360), 1.6)]
        m += [M("pagar_bambu", -9.8, z + 3, 90, 1.3), M("pagar_bambu", -9.8, z - 3, 90, 1.3)]
    m += [M("bambu", -34, z, 0, 1.4) for z in range(-160, 170, 22)] + [M("bambu", -37, z + 9, 0, 1.2) for z in range(-160, 170, 22)]
    m += [M("lumbung", -27, 22, 90, 1.8), M("lumbung", -27, -56, 90, 1.8), M("gerobak", -6.5, -14, 0, 1.6, tint={"main": "#3aa860"}), M("motor", -7, 30, 170, 1.6)]
    # rice fields: water between dikes, rice in rows
    x0, x1, z0, z1 = 12, 150, -70, 50
    fx = [{"type": "water", "pos": [(x0 + x1) / 2, 0.05, (z0 + z1) / 2], "size": [x1 - x0, z1 - z0], "deep": "#5a7a3a", "light": "#7a9a4a", "line": "#b8d8a0", "lineAmount": 0.25, "foamAmount": 0}]
    for xd in range(x0, x1 + 1, 23):
        p.append(W.item("box", (xd, 0.25, (z0 + z1) / 2), (1.6, 0.5, z1 - z0), "#8a7a4a", "grass", noShadow=True))
    for zd in range(z0, z1 + 1, 20):
        p.append(W.item("box", ((x0 + x1) / 2, 0.25, zd), (x1 - x0, 0.5, 1.6), "#8a7a4a", "grass", noShadow=True))
    rice = []
    for xr in [x0 + 2 + i * 1.7 for i in range(int((x1 - x0 - 3) / 1.7))]:
        for zr in [z0 + 1.5 + j * 1.7 for j in range(int((z1 - z0 - 2) / 1.7))]:
            if (xr - x0) % 23 < 1.6 or (zr - z0) % 20 < 1.6 or (abs(xr - 58) < 6 and abs(zr + 8) < 6):
                continue
            rice.append(M("padi", xr + R.uniform(-0.2, 0.2), zr + R.uniform(-0.2, 0.2), R.uniform(0, 360), R.uniform(1.3, 1.7), 0.05))
    m += rice + [M("gubuk", 58, -8, 250, 1.9), M("orangsawah", 92, 12, 200, 1.6), M("orangsawah", 34, -40, 160, 1.6), M("pohon", 152, -10, 0, 1.6)]
    m += [M("kelapa", x, -76 + R.uniform(-2, 2), 0, R.uniform(1.4, 1.8)) for x in range(16, 150, 14)]
    m += scatter("rumput", 260, (-12, -160, 10, 160), 3, (1.4, 2.0), avoid=lambda x, z: abs(x) < 5)
    m += scatter("semak", 40, (-40, -160, -28, 160), 4, (1.3, 2.0))
    m += forest(140, 170, 300, 12, kinds=("pohon", "kelapa", "cemara"), s=(1.4, 2.0)) + horizon(5)
    an = [An("ayam", -6.5, 6, 30, "peck"), An("ayam", -5.2, 8.2, 200, "peck", tint={"main": "#b8642a", "accent": "#8a4a1a"}), An("ayam", -7.6, 9.6, 120, "peck", tint={"main": "#f2f2f2"}),
          An("ayam", -4.6, 4.4, 280, "peck", tint={"main": "#3a2a1e"}), An("bebek", 14, 30, 100, "walk", path=[{"f": 0, "pos": [14, 30]}, {"f": 90, "pos": [24, 30]}]),
          An("bebek", 12.4, 31.8, 100, "walk", path=[{"f": 0, "pos": [12.4, 31.8]}, {"f": 90, "pos": [22.4, 31.8]}]), An("bebek", 10.8, 29.6, 100, "walk", path=[{"f": 0, "pos": [10.8, 29.6]}, {"f": 90, "pos": [20.8, 29.6]}]),
          An("sapi", -24, -30, 80, "graze"), An("kambing", -22, -38, 200, "graze"), An("kambing", -25, -40, 40, "graze", tint={"main": "#3a3030"}),
          An("kucing", -9.0, 14.5, 120, "sit", tint={"main": "#e8a040"}), An("anjing", 4.4, 44, 210, "idle", tint={"main": "#d8c8a8"}), An("kerbau" if False else "sapi", 100, 46, 250, "graze", tint={"main": "#4a4a4a", "accent": "#6a6a6a"})]
    return GRASS, [props(p), model(m), animals(an)] + fx


# ================================================================== PANTAI (beach)
def pantai(fire=False):
    """a sand beach: the sea to the north (z < -6) out to the horizon with an island and boats, umbrellas and loungers,
    beached outrigger boats, rocks, a stall and a hut under coconut palms, the land behind rising into hills"""
    p, m = [], []
    fx = [{"type": "water", "pos": [0, 0.06, -806], "size": [2400, 1600], "deep": "#1f8fb0", "light": "#5cc8d8", "line": "#e8fcff", "lineAmount": 0.6, "foamAmount": 0.2}]
    p.append(W.item("box", (0, 0.03, -7.5), (900, 0.06, 3.0), "#c8b080", noShadow=True))   # wet sand at the waterline
    R = random.Random(7)
    for x in range(-150, 151, 13):
        m.append(M("kelapa", x + R.uniform(-3, 3), 26 + R.uniform(-4, 8), R.uniform(0, 360), R.uniform(1.4, 1.9)))
        m.append(M("kelapa", x + R.uniform(-3, 3), 46 + R.uniform(-6, 10), R.uniform(0, 360), R.uniform(1.4, 1.9)))
    cols = ["#e84a3a", "#2a8ad8", "#f0c030", "#3aa860", "#e86aa8"]
    for k, x in enumerate(range(-60, 61, 15)):
        m += [M("payung", x, 4, 0, 1.6, tint={"main": cols[k % 5]}), M("kursi_pantai", x - 1.8, 5, 180, 1.5, tint={"main": cols[(k + 2) % 5]}), M("kursi_pantai", x + 1.8, 5, 180, 1.5, tint={"main": cols[(k + 3) % 5]})]
    m += [M("perahu", -24, -2, 80, 1.6), M("perahu", -30, -1, 95, 1.6, tint={"main": "#e84a3a"}), M("perahu", 40, -30, 20, 1.6, tint={"main": "#3aa860"}), M("perahu", -70, -60, 70, 1.6),
          M("perahu", 90, -120, 100, 1.6, tint={"main": "#f0c030"})]
    m += [M("batu", 70, -8, R.uniform(0, 360), s) for s in (3.0,)] + [M("batu", 74, -5, 40, 2.0), M("batu", 66, -4, 120, 1.6), M("batu", -95, -9, 10, 3.2), M("batu", -90, -6, 200, 2.0)]
    m += [M("gubuk", 26, 18, 190, 1.9), M("gerobak", 20, 14, 180, 1.6, tint={"main": "#e8a23a"}), M("gubuk", -44, 20, 170, 1.9)]
    m += [M("bukit", 0, -300, 0, 2.6, tint={"main": "#4f9a40"}), M("kelapa", -10, -292, 0, 3.0), M("kelapa", 12, -296, 0, 3.0)]   # an island
    m += forest(90, 90, 200, 21, kinds=("kelapa", "pohon"), arc=(10, 170)) + ring("bukit", 12, 200, 280, 3, (2.0, 3.0), arc=(0, 180)) + ring("gunung", 8, 360, 420, 4, (2.2, 3.0), arc=(10, 170))
    m += scatter("rumput", 120, (-120, 16, 120, 70), 9, (1.4, 2.0)) + scatter("semak", 40, (-140, 30, 140, 80), 10, (1.4, 2.0))
    an = [An("anjing", -8, -4, 90, "walk", path=[{"f": 0, "pos": [-12, -4]}, {"f": 90, "pos": [2, -4.5]}]), An("kucing", 22.5, 12.5, 200, "sit"),
          An("ayam", 30, 14, 40, "peck"), An("ayam", 31.5, 15.5, 220, "peck", tint={"main": "#b8642a"}),
          An("merpati", 6, -5.5, 60, "peck", tint={"main": "#f4f4f4", "accent": "#c8c8c8"}), An("merpati", 7.4, -6.4, 250, "peck", tint={"main": "#f4f4f4", "accent": "#c8c8c8"})]
    out = [props(p), model(m), animals(an)] + fx
    if fire:   # a beach campfire
        out += [props([W.item("cyl", (4, 0.2, 10 + k * 0), (1.4, 0.4, 1.4), "#5a5a5a") for k in range(1)] + [W.item("cyl", (4, 0.45, 10), (0.18, 2.2, 0.18), "#5a3a22", rot=(0, a, 80)) for a in (0, 60, 120)]),
                {"type": "flame", "pos": [4, 0.4, 10], "size": 1.8, "light": 14}, {"type": "embers", "count": 120, "box": [6, 12, 6], "centre": [4, 6, 10], "size": 0.14}]
    return SAND, out


# ================================================================== GUNUNG (mountain valley)
def gunung(weather="cerah"):
    """a pine valley under a big mountain to the north: a trail, rocks, grass and flowers, a hut, the forest all round.
    weather: cerah, malam, hujan, salju, api (the forest burns)"""
    snow, burnt = weather == "salju", weather == "api"
    m, p, fx = [], [], []
    p.append(W.item("box", (0, 0.04, -40), (4.5, 0.08, 120), "#8a7a5a", "paver", noShadow=True, tile=3))   # the trail
    m.append(M("gunung_salju" if weather in ("salju", "cerah", "malam", "hujan") else "gunung", 0, -330, 0, 3.4, tint={"main": "#3a3430"} if burnt else None))
    m += [M("gunung", -220, -300, 30, 2.6, tint={"main": "#2e2a26"} if burnt else None), M("gunung_salju" if not burnt else "gunung", 230, -290, 200, 2.8)]
    leaf = {"leaf": "#e8eef4"} if snow else {"leaf": "#3a2e22"} if burnt else None
    avoid = lambda x, z: abs(x) < 7 and z > -100
    m += scatter("cemara", 150, (-140, -170, 140, 60), 31, (1.8, 3.2), avoid, tint=leaf)
    m += forest(140, 150, 300, 33, kinds=("cemara",), s=(2.0, 3.4), tint=leaf) + horizon(7, snow or weather != "api")
    m += scatter("batu", 30, (-60, -120, 60, 30), 34, (1.0, 2.6), avoid, tint={"main": "#e0e6ee"} if snow else None)
    if not snow and not burnt:
        m += scatter("rumput", 300, (-50, -80, 50, 30), 35, (1.4, 2.0), avoid) + scatter("bunga", 40, (-40, -60, 40, 25), 36, (1.2, 1.8), avoid)
        m += scatter("semak", 40, (-60, -100, 60, 30), 37, (1.3, 2.0), avoid)
    m += [M("gubuk", 14, -26, 200, 1.9, tint={"roof": "#f2f6fa"} if snow else None)]
    an = []
    if weather in ("cerah", "hujan"):
        an = [An("kuda", -14, -18, 60, "graze"), An("kambing", 12, -6, 220, "graze"), An("kambing", 15, -9, 120, "graze", tint={"main": "#f2f2f2"}), An("anjing", 3, 2, 200, "idle")]
    if weather == "malam":
        an = [An("anjing", 6.5, 4.5, 230, "sit"), An("kucing", -4.4, 6.2, 140, "sit")]
        fx += [props([W.item("cyl", (2, 0.2, 6), (1.4, 0.4, 1.4), "#5a5a5a")] + [W.item("cyl", (2, 0.45, 6), (0.18, 2.2, 0.18), "#5a3a22", rot=(0, a, 80)) for a in (0, 60, 120)]),
               {"type": "flame", "pos": [2, 0.4, 6], "size": 1.8, "light": 16}, {"type": "embers", "count": 140, "box": [6, 12, 6], "centre": [2, 6, 6], "size": 0.14}]
    if weather == "salju":
        an = [An("kelinci", -5, 4, 40, "hop", path=[{"f": 0, "pos": [-7, 6]}, {"f": 90, "pos": [-2, 0]}], tint={"main": "#f6f6f6"}), An("anjing", 6, 3, 210, "idle", tint={"main": "#e8e0d0"})]
        fx += [{"type": "snow", "box": [44, 24, 40], "centre": [0, 11, 4], "size": 0.4, "count": 3200}]
    if weather == "hujan":
        fx += [{"type": "rain", "count": 600, "box": [30, 18, 14], "centre": [0, 9, 6], "opacity": 0.28, "length": 3.2}]
    if burnt:
        R = random.Random(9)
        for k in range(22):
            x, z = R.uniform(-60, 60), R.uniform(-110, -10)
            if abs(x) < 8:
                continue
            fx.append({"type": "flame", "pos": [round(x, 1), R.uniform(2, 7), round(z, 1)], "size": R.uniform(5, 9), "light": 14 if k < 8 else 0})
        fx += [{"type": "embers", "count": 500, "box": [90, 40, 90], "centre": [0, 15, -50], "size": 0.3, "gain": 2.4},
               {"type": "steam", "pos": [-20, 8, -60], "count": 40, "spread": 30, "rise": 0.12, "size": 14, "color": "#2a2420", "opacity": 0.55},
               {"type": "steam", "pos": [25, 8, -70], "count": 40, "spread": 30, "rise": 0.12, "size": 14, "color": "#3a2e26", "opacity": 0.5}]
        an = [An("kelinci", -4, 2, 160, "hop", path=[{"f": 0, "pos": [-6, -8]}, {"f": 60, "pos": [-2, 6]}]), An("kuda", 10, -4, 150, "walk", path=[{"f": 0, "pos": [14, -14]}, {"f": 90, "pos": [8, 2]}])]
    out = [props(p), model(m)] + ([animals(an)] if an else []) + fx
    return SNOW if snow else BURNT if burnt else GRASS, out


# ================================================================== RUMAH (inside a house)
RX, RZ = -320.0, 0.0     # the house stands far west of everything; its rooms share one floor plan


def _wall(x0, x1, z, h, color, win=None, door=None, axis="x"):
    """a wall from x0 to x1 at z (axis x) or from z0 to z1 at x (axis z), with an optional window (c, w, y0, y1) and door (c, w)"""
    it, T = [], 0.35
    def box(a0, a1, y0, y1):
        if a1 - a0 < 0.01 or y1 - y0 < 0.01:
            return
        c, L = (a0 + a1) / 2, a1 - a0
        pos, size = ((c, (y0 + y1) / 2, z), (L, y1 - y0, T)) if axis == "x" else ((z, (y0 + y1) / 2, c), (T, y1 - y0, L))
        it.append(W.item("box", pos, size, color, "plaster", tile=6))
    holes = sorted([(win[0] - win[1] / 2, win[0] + win[1] / 2, win[2], win[3])] if win else [] + ([(door[0] - door[1] / 2, door[0] + door[1] / 2, 0, 5.8)] if door else []))
    if win and door:
        holes = sorted([(win[0] - win[1] / 2, win[0] + win[1] / 2, win[2], win[3]), (door[0] - door[1] / 2, door[0] + door[1] / 2, 0, 5.8)])
    a = x0
    for (h0, h1, y0, y1) in holes:
        box(a, h0, 0, h)
        box(h0, h1, 0, y0)
        box(h0, h1, y1, h)
        a = h1
    box(a, x1, 0, h)
    for (h0, h1, y0, y1) in holes:
        c, L = (h0 + h1) / 2, h1 - h0
        if y0 > 0:   # window: glass that glows with daylight, a frame and a sill
            g = ((c, (y0 + y1) / 2, z), (L, y1 - y0, 0.06)) if axis == "x" else ((z, (y0 + y1) / 2, c), (0.06, y1 - y0, L))
            it.append(W.item("box", *g, "#bfe2f6", glow=0.5))
            mul = ((c, (y0 + y1) / 2, z), (0.12, y1 - y0, 0.14)) if axis == "x" else ((z, (y0 + y1) / 2, c), (0.14, y1 - y0, 0.12))
            sill = ((c, y0 - 0.06, z), (L + 0.5, 0.14, 0.6)) if axis == "x" else ((z, y0 - 0.06, c), (0.6, 0.14, L + 0.5))
            it += [W.item("box", *mul, "#f6f3ec"), W.item("box", *sill, "#f6f3ec")]
        else:        # door: a wooden leaf, ajar
            d = ((c, 2.9, z), (L, 5.8, 0.2)) if axis == "x" else ((z, 2.9, c), (0.2, 5.8, L))
            it.append(W.item("box", *d, "#8a5a34", "wood"))
    return it


def rumah(room="tamu", night=False):
    """one room of a house, 20 wide (x) and 16 deep (z), walls 7.5 high, no ceiling, open to the camera on +z.
    tamu: living room; kamar: bedroom; dapur: kitchen with the dining table"""
    cx, cz, w, d, h = RX, RZ, 20.0, 16.0, 10.5
    back, left, right = cz - d / 2, cx - w / 2, cx + w / 2
    wall = {"tamu": "#efe2c8", "kamar": "#cfe0ec", "dapur": "#f2e8d2"}[room]
    p = [W.item("box", (cx, 0.05, cz), (w + 1, 0.1, d + 2), "#b0804e", "wood", tile=4, noShadow=True)]
    p += _wall(left, right, back, h, wall, win=(cx - 3.5 if room != "dapur" else cx + 5.5, 4.4, 2.4, 5.8))
    p += _wall(back, cz + d / 2 + 1, left, h, wall, door=(cz - 1.0, 3.2) if room != "kamar" else None, win=(cz + 1.5, 4.0, 2.4, 5.6) if room == "kamar" else None, axis="z")
    p += _wall(back, cz + d / 2 + 1, right, h, wall, door=(cz + 1.0, 3.2) if room == "dapur" else None, axis="z")
    p += [W.item("box", (cx, 0.35, back + 0.25), (w, 0.7, 0.1), "#8a6a4a", "wood"), W.item("box", (left + 0.25, 0.35, cz), (0.1, 0.7, d), "#8a6a4a", "wood"),
          W.item("box", (right - 0.25, 0.35, cz), (0.1, 0.7, d), "#8a6a4a", "wood")]
    m, an = [], []
    y = 0.1
    # outside the window: a garden, so it never shows empty sky
    m += [M("pohon", cx - 6, back - 9, 0, 1.6), M("pohon", cx + 4, back - 12, 40, 1.8), M("pisang", cx - 14, back - 6, 0, 1.6), M("semak", cx - 2, back - 4, 0, 1.8),
          M("pohon", left - 10, cz + 4, 0, 1.7), M("kelapa", left - 8, cz - 6, 0, 1.6), M("semak", left - 4, cz + 2, 0, 1.6), M("pohon", right + 10, cz, 0, 1.8),
          M("rumah_desa", cx + 2, back - 40, 0, 1.9), M("rumah_desa", left - 36, cz, 90, 1.9)] + forest(60, 70, 160, 51, RX, RZ, kinds=("pohon", "kelapa")) + horizon(9, cx=RX, cz=RZ, r=300)
    if room == "tamu":
        m += [M("sofa", cx - 3.5, back + 2.0, 0, 1.3), M("karpet", cx - 3.5, cz - 1.5, 0, 1.3, y), M("meja_tamu", cx - 3.5, cz - 1.8, 0, 1.3, y),
              M("rak_tv", cx - 3.5, cz + 6.6, 180, 1.3, y), M("tanaman", cx + 3.5, back + 1.2, 0, 1.6, y), M("lampu_berdiri", cx - 8.4, back + 1.4, 0, 1.3, y),
              M("rak_buku", right - 1.0, cz - 3, 270, 1.3, y), M("kipas", right - 1.8, cz + 3.5, 230, 1.3, y), M("tanaman", left + 1.2, cz + 5.8, 0, 1.4, y),
              M("bingkai", cx + 3.6, back + 0.24, 0, 1.4, 5.0), M("jam_dinding", cx + 6.6, back + 0.24, 0, 1.0, 5.4), M("gorden", cx - 3.5, back + 0.3, 0, 1.1, 1.2),
              M("bingkai", left + 0.24, cz + 2.5, 90, 1.3, 4.8, tint={"main": "#d86a4a", "accent": "#f0c040"})]
        an = [An("kucing", cx - 3.0, cz - 1.2, 200, "sit", tint={"main": "#e8a040"})]
    if room == "kamar":
        m += [M("kasur", cx - 4.5, back + 4.6, 0, 1.25, y), M("lemari", right - 1.4, back + 2.5, 270, 1.3, y), M("meja_belajar", cx + 3.5, back + 1.4, 0, 1.25, y),
              M("kursi", cx + 3.5, back + 3.4, 180, 1.2, y), M("rak_buku", right - 1.0, cz + 2.8, 270, 1.3, y), M("karpet", cx - 1, cz + 2.5, 90, 1.1, y, tint={"main": "#5a8ad8", "accent": "#f2f2f2"}),
              M("bingkai", cx - 4.5, back + 0.24, 0, 1.2, 5.8, tint={"main": "#e8a040"}), M("jam_dinding", cx + 3.5, back + 0.24, 0, 0.9, 6.0), M("gorden", left + 0.3, cz + 1.5, 90, 1.0, 1.2),
              M("tanaman", left + 1.2, back + 1.2, 0, 1.3, y)]
        an = [An("kucing", [cx - 3.4, 1.9, back + 6.0][0], back + 6.0, 150, "sit", tint={"main": "#3a3a3a", "accent": "#f2f2f2"})]
        an[0]["pos"] = [cx - 3.4, 1.85, back + 6.6]
    if room == "dapur":
        m += [M("dapur_set", cx - 2.0, back + 1.5, 0, 1.3, y), M("kulkas", cx - 8.0, back + 1.4, 0, 1.3, y), M("rice_cooker", cx + 0.8, back + 1.3, 0, 1.2, 3.3),
              M("galon", right - 1.2, back + 1.2, 0, 1.3, y), M("meja_makan", cx + 1.0, cz + 2.5, 0, 1.3, y), M("tanaman", left + 1.2, cz + 6, 0, 1.4, y)]
        m += [M("kursi", cx + 1.0 + dx, cz + 2.5 + dz, yw, 1.2, y) for dx, dz, yw in ((-1.6, -2.6, 0), (1.6, -2.6, 0), (-1.6, 2.6, 180), (1.6, 2.6, 180))]
        m += [M("jam_dinding", cx + 1.5, back + 0.24, 0, 0.9, 6.0), M("bingkai", left + 0.24, cz + 2, 90, 1.2, 4.8, tint={"main": "#3aa860"})]
        an = [An("kucing", cx - 6.0, back + 4.0, 60, "idle", tint={"main": "#f2f2f2", "accent": "#e8a040"})]
    m += [M("lampu_gantung", cx + (1.0 if room == "dapur" else -3.5), cz + (2.5 if room == "dapur" else -1.5 if room == "tamu" else 1), 0, 1.2, 6.0)]
    out = [props(p), model(m), animals(an)]
    if night:   # warm lamps inside
        lx, lz = cx + (1.0 if room == "dapur" else -3.5), cz + (2.5 if room == "dapur" else -1.5 if room == "tamu" else 1)
        out.append(props([W.item("sphere", (lx, 6.1, lz), (0.25, 0.25, 0.25), "#ffe8a8", glow=4.0)]))
    return GRASS, out
