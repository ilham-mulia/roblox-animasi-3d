"""Monster preview: every monster placed in a full world (projects/dunia-hidup/worlds.py), the giant ones carrying villages.
usage: .venv/Scripts/python projects/monster-dunia/make_story.py   (one shot per second, no narration)"""
import json, math, os, random, shutil, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "projects", "dunia-hidup"))
import worlds as Wd
import importlib.util
_sp = importlib.util.spec_from_file_location("dh_story", os.path.join(ROOT, "projects", "dunia-hidup", "make_story.py"))
DH = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(DH)   # looks, actor and camera helpers (it also rewrites the dunia-hidup preview files, harmless)

shutil.copy(os.path.join(ROOT, "projects", "dunia-hidup", "cast.json"), os.path.join(HERE, "cast.json"))
A, cam, LOOK = DH.A, DH.cam, DH.LOOK


def mon(src, x, z, yaw=0, act="idle", s=1.0, y=0.0, **kw):
    d = {"src": src, "pos": [x, y, z], "yaw": yaw, "act": act, "scale": s}
    d.update(kw)
    return {"type": "animal", "items": [d]}


def village(top, rx, rz, seed=1, house=1.9, n=4, trees=8):
    """models on a monster's flat back: houses round the middle, palms and trees at the edge (studs, relative to its feet)"""
    R, out = random.Random(seed), []
    walls = ["#c8a070", "#e6d2b0", "#dcc49a", "#f0e0c8"]
    for k in range(n):
        a = k * 2 * math.pi / n + 0.4
        out.append({"src": "rumah_desa", "pos": [round(math.cos(a) * rx * 0.42, 2), top, round(math.sin(a) * rz * 0.42, 2)], "yaw": round(-math.degrees(a) + 90, 1), "scale": house,
                    "tint": {"main": walls[k % 4]}})
    for k in range(trees):
        a = k * 2 * math.pi / trees + R.random() * 0.5
        out.append({"src": R.choice(["kelapa", "pohon", "pisang"]), "pos": [round(math.cos(a) * rx * 0.82, 2), top, round(math.sin(a) * rz * 0.82, 2)], "yaw": R.uniform(0, 360), "scale": R.uniform(1.3, 1.8)})
    out.append({"src": "lumbung", "pos": [0, top, 0], "yaw": 0, "scale": 1.6})
    return out


SHOTS = []


def S(label, world, look, camera, actors=(), extra=()):
    ground, vfx = world
    lk, ov = LOOK[look]
    t = camera["keys"][0]["target"]
    SHOTS.append((label, {"set": "nightField", "setParams": ground, "look": lk, "lookOverrides": ov, "actors": list(actors), "crowds": [],
                          "vfx": vfx + list(extra), "shadow": {"focus": [t[0], 0, t[2]], "extent": 90}, "camera": camera, "motionBlur": "off"}))


D, P, G = Wd.desa(), Wd.pantai(), Wd.gunung("cerah")
# 1. the giant worm bursts out of the rice field
S("Cacing raksasa muncul di sawah", D, "day", cam([-4, 7, 64], [34, 25, -14], 54),
  [A("paktani", 8, 30, 60, "scream"), A("anaksd", 3.5, 38, 80, "hollowShock")],
  [mon("cacing", 40, -14, 240, "idle", 2.4, rise={"f0": -40, "f1": 12, "depth": 14})])
# 2. a turtle the size of an island, a village on its shell
T = 2.2
S("Kura-kura pulau berisi desa", P, "day", cam([0, 9, 30], [0, 24, -170], 50), [A("nelayan", -4, 8, 160, "hollowShock"), A("anaksd", 3, 10, 200, "bigHappy")],
  [mon("kura_pulau", 0, -170, 90, "swim", T, y=-7, carry=village(17.2 * T, 44, 50, 1))])
# 3. a whale island with a village, a whale beside it
W_ = 1.4
S("Paus pulau & paus", P, "dusk", cam([4, 7, 24], [20, 14, -150], 50), [A("nelayan", -2, 8, 170, "worried")],
  [mon("paus_pulau", 30, -150, 100, "swim", W_, y=-7, carry=village(14.3 * W_, 9, 26, 3, house=1.3, n=3, trees=7)), mon("paus", -40, -80, 70, "swim", 1.0, y=-3)])
