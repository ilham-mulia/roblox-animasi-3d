"""'Hus Hus Itu Menular' - story generator (stage 5). House-style town (studi-gaya/world2.py), two rooms built far
outside it (a classroom and a bedroom), the old well behind the market, and the faceless whisperer built from props.
usage: .venv/Scripts/python projects/hus-menular/make_story.py"""
import json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "kucing-monster"))
import world as K
W = K.W
Frame = W.Frame

WD = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8-sig"))
WORDS = WD["words"]
WT = [w["t"] for w in WORDS]
F30 = lambda t: round(t * 30)

# the HUS HUS spots: the word each one follows, and the sound used there
HUS_AFTER = [6, 22, 25, 30, 70, 156, 168, 287, 298, 363]
HUS_TIMES = json.load(open(os.path.join(HERE, "audio", "hus_times_cepat.json")))
HUS_KIND = ["hus_full", "hus_short", "hus_short", "hus_short", "hus_full", "hus_chorus", "hus_full", "hus_full", "hus_full", "hus_full"]
HUS_GAIN = [0, 0, 0, 0, 0, 0, 0, 0, -8, -3]
SW_T = [WORDS[a]["end"] + min(0.15, max(0, (WT[a + 1] if a + 1 < len(WT) else WD["speech_end"]) - WORDS[a]["end"]) * 0.25) for a in HUS_AFTER]


def lf(cue, word):
    return F30(WT[word]) - F30(WT[cue])


# ------------------------------------------------------------------ looks
SKY = {"top": "#6fa8e8", "horizon": "#cfe4f7", "gradientHeight": 0.45, "haze": "#e6f0fa", "hazeHeight": 0.05, "cloudLight": "#ffffff",
       "cloudDark": "#c8d6ea", "cloudCover": 0.12, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": SKY, "fog": {"color": "#d8e6f6", "density": 0.0018},
       "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#a8a294", "intensity": 0.95}, "key": {"color": "#fff6ea", "intensity": 2.35, "from": [-0.55, 0.8, 0.55], "shadow": True}}}
ROOMDAY = dict(DAY, lights={"hemi": {"sky": "#f4f0e8", "ground": "#b8a890", "intensity": 1.35}, "key": {"color": "#fff2e0", "intensity": 2.0, "from": [-0.3, 0.9, -0.3], "shadow": True}})
DUSK = {"sky": {"top": "#5f4f8e", "horizon": "#f0a888", "gradientHeight": 0.55, "haze": "#eab0a0", "hazeHeight": 0.06, "cloudLight": "#f6c8b8",
                "cloudDark": "#7f5478", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#c8a0a8", "density": 0.003},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a3a40", "intensity": 1.05}, "key": {"color": "#ffc4a0", "intensity": 2.3, "from": [0.5, 0.4, 0.75], "shadow": True}}}
NSKY = {"top": "#101634", "horizon": "#3a3a6a", "gradientHeight": 0.5, "haze": "#4a4a78", "hazeHeight": 0.05, "cloudLight": "#6a6a9a",
        "cloudDark": "#1e2244", "cloudCover": 0.2, "cloudScale": 1.3, "cloudSeed": 8}
NPOST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.45, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.5, "intensity": 1},
         "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0.01, 0, 0.02], "gain": [1.0, 0.98, 1.0], "gamma": 1, "vignette": 0.15}}
# brighter and warmer nights (lesson): warm hemi ground, strong moon key
NIGHT = {"sky": NSKY, "post": NPOST, "fog": {"color": "#262844", "density": 0.005},
         "lights": {"hemi": {"sky": "#8a90c8", "ground": "#4a3a36", "intensity": 1.75}, "key": {"color": "#e8e4ff", "intensity": 2.7, "from": [0.35, 0.6, 0.8], "shadow": True}}}
LIT = dict(NIGHT, post=dict(NPOST, grade=dict(NPOST["grade"], saturation=0.85, vignette=0.35)),
           lights={"hemi": {"sky": "#8a9ac8", "ground": "#2e3040", "intensity": 1.6}, "key": {"color": "#d8e8ff", "intensity": 3.0, "from": [0.5, 0.55, -0.7], "shadow": True}})
ROOMN = dict(NIGHT, lights={"hemi": {"sky": "#8a90c8", "ground": "#4a3a40", "intensity": 1.6}, "key": {"color": "#c8d4ff", "intensity": 2.2, "from": [-0.2, 0.7, 0.7], "shadow": True}})
FLASH = {"sky": DUSK["sky"], "fog": {"color": "#d8b8c0", "density": 0.004},
         "post": {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.5, "radius": 0.9, "threshold": 0.8}, "ao": {"radius": 1.2, "intensity": 0.8},
                  "grade": {"saturation": 0.8, "contrast": 0.95, "lift": [0.03, 0.02, 0.03], "gain": [1.02, 0.98, 0.95], "gamma": 1, "vignette": 0.3}},
         "lights": {"hemi": {"sky": "#e8c8c8", "ground": "#6a5050", "intensity": 1.1}, "key": {"color": "#ffd8b8", "intensity": 2.0, "from": [0.4, 0.5, 0.8], "shadow": True}}}
GROUND = {"houses": {"count": 0}, "ground": {"dark": "#4f9a34", "light": "#6ab84a", "straw": "#8ac860", "strawCount": 0, "repeat": 60}}
LOOK = {"day": ("DAY_SUN", DAY), "roomday": ("DAY_SUN", ROOMDAY), "dusk": ("DUSK_MAGENTA", DUSK), "night": ("NIGHT_EMBER", NIGHT),
        "lit": ("NIGHT_EMBER", LIT), "roomn": ("NIGHT_EMBER", ROOMN), "flash": ("DUSK_MAGENTA", FLASH)}
NIGHTS = ("night", "lit", "roomn")

# ------------------------------------------------------------------ props
PALE = "#ece8e2"


