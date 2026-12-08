"""Writes story.json for 'Naga Tidur Di Atas Menara Jam'. One line per shot, with the word index it starts on.
usage: .venv/Scripts/python projects/naga-menara/make_story.py   (run from the studio folder)"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as Wd
from world import box, cyl

W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8-sig"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks and scenes
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0022},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.45, 0.62, 0.65], "shadow": True}}}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.34, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0.01], "gain": [1.02, 0.97, 0.94], "gamma": 1, "vignette": 0}}
NIGHT = {"post": NIGHT_POST, "fog": {"color": "#2a1c24", "density": 0.004},
         "lights": {"hemi": {"sky": "#8a6a70", "ground": "#3a2018", "intensity": 1.5}, "key": {"color": "#ffe0d0", "intensity": 2.6, "from": [0.35, 0.6, 0.8], "shadow": True}}}
NIGHT_BACK = {**NIGHT, "lights": {"hemi": {"sky": "#8a6a70", "ground": "#3a2018", "intensity": 1.5}, "key": {"color": "#ffd8b0", "intensity": 2.6, "from": [-0.3, 0.5, -0.8], "shadow": True}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.85, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}
LATE = {"sky": BLUE_SKY, "fog": {"color": "#e8d8c8", "density": 0.0022}, "post": LATE_POST,
        "lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.8}, "key": {"color": "#ffe2c0", "intensity": 2.4, "from": [0.5, 0.42, 0.7], "shadow": True}}}
KITCH = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
INSIDE_N = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#9a7a60", "ground": "#3a2a20", "intensity": 1.6}, "key": {"color": "#ffd8a8", "intensity": 2.4, "from": [0.4, 0.7, 0.7], "shadow": True}}}
GRASS = {"houses": {"count": 0}, "ground": {"dark": "#3a6a2a", "light": "#6a9a4a", "straw": "#8ab060", "strawCount": 300, "repeat": 60}}
DARKGROUND = {"houses": {"count": 0}, "ground": {"dark": "#2a2420", "light": "#3a322a", "straw": "#3a322a", "strawCount": 0, "repeat": 60}}
SCENES = {
    "town":    dict(set="nightField", setParams=GRASS, look="DAY_SUN", lookOverrides=DAY),
    "dusk":    dict(set="nightField", setParams=GRASS, look="DUSK_MAGENTA", lookOverrides=DUSK),
    "night":   dict(set="nightField", setParams=GRASS, look="NIGHT_EMBER", lookOverrides=NIGHT),
    "late":    dict(set="nightField", setParams=GRASS, look="DAY_SUN", lookOverrides=LATE),
    "street":  dict(set="fireStreet", setParams={"bowls": None, "houses": {"lit": 0.2}}, look="DAY_SUN", lookOverrides=DAY, shadow={"focus": [0, 0, -8], "extent": 44}),
    "kitchen": dict(set="kitchen", setParams={"chairs": [{"x": 2, "z": -6, "yaw": -20}], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "gears":   dict(set="nightField", setParams=DARKGROUND, look="NIGHT_EMBER", lookOverrides=INSIDE_N, shadow={"focus": [0, 3, -4], "extent": 18}),
    "shaft":   dict(set="nightField", setParams=DARKGROUND, look="NIGHT_EMBER", lookOverrides=INSIDE_N, shadow={"focus": [0, 20, 0], "extent": 40}),
    "belfry":  dict(set="nightField", setParams=DARKGROUND, look="NIGHT_EMBER", lookOverrides=NIGHT_BACK, shadow={"focus": [0, 0, -8], "extent": 30}),
}


# ---------------------------------------------------------------- helpers (from the long-story example)
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan",
        "eyesClosedTalk": "neutralTalk"}
HELD = lambda clip: (clip, -990)


def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.0, shake=None):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0, a=0.5: [{"f0": f, "f1": f + 10, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
HICCUP = lambda f=0: [{"f0": f, "f1": f + 6, "ampDeg": [0.15, 0.9], "mode": "alt", "decay": 0.6}]
RUMBLE = lambda f=0, n=50, a=0.5: [{"f0": f, "f1": f + n, "ampDeg": [0.04, a], "mode": "alt", "bursts": 2}]
def props(*groups): return {"type": "props", "items": [dict(i) for g in groups for i in g]}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "seed": seed, **kw}
EMBERS = lambda c=(0, 12, -14), n=260, size=0.16, box_=(60, 30, 60): {"type": "embers", "count": n, "box": list(box_), "centre": list(c), "size": size}
STEAM = lambda pos, n=14, size=3, color="#3a3634", op=0.5, rise=6, spread=2: {"type": "steam", "pos": list(pos), "count": n, "spread": spread, "rise": rise, "size": size, "color": color, "opacity": op}

# the square: people in two bands (south band in front of the shops, north band by the town hall)
def SQUARE(seed=1, mood="calm", walk=0.5, n=16, facing=180, run=False, south=(2, 12), north=(-28, -10)):
    w = dict(mood=mood, walk=walk, bothWays=True, run=run)
    return [crowd([-28, south[0], -8, south[1]], n, "water", facing, seed, **w), crowd([12, south[0], 28, south[1]], n, "fire", facing, seed + 1, **w),
            crowd([-28, north[0], 28, north[1]], n, "fire", facing, seed + 2, **w)]
FROZEN = lambda seed=1, mood="stunned": SQUARE(seed, mood, walk=0.0)

CUE = [0]
def at(cue): CUE[0] = cue; return cue
def lf(word): return fr(word) - fr(CUE[0])       # a word's local frame in the current shot


def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, town=None, **over):
    """town: None = no town props; 'day' / 'night' etc. are tuples (eyes, hour, pose) for the tower"""
    vfx = list(vfx)
    if town is not None:
        eyes, hour, pose = town
        vfx = [props(Wd.TOWN, Wd.tower_scene(eyes, hour, pose))] + vfx
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
        elif "talk" not in a and i == 0 and a["faces"][0]["v"] in TALKERS and a["character"] in ("aku", "ibu"): a["talk"] = True
    s = {"id": f"{len(shots) + 1:03d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    s.setdefault("shadow", {"focus": [0, 0, 6], "extent": 60})
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    shots.append(s)


HR = Wd.HEAD_REST; HU = Wd.HEAD_UP; CY = Wd.CLOCK_Y; CF = Wd.FRONT
D_SLEEP, D_ONE, D_BOTH = ("closed", 3, "rest"), ("one", 3, "rest"), ("both", 12, "rest")
N_BOTH, N_UP = ("both", 12, "rest"), ("both", 12, "up")
def head_cam(c=HR, side=6, dist=17, dy=1.5, push=0.2, **kw): return cam([c[0] - 0.5, c[1] - 1.0, c[2]], [c[0] + side, c[1] + dy, c[2] + dist], push=push, **kw)
def clock_cam(side=2.5, dist=11, dy=-1, push=0.25, **kw): return cam([0, CY + 0.8, CF], [side, CY + dy, CF + dist], push=push, **kw)
OJ = (8.0, 20.0)          # Bang Ojan's spot on the square, the tower behind him
SHOPS = [crowd([-26, 30, 28, 36], 14, "water", 180, 9, mood="calm", walk=0.4, bothWays=True)]

# ================================================================ A. the law (0-47)
S("kota", at(0), "town", [], cam([0, 30, 0], [70, 60, 120], push=0.3), crowds=SQUARE(1), town=D_SLEEP, sound="whoosh", shadow={"focus": [0, 0, 0], "extent": 90})
S("naga", at(4), "town", [], head_cam(side=9, dist=22, dy=3, push=0.25), town=D_SLEEP)
S("dentang", at(10), "town", [], clock_cam(shake=RUMBLE(lf(13), 30, 0.35)), town=D_SLEEP)
S("diam", at(14), "town", [A("pedagang", 24, -2, 270, "blank")], cam([-12, 3.5, 7], [12, 7, 36], push=0.2), crowds=FROZEN(2), town=D_SLEEP)
S("pedagang", at(18), "street", [A("pedagang", 3, -10, 10, "angryTalk", faces=[(19, "blank")], clips=[HELD("handUpQuick"), ("rest", 19)])],
  med(3, -10, side=2, push=0.22), vfx=[props(Wd.stall_street(-1.5, -13, "#d04a3a"), Wd.stall_street(8.5, -15, "#3a8ad0"), Wd.shift(Wd.tower_scene(*D_SLEEP), 3, -150))],
  crowds=[crowd([-8, -60, 12, -20], 24, "water", 0, 3, mood="stunned")])
S("mobil", at(21), "street", [A("anak1", 6, -14, -20, "blank")], cam([1.5, 1.4, -8], [6, 1.6, 4], push=0.25),
  vfx=[props(Wd.car_side(1.5, -8, "#d03a2a"), Wd.car_side(1.5, -18, "#2a6ad0"), Wd.shift(Wd.tower_scene(*D_SLEEP), 3, -150))], crowds=[crowd([-8, -60, 12, -24], 20, "fire", 0, 4, mood="stunned")])
S("bayi", at(24), "street", [A("eskrim", 4.2, -8.5, -20, "worried", look=[-0.04, 0.03])], cam([2.2, 2.6, -8], [4.5, 4.4, 3], push=0.2),
  vfx=[props(Wd.pram(2, -8))], crowds=[crowd([-8, -60, 12, -20], 20, "water", 0, 5, mood="stunned")])
S("duabelas", at(28), "town", [], clock_cam(side=-3, dist=9, push=0.3), town=D_SLEEP)
S("suara", at(31), "town", [A("anak1", -11, 18, 15, "worried", look=[0, -0.05]), A("anak2", -8, 17.5, -10, "blank", look=[0, -0.05])],
  med(-9.5, 17.5, side=0.5, dist=10, push=0.22), crowds=FROZEN(3), town=D_SLEEP)
S("bersuara", at(35), "town", [], head_cam(side=-5, dist=14, push=0.15), town=D_SLEEP)
S("bukamata", at(38), "town", [], head_cam(side=-2, dist=10, dy=0.5, push=0.12, shake=IMPACT(0)), town=D_ONE, sound="hit")
S("nyembur", at(41), "town", [], cam([-4, 22, 14], [26, 14, 62], push=0.2, shake=RUMBLE(lf(43), 20)), vfx=[Wd.jet_to((-16, 0.5, 8), start=lf(43) - 2)], crowds=FROZEN(4), town=D_ONE)
S("orangitu", at(44), "town", [], cam([-16, 0.5, 8], [-10, 16, 24], push=0.2),
  vfx=[props([cyl((-16, 0.2, 8), 1.4, 0.04, "#1a1614")]), STEAM((-16, 0.8, 8), 16, 2, "#3a3634", 0.6, 5, 1)], crowds=FROZEN(4), town=D_ONE)

# ================================================================ B. Bang Ojan (48-107)
OJAN = lambda face="bigHappy", faces=(), **kw: A("ojan", OJ[0], OJ[1], -10, face, faces=faces, clips=[HELD("handUpQuick")], **kw)
GIRL = lambda face="happyArcs", faces=(), **kw: A("eskrim", OJ[0] + 3.4, OJ[1] + 0.6, -25, face, faces=faces, clips=[HELD("presentPlate")], **kw)
OJ_PROPS = lambda: props(Wd.phone_selfie(OJ[0], OJ[1], -10), Wd.ice_cream(OJ[0] + 3.4, OJ[1] + 0.6, -25))
S("ojan", at(48), "town", [OJAN(talk=True)], med(*OJ, side=2, push=0.22, whip=8), vfx=[OJ_PROPS()], crowds=SQUARE(5), town=D_SLEEP, sound="whoosh")
S("konten", at(51), "town", [OJAN(talk=True), GIRL()], cam([OJ[0] + 1.5, 9, OJ[1] - 6], [OJ[0] - 4, 3.2, OJ[1] + 16], push=0.2), vfx=[OJ_PROPS()], crowds=SQUARE(5), town=D_SLEEP)
S("ketiga", at(57), "town", [], clock_cam(side=1, dist=8, push=0.3, shake=RUMBLE(0, 40, 0.4)), town=D_SLEEP)
S("teriak", at(60), "town", [OJAN("bigHappy", faces=[(62, "laugh")], talk=True)], close(*OJ, side=-1.2, push=0.2), vfx=[OJ_PROPS()], crowds=FROZEN(5), town=D_SLEEP)
S("halo", at(62), "town", [GIRL("hollowShock", look=[-0.05, 0]), OJAN("laugh", talk=True)], med(OJ[0] + 2.5, OJ[1], side=3, dist=9.5, push=0.2), vfx=[OJ_PROPS()], crowds=FROZEN(5, "worried"), town=D_ONE)
S("wus", at(64), "town", [OJAN("hollowShock")], cam([5, 18, 12], [9, 5, 38], push=0.15, shake=IMPACT(3, 0.7), fov=60),
  vfx=[OJ_PROPS(), Wd.jet_to((OJ[0], 3.5, OJ[1]), start=0), EMBERS((OJ[0], 4, OJ[1]), 220, 0.2, (8, 8, 8))], crowds=FROZEN(5, "panic"), town=D_ONE, sound="whoosh")
S("utuh", at(65), "town", [A("ojanAbu", OJ[0], OJ[1], -10, "blank", clips=[HELD("handUpQuick")], blink=False)], med(*OJ, side=1.5, dist=10, push=0.18),
  vfx=[STEAM((OJ[0], 5, OJ[1]), 22, 2.5, "#4a4644", 0.55, 4, 1.5), EMBERS((OJ[0], 3, OJ[1]), 120, 0.14, (4, 6, 4))], crowds=FROZEN(5), town=D_ONE)
S("abu", at(70), "town", [], cam([OJ[0], 0.8, OJ[1]], [OJ[0] + 3, 2.6, OJ[1] + 7], push=0.25, shake=IMPACT(lf(71), 0.35)),
  vfx=[props(Wd.ash_pile(*OJ)), Wd.ash_smoke(*OJ), EMBERS((OJ[0], 2, OJ[1]), 80, 0.12, (4, 4, 4))], crowds=FROZEN(5), town=D_ONE)
S("hp", at(74), "town", [], cam([OJ[0] + 1.6, 0.1, OJ[1] + 2], [OJ[0] + 3.2, 1.6, OJ[1] + 5], push=0.25),
  vfx=[props(Wd.ash_pile(*OJ), Wd.phone_ground(OJ[0] + 1.6, OJ[1] + 2)), Wd.ash_smoke(*OJ, 10)], town=D_ONE)
S("sebelah", at(79), "town", [GIRL("hollowShock", look=[-0.05, 0.04])], med(OJ[0] + 2, OJ[1], side=-2, dist=11, push=0.2),
  vfx=[props(Wd.ash_pile(*OJ), Wd.ice_cream(OJ[0] + 3.4, OJ[1] + 0.6, -25)), Wd.ash_smoke(*OJ, 10)], crowds=FROZEN(6), town=D_ONE)
S("eskrim", at(84), "town", [GIRL("blank", faces=[(87, "deadpan")])], cam([OJ[0] + 2.4, 4.0, OJ[1] + 1.6], [OJ[0] + 4.5, 4.6, OJ[1] + 7.5], push=0.05),
  vfx=[props(Wd.ice_cream(OJ[0] + 3.4, OJ[1] + 0.6, -25))], town=D_ONE)
S("tigaratus", at(89), "town", [], cam([0, 40, 0], [-30, 22, 50], push=0.2), crowds=SQUARE(7), town=D_ONE)
S("meleset", at(92), "town", [], cam([0, 0, 16], [3, 75, 30], push=0.18), vfx=[props(Wd.burn_marks())], crowds=FROZEN(7, "worried"), town=D_ONE)
S("kenapa", at(98), "town", [], clock_cam(side=0.6, dist=13, dy=0, push=0.35, rise=0.3), town=D_SLEEP)

# ================================================================ C. the narrator (108-153)
AK = (-12.0, 16.0)
S("aku", at(108), "town", [A("aku", *AK, 15, "deadpan", faces=[(110, "blank")])], med(*AK, side=2.5, push=0.22, whip=-8, shake=HICCUP(lf(110))), crowds=SQUARE(8), town=D_SLEEP, sound="whoosh")
S("lahir", at(111), "town", [A("aku", *AK, 15, "deadpan", faces=[(114, "eyesClosedTalk"), (115, "deadpan")])], close(*AK, side=1.2, shake=HICCUP(lf(113)) + HICCUP(lf(115))), crowds=SQUARE(8), town=D_SLEEP)
S("tiapdetik", at(117), "town", [A("aku", -7.5, 22, 10, "neutralTalk", look=[0.04, 0.05])], cam([-1, 18, 0], [-5.5, 3.2, 34], push=0.15, fov=60, shake=HICCUP(lf(118)) + HICCUP(lf(120)) + HICCUP(lf(122))), crowds=SQUARE(8), town=D_SLEEP)
S("jarum", at(123), "town", [], clock_cam(side=-1, dist=7.5, dy=0.2, push=0.3), town=D_SLEEP)
S("ejek", at(126), "town", [A("anak1", -9, 12, -20, "laugh", clips=[("pointUp", 127)]), A("anak2", -5.5, 13, -35, "laugh"), A("aku", -13.5, 15, 60, "deadpan", talk=False)],
  med(-9.5, 13.5, side=1, dist=12, push=0.22), crowds=SQUARE(9), town=D_SLEEP)
S("jamrusak", at(129), "town", [A("aku", -13.5, 15, 40, "deadpan", faces=[(131, "blank")])], close(-13.5, 15, side=2.2, shake=HICCUP(lf(131))), crowds=SQUARE(9), town=D_SLEEP)
S("rumah", at(132), "kitchen", [A("ibu", -3, -4, 60, "dotSmile", talk=False), A("aku", -6, -3, 50, "neutralTalk")],
  cam([-4.5, 4.4, -3.5], [6, 4.6, 5], push=0.22, shake=RUMBLE(lf(134), 25, 0.3)), vfx=[props(Wd.kitchen_clock(), Wd.scarf_neck(-3, -4, 60))])
S("syal", at(135), "kitchen", [A("aku", -6, -3, 50, "worried", look=[0.04, -0.02], talk=False), A("ibu", -3.4, -4.6, 40, "dotSmile", clips=[HELD("reachForward")], talk=False)],
  cam([-5.4, 4.5, -3.4], [0.2, 4.7, 2.2], push=0.05), vfx=[props(Wd.scarf_mouth(-6, -3, 50))])
S("tahan", at(141), "kitchen", [A("ibu", -3.4, -4.6, 40, "dotSmile", faces=[(142, "eyesClosedTalk")], talk=True)], cam([-3.4, 4.7, -4.6], [1.6, 4.8, 1.4], push=0.05), vfx=[props(Wd.scarf_neck(-3.4, -4.6, 40))])
S("hitung", at(143), "kitchen", [A("ibu", -3.4, -4.6, 40, "dotSmile", faces=[(145, "happyArcs")], talk=True)], cam([-3.4, 4.6, -4.6], [3.8, 4.4, -0.6], push=0.06), vfx=[props(Wd.scarf_neck(-3.4, -4.6, 40))])
S("tiapjam", at(147), "kitchen", [A("aku", -6, -3, 50, "worried", faces=[(150, "nervous")], look=[0.02, -0.05], talk=False)], cam([-6, 4.7, -3], [-0.6, 4.8, 3.2], push=0.05),
  vfx=[props(Wd.scarf_mouth(-6, -3, 50), Wd.kitchen_clock())])
S("seumur", at(152), "town", [A("aku", -14, 26, 10, "deadpan", talk=False), A("ibu", -11.5, 25.5, -20, "dotSmile", talk=False)], med(-12.8, 25.8, side=1, dist=11, push=0.22),
  vfx=[props(Wd.scarf_mouth(-14, 26, 10))], crowds=FROZEN(10), town=D_SLEEP)

# ================================================================ D. the night the clock stopped (154-220)
NSQ = lambda seed=11, mood="worried", walk=0.0: SQUARE(seed, mood, walk=walk, n=18)
S("malam", at(154), "night", [], cam([0, 30, 0], [55, 20, 95], push=0.25), crowds=NSQ(11, "calm", 0.3), town=N_BOTH if False else ("closed", 12, "rest"), sound="whoosh", shadow={"focus": [0, 0, 0], "extent": 90})
S("berhenti", at(157), "night", [], clock_cam(side=2, dist=10, push=0.25, shake=IMPACT(lf(159), 0.4)), town=("closed", 12, "rest"), sound="hit")
S("macet", at(160), "night", [], clock_cam(side=-0.5, dist=6.5, dy=0.3, push=0.3), town=("closed", 12, "rest"))
S("dentang0", at(166), "night", [], cam([0, 45.6, 0], [12, 47, 18], push=0.25), town=("closed", 12, "rest"))
S("detak0", at(169), "night", [A("darmo", -6, 27, 170, "worried", look=[0, -0.05], talk=False), A("pakwali", -2.5, 27.5, 190, "worried", look=[0, -0.05], talk=False)],
  cam([-2, 16, 0], [-6, 5.2, 39], push=0.2, fov=55), crowds=NSQ(12), town=("closed", 12, "rest"))
S("matakedua", at(172), "night", [], head_cam(side=1.5, dist=11, dy=0, push=0.1, shake=IMPACT(lf(174), 0.6)), town=N_BOTH, sound="hit")
S("darmo", at(177), "gears", [A("darmo", -1, -3.5, 20, "worried", faces=[(180, "nervous")], look=[-0.03, -0.04], talk=False)], med(-1, -3.5, side=-2, dist=10, push=0.22), vfx=[props(Wd.gear_room())])
S("benerin", at(181), "gears", [A("darmo", -1.5, -5.4, 180, "worried", clips=[("reachForward", 182)], talk=False)], cam([-1.5, 6.2, -7.5], [3.5, 5, 3], push=0.25), vfx=[props(Wd.gear_room())])
S("patah", at(186), "gears", [A("darmo", -1.5, -4.6, 15, "hollowShock", clips=[HELD("reachForward")], talk=False)], cam([-2.5, 2.5, -5.5], [1.5, 4, 4.5], push=0.2, shake=IMPACT(lf(188))),
  vfx=[props(Wd.gear_room(broken=True)), {"type": "embers", "count": 60, "box": [3, 3, 2], "centre": [-2.5, 6.5, -7.5], "size": 0.12}], sound="hit")
WALI = (-3.8, -35.0)
S("wali", at(191), "night", [A("pakwali", *WALI, 15, "angryTalk", clips=[("presentPlate", 193)], talk=False)], med(-2, -35.5, side=1.5, dist=13, push=0.22),
  vfx=[props(Wd.speaker(0, -35.6))], crowds=[crowd([-18, -33, -8, -26], 8, "fire", 150, 13, mood="worried"), crowd([6, -33, 16, -26], 8, "water", -150, 14, mood="worried")], town=N_BOTH)
S("meleleh", at(199), "night", [A("pakwali", *WALI, 15, "scream", faces=[(201, "hollowShock")], clips=[HELD("presentPlate")], talk=False)], med(-1.6, -35.5, side=-2, dist=11, push=0.2, shake=IMPACT(lf(200))),
  vfx=[props(Wd.speaker(0, -35.6, melted=True)), STEAM((0.3, 3.5, -34.5), 18, 2, "#3a3634", 0.55, 4, 1), EMBERS((0, 4, -35), 120, 0.14, (5, 5, 5))], town=N_BOTH, sound="hit")
DR = (-14.0, 18.0)
PEM = lambda face="angryTalk", faces=(), clip=("castForward", 204): [A("pemadam", DR[0] - 2.4, DR[1] + 1.6, 125, face, faces=faces, clips=[clip], talk=False),
                                                                    A("pemadam2", DR[0] + 2.4, DR[1] + 1.6, -125, face, faces=faces, clips=[clip], talk=False)]
S("pemadam", at(202), "night", PEM(), med(DR[0], DR[1] + 1, side=2, dist=12, push=0.22), vfx=[props(Wd.drum(*DR))], crowds=NSQ(14), town=N_BOTH)
S("gantidentang", at(207), "night", PEM("grittedAngry", clip=HELD("castForward")), cam([DR[0], 3.2, DR[1]], [DR[0] + 3, 4.2, DR[1] + 11], push=0.2), vfx=[props(Wd.drum(*DR))], town=N_BOTH)
S("dung1", at(211), "night", PEM("grittedAngry", clip=("castForward", 211)), cam([DR[0], 3, DR[1]], [DR[0] - 7, 3.4, DR[1] + 8], push=0.1, shake=IMPACT(0)), vfx=[props(Wd.drum(*DR))], town=N_BOTH, sound="hit")
S("dung2", at(212), "night", PEM("grittedAngry", clip=("castForward", 212)), cam([DR[0], 3, DR[1]], [DR[0] + 7, 2.6, DR[1] + 8], push=0.1, shake=IMPACT(0)), vfx=[props(Wd.drum(*DR))], town=N_BOTH, sound="hit")
S("dung3", at(213), "night", [], cam([-6, 28, 8], [-22, 8, 40], push=0.1, shake=IMPACT(lf(214) - 8, 0.7)), vfx=[props(Wd.drum(*DR)), Wd.jet_to((DR[0], 2, DR[1]), start=lf(214) - 10)] + Wd.smoke(), town=N_BOTH, sound="hit")
S("stik", at(214), "night", [], cam([DR[0], 0.3, DR[1] + 2.2], [DR[0] + 2, 2.4, DR[1] + 7.5], push=0.25),
  vfx=[props(Wd.drum(*DR, burnt=True)), STEAM((DR[0] - 1.2, 0.5, DR[1] + 2.7), 10, 1.0, "#4a4644", 0.6, 4, 0.4), STEAM((DR[0] + 1.2, 0.5, DR[1] + 2.6), 10, 1.0, "#4a4644", 0.6, 4, 0.4)], town=N_BOTH)

# ================================================================ E. the silence and the hiccup (221-256)
S("angkat", at(221), "night", [], cam([0, 40, 6], [14, 4, 46], push=0.2, shake=RUMBLE(0, 60, 0.4)), crowds=NSQ(15, "panic"), town=N_UP)
S("asap", at(225), "night", [], head_cam(HU, side=4, dist=13, dy=0, push=0.12), vfx=Wd.smoke("up", 40), town=N_UP)
S("kotadiam", at(230), "night", [], cam([0, 3, 18], [4, 14, 58], push=0.2), crowds=NSQ(16, "stunned"), vfx=Wd.smoke("up", 30), town=N_UP)
AH = (-4.0, 22.0); IB = (-1.6, 22.4)
S("tengah", at(233), "night", [A("aku", *AH, 170, "worried", look=[0, -0.05], talk=False), A("ibu", *IB, 190, "worried", look=[0, -0.05], talk=False)],
  cam([-2.8, 5.0, 22], [-2.8, 4.3, 13.5], push=0.2), vfx=[props(Wd.scarf_neck(*IB, 190))], crowds=NSQ(16, "stunned"), town=N_UP)
S("cegukan", at(238), "night", [A("aku", *AH, -10, "worried", faces=[(239, "hollowShock")], talk=False)], close(*AH, side=1, shake=HICCUP(lf(239))), crowds=NSQ(16, "stunned"), town=N_UP)
S("hik1", at(240), "night", [A("aku", *AH, -10, "hollowShock", talk=False)], cam([AH[0], 4.75, AH[1]], [AH[0] - 0.6, 4.8, AH[1] + 6.4], push=0.04, shake=HICCUP(1)), crowds=NSQ(16, "stunned"), town=N_UP, sound="hit")
S("noleh", at(241), "night", [], cam([-4, 4.2, 6], [-4, 4.6, 24], push=0.18),
  crowds=[crowd([-24, 3, 16, 16], 30, "water", 0, 17, mood="stunned"), crowd([-24, 3, 16, 16], 22, "fire", 0, 18, mood="stunned")], vfx=Wd.smoke("up", 20), town=N_UP)
S("meluk", at(246), "night", [A("aku", *AH, -20, "hollowShock", talk=False), A("ibu", AH[0] + 1.7, AH[1] - 0.4, -80, "worried", clips=[HELD("reachForward")], look=[-0.05, 0.02], talk=False)],
  cam([-3.2, 4.5, 22], [-1.2, 4.7, 30], push=0.05), vfx=[props(Wd.scarf_neck(AH[0] + 1.7, AH[1] - 0.4, -80))], town=N_UP)
S("nggaknyembur", at(251), "night", [], head_cam(HU, side=-5, dist=13, dy=-1, push=0.15), vfx=Wd.smoke("up", 30), town=N_UP)
S("menguap", at(255), "night", [], head_cam(HU, side=2, dist=11, dy=-0.5, push=0.08), vfx=[props(Wd.TOWN, Wd.TOWER, Wd.clock_hands(12), Wd.dragon("half", "up", yawn=True))], town=None)

# ================================================================ F. the reframe (257-290)
S("ngerti", at(257), "night", [A("aku", *AH, -10, "blank", faces=[(259, "hollowShock")], talk=True)], close(*AH, side=-1.2, whip=7), town=N_UP, sound="whoosh")
S("bencisuara", at(261), "night", [], cam([0, 44, 2], [-24, 36, 26], push=0.2), vfx=Wd.smoke("up", 20, op=0.4), town=("half", 12, "up"))
S("detak", at(266), "night", [], clock_cam(side=3, dist=12, dy=-2.5, push=0.3), town=("half", 12, "up"))
S("bukanbuatkita", at(273), "dusk", [], cam([0, 8, 0], [-6, 6, 36], push=0.2), crowds=FROZEN(19, "calm"), town=D_SLEEP)
S("buatdia", at(280), "dusk", [], head_cam(side=-6, dist=16, dy=1, push=0.2), town=D_SLEEP)
S("jammati", at(287), "night", [], clock_cam(side=-2, dist=8, push=0.3, shake=IMPACT(lf(290), 0.35)), town=("half", 12, "up"))

# ================================================================ G. the act (291-353)
S("lepas", at(291), "night", [A("aku", *AH, 20, "angryFrown", clips=[("presentPlate", 292)], talk=False), A("ibu", AH[0] + 2.6, AH[1] + 0.4, -40, "worried", look=[-0.05, 0], talk=False)],
  med(AH[0] + 1.3, AH[1], side=1, dist=10, push=0.22), vfx=[props([box((Wd.local(*AH, 20, -1.4, 2.0)[0], 3.1, Wd.local(*AH, 20, -1.4, 2.0)[1]), (0.5, 1.5, 0.22), "#d02a22", (0, 20, 0))])], town=N_UP)
S("lari", at(295), "night", [A("aku", -3, 26, None, "angryFrown", clips=[("runLeaning", -1000)], to=[-1.5, 13], talk=False)],
  track([-3, 3.8, 24], [-6, 4.5, 34], [1.5, 0, -12]), crowds=[crowd([-26, 6, -8, 28], 18, "water", 90, 20, mood="stunned"), crowd([6, 6, 26, 28], 18, "fire", -90, 21, mood="stunned")], town=N_UP)
S("tangga", at(297), "shaft", [], cam([1.5, 40, 1.0], [0.5, 1.5, 0.6], push=0.0, rise=18, fov=60), vfx=[props(Wd.stair_shaft())])
S("puncak", at(300), "belfry", [A("aku", 0, -2, 180, "worried", talk=False)], cam([0, 4, -14], [3, 9, 9], push=0.2), vfx=[props(Wd.belfry("both"))] + [EMBERS((0, 6, -14), 120, 0.16, (24, 12, 14))])
S("pintu", at(302), "belfry", [A("aku", -0.8, -7.5, 15, "hollowShock", look=[0.03, 0.02], talk=False)], cam([-1.2, 4.4, -13], [1.5, 4.0, 2], push=0.12), vfx=[props(Wd.belfry("both"))])
S("kecepetan", at(307), "belfry", [A("aku", 0, -2, 180, "nervous", faces=[(310, "worried")], talk=False)], cam([0, 4.75, -2], [0.8, 4.8, -9.5], push=0.04, shake=HICCUP(lf(308))), vfx=[props(Wd.belfry("both"))])
S("hik3a", at(311), "belfry", [A("aku", 0, -2, 180, "hollowShock", talk=False)], cam([0, 4.75, -2], [-1.6, 4.6, -8.8], push=0.03, shake=HICCUP(0)), vfx=[props(Wd.belfry("both"))], sound="hit")
S("hik3b", at(312), "belfry", [A("aku", 0, -2, 180, "nervous", talk=False)], cam([0, 4.6, -2], [-8, 5, -8], push=0.05, shake=HICCUP(0)), vfx=[props(Wd.belfry("both"))], sound="hit")
S("hik3c", at(313), "belfry", [A("aku", 0, -2, 180, "scream", talk=False)], cam([0, 4.75, -2], [1.8, 5, -8.6], push=0.03, shake=HICCUP(0)), vfx=[props(Wd.belfry("both"))], sound="hit")
S("merah", at(314), "belfry", [], cam(list(Wd.EYE_L), [-1.5, 5.2, -8], push=0.2), vfx=[props(Wd.belfry("both", "#ff3a1a")), EMBERS((-3, 6, -14), 160, 0.14, (14, 8, 8))])
S("panas", at(317), "belfry", [A("aku", 0, -2, 180, "scream", faces=[(320, "grittedAngry")], talk=False)], cam([0, 4.6, -2], [1.2, 4.7, -9.8], push=0.04, shake=RUMBLE(0, 60, 0.25)),
  vfx=[props(Wd.belfry("both", "#ff3a1a")), EMBERS((0, 4, -4), 90, 0.12, (8, 6, 6)), STEAM((0, 3, -2.5), 12, 1.8, "#d8d0c8", 0.35, 5, 1)])
S("tahan2", at(323), "kitchen", [A("ibu", -3.4, -4.6, 40, "dotSmile", faces=[(324, "eyesClosedTalk")], talk=True)], cam([-3.4, 4.7, -4.6], [0.6, 4.9, 2.2], push=0.06),
  vfx=[props(Wd.scarf_neck(-3.4, -4.6, 40))], lookOverrides={"post": LATE_POST}, sound="whoosh")
S("hitung2", at(325), "belfry", [A("aku", 0, -2, 180, "eyesClosedTalk", talk=True)], cam([0, 4.7, -2], [-0.8, 4.8, -9.6], push=0.05), vfx=[props(Wd.belfry("both", "#ff3a1a"))])
S("napas", at(329), "belfry", [A("aku", 0, -2, 180, "eyesClosedTalk", faces=[(331, "dotSmile")], talk=False)], cam([0, 4.7, -2], [0.4, 4.9, -9], push=0.06), vfx=[props(Wd.belfry("both", "#ff3a1a"))])
S("satu", at(332), "belfry", [A("aku", 0, -2, 180, "eyesClosedTalk", talk=True)], cam([0, 4.75, -2], [1.4, 4.8, -9.4], push=0.04, shake=HICCUP(lf(333))), vfx=[props(Wd.belfry("both", "#ff7a2a"))])
S("dua", at(334), "belfry", [], cam(list(Wd.EYE_L), [-0.5, 5.4, -8.5], push=0.06, shake=HICCUP(lf(335))), vfx=[props(Wd.belfry("both", "#ffb02a"))])
S("tiga", at(336), "belfry", [A("aku", 0, -2, 180, "dotSmile", talk=True)], cam([0, 4.75, -2], [-1.2, 4.8, -9.4], push=0.04, shake=HICCUP(lf(337))), vfx=[props(Wd.belfry("half", "#ffd23a"))])
S("pelan", at(338), "belfry", [A("aku", 0, -2, 180, "dotSmile", talk=False)], cam([0, 4.5, -10], [-15, 6, 2], push=0.2), vfx=[props(Wd.belfry("half"))])
S("keduabelas", at(343), "belfry", [A("aku", 0, -2, 180, "eyesClosedTalk", faces=[(346, "happyArcs")], talk=False)], cam([0, 4.7, -2], [0.6, 4.8, -9], push=0.05), vfx=[props(Wd.belfry("half"))])
S("nutup", at(347), "belfry", [], cam(list(Wd.EYE_L), [-1, 5.4, -9], push=0.15, shake=IMPACT(0, 0.25)), vfx=[props(Wd.belfry("closed"))], sound="hit")
S("ngorok", at(349), "belfry", [A("aku", 2, -3, 200, "happyArcs", faces=[(352, "bigHappy")], talk=False)], cam([0, 4, -12], [13, 6, 3], push=0.2),
  vfx=[props(Wd.belfry("closed")), STEAM((-1.9, 4.2, -9.2), 8, 1.2, "#e8e4e0", 0.4, 3, 0.4), STEAM((1.9, 4.2, -9.2), 8, 1.2, "#e8e4e0", 0.4, 3, 0.4)])

# ================================================================ H. coda (354-406)
S("dibenerin", at(354), "late", [A("darmo", 3, 22, -15, "bigHappy", clips=[("wave", 355)])], cam([1, 17, 0], [6.5, 3.4, 30], push=0.22, fov=55), crowds=SQUARE(22, "calm", 0.6), town=("closed", 4, "rest"), sound="whoosh")
S("tengahmalam", at(358), "belfry", [A("aku", 2, -3, 200, "dotSmile", talk=False)], cam([0, 4, -12], [-13, 6, 3], push=0.2), vfx=[props(Wd.belfry("closed"))])
S("duabelaskali", at(367), "belfry", [A("aku", 2, -3, 200, "happyArcs", faces=[(370, "laugh"), (373, "dotSmile")], talk=False)], cam([2, 4.7, -3], [3.2, 4.8, -10.5], push=0.04, shake=HICCUP(lf(368))),
  vfx=[props(Wd.belfry("closed")), STEAM((-1.9, 4.2, -9.2), 8, 1.2, "#e8e4e0", 0.4, 3, 0.4)])
S("nyenyak", at(372), "night", [], cam([0, 36, 0], [-40, 30, 60], push=0.15), vfx=Wd.smoke(n=10, color="#e8e4e0", op=0.3), town=("closed", 12, "rest"))
S("nggakada", at(376), "late", [A("anak1", -6, 12, -25, "bigHappy", clips=[("wave", 378)]), A("anak2", -12, 12, 25, "happyArcs"), A("aku", -9, 15, 0, "dotSmile", talk=False)],
  med(-9, 15, side=1, dist=11, push=0.18), crowds=SQUARE(23), town=("closed", 4, "rest"))
S("cadangan", at(385), "late", [A("aku", -12.5, 15, 15, "smug", faces=[(387, "bigHappy")])], close(-12.5, 15, side=1.8), crowds=SQUARE(23), town=("closed", 4, "rest"))
S("kamu", at(390), "dusk", [], cam([0, 34, 0], [60, 40, 100], push=0.25), crowds=SQUARE(24), town=D_SLEEP, shadow={"focus": [0, 0, 0], "extent": 90})
S("tanya", at(396), "dusk", [A("aku", -12.5, 15, 15, "neutralTalk", faces=[(399, "smug")], look=[0.02, 0])], close(-12.5, 15, side=1.2), crowds=SQUARE(24), town=D_SLEEP)
S("tahanakhir", at(402), "dusk", [A("aku", -12.5, 15, 15, "smug", faces=[(404, "neutralTalk")], look=[0.02, 0])], close(-12.5, 15, side=-1.6, dist=7.6), crowds=SQUARE(24), town=D_SLEEP)

# ================================================================ sound: the user's pack (punctuation) + story-world recordings
SFX_DIR = os.path.join(HERE, "..", "..", "sfx")
def sid(s): return s["id"].split("_", 1)[1]
BYID = {sid(s): s for s in shots}
def loc(s, word): return max(0, fr(word) - fr(s["cue"]))
def add(id, typ, at=0, word=None, **kw):
    s = BYID[id]; e = {"type": typ, "at": max(0, loc(s, word) + at if word is not None else at)}; e.update(kw); s.setdefault("sfx", []).append(e)
def layer(ids, typ, gain=0):
    for id in ids: add(id, typ, 0, dur="shot", gain=gain)

# whooshes from the pack instead of the synthetic one, alternating; transitions on a change of place or time
TRANS = ["rumah", "malam", "darmo", "tangga", "tahan2", "dibenerin", "kamu"]
k = 0
for s in shots:
    if sid(s) in TRANS:
        s.pop("sound", None); add(sid(s), "transition", gain=-3)
    elif s.get("sound") == "whoosh":
        del s["sound"]; add(sid(s), ["whoosh_air", "whoosh_short"][k % 2], gain=-2); k += 1
# a pop on every face change that the shot asks for (not the automatic ones added below), never the same pop twice in a row
POPS = ["pop_soft", "pop_c", "pop_b"]; k = 0
for s in shots:
    for a in s["actors"]:
        for f in a["faces"][1:]:
            if f["word"] > s["cue"]: add(sid(s), POPS[k % 3], word=f["word"], gain=-8); k += 1
# drums, fire, the dragon, the gears replace the synthetic hit
for id in ("dung1", "dung2"): BYID[id].pop("sound", None); add(id, "drum_hit", 1, gain=2)
BYID["dung3"].pop("sound", None); add("dung3", "drum_hit", 0, gain=2); add("dung3", "fire_burst", word=214, at=-10)
add("nyembur", "fire_burst", word=43, at=-2); add("wus", "fire_burst", 0, gain=1); add("wus", "crowd_panic", 6, dur=1.4, gain=2)
add("wus", "riser_burst", 0, lead=2.31, gain=-4)
BYID["meleleh"].pop("sound", None); add("meleleh", "fire_burst", 0)
BYID["patah"].pop("sound", None); add("patah", "metal_snap", word=188, gain=1)
add("bukamata", "growl", 0, gain=-2); add("bukamata", "riser_fear", 0, lead=7.15, gain=-6)
add("matakedua", "growl", word=174); add("matakedua", "riser_fear", 0, lead=7.15, gain=-6)
add("angkat", "growl", 0); add("angkat", "crowd_panic", 0, dur=2.0, gain=-2); add("merah", "growl", 0, gain=-2)
add("ngerti", "riser", 0, lead=1.84, gain=-5)
for id, g in (("ngorok", 0), ("nyenyak", -4), ("duabelaskali", -6)): add(id, "snore", 0, gain=g)
for id, g in (("asap", -4), ("orangitu", -4), ("utuh", -6), ("stik", -6)): add(id, "hiss", 0, gain=g)
add("dentang", "bell_toll", word=13, gain=-3); add("wali", "bell_toll", word=196, gain=-8); add("dibenerin", "bell_toll", word=357, gain=-4)
add("abu", "camera_shutter", word=71, gain=-3); add("hp", "bell_pop", 0, gain=-4); add("syal", "pop_soft_in", 0, gain=-4); add("lepas", "whoosh_quick", word=292, gain=-3)
# background layers, looped in step with the clock
layer(["kota", "pedagang", "mobil", "bayi", "ojan", "konten", "aku", "lahir", "tiapdetik", "ejek", "jamrusak", "seumur",
       "dibenerin", "nggakada", "cadangan", "kamu", "tanya", "tahanakhir"], "crowd_murmur", -4)
layer(["malam", "berhenti", "macet", "dentang0", "detak0", "kotadiam", "tengah", "cegukan", "hik1", "noleh", "meluk", "nggaknyembur",
       "menguap", "bencisuara", "detak", "jammati", "lepas", "lari", "nyenyak"], "crickets", -2)
layer(["puncak", "pintu", "kecepetan", "pelan", "keduabelas", "ngorok", "tengahmalam", "duabelaskali"], "crickets", -6)
layer(["utuh", "abu", "meleleh", "dung3", "stik"], "fire", 0); layer(["hp", "sebelah"], "fire", -6)
layer(["dentang", "duabelas", "ketiga", "jarum", "kenapa", "rumah", "syal", "tahan", "hitung", "tiapjam", "malam",
       "detak", "pelan", "keduabelas", "dibenerin", "tengahmalam"], "clock_tick", 2)
for s in shots:   # keep only sounds that exist on disk (a fetch can fail)
    if "sfx" in s:
        s["sfx"] = [x for x in s["sfx"] if os.path.exists(os.path.join(SFX_DIR, x["type"] + ".wav"))]
        if not s["sfx"]: del s["sfx"]

# every face stays alive: an actor left on one expression gets a second one half-way through a longer shot
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/naga-menara.wav", "names": ["Ojan", "Darmo", "Wali", "Ibu", "Nak"], "sfx": ["Wus", "Hik", "Dung"], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