# 4. an ancient armoured fish carrying huts, sharks in the water
S("Ikan purba pulau & megalodon", P, "day", cam([-6, 8, 26], [-30, 12, -150], 50), [A("nelayan", -10, 6, 200, "scream")],
  [mon("purba_pulau", -40, -190, 70, "swim", 1.4, y=-7, carry=village(14.3 * 1.4, 9, 26, 5, house=1.3, n=3, trees=6)),
   mon("megalodon", 10, -40, 250, "roar", 1.6, y=-2.2), mon("ikan_purba", -30, -70, 100, "swim", 1.6, y=-1.5)])
# 5. a stone giant walks across the fields with a village on its back
S("Raksasa batu bawa kampung", D, "day", cam([4, 6, 46], [80, 34, -40], 54), [A("butani", 10, 22, 60, "hollowShock"), A("paktani", 6, 28, 70, "worried")],
  [mon("raksasa", 95, -40, 270, "walk", 2.0, path=[{"f": 0, "pos": [110, -40]}, {"f": 300, "pos": [70, -40]}], carry=village(26.1 * 2, 18, 15, 7, house=1.1, n=2, trees=6))])
# 6. a giant spider in the pine forest at night
GN = Wd.gunung("malam")
S("Laba-laba raksasa di hutan", GN, "night", cam([2, 6, 34], [4, 6, -10], 50), [A("raka", -7, 14, 150, "scream"), A("sena", 9.5, 15, 210, "hollowShock")],
  [mon("labalaba", 6, -12, 200, "walk", 2.0, path=[{"f": 0, "pos": [10, -24]}, {"f": 120, "pos": [6, -8]}])])
# 7. ghosts in the village at night
DN = Wd.desa()
S("Hantu di kampung malam", DN, "night", cam([3, 5.5, 44], [-4, 4, 6], 50), [A("pakrt", 6.5, 30, 230, "scream")],
  [mon("pocong", 1.5, 18, 0, "hop", 1.0, path=[{"f": 0, "pos": [1.5, 6]}, {"f": 120, "pos": [1.5, 24]}]), mon("kunti", -9, 10, 20, "float", 1.0),
   mon("genderuwo", -22, -6, 30, "roar", 1.0)])
# 8. strange things in the city at night
K = Wd.kota()
S("Makhluk aneh di kota malam", K, "night", cam([4.5, 6, 30], [-1, 8, -20], 52), [A("satpam", 9.0, 14, 220, "scream")],
  [mon("jangkung", -3, -18, 10, "idle", 1.0), mon("mata", 6, -6, 200, "float", 1.0, y=3)])
# 9. the living crate in the bedroom
X, Z = Wd.RX, Wd.RZ
S("Peti hidup di kamar", Wd.rumah("kamar", night=True), "roomn", cam([X + 5, 7.0, Z + 13], [X - 2, 2.6, Z - 3], 54), [A("anaksd", X + 5.8, Z + 3.4, 230, "scream")],
  [mon("peti", X - 0.5, Z + 3.5, 30, "roar", 1.0)])
# 10. the lantern fish rises from the night sea
S("Ikan lentera di laut malam", Wd.pantai(), "night", cam([6, 5, 18], [0, 6, -30], 50), [A("nelayan", 0, 12.5, 160, "hollowShock")],
  [mon("ikan_lentera", 0, -26, 0, "roar", 2.2, y=-2.5)])
# 11. every monster in a row, next to a farmer for size
fx = [mon(src, x, z, 0, act, 1.0) for src, x, z, act in (("pocong", -13, 0, "hop"), ("kunti", -7, 0, "float"), ("peti", 0, 0, "idle"), ("mata", 7, 0, "float"),
                                                         ("jangkung", 13, 0, "idle"), ("genderuwo", -12, -16, "idle"), ("labalaba", 1, -18, "idle"), ("cacing", 14, -18, "idle"))]
S("Barisan monster (ukuran)", G, "day", cam([0, 12, 58], [0, 6, -8], 50), [A("paktani", -19, 2, 30, "worried")], fx)

story = {"audio": "audio/monster-dunia.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, s) in enumerate(SHOTS):
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, **s})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
json.dump({"speech_end": float(len(SHOTS)), "words": [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(SHOTS))]}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([l for l, _ in SHOTS], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
with wave.open(os.path.join(ROOT, "public", "audio", "monster-dunia.wav"), "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(b"\0\0" * 48000 * (len(SHOTS) + 1))
print(len(SHOTS), "shots")
