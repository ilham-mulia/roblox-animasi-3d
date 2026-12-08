"""Preview of the cats, the mice, the giant bird and the town for 'kucing-walikota' (6 views, one sheet).
usage: .venv/Scripts/python projects/kucing-preview/make_story.py"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "projects", "kucing-walikota"))
import world as Wd

json.dump(json.load(open(os.path.join(ROOT, "projects", "kucing-walikota", "cast.json"), encoding="utf-8-sig")),
          open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)

GRASS = {"houses": {"count": 0}, "ground": {"dark": "#3a6a2a", "light": "#6a9a4a", "straw": "#8ab060", "strawCount": 300, "repeat": 60}}
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff",
            "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0022}}
FAR = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0011}}
WIND = {"sky": {"top": "#5a6a8a", "horizon": "#c8a890", "gradientHeight": 0.5, "haze": "#d8b8a0", "hazeHeight": 0.08, "cloudLight": "#e8d0c0",
                "cloudDark": "#5a5a70", "cloudCover": 0.7, "cloudScale": 1.1, "cloudSeed": 9}, "fog": {"color": "#b8a898", "density": 0.003}}

TOWN = Wd.town(roof_cats=1)
TOWN_WIND = Wd.town(roof_cats=2, look_up=True)
BX, BY, BZ = Wd.BELANG_POS


def A(ch, x, z, yaw=0, face="neutralTalk", look=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    if look:
        a["look"] = look
    return a


def cam(pos, target, fov=47):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": pos, "target": target, "ease": "linear"}]}


CROWD = [{"palette": "water", "count": 16, "area": [-8, -26, 8, 26], "facing": 180, "mood": "calm", "walk": 0.5, "bothWays": True, "seed": 2}]
views = [
    ("Balai kota & Si Belang tidur di atap", "DAY_SUN", DAY, TOWN + Wd.belang(BX, BY, BZ), CROWD, [A("aku", -2, -20, 180, "neutralTalk")],
     cam([14, 5, 4], [0, 17, -42], 55)),
    ("Si Belang bangun: 'Ngeong.'", "DAY_SUN", DAY, TOWN + Wd.belang(BX, BY, BZ, eyes="angry", mouth=True), [], [],
     cam([7, 22.5, -14], [0, 21, -36], 47)),
    ("Pasar ikan dari atas", "DAY_SUN", FAR, TOWN + Wd.belang(BX, BY, BZ), CROWD, [], cam([62, 48, 70], [0, 3, -4], 47)),
    ("Anak kucing, helm Pak Broto, tikus berkumis", "DAY_SUN", DAY,
     TOWN + Wd.kitten(1.2, 36.2, 20) + Wd.helmet(3.6, 36.6, 0.1) + Wd.mouse(2.3, 37.3, -15, 0.1, s=2.4, mustache=True),
     [], [], cam([2.4, 1.5, 41.0], [2.4, 0.7, 36.6], 45)),
    ("Burung raksasa menukik ke pasar", "DUSK_MAGENTA", None,
     TOWN_WIND + Wd.belang(BX, BY, BZ, eyes="angry") + Wd.bird(0, 27, 26, pitch=14, talons=True) + Wd.bird_shadow(0, 34),
     [{"palette": "fire", "count": 22, "area": [-10, 4, 10, 18], "facing": 0, "mood": "panic", "walk": 0.0, "seed": 4}],
     [A("ibu", 3.5, 33, 200, "hollowShock", look=[0, 0.06])], cam([7, 3.4, 46], [0, 22, 24], 62)),
    ("Musim angin: kucing di atap menatap langit", "DUSK_MAGENTA", WIND, TOWN_WIND + Wd.belang(BX, BY, BZ, eyes="open"), [], [],
     cam([-24, 12, 36], [-44, 11, 14], 50)),
]
story = {"audio": "audio/kota.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, look, over, props, crowds, actors, camera) in enumerate(views):
    shot = {"id": f"{i + 1:02d}", "cue": i, "set": "nightField", "setParams": GRASS, "look": look, "actors": actors, "crowds": crowds,
            "vfx": [{"type": "props", "items": props}], "shadow": {"focus": [0, 0, 0], "extent": 120}, "camera": camera}
    if over:
        shot["lookOverrides"] = over
    story["shots"].append(shot)
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"))
words = [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(views))]
json.dump({"speech_end": float(len(views)), "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([v[0] for v in views], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(views)} views, {len(TOWN)} town props")
