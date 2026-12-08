"""Builds story.json + words.json for a world preview: one shot per set / look, one second each.
usage: .venv/Scripts/python projects/dunia/make_story.py"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# merge the 20 example characters into this project's cast
cast = {}
for g in ("g1", "g2", "g3", "g4"):
    cast.update(json.load(open(os.path.join(ROOT, "projects", "karakter", g, "cast.json"), encoding="utf-8")))
json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)

INTERIOR = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.9},
                       "key": {"color": "#fff0dc", "intensity": 1.8, "from": [0.5, 0.8, 0.7], "shadow": True}}}
HAZE = {"fog": {"color": "#c4d2ec", "density": 0.0028}}


def A(ch, x, z, yaw=0, face="neutralTalk", clip=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    if clip:
        a["clips"] = [{"clip": clip, "at": -30}]
    return a


def cam(pos, target, fov=47):
    d = [target[i] - pos[i] for i in range(3)]
    n = sum(x * x for x in d) ** 0.5
    step = min(0.04 * n, 0.8) / n
    end = [pos[i] + d[i] * step for i in range(3)]
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": end, "target": target, "ease": "linear"}]}


street_cam = cam([5, 7, 22], [-7, 3.5, -22])
shots = [
    # (label, shot)
    ("Peta 2 kota (dari atas)", {"set": "aerialKingdoms", "look": "DAY_SUN", "actors": [],
        "shadow": {"focus": [0, 0, -600], "extent": 700}, "camera": cam([0, 180, 40], [0, 0, -260])}),
    ("Jalan kota - siang", {"set": "fireStreet", "look": "DAY_SUN", "lookOverrides": HAZE,
        "actors": [A("rafi", -3, -2, 20, "bigHappy", "wave"), A("sinta", -1, -5, -20, "happyArcs")],
        "crowds": [{"palette": "fire", "count": 30, "area": [-9, -60, 4, -12], "facing": 0, "walk": 0.5, "walkDir": 0, "bothWays": True, "seed": 2}],
        "shadow": {"focus": [-4, 0, -20], "extent": 60}, "camera": street_cam}),
    ("Kota rival - siang", {"set": "waterStreet", "look": "DAY_COOL",
        "actors": [A("lala", -3, -2, 20, "happyArcs"), A("tomi", -0.5, -4, -15, "smug")],
        "crowds": [{"palette": "water", "count": 30, "area": [-9, -60, 4, -12], "facing": 0, "walk": 0.5, "bothWays": True, "seed": 4}],
        "shadow": {"focus": [-4, 0, -20], "extent": 60}, "camera": street_cam}),
    ("Jalan kota - senja", {"set": "fireStreet", "look": "DUSK_MAGENTA", "setParams": {"houses": {"lit": 0.6}},
        "actors": [A("rafi", -3, -2, 25, "worried")],
        "shadow": {"focus": [-4, 0, -20], "extent": 60}, "camera": street_cam}),
    ("Jalan kota - malam", {"set": "fireStreet", "look": "NIGHT_EMBER", "setParams": {"houses": {"lit": 0.3}},
        "actors": [A("rafi", -3, -2, 25, "nervous")],
        "vfx": [{"type": "embers", "count": 200, "box": [40, 20, 40], "centre": [-3, 9, -14], "size": 0.16, "gain": 1.2}],
        "shadow": {"focus": [-4, 0, -20], "extent": 60}, "camera": street_cam}),
    ("Hujan badai", {"set": "fireStreet", "look": "RAIN_OVERCAST", "lookOverrides": {"fog": {"color": "#9aa3ad", "density": 0.012}}, "setParams": {"flames": False, "houses": {"lit": 0.2}},
        "actors": [A("rafi", -3, -2, 25, "worried"), A("adik", -1.2, -3.5, -10, "scream")],
        "vfx": [{"type": "rain", "count": 700, "box": [24, 20, 10], "centre": [-3, 8, 6], "opacity": 0.45}],
        "shadow": {"focus": [-4, 0, -20], "extent": 60}, "camera": street_cam}),
    ("Plaza & tembok batu", {"set": "tabletPlaza", "look": "DAY_COOL",
        "actors": [A("papa", -2, 0, 15, "angryTalk", "pointUp"), A("bima", 2, 1, -15, "blank")],
        "shadow": {"focus": [0, 0, -10], "extent": 40}, "camera": cam([3, 6, 18], [0, 6, -29])}),
    ("Rumah / dapur", {"set": "kitchen", "look": "INTERIOR_NEUTRAL", "lookOverrides": INTERIOR, "setParams": {"chairs": []},
        "actors": [A("mama", -4, -3, 40, "dotSmile", "presentPlate"), A("rafi", -3.5, -5.8, -70, "bigHappy")],
        "shadow": {"focus": [-4, 3, -3], "extent": 26}, "camera": cam([9.6, 4.6, 2.6], [-3.6, 3.8, -4.2], 40)}),
    ("Halaman istana", {"set": "fireCourtyard", "look": "FIRE_WARM",
        "actors": [A("raja", 0, -6, 0, "smug", "castUpBoth")],
        "crowds": [{"palette": "fire", "count": 60, "area": [-20, -14, -4, 6], "facing": 90, "cheer": 0.3, "seed": 5},
                   {"palette": "fire", "count": 60, "area": [4, -14, 20, 6], "facing": -90, "cheer": 0.3, "seed": 6}],
        "shadow": {"focus": [0, 0, -8], "extent": 50}, "camera": cam([0, 9, 26], [0, 6, -18])}),
    ("Istana rival", {"set": "waterCourtyard", "look": "PEACH_HIGHKEY",
        "actors": [A("penyihir", 0, -6, 0, "smug", "castForward")],
        "crowds": [{"palette": "water", "count": 60, "area": [-20, -14, -4, 6], "facing": 90, "seed": 7},
                   {"palette": "water", "count": 60, "area": [4, -14, 20, 6], "facing": -90, "seed": 8}],
        "shadow": {"focus": [0, 0, -8], "extent": 50}, "camera": cam([0, 9, 26], [0, 6, -18])}),
    ("Padang malam + kerumunan", {"set": "nightField", "look": "NIGHT_EMBER",
        "actors": [A("penjahat", 0, -4, 0, "grittedAngry", "armsUp")],
        "crowds": [{"palette": "fire", "count": 120, "area": [-26, -40, 26, -12], "facing": 0, "cheer": 0.3, "spears": 0.3, "mood": "cheer", "seed": 9}],
        "vfx": [{"type": "embers", "count": 300, "box": [60, 30, 60], "centre": [0, 12, -20], "size": 0.16}],
        "shadow": {"focus": [0, 0, -20], "extent": 60}, "camera": cam([0, 7, 16], [0, 4, -30])}),
    ("Padang - senja", {"set": "nightField", "look": "DUSK_MAGENTA",
        "actors": [A("pemadam", -2, 0, 160, "hollowShock"), A("kapten", 2, 0, 200, "scream", "armsUp")],
        "vfx": [{"type": "fireballs", "count": 6, "from": [-30, 40, -90], "velocity": [1.5, -0.3, 0], "spread": 12, "size": 3.2, "every": 3}],
        "shadow": {"focus": [0, 0, -10], "extent": 40}, "camera": cam([0, 4, 20], [0, 16, -80])}),
    ("Gunung (siang)", {"set": "volcano", "look": "DAY_SUN",
        "actors": [A("rafi", 0, 0, 180, "worried"), A("petani", 3, -1, 190, "blank")],
        "shadow": {"focus": [0, 0, -200], "extent": 260}, "camera": cam([2.5, 4.5, 16], [0, 26, -240])}),
    ("Gunung - malam (lava)", {"set": "volcano", "look": "NIGHT_EMBER", "setParams": {"erupt": True, "lavaGlow": 3, "houses": {"lit": 0.6}},
        "actors": [A("rafi", 0, 0, 180, "scream", "armsUp")],
        "shadow": {"focus": [0, 0, -200], "extent": 260}, "camera": cam([2.5, 4.5, 16], [0, 26, -240])}),
    ("Laut / danau (efek air)", {"set": "volcano", "look": "DAY_SUN", "setParams": {"houses": None},
        "actors": [A("kapten", -1.5, 0, 170, "happyArcs"), A("penjuales", 1.5, 0.5, 190, "dotSmile")],
        "vfx": [{"type": "water", "pos": [0, 0.06, -152], "size": [900, 300]}],
        "shadow": {"focus": [0, 0, -40], "extent": 120}, "camera": cam([0, 5, 18], [0, 24, -240])}),
]

story = {"audio": "audio/dunia.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, s) in enumerate(shots):
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, **s})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
# one silent "word" per second: punctuation only, so no caption is drawn
words = [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(shots))]
json.dump({"speech_end": float(len(shots)), "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([label for label, _ in shots], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots written")


