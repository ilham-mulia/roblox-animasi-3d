"""Preview of the clock tower and the red dragon for 'naga-menara' (4 shots, one sheet).
usage: .venv/Scripts/python projects/naga-preview/make_story.py
tower(), dragon_on_tower(eyes) and clock_hands() are meant to be copied into the video's generator."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
cast = json.load(open(os.path.join(ROOT, "projects", "naga-menara", "cast.json"), encoding="utf-8-sig"))
json.dump(cast, open(os.path.join(HERE, "cast.json"), "w", encoding="utf-8"), indent=1)


def box(pos, size, color, rot=(0, 0, 0), glow=0):
    d = {"shape": "box", "pos": [round(v, 3) for v in pos], "size": [round(v, 3) for v in size], "color": color}
    if any(rot):
        d["rotX"], d["rotY"], d["rotZ"] = [round(r, 2) for r in rot]
    if glow:
        d["glow"] = glow
    return d


def cyl(pos, r, h, color, rot=(0, 0, 0), r2=None, glow=0):
    d = box(pos, (r, h, r if r2 is None else r2), color, rot, glow)
    d["shape"] = "cyl"
    return d


def orient(p1, p2):
    v = [p2[i] - p1[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in v))
    vx, vy, vz = (x / L for x in v)
    rz = math.acos(max(-1, min(1, vy)))
    ry = math.atan2(vz, -vx) if math.sin(rz) > 1e-6 else 0
    mid = [(p1[i] + p2[i]) / 2 for i in range(3)]
    return (0, math.degrees(ry), math.degrees(rz)), L, mid


def seg(p1, p2, t, color, round_=False, t2=None, glow=0):
    rot, L, mid = orient(p1, p2)
    if round_:
        return cyl(mid, t2 if t2 is not None else t, L, color, rot, r2=t, glow=glow)
    return box(mid, (t, L, t), color, rot, glow)


def cone(base, tip, r, color, glow=0):
    return seg(base, tip, r, color, round_=True, t2=0.01, glow=glow)


# ---------------------------------------------------------------- the clock tower
TX, TZ = 3.0, -58.0          # tower centre on the ground (fireStreet: open street is x > -9.5)
STONE, STONE_D, TRIM = "#b9a688", "#8e7c62", "#e6dcc4"
CLOCK_Y, CLOCK_R = 36.5, 3.5
FRONT = TZ + 4.78           # z of the front clock face


def tower():
    it = [box((TX, 1.0, TZ), (11, 2, 11), STONE_D),                       # plinth
          box((TX, 17, TZ), (8, 30, 8), STONE),                            # shaft
          box((TX, 32.3, TZ), (9.6, 0.6, 9.6), TRIM),
          box((TX, CLOCK_Y, TZ), (9.4, 8.6, 9.4), STONE),                  # clock room
          box((TX, 41.1, TZ), (10.6, 0.7, 10.6), TRIM),                    # cornice
          box((TX, 48.6, TZ), (9.6, 0.7, 9.6), TRIM),
          cyl((TX, 53.4, TZ), 0.01, 9.0, "#4a5a7a", r2=7.2),              # roof
          cyl((TX, 58.6, TZ), 0.18, 2.0, "#e0b040", glow=0.4)]
    for k in range(4):                                                     # long windows on the shaft
        it.append(box((TX, 8 + k * 6.5, TZ + 4.02), (1.2, 3.0, 0.1), "#3a3040"))
    for sx in (-1, 1):                                                     # belfry pillars
        for sz in (-1, 1):
            it.append(box((TX + sx * 4.2, 44.9, TZ + sz * 4.2), (1.0, 6.8, 1.0), STONE))
    it += [cyl((TX, 45.6, TZ), 1.3, 2.6, "#c8962a", r2=2.1, glow=0.25),  # the bell
           box((TX, 47.1, TZ), (0.5, 0.6, 0.5), "#6a4a1a")]
    # clock faces: front and right side
    it += [cyl((TX, CLOCK_Y, FRONT), CLOCK_R, 0.2, "#f4eedc", (90, 0, 0), glow=0.35),
           cyl((TX, CLOCK_Y, FRONT - 0.05), CLOCK_R + 0.35, 0.2, "#3a2e22", (90, 0, 0)),
           cyl((TX + 4.78, CLOCK_Y, TZ), CLOCK_R, 0.2, "#f4eedc", (0, 0, 90), glow=0.35),
           cyl((TX + 4.73, CLOCK_Y, TZ), CLOCK_R + 0.35, 0.2, "#3a2e22", (0, 0, 90))]
    for h in range(12):                                                    # hour marks
        a = h / 12 * 2 * math.pi
        big = h % 3 == 0
        it.append(box((TX + 2.85 * math.sin(a), CLOCK_Y + 2.85 * math.cos(a), FRONT + 0.14),
                      (0.22 if big else 0.14, 0.6 if big else 0.35, 0.06), "#2a2420", (0, 0, -math.degrees(a))))
    it.append(cyl((TX, CLOCK_Y, FRONT + 0.2), 0.32, 0.12, "#2a2420", (90, 0, 0)))
    return it


def clock_hands(hour=12.0, minute=0.0):
    """both hands at 12 = 'jarumnya macet di angka dua belas'"""
    it = []
    for ang, L, w in ((hour / 12 * 360, 1.8, 0.32), (minute / 60 * 360, 2.7, 0.2)):
        a = math.radians(ang)
        it.append(box((TX + L / 2 * math.sin(a), CLOCK_Y + L / 2 * math.cos(a), FRONT + 0.22), (w, L, 0.06), "#1c1814", (0, 0, -ang)))
    return it


# ---------------------------------------------------------------- the dragon coiled on the belfry
RED, RED_D, BELLY, GOLD = "#b4281e", "#7e1a14", "#e8a04a", "#f0c040"
HEAD = (TX, 43.25, TZ + 8.3)  # head centre, resting on the cornice above the clock


def dragon_on_tower(eyes="closed"):
    """eyes: 'closed', 'one' (left eye open), 'both'"""
    it = []
    R, n = 6.7, 26
    a0, a1 = -2.55 * math.pi, -0.5 * math.pi                    # 1 turn around the belfry, ends on the left side
    pts = []
    for i in range(n + 1):
        t = i / n
        a = a0 + (a1 - a0) * t
        pts.append((TX + R * math.sin(a), 50.2 - 5.6 * t, TZ + R * math.cos(a)))
    tail = [(TX - 2.0, 48.5, TZ - 9.5), (TX - 3.5, 44.0, TZ - 10.5), (TX - 2.5, 38.5, TZ - 9.0), (TX - 0.5, 33.0, TZ - 7.0)]
    tail = list(reversed(tail)) + [pts[0]]
    for i in range(len(tail) - 1):                                # tail hanging down the back
        it.append(seg(tail[i], tail[i + 1], 0.2 + 0.25 * i, RED, round_=True, t2=0.45 + 0.25 * i))
    for i in range(n):                                            # coils
        r = 0.95 + 0.6 * i / n
        it.append(seg(pts[i], pts[i + 1], r - 0.03, RED, round_=True, t2=r))
        if i % 2 == 0:
            px, py, pz = pts[i]
            it.append(cone((px, py + r * 0.75, pz), (px, py + r + 1.4, pz), 0.42, GOLD))
    neck = [pts[-1], (TX - 6.0, 44.6, TZ + 4.0), (TX - 3.6, 44.0, TZ + 6.6), (TX - 0.6, 43.4, TZ + 7.0)]
    for i in range(len(neck) - 1):
        it.append(seg(neck[i], neck[i + 1], 1.55 - 0.1 * i, RED, round_=True, t2=1.45 - 0.1 * i))
    hx, hy, hz = HEAD
    it += [box((hx, hy, hz), (4.0, 2.6, 3.8), RED),                         # skull
           box((hx, hy - 0.35, hz + 3.0), (2.8, 1.5, 2.8), RED),             # snout
           box((hx, hy - 1.35, hz + 2.4), (2.7, 0.55, 3.2), BELLY),          # jaw
           box((hx, hy + 1.35, hz - 0.2), (2.4, 0.3, 2.6), RED_D)]           # brow ridge
    for sx in (-1, 1):
        it.append(cone((hx + sx * 1.3, hy + 1.2, hz - 1.0), (hx + sx * 2.6, hy + 3.6, hz - 3.6), 0.45, "#f0e4c8"))   # horns
        it.append(box((hx + sx * 0.75, hy + 0.15, hz + 4.42), (0.42, 0.3, 0.06), "#2a0a08"))                         # nostrils
        for k in range(2):                                                                                            # fangs
            it.append(cone((hx + sx * (0.55 + k * 0.6), hy - 1.08, hz + 3.9), (hx + sx * (0.55 + k * 0.6), hy - 1.85, hz + 3.95), 0.14, "#ffffff"))
        ex, ey, ez = hx + sx * 1.15, hy + 0.55, hz + 1.93
        it.append(box((ex + sx * 0.05, ey + 0.62, ez + 0.06), (1.25, 0.26, 0.12), RED_D, (0, 0, sx * 18)))   # angry brow
        open_ = eyes == "both" or (eyes == "one" and sx < 0)
        if open_:
            it += [box((ex, ey, ez), (1.0, 0.75, 0.08), "#ffd23a", glow=1.3),
                   box((ex, ey, ez + 0.05), (0.16, 0.7, 0.06), "#120404")]                                         # slit pupil
        else:
            it.append(box((ex, ey - 0.05, ez), (0.95, 0.14, 0.08), "#3a0a08"))                                     # shut eyelid
    # folded wings on the back
    for sx in (-1, 1):
        it.append(box((TX + sx * 5.5, 51.0, TZ - 4.5), (0.3, 6.0, 7.5), "#6a1610", (sx * 18, 0, sx * -22)))
    return it


def nose_smoke(start=0):
    hx, hy, hz = HEAD
    return [{"type": "steam", "pos": [hx + sx * 0.75, hy + 0.2, hz + 4.6], "count": 40, "spread": 0.5, "rise": 0.06,
             "size": 1.4, "color": "#8a8580", "opacity": 0.75} for sx in (-1, 1)]


def A(ch, x, z, yaw=0, face="neutralTalk", look=None):
    a = {"character": ch, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}]}
    if look:
        a["look"] = look
    return a


def cam(pos, target, fov=47, push=0.6):
    d = [target[i] - pos[i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in d))
    step = min(0.04 * n, push) / n
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target},
                                 {"u": 1, "pos": [pos[i] + d[i] * step for i in range(3)], "target": target, "ease": "linear"}]}


def props(items):
    return {"type": "props", "items": items}


STREET = {"flames": False, "houses": {"lit": 0.5}}
T = tower()
hx, hy, hz = HEAD
shots = [
    ("Menara jam + naga tidur (senja)", {"set": "fireStreet", "look": "DUSK_MAGENTA", "setParams": STREET,
        "crowds": [{"palette": "fire", "count": 22, "area": [-6, -48, 10, -32], "facing": 0, "mood": "calm", "walk": 0, "seed": 4}],
        "vfx": [props(T + clock_hands(3, 0) + dragon_on_tower("closed"))],
        "shadow": {"focus": [TX, 0, TZ], "extent": 70}, "camera": cam([6, 3.5, 16], [TX, 33, TZ], 52)}),
    ("Satu mata terbuka (ada yang bersuara)", {"set": "fireStreet", "look": "NIGHT_EMBER", "setParams": STREET,
        "vfx": [props(T + clock_hands(3, 0) + dragon_on_tower("one"))],
        "shadow": {"focus": [TX, 30, TZ], "extent": 40}, "camera": cam([hx + 6, hy + 1.5, hz + 17], [hx - 0.5, hy - 1.5, hz], 45)}),
    ("Jam macet di 12, dua mata, asap", {"set": "fireStreet", "look": "NIGHT_EMBER", "setParams": STREET,
        "vfx": [props(T + clock_hands(12, 0) + dragon_on_tower("both"))] + nose_smoke(),
        "shadow": {"focus": [TX, 30, TZ], "extent": 40}, "camera": cam([hx - 5, CLOCK_Y - 1, hz + 20], [hx, CLOCK_Y + 3.5, hz - 2], 48)}),
    ("Aku & Ibu, menara di belakang", {"set": "fireStreet", "look": "NIGHT_EMBER", "setParams": STREET,
        "actors": [A("aku", 1.6, 2, -12, "worried", [0, -0.04]), A("ibu", 3.4, 0.6, -20, "hollowShock", [0, -0.05])],
        "vfx": [props(T + clock_hands(12, 0) + dragon_on_tower("both"))] + nose_smoke(),
        "shadow": {"focus": [2, 0, -10], "extent": 70}, "camera": cam([0.5, 3.2, 12.5], [3.4, 9.5, -20], 55)}),
]

story = {"audio": "audio/monster.wav", "names": [], "sfx": [], "endHoldFrames": 1, "shots": []}
for i, (label, s) in enumerate(shots):
    story["shots"].append({"id": f"{i + 1:02d}", "cue": i, **s})
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
words = [{"w": ".", "t": float(i), "end": i + 0.5} for i in range(len(shots))]
json.dump({"speech_end": float(len(shots)), "words": words}, open(os.path.join(HERE, "words.json"), "w"), indent=1)
json.dump([label for label, _ in shots], open(os.path.join(HERE, "labels.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots written")
