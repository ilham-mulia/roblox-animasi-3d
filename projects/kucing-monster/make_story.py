"""'Monster Takut Pada Kucing' - story generator (stage 5). House style: projects/studi-gaya/world2.py town, the
creatures in world.py, portrait 1080 x 1920. One line per shot; cues are word indices of words.json.
usage: .venv/Scripts/python projects/kucing-monster/make_story.py"""
import json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as K
W = K.W

WORDS = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8-sig"))["words"]
WT = [w["t"] for w in WORDS]
F30 = lambda t: round(t * 30)


def lf(cue, word):
    """local frame of `word` in a shot that starts on `cue`"""
    return F30(WT[word]) - F30(WT[cue])


# ------------------------------------------------------------------ looks
SKY = {"top": "#6fa8e8", "horizon": "#cfe4f7", "gradientHeight": 0.45, "haze": "#e6f0fa", "hazeHeight": 0.05, "cloudLight": "#ffffff",
       "cloudDark": "#c8d6ea", "cloudCover": 0.12, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": SKY, "fog": {"color": "#d8e6f6", "density": 0.0018},
       "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#a8a294", "intensity": 0.92}, "key": {"color": "#fff6ea", "intensity": 2.35, "from": [-0.55, 0.8, 0.55], "shadow": True}}}
MORNING = {"sky": dict(SKY, horizon="#f2dcc4", haze="#f4e4d0"), "fog": {"color": "#efe2d2", "density": 0.0024},
           "lights": {"hemi": {"sky": "#f0e4d8", "ground": "#a89a88", "intensity": 0.9}, "key": {"color": "#ffe6c8", "intensity": 2.2, "from": [0.6, 0.45, 0.6], "shadow": True}}}
DUSK = {"sky": {"top": "#5f4f8e", "horizon": "#f0a888", "gradientHeight": 0.55, "haze": "#eab0a0", "hazeHeight": 0.06, "cloudLight": "#f6c8b8",
                "cloudDark": "#7f5478", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#c8a0a8", "density": 0.003},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a3a40", "intensity": 1.0}, "key": {"color": "#ffc4a0", "intensity": 2.3, "from": [0.5, 0.4, 0.75], "shadow": True}}}
NSKY = {"top": "#0c1230", "horizon": "#2c3a6a", "gradientHeight": 0.5, "haze": "#3a4a7a", "hazeHeight": 0.05, "cloudLight": "#5a6a9a",
        "cloudDark": "#1a2244", "cloudCover": 0.2, "cloudScale": 1.3, "cloudSeed": 8}
NPOST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.4, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1},
         "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0.02], "gain": [0.97, 0.98, 1.02], "gamma": 1, "vignette": 0}}
NIGHT = {"sky": NSKY, "post": NPOST, "fog": {"color": "#1c2240", "density": 0.006},
         "lights": {"hemi": {"sky": "#7a86b8", "ground": "#2a2830", "intensity": 1.5}, "key": {"color": "#dce4ff", "intensity": 2.4, "from": [0.35, 0.6, 0.8], "shadow": True}}}
NIGHTLIT = dict(NIGHT, lights={"hemi": {"sky": "#8a96c8", "ground": "#3a3640", "intensity": 1.7}, "key": {"color": "#e4e8ff", "intensity": 3.0, "from": [0.5, 0.55, -0.7], "shadow": True}})
FLASH = {"sky": DUSK["sky"], "fog": {"color": "#d8b8c0", "density": 0.004},   # Nenek's words remembered: warm and soft
         "post": {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.5, "radius": 0.9, "threshold": 0.8}, "ao": {"radius": 1.2, "intensity": 0.8},
                  "grade": {"saturation": 0.8, "contrast": 0.95, "lift": [0.03, 0.02, 0.03], "gain": [1.02, 0.98, 0.95], "gamma": 1, "vignette": 0.3}},
         "lights": {"hemi": {"sky": "#e8c8c8", "ground": "#6a5050", "intensity": 1.1}, "key": {"color": "#ffd8b8", "intensity": 2.0, "from": [0.4, 0.5, 0.8], "shadow": True}}}
GROUND = {"houses": {"count": 0}, "ground": {"dark": "#4f9a34", "light": "#6ab84a", "straw": "#8ac860", "strawCount": 0, "repeat": 60}}
LOOK = {"day": ("DAY_SUN", DAY), "morning": ("DAY_SUN", MORNING), "dusk": ("DUSK_MAGENTA", DUSK), "night": ("NIGHT_EMBER", NIGHT),
        "lit": ("NIGHT_EMBER", NIGHTLIT), "flash": ("DUSK_MAGENTA", FLASH)}

# ------------------------------------------------------------------ the town
FZ = 104
TOWN = (W.town() + K.fence(-66, -6, FZ) + K.fence(6, 66, FZ) + K.gate(FZ) + K.forest(-80, 80, FZ + 6, FZ + 50, 45)
        + K.bridge(33, 70) + K.cart(-5.5, 20, 90) + W.bench(-9.6, 46, 90) + W.car(4.5, 58, 0, "#3a7ad8"))  # the car Moci hides under
ROOF_CATS = []
for k, (x, z, coat) in enumerate(((-22, 22, "black"), (22, 44, "orange"), (-22, 66, "calico"), (22, 66, "tabby"), (-22, 88, "orange"), (22, 22, "calico"))):
    ROOF_CATS += K.cat(x, z, 90 if x < 0 else 270, 1.6, 8.6, coat)
TOWN += ROOF_CATS


def cull(items, c, R):
    out = []
    for it in items:
        p, s = it["pos"], it["size"]
        if max(s) > 40 or (p[0] - c[0]) ** 2 + (p[2] - c[2]) ** 2 < R * R:
            out.append(it)
    return out


# ------------------------------------------------------------------ helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=None, talk=None, look=None, path=None, blink=None):
    a = {"character": ch, "pos": [x, z], "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} if isinstance(w, int) and w >= 0 else {"f": -w, "v": v} for w, v in faces],
         "clips": clips or [{"clip": "idle", "at": -30}]}
    if yaw is not None:
        a["yaw"] = yaw
    if talk is not None:
        a["talk"] = talk
    if look:
        a["look"] = look
    if path:
        a["path"] = path
    if blink is not None:
        a["blink"] = blink
    return a


HOLD = [{"clip": "hold", "at": -10}]
CROUCH = [{"clip": "crouchLook", "at": -10}]
RUN = [{"clip": "runLeaning", "at": -100}]
WALK = [{"clip": "walk", "at": -100}]


def C(pos, tgt, fov=46, push=0.2, drift=(0, 0, 0), tgt_end=None, shake=None, ease="easeOutSine"):
    p1 = [pos[i] + (tgt[i] - pos[i]) * push + drift[i] for i in range(3)]
    c = {"fov": fov, "keys": [{"u": 0, "pos": list(pos), "target": list(tgt)}, {"u": 1, "pos": p1, "target": list(tgt_end or tgt), "ease": ease}]}
    if shake:
        c["shake"] = shake
    return c


