"""Giant monsters v2: island-sized carriers with whole towns on their backs, and close-ups of the scary ones.
usage: .venv/Scripts/python projects/monster-raksasa/make_story.py   (one shot per second, no narration)"""
import importlib.util, json, math, os, random, shutil, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "projects", "dunia-hidup"))
import worlds as Wd
_sp = importlib.util.spec_from_file_location("dh_story", os.path.join(ROOT, "projects", "dunia-hidup", "make_story.py"))
DH = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(DH)
shutil.copy(os.path.join(ROOT, "projects", "dunia-hidup", "cast.json"), os.path.join(HERE, "cast.json"))
A, cam, LOOK = DH.A, DH.cam, DH.LOOK


def mon(src, x, z, yaw=0, act="idle", s=1.0, y=0.0, **kw):
    d = {"src": src, "pos": [x, y, z], "yaw": yaw, "act": act, "scale": s}
    d.update(kw)
    return {"type": "animal", "items": [d]}


def town_on_back(top, rx, rz, seed=1, step=24, towers=0.22):
    """a whole town on a flat back: a grid of houses, towers and trees inside an ellipse (studs, relative to the feet)"""
    R, out = random.Random(seed), []
    walls = ["#e8d8b8", "#f0e0c8", "#dce6ec", "#f2dcc8", "#c8a070"]
    roofs = ["#c8582a", "#b84a2a", "#d86a3a", "#8a3a22"]
    n = int(max(rx, rz) / step) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, z = i * step + R.uniform(-3, 3), j * step + R.uniform(-3, 3)
            if (x / (rx * 0.86)) ** 2 + (z / (rz * 0.86)) ** 2 > 1:
                continue
            r = R.random(); edge = (x / rx) ** 2 + (z / rz) ** 2 > 0.5
            if r < towers and not edge:
                out.append({"src": R.choice(["gedung_a", "gedung_b", "gedung_c"]), "pos": [round(x, 1), top, round(z, 1)], "yaw": R.choice([0, 90]), "scale": R.uniform(0.8, 1.3)})
            elif r < 0.7:
                out.append({"src": "rumah_desa", "pos": [round(x, 1), top, round(z, 1)], "yaw": R.choice([0, 90, 180, 270]), "scale": 1.9,
                            "tint": {"main": R.choice(walls), "roof": R.choice(roofs)}})
            else:
                out.append({"src": R.choice(["pohon", "kelapa", "pohon"]), "pos": [round(x, 1), top, round(z, 1)], "yaw": R.uniform(0, 360), "scale": R.uniform(1.4, 2.0)})
    return out


SHOTS = []


def S(label, world, look, camera, actors=(), extra=(), ext=90, fog=None):
    ground, vfx = world
    lk, ov = LOOK[look]
    if fog is not None:
        ov = dict(ov, fog=dict(ov["fog"], density=fog))
    t = camera["keys"][0]["target"]
    SHOTS.append((label, {"set": "nightField", "setParams": ground, "look": lk, "lookOverrides": ov, "actors": list(actors), "crowds": [],
                          "vfx": vfx + list(extra), "shadow": {"focus": [t[0], 0, t[2]], "extent": ext}, "camera": camera, "motionBlur": "off"}))


D, P, G = Wd.desa(), Wd.pantai(), Wd.gunung("cerah")
# 1. a worm taller than a skyscraper rears over the village
S("Cacing raksasa di kampung", D, "day", cam([2, 5, 60], [60, 95, -120], 56),
  [A("paktani", 3.5, 44, 50, "scream"), A("anaksd", 0.5, 48, 40, "hollowShock")],
  [mon("cacing_raksasa", 80, -170, 341, "idle", 5.0)], ext=260, fog=0.0008)
# 2. its face, close
S("Wajah cacing raksasa", D, "dusk", cam([10, 4, 34], [26, 52, -50], 52), [A("pakrt", 8.5, 24, 40, "scream")],
  [mon("cacing_raksasa", 30, -66, 347, "roar", 2.2)], ext=120)
