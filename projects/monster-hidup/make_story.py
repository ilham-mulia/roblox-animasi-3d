"""Monster v3 preview: every monster rebuilt, with skins, bending bodies, and bursts out of the ground or the water.
3.5 s per shot, moving cameras, camera shake on the emergences. No narration.
usage: .venv/Scripts/python projects/monster-hidup/make_story.py"""
import importlib.util, json, os, shutil, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from stage import at, run_at, stand_at, clean
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "projects", "dunia-hidup")); import worlds as Wd
def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
DH = _load("dh_story", os.path.join(ROOT, "projects", "dunia-hidup", "make_story.py"))
MR = _load("mr_story", os.path.join(ROOT, "projects", "monster-raksasa", "make_story.py"))
shutil.copy(os.path.join(ROOT, "projects", "dunia-hidup", "cast.json"), os.path.join(HERE, "cast.json"))
A, LOOK, mon, town_on_back = DH.A, DH.LOOK, MR.mon, MR.town_on_back
SEC = 3.5; FPS = 30; N = int(SEC * FPS)


def move(p0, t0, p1, t1, fov=50, shake=None):
    c = {"fov": fov, "keys": [{"u": 0, "pos": p0, "target": t0}, {"u": 1, "pos": p1, "target": t1, "ease": "easeInOutSine"}]}
    if shake: c["shake"] = [{"f0": a, "f1": b, "ampDeg": [amp, amp * 0.7], "mode": "random", "decay": 0.975} for (a, b, amp) in shake]
    return c


def run(ch, p0, p1, face="scream", yaw=None):
    """someone fleeing: runs from p0 to p1 over the shot"""
    a = A(ch, p0[0], p0[1], 0, face, "runLeaning", [{"u": 0, "pos": list(p0)}, {"u": 1, "pos": list(p1)}])
    if yaw is None: a.pop("yaw")
    else: a["yaw"] = yaw
    return a


def burst(kind, x, y, z, R, f0, **kw):
    d = {"type": "burst", "kind": kind, "pos": [x, y, z], "radius": R, "f0": f0}; d.update(kw); return d


SHOTS = []
def S(label, world, look, camera, actors=(), extra=(), ext=90, fog=None, empty=False):
    ground, vfx = world; lk, ov = LOOK[look]
    if fog is not None: ov = dict(ov, fog=dict(ov["fog"], density=fog))
    clean(camera)
    t = camera["keys"][0]["target"]
    SHOTS.append((label, {"set": "nightField", "setParams": ground, "look": lk, "lookOverrides": ov, "actors": list(actors), "crowds": [],
                          "vfx": vfx + list(extra), "shadow": {"focus": [t[0], 0, t[2]], "extent": ext}, "camera": camera, "motionBlur": "off", **({"empty": True} if empty else {})}))


D, P, G, GN = Wd.desa(), Wd.pantai(), Wd.gunung("cerah"), Wd.gunung("malam")
run = lambda ch, c, s0, s1, face="scream": run_at(A, ch, c, s0, s1, face)
stand = lambda ch, c, s, yaw=None, face="hollowShock", clip="idle": stand_at(A, ch, c, s, yaw, face, clip)
# 1. the ground splits in the village field and the giant worm bursts up; villagers flee across the bottom of the frame
c = move([4, 2.2, 62], [70, 45, -150], [2, 2.2, 56], [72, 56, -160], 60, [(8, 80, 0.9)])
S("Cacing raksasa menembus tanah", D, "day", c, [run("paktani", c, (0.25, 26), (0.2, 15)), run("anaksd", c, (0.82, 30), (0.84, 20))],
  [burst("ground", 80, 0.05, -170, 22, 6, count=90, size=4, dust=1.6), mon("cacing_raksasa", 80, -170, 341, "roar", 5.0, rise={"f0": 8, "f1": 85, "depth": 30})], ext=260, fog=0.0008)