def ghost(x, z, yaw=0, s=1.0, y=0.0, bend=0.0, reach=0.0, glow=0.0):
    """the whisperer: tall, thin, faceless, pale; long arms to the knees. `bend` folds it forward over a face."""
    F, it = Frame(x, y, z, yaw, s), []
    hip = 4.4
    for sd in (-1, 1):
        it += [F.seg((sd * 0.32, hip, 0), (sd * 0.5, 0.25, 0.1), 0.2, PALE, r2=0.14, rough=0.6), F.sphere((sd * 0.5, 0.18, 0.25), (0.18, 0.12, 0.38), PALE)]
    chest = (0, 7.4 - 2.6 * bend, 0.2 + 3.0 * bend)
    head = (chest[0], chest[1] + 1.2 * (1 - bend * 0.5), chest[2] + 0.5 + 0.8 * bend)
    it += [F.seg((0, hip, 0), chest, 0.42, PALE, r2=0.36, rough=0.6), F.sphere((0, hip, 0), (0.42, 0.4, 0.4), PALE),
           F.seg(chest, head, 0.13, PALE), F.sphere(head, (0.52, 0.82, 0.58), PALE, rough=0.4)]
    for sd in (-1, 1):
        sh = (sd * 0.62, chest[1] - 0.1, chest[2])
        el = (sd * 0.85, chest[1] - 2.2 + reach * 1.5, chest[2] + 0.4 + reach * 1.5)
        wr = (sd * 0.8, chest[1] - 4.2 + reach * 2.6, chest[2] + 0.8 + reach * 3.0)
        it += K._arm(F, sh, el, wr, 0.18, 4, 1.0, PALE)
    if glow:
        for i in it:
            i["glow"] = glow
    return it


def well(x, z, capped=False, glow=0.0):
    F, it = Frame(x, 0, z, 0, 1), []
    it += [F.cyl((0, 0.65, 0), 1.75, 1.3, "#8a847a", "concrete")]
    if capped:
        it += [F.cyl((0, 1.42, 0), 1.8, 0.16, "#c4c0b6", "concrete"), F.box((0.4, 1.52, 0.3), (1.2, 0.02, 0.04), "#8a867e")]
    else:
        it.append(F.cyl((0, 0.66, 0), 1.42, 1.3, "#05060a", glow=glow or None))
        it += [F.box((sd * 2.0, 2.0, 0), (0.28, 4.0, 0.28), "#5a3a22", "wood") for sd in (-1, 1)]
        it += [F.box((0, 4.05, 0), (4.6, 0.3, 0.32), "#4a3020", "wood"), F.seg((0.2, 4.0, 0), (0.2, 2.6, 0), 0.03, "#c8b890"),
               F.cyl((0.2, 2.35, 0), 0.32, 0.5, "#6a6a72", r2=0.26)]
    R = random.Random(int(x * 7 + z))
    for k in range(9):   # rocks and weeds round the rim
        a = R.uniform(0, 6.28); r = R.uniform(2.1, 3.4)
        it.append(F.box((math.cos(a) * r, 0.15, math.sin(a) * r), (R.uniform(0.3, 0.7), 0.3, R.uniform(0.3, 0.6)), R.choice(["#7a766c", "#5a7a3a", "#6a8a40"]), yaw=R.uniform(0, 90)))
    return it


def toa(x, z, yaw=270):
    F = Frame(x, 0, z, yaw, 1)
    return [F.cyl((0, 3.6, 0), 0.12, 7.2, "#8a8a90", "concrete"), F.box((0, 6.7, 0.25), (0.4, 0.4, 0.5), "#5a5a60"),
            F.seg((0, 6.7, 0.4), (0, 6.6, 1.8), 0.16, "#f2f2ee", r2=0.62), F.seg((0, 6.6, 1.75), (0, 6.6, 1.82), 0.5, "#2a2a2e")]


def bundle(x, z, yaw):
    F = Frame(x, 0, z, yaw, 1)
    return [F.sphere((0, 3.35, 0.65), (0.55, 0.42, 0.4), "#f6e6ee"), F.sphere((0.28, 3.42, 0.72), (0.2, 0.2, 0.18), "#e8b896")]


def bucket(x, z):
    F = Frame(x, 0, z, 0, 1)
    return [F.cyl((0, 0.55, 0), 0.55, 1.1, "#3a7ac8", r2=0.42), F.seg((-0.5, 1.1, 0), (0.5, 1.1, 0), 0.03, "#c8c8c8")]


def pillow(x, z, yaw, y=5.3):
    F = Frame(x, 0, z, yaw, 1)
    return [F.box((0, y, -0.1), (2.0, 0.7, 1.5), "#f4f0ff", bevel=0.25)]


def windows_glow(zs=(22, 44, 66, 88)):
    it = []
    for z in zs:
        for side in (-1, 1):
            fx = side * 16.95
            for dz in (-3.0, 3.0):
                it.append(W.item("box", (fx, 3.1, z + dz), (0.06, 1.9, 1.9), "#ffd88a", glow=1.3))
    return it


def room(cx, cz, kind):
    """four walls, no ceiling; the camera stands inside. kind: kelas or kamar"""
    it = []
    wall = "#efe2c4" if kind == "kelas" else "#cfc0dc"
    w, d, h = (18, 16, 7.5) if kind == "kelas" else (12, 11, 7.0)
    it += [W.item("box", (cx, 0.05, cz), (w + 2, 0.1, d + 2), "#a07a54", "wood", noShadow=True)]
    it += [W.item("box", (cx, h / 2, cz + d / 2), (w, h, 0.3), wall), W.item("box", (cx, h / 2, cz - d / 2), (w, h, 0.3), wall),
           W.item("box", (cx - w / 2, h / 2, cz), (0.3, h, d), wall), W.item("box", (cx + w / 2, h / 2, cz), (0.3, h, d), wall)]
    it += [W.item("box", (cx, 0.4, cz + d / 2 - 0.2), (w, 0.8, 0.12), "#8a6a4a"), W.item("box", (cx, 0.4, cz - d / 2 + 0.2), (w, 0.8, 0.12), "#8a6a4a")]
    if kind == "kelas":
        it += [W.item("box", (cx, 4.2, cz - d / 2 + 0.2), (8, 3.0, 0.1), "#2a4a3a"), W.item("box", (cx, 4.2, cz - d / 2 + 0.17), (8.4, 3.4, 0.06), "#8a6a4a"),
               W.item("box", (cx - 1.5, 4.6, cz - d / 2 + 0.27), (2.6, 0.08, 0.02), "#e8e8e0"), W.item("box", (cx + 1, 4.0, cz - d / 2 + 0.27), (3.4, 0.08, 0.02), "#e8e8e0")]
        for wx in (-w / 2 + 0.2, w / 2 - 0.2):
            for wz in (-3, 3):
                it.append(W.item("box", (cx + wx, 4.4, cz + wz), (0.1, 2.2, 2.6), "#9ac8f0", glow=0.6))
        it += [W.item("box", (cx + 5.6, 1.0, cz - 5.0), (3.0, 2.0, 1.4), "#8a5a32", "wood")]   # teacher's desk
        for r in range(3):
            for c in (-4.5, 0, 4.5):
                it += W.bench(cx + c, cz - 1 + r * 3.4, 180)
                it += [W.item("box", (cx + c, 1.95, cz - 2.3 + r * 3.4), (2.4, 0.14, 1.0), "#c89a5a", "wood"),
                       W.item("box", (cx + c, 0.95, cz - 2.3 + r * 3.4), (2.2, 1.9, 0.1), "#a07a44", "wood")]
    else:
        it += [W.item("box", (cx + 3.2, 0.55, cz + 2.2), (3.4, 1.0, 5.6), "#6a4a32", "wood"), W.item("box", (cx + 3.2, 1.15, cz + 2.2), (3.2, 0.3, 5.4), "#f6f3ec"),
               W.item("box", (cx + 3.2, 1.32, cz + 0.6), (3.2, 0.16, 2.6), "#e86a8a"), W.item("box", (cx + 3.2, 1.45, cz + 4.4), (2.2, 0.4, 0.9), "#ffffff", bevel=0.15),
               W.item("box", (cx + 3.2, 1.8, cz + 5.05), (3.4, 2.6, 0.2), "#6a4a32", "wood")]
        it += [W.item("box", (cx - 2.4, 4.0, cz + d / 2 - 0.2), (3.0, 2.8, 0.1), "#3a5a9a", glow=0.9),
               W.item("box", (cx - 2.4, 4.0, cz + d / 2 - 0.25), (0.12, 2.8, 0.06), "#f6f3ec"), W.item("box", (cx - 2.4, 4.0, cz + d / 2 - 0.25), (3.0, 0.12, 0.06), "#f6f3ec"),
               W.item("box", (cx - 4.5, 0.8, cz + 3.6), (1.6, 1.6, 1.2), "#8a6a4a", "wood"), W.item("sphere", (cx - 4.5, 1.9, cz + 3.6), (0.35, 0.35, 0.35), "#ffd88a", glow=2.0),
               W.item("box", (cx - 1.0, 0.12, cz + 0.5), (3.6, 0.05, 2.6), "#5a8ac8")]   # rug
    return it