# 3. the spider, low and close, straight at us
S("Laba-laba raksasa", G, "day", cam([0.5, 2.6, 14], [0, 6.5, -14], 52), [],
  [mon("labalaba_raksasa", 0, -18, 0, "walk", 1.7, path=[{"f": 0, "pos": [0, -26]}, {"f": 120, "pos": [0, -16]}])], ext=60)
# 4. the giant fish gapes at a man fishing on the rocks
fisher = {"type": "model", "items": [{"src": "batu", "pos": [6, 0, -4], "yaw": 30, "scale": 3.6}, {"src": "batu", "pos": [9, 0, -1], "yaw": 100, "scale": 2.6}]}
S("Ikan raksasa mangap", P, "day", cam([16, 7, 24], [-6, 12, -70], 50), [A("nelayan", 6, -2.5, 200, "scream")],
  [fisher, mon("ikan_raksasa", -10, -80, 55, "swim", 2.6, y=-11)], ext=140)
# 5. the blue shark-beast bursts up beside a jetty
jetty = {"type": "props", "items": [Wd.W.item("box", (6, 1.2, -14 - k * 4), (5, 0.3, 3.8), "#a8784a", "wood") for k in range(7)] +
         [Wd.W.item("cyl", (6 + sx, 0.4, -14 - k * 8), (0.3, 3.0, 0.3), "#6a4a2a", "wood") for k in range(4) for sx in (-2.3, 2.3)]}
S("Hiu biru di dermaga", P, "day", cam([7.5, 6.5, 0], [2, 13, -60], 52), [A("nelayan", 6, -36, 160, "scream")],
  [jetty, mon("hiu_biru", 2, -72, 10, "roar", 2.0, y=-6, bob=1.2)], ext=120)
# 6. a turtle the size of an island carries a whole town
KT = 7.0
TURTLE = mon("kura_pulau", 170, -520, -15, "swim", KT, y=-5 * KT, carry=town_on_back(17.6 * KT, 20.4 * KT, 23 * KT, 3))
S("Kura-kura pembawa kota", P, "day", cam([7.5, 15, 16], [150, 80, -520], 54), [A("nelayan", 9, 7.5, 165, "hollowShock"), A("anaksd", 13, 8.5, 175, "bigHappy")],
  [TURTLE], ext=500, fog=0.0006)
# 7. the town on its back, from above the sea
S("Kota di punggungnya", P, "day", cam([-50, 230, -260], [170, 110, -520], 50), [], [TURTLE], ext=500, fog=0.0005)
# 8. a stone giant walks through the forest carrying a town
RG = 6.0
S("Raksasa batu bawa kota", D, "day", cam([-4, 6, 60], [200, 85, -80], 56), [A("butani", 2, 40, 70, "hollowShock"), A("paktani", -1.5, 44, 80, "worried")],
  [mon("raksasa", 230, -90, 250, "walk", RG, path=[{"f": 0, "pos": [250, -80]}, {"f": 600, "pos": [200, -100]}], carry=town_on_back(26.1 * RG, 9.5 * RG, 8 * RG, 5, step=22, towers=0.3))], ext=320)
# 9. an ancient fish as long as a city carries one across the sea at dusk
PF = 6.0
S("Ikan purba bawa kota", P, "dusk", cam([10, 8, 30], [-80, 50, -420], 54), [A("nelayan", 2, 10, 200, "hollowShock")],
  [mon("purba_pulau", -100, -440, 75, "swim", PF, y=-7 * PF, carry=town_on_back(14.3 * PF, 6.3 * PF, 13.9 * PF, 9, step=20))], ext=420, fog=0.0007)

story = {"audio": "audio/monster-raksasa.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, s) in enumerate(SHOTS):
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, **s})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
json.dump({"speech_end": float(len(SHOTS)), "words": [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(SHOTS))]}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([l for l, _ in SHOTS], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
with wave.open(os.path.join(ROOT, "public", "audio", "monster-raksasa.wav"), "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(b"\0\0" * 48000 * (len(SHOTS) + 1))
print(len(SHOTS), "shots; turtle town", len(TURTLE["items"][0]["carry"]), "items")
