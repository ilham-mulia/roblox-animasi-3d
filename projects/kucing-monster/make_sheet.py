"""Character and creature sheet for 'Monster Takut Pada Kucing' (stage 4): the cast in the house-style town, the cats,
Si Putih, the fence, the long arm, Si Pengendap, the aftermath. Portrait 540 x 960 (the video's 9:16 at half size).
usage: .venv/Scripts/python projects/kucing-monster/make_sheet.py   then build-video / storyboard / render (see stage 4)
Writes sheet/story.json, words.json, labels.json in projects/kucing-monster-sheet."""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as K
W = K.W

OUT = os.path.join(os.path.dirname(HERE), "kucing-monster-sheet")
os.makedirs(OUT, exist_ok=True)
json.dump(json.load(open(os.path.join(HERE, "cast.json"), encoding="utf-8")), open(os.path.join(OUT, "cast.json"), "w", encoding="utf-8"), indent=1)

SKY = {"top": "#6fa8e8", "horizon": "#cfe4f7", "gradientHeight": 0.45, "haze": "#e6f0fa", "hazeHeight": 0.05, "cloudLight": "#ffffff",
       "cloudDark": "#c8d6ea", "cloudCover": 0.12, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": SKY, "fog": {"color": "#d8e6f6", "density": 0.0018},
       "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#a8a294", "intensity": 0.92}, "key": {"color": "#fff6ea", "intensity": 2.35, "from": [-0.55, 0.8, 0.55], "shadow": True}}}
NSKY = {"top": "#0c1230", "horizon": "#2c3a6a", "gradientHeight": 0.5, "haze": "#3a4a7a", "hazeHeight": 0.05, "cloudLight": "#5a6a9a",
        "cloudDark": "#1a2244", "cloudCover": 0.2, "cloudScale": 1.3, "cloudSeed": 8}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.4, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1},
              "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0.02], "gain": [0.97, 0.98, 1.02], "gamma": 1, "vignette": 0}}
NIGHT = {"sky": NSKY, "post": NIGHT_POST, "fog": {"color": "#1c2240", "density": 0.006},
         "lights": {"hemi": {"sky": "#6a78a8", "ground": "#2a2830", "intensity": 1.35}, "key": {"color": "#d8e0ff", "intensity": 2.1, "from": [0.35, 0.6, 0.8], "shadow": True}}}
GROUND = {"houses": {"count": 0}, "ground": {"dark": "#4f9a34", "light": "#6ab84a", "straw": "#8ac860", "strawCount": 0, "repeat": 60}}
NIGHT_LIT = dict(NIGHT, lights={"hemi": {"sky": "#8a96c8", "ground": "#3a3640", "intensity": 1.7}, "key": {"color": "#e4e8ff", "intensity": 3.0, "from": [0.5, 0.55, -0.7], "shadow": True}})
LOOKS = {"day": ("DAY_SUN", DAY), "night": ("NIGHT_EMBER", NIGHT), "nightlit": ("NIGHT_EMBER", NIGHT_LIT)}

FZ = 104   # the town fence across the south end; the forest beyond it
TOWN = W.town() + K.fence(-70, 70, FZ) + K.forest(-80, 80, FZ + 6, FZ + 50, 45)


def A(ch, x, z, yaw=0, face="happyArcs", clips=None, look=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "clips": clips or [{"clip": "idle", "at": 0}]}
    if look:
        a["look"] = look
    return a


def cam(pos, target, fov=44):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": pos, "target": target, "ease": "linear"}]}


CARRY = [{"clip": "carry", "at": 0}]
PX, PZ = 52, 33   # the park path (shophouses and towers behind)
X = 7.4           # east pavement of the main road
Z = 62           # the night street scenes, on the main road clear of the parked car
cats_row = []
for k, (coat, fat, cx, cz) in enumerate((("calico", 1, -1.7, 0), ("orange", 1.45, 0, -0.3), ("tabby", 1, 1.7, 0), ("black", 1, -0.9, 1.6), ("white", 1, 0.9, 1.6))):
    cats_row += K.cat(PX + cx, PZ + cz, -10 + k * 5, 1.0, 0, coat, fat=fat)

# the staring crowd: cats in arcs in front of Si Putih, all turned toward it
stare = []
import random
R = random.Random(4)
for k in range(44):
    ang = math.radians(R.uniform(-75, 75)); rad = R.uniform(2.6, 9)
    cx, cz = math.sin(ang) * rad, Z + math.cos(ang) * rad
    yaw = math.degrees(math.atan2(0 - cx, Z - cz))
    stare += K.cat(cx, cz, yaw, R.uniform(0.85, 1.05), 0, R.choice(["calico", "orange", "tabby", "black", "tabby", "calico"]),
                   R.choice(["sit", "sit", "stand"]), "wide", 1.2, fat=R.choice([1, 1, 1.2]))

