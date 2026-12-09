"""'GLEK' - a 10-second short without narration: only sound effects (no music).
Di kota ini, dilarang bersiul. Raka bersiul... tanah bergetar, Si Gembul datang, GLEK.
usage: .venv/Scripts/python projects/glek-10/make_story.py"""
import json, os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "projects", "studi-gaya"))
import world2 as W

CAST = {"raka": json.load(open(os.path.join(ROOT, "projects", "studi-gaya", "cast.json"), encoding="utf-8"))["raka"]}
json.dump(CAST, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)

SKY = {"top": "#6fa8e8", "horizon": "#cfe4f7", "gradientHeight": 0.45, "haze": "#e6f0fa", "hazeHeight": 0.05, "cloudLight": "#ffffff",
       "cloudDark": "#c8d6ea", "cloudCover": 0.12, "cloudScale": 1.3, "cloudSeed": 5}
# a touch darker than the study sheet: the anti-slop profile measured our frames brighter than the reference
DAY = {"sky": SKY, "fog": {"color": "#d8e6f6", "density": 0.0018},
       "lights": {"hemi": {"sky": "#e8f0ff", "ground": "#a8a294", "intensity": 0.92}, "key": {"color": "#fff6ea", "intensity": 2.35, "from": [-0.55, 0.8, 0.55], "shadow": True}}}
GROUND = {"houses": {"count": 0}, "ground": {"dark": "#4f9a34", "light": "#6ab84a", "straw": "#8ac860", "strawCount": 0, "repeat": 60}}
TOWN = W.town()

# shot starts (s): the word list below cues them
STARTS = [0.0, 2.0, 4.1667, 5.6667, 7.6667, 8.7333]
END = 10.0
FR = [round((b - a) * 30) for a, b in zip(STARTS, STARTS[1:] + [END])]
X = 7.4   # Raka's line on the east pavement (lamps stand at x 8.6, z 28 and 52)


def monster_fx(mouth, keys, step=None):
    fx = {"type": "props", "items": W.monster(0, 0, 0, 1.0, mouth), "keys": keys}
    if step:
        fx["step"] = step
    return fx


def cam(k0, k1, fov=48, ease="smooth", shake=None):
    c = {"fov": fov, "keys": [{"u": 0, "pos": k0[0], "target": k0[1]}, {"u": 1, "pos": k1[0], "target": k1[1], "ease": ease}]}
    if shake:
        c["shake"] = shake
    return c


def shot(i, actors, vfx, camera, sfx, focus):
    return {"id": f"{i + 1:02d}", "cue": i, "set": "nightField", "setParams": GROUND, "look": "DAY_SUN", "lookOverrides": DAY,
            "actors": actors, "crowds": [], "vfx": [{"type": "props", "items": TOWN}] + vfx,
            "shadow": {"focus": focus, "extent": 70}, "camera": camera, "sfx": sfx, "motionBlur": "off"}