def mover(items, keys, step=None):
    fx = {"type": "props", "items": items, "keys": keys}
    if step:
        fx["step"] = step
    return fx


def eyes_fx(count=0):
    return []


SHOTS = []


def S(id_, cue, look, actors, cam, props=(), movers=(), crowds=(), sfx=(), shadow=None):
    lk, ov = LOOK[look]
    tgt = cam["keys"][0]["target"]; pos = cam["keys"][0]["pos"]
    c = ((pos[0] + tgt[0]) / 2, 0, (pos[2] + tgt[2]) / 2)
    R = 85 if look in ("night", "lit") else 130
    sh = {"id": id_, "cue": cue, "set": "nightField", "setParams": GROUND, "look": lk, "lookOverrides": ov,
          "actors": actors, "crowds": list(crowds), "vfx": [{"type": "props", "items": cull(TOWN, c, R) + list(props)}] + list(movers),
          "shadow": shadow or {"focus": [tgt[0], 0, tgt[2]], "extent": 45}, "camera": cam, "motionBlur": "off"}
    if sfx:
        sh["sfx"] = list(sfx)
    SHOTS.append(sh)


def snd(type_, at=0, gain=0, dur=None, lead=None, word=None):
    d = {"type": type_, "gain": gain}
    if word is not None:
        d["word"] = word
    else:
        d["at"] = at
    if dur is not None:
        d["dur"] = dur
    if lead is not None:
        d["lead"] = lead
    return d


def kids(area, facing, mood="calm", count=7, seed=3, walk=0.0):
    c = {"palette": "water", "count": count, "area": area, "facing": facing, "mood": mood, "seed": seed}
    if walk:
        c["walk"] = walk
    return c


def cats_ring(cx, cz, n, r0, r1, seed, arc=(-75, 75), glow=1.2, base_yaw=0, stand=0.3, s=(0.85, 1.05)):
    """cats in an arc around (cx, cz), all turned to look at it"""
    R, it = random.Random(seed), []
    for _ in range(n):
        a = math.radians(base_yaw + R.uniform(*arc)); rad = R.uniform(r0, r1)
        x, z = cx + math.sin(a) * rad, cz + math.cos(a) * rad
        yaw = math.degrees(math.atan2(cx - x, cz - z))
        it += K.cat(x, z, yaw, R.uniform(*s), 0, R.choice(["calico", "orange", "tabby", "black", "tabby"]),
                    "stand" if R.random() < stand else "sit", "wide", glow, fat=R.choice([1, 1, 1.2]))
    return it


def moci(pose="stand", eyes="open", glow=0.0, yaw=0, **kw):
    return K.cat(0, 0, yaw, 0.75, 0, "tabby", pose, eyes, glow, **kw)


# ------------------------------------------------------------------ places
PHONE_FLAT = [W.item("box", (1.4, 0.16, 95.9), (0.42, 0.06, 0.78), "#1a1a1e"), W.item("box", (1.4, 0.195, 95.88), (0.34, 0.01, 0.64), "#6ab0ff", glow=1.6),
              W.item("sphere", (1.5, 0.21, 95.62), (0.035, 0.035, 0.035), "#ff3a3a", glow=3)]
X = 7.0           # east pavement
Z = 62            # the night street of the reveal
PX, PZ = 52, 46   # the park plaza, south of the fountain
MOCI_HELD = lambda x, z, yaw, **kw: K.carried(x, z, yaw, "tabby", 0.72, **kw)

# ================================================================== the shots
# --- 1. the law
S("01_kota", 0, "day", [], C([70, 52, -40], [2, 0, 60], 50, push=0.22, drift=(-6, -4, 6)), sfx=[snd("birds", 0, -8, "shot"), snd("whoosh_air", 0, -8)])
S("02_pagar", 7, "day", [], C([0.5, 3.2, 88], [0, 3.0, FZ + 20], 48, push=0.3), props=K.eyes_in_dark(0, FZ + 22, 10, 5, (1.2, 4.5), (14, 10)),
  sfx=[snd("wind", 0, -10, "shot"), snd("growl", 20, -8)])
S("03_semua", 13, "day", [A("dita", X - 0.8, 40, 180, "happyArcs", clips=HOLD, path=[{"u": 0, "pos": [X - 0.8, 40]}, {"u": 1, "pos": [X - 0.8, 37]}], blink=True),
                          A("budi", X + 1.4, 45, 180, "bigHappy", clips=HOLD)],
  C([X - 1.8, 4.6, 29.0], [X + 0.2, 3.6, 41], 46, push=0.15, drift=(0.8, 0, 0)),
  props=K.carried(X + 1.4, 45, 180, "orange") + K.cat(X - 2.6, 44, 160, 1.0, 0, "calico") + K.cat(X + 2.8, 41.5, 200, 1.0, 0, "black"),
  movers=[mover(K.carried(0, 0, 180, "calico"), [{"f": 0, "pos": [X - 0.8, 0, 40]}, {"f": 57, "pos": [X - 0.8, 0, 37]}])],
  crowds=[kids([-4, 50, 4, 70], 180, "calm", 10, 2, 0.5)], sfx=[snd("meow", 8, -6)])
S("04_bakso", 18, "day", [A("bakso", 4.6, 24, 270, "bigHappy", faces=[(21, "happyArcs")], clips=WALK, path=[{"u": 0, "pos": [4.6, 24]}, {"u": 1, "pos": [1.6, 24]}])],
  C([-6.5, 3.8, 32.5], [1.2, 2.8, 24], 46, push=0.18, drift=(0, 0, -0.8)),
  movers=[mover(K.cart(0, 0, 0, "orange"), [{"f": 0, "pos": [1.3, 0, 24]}, {"f": 65, "pos": [-1.7, 0, 24]}])],
  sfx=[snd("meow", 20, -4), snd("bell_pop", 2, -10)])
S("05_satpam", 24, "day", [A("satpam", 7.5, 96, 180, "happyArcs", faces=[(28, "bigHappy")], clips=HOLD)],
  C([4.5, 3.6, 87], [7.5, 3.4, 96], 44, push=0.25, drift=(0.6, 0, 0)),
  props=K.carried(7.5, 96, 180, "black") + K.cat(5.6, 95.0, 160, 1.0, 0, "orange") + K.cat(9.4, 95.2, 200, 1.0, 0, "tabby"),
  sfx=[snd("pop_b", lf(24, 27)), snd("pop_c", lf(24, 28) + 6), snd("pop_soft_in", lf(24, 29))])
S("06_aturan", 30, "dusk", [], C([1.0, 2.6, 92], [0, 3.6, FZ], 50, push=0.35), props=K.eyes_in_dark(0, FZ + 16, 6, 8, (1.5, 3.5), (10, 6)),
  sfx=[snd("riser_fear", 0, -6, lead=7.15), snd("crickets", 0, -12, "shot")])
