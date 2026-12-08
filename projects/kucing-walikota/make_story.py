"""Writes story.json for 'Kucing Adalah Wali Kota Di Sini'. One line per shot, with the word index it starts on.
usage: .venv/Scripts/python projects/kucing-walikota/make_story.py   (run from the studio folder)"""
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
WIND = {"sky": {"top": "#5a6a8a", "horizon": "#c8a890", "gradientHeight": 0.5, "haze": "#d8b8a0", "hazeHeight": 0.08, "cloudLight": "#e8d0c0", "cloudDark": "#5a5a70", "cloudCover": 0.72, "cloudScale": 1.1, "cloudSeed": 9},
        "fog": {"color": "#b8a898", "density": 0.003},
        "lights": {"hemi": {"sky": "#c8b0b0", "ground": "#5a4038", "intensity": 1.05}, "key": {"color": "#ffd0b0", "intensity": 2.3, "from": [0.4, 0.45, 0.8], "shadow": True}}}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.34, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0.02], "gain": [0.98, 0.97, 1.0], "gamma": 1, "vignette": 0}}
NIGHT = {"post": NIGHT_POST, "fog": {"color": "#22202e", "density": 0.004},
         "lights": {"hemi": {"sky": "#7a7a9a", "ground": "#2a2028", "intensity": 1.5}, "key": {"color": "#e0e4ff", "intensity": 2.3, "from": [0.35, 0.6, 0.8], "shadow": True}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.85, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}
LATE = {"sky": BLUE_SKY, "fog": {"color": "#e8d8c8", "density": 0.0022}, "post": LATE_POST,
        "lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.8}, "key": {"color": "#ffe2c0", "intensity": 2.4, "from": [0.5, 0.42, 0.7], "shadow": True}}}
KITCH = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
GRASS = {"houses": {"count": 0}, "ground": {"dark": "#3a6a2a", "light": "#6a9a4a", "straw": "#8ab060", "strawCount": 300, "repeat": 60}}
SCENES = {
    "day":     dict(set="nightField", setParams=GRASS, look="DAY_SUN", lookOverrides=DAY),
    "wind":    dict(set="nightField", setParams=GRASS, look="DUSK_MAGENTA", lookOverrides=WIND),
    "dusk":    dict(set="nightField", setParams=GRASS, look="DUSK_MAGENTA", lookOverrides=DUSK),
    "night":   dict(set="nightField", setParams=GRASS, look="NIGHT_EMBER", lookOverrides=NIGHT),
    "late":    dict(set="nightField", setParams=GRASS, look="DAY_SUN", lookOverrides=LATE),
    "kitchen": dict(set="kitchen", setParams={"chairs": [{"x": 2, "z": -6, "yaw": -20}], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH, shadow={"focus": [-4, 3, -3], "extent": 26}),
}
TOWN = {"day": Wd.town(roof_cats=1), "wind": Wd.town(roof_cats=2, look_up=True)}
TOWN["late"] = TOWN["dusk"] = TOWN["night"] = TOWN["day"]


# ---------------------------------------------------------------- helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan",
        "eyesClosedTalk": "neutralTalk"}
HELD = lambda clip: (clip, -990)
def face_to(x, z, tx, tz): return round(math.degrees(math.atan2(tx - x, tz - z)), 1)


def cam(target, frm, push=0.25, whip=None, shake=None, fov=47, rise=0, pan=None, to=None):
    """near shots (closer than 9.5 studs) creep in at most 6 % and drift sideways 1.3 studs; others push in `push`"""
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.06) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to:
        dx, dz = t[0] - p0[0], t[2] - p0[2]; L = math.hypot(dx, dz) or 1
        sgn = -1 if len(shots) % 2 else 1; drift = 1.3 if near else 0.9
        p1[0] += -dz / L * drift * sgn; p1[2] += dx / L * drift * sgn
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys += [{"u": 1, "pos": p1, "target": pan if pan else t, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, yaw=0, dist=11.5, side=3.0, h=4.4, ty=3.9, **kw):
    """medium shot of an actor at (x, z) seen from in front of their facing yaw, offset `side` to their left"""
    cx, cz = Wd.local(x, z, yaw, side, dist); return cam([x, ty, z], [cx, h, cz], **kw)
def close(x, z, yaw=0, dist=8.0, side=1.6, h=4.8, ty=4.7, **kw):
    cx, cz = Wd.local(x, z, yaw, side, dist); return cam([x, ty, z], [cx, h, cz], **kw)
def track(target, frm, delta, push=0.0, shake=None, fov=47):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": fov, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0, a=0.5: [{"f0": f, "f1": f + 10, "ampDeg": [a, a], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50, a=0.5: [{"f0": f, "f1": f + n, "ampDeg": [0.04, a], "mode": "alt", "bursts": 2}]
def props(*groups): return {"type": "props", "items": [dict(i) for g in groups for i in g]}
def crowd(area, n, pal="water", facing=0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "seed": seed, **kw}
STEAM = lambda pos, n=14, size=3, color="#3a3634", op=0.5, rise=6, spread=2: {"type": "steam", "pos": list(pos), "count": n, "spread": spread, "rise": rise, "size": size, "color": color, "opacity": op}
DUST = lambda pos, n=16, spread=6: STEAM(pos, n, 2.2, "#d8c8b0", 0.35, 1.5, spread)     # blown dust and fish-market haze: a moving effect for still shots
SNEEZE = lambda pos: STEAM(pos, 12, 0.55, "#f4f2ee", 0.65, 0.5, 0.6)

# market crowds: walkers in the aisles (x -9..9) and between the stall rows; the front band stays out of the camera
def MARKET(seed=1, mood="calm", walk=0.5, n=10, run=False, facing=180, zone=None):
    """zone 'back' keeps the crowd north of z -12, 'front' south of z 12: for close shots, so nobody stands between camera and actor"""
    w = dict(mood=mood, walk=walk, bothWays=not run, run=run)
    if zone:
        z0, z1 = (-26, -12) if zone == "back" else (12, 26)
        return [crowd([-8, z0, 8, z1], n, "water", facing, seed, **w), crowd([15.5, z0, 19.5, z1], n // 2, "fire", facing, seed + 2, **w),
                crowd([-19.5, z0, -15.5, z1], n // 2, "water", facing, seed + 3, **w)]
    return [crowd([-8, -26, 8, -8], n, "water", facing, seed, **w), crowd([-8, -4, 8, 4], n // 2, "fire", facing, seed + 1, **w),
            crowd([15.5, -26, 19.5, 26], n // 2, "fire", facing, seed + 2, **w), crowd([-19.5, -26, -15.5, 26], n // 2, "water", facing, seed + 3, **w)]
STREET = lambda seed=1, mood="calm": [crowd([-4, 90, 4, 120], 10, "water", 0, seed, mood=mood, walk=0.6, bothWays=True)]
GUTTER = [box((5.6, 0.04, 80), (0.9, 0.08, 120), "#3a3632"), box((6.2, 0.25, 80), (0.3, 0.5, 120), "#a8a090")]
BX, BY, BZ = Wd.BELANG_POS
BEL = lambda eyes="closed", mouth=False: Wd.belang(BX, BY, BZ, eyes=eyes, mouth=mouth)
HEAD = (0.0, 21.8, -35.0)          # Si Belang's face centre
POST = [box((38.5 + k * 1.1, 3.2 - (k % 2) * 0.9, 0.56), (0.9, 1.1, 0.04), "#f4f2ee") for k in range(4)] + \
       [box((38.5 + k * 1.1, 3.35 - (k % 2) * 0.9, 0.59), (0.5, 0.55, 0.03), ["#8a6a4a", "#5a5a5a", "#a87a5a", "#6a4a3a"][k]) for k in range(4)]
SEA = {"type": "water", "pos": [0, 0.06, 260], "size": [700, 220]}


def spray(x0, y0, z0, x1, y1, z1, n=14):
    """a jet of water from a hose: white-blue drops along an arc, and spray where it lands"""
    it = []
    for k in range(n):
        t = k / (n - 1); arc = 4 * t * (1 - t) * 2.5
        it.append(box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + arc, z0 + (z1 - z0) * t), (0.35, 0.35, 0.35), "#cfe8f8" if k % 2 else "#8ac8f0", glow=0.2))
    return it


CUE = [0]
def at(cue): CUE[0] = cue; return cue
def lf(word): return fr(word) - fr(CUE[0])


def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, town=True, belang="closed", **over):
    """town: put the town (and Si Belang on the roof) in the shot; belang: closed, open, angry, ngeong, None (not on the roof)"""
    vfx = list(vfx)
    if town and scene != "kitchen":
        vfx = [props(TOWN[scene], BEL("angry", True) if belang == "ngeong" else BEL(belang) if belang else [])] + vfx
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
        elif "talk" not in a and i == 0 and a["faces"][0]["v"] in TALKERS and a["character"] in ("aku", "nenek", "ibu"): a["talk"] = True
    s = {"id": f"{len(shots) + 1:03d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    s.setdefault("shadow", {"focus": [0, 0, 6], "extent": 70})
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    shots.append(s)


WIDE = {"focus": [0, 0, -10], "extent": 120}
# ================================================================ A. the law (0-64)
S("kota", at(0), "day", [], cam([0, 10, -14], [70, 58, 110], push=0.3), crowds=MARKET(1), sound="whoosh", shadow=WIDE)
S("walikota", at(3), "day", [], cam([0, 16, -40], [16, 4.5, 6], push=0.25, fov=55), crowds=MARKET(1), vfx=[DUST((2, 1, -10), 10, 10)])
S("namanya", at(7), "day", [], cam(list(HEAD), [9, 24, -14], push=0.2), shadow={"focus": [0, 14, -40], "extent": 40})
S("raksasa", at(10), "day", [A("warga2", 3, -27, 180, "happyArcs", talk=False)], cam([0, 17, -42], [10, 1.6, -18], push=0.22, fov=62), crowds=MARKET(2))
S("atap", at(13), "day", [], cam([0, 18, -44], [-26, 26, -8], push=0.2), vfx=[DUST((-10, 15, -30), 10, 8)], shadow={"focus": [0, 14, -40], "extent": 50})
S("aturan", at(18), "day", [], cam([0, 3, -2], [-5, 9, 30], push=0.28), crowds=MARKET(3), vfx=[DUST((0, 1, 10), 14, 10)])
K1 = (5.0, 3.0)    # a crate with a kitten on it; warga1 bows to it
S("tiapketemu", at(21), "day", [A("warga1", 5, 6.4, 180, "bigHappy", clips=[("bow", 25)], talk=False)], med(5, 5, 90, dist=8.5, side=-1.5, ty=2.8, h=3.6),
  vfx=[props(Wd.fish_crate(5, 3, 0.14, 0), Wd.kitten(5, 3.05, 0, 0.82))], crowds=MARKET(4))
S("apaaja", at(27), "day", [], cam([-3, 2.3, 12], [1.5, 2.6, 18], push=0.06),
  vfx=[props(Wd.fish_cart(-3, 12, 0), Wd.cat(-3.6, 12.2, 20, 1.0, 2.7, coat="grey"), Wd.cat(-1.6, 11.8, -15, 0.9, 1.5, coat="black"))], crowds=MARKET(5))
STALL_X = -13.0
S("ibuibu", at(30), "day", [A("penjual", -15.6, -6, 90, "dotSmile", clips=[("bow", 33)], talk=False), A("ibu", -10.2, -5.0, -100, "happyArcs", clips=[("bow", 33)], talk=False)],
  cam([-11.5, 3.2, -5.5], [-19.2, 4.8, -10.5], push=0.22), vfx=[props(Wd.cat(-13, -6.2, 60, 0.9, 1.8, coat="orange"), [box((-12.55, 2.75, -5.95), (0.5, 0.12, 0.16), "#c8d0d8", (0, 60, 0))])], crowds=MARKET(6, zone="front"))
S("nyolong", at(36), "day", [], cam([-13, 2.6, -6.2], [-10.8, 3.0, -3.4], push=0.06),
  vfx=[props(Wd.cat(-13, -6.2, 50, 0.9, 1.8, coat="orange"), [box((-12.6, 2.75, -5.85), (0.5, 0.12, 0.16), "#c8d0d8", (0, 50, 0))]), DUST((-12, 3, -5), 8, 3)], crowds=MARKET(6))
S("polisi", at(39), "day", [A("polisi", 3.6, 80, 90, "neutralTalk", clips=[("bow", 41)], talk=False)], med(3.6, 80, 90, dist=10, side=3, ty=3.4),
  vfx=[props(GUTTER, Wd.kitten(5.6, 80.4, -90, -0.1))], crowds=STREET(1), shadow={"focus": [2, 0, 80], "extent": 30})
S("selokan", at(43), "day", [A("polisi", 3.6, 80, 90, "happyArcs", clips=[HELD("bow")], talk=False)], cam([5.6, 0.5, 80.4], [4.4, 1.1, 84.5], push=0.06),
  vfx=[props(GUTTER, Wd.kitten(5.6, 80.4, -60, -0.1))], shadow={"focus": [4, 0, 80], "extent": 20})
WX, WZ = -86.0, -14.0    # the wedding tent
S("pengantin", at(47), "day", [A("pengantinP", WX - 1.3, WZ - 2.6, 0, "bigHappy", clips=[("bow", 48)], talk=False), A("pengantinW", WX + 1.3, WZ - 2.6, 0, "happyArcs", clips=[("bow", 48)], talk=False)],
  cam([WX, 3.2, WZ - 2], [WX + 3, 4.4, WZ + 11], push=0.22), vfx=[props(Wd.cat(WX + 0.5, WZ + 0.6, 90, 1.0, 0.0, coat="black"))],
  crowds=[crowd([WX - 7.5, WZ - 1, WX - 5, WZ + 5], 5, "fire", 90, 7, mood="calm"), crowd([WX + 5, WZ - 1, WX + 7.5, WZ + 5], 5, "water", -90, 8, mood="calm")],
  shadow={"focus": [WX, 0, WZ], "extent": 30})
S("pesta", at(52), "day", [A("warga3", WX - 3, WZ + 2.4, 90, "happyArcs", clips=[("bow", 52)], talk=False), A("warga4", WX + 3, WZ + 2.6, -90, "dotSmile", clips=[("bow", 53)], talk=False)],
  cam([WX, 0.9, WZ + 2.5], [WX - 0.8, 1.5, WZ + 8.5], push=0.06), vfx=[props(Wd.cat(WX, WZ + 2.5, 0, 1.0, 0.0, coat="black"))], shadow={"focus": [WX, 0, WZ], "extent": 30})
S("yanggak", at(56), "day", [], cam([0, 3, 8], [-16, 30, -48], push=0.2), crowds=MARKET(8))
S("belangbuka", at(59), "day", [], cam(list(HEAD), [-8, 22.5, -16], push=0.12), belang="open", shadow={"focus": [0, 14, -40], "extent": 40})
S("ngeong", at(61), "day", [], cam(list(HEAD), [5, 20.5, -18], push=0.18, shake=IMPACT(0, 0.6)), belang="ngeong", sound="hit", shadow={"focus": [0, 14, -40], "extent": 40})

# ================================================================ B. Pak Broto (65-93)
BR = (1.5, 66.0)
PARCEL = lambda x, z: props(Wd.parcel(x + 0.9, z + 0.4, 2.2, 0))
S("broto", at(65), "day", [A("broto", BR[0], BR[1], 180, "angryTalk", clips=[("walk", -1000)], to=[BR[0], 61], talk=False)],
  track([BR[0], 3.8, 64], [BR[0] + 2.5, 4.6, 53.5], [0, 0, -4]), vfx=[dict(PARCEL(*BR), follow=0)], crowds=STREET(2), shadow={"focus": [2, 0, 60], "extent": 30})
S("kurir", at(68), "day", [A("broto", BR[0], 61, 180, "worried", clips=[("walk", -1000)], to=[BR[0], 57.5], talk=False)],
  track([BR[0], 4.6, 60], [BR[0] - 1.6, 4.8, 52.5], [0, 0, -3.5]), vfx=[dict(PARCEL(BR[0], 61), follow=0)], shadow={"focus": [2, 0, 58], "extent": 24})
KT = (4.2, 55.0)
S("buru", at(71), "day", [A("broto", BR[0], 58, 180, "worried", clips=[("walk", -1000)], to=[BR[0], 55.5], talk=False)], cam([KT[0], 0.8, KT[1]], [KT[0] - 0.4, 1.3, KT[1] - 4.6], push=0.06),
  vfx=[props(Wd.kitten(*KT, 200, 0.1, "orange"))], shadow={"focus": [3, 0, 55], "extent": 20})
S("lewat", at(73), "day", [A("broto", BR[0], 58.5, 180, "angryTalk", clips=[("walk", -1000)], to=[BR[0], 51], talk=False)],
  cam([2.8, 2.4, 55], [14, 3.6, 57], push=0.2), vfx=[props(Wd.kitten(*KT, 270, 0.1, "orange")), dict(PARCEL(BR[0], 58.5), follow=0)], crowds=STREET(3), shadow={"focus": [3, 0, 55], "extent": 24})
S("ngeong2", at(79), "day", [], cam(list(HEAD), [-4, 18.5, -17], push=0.16, shake=IMPACT(0, 0.7)), belang="ngeong", sound="hit", shadow={"focus": [0, 14, -40], "extent": 40})
S("helm", at(80), "day", [], cam([BR[0], 0.5, 52], [BR[0] + 3.5, 2.2, 57.5], push=0.08, shake=IMPACT(lf(81), 0.35)),
  vfx=[props(Wd.helmet(BR[0], 52, 0.1), Wd.parcel(BR[0] + 1.2, 52.8, 0.1, 25)), DUST((BR[0], 0.3, 52), 10, 1.5)], shadow={"focus": [2, 0, 53], "extent": 20})
S("bawahhelm", at(84), "day", [], cam([BR[0], 0.35, 52.3], [BR[0] - 1.6, 1.2, 55.4], push=0.06),
  vfx=[props(Wd.helmet(BR[0], 52, 0.1), Wd.parcel(BR[0] + 1.2, 52.8, 0.1, 25)), DUST((BR[0], 0.3, 52.4), 6, 1)], shadow={"focus": [2, 0, 53], "extent": 16})
S("tikus", at(89), "day", [], cam([BR[0] - 0.3, 0.4, 53], [BR[0] + 1.0, 1.1, 56.0], push=0.06),
  vfx=[props(Wd.helmet(BR[0], 52, 0.1), Wd.mouse(BR[0] - 0.3, 52.9, 10, 0.1, 2.0, mustache=True), Wd.parcel(BR[0] + 1.2, 52.8, 0.1, 25))], shadow={"focus": [2, 0, 53], "extent": 16})
S("kumis", at(92), "day", [], cam([BR[0] - 0.3, 0.5, 53.6], [BR[0] - 1.6, 0.95, 56.0], push=0.06),
  vfx=[props(Wd.helmet(BR[0], 52, 0.1), Wd.mouse(BR[0] - 0.3, 53.1, 15, 0.1, 2.0, mustache=True))], crowds=STREET(4, "stunned"), shadow={"focus": [2, 0, 53], "extent": 16})

# ================================================================ C. the hundred mice, the cheese, the wind season (94-133)
S("seratus", at(94), "dusk", [], cam([0, 0.5, 2], [9, 7, 22], push=0.25), vfx=[props(Wd.mice(60, [-8, -10, 8, 14], 0.14, 5))], shadow={"focus": [0, 0, 4], "extent": 40})
S("hilang", at(100), "day", [A("buBroto", 41.6, 2.4, face_to(41.6, 2.4, 37.2, 12.5), "worried", talk=False)], cam([40.6, 3.4, 1.2], [37.2, 4.4, 12.5], push=0.22), vfx=[props(POST)], shadow={"focus": [40, 0, 2], "extent": 20})
S("tiapmalam", at(105), "night", [], cam([0, 0.6, 48], [2.5, 1.5, 62], push=0.25), vfx=[props(Wd.mice(26, [-4, 40, 4, 56], 0.1, 8))], shadow={"focus": [0, 0, 50], "extent": 30})
S("pulang", at(109), "night", [], cam([-39.4, 0.8, 26], [-34.5, 2.2, 31], push=0.08),
  vfx=[props(Wd.mouse(-38.6, 27.5, -90, 0.0, 2.0), Wd.mouse(-37.2, 26.6, -70, 0.0, 2.0))], shadow={"focus": [-40, 0, 26], "extent": 20})
S("masing", at(111), "night", [], cam([-20, 2, 30], [10, 9, 42], push=0.22),
  vfx=[props(Wd.mice(22, [-40, 18, 10, 38], 0.1, 9))], shadow={"focus": [-12, 0, 30], "extent": 40})
S("istri", at(113), "night", [A("buBroto", -37.6, 14.4, 152, "dotSmile", clips=[("reachForward", 116)], talk=False)], cam([-38.2, 3.0, 14.0], [-34.6, 4.0, 8.6], push=0.22),
  vfx=[props(Wd.cheese(-38.8, 14.0, 0.14))], shadow={"focus": [-40, 0, 14], "extent": 20})
S("keju", at(118), "night", [], cam([-38.8, 0.4, 14.0], [-35.6, 1.3, 15.6], push=0.06),
  vfx=[props(Wd.cheese(-38.8, 14.0, 0.14), Wd.mouse(-37.9, 13.3, -60, 0.14, 2.0, mustache=True))], shadow={"focus": [-39, 0, 14], "extent": 14})
S("musimangin", at(122), "wind", [], cam([-44, 11, 14], [-24, 12, 36], push=0.25), vfx=[DUST((-34, 9, 22), 20, 10)], shadow={"focus": [-44, 0, 20], "extent": 40}, belang="open", sound="whoosh")
S("naikatap", at(128), "wind", [], cam([44, 11.5, -6], [30, 2.2, 6], push=0.25, fov=55), vfx=[DUST((36, 8, 0), 16, 8)], shadow={"focus": [44, 0, 0], "extent": 40}, belang="open")
S("langit", at(131), "wind", [], cam([24, 12.2, 44], [21.6, 11.4, 50.5], push=0.06), vfx=[props(Wd.cat(24, 44.6, 0, 1.6, 11.25, coat="tabby", look_up=True)), DUST((24, 13, 46), 8, 3)],
  shadow={"focus": [24, 8, 44], "extent": 20}, belang="open")

# ================================================================ D. the narrator, the nickname, Grandma (134-167)
AK = (-3.0, 9.0)
S("masalahnya", at(134), "day", [A("aku", *AK, 10, "deadpan", faces=[(136, "worried")])], med(*AK, 10, side=2.5, whip=8), crowds=MARKET(10), vfx=[DUST((-2, 1, 4), 8, 6)], sound="whoosh")
S("tiapnunduk", at(138), "day", [A("aku", *AK, 90, "nervous", clips=[("bowSneeze", 139)], faces=[(141, "scream")])], med(AK[0], AK[1], 90, dist=9, side=-3.0, ty=3.4),
  vfx=[props(Wd.cat(AK[0] + 2.2, AK[1], -90, 0.9, 0.14, coat="orange")), SNEEZE((AK[0] + 1.6, 3.6, AK[1]))], crowds=MARKET(10))
S("bersinku", at(142), "day", [A("aku", *AK, 10, "scream", clips=[("sneeze", 142)], faces=[(145, "blank")])], close(*AK, 10, side=1.4, shake=IMPACT(lf(142) + 10, 0.8)),
  vfx=[SNEEZE((AK[0] + 0.5, 3.7, AK[1] + 2.0))], crowds=MARKET(10, zone="back"))
S("genteng", at(146), "day", [], cam([-44, 11, 26], [-22, 12, 46], push=0.2, shake=RUMBLE(0, 40, 0.6)), vfx=[DUST((-44, 11.5, 26), 14, 5), DUST((-44, 11.5, 14), 10, 5)], crowds=MARKET(10))
S("anakanak", at(150), "day", [A("anak1", 1, 5, -40, "laugh", clips=[("pointUp", 152)], talk=False), A("anak2", 3.4, 6.4, -60, "laugh", talk=False)],
  med(2.2, 5.6, -50, dist=10, side=1.5), crowds=MARKET(11))
S("hatchi", at(153), "day", [A("aku", *AK, 40, "deadpan", faces=[(154, "angryFrown")], talk=False)], close(*AK, 40, side=-1.2), crowds=MARKET(11), vfx=[DUST((-2, 2, 12), 6, 4)])
S("nenek", at(155), "kitchen", [A("nenek", -3.4, -4.6, 40, "dotSmile", faces=[(157, "neutralTalk")]), A("aku", -6, -3, 60, "neutralTalk", talk=False)],
  cam([-4.6, 4.3, -3.8], [4.5, 4.7, 5.5], push=0.22), vfx=[STEAM((-1.2, 3.2, -6.5), 10, 1.2, "#f4f0ea", 0.3, 3, 0.3)], sound="whoosh", town=False)
S("kalau", at(160), "kitchen", [A("nenek", -3.4, -4.6, 40, "eyesClosedTalk", faces=[(164, "neutralTalk")], clips=[("pointUp", 162)])], cam([-3.4, 4.7, -4.6], [1.4, 4.9, 1.6], push=0.06),
  vfx=[STEAM((-1.2, 3.2, -6.5), 10, 1.2, "#f4f0ea", 0.3, 3, 0.3)], town=False)
S("barulihat", at(165), "kitchen", [A("aku", -6, -3, 60, "worried", look=[0.04, -0.02], talk=False)], cam([-6, 4.7, -3], [0.4, 4.8, 1.8], push=0.06), town=False)

# ================================================================ E. the wind and the bird (168-220)
IB = (3.0, 6.0)     # Ibu in the market aisle
S("sampai", at(168), "wind", [], cam([0, 6, 0], [60, 40, 90], push=0.3, shake=RUMBLE(0, 60, 0.25)), crowds=MARKET(12, walk=0.6), vfx=[DUST((0, 4, 10), 30, 30)], belang="open", sound="whoosh", shadow=WIDE)
S("angin", at(171), "wind", [], cam([-13, 3.6, 6], [-6, 3.6, 18], push=0.22, shake=RUMBLE(0, 40, 0.3)), crowds=MARKET(12, walk=0.6), vfx=[DUST((-10, 2, 10), 20, 8)], belang="open")
S("bayangan", at(175), "wind", [], cam([0, 14, -10], [8, 4, 26], push=0.2), vfx=[props(Wd.bird(0, 30, -20, pitch=6), Wd.bird_shadow(0, 2, s=5.0)), DUST((0, 1, 12), 14, 6)], crowds=MARKET(13, "stunned", 0.0), belang="open")
S("lewatatas", at(177), "wind", [A("ibu", *IB, 20, "worried", faces=[(179, "hollowShock")], look=[0, 0.07], talk=False)], close(*IB, 20, side=-1.6, ty=4.8, h=4.2),
  crowds=MARKET(13, "stunned", 0.0, zone="front"), belang="open")
BIRD_HI = lambda z=-6, y=26, pitch=12: Wd.bird(0, y, z, pitch=pitch)
S("burung", at(181), "wind", [], cam([0, 24, -6], [5, 2.6, 30], push=0.22, fov=60, shake=RUMBLE(0, 40, 0.4)), vfx=[props(BIRD_HI())], crowds=MARKET(13, "panic", 0.0), belang="angry")
S("sayap", at(183), "wind", [], cam([0, 18, 40], [-2, 3, 84], push=0.25, fov=55), vfx=[props(Wd.bird(0, 18, 40, pitch=6))], crowds=STREET(5, "panic"), belang="angry")
PM = (-5.0, -14.0)
S("pemadam", at(186), "wind", [A("pemadam", PM[0], PM[1], 20, "grittedAngry", clips=[HELD("reachForward")], talk=False), A("pemadam2", PM[0] + 2.4, PM[1] + 0.4, 10, "angryTalk", clips=[HELD("reachForward")], talk=False)],
  cam([-1, 12, -2], [12, 4, 14], push=0.15, fov=58),
  vfx=[props(spray(PM[0] + 0.6, 3.2, PM[1] + 1.4, 2, 18, 4), spray(PM[0] + 3, 3.2, PM[1] + 1.8, 3.5, 18.5, 5), BIRD_HI(6, 21, 4)), STEAM((2.5, 19, 5), 20, 1.6, "#e8f4fc", 0.6, 1, 2)], belang="angry")
S("bulu", at(191), "wind", [], cam([0, 21.5, 7], [7, 17.5, 20], push=0.06), vfx=[props(Wd.bird(0, 21, 6, pitch=4), spray(-3, 12, 8, 0.6, 20.8, 7.4, 8)), STEAM((0.5, 21, 7.5), 24, 1.4, "#e8f4fc", 0.6, 0.6, 1.5)], belang="angry")
PL = (6.0, -2.0)
S("polisi2", at(194), "wind", [A("polisi", *PL, 20, "angryTalk", clips=[HELD("handUpQuick")], talk=False)], close(*PL, 20, side=1.4),
  vfx=[props(Wd.whistle(PL[0] + 0.25, 4.35, PL[1] + 0.7))], crowds=MARKET(14, "panic", 0.0, zone="back"), belang="angry")
S("peduli", at(198), "wind", [], cam([0, 23, 4], [-6, 22, 13], push=0.06), vfx=[props(Wd.bird(0, 22, 0, pitch=0)), DUST((-2, 24, -4), 10, 4)], belang="angry")
S("belangngeong", at(202), "wind", [], cam(list(HEAD), [-7, 21, -16], push=0.15, shake=RUMBLE(0, 50, 0.35)), vfx=[DUST((0, 22, -30), 20, 8)], belang="ngeong", shadow={"focus": [0, 14, -40], "extent": 40})
S("kalah", at(208), "wind", [], cam([0, 20, -30], [8, 6, 30], push=0.15), vfx=[props(Wd.bird(0, 27, -8, pitch=8)), DUST((2, 12, 10), 20, 10)], belang="ngeong")
S("nukik", at(213), "wind", [], cam([0, 14, 2], [3, 3.2, 26], push=0.3, fov=60, shake=RUMBLE(0, 40, 0.6)), vfx=[props(Wd.bird(0, 16, -2, pitch=30, talons=True), Wd.bird_shadow(0, 10))],
  crowds=MARKET(15, "panic", 0.0, run=True), belang="angry", sound="whoosh")
S("kearahibu", at(218), "wind", [A("ibu", *IB, 180, "hollowShock", look=[0, 0.08], talk=False)], cam([0, 10, -4], [IB[0] + 3.5, 2.2, IB[1] + 5], push=0.2, shake=RUMBLE(0, 30, 0.4)),
  vfx=[props(Wd.bird(0, 14, -6, pitch=32, talons=True), Wd.bird_shadow(IB[0], IB[1] + 1))], belang="angry")

# ================================================================ F. the reframe (221-247)
S("ngerti", at(221), "wind", [A("aku", -3, 14, 160, "hollowShock", faces=[(223, "blank")], look=[0.03, 0.05])], close(-3, 14, 160, side=-1.2, whip=7), crowds=MARKET(15, "panic", 0.0), belang="angry", sound="whoosh")
S("dihormati", at(225), "wind", [], cam([44, 11.5, 14], [20, 14, 40], push=0.15), vfx=[DUST((34, 6, 26), 16, 8)], belang="open")
S("ngajarin", at(230), "wind", [A("warga1", 5, 6.4, 180, "happyArcs", clips=[HELD("bow")], talk=False)], cam([5, 5, 4.5], [9.5, 3.2, -4], push=0.2),
  vfx=[props(Wd.fish_crate(5, 3, 0.14, 0), Wd.kitten(5, 3.05, 0, 0.82), Wd.bird(5, 11, 4, s=2.2, pitch=0, talons=True))], belang="angry")
S("tikuskecil", at(234), "wind", [], cam([-12.6, 0.4, 9], [-6, 6, 15], push=0.06), vfx=[props(Wd.mice(8, [-14, 5, -11.6, 9], 0.1, 12), Wd.bird(-4, 24, 2, pitch=10))], belang="angry")
S("menghukum", at(242), "wind", [], cam(list(HEAD), [8, 23.5, -15], push=0.15), belang="open", vfx=[DUST((0, 22, -30), 16, 8)], shadow={"focus": [0, 14, -40], "extent": 40})
S("menyembunyikan", at(246), "wind", [], cam([-37.9, 0.5, 13.3], [-34.6, 1.3, 15.2], push=0.06),
  vfx=[props(Wd.cheese(-38.8, 14.0, 0.14), Wd.mouse(-38.3, 13.0, -80, 0.14, 2.0, mustache=True), Wd.bird_shadow(-36, 18))], belang="open")

# ================================================================ G. the act (248-311)
FC = (-3.0, 12.0)          # the fish cart; the kitten is under it; the narrator stands south of it
AQ = (-3.0, 15.2)
KIT_UP = lambda x=AQ[0], z=AQ[1]: Wd.kitten(x, z + 0.2, 0, 5.6, "orange", s=0.8)    # held in both hands over the head
S("dibawah", at(248), "wind", [], cam([FC[0] + 0.2, 0.5, FC[1]], [FC[0] + 4.6, 0.8, FC[1] + 0.8], push=0.06),
  vfx=[props(Wd.fish_cart(FC[0], FC[1], 0), Wd.kitten(FC[0] + 1.0, FC[1], 90, 0.1, "orange", eyes="open", s=0.8)), DUST((FC[0] - 3, 0.5, FC[1] - 4), 8, 3)], crowds=MARKET(16, "panic", 0.0, run=True), belang="angry")
S("angkat", at(255), "wind", [A("aku", *AQ, 180, "angryFrown", clips=[("liftHigh", 256)])], cam([AQ[0], 6, AQ[1]], [AQ[0] + 3, 2.2, AQ[1] - 9], push=0.22, fov=55),
  vfx=[props(Wd.fish_cart(FC[0], FC[1], 0), KIT_UP())], crowds=MARKET(16, "panic", 0.0, run=True), belang="angry")
S("gatal", at(258), "wind", [A("aku", *AQ, 180, "nervous", clips=[HELD("liftHigh")], faces=[(260, "disgust")])], close(*AQ, 180, side=1.0, ty=5.2, h=5.0),
  vfx=[props(KIT_UP())], crowds=MARKET(16, "panic", 0.0, run=True), belang="angry")
S("panik", at(262), "wind", [A("warga5", -2, -3, 30, "scream", talk=False), A("warga6", 3, -6, -40, "scream", talk=False), A("penjual", -6, -9, 10, "hollowShock", talk=False)],
  cam([0, 3.5, -6], [4, 6, 10], push=0.25), vfx=[props(Wd.bird(0, 20, -14, pitch=18, talons=True))], crowds=MARKET(17, "panic", 0.8, run=True, zone="back"), belang="angry")
S("nggaklihat", at(266), "wind", [A("aku", *AQ, 180, "nervous", clips=[HELD("liftHigh")])], cam([AQ[0], 4, AQ[1]], [AQ[0] + 6, 14, AQ[1] + 16], push=0.25),
  vfx=[props(Wd.fish_cart(FC[0], FC[1], 0), KIT_UP())], crowds=MARKET(18, "panic", 0.8, run=True), belang="angry")
S("nenek2", at(270), "kitchen", [A("nenek", -3.4, -4.6, 40, "eyesClosedTalk")], cam([-3.4, 4.7, -4.6], [0.4, 4.9, 2.4], push=0.06), town=False, lookOverrides={"post": LATE_POST}, sound="whoosh")
S("napas", at(276), "wind", [A("aku", *AQ, 180, "eyesClosedTalk", clips=[HELD("liftHigh")], faces=[(278, "nervous")], talk=False)], close(*AQ, 180, side=-1.0, ty=5.0),
  vfx=[props(KIT_UP())], belang="angry")
S("HATCHI", at(279), "wind", [A("aku", *AQ, 180, "scream", clips=[HELD("liftHigh")], talk=False)], cam([AQ[0], 4.8, AQ[1]], [AQ[0] - 3, 4.2, AQ[1] - 10], push=0.06, shake=IMPACT(2, 1.2)),
  vfx=[props(KIT_UP()), SNEEZE((AQ[0] + 0.4, 3.8, AQ[1] - 2.0)), DUST((AQ[0], 2, AQ[1] - 4), 20, 6)], belang="angry", sound="hit")
CROWD_BOW = [("ibu", *IB), ("penjual", -6, 2), ("polisi", PL[0], PL[1]), ("warga1", 6, 10), ("warga2", -7, 7), ("warga3", 1, -2),
             ("warga4", -5, -6), ("warga5", 4, -10), ("warga6", -1, 3), ("anak1", 7, 4), ("anak2", -6.5, 11)]
def market_people(face="hollowShock", bow_word=None, held=False):
    out = []
    for ch, x, z in CROWD_BOW:
        yaw = face_to(x, z, *AQ)
        clips = [HELD("bow")] if held else [("bow", bow_word)] if bow_word else []
        out.append(A(ch, x, z, yaw, face, clips=clips, talk=False))
    return out
S("noleh", at(280), "wind", market_people("blank"), cam([-2, 2.5, 8], [10, 10, -16], push=0.2), vfx=[props(KIT_UP())], belang="angry")
S("lihatkucing", at(283), "wind", [A("aku", *AQ, 180, "angryFrown", clips=[HELD("liftHigh")], talk=False)], cam([AQ[0], 5.8, AQ[1] + 0.2], [AQ[0] + 0.6, 4.2, AQ[1] - 4.6], push=0.06),
  vfx=[props(KIT_UP(), Wd.bird(0, 22, -12, pitch=16, talons=True))], belang="angry")
S("nunduk", at(285), "wind", market_people("blank", 286) + [A("aku", *AQ, 180, "angryFrown", clips=[HELD("liftHigh")], talk=False)], cam([0, 3, 4], [16, 9, 16], push=0.22),
  vfx=[props(KIT_UP(), Wd.bird(0, 17, -16, pitch=24, talons=True))], belang="angry")
S("wus", at(288), "wind", market_people("worried", held=True), cam([0, 4, 3], [-16, 6, 18], push=0.1, shake=IMPACT(2, 0.9)),
  vfx=[props(Wd.bird(0, 8.5, 2, pitch=0, talons=True)), DUST((0, 3, 3), 30, 10)], belang="angry", sound="whoosh")
S("cakar", at(289), "wind", market_people("worried", held=True), cam([0, 8, 4], [3, 1.5, 12], push=0.06),
  vfx=[props(Wd.bird(0, 9.2, 4, pitch=-6, talons=True)), DUST((0, 5, 6), 20, 6)], belang="angry")
S("punggung", at(296), "wind", [A("ibu", *IB, face_to(*IB, *AQ), "worried", clips=[HELD("bow")], faces=[(297, "hollowShock")], look=[0, 0.05], talk=False)],
  med(*IB, face_to(*IB, *AQ), dist=8, side=3, ty=3.2, h=3.4), vfx=[DUST((IB[0], 2, IB[1]), 12, 4)], belang="angry")
LEAP = lambda y=24, z=-16: Wd.cat(0, z, 0, 9.0, y, "loaf", "angry", "calico", mouth=True, glow=0.9)
S("lompat", at(299), "wind", [], cam([0, 22, -18], [10, 6, 18], push=0.25, fov=55, shake=RUMBLE(0, 30, 0.5)), vfx=[props(LEAP(), Wd.bird(0, 20, 8, pitch=4))], belang=None, sound="whoosh")
S("cakaran", at(304), "wind", [], cam([0, 21, 2], [22, 18, 30], push=0.2, shake=IMPACT(0, 1.0)), vfx=[props(LEAP(17, -4), Wd.bird(1, 22, 8, pitch=-14)), DUST((0, 22, 6), 30, 6)], belang=None, sound="hit")
S("kabur", at(306), "wind", [], cam([0, 26, 150], [0, 14, 30], push=0.15, rise=2), vfx=[props(Wd.bird(0, 30, 120, s=2.6, pitch=-8), BEL("open")), SEA], belang=None, shadow=WIDE)

# ================================================================ H. coda (312-359)
S("malamitu", at(312), "night", [], cam(list(HEAD), [8, 20, -16], push=0.18), belang="ngeong", sound="whoosh", shadow={"focus": [0, 14, -40], "extent": 40})
S("jadimanusia", at(319), "night", [A("broto", 1, 2, 160, "blank", faces=[(323, "bigHappy")]), A("warga5", -3, 5, 150, "blank"), A("warga2", 4, 7, 200, "blank"), A("warga6", -1, 9, 170, "bigHappy")],
  cam([0, 3.8, 4], [6, 6, -12], push=0.15), vfx=[props(Wd.mice(10, [-7, -4, 7, 12], 0.14, 21)), STEAM((0, 1, 2), 16, 1.0, "#e8e4f8", 0.35, 2, 5)], belang="open")
S("brotokeju", at(325), "night", [A("broto", -37.6, 14.6, 150, "bigHappy", clips=[HELD("reachForward")], talk=False), A("buBroto", -36.0, 16.4, -150, "laugh", talk=False)],
  cam([-38.0, 3.4, 14.8], [-34.4, 4.2, 9.0], push=0.22), vfx=[props(Wd.cheese(-37.2, 13.9, 1.9), Wd.helmet(-38.6, 12.5, 0.14))], shadow={"focus": [-40, 0, 14], "extent": 20})
S("nggakada", at(330), "late", [A("anak1", 1, 5, -40, "bigHappy", clips=[("wave", 331)], talk=False), A("anak2", 3.4, 6.4, -60, "happyArcs", talk=False), A("aku", -2.5, 8.6, 110, "dotSmile", talk=False)],
  med(0.6, 6.6, -10, dist=11, side=2), crowds=MARKET(22), vfx=[DUST((0, 1, 6), 8, 6)], belang="open")
ROW = [Wd.cat(-6 + k * 2.4, -1.5 + (k % 2) * 0.6, 0, 1.0, 0.14, "loaf", "closed", ["orange", "black", "grey", "tabby", "calico", "orange"][k]) for k in range(6)]
S("sekarang", at(338), "late", [A("aku", 0, 4.5, 180, "smug", faces=[(341, "bigHappy")], talk=True)], cam([0, 2.4, 2.0], [3.5, 6.5, -9], push=0.22),
  vfx=[props(*ROW)], crowds=MARKET(23, zone="front"), belang="open")
S("ketemuaku", at(343), "late", [A("aku", 0, 4.5, 180, "bigHappy", clips=[("sneeze", 344)], faces=[(345, "laugh")], talk=False)], close(0, 4.5, 180, side=-1.4),
  vfx=[props(*ROW), SNEEZE((0.4, 3.7, 2.5))], crowds=MARKET(23, zone="front"), belang="open")
S("kamu", at(346), "dusk", [], cam([0, 16, -36], [55, 42, 70], push=0.28), crowds=MARKET(24), belang="closed", shadow=WIDE)
S("hewan", at(352), "dusk", [], cam(list(HEAD), [-8, 23, -15], push=0.15), vfx=[DUST((0, 22, -30), 10, 8)], belang="open", shadow={"focus": [0, 14, -40], "extent": 40})
S("penguasa", at(356), "dusk", [A("aku", -2.5, 8.6, 15, "smug", faces=[(358, "neutralTalk")], look=[0.02, 0])], close(-2.5, 8.6, 15, side=1.2), crowds=MARKET(24), belang="closed")

# ================================================================ sound: the user's pack (punctuation) + story-world recordings
SFX_DIR = os.path.join(HERE, "..", "..", "sfx")
def sid(s): return s["id"].split("_", 1)[1]
BYID = {sid(s): s for s in shots}
def loc(s, word): return max(0, fr(word) - fr(s["cue"]))
def add(id, typ, at=0, word=None, **kw):
    s = BYID[id]; e = {"type": typ, "at": max(0, loc(s, word) + at if word is not None else at)}; e.update(kw); s.setdefault("sfx", []).append(e)
def layer(ids, typ, gain=0):
    for id in ids: add(id, typ, 0, dur="shot", gain=gain)

# transitions on a change of place or time; the other whooshes alternate
TRANS = ["seratus", "tiapmalam", "musimangin", "masalahnya", "nenek", "sampai", "nenek2", "malamitu", "nggakada", "kamu"]
k = 0
for s in shots:
    if sid(s) in TRANS:
        s.pop("sound", None); add(sid(s), "transition", gain=-3)
    elif s.get("sound") == "whoosh":
        del s["sound"]; add(sid(s), ["whoosh_air", "whoosh_short"][k % 2], gain=-2); k += 1
# a pop on every face change the shot asks for, never the same pop twice in a row
POPS = ["pop_soft", "pop_c", "pop_b"]; k = 0
for s in shots:
    for a in s["actors"]:
        for f in a["faces"][1:]:
            if f["word"] > s["cue"]: add(sid(s), POPS[k % 3], word=f["word"], gain=-8); k += 1
# Si Belang's meow replaces the synthetic hit; a low drum under it
for id, w in (("ngeong", 61), ("ngeong2", None), ("belangngeong", 204), ("malamitu", 316)):
    BYID[id].pop("sound", None); add(id, "meow", 0 if w is None else 0, word=w, gain=3); add(id, "drum_hit", 0, word=w, gain=-4)
add("ngeong", "riser_fear", word=61, lead=7.15, gain=-8)
for id, g in (("selokan", -4), ("buru", -4), ("dibawah", 0), ("lihatkucing", -4), ("apaaja", -6)): add(id, "kitten_mew", 6, gain=g)
add("helm", "drum_hit", word=81, gain=-2)
# the sneezes
add("tiapnunduk", "sneeze", word=141, gain=-2); add("bersinku", "sneeze", word=142, at=8, gain=0); add("genteng", "drum_hit", 0, gain=-6)
add("ketemuaku", "sneeze", word=344, at=8, gain=-3)
BYID["HATCHI"].pop("sound", None); add("HATCHI", "sneeze", 0, gain=5); add("HATCHI", "drum_hit", 2, gain=0); add("HATCHI", "riser_burst", 0, lead=2.31, gain=-4)
add("ngerti", "riser", 0, lead=1.84, gain=-5)
# the mice
add("tikus", "squeak", word=89, gain=-2); add("kumis", "squeak", 8, gain=-6); add("seratus", "squeak", 10, gain=-6); add("pulang", "squeak", 4, gain=-4)
add("keju", "squeak", word=118, gain=-4); add("tikuskecil", "squeak", 4, gain=-4); add("menyembunyikan", "squeak", 6, gain=-6); add("jadimanusia", "squeak", 2, gain=-8)
# the bird
add("burung", "bird_screech", 0, gain=0); add("burung", "riser_fear", 0, lead=7.15, gain=-6); add("burung", "crowd_panic", 4, dur=1.6, gain=-2)
add("sayap", "wing_flap", 0, gain=0); add("bayangan", "wing_flap", 0, gain=-6); add("kalah", "wing_flap", 0, gain=-4); add("peduli", "bird_screech", 4, gain=-6)
add("nukik", "bird_screech", 0, gain=2); add("nukik", "crowd_panic", 0, dur=1.6, gain=-2); add("kabur", "bird_screech", 4, gain=-6)
add("wus", "wing_flap", 0, gain=3); add("wus", "whoosh_air", 0, gain=0); add("lompat", "wing_flap", 0, gain=-4)
BYID["cakaran"].pop("sound", None); add("cakaran", "drum_hit", 0, gain=2); add("cakaran", "bird_screech", 3, gain=0); add("cakaran", "meow", 0, gain=0)
add("polisi2", "whistle", word=196, gain=-2); layer(["pemadam", "bulu"], "water_spray", -4)
# background layers
WIND_SHOTS = [sid(s) for s in shots if s.get("lookOverrides", {}).get("sky", {}).get("top") == "#5a6a8a"]
layer(WIND_SHOTS, "wind", -3)
layer(["kota", "walikota", "raksasa", "aturan", "tiapketemu", "apaaja", "ibuibu", "nyolong", "yanggak", "masalahnya", "tiapnunduk", "bersinku", "anakanak", "hatchi",
       "nggakada", "sekarang", "ketemuaku", "kamu", "penguasa"], "crowd_murmur", -4)
layer(["polisi", "broto", "lewat", "pengantin", "pesta"], "crowd_murmur", -8)
layer(["panik", "nggaklihat", "angkat", "gatal"], "crowd_panic", -6)
layer(["tiapmalam", "pulang", "masing", "istri", "keju", "malamitu", "jadimanusia", "brotokeju"], "crickets", -2)
layer(["nenek", "kalau", "barulihat", "nenek2"], "clock_tick", -4)
add("kamu", "bell_toll", 0, gain=-8)
for s in shots:   # keep only sounds that exist on disk (a fetch can fail)
    s.pop("sound", None) if s.get("sound") == "hit" else None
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

story = {"audio": "audio/kucing-walikota.wav", "names": ["Belang", "Broto", "Hatchi", "Ibu", "Nenek"], "sfx": ["Ngeong", "HATCHI", "Wus"], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
