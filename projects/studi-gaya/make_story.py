"""Study sheet after the reference video: new characters (jointed knees and elbows, cloth prints, anime hair), the walk,
poses, a house from every side, building parts, towers, shophouses, stalls, the road, the monster and the town.
usage: .venv/Scripts/python projects/studi-gaya/make_story.py"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world2 as W

CAST = {
    "raka": {"skin": "#e0b08a", "hair": {"style": "messy", "color": "#1c1a1e"},
             "outfit": {"torso": {"kind": "hoodie", "color": "#9ab0c8", "color2": "#f4f2ee"}, "sleeves": {"color": "#2a3448"},
                        "legs": {"color": "#4a6a9a", "denim": True, "shoes": "#f2f2f2"}}},
    "sari": {"skin": "#d8a27c", "hair": {"style": "softLong", "color": "#4a2a1c"},
             "outfit": {"torso": {"kind": "floral", "color": "#f6e8dc", "color2": "#e86a8a", "color3": "#f2c230"}, "sleeves": {"color": "#f6e8dc", "length": 0.45},
                        "legs": {"color": "#7a3a4a", "shoes": "#3a2a2a"}}},
    "pakdul": {"skin": "#b8805a", "hair": {"style": "sidePart", "color": "#5a5a5e"},
               "outfit": {"torso": {"kind": "batik", "color": "#7a4a22", "color2": "#e8b84a", "color3": "#2a1a10"}, "sleeves": {"color": "#7a4a22", "length": 0.5},
                          "legs": {"color": "#2a2a30", "shoes": "#5a3a24"}}},
    "nina": {"skin": "#f0caa8", "hair": {"style": "pigtails", "color": "#2a1a14"},
             "outfit": {"torso": {"kind": "stripes", "color": "#f2c230", "color2": "#f6f3ec", "bands": 6}, "sleeves": {"color": "#f2c230", "length": 0.4},
                        "legs": {"color": "#3a7ac8", "length": 0.55, "denim": True, "shoes": "#e8485a"}}},
    "kurir": {"skin": "#c8906a", "hair": {"style": "messy", "color": "#2a1e18"},
              "outfit": {"torso": {"kind": "plain", "color": "#2f9a6a"}, "sleeves": {"color": "#2f9a6a", "length": 0.5},
                         "legs": {"color": "#30343c", "shoes": "#1a1a1e"}}},
    "burt": {"skin": "#a8704a", "hair": {"style": "bun", "color": "#1a1412"},
             "outfit": {"torso": {"kind": "batik", "color": "#1f3b6a", "color2": "#e8c46a", "color3": "#f6f3ec"}, "sleeves": {"color": "#1f3b6a"},
                        "legs": {"color": "#6a3a2a", "shoes": "#2a1a14"}}},
}
json.dump(CAST, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)

SKY = {"top": "#6fa8e8", "horizon": "#cfe4f7", "gradientHeight": 0.45, "haze": "#e6f0fa", "hazeHeight": 0.05, "cloudLight": "#ffffff",
       "cloudDark": "#c8d6ea", "cloudCover": 0.12, "cloudScale": 1.3, "cloudSeed": 5}
DAY = {"sky": SKY, "fog": {"color": "#d8e6f6", "density": 0.0018},
       "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#a8a294", "intensity": 1.05}, "key": {"color": "#fff6ea", "intensity": 2.6, "from": [-0.55, 0.8, 0.55], "shadow": True}}}
GROUND = {"houses": {"count": 0}, "ground": {"dark": "#4f9a34", "light": "#6ab84a", "straw": "#8ac860", "strawCount": 0, "repeat": 60}}

TOWN = W.town()
HOUSE_SCENE = ([W.item("box", (0, -0.05, 0), (200, 0.1, 200), "#7cc54a", "grass", noShadow=True)] + W.house(0, 0, 0, "#efe4cc", "#ee7c3a", seed=1)
               + W.road(-60, 22, 60, 22, along="x") + W.tree(-14, -6, 1.1, 3) + W.tree(15, -9, 1.0, 4)
               + W.bush(-10, 8) + W.bush(10.5, 7) + W.street_lamp(9, 15.6, 180)
               + W.hill(-60, -110, 80, 24) + W.hill(70, -120, 70, 20) + W.cloud(-30, 44, -70, 1.4, 1) + W.cloud(40, 52, -90, 1.6, 2))


def A(ch, x, z, yaw=0, face="happyArcs", clips=None, path=None, look=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "clips": clips or [{"clip": "idle", "at": 0}]}
    if path:
        a["path"] = path
    if look:
        a["look"] = look
    return a


def walk_at(phase):
    """the storyboard shows local frame 15: start the 20-frame walk so that frame 15 is at `phase`"""
    return [{"clip": "walk", "at": 15 - phase}]


def cam(pos, target, fov=42):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target}, {"u": 1, "pos": pos, "target": target, "ease": "linear"}]}


PX, PZ = 52, 33   # the park path: shophouses and towers behind
box_carried = [W.item("box", (PX + 3.0, 3.1, PZ + 1.55), (1.7, 1.3, 1.3), "#c8965a", "wood", bevel=0.06)]
views = [
    ("Karakter: Raka, Sari, Pak Dul", TOWN, [A("raka", PX - 3.6, PZ, 10), A("sari", PX, PZ - 0.6, 0, "dotSmile"), A("pakdul", PX + 3.6, PZ, -10, "bigHappy")],
     cam([PX + 0.5, 3.4, PZ + 15], [PX, 2.9, PZ], 40)),
    ("Karakter: Nina, Kurir, Bu RT", TOWN, [A("nina", PX - 3.6, PZ, 10, "bigHappy"), A("kurir", PX, PZ - 0.6, 0, "dotSmile"), A("burt", PX + 3.6, PZ, -10, "happyArcs")],
     cam([PX - 0.5, 3.4, PZ + 15], [PX, 2.9, PZ], 40)),
    ("Badan dari samping & belakang", TOWN, [A("raka", PX - 2.2, PZ, 90), A("sari", PX + 2.2, PZ, 200)],
     cam([PX + 0.5, 3.2, PZ + 12.5], [PX, 2.9, PZ], 40)),
    ("Kepala & rambut anime", TOWN, [A("raka", PX - 1.5, PZ, 15), A("sari", PX + 1.6, PZ, -15, "dotSmile"), A("nina", PX, PZ - 2.2, 0, "bigHappy")],
     cam([PX, 5.3, PZ + 7.5], [PX, 4.6, PZ - 0.5], 40)),
    ("Cara jalan: lutut & siku menekuk", TOWN, [A("kurir", PX - 3.9 + 2.6 * k, PZ, 90, "neutralTalk", walk_at(ph)) for k, ph in enumerate((0, 4, 7, 14))],
     cam([PX, 2.8, PZ + 17], [PX, 2.6, PZ], 40)),
    ("Jalan ke arah kamera", TOWN, [A("kurir", PX - 1.8, PZ + 2, -10, "bigHappy", walk_at(4)), A("nina", PX + 2.0, PZ - 1, 10, "happyArcs", walk_at(14))],
     cam([PX + 1.2, 2.6, PZ + 12], [PX, 2.8, PZ], 42)),
    ("Lari, duduk, bawa kardus, melambai", TOWN + W.bench(PX - 1.0, PZ - 1.6, 0) + box_carried,
     [A("raka", PX - 4.2, PZ + 1, 60, "scream", [{"clip": "runLeaning", "at": 11}]), A("sari", PX - 1.0, PZ - 1.5, 0, "dotSmile", [{"clip": "sit", "at": 0}]),
      A("kurir", PX + 3.0, PZ, 0, "bigHappy", [{"clip": "carry", "at": 0}]), A("nina", PX + 6.0, PZ - 1, -20, "bigHappy", [{"clip": "wave", "at": 8}])],
     cam([PX + 0.8, 3.4, PZ + 17], [PX + 0.8, 2.6, PZ], 42)),
    ("Rumah: depan", HOUSE_SCENE, [A("sari", 3.2, 13, 200)], cam([7, 6, 36], [0, 5.2, 0], 48)),
    ("Rumah: belakang", HOUSE_SCENE, [], cam([-8, 6, -30], [0, 5.2, 0], 48)),
    ("Rumah: kiri", HOUSE_SCENE, [], cam([-30, 6, 6], [0, 5.2, 0], 48)),
    ("Rumah: kanan", HOUSE_SCENE, [], cam([30, 6, -4], [0, 5.2, 0], 48)),
    ("Rumah: atas", HOUSE_SCENE, [], cam([0.5, 52, 10], [0, 0, 2], 44)),
    ("Rumah: bawah (dari tanah)", HOUSE_SCENE, [], cam([-9.0, 0.5, 9.5], [-3.0, 8.5, 1.0], 62)),
    ("Bagian rumah: jendela, pintu, teras", HOUSE_SCENE, [], cam([-6.0, 3.4, 12.0], [-2.2, 3.2, 5.0], 50)),
    ("Ruko, tenda belang & gedung kaca", TOWN, [A("burt", 27, -6.5, 160)], cam([36, 3.6, 4], [28, 9, -30], 55)),
    ("Kios pasar & lampu jalan", TOWN, [A("pakdul", 64.4, 9.0, 160, "neutralTalk")], cam([69, 3.6, -6], [67, 3.2, 12], 52)),
    ("Jalan: aspal, marka, kerb, trotoar", TOWN, [A("raka", 7.6, 40, 200, "neutralTalk", walk_at(4))], cam([4.0, 1.6, 60], [3.0, 2.4, 30], 50)),
    ("Monster 'Si Gembul'", TOWN + W.monster(0, 100, 0, 1.0, 0.35), [], cam([10, 8, 133], [0, 9, 100], 48)),
    ("Melanggar aturan... GLEK!", TOWN + W.monster(0, 100, 0, 1.0, 1.0),
     [A("raka", 0.8, 109.5, 10, "scream", [{"clip": "runLeaning", "at": 4}])], cam([-6, 4, 123], [0, 7, 103], 52)),
    ("Kota dari atas", TOWN, [], cam([105, 85, 125], [5, 0, 10], 52)),
]
story = {"audio": "audio/studi.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, props, actors, camera) in enumerate(views):
    tgt = camera["keys"][0]["target"]
    shot = {"id": f"{i + 1:02d}", "cue": i, "set": "nightField", "setParams": GROUND, "look": "DAY_SUN", "lookOverrides": DAY,
            "actors": actors, "crowds": [], "vfx": [{"type": "props", "items": props}],
            "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": 160 if "atas" in label else 60}, "camera": camera}
    story["shots"].append(shot)
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"))
words = [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(views))]
json.dump({"speech_end": float(len(views)), "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([v[0] for v in views], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(views)} views, town {len(TOWN)} items, house scene {len(HOUSE_SCENE)} items")