# 2. its maw, close, at dusk: a monster close-up, nobody else in it
S("Mulut cacing", D, "dusk", move([12, 5, 36], [28, 50, -52], [14, 9, 26], [28, 56, -55], 48), [],
  [mon("cacing_raksasa", 30, -66, 347, "roar", 2.2)], ext=120, empty=True)
# 3. the giant spider walks out of the mountain forest; two hikers flee past us
c = move([0.5, 3.4, 18], [0, 6, -14], [0.5, 3.0, 15], [0, 6.5, -10], 52)
S("Laba-laba raksasa", G, "day", c, [run("raka", c, (0.24, 20), (0.15, 15)), run("anaksd", c, (0.76, 22), (0.85, 17))],
  [mon("labalaba_raksasa", 0, -18, 0, "walk", 1.7, path=[{"f": 0, "pos": [0, -28]}, {"f": N, "pos": [0, -14]}])], ext=60)
# 4. the grey fish bursts out of the sea; two people on the beach run
rocks = {"type": "model", "items": [{"src": "batu", "pos": [64, 0, -6], "yaw": 30, "scale": 2.4}]}
c = move([83, 3, 16], [71, 12, -100], [83, 3.2, 12], [69, 18, -104], 50, [(10, 60, 0.6)])
S("Ikan raksasa dari laut", P, "day", c, [run("nelayan", c, (0.84, 24), (0.86, 18)), run("anaksd", c, (0.2, 22), (0.16, 17))],
  [rocks, burst("water", 71, 0.1, -105, 22, 8, count=160, size=1.6, dust=2.2), mon("ikan_raksasa", 71, -105, 55, "roar", 2.6, y=-11, rise={"f0": 6, "f1": 50, "depth": 12})], ext=140)
# 5. the blue shark-beast snaps beside the jetty; the fisherman on it runs back toward us
jetty = {"type": "props", "items": [Wd.W.item("box", (6, 1.2, -14 - k * 4), (5, 0.3, 3.8), "#a8784a", "wood") for k in range(7)] +
         [Wd.W.item("cyl", (6 + sx, 0.4, -14 - k * 8), (0.3, 3.0, 0.3), "#6a4a2a", "wood") for k in range(4) for sx in (-2.3, 2.3)]}
S("Hiu biru di dermaga", P, "day", move([7.5, 6.5, 2], [2, 12, -60], [7.5, 5.5, -4], [2, 13, -62], 52, [(4, 40, 0.5)]),
  [A("nelayan", 6, -36, 0, "scream", "runLeaning", [{"u": 0, "pos": [6, -42]}, {"u": 1, "pos": [6, -32]}])],
  [jetty, burst("water", 2, 0.1, -72, 16, 0, count=140, size=1.3, dust=1.8), mon("hiu_biru", 2, -72, 10, "roar", 2.0, y=-6, bob=1.2)], ext=120)
# 6. a megalodon cruises past the beach; two people watch it from the shore
c = move([6, 6.5, 6], [-6, 0.5, -34], [5.6, 6.3, 4.6], [-8.5, 0.5, -34.5], 46)
S("Megalodon lewat", P, "day", c, [stand("nelayan", c, (0.8, 22), 200, "hollowShock", "pointUp"), stand("anaksd", c, (0.22, 24), 170, "worried")],
  [mon("megalodon", -4, -50, 270, "swim", 3.0, y=-8, path=[{"f": 0, "pos": [2, -50]}, {"f": N, "pos": [-28, -54]}])], ext=60)
# 7. the lantern fish rises in the dark; a fisherman on the shore throws up his arms
c = move([-16, 3.0, 4], [-20, 4, -22], [-16.5, 2.8, 1], [-20, 4.5, -22], 46)
S("Ikan lentera malam", P, "night", c, [stand("nelayan", c, (0.82, 18), 200, "scream", "pointUp")],
  [burst("water", -20, 0.1, -22, 6, 4, count=50, size=0.6, dust=0.8), mon("ikan_lentera", -20, -22, 10, "roar", 1.0, y=-1.5, rise={"f0": 4, "f1": 45, "depth": 6})], ext=40)