# ------------------------------------------------------------------ places
WL = (68.0, 26.0)        # the old well behind the market (stalls at z 13 face the road)
CL = (-150.0, 110.0)     # classroom, out of town
RM = (-150.0, 160.0)     # bedroom, out of town
LX = -1.5                # the line of townsfolk, facing east (+X), along the main road
TOWN = W.town() + well(*WL) + windows_glow() + toa(8.6, 40) + W.bench(-12, 66, 90)
KELAS, KAMAR = room(*CL, "kelas"), room(*RM, "kamar")


def cull(items, c, R):
    return [it for it in items if max(it["size"]) > 40 or (it["pos"][0] - c[0]) ** 2 + (it["pos"][2] - c[2]) ** 2 < R * R]


def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=None, talk=None, look=None, path=None):
    a = {"character": ch, "pos": [x, z], "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} if w >= 0 else {"f": -w, "v": v} for w, v in faces],
         "clips": clips or [{"clip": "idle", "at": -30}]}
    if yaw is not None:
        a["yaw"] = yaw
    if talk is not None:
        a["talk"] = talk
    if look:
        a["look"] = look
    if path:
        a["path"] = path
    return a


HOLD = [{"clip": "hold", "at": -10}]
SIT = [{"clip": "sit", "at": -10}]
WALK = [{"clip": "walk", "at": -100}]
RUN = [{"clip": "runLeaning", "at": -100}]


def C(pos, tgt, fov=46, push=0.2, drift=(0, 0, 0), tgt_end=None, shake=None, ease="easeOutSine"):
    p1 = [pos[i] + (tgt[i] - pos[i]) * push + drift[i] for i in range(3)]
    c = {"fov": fov, "keys": [{"u": 0, "pos": list(pos), "target": list(tgt)}, {"u": 1, "pos": p1, "target": list(tgt_end or tgt), "ease": ease}]}
    if shake:
        c["shake"] = shake
    return c


def SHAKE(f0=0, f1=20, a=0.5):
    return [{"f0": f0, "f1": f1, "ampDeg": [a, a * 0.8], "mode": "random", "decay": 0.85}]


def mover(items, keys, step=None):
    fx = {"type": "props", "items": items, "keys": keys}
    if step:
        fx["step"] = step
    return fx


def snd(type_, at=0, gain=0, dur=None, lead=None):
    d = {"type": type_, "gain": gain, "at": at}
    if dur is not None:
        d["dur"] = dur
    if lead is not None:
        d["lead"] = lead
    return d


def crowd(area, facing, mood="calm", count=7, seed=3, walk=0.0):
    c = {"palette": "water", "count": count, "area": area, "facing": facing, "mood": mood, "seed": seed}
    if walk:
        c["walk"] = walk
    return c


SHOTS = []


def S(id_, cue, look, actors, cam, props=(), movers=(), crowds=(), sfx=(), hus=None):
    lk, ov = LOOK[look]
    tgt, pos = cam["keys"][0]["target"], cam["keys"][0]["pos"]
    c = ((pos[0] + tgt[0]) / 2, 0, (pos[2] + tgt[2]) / 2)
    base = KELAS if abs(c[0] - CL[0]) < 30 and abs(c[2] - CL[1]) < 20 else KAMAR if abs(c[0] - RM[0]) < 30 and abs(c[2] - RM[1]) < 20 else []
    town = cull(TOWN, c, 85 if look in NIGHTS else 130)
    sh = {"id": id_, "set": "nightField", "setParams": GROUND, "look": lk, "lookOverrides": ov, "actors": actors, "crowds": list(crowds),
          "vfx": [{"type": "props", "items": town + base + list(props)}] + list(movers),
          "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": 45}, "camera": cam, "motionBlur": "off"}
    if hus is not None:
        sh["cueSound"] = hus
    else:
        sh["cue"] = cue
    if sfx:
        sh["sfx"] = list(sfx)
    SHOTS.append(sh)


def hf(k, word):
    """local frame of `word` in a shot that starts on HUS spot k"""
    return F30(WT[word]) - F30(SW_T[k])


# ================================================================== the shots
X = 6.0   # east pavement
# --- 1. the hook: the whisper spreads
S("01_kota", 0, "night", [], C([60, 40, -30], [4, 0, 50], 50, push=0.2, drift=(-6, -4, 6)), props=windows_glow(),
  sfx=[snd("crickets", 0, -12, "shot"), snd("whoosh_air", 0, -8)])
S("02_sumur", 4, "lit", [], C([WL[0] - 6, 3.2, WL[1] - 9], [WL[0], 1.4, WL[1]], 48, push=0.35), props=well(*WL, glow=0.3),
  sfx=[snd("wind", 0, -12, "shot")])