f2, f3, f4, f5, f6 = FR[1], FR[2], FR[3], FR[4], FR[5]
shots = [
    # 1. the town from the air; Raka small on the pavement, strolling
    shot(0, [{"character": "raka", "pos": [X, 29], "yaw": 0, "faces": [{"f": 0, "v": "mouthSmall"}], "clips": [{"clip": "walk", "at": 0}],
              "path": [{"f": 0, "pos": [X, 29.0]}, {"f": FR[0], "pos": [X, 34.0]}]}],
         [], cam(([62, 56, 108], [8, 2, 28]), ([34, 26, 68], [8, 2.5, 32]), 50),
         [{"type": "birds", "at": 0, "dur": 5.6, "gain": -5}, {"type": "whoosh_air", "at": 0, "gain": -8}], [8, 0, 32]),
    # 2. walking toward the camera, whistling (the rule he breaks); the camera backs away in front of him
    shot(1, [{"character": "raka", "pos": [X, 34], "yaw": 0, "faces": [{"f": 0, "v": "mouthSmall"}, {"f": 40, "v": "dotSmile"}, {"f": 50, "v": "mouthSmall"}],
              "clips": [{"clip": "walk", "at": 0}], "path": [{"f": 0, "pos": [X, 34.0]}, {"f": f2, "pos": [X, 41.0]}], "look": [0.0, 0.0]}],
         [], cam(([X - 1.6, 4.6, 45.0], [X, 4.0, 34.0]), ([X - 1.6, 4.6, 52.0], [X, 4.0, 41.0]), 48, "linear"),
         [{"type": "footsteps", "at": 0, "dur": "shot", "gain": -6}, {"type": "whistle", "at": 6, "gain": -3}], [X, 0, 40]),
    # 3. the ground shakes: he ducks, then turns to look behind him
    shot(2, [{"character": "raka", "pos": [X, 41.3], "yaw": 0, "faces": [{"f": 0, "v": "mouthSmall"}, {"f": 4, "v": "hollowShock"}, {"f": 18, "v": "worried"}],
              "clips": [{"clip": "idle", "at": 0}, {"clip": "flinch", "at": 3}, {"clip": "lookBack", "at": 16}], "look": [-0.03, 0.0]}],
         [], cam(([2.4, 3.0, 50.0], [X, 3.3, 41.3]), ([2.9, 3.1, 49.0], [X, 3.4, 41.3]), 44,
                 shake=[{"f0": 3, "f1": 12, "ampDeg": [0.7, 0.5], "mode": "random", "decay": 0.8}, {"f0": 27, "f1": 36, "ampDeg": [0.8, 0.6], "mode": "random", "decay": 0.8}]),
         [{"type": "rumble", "at": 0, "gain": -4}, {"type": "giant_stomp", "at": 3}, {"type": "giant_stomp", "at": 27}, {"type": "whoosh_quick", "at": 16, "gain": -6}],
         [X, 0, 41]),
    # 4. over his shoulder: Si Gembul stomps down the road toward him
    shot(3, [{"character": "raka", "pos": [X, 41.3], "yaw": 0, "faces": [{"f": 0, "v": "worried"}], "clips": [{"clip": "lookBack", "at": -20}]}],
         [monster_fx(0.4, [{"f": 0, "pos": [0, 0, -2]}, {"f": f4, "pos": [0, 0, 13]}], {"period": 15, "lift": 0.6, "sway": 5})],
         cam(([6.8, 3.8, 55.0], [2.0, 7.5, 14.0]), ([6.5, 3.7, 53.5], [1.8, 8.0, 16.0]), 54,
             shake=[{"f0": 0, "f1": f4, "ampDeg": [0.35, 0.25], "mode": "alt", "bursts": 4}]),
         [{"type": "roar", "at": 4}, {"type": "giant_stomp", "at": 0, "gain": -2}, {"type": "giant_stomp", "at": 15, "gain": -1},
          {"type": "giant_stomp", "at": 30}, {"type": "giant_stomp", "at": 45, "gain": 1}], [4, 0, 28]),
    # 5. he runs at the camera screaming; the monster lunges after him, mouth wide open
    shot(4, [{"character": "raka", "pos": [X, 41.3], "yaw": 0, "faces": [{"f": 0, "v": "scream"}], "clips": [{"clip": "runLeaning", "at": 0}],
              "path": [{"f": 0, "pos": [X, 41.3]}, {"f": f5, "pos": [X - 0.6, 48.5]}]}],
         [monster_fx(1.0, [{"f": 0, "pos": [0, 0, 16]}, {"f": f5, "pos": [1.5, 0.8, 33], "ease": "snap"}], {"period": 10, "lift": 0.9, "sway": 7})],
         cam(([X - 2.0, 2.0, 58.0], [X - 2.5, 6.0, 38.0]), ([X - 2.2, 2.1, 59.0], [X - 2.5, 7.0, 38.0]), 56,
             shake=[{"f0": 0, "f1": f5, "ampDeg": [0.6, 0.45], "mode": "random", "decay": 0}]),
         [{"type": "scream_short", "at": 0, "gain": -2}, {"type": "whoosh_air", "at": 4, "gain": -3}, {"type": "giant_stomp", "at": 18}], [5, 0, 42]),
    # 6. GLEK. He is gone; the monster closes its mouth, gulps (a little hop) and grins
    shot(5, [],
         [monster_fx(0.0, [{"f": 0, "pos": [1.5, 0, 34]}, {"f": 4, "pos": [1.5, 0.9, 34], "ease": "snap"}, {"f": 12, "pos": [1.5, 0, 34], "ease": "smooth"}])],
         cam(([4.0, 9.0, 62.0], [1.5, 10.5, 34.0]), ([3.6, 9.4, 58.5], [1.5, 10.8, 34.0]), 46),
         [{"type": "gulp", "at": 0, "gain": 2}, {"type": "pop_soft", "at": 1, "gain": -4}, {"type": "burp", "at": 22, "gain": -2}], [2, 0, 36]),
]
story = {"audio": "audio/glek-10.wav", "names": [], "sfx": ["GLEK"], "endHoldFrames": 0, "blankStart": True, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"))
words = [{"w": ".", "t": t, "end": t + 0.3} for t in STARTS[:-1]] + [{"w": "GLEK!", "t": STARTS[-1], "end": STARTS[-1] + 0.8}]
json.dump({"speech_end": END, "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
# a silent narration track (the mixer lays the sound effects over it)
os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
w = wave.open(os.path.join(HERE, "audio", "narration.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
w.writeframes(np.zeros(int(48000 * END), np.int16).tobytes()); w.close()
print("frames per shot", FR, "total", sum(FR))