# 8. a turtle the size of an island carries a whole town; people on the beach look up at it
KT = 7.0
TURTLE = mon("kura_pulau", 255, -520, -15, "swim", KT, y=-5 * KT, carry=town_on_back(17.6 * KT, 20.4 * KT, 23 * KT, 3))
c = move([92.5, 3, 14], [235, 80, -520], [92.5, 3.5, 11], [235, 84, -520], 54)
S("Kura-kura pembawa kota", P, "day", c, [stand("nelayan", c, (0.2, 15), 160, "hollowShock"), stand("anaksd", c, (0.56, 34), 175, "bigHappy", "pointUp"), stand("butani", c, (0.78, 22), 165, "worried")],
  [TURTLE], ext=500, fog=0.0006)
# 9. the stone giant breaks out of the ground, glowing cracks spreading round it; villagers flee
RG = 6.0
c = move([-4, 2.2, 64], [200, 50, -90], [-4, 2.2, 59], [205, 64, -95], 60, [(6, 90, 1.0)])
S("Raksasa batu bangkit", D, "dusk", c, [run("butani", c, (0.22, 24), (0.15, 18)), run("paktani", c, (0.82, 32), (0.85, 24))],
  [burst("ground", 210, 0.05, -95, 40, 4, count=110, size=6, dust=0.9, glow="#ff7a20"), mon("raksasa", 210, -95, 250, "roar", RG, rise={"f0": 6, "f1": 95, "depth": 26})], ext=320, fog=0.0005)
# 10. an ancient fish as long as a city carries one across the sea at dusk; two people on the shore
PF = 6.0
c = move([-89, 3, 14], [-165, 50, -420], [-89.5, 3.1, 11], [-175, 52, -424], 54)
S("Ikan purba bawa kota", P, "dusk", c, [stand("nelayan", c, (0.78, 22), 200, "hollowShock", "pointUp"), stand("anaksd", c, (0.42, 32), 190, "worried")],
  [mon("purba_pulau", -185, -440, 75, "swim", PF, y=-5 * PF, carry=town_on_back(14.3 * PF, 6.3 * PF, 13.9 * PF, 9, step=20))], ext=420, fog=0.0007)
# 11. at night in the village lane, a pocong hops and a kuntilanak floats; a villager flees past us
c = move([3, 3.0, 38], [0.5, 3.5, 12], [2.5, 3.2, 33], [0.5, 3.8, 12], 40)
S("Pocong dan kunti", D, "night", c, [run("pakrt", c, (0.84, 44), (0.86, 40))],
  [mon("pocong", -0.8, 16, 15, "hop"), mon("kunti", 1.5, 6, -10, "float", 1.0, y=0.6)], ext=30)
# 12. the genderuwo roars at the edge of the night forest, the tall one beside it; a night guard flees
c = move([-12, 3.2, 28], [-2, 6, -6], [-11, 3.2, 23], [-2, 6.5, -6], 48)
S("Genderuwo dan jangkung", GN, "night", c, [run("satpam", c, (0.18, 24), (0.15, 18))],
  [mon("genderuwo", -5, -4, 20, "roar", 1.0), mon("jangkung", 1, -14, 0, "idle", 1.0), mon("mata", 13, -16, -30, "float", 0.9, y=6)], ext=40)

story = {"width": 1080, "height": 1920, "audio": "audio/monster-hidup.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": [{"id": f"{i + 1:02d}", "cue": i, **s} for i, (_, s) in enumerate(SHOTS)]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
json.dump({"speech_end": len(SHOTS) * SEC, "words": [{"w": ".", "t": i * SEC, "end": i * SEC + 0.5} for i in range(len(SHOTS))]}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([l for l, _ in SHOTS], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
with wave.open(os.path.join(ROOT, "public", "audio", "monster-hidup.wav"), "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(b"\0\0" * int(48000 * (len(SHOTS) * SEC + 1)))
print(len(SHOTS), "shots")