S("07_wajib", 33, "night", [A("satpam", -1.8, 70, 180, "worried", clips=HOLD), A("bakso", 2.2, 72.5, 180, "worried", clips=HOLD)],
  C([0.6, 3.8, 58], [0.4, 3.0, 71], 48, push=0.25, drift=(-0.8, 0, 0)),
  props=K.carried(-1.8, 70, 180, "black", glow=1.0) + K.carried(2.2, 72.5, 180, "orange", glow=1.0), sfx=[snd("crickets", 0, -12, "shot"), snd("kitten_mew", 30, -8)])

# --- 2. the proof: Bimo
S("08_bimo", 38, "night", [A("bimo", 2.0, 90, 180, "smug", faces=[(43, "bigHappy")], clips=HOLD, look=[0, 0.03])],
  C([1.2, 4.3, 85.2], [2.0, 4.2, 90], 44, push=0.18, drift=(0.6, 0, 0)), props=K.phone(2.0, 3.4, 89.0, 0), sfx=[snd("click", 4, -4), snd("crickets", 0, -12, "shot")])
S("09_jalan", 45, "night", [A("bimo", 1.0, 92, 0, "bigHappy", clips=WALK, path=[{"u": 0, "pos": [1.0, 92]}, {"u": 1, "pos": [1.6, 97.5]}])],
  C([4.5, 4.5, 84], [1.0, 3.6, 99], 50, push=0.15, drift=(-1.5, 0, 0)),
  props=cats_ring(1.0, 92, 7, 6, 9, 21, (-160, -60), 1.4) + cats_ring(1.0, 92, 5, 6, 9, 22, (60, 160), 1.4),
  sfx=[snd("footsteps", 0, -10, "shot"), snd("crickets", 0, -12, "shot")])
S("10_tuhkan", 50, "night", [A("bimo", 1.6, 97.5, 180, "smug", faces=[(52, "bigHappy")], clips=HOLD, talk=[50, 54])],
  C([1.0, 4.4, 92.6], [1.6, 4.3, 97.5], 44, push=0.12, drift=(0.8, 0, 0)), props=K.phone(1.6, 3.4, 96.5, 0), sfx=[snd("crickets", 0, -12, "shot")])
S("11_tangan", 55, "lit", [A("bimo", 1.6, 97.5, 180, "smug", faces=[(58, "blank")], clips=HOLD)],
  C([5.0, 2.6, 88], [1.0, 6.4, 101], 54, push=0.15),
  props=K.phone(1.6, 3.4, 96.5, 0),
  movers=[mover(K.long_arm((-4.0, 8.5, FZ + 5), (2.0, 6.4, 97.4)), [{"f": 0, "pos": [0, -7, 4]}, {"f": lf(55, 58), "pos": [0, -3, 2]}, {"f": lf(55, 61) + 10, "pos": [0, 0, 0], "ease": "smooth"}])],
  sfx=[snd("riser_fear", 0, -4, lead=7.15), snd("growl", lf(55, 57), -4)])
S("12_jerit", 59, "lit", [A("bimo", 1.6, 97.5, 180, "hollowShock", faces=[(61, "scream")], clips=[{"clip": "flinch", "at": 0}], look=[0, -0.05])],
  C([2.6, 4.6, 92.5], [1.6, 5.4, 97.5], 46, push=0.1, shake=[{"f0": 4, "f1": 30, "ampDeg": [0.5, 0.4], "mode": "random", "decay": 0.9}]),
  props=K.long_arm((-4.0, 8.5, FZ + 5), (1.9, 6.6, 97.5)), sfx=[snd("scream_short", lf(59, 61), -3), snd("whoosh_quick", lf(59, 61) + 8, -2)])
S("13_hp", 62, "morning", [A("satpam", -0.4, 99.0, 170, "worried", faces=[(65, "hollowShock")], look=[0, -0.06]), A("polisi", 3.2, 99.4, 200, "hollowShock", faces=[(66, "worried")], look=[0, -0.06])],
  C([1.4, 2.8, 90.5], [1.4, 2.2, 98.0], 58, push=0.15), props=PHONE_FLAT,
  sfx=[snd("birds", 0, -12, "shot"), snd("riser", 0, -10, lead=1.84)])
S("14_rekam", 68, "morning", [], C([1.4, 1.5, 94.4], [1.4, 0.05, 95.9], 44, push=0.3),
  props=PHONE_FLAT, sfx=[snd("camera_shutter", 2, -6)])

# --- 3. the count, the stare, Nenek's saying
ROW = [K.cat(PX - 8 + k * 1.3, PZ + (k % 2) * 0.4, 180, 0.9, 0, ["calico", "orange", "tabby", "black"][k % 4], eyes="open") for k in range(13)]
ROW = [i for c in ROW for i in c]
S("15_wali", 70, "dusk", [A("pakwali", PX - 10.0, PZ - 1.0, 140, "neutralTalk", faces=[(73, "smug")], clips=[{"clip": "pointUp", "word": 72}], talk=False)],
  C([PX - 5.5, 4.0, PZ - 9.5], [PX - 8.6, 2.8, PZ], 48, push=0.2, drift=(1.2, 0, 0)), props=ROW, sfx=[snd("click", lf(70, 72)), snd("click", lf(70, 73) + 4)])
GRID = []
for r in range(5):
    for c in range(12):
        GRID += K.cat(PX - 9 + c * 1.6, PZ - 4 - r * 1.8, 0 + (c * 7 % 11) - 5, 0.9, 0, ["calico", "orange", "tabby", "black", "tabby"][(r + c) % 5])
S("16_seratus", 76, "dusk", [A("pakwali", PX - 11, PZ - 2, 90, "smug")], C([PX + 2, 12, PZ + 14], [PX - 0.5, 0, PZ - 7], 48, push=0.15, drift=(-2, 0, 0)),
  props=GRID, sfx=[snd("pop_soft", 2, -4), snd("bell_pop", lf(76, 77), -6)])