S("03_hus1", 0, "lit", [], C([WL[0] - 2.5, 4.6, WL[1] - 5.5], [WL[0], 0.8, WL[1]], 46, push=0.3, shake=SHAKE(0, 30, 0.3)), hus=0)
S("04_aturan", 7, "day", [A("murid", X - 0.6, 40, 90, "nervous", faces=[(17, "worried")], look=[0.03, 0]),
                          A("ibu", X + 0.9, 40.2, 270, "neutralTalk", talk=[8, 18], look=[-0.03, 0])],
  C([X + 0.2, 5.0, 30.5], [X + 0.15, 4.2, 40], 44, push=0.1, drift=(0.8, 0, 0)), sfx=[snd("birds", 0, -12, "shot"), snd("clock_tick", lf(7, 16), -8)])
S("05_sayur", 19, "day", [A("sayur", 66.6, 8.8, 90, "neutralTalk", talk=[19, 22], look=[0.03, 0]), A("pembeli", 68.0, 8.6, 270, "dotSmile", look=[-0.03, 0])],
  C([61.0, 5.0, -1.0], [67.3, 3.8, 9.0], 46, push=0.15, drift=(0.6, 0, 0)), crowds=[crowd([56, 2, 80, 6], 90, "calm", 8, 3, 0.5)],
  sfx=[snd("crowd_murmur", 0, -14, "shot"), snd("pop_soft", 4, -8)])
S("06_hus2", 0, "day", [A("pembeli", 68.0, 8.6, 270, "blank", look=[-0.04, 0])], C([65.2, 4.7, 1.6], [68.0, 4.5, 8.6], 40, push=0.08), hus=1)
S("07_guru", 23, "roomday", [A("guru", CL[0] + 0.6, CL[1] - 3.6, 0, "neutralTalk", talk=[23, 25], look=[0.02, -0.02]),
                             A("murid", CL[0], CL[1] - 1, 180, "dotSmile", clips=SIT, look=[0, 0.03])],
  C([CL[0] - 4.0, 5.2, CL[1] - 6.5], [CL[0] + 0.2, 3.6, CL[1] - 2], 46, push=0.12), crowds=[crowd([CL[0] - 6, CL[1] + 2, CL[0] + 6, CL[1] + 6], 180, "calm", 6, 4)])
S("08_hus3", 0, "roomday", [A("murid", CL[0], CL[1] - 1, 180, "blank", clips=SIT)], C([CL[0] + 0.2, 3.4, CL[1] - 7.2], [CL[0], 3.2, CL[1] - 1], 38, push=0.08), hus=2)
S("09_bayi", 26, "dusk", [A("ibu", 16.2, 44.0, 270, "eyesClosedTalk", clips=HOLD, talk=[27, 30], look=[0, -0.04])],
  C([10.5, 4.8, 41.0], [16.0, 3.8, 44.0], 44, push=0.18, drift=(0, 0, 0.6)), props=bundle(16.2, 44.0, 270), sfx=[snd("crickets", 0, -14, "shot")])
S("10_hus4", 0, "dusk", [A("ibu", 16.2, 44.0, 270, "blank", clips=HOLD, look=[0, -0.06])], C([9.0, 4.6, 42.4], [16.0, 4.0, 44.0], 40, push=0.1), props=bundle(16.2, 44.0, 270), hus=3)
CHAIN = [("sayur", 0), ("guru", 1), ("pembeli", 2), ("ibu", 3), ("murid", 4)]
S("11_rantai", 31, "dusk", [A(ch, X - 1.0, 60 - k * 2.0, 0 if k else 180, "neutralTalk" if k % 2 else "worried", talk=[34, 40] if k == 2 else False) for ch, k in CHAIN],
  C([X + 7.5, 6.0, 46.5], [X - 1.0, 3.2, 56], 44, push=0.18, drift=(-1.0, 0, 0)), sfx=[snd("riser_fear", 0, -10, lead=7.15)])

# --- 2. Gilang
GZ = 30
S("12_gilang", 41, "night", [A("gilang", 1.0, GZ, 180, "smug", faces=[(43, "laugh")], clips=HOLD, look=[0, 0.03])],
  C([0.6, 4.6, GZ - 7.8], [1.0, 4.5, GZ], 44, push=0.06, drift=(0.8, 0, 0)), props=K.phone(1.0, 3.4, GZ - 1.0, 0), sfx=[snd("click", 4, -6)])
S("13_siaran", 44, "night", [A("gilang", 1.0, GZ, 180, "laugh", faces=[(51, "bigHappy")], clips=HOLD)],
  C([7.5, 6.0, GZ - 12], [1.0, 3.0, GZ], 50, push=0.3, drift=(-2, 0, 0)), props=K.phone(1.0, 3.4, GZ - 1.0, 0), sfx=[snd("crickets", 0, -12, "shot")])
S("14_liatnih", 52, "night", [A("gilang", 1.0, GZ, 180, "smug", faces=[(55, "bigHappy")], clips=HOLD, talk=[52, 56])],
  C([1.4, 4.6, GZ - 7.0], [1.0, 4.5, GZ], 40, push=0.07, drift=(-0.6, 0, 0)), props=K.phone(1.0, 3.4, GZ - 1.0, 0))
ARM0 = (-6.0, 9.0, GZ + 9)
S("15_satu", 57, "lit", [A("gilang", 1.0, GZ, 180, "smug", clips=HOLD)], C([5.0, 3.0, GZ - 9], [0.0, 6.0, GZ + 3], 54, push=0.1), props=K.phone(1.0, 3.4, GZ - 1.0, 0),
  movers=[mover(K.long_arm(ARM0, (1.0, 6.8, GZ + 0.4)), [{"f": 0, "pos": [0, -6, 5]}, {"f": 20, "pos": [0, -3, 3], "ease": "smooth"}])],
  sfx=[snd("riser_fear", 0, -6, lead=7.15), snd("clock_tick", 0, -6)])
S("16_dua", 58, "lit", [A("gilang", 1.0, GZ, 180, "smug", faces=[(-8, "nervous")], clips=HOLD)], C([-3.0, 3.8, GZ - 7], [1.0, 5.5, GZ], 50, push=0.12), props=K.phone(1.0, 3.4, GZ - 1.0, 0),
  movers=[mover(K.long_arm(ARM0, (1.0, 6.8, GZ + 0.4)), [{"f": 0, "pos": [0, -3, 3]}, {"f": 16, "pos": [0, -1, 1], "ease": "smooth"}])], sfx=[snd("clock_tick", 0, -4)])