ONE = lambda dx=0.5: cam([PX + dx, 3.3, PZ + 12.5], [PX + 0.6, 2.6, PZ], 44)
TWO = cam([PX, 3.4, PZ + 15.5], [PX, 2.6, PZ], 44)
views = [
    ("Aku (Anak Kolong) & Moci", "day", TOWN + K.cat(PX + 1.6, PZ + 1.0, -25, 0.75, 0, "tabby"), [A("aku", PX, PZ, 8, "bigHappy")], ONE()),
    ("Rio & kucing paling gendut", "day", TOWN + K.cat(PX + 1.8, PZ + 0.8, -20, 1.15, 0, "orange", fat=1.6), [A("rio", PX, PZ, 10, "smug")], ONE()),
    ("Bimo, siaran langsung", "day", TOWN + K.phone(PX, 3.2, PZ + 1.45, 180), [A("bimo", PX, PZ, 0, "bigHappy", CARRY)], ONE(0.2)),
    ("Nenek", "day", TOWN + K.cat(PX + 1.5, PZ + 0.9, -30, 1.0, 0, "calico", eyes="closed"), [A("nenek", PX, PZ, 8, "dotSmile")], ONE()),
    ("Pak Wali & Pak Satpam (bawa 3 kucing)", "day",
     TOWN + K.carried(PX + 1.5, PZ, -6, "black") + K.cat(PX + 0.4, PZ + 1.4, 10, 0.9, 0, "orange") + K.cat(PX + 2.9, PZ + 1.4, -10, 0.9, 0, "tabby"),
     [A("pakwali", PX - 1.6, PZ, 10, "neutralTalk"), A("satpam", PX + 1.5, PZ, -6, "happyArcs", CARRY)], TWO),
    ("Tukang Bakso & Polisi", "day", TOWN + K.cat(PX - 0.2, PZ + 1.3, 10, 0.9, 0, "calico"),
     [A("bakso", PX - 1.6, PZ, 10, "bigHappy"), A("polisi", PX + 1.6, PZ, -10, "neutralTalk")], TWO),
    ("Kucing kota: belang tiga, oranye, abu belang, hitam, putih", "day", TOWN + cats_row, [], cam([PX, 2.6, PZ + 8.5], [PX, 0.7, PZ + 0.5], 44)),
    ("Si Putih, kucing ke-101", "day", TOWN + K.si_putih(PX, PZ, 0), [], cam([PX + 0.5, 1.6, PZ + 4.2], [PX, 1.0, PZ], 44)),
    ("Ekor salah arah, mata tak berkedip", "day", TOWN + K.si_putih(PX, PZ, 90, head_turn=-70), [], cam([PX + 0.3, 1.7, PZ + 4.6], [PX - 0.2, 1.1, PZ], 46)),
    ("Malam: keluar wajib gendong kucing", "night", TOWN + K.carried(X, 44, 0, "tabby", glow=1.0),
     [A("aku", X, 44, 0, "worried", CARRY)], cam([X - 1.0, 3.3, 56], [X, 2.7, 44], 44)),
    ("Pagar kota & hutan", "night", TOWN, [], cam([4, 4.5, 82], [0, 4.5, FZ + 6], 50)),
    ("Tangan panjang dari balik pagar", "nightlit", TOWN + K.long_arm((-4.0, 8.5, FZ + 5), (2.4, 6.3, 97.6)) + K.phone(2.2, 3.2, 96.6, 0),
     [A("bimo", 2.2, 98, 180, "scream", CARRY)], cam([5.0, 3.4, 88.5], [0.6, 6.0, 100], 54)),
    ("Seratus kucing menatap Si Putih", "night", TOWN + K.si_putih(0, Z, 0, glow=1.2) + stare, [], cam([0.6, 3.6, Z - 6.5], [0, 0.6, Z + 4.5], 50)),
    ("Bulunya robek", "night", TOWN + K.si_putih(0, Z, 180, 1.1, split=1.0, glow=1.2),
     [A("rio", 2.8, Z + 2.2, 220, "hollowShock", [{"clip": "flinch", "at": -10}])], cam([-2.6, 2.2, Z - 5.0], [0.9, 1.9, Z + 0.6], 50)),
    ("Si Pengendap", "nightlit", TOWN + K.pengendap(0, Z + 2, 180, 1.0, 0, 1.0, True, 0.8),
     [A("rio", 3.6, Z - 1.0, 250, "scream", [{"clip": "flinch", "at": -10}])], cam([-3.5, 2.0, Z - 10.5], [0.6, 5.8, Z + 1], 60)),
    ("Yang tersisa: bulu kosong & sandal", "day", TOWN + K.empty_fur(0, Z, 180) + K.sandals(1.9, Z - 1.6, 5), [], cam([1.2, 3.4, Z - 4.4], [1.0, 0.2, Z + 0.2], 52)),
]

story = {"audio": "audio/sheet.wav", "names": [], "sfx": [], "endHoldFrames": 1, "width": 540, "height": 960, "shots": []}
for i, (label, look, props, actors, camera) in enumerate(views):
    tgt = camera["keys"][0]["target"]
    lk, ov = LOOKS[look]
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, "set": "nightField", "setParams": GROUND, "look": lk, "lookOverrides": ov,
                           "actors": actors, "crowds": [], "vfx": [{"type": "props", "items": props}],
                           "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": 50}, "camera": camera, "motionBlur": "off"})
json.dump(story, open(os.path.join(OUT, "story.json"), "w", encoding="utf-8"))
json.dump({"speech_end": float(len(views)), "words": [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(views))]},
          open(os.path.join(OUT, "words.json"), "w"), indent=1)
json.dump([v[0] for v in views], open(os.path.join(OUT, "labels.json"), "w", encoding="utf-8"), indent=1)
os.makedirs(os.path.join(OUT, "audio"), exist_ok=True)
import wave, numpy as np
w = wave.open(os.path.join(OUT, "audio", "sheet.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
w.writeframes(np.zeros(48000 * len(views), np.int16).tobytes()); w.close()
print(len(views), "views")
