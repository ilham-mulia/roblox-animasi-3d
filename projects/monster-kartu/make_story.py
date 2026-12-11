"""One card per monster on open grass, framed to its size, to check skins and shapes.
usage: .venv/Scripts/python projects/monster-kartu/make_story.py"""
import importlib.util, json, math, os, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_sp = importlib.util.spec_from_file_location("dh_story", os.path.join(ROOT, "projects", "dunia-hidup", "make_story.py"))
DH = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(DH)
import shutil; shutil.copy(os.path.join(ROOT, "projects", "dunia-hidup", "cast.json"), os.path.join(HERE, "cast.json"))
sys.path.insert(0, os.path.join(ROOT, "projects", "dunia-hidup")); import worlds as Wd
# name, act, height of interest (studs at scale 1), camera distance, side angle, y offset (water)
M = [("cacing_raksasa", "idle", 22, 70, 10, 0), ("cacing", "idle", 18, 56, 10, 0), ("labalaba_raksasa", "idle", 6, 30, 25, 0), ("ikan_raksasa", "roar", 8, 70, 40, -3),
     ("hiu_biru", "roar", 8, 70, 35, -3), ("megalodon", "roar", 5, 34, 50, 0), ("ikan_purba", "idle", 5, 26, 45, 0), ("ikan_lentera", "roar", 6, 20, 30, 0),
     ("paus", "swim", 8, 60, 60, 0), ("kura_pulau", "idle", 14, 140, 35, 0), ("raksasa", "idle", 24, 80, 25, 0), ("purba_pulau", "idle", 14, 110, 55, 0),
     ("pocong", "idle", 5, 13, 15, 0), ("kunti", "float", 5, 13, 15, 0), ("genderuwo", "roar", 8, 22, 20, 0), ("jangkung", "idle", 13, 34, 15, 0),
     ("mata", "float", 6, 18, 15, 0), ("peti", "roar", 4, 13, 25, 0)]
shots = []
for (src, act, h, dist, side, y) in M:
    a = math.radians(side)
    pos = [math.sin(a) * dist, h * 0.55 + 2, math.cos(a) * dist]
    shots.append((src, {"set": "nightField", "setParams": Wd.GRASS, "look": "DAY_SUN", "lookOverrides": DH.DAY, "actors": [], "crowds": [],
                        "vfx": [{"type": "animal", "items": [{"src": src, "pos": [0, y, 0], "yaw": 0, "act": act}]}],
                        "shadow": {"focus": [0, 0, 0], "extent": dist}, "camera": DH.cam(pos, [0, h * 0.55, 0], 40), "motionBlur": "off"}))
story = {"audio": "audio/monster-kartu.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": [{"id": f"{i + 1:02d}", "cue": i, **s} for i, (_, s) in enumerate(shots)]}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
json.dump({"speech_end": float(len(shots)), "words": [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(shots))]}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([n for n, _ in shots], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
with wave.open(os.path.join(ROOT, "public", "audio", "monster-kartu.wav"), "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(b"\0\0" * 48000 * (len(shots) + 1))
print(len(shots), "cards")