S("17_tiga", 59, "lit", [A("gilang", 1.0, GZ, 180, "hollowShock", clips=[{"clip": "flinch", "at": 4}], look=[0, 0.06])],
  C([1.2, 4.6, GZ - 6.5], [1.0, 5.2, GZ], 46, push=0.08), props=K.phone(1.0, 3.4, GZ - 1.0, 0) + K.long_arm(ARM0, (1.0, 6.8, GZ + 0.4)), sfx=[snd("drum_hit", 0, -4)])
S("18_glek", 60, "lit", [A("gilang", 1.0, GZ, 180, "scream", clips=[{"clip": "flinch", "at": -10}], look=[0, 0.06])],
  C([3.0, 4.8, GZ - 8], [1.0, 5.6, GZ], 48, push=0.06, shake=SHAKE(0, 12, 0.8)), props=K.long_arm(ARM0, (1.0, 5.6, GZ + 0.3)),
  sfx=[snd("gulp", 2, 0), snd("whoosh_quick", 0, -4)])
PHONE_FLAT = [W.item("box", (1.0, 0.16, GZ - 0.6), (0.42, 0.06, 0.78), "#1a1a1e"), W.item("box", (1.0, 0.195, GZ - 0.62), (0.34, 0.01, 0.64), "#6ab0ff", glow=1.8),
              W.item("sphere", (1.1, 0.21, GZ - 0.88), (0.035, 0.035, 0.035), "#ff3a3a", glow=3)]
S("19_hp", 61, "night", [], C([4.0, 3.4, GZ - 6.5], [1.0, 0.3, GZ - 0.6], 48, push=0.25), props=PHONE_FLAT + K.sandals(1.4, GZ + 0.4, 2, 5), sfx=[snd("wind", 0, -12, "shot")])
S("20_darihp", 67, "night", [], C([1.0, 1.5, GZ - 2.6], [1.0, 0.1, GZ - 0.6], 44, push=0.35), props=PHONE_FLAT, sfx=[snd("riser", 0, -8, lead=1.84)])
S("21_hus5", 0, "lit", [], C([2.4, 2.4, GZ - 3.4], [1.0, 0.2, GZ - 0.62], 44, push=0.3, shake=SHAKE(0, 40, 0.25)), props=PHONE_FLAT, hus=4)

# --- 3. the source
S("22_pasar", 71, "night", [], C([62, 7.5, -6], [WL[0], 1.5, WL[1]], 50, push=0.25, drift=(2, 0, 0)), props=well(*WL, glow=0.3),
  sfx=[snd("crickets", 0, -12, "shot"), snd("wind", 0, -14, "shot")])
S("23_tengahmalam", 82, "lit", [], C([WL[0] + 5, 2.4, WL[1] - 6], [WL[0], 2.0, WL[1]], 46, push=0.3), props=well(*WL, glow=0.4), sfx=[snd("clock_tick", 0, -6)])
S("24_berat", 85, "lit", [], C([WL[0] - 0.8, 5.5, WL[1] - 2.2], [WL[0], 0.4, WL[1]], 48, push=0.35, shake=SHAKE(10, 60, 0.2)), props=well(*WL, glow=0.6),
  sfx=[snd("rumble", 0, -8), snd("riser_fear", 0, -10, lead=7.15)])

# --- 4. Patung
S("25_aku", 91, "day", [A("aku", X, 50, 180, "blank", faces=[(93, "deadpan")], look=[0, 0.02])],
  C([X - 0.4, 4.7, 42.2], [X, 4.6, 50], 42, push=0.06, drift=(0.8, 0, 0)), crowds=[crowd([X - 6, 56, X + 5, 64], 180, "calm", 8, 5, 0.6)], sfx=[snd("birds", 0, -14, "shot")])
BACK = CL[1] - 1 + 2 * 3.4
S("26_kelas", 96, "roomday", [A("aku", CL[0] + 4.5, BACK, 180, "blank", clips=SIT), A("murid", CL[0], CL[1] - 1, 180, "laugh", clips=SIT, look=[0.04, 0])],
  C([CL[0] - 3.5, 5.8, CL[1] - 6.6], [CL[0] + 3.5, 2.8, BACK], 48, push=0.2), crowds=[crowd([CL[0] - 6, CL[1], CL[0] + 2, CL[1] + 3], 180, "happy", 5, 6)],
  sfx=[snd("crowd_murmur", 0, -16, "shot")])
S("27_patung", 110, "roomday", [A("murid", CL[0] + 3.0, BACK - 3.0, 0, "laugh", clips=[{"clip": "pointUp", "word": 111}], talk=[110, 113]),
                                A("aku", CL[0] + 4.5, BACK, 180, "blank", clips=SIT)],
  C([CL[0] - 1.5, 5.4, BACK - 8.5], [CL[0] + 3.8, 3.4, BACK - 1.0], 48, push=0.15, drift=(0.6, 0, 0)), sfx=[snd("pop_b", lf(110, 113), -4)])
S("28_sendiri", 114, "day", [A("aku", 44, 54.6, 90, "blank", clips=SIT, look=[0.03, 0])],
  C([53, 4.2, 50], [44, 3.0, 55], 48, push=0.2, drift=(0, 0, 1)), crowds=[crowd([56, 60, 64, 68], 270, "happy", 7, 7)], sfx=[snd("birds", 0, -12, "shot")])
S("29_termasuk", 121, "roomn", [A("aku", RM[0] - 1.6, RM[1] + 1.0, 180, "blank", look=[-0.02, 0])],
  C([RM[0] - 1.0, 4.7, RM[1] - 4.5], [RM[0] - 1.6, 4.6, RM[1] + 1.0], 44, push=0.07, drift=(0.6, 0, 0)), sfx=[snd("crickets", 0, -16, "shot")])
S("30_cici", 124, "day", [A("aku", 44, 54.6, 90, "blank", faces=[(129, "dotSmile")], clips=SIT),
                          A("cici", 44, 56.6, 90, "happyArcs", clips=SIT, look=[0, -0.04])],
  C([51, 4.4, 57.6], [44, 3.6, 55.6], 44, push=0.18, drift=(0, 0, -0.8)), sfx=[snd("pop_soft_in", lf(124, 129), -6), snd("birds", 0, -14, "shot")])
S("31_nenek", 132, "dusk", [A("nenek", -12, 66.2, 90, "dotSmile", faces=[(135, "neutralTalk")], clips=SIT, look=[0.02, 0])],
  C([-4.2, 3.8, 72.0], [-11.8, 2.9, 66.6], 44, push=0.2, drift=(0, 0, -1)), sfx=[snd("crickets", 0, -16, "shot")])