CORNER = (-17.0, 33.0)   # the empty gap between two houses on the west side
CORNER_CATS = []
for k in range(9):
    cx, cz = -7.0 - (k % 3) * 1.4 - (k // 3) * 0.5, 31.2 + (k // 3) * 1.3 + (k % 2) * 0.3
    CORNER_CATS += K.cat(cx, cz, math.degrees(math.atan2(CORNER[0] - cx, CORNER[1] - cz)), 1.0, 0, ["calico", "orange", "tabby", "black"][k % 4])
S("17_pojok", 78, "dusk", [], C([-2.4, 2.2, 34.0], [-17.0, 1.4, 33], 46, push=0.3),
  props=CORNER_CATS, sfx=[snd("riser_fear", 0, -8, lead=7.15), snd("wind", 0, -14, "shot")])
S("18_nenek", 84, "day", [A("nenek", -9.6, 46.2, 90, "dotSmile", faces=[(87, "neutralTalk")], clips=[{"clip": "sit", "at": -10}], look=[0.02, 0])],
  C([-1.8, 3.8, 52.0], [-9.4, 2.9, 46.6], 44, push=0.2, drift=(0, 0, -1)), props=K.cat(-9.6, 47.9, 90, 0.95, 0, "calico", eyes="closed"),
  sfx=[snd("birds", 0, -14, "shot")])
S("19_kalau", 89, "flash", [A("nenek", -9.6, 46.2, 90, "eyesClosedTalk", faces=[(92, "dotSmile")], clips=[{"clip": "sit", "at": -10}], talk=[89, 94])],
  C([-4.6, 3.9, 48.6], [-9.6, 3.5, 46.2], 40, push=0.15, drift=(0, 0.1, -0.6)), sfx=[snd("wind", 0, -16, "shot")])
S("20_kosong", 95, "flash", [], C([-3.6, 1.4, 48.6], [-11.5, 1.2, 40.6], 44, push=0.15),
  props=K.cat(-8.0, 44.0, -135, 0.95, 0, "calico", eyes="wide", glow=0.6), sfx=[snd("riser_fear", 0, -10, lead=7.15)])

# --- 4. the narrator and Moci
S("21_moci", 99, "day", [A("aku", X, 42, 180, "bigHappy", faces=[(101, "happyArcs")], clips=HOLD, look=[0, 0.04])],
  C([X - 1.0, 4.5, 34.6], [X, 4.0, 42], 44, push=0.2, drift=(0.6, 0, 0)), props=MOCI_HELD(X, 42, 180), sfx=[snd("kitten_mew", 14, -4)])
f = lf(102, 105)
S("22_kabur", 102, "day", [A("aku", X, 42, 180, "bigHappy", faces=[(-6, "hollowShock")], clips=[{"clip": "hold", "at": -20}, {"clip": "reachForward", "at": 8}])],
  C([X + 1.2, 2.6, 32.5], [X - 1.2, 1.7, 40.0], 56, push=0.15, drift=(-0.8, 0, 0)),
  movers=[mover(moci(yaw=200), [{"f": 0, "pos": [X - 0.35, 2.75, 41.0]}, {"f": 6, "pos": [X - 1.0, 1.0, 39.8]}, {"f": 9, "pos": [X - 1.3, 0, 39.2]},
                                {"f": f, "pos": [X - 4.0, 0, 34.0]}], {"period": 6, "lift": 0.25, "sway": 4})],
  sfx=[snd("whoosh_quick", 4, -4), snd("squeak", 6, -8)])
S("23_ngejar", 105, "day", [A("aku", X - 1.0, 66, 0, "worried", faces=[(108, "angryTalk")], clips=RUN, path=[{"u": 0, "pos": [X - 1.0, 66]}, {"u": 1, "pos": [X - 1.2, 74]}])],
  C([X - 4.5, 3.8, 83.0], [X - 1.0, 3.0, 68], 56, push=0.2, tgt_end=[X - 1.2, 2.8, 75]),
  movers=[mover(moci(yaw=0), [{"f": 0, "pos": [X - 1.4, 0, 70]}, {"f": lf(105, 111), "pos": [X - 1.6, 0, 79]}], {"period": 6, "lift": 0.25, "sway": 4})],
  sfx=[snd("footsteps", 0, -6, "shot"), snd("whoosh_air", 0, -8)])
S("24_kolong_mobil", 111, "day", [A("aku", 11.0, 58.8, 270, "worried", clips=CROUCH, look=[0, -0.02])],
  C([5.2, 0.45, 59.2], [11.0, 2.8, 58.8], 54, push=0.15), props=K.cat(7.8, 58.6, 270, 0.75, 0, "tabby", "stand"), sfx=[snd("pop_soft", 2, -6)])
S("25_kolong_meja", 114, "day", [A("aku", 60, 21.5, 180, "worried", clips=CROUCH, look=[0, -0.02])],
  C([60.4, 0.6, 15.4], [60.0, 2.8, 21.5], 54, push=0.12), props=K.cat(60.9, 17.6, 180, 0.75, 0, "tabby", "stand"), sfx=[snd("pop_b", 2, -6)])
S("26_kolong_jembatan", 116, "day", [A("aku", 39.4, 71.0, 270, "worried", clips=CROUCH, look=[0, -0.02])],
  C([33.4, 0.8, 70.6], [39.4, 2.8, 71.0], 54, push=0.12), props=K.cat(36.0, 70.4, 270, 0.75, 0, "tabby", "stand"), sfx=[snd("pop_c", 2, -6)])
n = lf(118, 128)
S("27_hafal", 118, "day", [A("aku", X + 1.4, 43.4, 250, "smug", faces=[(124, "bigHappy")], look=[-0.03, 0.03])],
  C([X - 7.5, 4.0, 48.5], [X + 0.4, 2.6, 42.8], 50, push=0.18, drift=(0.8, 0, 0)),
  movers=[mover(K.cat(0, 0, 270, 1.0, 0, "orange", "stand"), [{"f": 0, "pos": [X - 1.0, 0, 41.5]}, {"f": n, "pos": [X - 6.5, 0, 41.5]}], {"period": 10, "lift": 0.12, "sway": 6}),
          mover(K.cat(0, 0, 270, 1.0, 0, "calico", "stand"), [{"f": 0, "pos": [X + 1.5, 0, 40.0]}, {"f": n, "pos": [X - 3.5, 0, 40.0]}], {"period": 8, "lift": 0.18, "sway": 10}),
          mover(K.cat(0, 0, 270, 1.0, 0, "black", "stand"), [{"f": 0, "pos": [X + 4.5, 0, 42.0]}, {"f": n, "pos": [X - 1.0, 0, 42.0]}], {"period": 14, "lift": 0.08, "sway": 3})],
  sfx=[snd("pop_b", lf(118, 121)), snd("pop_c", lf(118, 124)), snd("pop_soft_in", lf(118, 126))])
S("28_anakkolong", 128, "day", [A("aku", X + 0.6, 45, 180, "worried", look=[0, 0.02])],
  C([X + 2.6, 5.4, 53.0], [X - 0.5, 3.0, 36], 48, push=0.15),
  crowds=[kids([X - 5, 33, X + 4, 37], 0, "cheer", 8, 4)], props=[], sfx=[snd("crowd_murmur", 0, -12)])
S("29_rio", 133, "day", [A("rio", X - 0.5, 36, 0, "smug", faces=[(136, "laugh")], clips=HOLD, look=[0.02, 0])],
  C([X + 1.0, 4.5, 43.5], [X - 0.4, 3.7, 36], 44, push=0.2, drift=(-0.5, 0, 0)), props=K.carried(X - 0.5, 36, 0, "orange", 0.85, fat=1.6),
  crowds=[kids([X - 6, 31, X + 4, 34], 0, "cheer", 6, 5)], sfx=[snd("pop_soft", lf(133, 138), -4)])

# --- 5. the 101st cat
S("30_seratussatu", 140, "night", [A("pakwali", PX - 10.0, PZ - 1.0, 140, "neutralTalk", faces=[(145, "blank")], look=[0.05, 0])],
  C([PX - 5.5, 3.8, PZ - 9.5], [PX - 8.6, 2.8, PZ], 46, push=0.1, tgt_end=[PX + 7.5, 1.0, PZ + 0.4], ease="easeInOutQuad"),
  props=ROW + K.si_putih(PX + 8.2, PZ + 0.4, 180, 1.0, glow=0.9), sfx=[snd("riser", 0, -6, lead=1.84), snd("pop_soft", lf(140, 146), -2)])
S("31_putih", 147, "lit", [], C([PX + 7.5, 1.4, PZ - 3.4], [PX + 8.2, 1.15, PZ + 0.4], 42, push=0.25, drift=(0.3, 0, 0)),
  props=K.si_putih(PX + 8.2, PZ + 0.4, 170, 1.0, glow=0.9), sfx=[snd("purr", 0, -12, "shot")])
S("32_kalem", 152, "lit", [A("dita", PX + 6.6, PZ + 1.8, 150, "bigHappy", look=[0.03, -0.05]), A("budi", PX + 9.8, PZ + 1.8, 210, "happyArcs", look=[-0.03, -0.05])],
  C([PX + 8.4, 3.6, PZ - 7.5], [PX + 8.2, 2.0, PZ + 0.8], 46, push=0.18), props=K.si_putih(PX + 8.2, PZ + 0.4, 180, 1.0, glow=0.9),
  sfx=[snd("purr", 0, -12, "shot")])
S("33_rebutan", 156, "lit", [A("dita", PX + 8.2, PZ + 1.0, 180, "bigHappy", clips=HOLD), A("budi", PX + 10.2, PZ + 1.6, 210, "angryTalk", look=[-0.04, 0.03])],
  C([PX + 7.0, 4.5, PZ - 6.6], [PX + 8.6, 3.7, PZ + 1.0], 46, push=0.2, drift=(0.8, 0, 0)),
  props=K.si_putih(PX + 8.2, PZ + 0.0, 180, 0.72, 2.75, glow=0.9), crowds=[kids([PX + 3, PZ + 3, PX + 13, PZ + 6], 180, "cheer", 6, 6)], sfx=[snd("crowd_murmur", 0, -10, "shot")])
S("34_gendong", 160, "night", [A("dita", 0.6, 72, 180, "happyArcs", clips=[{"clip": "hold", "at": -20}, {"clip": "walk", "at": -100}],
                               path=[{"u": 0, "pos": [0.6, 72]}, {"u": 1, "pos": [0.8, 67]}])],
  C([1.8, 4.2, 58.5], [0.6, 3.4, 70], 48, push=0.12),
  movers=[mover(K.si_putih(0, 0, 180, 0.72, 2.75, glow=1.4), [{"f": 0, "pos": [0.6, 0, 71.0]}, {"f": lf(160, 167), "pos": [0.8, 0, 66.0]}])],
  sfx=[snd("footsteps", 0, -12, "shot"), snd("crickets", 0, -12, "shot")])
S("35_nggakpulang", 167, "night", [], C([0.8, 1.3, 68.4], [1.0, 0.1, 71.5], 46, push=0.3), props=K.sandals(0.4, 71.5, 1, 7),
  sfx=[snd("riser_fear", 0, -8, lead=7.15), snd("crickets", 0, -12, "shot")])
GATE_CATS = [i for k in range(7) for i in K.cat(-4.5 + k * 1.5, FZ - 2.2, 180, 0.95, 0, ["calico", "orange", "tabby", "black"][k % 4], eyes="open", glow=1.2)]
S("36_gerbang", 169, "night", [A("satpam", 4.4, 100.5, 210, "angryTalk", look=[-0.03, -0.03])],
  C([0.0, 3.8, 90.5], [3.0, 2.6, FZ - 2], 48, push=0.2, drift=(-0.8, 0, 0)), props=GATE_CATS, sfx=[snd("pop_b", 6), snd("pop_c", 14), snd("pop_soft_in", 22)])
S("37_hilang1", 175, "morning", [], C([-1.0, 1.8, 97], [0, 0.2, 101.5], 46, push=0.25), props=K.sandals(0, 101.5, 2, 11), sfx=[snd("drum_hit", 0, -6)])
S("38_dua", 177, "day", [A("pakwali", PX - 2, PZ - 3, 0, "angryTalk", faces=[(181, "neutralTalk")], clips=HOLD, talk=[177, 182])],
  C([PX - 0.8, 4.7, PZ + 3.6], [PX - 2, 3.95, PZ - 3], 44, push=0.2, drift=(0.6, 0, 0)),
  props=K.carried(PX - 2.35, PZ - 3, 0, "calico", 0.62) + K.carried(PX - 1.65, PZ - 3, 0, "black", 0.62), crowds=[kids([PX - 6, PZ + 2, PX + 3, PZ + 5], 180, "worried", 6, 7)])
S("39_hilang2", 183, "morning", [], C([-1.5, 1.8, 29.0], [-4.0, 0.2, 26.0], 46, push=0.25), props=K.sandals(-4.0, 26.0, 2, 13), sfx=[snd("drum_hit", 0, -6)])
S("40_polisi", 185, "night", [A("polisi", 8.0, 50.5, 340, "worried", faces=[(187, "blank")], look=[-0.04, 0])],
  C([3.6, 4.4, 58.0], [8.0, 4.0, 50.5], 46, push=0.2, drift=(0.6, 0, 0)), props=K.cat(6.6, 50.2, 200, 1.0, 0, "black", eyes="open", glow=1.2),
  sfx=[snd("crickets", 0, -12, "shot"), snd("clock_tick", 0, -10)])
S("41_hilang3", 188, "morning", [], C([4.2, 1.8, 54.5], [3.0, 0.3, 50.5], 46, push=0.25), props=K.sandals(3.4, 50.5, 2, 17), sfx=[snd("drum_hit", 0, -6)])
n = lf(190, 197)
S("42_pulang", 190, "morning", [], C([0.5, 1.2, 40], [0.2, 1.0, 60], 44, push=0.15),
  movers=[mover(K.si_putih(0, 0, 180, 1.0, pose="stand"), [{"f": 0, "pos": [0.2, 0, 60]}, {"f": n, "pos": [0.2, 0, 47]}], {"period": 12, "lift": 0.06, "sway": 3})],
  sfx=[snd("birds", 0, -14, "shot"), snd("riser_fear", 0, -12, lead=7.15)])
S("43_dengkur", 197, "morning", [], C([0.3, 1.25, 45.3], [0.2, 1.2, 47], 36, push=0.25), props=K.si_putih(0.2, 47, 180, 1.0), sfx=[snd("purr", 0, -2, "shot")])
S("44_gendut", 198, "morning", [], C([1.5, 1.6, 43.2], [0.2, 1.0, 47], 44, push=0.15), props=K.si_putih(0.2, 47, 200, 1.12) +
  [it for it in K.si_putih(0.2, 47, 200, 1.12) if False], sfx=[snd("pop_soft", lf(198, 200), -2), snd("purr", 0, -8, "shot")])

# --- 6. Rio's turn, the realisation
RZ = 64
S("45_giliran", 201, "night", [A("rio", 0.8, RZ, 180, "smug", faces=[(203, "bigHappy")], clips=HOLD)],
  C([0.0, 4.4, RZ - 5.8], [0.8, 3.9, RZ], 44, push=0.2, drift=(0.6, 0, 0)), props=K.si_putih(0.8, RZ - 1.0, 180, 0.72, 2.75, glow=1.2),
  crowds=[kids([-5, RZ + 2, 5, RZ + 5], 180, "worried", 5, 9)], sfx=[snd("crickets", 0, -12, "shot")])
S("46_sadar", 205, "night", [A("aku", 11.0, 58.8, 270, "worried", faces=[(214, "hollowShock")], clips=CROUCH, look=[0, -0.02])],
  C([5.2, 0.45, 59.2], [11.0, 2.8, 58.8], 54, push=0.15), props=K.cat(7.8, 58.6, 270, 0.75, 0, "tabby", "stand", glow=1.0), sfx=[snd("crickets", 0, -12, "shot")])
STARE = cats_ring(0.8, RZ - 1.0, 40, 4.5, 11, 41, (-90, 90), 1.4, base_yaw=180)
S("47_satuarah", 215, "night", [A("rio", 0.8, RZ, 180, "bigHappy", clips=HOLD)],
  C([-8, 9, RZ - 14], [0.8, 1.0, RZ - 2], 50, push=0.18, drift=(2, 0, 0)), props=STARE + K.si_putih(0.8, RZ - 1.0, 180, 0.72, 2.75, glow=1.2) + ROOF_CATS,
  sfx=[snd("riser_fear", 0, -4, lead=7.15)])
S("48_kesiputih", 223, "lit", [A("rio", 0.8, RZ, 180, "bigHappy", clips=HOLD)],
  C([0.6, 2.4, RZ - 12.5], [0.8, 3.0, RZ - 1], 46, push=0.3), props=STARE + K.si_putih(0.8, RZ - 1.0, 180, 0.72, 2.75, glow=1.2), sfx=[snd("bell_pop", 0, -4)])
S("49_ekor", 226, "lit", [A("rio", 0.8, RZ, 180, "happyArcs")],
  C([2.4, 1.3, RZ - 5.0], [2.4, 1.1, RZ - 1.4], 40, push=0.25), props=K.si_putih(2.4, RZ - 1.4, 90, 0.9, glow=1.2), sfx=[snd("riser_fear", 0, -10, lead=7.15)])
S("50_kedip", 232, "lit", [], C([0.8, 3.75, RZ - 2.4], [0.8, 3.7, RZ - 0.6], 34, push=0.3), props=K.si_putih(0.8, RZ - 1.0, 180, 0.72, 2.75, glow=1.2),
  sfx=[snd("drum_hit", 0, -8)])
S("51_nenek2", 235, "flash", [A("nenek", -9.6, 46.2, 90, "eyesClosedTalk", faces=[(238, "dotSmile")], clips=[{"clip": "sit", "at": -10}], talk=[235, 240])],
  C([-4.4, 3.9, 48.8], [-9.6, 3.5, 46.2], 40, push=0.12, drift=(0, 0.1, -0.5)), sfx=[snd("wind", 0, -16, "shot")])
S("52_aku_sadar", 241, "night", [A("aku", 6.2, 58.4, 325, "hollowShock", faces=[(243, "blank")], look=[-0.05, 0])],
  C([4.0, 4.5, 61.6], [6.2, 4.2, 58.4], 40, push=0.25), sfx=[snd("riser", 0, -8, lead=1.84)])
S("53_bukantakut", 245, "night", [A("aku", 6.2, 58.4, 310, "blank", faces=[(248, "worried")], look=[-0.04, 0.02])],
  C([2.6, 4.2, 61.2], [6.2, 3.9, 58.4], 46, push=0.18, drift=(0.6, 0, 0)), sfx=[snd("crickets", 0, -14, "shot")])
EYES_ROW = [i for k in range(9) for i in K.cat(-4.2 + k * 1.05, RZ - 7.5 + (k % 2) * 0.6, 0, 1.0, 0, ["black", "tabby", "calico", "orange"][k % 4], "sit", "wide", 1.6)]
S("54_dilihat", 250, "lit", [], C([0.0, 1.6, 62.0], [0.0, 1.0, 56.0], 50, push=0.3), props=EYES_ROW, sfx=[snd("riser_fear", 0, -8, lead=7.15)])
S("55_nyamar", 254, "lit", [A("rio", 0.8, RZ, 180, "happyArcs", clips=HOLD)],
  C([0.9, 3.8, RZ - 4.8], [0.8, 3.6, RZ - 1.0], 38, push=0.28), props=K.si_putih(0.8, RZ - 1.0, 180, 0.72, 2.75, glow=1.4, split=0.15),
  sfx=[snd("growl", lf(254, 256), -10)])

# --- 7. the act. Rio stands at RIO facing the monster (north); the monster M faces him (yaw 180); the cats come from the south
RIO = (-1.2, 57.4)
M = (0.6, 61.6)          # where the fur tears and the monster rises
ML = (0.4, 60.2)         # the monster bent down over Rio
n = lf(260, 262)
S("56_lari", 260, "night", [A("aku", -1.5, 50, 0, "angryTalk", clips=RUN, path=[{"u": 0, "pos": [-1.5, 50.5]}, {"u": 1, "pos": [-1.3, 54.5]}])],
  C([-2.4, 3.6, 61.0], [-1.4, 3.0, 52], 50, push=0.2), sfx=[snd("whoosh_quick", 0, -2)])
S("57_kgerobak", 262, "night", [A("aku", -3.6, 23.4, 270, "angryTalk", clips=CROUCH)],
  C([-8.8, 2.6, 27.6], [-4.0, 2.2, 23.2], 54, push=0.12, drift=(0.8, 0, 0)), sfx=[snd("whoosh_short", 0, -4)])
S("58_kbangku", 265, "night", [A("aku", -7.8, 44.6, 0, "angryTalk", clips=CROUCH)],
  C([-6.0, 2.6, 51.0], [-7.8, 2.2, 44.8], 54, push=0.12, drift=(0.8, 0, 0)), sfx=[snd("whoosh_short", 0, -4)])
S("59_kpagar", 267, "night", [A("aku", -5.0, 56.2, 180, "angryTalk", clips=CROUCH)],
  C([-4.0, 2.6, 49.6], [-5.0, 2.2, 55.8], 54, push=0.12, drift=(0.8, 0, 0)), props=K.fence(-9, -1, 55.2, 2.4), sfx=[snd("whoosh_short", 0, -4)])
S("60_robek", 269, "lit", [A("rio", RIO[0], RIO[1], 15, "hollowShock", clips=[{"clip": "flinch", "at": 4}], look=[0, -0.05])],
  C([1.8, 2.4, 53.0], [0.6, 1.6, 61.0], 46, push=0.15, shake=[{"f0": 2, "f1": 14, "ampDeg": [0.6, 0.4], "mode": "random", "decay": 0.82}]),
  props=K.si_putih(0.6, 61.0, 200, 1.1, split=1.0, glow=1.4), sfx=[snd("cloth_rip", 2, 0), snd("cat_hiss", 6, -6)])
n = lf(273, 277)
S("61_mulut", 273, "lit", [A("rio", RIO[0], RIO[1], 15, "hollowShock", clips=[{"clip": "flinch", "at": -10}], look=[0, 0.06])],
  C([3.0, 1.0, 50.0], [0.6, 4.5, M[1]], 60, push=0.1),
  movers=[mover(K.pengendap(0, 0, 180, 1.0, 0, 0.9, True, 0.3), [{"f": 0, "pos": [M[0], -9.5, M[1]]}, {"f": n, "pos": [M[0], 0, M[1]], "ease": "smooth"}])],
  sfx=[snd("rumble", 0, -6), snd("roar", lf(273, 275), -4)])
S("62_gede", 277, "lit", [A("rio", RIO[0], RIO[1], 15, "scream", clips=[{"clip": "flinch", "at": -10}], look=[0, 0.06])],
  C([3.2, 1.2, 49.0], [0.6, 5.8, M[1]], 62, push=0.05), props=K.pengendap(M[0], M[1], 180, 1.0, 0, 1.0, True, 0.4), sfx=[snd("drum_hit", 0, -2)])
S("63_gigi", 278, "lit", [], C([0.6, 8.0, 54.0], [0.6, 8.2, M[1]], 46, push=0.3), props=K.pengendap(M[0], M[1], 180, 1.0, 0, 1.0, True, 0.4),
  sfx=[snd("growl", 2, -2)])
S("64_rio_jerit", 280, "lit", [A("rio", RIO[0], RIO[1], 15, "scream", clips=[{"clip": "flinch", "at": -10}], look=[0, 0.06])],
  C([-1.4, 4.8, 61.2], [-0.6, 4.4, 58.0], 44, push=0.15, shake=[{"f0": 0, "f1": 30, "ampDeg": [0.4, 0.3], "mode": "random", "decay": 0.9}]),
  sfx=[snd("scream_short", 0, 0)])
n = lf(282, 287)
S("65_turun", 282, "lit", [A("rio", RIO[0], RIO[1], 15, "scream", clips=[{"clip": "flinch", "at": -10}])],
  C([-2.0, 3.4, 49.5], [0.4, 6.5, 60.6], 58, push=0.12),
  movers=[mover(K.pengendap(0, 0, 180, 1.0, 0, 1.0, True, 0.9), [{"f": 0, "pos": [M[0], 0, M[1]]}, {"f": n, "pos": [ML[0], -2.6, ML[1]], "ease": "smooth"}])],
  sfx=[snd("riser_fear", 0, -2, lead=7.15), snd("growl", 4, -4)])
S("66_moci_teriak", 287, "night", [A("aku", -3.5, 55.0, 35, "scream", talk=[287, 287], clips=[{"clip": "reachForward", "at": 0}])],
  C([-2.2, 4.4, 59.0], [-3.5, 4.4, 55.0], 42, push=0.12, shake=[{"f0": 0, "f1": 12, "ampDeg": [0.5, 0.4], "mode": "random", "decay": 0.8}]),
  sfx=[snd("whoosh_quick", 0, -4)])
MON = K.pengendap(ML[0], ML[1], 180, 1.0, -2.6, 1.0, True, 0.5)
n = lf(288, 293)
S("67_loncat", 288, "lit", [],
  C([-3.5, 1.0, 57.0], [1.8, 1.0, 59.4], 50, push=0.1),
  props=[],
  movers=[mover(moci("stand", "wide", 1.4, yaw=294), [{"f": 0, "pos": [3.2, 0, 58.6]}, {"f": 8, "pos": [2.0, 1.2, 59.2], "ease": "smooth"},
                                                     {"f": 16, "pos": [1.0, 0, 59.6], "ease": "smooth"}, {"f": n, "pos": [0.8, 0, 59.7]}])],
  sfx=[snd("cat_hiss", 6, 0), snd("whoosh_short", 2, -4)])
S("68_kedua", 293, "lit", [], C([-3.0, 1.4, 54.0], [0.4, 1.4, 59.4], 50, push=0.12),
  props=MON + K.cat(1.6, 59.6, 300, 0.75, 0, "tabby", "stand", "wide", 1.4),
  movers=[mover(K.cat(0, 0, 40, 1.0, 0, "calico", "stand", "wide", 1.4), [{"f": 0, "pos": [-3.5, 2.4, 58.0]}, {"f": 10, "pos": [-0.8, 0, 59.0], "ease": "smooth"}])],
  sfx=[snd("pop_b", 8, -2), snd("cat_hiss", 10, -8)])
TEN = [i for k in range(10) for i in K.cat(-4.0 + k * 0.95, 57.4 - (k % 3) * 0.5, 0, 1.0, 0, ["tabby", "calico", "black", "orange"][k % 4], "stand", "wide", 1.4)]
S("69_sepuluh", 296, "lit", [], C([0.6, 1.8, 48.5], [0.6, 2.0, 58.0], 48, push=0.15), props=TEN + MON, sfx=[snd("pop_soft_in", 2, -2), snd("pop_c", 8, -4)])
HUNDRED = cats_ring(ML[0], ML[1], 70, 3.5, 13, 51, (-110, 110), 1.6, base_yaw=180, stand=0.7)
S("70_seratus", 297, "lit", [], C([-12, 11, 48], [0.4, 1.6, 59.5], 52, push=0.12, drift=(2.5, 0, 0)),
  props=HUNDRED + MON, sfx=[snd("riser", 0, -4, lead=1.84)])
S("71_berdiri", 298, "lit", [], C([0.4, 0.8, 50.0], [0.4, 4.6, ML[1]], 60, push=0.08),
  props=HUNDRED + MON, sfx=[snd("drum_hit", 0, -4)])
S("72_ngeliatin", 300, "lit", [], C([0.0, 2.6, 61.0], [0.0, 1.0, 55.0], 54, push=0.25), props=EYES_ROW,
  sfx=[])
S("73_sunyi", 301, "lit", [], C([-7.5, 2.4, 48.0], [0.4, 3.8, ML[1]], 52, push=0.06),
  props=HUNDRED + K.pengendap(ML[0], ML[1], 180, 1.0, -2.6, 0.6, True, 0.6), sfx=[])
S("74_mengkerut", 305, "lit", [], C([-2.5, 2.0, 49.5], [0.4, 3.0, ML[1]], 52, push=0.1),
  props=HUNDRED + K.pengendap(ML[0], ML[1], 180, 0.62, 0, 0.15, True, 0.1), sfx=[snd("cat_hiss", 0, -2), snd("whoosh_quick", 4, -6)])
n = lf(308, 309)
S("75_mundur", 308, "lit", [], C([1.0, 2.6, 50.0], [0.6, 2.6, 63.0], 50, push=0.05),
  props=HUNDRED, movers=[mover(K.pengendap(0, 0, 180, 0.62, 0, 0.1, True, 0.0), [{"f": 0, "pos": [ML[0], 0, ML[1]]}, {"f": n, "pos": [ML[0], 0, ML[1] + 3.2]}], {"period": 10, "lift": 0.2, "sway": 4})],
  sfx=[snd("giant_stomp", 2, -10), snd("giant_stomp", 14, -12)])
n = lf(309, 313)
S("76_kabur", 309, "night", [], C([0.5, 3.0, 82], [0.5, 4.0, FZ + 4], 52, push=0.1),
  movers=[mover(K.pengendap(0, 0, 0, 0.62, 0, 0.1, True, 0.0), [{"f": 0, "pos": [0.5, 0, 88]}, {"f": int(n * 0.6), "pos": [0.5, 0, 101]},
                                                                {"f": int(n * 0.8), "pos": [0.5, 4.8, 104.5], "ease": "smooth"}, {"f": n, "pos": [0.5, 0, 112]}],
                {"period": 8, "lift": 0.3, "sway": 5})],
  sfx=[snd("whoosh_air", 0, -2), snd("metal_snap", int(n * 0.8), -6)])
S("77_bulukosong", 313, "lit", [], C([1.6, 3.4, 55.5], [0.6, 0.2, 60.6], 50, push=0.2),
  props=K.empty_fur(0.6, 60.6, 180) + cats_ring(0.6, 60.6, 16, 3, 6, 61, (-120, 120), 1.2, base_yaw=180), sfx=[snd("wind", 0, -14, "shot")])
S("78_sandal", 319, "lit", [], C([1.8, 1.4, 57.6], [1.6, 0.1, 60.2], 44, push=0.3),
  props=K.empty_fur(0.6, 60.6, 180) + K.sandals(1.6, 60.1, 5, 2), sfx=[snd("riser_fear", 0, -10, lead=7.15)])

# --- 8. coda
S("79_sekarang", 322, "day", [A("aku", 4.0, 97, 180, "smug", faces=[(327, "bigHappy")], clips=CROUCH, look=[0, 0.05]),
                              A("satpam", 7.8, 98.6, 200, "happyArcs")],
  C([4.6, 2.6, 91.6], [4.0, 1.9, 96.4], 50, push=0.15, drift=(0.6, 0, 0)), props=K.cat(4.0, 95.4, 0, 0.7, 0, "black", eyes="open"),
  sfx=[snd("birds", 0, -12, "shot"), snd("kitten_mew", lf(322, 326), -4)])
S("80_riomasih", 330, "day", [A("rio", X - 0.8, 41, 60, "smug", faces=[(333, "laugh")], talk=[330, 335]), A("aku", X + 1.8, 41.6, 290, "deadpan", faces=[(334, "dotSmile")])],
  C([X + 0.5, 4.8, 52.0], [X + 0.5, 3.9, 41.3], 50, push=0.18, drift=(0.6, 0, 0)), sfx=[snd("birds", 0, -14, "shot")])
S("81_ikutnyari", 336, "day", [A("rio", 12.6, 57.5, 270, "worried", clips=CROUCH, look=[0, -0.02]), A("aku", 12.6, 60.1, 270, "smug", clips=CROUCH, look=[0, -0.02])],
  C([5.2, 0.5, 58.8], [12.6, 2.8, 58.8], 60, push=0.15), sfx=[snd("pop_soft", 4, -6)])
n = lf(340, 344)
S("82_masihkabur", 340, "day", [], C([X + 2.5, 1.8, 35.0], [X - 1.0, 0.8, 44.0], 50, push=0.15, tgt_end=[X - 1.4, 0.8, 40.0]),
  movers=[mover(moci(yaw=180), [{"f": 0, "pos": [X - 1.0, 0, 47]}, {"f": n, "pos": [X - 1.5, 0, 39.5]}], {"period": 6, "lift": 0.25, "sway": 4})],
  sfx=[snd("whoosh_quick", 0, -4), snd("squeak", 6, -10)])
n = lf(344, 350)
S("83_kearahku", 344, "day", [A("aku", X, 42, 180, "bigHappy", faces=[(-int(n * 0.75), "laugh")], clips=[{"clip": "hold", "at": 20}], look=[0, 0.04])],
  C([X - 3.4, 4.2, 34.5], [X - 0.3, 2.9, 40.5], 48, push=0.18),
  movers=[mover(moci(yaw=0), [{"f": 0, "pos": [X - 0.4, 0, 33.5]}, {"f": int(n * 0.55), "pos": [X - 0.35, 0, 39.6]},
                              {"f": int(n * 0.7), "pos": [X - 0.35, 2.75, 41.0], "ease": "smooth"}, {"f": n, "pos": [X - 0.35, 2.75, 41.0]}], {"period": 6, "lift": 0.25, "sway": 4})],
  sfx=[snd("pop_soft", int(n * 0.7), -2), snd("kitten_mew", int(n * 0.75), -4)])
S("84_tanya", 350, "day", [A("aku", X, 42, 180, "happyArcs", clips=HOLD, look=[0, 0.05])],
  C([X - 0.6, 4.3, 37.0], [X, 3.7, 41.0], 40, push=0.15), props=MOCI_HELD(X, 42, 180), sfx=[snd("purr", 0, -10, "shot")])
S("85_tanya2", 355, "day", [A("aku", X, 42, 180, "happyArcs", clips=HOLD)],
  C([X - 0.2, 3.5, 38.8], [X, 3.3, 41.0], 36, push=0.25),
  props=K.carried(X, 42, 180, "tabby", 0.72, eyes="wide", pupils="round", tail="wrong"), sfx=[snd("riser_fear", 0, -8, lead=7.15), snd("purr", 0, -12, "shot")])

story = {"audio": "audio/kucing-monster.wav", "names": ["Bimo", "Rio", "Moci", "Nenek", "Pak", "Wali"], "sfx": [], "endHoldFrames": 32,
         "width": 1080, "height": 1920, "shots": SHOTS}
# a transition sound on the big jumps in time (next morning, one night, that night, now)
for _sh in SHOTS:
    if _sh["id"] in ("13_hp", "30_seratussatu", "45_giliran", "79_sekarang"):
        _sh.setdefault("sfx", []).append({"type": "transition", "at": 0, "gain": -6})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"))
print(len(SHOTS), "shots")
