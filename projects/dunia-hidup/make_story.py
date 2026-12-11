"""World preview: every world from several sides, in several times of day and weathers, with townsfolk and animals.
usage: .venv/Scripts/python projects/dunia-hidup/make_story.py   (one shot per second, no narration)"""
import json, os, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import worlds as Wd

cast = {}
for p in ("warga", "karakter-keren"):
    cast.update(json.load(open(os.path.join(ROOT, "projects", p, "cast.json"), encoding="utf-8")))
json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)

SKY = {"top": "#6fa8e8", "horizon": "#cfe4f7", "gradientHeight": 0.45, "haze": "#e6f0fa", "hazeHeight": 0.05, "cloudLight": "#ffffff",
       "cloudDark": "#c8d6ea", "cloudCover": 0.25, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": SKY, "fog": {"color": "#d8e6f6", "density": 0.0016},
       "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#a8a294", "intensity": 0.95}, "key": {"color": "#fff6ea", "intensity": 2.35, "from": [-0.55, 0.8, 0.55], "shadow": True}}}
DUSK = {"sky": {"top": "#5f4f8e", "horizon": "#f0a070", "gradientHeight": 0.55, "haze": "#eab090", "hazeHeight": 0.06, "cloudLight": "#f6c8a8",
                "cloudDark": "#7f5478", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#d0a098", "density": 0.0026},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a3a40", "intensity": 1.05}, "key": {"color": "#ffc090", "intensity": 2.4, "from": [0.5, 0.35, -0.75], "shadow": True}}}
NPOST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.5, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.5, "intensity": 1},
         "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0.01, 0, 0.02], "gain": [1.0, 0.98, 1.0], "gamma": 1, "vignette": 0.15}}
NIGHT = {"sky": {"top": "#0e1430", "horizon": "#34386a", "gradientHeight": 0.5, "haze": "#44447a", "hazeHeight": 0.05, "cloudLight": "#6a6a9a",
                 "cloudDark": "#1e2244", "cloudCover": 0.15, "cloudScale": 1.3, "cloudSeed": 8},
         "post": NPOST, "fog": {"color": "#262844", "density": 0.003},
         "lights": {"hemi": {"sky": "#8a90c8", "ground": "#4a3a36", "intensity": 1.6}, "key": {"color": "#e8e4ff", "intensity": 2.5, "from": [0.35, 0.6, 0.8], "shadow": True}}}
RAIN = {"sky": {"top": "#7a8496", "horizon": "#9aa2b2", "gradientHeight": 0.5, "haze": "#9aa2b2", "hazeHeight": 0.04, "cloudLight": "#c8ccd4",
                "cloudDark": "#6a7282", "cloudCover": 0.7, "cloudScale": 1.2, "cloudSeed": 3},
        "fog": {"color": "#8e97a8", "density": 0.006},
        "lights": {"hemi": {"sky": "#b4bccc", "ground": "#60656f", "intensity": 1.7}, "key": {"color": "#e0e6f0", "intensity": 0.9, "from": [0.2, 1, 0.5], "shadow": False}}}
SNOWL = {"sky": {"top": "#a8b8cc", "horizon": "#e2e8f0", "gradientHeight": 0.5, "haze": "#e8edf4", "hazeHeight": 0.05, "cloudLight": "#ffffff",
                 "cloudDark": "#c0c8d6", "cloudCover": 0.6, "cloudScale": 1.2, "cloudSeed": 6},
         "fog": {"color": "#dfe6ee", "density": 0.0045},
         "lights": {"hemi": {"sky": "#eef2f8", "ground": "#a8b0bc", "intensity": 1.3}, "key": {"color": "#f0f4ff", "intensity": 1.5, "from": [-0.4, 0.7, 0.6], "shadow": True}}}
FIRE = {"sky": {"top": "#3a1a18", "horizon": "#d8582a", "gradientHeight": 0.5, "haze": "#c84a22", "hazeHeight": 0.08, "cloudLight": "#e8804a",
                "cloudDark": "#3a1a14", "cloudCover": 0.6, "cloudScale": 1.1, "cloudSeed": 9},
        "post": dict(NPOST, bloom={"strength": 0.7, "radius": 0.8, "threshold": 0.8}), "fog": {"color": "#6a2a1a", "density": 0.004},
        "lights": {"hemi": {"sky": "#e88a5a", "ground": "#3a1a10", "intensity": 1.4}, "key": {"color": "#ffa060", "intensity": 2.4, "from": [0.2, 0.5, -0.8], "shadow": True}}}
ROOMDAY = dict(DAY, lights={"hemi": {"sky": "#f4f0e8", "ground": "#b8a890", "intensity": 1.4}, "key": {"color": "#fff2e0", "intensity": 2.0, "from": [-0.35, 0.9, -0.3], "shadow": True}})
ROOMN = dict(NIGHT, lights={"hemi": {"sky": "#c8a888", "ground": "#5a4030", "intensity": 1.5}, "key": {"color": "#ffd8a8", "intensity": 1.6, "from": [0.1, 0.9, 0.4], "shadow": True}})
LOOK = {"day": ("DAY_SUN", DAY), "dusk": ("DUSK_MAGENTA", DUSK), "night": ("NIGHT_EMBER", NIGHT), "rain": ("RAIN_OVERCAST", RAIN),
        "snow": ("DAY_COOL", SNOWL), "fire": ("NIGHT_EMBER", FIRE), "roomday": ("DAY_SUN", ROOMDAY), "roomn": ("NIGHT_EMBER", ROOMN)}


def A(ch, x, z, yaw=0, face="dotSmile", clip="idle", path=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "clips": [{"clip": clip, "at": -30}]}
    if path:
        a["path"] = path
    return a


def cam(pos, target, fov=50):
    d = [target[i] - pos[i] for i in range(3)]
    n = sum(x * x for x in d) ** 0.5
    end = [pos[i] + d[i] * min(0.03 * n, 0.6) / n for i in range(3)]
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": end, "target": target, "ease": "linear"}]}


SHOTS = []


def S(label, world, look, camera, actors=(), extra=(), crowds=()):
    ground, vfx = world
    lk, ov = LOOK[look]
    t = camera["keys"][0]["target"]
    SHOTS.append((label, {"set": "nightField", "setParams": ground, "look": lk, "lookOverrides": ov, "actors": list(actors), "crowds": list(crowds),
                          "vfx": vfx + list(extra), "shadow": {"focus": [t[0], 0, t[2]], "extent": 60}, "camera": camera, "motionBlur": "off"}))


RAINFX = {"type": "rain", "count": 600, "box": [30, 18, 14], "centre": [0, 9, 6], "opacity": 0.28, "length": 3.2}
walkers = lambda seed: [{"palette": "water", "count": 8, "area": [-7, -60, 7, -14], "facing": 0, "walk": 0.5, "bothWays": True, "seed": seed, "gap": 4.3}]

# --- KOTA: three sides, then night and rain
K = Wd.kota()
S("Kota - jalan utama ke utara", K, "day", cam([4.5, 6.5, 52], [-1, 5, -30]),
  [A("polisi", 4.0, 34, 200, "smug"), A("kurir", -3.6, 30, 160, "happyArcs", "walk"), A("anaksd", 8.0, 28, 210, "bigHappy")], crowds=walkers(2))
S("Kota - ke selatan (taman)", K, "day", cam([-4, 7, -20], [20, 4, 60]), [A("penyapu", 2.5, 6, 30, "dotSmile"), A("pakpos", 11.5, 16, 300, "happyArcs")])
S("Kota - dari atas", K, "day", cam([95, 55, 110], [0, 0, 0], 46))
S("Kota - malam", K, "night", cam([4.5, 6.5, 52], [-1, 5, -30]), [A("satpam", 5.0, 36, 200, "blank")])
S("Kota - hujan", K, "rain", cam([-4, 7, -20], [20, 4, 60]), [A("ojek", 4, 8, 20, "worried")], [dict(RAINFX, centre=[3, 9, -4])])
# --- DESA
D = Wd.desa()
S("Desa - jalan kampung", D, "day", cam([3, 6.5, 60], [-2, 4, -20]), [A("nenek", -7.5, 20, 150, "dotSmile"), A("anaksd", 1.5, 36, 190, "bigHappy", "walk"), A("pakrt", -3, 26, 160, "smug")])
S("Desa - sawah & gunung", D, "day", cam([6, 7, 34], [90, 4, -40]), [A("paktani", 40, 14, 250, "happyArcs"), A("butani", 30, 22, 230, "dotSmile")])
S("Desa - dari sawah ke rumah", D, "dusk", cam([70, 8, -20], [-10, 4, 20]), [A("paktani", 56, -2, 300, "happyArcs")])
# --- PANTAI
P = Wd.pantai()
S("Pantai - ke laut", P, "day", cam([2, 6, 22], [-4, 3, -60]), [A("nelayan", -20, 2, 120, "laugh"), A("anaksd", 3, 6, 200, "bigHappy")])
S("Pantai - ke darat", P, "day", cam([-6, 5, -16], [14, 6, 40]), [A("buwarung", 22, 12, 190, "bigHappy"), A("nelayan", -18, 3, 60, "happyArcs")])
S("Pantai - senja", P, "dusk", cam([2, 5, 20], [8, 6, -80]), [A("nelayan", -6, 0, 160, "dotSmile")])
S("Pantai - malam, api unggun", Wd.pantai(fire=True), "night", cam([12, 5.5, 22], [2, 2.5, 6]), [A("nelayan", 0, 12.5, 120, "laugh"), A("anaksd", 6.4, 5.6, 250, "bigHappy")])
# --- GUNUNG: one place in five weathers
for label, w, look, actors in (("Gunung - siang cerah", "cerah", "day", [A("raka", -2, 10, 200, "happyArcs")]),
                               ("Gunung - malam, api unggun", "malam", "night", [A("raka", -1.5, 8.6, 150, "dotSmile"), A("sena", 5.0, 7.6, 220, "happyArcs")]),
                               ("Gunung - hujan", "hujan", "rain", [A("raka", -2, 10, 200, "worried")]),
                               ("Gunung - salju", "salju", "snow", [A("raka", -2, 10, 200, "bigHappy")]),
                               ("Gunung - hutan terbakar", "api", "fire", [A("pemadam", -2, 10, 190, "scream")])):
    S(label, Wd.gunung(w), look, cam([3, 6, 28], [-2, 14, -120], 52), actors)
# --- RUMAH (inside)
X, Z = Wd.RX, Wd.RZ
S("Rumah - ruang tamu", Wd.rumah("tamu"), "roomday", cam([X + 4, 6.8, Z + 13], [X - 3, 2.6, Z - 4], 54), [A("guru", X + 2.6, Z - 1.0, 220, "happyArcs"), A("anaksd", X - 8, Z + 1.5, 140, "bigHappy")])
S("Rumah - kamar tidur", Wd.rumah("kamar"), "roomday", cam([X + 5, 7.0, Z + 13], [X - 2, 2.6, Z - 3], 54), [A("anaksd", X + 5.8, Z + 3.4, 230, "dotSmile")])
S("Rumah - dapur & meja makan", Wd.rumah("dapur"), "roomday", cam([X + 6, 7.0, Z + 14], [X - 1, 2.8, Z - 3], 54), [A("buwarung", X - 2.0, Z - 3.6, 160, "bigHappy"), A("nenek", X + 5.5, Z + 3.0, 230, "dotSmile")])
S("Rumah - kamar malam", Wd.rumah("kamar", night=True), "roomn", cam([X + 5, 7.0, Z + 13], [X - 2, 2.6, Z - 3], 54), [A("anaksd", X + 5.8, Z + 3.4, 230, "worried")])

story = {"audio": "audio/dunia-hidup.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, s) in enumerate(SHOTS):
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, **s})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
json.dump({"speech_end": float(len(SHOTS)), "words": [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(SHOTS))]}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([l for l, _ in SHOTS], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
wav = os.path.join(ROOT, "public", "audio", "dunia-hidup.wav")
with wave.open(wav, "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(b"\0\0" * 48000 * (len(SHOTS) + 1))
print(len(SHOTS), "shots; story", os.path.getsize(os.path.join(HERE, "story.json")) // 1024, "KB")