S("32_nasihat", 137, "flash", [A("nenek", -12, 66.2, 90, "eyesClosedTalk", faces=[(141, "dotSmile")], clips=SIT, talk=[137, 141])],
  C([-7.0, 3.9, 68.6], [-12, 3.5, 66.2], 40, push=0.12, drift=(0, 0.1, -0.6)), sfx=[snd("wind", 0, -16, "shot")])

# --- 5. the night it spreads
S("33_suatumalam", 142, "night", [], C([0, 5.5, 6], [0, 3.0, 60], 50, push=0.25), crowds=[crowd([-9, 25, -7, 75], 90, "worried", 6, 8)],
  sfx=[snd("crickets", 0, -12, "shot"), snd("riser_fear", 0, -10, lead=7.15)])
S("34_jendela", 149, "night", [], C([-8.0, 4.0, 18], [-17, 3.2, 24], 46, push=0.0, drift=(0, 0, 14), tgt_end=[-17, 3.2, 40], ease="linear"),
  sfx=[snd("whoosh_air", 0, -8)])
S("35_rumah", 153, "night", [], C([-30, 26, 10], [0, 2, 60], 50, push=0.15, drift=(4, 0, 4)))
S("36_hus6", 0, "lit", [], C([40, 46, -10], [0, 0, 55], 52, push=0.22, drift=(-4, 0, 0), shake=SHAKE(0, 70, 0.2)), props=windows_glow(), hus=5)
S("37_pakrt", 157, "night", [A("pakrt", 6.6, 40.6, 250, "angryTalk", clips=[{"clip": "pointUp", "word": 160}], talk=[157, 162], look=[0, 0.05])],
  C([0.5, 5.0, 36.0], [6.6, 4.6, 40.4], 44, push=0.12, drift=(0.6, 0, 0)), sfx=[snd("click", 4, -6)])
S("38_toa", 163, "lit", [A("pakrt", 6.6, 40.6, 250, "neutralTalk", faces=[(165, "worried")], look=[0, 0.1])],
  C([1.5, 4.8, 33.0], [7.6, 5.6, 40.2], 50, push=0.2), sfx=[snd("riser", 0, -6, lead=1.84)])
S("39_hus7", 0, "lit", [A("pakrt", 6.6, 40.6, 250, "hollowShock", clips=[{"clip": "flinch", "at": 2}], look=[0, 0.08])],
  C([1.2, 4.8, 39.0], [6.6, 4.7, 40.6], 40, push=0.08, shake=SHAKE(0, 30, 0.5)), hus=6)
S("40_bantal", 169, "roomn", [A("pembeli", RM[0] + 3.0, RM[1] + 2.4, 180, "worried", faces=[(175, "hollowShock")], clips=SIT)],
  C([RM[0] + 0.4, 5.6, RM[1] - 4.6], [RM[0] + 3.0, 4.0, RM[1] + 2.0], 46, push=0.15), props=pillow(RM[0] + 3.0, RM[1] + 2.4, 180, 4.45),
  sfx=[snd("crickets", 0, -16, "shot")])
n = lf(177, 184)
S("41_keluar", 177, "lit", [], C([WL[0] - 3, 1.6, WL[1] - 12], [WL[0], 6.0, WL[1]], 54, push=0.1),
  props=well(*WL, glow=0.6), movers=[mover(ghost(0, 0, 180, 1.5, glow=0.25), [{"f": 0, "pos": [WL[0], -12.5, WL[1]]}, {"f": n, "pos": [WL[0], 0, WL[1]], "ease": "smooth"}])],
  sfx=[snd("rumble", 0, -4), snd("riser_fear", 0, -4, lead=7.15)])
S("42_tinggi", 184, "lit", [], C([WL[0] + 4, 0.8, WL[1] - 10], [WL[0], 8.0, WL[1]], 60, push=0.08), props=well(*WL, glow=0.5) + ghost(WL[0], WL[1], 200, 1.5, glow=0.25),
  sfx=[snd("drum_hit", 0, -4)])
HEAD_Y = (7.4 + 1.2) * 1.5
S("43_tanpawajah", 186, "lit", [], C([WL[0] - 1.5, HEAD_Y - 1.0, WL[1] - 11], [WL[0], HEAD_Y - 0.6, WL[1]], 40, push=0.25), props=ghost(WL[0], WL[1], 180, 1.5, glow=0.25),
  sfx=[snd("growl", 2, -8)])

# --- 6. Cici hears it
S("44_cicidengar", 188, "roomn", [A("cici", RM[0] + 3.0, RM[1] + 2.4, 180, "worried", faces=[(191, "blank")], clips=SIT, look=[0, 0.03])],
  C([RM[0] + 2.2, 4.0, RM[1] - 3.0], [RM[0] + 3.0, 3.6, RM[1] + 2.4], 42, push=0.12, drift=(0.6, 0, 0)), sfx=[snd("riser_fear", 0, -10, lead=7.15)])
S("45_cumaaku", 194, "roomn", [A("aku", RM[0] - 1.6, RM[1] + 0.6, 90, "hollowShock", look=[0.04, 0]), A("cici", RM[0] + 3.0, RM[1] + 2.4, 180, "blank", clips=SIT)],
  C([RM[0] - 4.4, 5.6, RM[1] - 4.4], [RM[0] + 0.8, 3.6, RM[1] + 1.4], 48, push=0.15))
S("46_bukamulut", 201, "roomn", [A("cici", RM[0] + 3.0, RM[1] + 2.4, 230, "worried", faces=[(205, "nervous"), (209, "hollowShock")], clips=SIT, look=[-0.04, 0])],
  C([RM[0] + 0.2, 3.6, RM[1] - 0.6], [RM[0] + 3.0, 3.55, RM[1] + 2.4], 38, push=0.15), sfx=[snd("riser", 0, -8, lead=1.84)])
S("47_sadar", 211, "flash", [A("gilang", 1.0, GZ, 180, "laugh", clips=HOLD)], C([8, 9, GZ - 14], [1.0, 2.0, GZ], 46, push=0.12, drift=(-1, 0, 0)),
  props=K.phone(1.0, 3.4, GZ - 1.0, 0), sfx=[snd("wind", 0, -14, "shot")])
S("48_makanan", 220, "lit", [], C([WL[0] - 10, 3.0, WL[1] - 20], [WL[0], 9.0, WL[1]], 56, push=0.12), props=well(*WL, glow=0.6),
  movers=[mover(ghost(0, 0, 200, 1.5, glow=0.3), [{"f": 0, "pos": [WL[0], 0, WL[1]]}, {"f": lf(220, 232), "pos": [WL[0], 0, WL[1]]}])],
  crowds=[crowd([WL[0] - 12, WL[1] - 14, WL[0] + 4, WL[1] - 10], 0, "worried", 9, 10)], sfx=[snd("rumble", lf(220, 230), -6)])
S("49_satukota", 233, "night", [A("aku", RM[0] - 1.6, RM[1] + 0.6, 180, "worried", faces=[(240, "angryFrown")], look=[0, 0.02])],
  C([RM[0] - 1.3, 4.7, RM[1] - 4.8], [RM[0] - 1.6, 4.6, RM[1] + 0.6], 44, push=0.08, drift=(0.6, 0, 0)), sfx=[snd("clock_tick", 0, -10)])
S("50_nenek2", 243, "flash", [A("nenek", -12, 66.2, 90, "eyesClosedTalk", faces=[(247, "dotSmile")], clips=SIT, talk=[243, 247])],
  C([-6.6, 3.9, 69.0], [-12, 3.5, 66.2], 38, push=0.12, drift=(0, 0.1, -0.5)))

# --- 7. the silent town
S("51_tutupmulut", 248, "roomn", [A("aku", RM[0] + 1.2, RM[1] + 1.8, 90, "angryFrown", clips=[{"clip": "reachForward", "word": 254}], look=[0.03, 0]),
                                  A("cici", RM[0] + 3.0, RM[1] + 2.4, 270, "hollowShock", faces=[(257, "worried")], clips=SIT)],
  C([RM[0] + 1.8, 5.0, RM[1] - 4.6], [RM[0] + 2.0, 3.8, RM[1] + 2.0], 44, push=0.15), sfx=[snd("whoosh_short", lf(248, 254), -6)])
n = lf(257, 263)
S("52_keluar", 257, "night", [A("aku", -15.0, 66.0, 90, "angryFrown", clips=WALK, path=[{"u": 0, "pos": [-15.0, 66.0]}, {"u": 1, "pos": [-6.0, 64.0]}]),
                              A("cici", -15.8, 67.4, 90, "worried", clips=WALK, path=[{"u": 0, "pos": [-15.8, 67.4]}, {"u": 1, "pos": [-6.8, 65.4]}])],
  C([-4.0, 4.6, 56.5], [-13.5, 3.4, 66], 50, push=0.0, drift=(4.5, 0, 0), tgt_end=[-5.5, 3.4, 64.5]), props=windows_glow(), sfx=[snd("footsteps", 0, -10, "shot")])
LINE = [("pembeli", 44.6), ("sayur", 45.9), ("pakrt", 47.2), ("aku", 48.5), ("cici", 49.8), ("ibu", 51.1), ("guru", 52.4), ("murid", 53.7), ("nenek", 55.0)]


def line(face="deadpan", over=None):
    return [A(ch, LX, z, 90, (over or {}).get(ch, face), talk=False) for ch, z in LINE]


LCROWD = [crowd([LX - 0.4, 22, LX + 0.4, 43.4], 90, "worried", 16, 11), crowd([LX - 0.4, 56.2, LX + 0.4, 78], 90, "worried", 16, 12)]
S("53_pegangan", 263, "night", line("worried", {"aku": "angryFrown", "cici": "worried"}), C([12, 5.0, 40], [LX, 3.4, 50], 48, push=0.2, drift=(0, 0, 3)),
  crowds=LCROWD, sfx=[snd("footsteps", 0, -14, "shot")])
S("54_satujalan", 272, "night", line("deadpan"), C([30, 34, 22], [LX, 0, 52], 50, push=0.15, drift=(-3, 0, 3)), crowds=LCROWD, props=windows_glow(),
  sfx=[snd("wind", 0, -14, "shot")])
GX = 5.4   # the whisperer stands east of the line, bent over it
n = lf(282, 287)
S("55_membungkuk", 282, "lit", line("deadpan"), C([16, 6.0, 38], [2.0, 5.0, 47.0], 50, push=0.1),
  movers=[mover(ghost(0, 0, 270, 1.3, bend=1.15, glow=0.25), [{"f": 0, "pos": [GX, 0, 44.6]}, {"f": n, "pos": [GX, 0, 47.2], "ease": "smooth"}])],
  crowds=LCROWD, sfx=[snd("riser_fear", 0, -6, lead=7.15), snd("giant_stomp", 6, -12)])
S("56_hus8", 0, "lit", [A("pakrt", LX, 47.2, 90, "deadpan", talk=False)], C([LX + 3.6, 5.6, 43.0], [LX + 0.3, 5.2, 47.2], 44, push=0.1),
  props=ghost(GX, 47.2, 270, 1.3, bend=1.15, glow=0.25), hus=7)
S("57_tigadetik", 288, "lit", [A("aku", LX, 48.5, 90, "deadpan", talk=False), A("cici", LX, 49.8, 90, "deadpan", talk=False)],
  C([LX + 7.6, 4.7, 49.6], [LX, 4.6, 49.1], 40, push=0.07, drift=(0, 0, 0.8)), sfx=[snd("clock_tick", 0, -4)])
S("58_ngulang", 294, "lit", line("deadpan"), C([14, 3.0, 60], [0, 5.0, 50], 50, push=0.12), props=ghost(GX, 49.8, 270, 1.3, bend=1.15, glow=0.25), crowds=LCROWD)
S("59_hus9", 0, "lit", [A("cici", LX, 49.8, 90, "deadpan", talk=False)], C([LX + 3.4, 5.4, 46.2], [LX + 0.4, 5.0, 49.8], 42, push=0.1),
  props=ghost(GX, 49.8, 270, 1.3, bend=1.15, glow=0.2), hus=8)
S("60_mengkerut", 299, "lit", line("deadpan"), C([13, 4.0, 34], [GX, 5.0, 50], 52, push=0.08),
  props=ghost(GX, 50, 270, 1.15, glow=0.25), crowds=LCROWD, sfx=[snd("whoosh_quick", 2, -4), snd("riser_burst", 0, -10)])
S("61_pohon", 301, "lit", line("deadpan"), C([13, 4.0, 32], [GX + 1, 5.5, 52], 54, push=0.06), props=ghost(GX, 50, 270, 1.3, glow=0.25) + W.tree(GX + 3, 56, 1.1, 3),
  crowds=LCROWD, sfx=[snd("pop_b", 0, -4)])
S("62_orang", 303, "lit", [A("pakrt", LX, 47.2, 90, "deadpan", talk=False), A("aku", LX, 48.5, 90, "deadpan", talk=False)],
  C([12, 4.2, 44], [1.5, 3.4, 48.5], 46, push=0.08), props=ghost(GX - 2, 48.5, 270, 0.6, glow=0.25), sfx=[snd("pop_c", 0, -4)])
S("63_ember", 305, "lit", [], C([5.2, 2.2, 44.0], [3.4, 0.8, 48.5], 44, push=0.12), props=ghost(3.0, 48.5, 270, 0.13, glow=0.3) + bucket(3.0, 47.2),
  sfx=[snd("pop_soft", 0, -4)])
n = lf(307, 313)
S("64_merangkak", 307, "lit", [], C([WL[0] - 4, 1.8, WL[1] - 7], [WL[0], 0.6, WL[1] - 1], 46, push=0.12), props=well(*WL, glow=0.5),
  movers=[mover(ghost(0, 0, 20, 0.13, glow=0.3), [{"f": 0, "pos": [WL[0] - 2.4, 0, WL[1] - 4.5]}, {"f": int(n * 0.75), "pos": [WL[0] - 0.4, 1.3, WL[1] - 0.6]},
                                                 {"f": n, "pos": [WL[0], -1.0, WL[1]], "ease": "smooth"}], {"period": 6, "lift": 0.08, "sway": 6})],
  sfx=[snd("squeak", 4, -10)])
S("65_plung", 313, "lit", [], C([WL[0] - 0.6, 4.0, WL[1] - 2.0], [WL[0], 0.5, WL[1]], 44, push=0.3), props=well(*WL), sfx=[snd("splash", 0, 0)])

# --- 8. coda
S("66_semen", 314, "day", [A("pakrt", WL[0] + 3.2, WL[1] - 1.0, 250, "smug", look=[-0.02, -0.04])],
  C([WL[0] - 5, 4.4, WL[1] - 8], [WL[0] + 0.6, 1.8, WL[1]], 46, push=0.2, drift=(0.8, 0, 0)), props=well(*WL, capped=True), sfx=[snd("birds", 0, -12, "shot"), snd("transition", 0, -6)])
S("67_tiapmalam", 319, "night", line("deadpan", {"aku": "dotSmile"}), C([24, 18, 30], [LX, 1.5, 52], 50, push=0.15, drift=(-2, 0, 2)), crowds=LCROWD,
  props=windows_glow(), sfx=[snd("clock_tick", lf(319, 322), -6)])
S("68_abaaba", 329, "night", [A("aku", LX, 48.5, 90, "smug", clips=[{"clip": "pointUp", "word": 331}], look=[0.03, 0.02]), A("cici", LX, 49.8, 90, "happyArcs")],
  C([LX + 7.8, 4.8, 47.6], [LX, 4.6, 48.9], 42, push=0.08, drift=(0, 0, 0.8)), sfx=[snd("bell_pop", lf(329, 331), -6)])
S("69_patung", 333, "day", [A("murid", X - 1.4, 50.5, 90, "laugh", talk=[333, 337]), A("aku", X + 0.6, 50.5, 270, "deadpan", faces=[(338, "dotSmile")])],
  C([X - 0.4, 4.8, 42.0], [X - 0.4, 4.0, 50.5], 46, push=0.15, drift=(0.6, 0, 0)), crowds=[crowd([X - 6, 54, X + 4, 58], 180, "happy", 6, 13)])
S("70_barengaku", 338, "night", line("deadpan", {"aku": "dotSmile"}), C([10, 4.6, 42], [LX, 3.8, 49], 46, push=0.15, drift=(0, 0, 2)), crowds=LCROWD)
S("71_tengahmalam", 346, "roomn", [A("aku", RM[0] - 1.6, RM[1] + 1.0, 180, "worried", faces=[(352, "blank")], look=[0, 0.02])],
  C([RM[0] - 1.3, 4.7, RM[1] - 4.8], [RM[0] - 1.8, 4.4, RM[1] + 2.0], 46, push=0.1),
  props=K.long_arm((RM[0] - 2.4, 9.5, RM[1] + 8), (RM[0] - 2.4, 4.6, RM[1] + 5.6), 0.7), sfx=[snd("riser_fear", 0, -8, lead=7.15)])
S("72_tigadetik", 355, "lit", [], C([WL[0] - 2.5, 3.0, WL[1] - 4.5], [WL[0], 1.4, WL[1]], 44, push=0.3), props=well(*WL, capped=True), sfx=[snd("clock_tick", 0, -6)])
S("73_hus10", 0, "lit", [], C([WL[0] - 0.4, 3.0, WL[1] - 1.6], [WL[0], 1.4, WL[1]], 40, push=0.25, shake=SHAKE(0, 40, 0.3)),
  props=well(*WL, capped=True) + [W.item("box", (WL[0] + 0.3, 1.53, WL[1] - 0.2), (1.4, 0.02, 0.06), "#1a1a1e", rotY=30)], hus=9)

story = {"audio": "audio/hus-menular.wav", "names": ["Gilang", "Cici", "Nenek", "Patung", "Pak", "RT"], "sfx": ["Glek", "Plung"], "endHoldFrames": 32,
         "width": 1080, "height": 1920, "soundWords": [{"afterWord": a, "text": "HUS HUS"} for a in HUS_AFTER], "shots": SHOTS}
for _sh in SHOTS:
    if _sh["id"] in ("22_pasar", "33_suatumalam"):
        _sh.setdefault("sfx", []).append({"type": "transition", "at": 0, "gain": -6})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"))
json.dump([{"t": t, "type": k, "gain": g} for t, k, g in zip(HUS_TIMES, HUS_KIND, HUS_GAIN)], open(os.path.join(HERE, "hus_sounds.json"), "w"))

# beat table
starts = [0.0] + [SW_T[s["cueSound"]] if "cueSound" in s else WT[s["cue"]] for s in SHOTS[1:]]
rows = ["| # | shot | at | words |", "|---|---|---|---|"]
for i, s in enumerate(SHOTS):
    t0, t1 = starts[i], starts[i + 1] if i + 1 < len(starts) else WD["speech_end"]
    text = "HUS HUS" if "cueSound" in s else " ".join(w["w"] for w in WORDS if t0 - 0.01 <= w["t"] < t1 - 0.01)
    rows.append(f"| {i + 1} | {s['id']} | {t0:.1f} s | {text} |")
open(os.path.join(HERE, "beats.md"), "w", encoding="utf-8").write("# Hus Hus Itu Menular: beats\n\n" + "\n".join(rows) + "\n")
print(len(SHOTS), "shots")
