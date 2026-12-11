# Monsters built with sculta, rigged by part name for the `animal` effect:
#   head*, jaw*, tail*, seg* (body segments that wave), fin*L/R, arm*L/R, leg* (FL/FR/BL/BR or L1..L4 / R1..R4), wing*.
# Z up, front = -Y (the engine's +Z), feet on z = 0, 1 unit = 1 stud. Original designs.
#   python assets/sculta/make_monsters.py [name ...]
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_world import M, B, c, ROOT, SCULTA

P = lambda v: "(" + ", ".join(f"{x:.2f}" for x in v) + ")"
A = {}
GLOWR = M("glow", "#ff3a2a", 0.4, glow="#ff2a1a", k=3.0)

# ---- 1. cacing: a giant segmented worm bursting from the ground, a round mouth ringed with teeth
def cacing():
    out, n = [], 14
    pts = [(0, -8 * (1 - math.cos(math.radians(110 * i / (n - 1)))), 18 * math.sin(math.radians(110 * i / (n - 1)))) for i in range(n)]
    for i, p in enumerate(pts[:-1]):
        r = 2.7 - 0.35 * i / n
        out.append(f'seg{i + 1:02d} = sphere({r:.2f}) | scale(1, 1, 1.15) | move{P(p)} | {M("main" if i % 2 else "accent", "#b86a6a" if i % 2 else "#9a5258", 0.7)}')
    hx, hy, hz = pts[-1]
    out.append(f'head = sphere(2.6) | move{P((hx, hy, hz))} | {M("main", "#b86a6a", 0.7)}')
    teeth = ", ".join(P((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.4)) for a in [k * math.pi / 6 for k in range(12)])
    out.append(f'headTeeth = cone(0.28, 0.02, 1.1, segs=6) | move(1.7, 0, 0.4) | add(cone(0.28, 0.02, 1.1, segs=6), at=[{teeth}]) | rot(140, 0, 0) | move{P((hx, hy - 2.0, hz - 1.7))} | {M("white", "#f4ecd8", 0.4)}')
    out.append(f'headMouth = cyl(1.75, 0.4) | rot(140, 0, 0) | move{P((hx, hy - 1.75, hz - 1.45))} | {M("dark", "#3a0e12", 0.6)}')
    out.append(f'headLip = torus(1.95, 0.42) | rot(140, 0, 0) | move{P((hx, hy - 1.7, hz - 1.4))} | {M("accent", "#d88a8a", 0.6)}')
    out.append(f'dirt = {B(9, 9, 0.8, 0, 0, 0.2, 0.3)} | add(box(2.4, 2.0, 1.2) | bevel(all, 0.3) | rot(20, 10, 30) | move(3.6, 2.0, 0.6)) | add(box(2.0, 2.2, 1.0) | bevel(all, 0.3) | rot(-15, 0, 50) | move(-3.4, -1.5, 0.5)) | {M("dirt", "#6a4a30", 0.95)}')
    return "\n".join(out)
A["cacing"] = cacing()

# ---- 2. jangkung: a very tall, thin, pale figure with no face, only a long dark slit
A["jangkung"] = f"""
legL1 = {B(0.8, 0.8, 9.0, -0.6, 0, 4.5, 0.1)} | {M("main", "#d6d0c6", 0.8)}
legR1 = {B(0.8, 0.8, 9.0, 0.6, 0, 4.5, 0.1)} | {M("main", "#d6d0c6", 0.8)}
body = {B(2.2, 1.1, 4.6, 0, 0, 11.2, 0.2)} | add({B(1.0, 0.8, 0.8, 0, 0, 13.8, 0.1)}) | {M("main", "#d6d0c6", 0.8)}
ribs = {B(1.8, 0.05, 0.12, 0, -0.57, 12.0)} | add({B(1.8, 0.05, 0.12, 0, -0.57, 11.5)}) | add({B(1.8, 0.05, 0.12, 0, -0.57, 11.0)}) | {M("dark", "#8a8478", 0.8)}
armL = {B(0.6, 0.6, 9.6, -1.5, 0, 8.6, 0.1)} | add({B(0.25, 0.25, 1.4, -1.6, -0.15, 3.2)}) | add({B(0.25, 0.25, 1.5, -1.35, -0.15, 3.1)}) | {M("main", "#d6d0c6", 0.8)}
armR = {B(0.6, 0.6, 9.6, 1.5, 0, 8.6, 0.1)} | add({B(0.25, 0.25, 1.4, 1.6, -0.15, 3.2)}) | add({B(0.25, 0.25, 1.5, 1.35, -0.15, 3.1)}) | {M("main", "#d6d0c6", 0.8)}
head = sphere(1.0) | scale(0.9, 0.9, 1.5) | move(0, 0, 15.6) | {M("main", "#e2ddd4", 0.7)}
headSlit = {B(0.16, 0.1, 1.8, 0, -0.86, 15.4)} | {M("dark", "#1a0a0a", 0.6)}
"""

# ---- 3. mata: a floating ball of flesh covered in eyes, with hanging tentacles
def mata():
    eyes, pups = [], []
    for k in range(22):
        th = math.acos(1 - 2 * (k + 0.5) / 22); ph = k * 2.39996
        n = (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
        if n[2] < -0.6 or (n[1] < -0.75):
            continue
        eyes.append(P([4.5 + 2.9 * v if i == 2 else 2.9 * v for i, v in enumerate(n)]))
        pups.append(P([4.5 + 3.32 * v if i == 2 else 3.32 * v for i, v in enumerate(n)]))
    out = [f'body = sphere(3.1) | move(0, 0, 4.5) | {M("main", "#8a2a3a", 0.6)}',
           f'eyes = sphere(0.55, at={eyes[0]}) | add(sphere(0.55), at=[{", ".join(eyes[1:])}]) | {M("white", "#f6f2ea", 0.3)}',
           f'pupils = sphere(0.24, at={pups[0]}) | add(sphere(0.24), at=[{", ".join(pups[1:])}]) | {M("dark", "#120808", 0.3)}',
           f'bigEye = sphere(1.5) | move(0, -2.3, 4.7) | {M("white", "#f6f2ea", 0.3)}',
           f'bigIris = sphere(0.75) | scale(1, 0.5, 1) | move(0, -3.55, 4.7) | {M("glow", "#f0c020", 0.4, glow="#e0a010", k=2.0)}',
           f'bigPupil = sphere(0.35) | scale(0.4, 0.4, 1.3) | move(0, -3.85, 4.7) | {M("dark", "#120808", 0.3)}']
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        x, y = math.cos(a) * 1.6, math.sin(a) * 1.6
        pts = [(x, y, 2.2), (x * 1.4, y * 1.4, 0.8), (x * 1.2 + 0.4, y * 1.2, -0.6), (x * 1.5, y * 1.5 - 0.3, -2.0)]
        out.append(f'seg{k + 1} = tube([{", ".join(P(p) for p in pts)}], r=0.3) | {M("accent", "#6a1a2a", 0.6)}')
    return "\n".join(out)
A["mata"] = mata()

# ---- 4. peti: a living crate with a toothed lower jaw and four thin legs
A["peti"] = f"""
body = {B(4.0, 3.4, 2.6, 0, 0, 4.4, 0.1)} | {M("main", "#9a6a3a", 0.8)}
bands = {B(4.1, 3.5, 0.3, 0, 0, 5.2)} | add({B(0.3, 3.5, 2.7, -1.3, 0, 4.4)}) | add({B(0.3, 3.5, 2.7, 1.3, 0, 4.4)}) | {M("metal", "#5a5a5e", 0.4, 0.7)}
teethTop = cone(0.22, 0.02, 0.6, segs=4) | rot(180, 0, 0) | move(-1.6, -1.6, 2.9) | add(cone(0.22, 0.02, 0.6, segs=4) | rot(180, 0, 0), at=[{", ".join(P((-1.6 + i * 0.46, -1.6, 2.9)) for i in range(1, 8))}]) | {M("white", "#f2ead0", 0.4)}
eyes = sphere(0.3, at=(-0.9, -1.72, 4.9)) | add(sphere(0.3, at=(0.9, -1.72, 4.9))) | {GLOWR}
jaw = {B(4.0, 3.4, 1.2, 0, 0, 2.4, 0.1)} | {M("main", "#8a5a30", 0.8)}
jawTeeth = cone(0.22, 0.02, 0.6, segs=4) | move(-1.6, -1.6, 3.1) | add(cone(0.22, 0.02, 0.6, segs=4), at=[{", ".join(P((-1.6 + i * 0.46, -1.6, 3.1)) for i in range(1, 8))}]) | {M("white", "#f2ead0", 0.4)}
tongue = {B(1.2, 2.4, 0.25, 0, -1.4, 3.0, 0.1)} | {M("accent", "#d84a6a", 0.6)}
legFL = tube([(-1.6, -1.2, 2.0), (-2.8, -2.0, 1.4), (-3.0, -2.2, 0.0)], r=0.18) | {M("dark", "#2a2a2e", 0.6)}
legFR = tube([(1.6, -1.2, 2.0), (2.8, -2.0, 1.4), (3.0, -2.2, 0.0)], r=0.18) | {M("dark", "#2a2a2e", 0.6)}
legBL = tube([(-1.6, 1.2, 2.0), (-2.8, 2.0, 1.4), (-3.0, 2.2, 0.0)], r=0.18) | {M("dark", "#2a2a2e", 0.6)}
legBR = tube([(1.6, 1.2, 2.0), (2.8, 2.0, 1.4), (3.0, 2.2, 0.0)], r=0.18) | {M("dark", "#2a2a2e", 0.6)}
"""

# ---- 5. pocong: a shrouded ghost tied at the head and feet; it hops
A["pocong"] = f"""
body = box(1.7, 1.5, 4.8) | bevel(all, 0.5, segs=3) | move(0, 0, 2.5) | add(sphere(0.95) | scale(1, 0.95, 1.05) | move(0, 0, 5.4)) | {M("cloth", "#f2efe6", 0.95)}
knots = sphere(0.32) | move(0, 0, 6.55) | add(cone(0.3, 0.02, 0.6, segs=6) | rot(0, 30, 0) | move(0.25, 0, 6.9)) | add(cone(0.3, 0.02, 0.6, segs=6) | rot(0, -30, 0) | move(-0.25, 0, 6.9)) | add(torus(0.82, 0.1) | move(0, 0, 4.7)) | add(torus(0.6, 0.1) | move(0, 0, 0.6)) | {M("accent", "#d8d2c2", 0.95)}
headFace = sphere(0.62) | scale(1, 0.4, 1.15) | move(0, -0.72, 5.4) | {M("dark", "#4a4640", 0.8)}
headEyes = sphere(0.14, at=(-0.24, -0.98, 5.55)) | add(sphere(0.14, at=(0.24, -0.98, 5.55))) | {M("white", "#ffffff", 0.3)}
"""

# ---- 6. kunti: a floating woman in a long white dress, long black hair over her face, red eyes
A["kunti"] = f"""
body = cone(1.6, 0.55, 4.0, segs=12) | align_z0(0.4) | add({B(1.2, 0.8, 0.6, 0, 0, 4.5, 0.2)}) | {M("cloth", "#eeeae4", 0.95)}
armL = {B(0.38, 0.38, 2.6, -0.85, -0.3, 3.3, 0.1)} | {M("cloth", "#eeeae4", 0.95)}
armR = {B(0.38, 0.38, 2.6, 0.85, -0.3, 3.3, 0.1)} | {M("cloth", "#eeeae4", 0.95)}
head = sphere(0.72) | move(0, 0, 5.4) | {M("main", "#d8cfc2", 0.7)}
headHair = {B(1.7, 1.8, 0.6, 0, 0.05, 6.0, 0.25)} | add({B(1.7, 0.4, 3.4, 0, -0.78, 4.3, 0.12)}) | add({B(1.8, 0.6, 4.2, 0, 0.6, 3.9, 0.15)}) | add({B(0.35, 1.4, 3.6, -0.85, 0, 4.2, 0.1)}) | add({B(0.35, 1.4, 3.6, 0.85, 0, 4.2, 0.1)}) | {M("dark", "#0e0c0e", 0.9)}
headEyes = sphere(0.09, at=(-0.22, -1.0, 5.4)) | add(sphere(0.09, at=(0.22, -1.0, 5.4))) | {GLOWR}
"""

# ---- 7. genderuwo: a huge dark hairy brute with glowing red eyes
A["genderuwo"] = f"""
legL1 = {B(1.6, 1.6, 3.6, -1.2, 0.2, 1.8, 0.3)} | {M("main", "#3a2a22", 0.95)}
legR1 = {B(1.6, 1.6, 3.6, 1.2, 0.2, 1.8, 0.3)} | {M("main", "#3a2a22", 0.95)}
body = {B(4.6, 3.0, 4.6, 0, 0.3, 5.9, 0.6)} | add({B(3.2, 2.2, 1.2, 0, 0.2, 8.6, 0.5)}) | {M("main", "#3a2a22", 0.95)}
fur = cone(0.35, 0.02, 0.9, segs=4) | rot(0, 0, 0) | move(-1.8, 0.4, 8.5) | add(cone(0.35, 0.02, 0.9, segs=4), at=[(-1.0, 0.6, 9.0), (0.0, 0.6, 9.2), (1.0, 0.6, 9.0), (1.8, 0.4, 8.5), (-2.3, 0.4, 7.6), (2.3, 0.4, 7.6)]) | {M("accent", "#2a1e18", 0.95)}
armL = {B(1.3, 1.3, 5.6, -3.0, 0.1, 5.6, 0.3)} | add({B(1.5, 1.5, 1.0, -3.0, -0.1, 2.6, 0.3)}) | {M("main", "#3a2a22", 0.95)}
armR = {B(1.3, 1.3, 5.6, 3.0, 0.1, 5.6, 0.3)} | add({B(1.5, 1.5, 1.0, 3.0, -0.1, 2.6, 0.3)}) | {M("main", "#3a2a22", 0.95)}
head = {B(2.2, 2.2, 2.0, 0, -0.9, 9.0, 0.5)} | {M("main", "#3a2a22", 0.95)}
headEyes = sphere(0.22, at=(-0.5, -2.02, 9.2)) | add(sphere(0.22, at=(0.5, -2.02, 9.2))) | {GLOWR}
headTeeth = cone(0.12, 0.01, 0.4, segs=4) | rot(180, 0, 0) | move(-0.35, -2.0, 8.45) | add(cone(0.12, 0.01, 0.4, segs=4) | rot(180, 0, 0) | move(0.35, -2.0, 8.45)) | {M("white", "#e8e0c8", 0.5)}
"""

# ---- 8. labalaba: a giant spider, eight legs, red eyes, fangs
def laba():
    out = [f'body = sphere(1) | scale(2.0, 2.3, 1.4) | move(0, -0.6, 3.4) | {M("main", "#2a2228", 0.6)}',
           f'abdomen = sphere(1) | scale(2.9, 3.5, 2.5) | move(0, 4.0, 4.2) | {M("main", "#2a2228", 0.6)}',
           f'stripes = sphere(1) | scale(2.95, 0.5, 2.55) | move(0, 3.2, 4.2) | add(sphere(1) | scale(2.6, 0.45, 2.25) | move(0, 5.2, 4.3)) | {M("accent", "#d86a1a", 0.6)}',
           f'eyes = sphere(0.28, at=(-0.5, -2.75, 3.9)) | add(sphere(0.28), at=[(0.5, -2.75, 3.9), (-0.95, -2.5, 3.7), (0.95, -2.5, 3.7), (-0.25, -2.85, 3.4), (0.25, -2.85, 3.4)]) | {GLOWR}',
           f'jaw = cone(0.35, 0.03, 1.4, segs=6) | rot(160, 0, 0) | move(-0.45, -2.6, 2.4) | add(cone(0.35, 0.03, 1.4, segs=6) | rot(160, 0, 0) | move(0.45, -2.6, 2.4)) | {M("dark", "#120c0e", 0.5)}']
    for i, y in enumerate((-1.9, -0.9, 0.2, 1.3)):
        for side, sx in (("L", -1), ("R", 1)):
            pts = [(sx * 1.5, y, 3.4), (sx * 4.2, y * 1.6 - 0.2, 6.2), (sx * 6.6, y * 2.2 - 0.3, 0.0)]
            out.append(f'leg{side}{i + 1} = tube([{", ".join(P(p) for p in pts)}], r=0.32) | {M("main", "#2a2228", 0.6)}')
    return "\n".join(out)
A["labalaba"] = laba()

# ---- fish: body, jaw, tail, fins; an optional island patch on the back
def fish(L, H, W, col, belly, teeth=True, fin=True, lure=False, armor=False, island=False, fluke=False):
    z = H / 2 + 0.3
    out = [f'body = sphere(1) | scale({W / 2:.2f}, {L / 2:.2f}, {H / 2:.2f}) | move(0, 0, {z:.2f}) | {M("main", col, 0.6)}',
           f'belly = sphere(1) | scale({W / 2 * 0.92:.2f}, {L / 2 * 0.95:.2f}, {H / 2 * 0.55:.2f}) | move(0, 0, {z - H * 0.2:.2f}) | {M("white", belly, 0.6)}',
           f'eyes = sphere({H * 0.06:.2f}, at=({-W * 0.36:.2f}, {-L * 0.36:.2f}, {z + H * 0.12:.2f})) | add(sphere({H * 0.06:.2f}, at=({W * 0.36:.2f}, {-L * 0.36:.2f}, {z + H * 0.12:.2f}))) | {GLOWR if lure else M("dark", "#0a0a0c", 0.2)}',
           f'jaw = sphere(1) | scale({W * 0.38:.2f}, {L * 0.2:.2f}, {H * 0.14:.2f}) | move(0, {-L * 0.34:.2f}, {z - H * 0.3:.2f}) | {M("accent", belly, 0.6)}',
           f'tail = sphere(1) | scale({W * 0.12:.2f}, {L * 0.12:.2f}, {H * 0.25:.2f}) | move(0, {L * 0.52:.2f}, {z:.2f}) | add(box({W * 0.1:.2f}, {L * 0.16:.2f}, {H * 0.95:.2f}) | bevel(all, {W * 0.04:.2f}) | rot(-30, 0, 0) | move(0, {L * 0.6:.2f}, {z + H * 0.25:.2f})) | add(box({W * 0.1:.2f}, {L * 0.14:.2f}, {H * 0.7:.2f}) | bevel(all, {W * 0.04:.2f}) | rot(35, 0, 0) | move(0, {L * 0.6:.2f}, {z - H * 0.22:.2f})) | {M("main", col, 0.6)}',
           f'finL = box({W * 0.5:.2f}, {L * 0.12:.2f}, {H * 0.05:.2f}) | bevel(all, {H * 0.02:.2f}) | rot(0, -25, 20) | move({-W * 0.6:.2f}, {-L * 0.1:.2f}, {z - H * 0.2:.2f}) | {M("main", col, 0.6)}',
           f'finR = box({W * 0.5:.2f}, {L * 0.12:.2f}, {H * 0.05:.2f}) | bevel(all, {H * 0.02:.2f}) | rot(0, 25, -20) | move({W * 0.6:.2f}, {-L * 0.1:.2f}, {z - H * 0.2:.2f}) | {M("main", col, 0.6)}']
    if fluke:   # a whale's tail lies flat: two wide flukes left and right
        out[4] = f'tail = sphere(1) | scale({W * 0.14:.2f}, {L * 0.14:.2f}, {H * 0.14:.2f}) | move(0, {L * 0.52:.2f}, {z:.2f}) | add(box({W * 0.7:.2f}, {L * 0.12:.2f}, {H * 0.06:.2f}) | bevel(all, {H * 0.025:.2f}) | rot(0, 0, 28) | move({-W * 0.32:.2f}, {L * 0.62:.2f}, {z:.2f})) | add(box({W * 0.7:.2f}, {L * 0.12:.2f}, {H * 0.06:.2f}) | bevel(all, {H * 0.025:.2f}) | rot(0, 0, -28) | move({W * 0.32:.2f}, {L * 0.62:.2f}, {z:.2f})) | {M("main", col, 0.6)}'
    if fin:
        out.append(f'dorsal = cone({L * 0.08:.2f}, 0.05, {H * 0.55:.2f}, segs=4) | scale(0.3, 1.4, 1) | rot(-20, 0, 0) | move(0, {L * 0.02:.2f}, {z + H * 0.42:.2f}) | {M("main", col, 0.6)}')
    if teeth:
        tt = ", ".join(P((math.cos(a) * W * 0.3, -L * 0.36 - math.sin(a) * L * 0.08, z - H * 0.16)) for a in [k * math.pi / 9 for k in range(1, 9)])
        out.append(f'teeth = cone({H * 0.035:.2f}, 0.01, {H * 0.14:.2f}, segs=4) | rot(180, 0, 0) | move({W * 0.3:.2f}, {-L * 0.36:.2f}, {z - H * 0.16:.2f}) | add(cone({H * 0.035:.2f}, 0.01, {H * 0.14:.2f}, segs=4) | rot(180, 0, 0), at=[{tt}]) | {M("cloth", "#f6f0dc", 0.4)}')
    if lure:
        out.append(f'lure = tube([(0, {-L * 0.3:.2f}, {z + H * 0.45:.2f}), (0, {-L * 0.45:.2f}, {z + H * 0.9:.2f}), (0, {-L * 0.62:.2f}, {z + H * 0.75:.2f})], r={H * 0.025:.2f}) | {M("dark", "#2a2a30", 0.6)}')
        out.append(f'lureBulb = sphere({H * 0.08:.2f}) | move(0, {-L * 0.63:.2f}, {z + H * 0.66:.2f}) | {M("glow", "#a0f0ff", 0.3, glow="#60e8ff", k=4.0)}')
    if armor:
        out.append(f'plates = sphere(1) | scale({W * 0.54:.2f}, {L * 0.2:.2f}, {H * 0.56:.2f}) | move(0, {-L * 0.28:.2f}, {z + H * 0.03:.2f}) | {M("metal", "#6a6458", 0.7, 0.3)}')
    if island:   # a grassy flat patch on the back, for a village
        out.append(f'island = cyl({W * 0.42:.2f}, {H * 0.12:.2f}, segs=16, at=(0, {-L * 0.04:.2f}, {z + H * 0.44:.2f})) | scale(1, {L / W * 0.55:.2f}, 1) | {M("grass", "#5aa83a", 0.95)}')
        out.append(f'islandRock = cyl({W * 0.44:.2f}, {H * 0.2:.2f}, segs=16, at=(0, {-L * 0.04:.2f}, {z + H * 0.33:.2f})) | scale(1, {L / W * 0.55:.2f}, 1) | {M("rock", "#8a7a5a", 0.95)}')
    return "\n".join(out)
A["ikan_lentera"] = fish(8, 5, 5, "#2a2a3a", "#4a4a5a", lure=True, fin=False)
A["megalodon"] = fish(20, 4.6, 4.2, "#5a6a7a", "#e8ecf0")
A["ikan_purba"] = fish(14, 4.4, 3.8, "#6a5a48", "#c8b898", armor=True)
A["paus"] = fish(34, 8.0, 8.5, "#3a5a7a", "#c8d4dc", teeth=False, fin=True, fluke=True)
A["paus_pulau"] = fish(60, 14.0, 15.0, "#3a5a7a", "#c8d4dc", teeth=False, fin=False, island=True, fluke=True)
A["purba_pulau"] = fish(60, 14.0, 15.0, "#5a4e40", "#b8a888", armor=True, fin=False, island=True)

# ---- kura_pulau: a giant turtle whose flat shell top is grass, for a village
A["kura_pulau"] = f"""
shell = sphere(1) | scale(30, 34, 13) | cut(box(80, 80, 20, at=(0, 0, -10))) | cut(box(80, 80, 20, at=(0, 0, 21))) | move(0, 0, 5) | {M("main", "#5a6a3a", 0.85)}
rim = sphere(1) | scale(31, 35, 2.4) | move(0, 0, 5) | {M("accent", "#8a7a4a", 0.85)}
island = sphere(1) | scale(20.3, 23, 1.2) | move(0, 0, 16.2) | {M("grass", "#5aa83a", 0.95)}
plates = cyl(6, 0.3, segs=6, at=(18, -14, 11)) | add(cyl(6, 0.3, segs=6), at=[(-18, -14, 11), (18, 14, 11), (-18, 14, 11), (24, 0, 9), (-24, 0, 9)]) | rot(0, 0, 0) | {M("dark", "#45542c", 0.85)}
head = sphere(1) | scale(6.5, 8.5, 6) | move(0, -38, 7.5) | {M("skin", "#7a8a5a", 0.8)}
headEyes = sphere(1.1, at=(-4.4, -42, 9.5)) | add(sphere(1.1, at=(4.4, -42, 9.5))) | {M("dark", "#0a0a0c", 0.2)}
jaw = sphere(1) | scale(5.5, 6.5, 2.0) | move(0, -40, 4.0) | {M("skin", "#7a8a5a", 0.8)}
legFL = sphere(1) | scale(5, 7, 4.5) | move(-24, -22, 3.5) | {M("skin", "#7a8a5a", 0.8)}
legFR = sphere(1) | scale(5, 7, 4.5) | move(24, -22, 3.5) | {M("skin", "#7a8a5a", 0.8)}
legBL = sphere(1) | scale(5, 6, 4.0) | move(-22, 24, 3.2) | {M("skin", "#7a8a5a", 0.8)}
legBR = sphere(1) | scale(5, 6, 4.0) | move(22, 24, 3.2) | {M("skin", "#7a8a5a", 0.8)}
tail = cone(3, 0.4, 8, segs=8) | rot(-90, 0, 0) | move(0, 36, 4) | {M("skin", "#7a8a5a", 0.8)}
"""

# ---- raksasa: a hunched mossy stone giant with a flat grassy back, for a village
A["raksasa"] = f"""
legL1 = {B(5, 5, 12, -4.5, 1, 6, 0.8)} | {M("main", "#7a7a72", 0.9)}
legR1 = {B(5, 5, 12, 4.5, 1, 6, 0.8)} | {M("main", "#7a7a72", 0.9)}
body = {B(16, 13, 13, 0, 1.5, 18.5, 1.5)} | {M("main", "#7a7a72", 0.9)}
moss = {B(20, 17, 1.6, 0, 1.5, 25.3, 0.6)} | add({B(4, 3, 3, -6, -5, 14, 0.8)}) | add({B(3, 3, 3, 6.5, 6, 16, 0.8)}) | {M("grass", "#5a9a3a", 0.95)}
cliff = {B(19.4, 16.4, 1.6, 0, 1.5, 24.2, 0.6)} | {M("rock", "#6a5a48", 0.95)}
armL = {B(4.4, 4.4, 15, -10.5, 0, 15.5, 0.8)} | add({B(5.2, 5.2, 4, -10.5, -0.5, 7, 1.0)}) | {M("main", "#7a7a72", 0.9)}
armR = {B(4.4, 4.4, 15, 10.5, 0, 15.5, 0.8)} | add({B(5.2, 5.2, 4, 10.5, -0.5, 7, 1.0)}) | {M("main", "#7a7a72", 0.9)}
head = {B(6, 6, 5.5, 0, -7.5, 19.5, 1.0)} | {M("main", "#8a8a80", 0.9)}
headEyes = {B(1.2, 0.3, 0.7, -1.4, -10.55, 20.4)} | add({B(1.2, 0.3, 0.7, 1.4, -10.55, 20.4)}) | {M("glow", "#a0f0ff", 0.3, glow="#60d8ff", k=3.0)}
headBrow = {B(5.0, 1.0, 1.0, 0, -10.3, 21.4, 0.3)} | {M("dark", "#5a5a52", 0.9)}
"""


# ================================================================== v2: scarier, smoother monsters
SM = "smooth(angle=40)"

def cacing_raksasa():
    """a pale glossy worm, bulging segments trailing on the ground then rearing up; a flared hood with a huge black gaping
    mouth and staring eyes"""
    out = []
    pts = []
    for i in range(12):                     # the trailing body on the ground, snaking away behind
        u = i / 11
        pts.append((6 * math.sin(u * 4.2), 44 - 36 * u, 2.6))
    for i in range(1, 15):                  # rearing up and bending forward
        a = math.radians(100 * i / 14)
        pts.append((0, 8 - 10 * (1 - math.cos(a)), 2.6 + 24 * math.sin(a)))
    for i, p in enumerate(pts):
        big = 1.0 if i % 2 else 0.86
        r = (3.0 - 0.9 * max(0, i - 12) / 14) * big
        out.append(f'seg{i + 1:02d} = sphere({r:.2f}) | scale(1.08, 1.0, 1.0) | {SM} | move{P(p)} | {M("main", "#e6d2a8", 0.28)}')
    hx, hy, hz = pts[-1]
    head = (f'sphere(1) | scale(6.2, 3.8, 4.6) | subsurf(levels=1) | cut(sphere(1) | scale(4.4, 3.0, 3.0) | move(0, -3.0, -0.6)) | {SM}')
    T = f'scale(1.75, 1.75, 1.75) | rot(28, 0, 0) | move({hx:.2f}, {hy - 4.2:.2f}, {hz + 2.6:.2f})'
    out.append(f'head = {head} | {T} | {M("main", "#e6d2a8", 0.28)}')
    out.append(f'headMouth = sphere(1) | scale(4.2, 2.4, 2.8) | {SM} | move(0, -1.9, -0.6) | {T} | {M("dark", "#0c0e14", 0.15)}')
    out.append(f'headLip = torus(1, 0.32) | scale(4.4, 3.0, 1) | rot(90, 0, 0) | {SM} | move(0, -2.75, -0.6) | {T} | {M("accent", "#b89a6a", 0.3)}')
    out.append(f'headEyeRing = sphere(1.05, at=(-1.9, -2.7, 2.4)) | add(sphere(1.05, at=(1.9, -2.7, 2.4))) | {SM} | {T} | {M("dark", "#0c0e14", 0.15)}')
    out.append(f'headEyes = sphere(0.78, at=(-1.9, -3.2, 2.45)) | add(sphere(0.78, at=(1.9, -3.2, 2.45))) | {SM} | {T} | {M("white", "#f6f6f2", 0.1)}')
    out.append(f'headPupils = sphere(0.26, at=(-1.9, -3.95, 2.45)) | add(sphere(0.26, at=(1.9, -3.95, 2.45))) | {T} | {M("cloth", "#0c0e14", 0.1)}')
    out.append(f'dirt = {B(14, 10, 1.0, 0, 8, 0.3, 0.4)} | add(box(3.4, 2.6, 1.6) | bevel(all, 0.4) | rot(20, 10, 30) | move(4.6, 10.0, 0.8)) | add(box(2.8, 3.0, 1.4) | bevel(all, 0.4) | rot(-15, 0, 50) | move(-4.4, 6.5, 0.7)) | {M("dirt", "#6a4a30", 0.95)}')
    return "\n".join(out)
A["cacing_raksasa"] = cacing_raksasa()


def laba2():
    """a glossy black giant spider: jointed legs that rise high and plant wide, eight red eyes, fangs and palps"""
    G = M("main", "#16141a", 0.22)
    out = [f'body = sphere(1) | scale(3.0, 3.4, 2.2) | {SM} | move(0, -1.0, 5.2) | {G}',
           f'abdomen = sphere(1) | scale(4.4, 5.4, 3.9) | {SM} | move(0, 6.0, 6.4) | {G}',
           f'marks = sphere(1) | scale(1.0, 2.6, 0.5) | {SM} | move(0, 6.2, 10.2) | add(sphere(1) | scale(0.7, 0.7, 0.4) | move(0, 3.4, 9.6)) | {M("accent", "#8a1010", 0.3)}',
           f'eyes = sphere(0.55, at=(-0.75, -4.1, 6.3)) | add(sphere(0.55, at=(0.75, -4.1, 6.3))) | add(sphere(0.32), at=[(-1.6, -3.8, 6.0), (1.6, -3.8, 6.0), (-0.45, -4.3, 5.4), (0.45, -4.3, 5.4), (-1.3, -3.6, 6.7), (1.3, -3.6, 6.7)]) | {GLOWR}',
           f'jaw = tube([(-0.7, -3.8, 4.4), (-0.8, -4.6, 3.2), (-0.5, -4.4, 2.2)], r=0.42) | add(tube([(0.7, -3.8, 4.4), (0.8, -4.6, 3.2), (0.5, -4.4, 2.2)], r=0.42)) | add(cone(0.3, 0.02, 1.0, segs=8) | rot(165, 0, 0) | move(-0.5, -4.35, 1.8)) | add(cone(0.3, 0.02, 1.0, segs=8) | rot(165, 0, 0) | move(0.5, -4.35, 1.8)) | {M("dark", "#2a0a0e", 0.3)}',
           f'palps = tube([(-1.4, -3.4, 4.6), (-2.4, -5.0, 4.0), (-2.2, -5.8, 2.6)], r=0.32) | add(tube([(1.4, -3.4, 4.6), (2.4, -5.0, 4.0), (2.2, -5.8, 2.6)], r=0.32)) | {G}']
    for i, y in enumerate((-2.6, -1.4, -0.2, 1.0)):
        for side, sx in (("L", -1), ("R", 1)):
            a, b, c_, d = (sx * 2.4, y, 5.4), (sx * 6.5, y * 1.9 - 0.4, 10.5), (sx * 10.5, y * 2.7 - 0.6, 3.6), (sx * 11.6, y * 3.0 - 0.6, 0.0)
            out.append(f'leg{side}{i + 1} = tube([{P(a)}, {P(b)}], r=0.72) | add(sphere(0.85, at={P(b)})) | add(tube([{P(b)}, {P(c_)}], r=0.55)) | add(sphere(0.6, at={P(c_)})) | add(tube([{P(c_)}, {P(d)}], r=0.32)) | {SM} | {G}')
    return "\n".join(out)
A["labalaba_raksasa"] = laba2()


def big_mouth_fish(col, belly, gum, teeth_col, eye, flat=True, L=1.0, n_teeth=16, tooth=1.6, wide=1.0, ridge=True):
    """a huge fish with its mouth wide open: a dome of a head over a dropped lower jaw, a red throat and rows of teeth"""
    sh = "flat()" if flat else SM
    W, H = 7.4 * wide, 6.8
    hinge = f'move(0, -8, 0) | rot(34, 0, 0) | move(0, 2.0, 6.5)'
    up = ", ".join(P((W * 0.93 * math.cos(a), -6 + 11 * 0.93 * math.sin(a), 6.7)) for a in [math.radians(196 + k * 148 / (n_teeth - 1)) for k in range(n_teeth)])
    lo = ", ".join(P((W * 0.88 * math.cos(a), 10.5 * 0.88 * math.sin(a), -0.2)) for a in [math.radians(200 + k * 140 / (n_teeth - 2)) for k in range(n_teeth - 1)])
    out = [f'body = sphere(1) | scale({W * 0.95:.2f}, {24 * L:.2f}, 6.4) | {sh} | move(0, {12 * L:.2f}, 6.5) | add(sphere(1) | scale({W:.2f}, 11, {H:.2f}) | cut(box(40, 40, 14, at=(0, 0, -7))) | {sh} | move(0, -6, 6.5)) | {M("main", col, 0.35 if not flat else 0.7)}',
           f'belly = sphere(1) | scale({W * 0.9:.2f}, {22 * L:.2f}, 3.2) | {sh} | move(0, {13 * L:.2f}, 3.6) | {M("white", belly, 0.5)}',
           f'throat = sphere(1) | scale({W * 0.86:.2f}, 9.6, 6.0) | {SM} | move(0, -4.2, 4.2) | {M("gum", gum, 0.35)}',
           f'gullet = sphere(1) | scale({W * 0.45:.2f}, 2.5, 3.0) | {SM} | move(0, -0.8, 5.2) | {M("dark", "#120406", 0.4)}',
           f'teeth = cone({tooth * 0.33:.2f}, 0.02, {tooth:.2f}, segs=6) | rot(180, 0, 0) | move{up.split("), ")[0]}) | add(cone({tooth * 0.33:.2f}, 0.02, {tooth:.2f}, segs=6) | rot(180, 0, 0), at=[{up}]) | {M("cloth", teeth_col, 0.3)}',
           f'jaw = sphere(1) | scale({W * 0.95:.2f}, 10.5, 4.6) | cut(box(40, 40, 10, at=(0, 0, 5))) | {sh} | {hinge} | {M("main", col, 0.35 if not flat else 0.7)}',
           f'jawGum = sphere(1) | scale({W * 0.86:.2f}, 9.5, 0.8) | {SM} | move(0, 0, -0.3) | {hinge} | {M("gum", gum, 0.35)}',
           f'jawTongue = sphere(1) | scale({W * 0.4:.2f}, 6.0, 1.2) | {SM} | move(0, 1.5, 0.2) | {hinge} | {M("accent", "#c83a4a", 0.35)}',
           f'jawTeeth = cone({tooth * 0.33:.2f}, 0.02, {tooth * 0.9:.2f}, segs=6) | move{lo.split("), ")[0]}) | add(cone({tooth * 0.33:.2f}, 0.02, {tooth * 0.9:.2f}, segs=6), at=[{lo}]) | {hinge} | {M("cloth", teeth_col, 0.3)}',
           f'eyes = sphere(0.9, at=({-W * 0.86:.2f}, -10.5, 9.0)) | add(sphere(0.9, at=({W * 0.86:.2f}, -10.5, 9.0))) | scale(1, 1, 1) | {SM} | {eye}',
           f'gills = box(0.3, 0.5, 4.0) | move({-W * 0.98:.2f}, 1, 6.5) | add(box(0.3, 0.5, 4.0), at=[({-W * 0.98:.2f}, 2.4, 6.5), ({-W * 0.96:.2f}, 3.8, 6.5), ({W * 0.98:.2f}, 1, 6.5), ({W * 0.98:.2f}, 2.4, 6.5), ({W * 0.96:.2f}, 3.8, 6.5)]) | {M("dark", "#1a1a22", 0.5)}',
           f'tail = sphere(1) | scale(2.0, 4.0, 3.0) | move(0, {35 * L:.2f}, 6.5) | add(box(0.8, 6.0, 15.0) | bevel(all, 0.3) | rot(-32, 0, 0) | move(0, {39 * L:.2f}, 11.0)) | add(box(0.8, 5.0, 11.0) | bevel(all, 0.3) | rot(36, 0, 0) | move(0, {38.5 * L:.2f}, 2.6)) | {sh} | {M("main", col, 0.35 if not flat else 0.7)}',
           f'finL = box(7.0, 4.0, 0.5) | bevel(all, 0.2) | rot(0, -25, 25) | move({-W - 2.5:.2f}, 4, 3.4) | {sh} | {M("main", col, 0.5)}',
           f'finR = box(7.0, 4.0, 0.5) | bevel(all, 0.2) | rot(0, 25, -25) | move({W + 2.5:.2f}, 4, 3.4) | {sh} | {M("main", col, 0.5)}']
    if ridge:
        sp = ", ".join(P((0, y, 12.6 - abs(y - 8) * 0.06)) for y in range(-2, 30, 4))
        out.append(f'spines = cone(0.9, 0.05, 3.2, segs=5) | rot(-30, 0, 0) | move(0, -6, 12.6) | add(cone(0.9, 0.05, 3.2, segs=5) | rot(-30, 0, 0), at=[{sp}]) | {sh} | {M("main", col, 0.6)}')
    return "\n".join(out)
A["ikan_raksasa"] = big_mouth_fish("#9aa0a4", "#c8ccd0", "#b8142a", "#efe2b8", M("dark", "#0a0a0c", 0.1), flat=True, n_teeth=12, tooth=3.8)
A["hiu_biru"] = big_mouth_fish("#1f3aa8", "#2a4ac8", "#a01224", "#ffffff", M("glow", "#a8f0ff", 0.2, glow="#60e0ff", k=5.0), flat=False, n_teeth=15, tooth=4.2, wide=1.12, ridge=False)


def kura2():
    """a giant sea turtle: a scuted shell whose flat top is an island of grass and rock, flippers, a beaked head"""
    plates = []
    for k in range(14):
        a = k * 2 * math.pi / 14
        plates.append(P((math.cos(a) * 27.5, math.sin(a) * 31.5, 9.0)))
    return f"""
shell = sphere(1) | scale(30, 34, 13) | cut(box(80, 80, 20, at=(0, 0, -10))) | cut(box(80, 80, 20, at=(0, 0, 21))) | {SM} | move(0, 0, 5) | {M("main", "#4a5a32", 0.6)}
scutes = cyl(5.2, 1.0, segs=6, rot=(0, 0, 0), at={plates[0]}) | add(cyl(5.2, 1.0, segs=6), at=[{", ".join(plates[1:])}]) | {M("dark", "#3a4626", 0.6)}
rim = sphere(1) | scale(31.5, 35.5, 2.6) | {SM} | move(0, 0, 5) | {M("accent", "#9a8a5a", 0.6)}
cliff = cyl(21, 2.6, segs=28, at=(0, 0, 15.6)) | scale(1, 1.13, 1) | {M("rock", "#7a6a50", 0.9)}
island = cyl(20.4, 1.2, segs=28, at=(0, 0, 17.0)) | scale(1, 1.13, 1) | {M("grass", "#5aa83a", 0.95)}
head = sphere(1) | scale(7, 9.5, 6.5) | {SM} | move(0, -40, 9) | add(sphere(1) | scale(5.5, 9, 5) | {SM} | move(0, -32, 7)) | {M("skin", "#6a7a4a", 0.5)}
headBeak = sphere(1) | scale(4.4, 3.4, 3.0) | {SM} | move(0, -48.5, 8.0) | {M("dark", "#3a3a2a", 0.4)}
headEyes = sphere(1.3, at=(-5.0, -44, 11.5)) | add(sphere(1.3, at=(5.0, -44, 11.5))) | {SM} | {M("cloth", "#0a0a0c", 0.1)}
headSpots = sphere(1.0, at=(-4, -37, 14.2)) | add(sphere(1.0), at=[(3, -36, 14.4), (0, -41, 15.0), (-5.5, -33, 11.5), (5.8, -34, 11.2)]) | {M("accent", "#4a5a32", 0.6)}
legFL = sphere(1) | scale(15, 6, 2.2) | {SM} | rot(0, 0, -30) | move(-30, -22, 4.0) | {M("skin", "#6a7a4a", 0.5)}
legFR = sphere(1) | scale(15, 6, 2.2) | {SM} | rot(0, 0, 30) | move(30, -22, 4.0) | {M("skin", "#6a7a4a", 0.5)}
legBL = sphere(1) | scale(9, 5, 2.0) | {SM} | rot(0, 0, 35) | move(-24, 28, 3.6) | {M("skin", "#6a7a4a", 0.5)}
legBR = sphere(1) | scale(9, 5, 2.0) | {SM} | rot(0, 0, -35) | move(24, 28, 3.6) | {M("skin", "#6a7a4a", 0.5)}
tail = cone(3, 0.4, 8, segs=10) | rot(-90, 0, 0) | move(0, 37, 4) | {M("skin", "#6a7a4a", 0.5)}
"""
A["kura_pulau"] = kura2()


# ================================================================== v3: everything rebuilt (realistic shapes; skins and motion come from the engine)
import random as _rnd

def teeth(points, r, length, down=True, tilt=20, seed=1, mat=None):
    """cones on a mouth rim, pointing down (upper jaw) or up (lower jaw), leaning in toward the middle, uneven lengths"""
    R = _rnd.Random(seed); parts = []
    for (x, y, z, ang) in points:
        L = length * R.uniform(0.65, 1.15)
        # sculta cones are centred on their middle: shift by half a length so the base sits on the gum line
        e = f"cone({r * L / length:.2f}, 0.02, {L:.2f}, segs=5) | move(0, 0, {L / 2:.2f})" + (" | rot(180, 0, 0)" if down else "") + f" | rot(0, {tilt if down else -tilt}, 0) | rot(0, 0, {ang:.1f}) | move({x:.2f}, {y:.2f}, {z:.2f})"
        parts.append(e)
    return parts[0] + "".join(f" | add({e})" for e in parts[1:]) + " | " + (mat or M("cloth", "#efe6cc", 0.3))


def rim(rx, ry, cx, cy, z, a0, a1, n):
    """n points on an ellipse arc (degrees), with the angle that points inward"""
    out = []
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * k / max(1, n - 1))
        out.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z, math.degrees(a)))
    return out


def cacing3(rear=24.0, trail=12, mouth_scale=1.0):
    """a horror sandworm: ringed pale flesh snaking away over the ground behind, the front rearing up in an S and
    leaning forward; the head ends in a round maw of flared lips and three rings of hooked teeth down a red throat"""
    out, pts = [], []
    for i in range(trail):                  # the tail end, snaking away behind and to the side
        u = i / max(1, trail - 1)
        pts.append((-14 + 14 * u + 6 * math.sin(u * 5.0), 52 - 44 * u, 2.9))
    for i in range(1, 19):                  # rearing up in an S, leaning forward over its prey
        u = i / 18; a = math.radians(128 * u)
        pts.append((3.5 * math.sin(u * math.pi * 1.6), 8 - 16 * (1 - math.cos(a)), 2.9 + rear * math.sin(a)))
    n = len(pts)
    for i, p in enumerate(pts):
        q = pts[min(n - 1, i + 1)]; o = pts[max(0, i - 1)]
        ty, tz = (q[1] - o[1]), (q[2] - o[2]); rx = math.degrees(math.atan2(-ty, tz))
        r = 3.1 - 0.45 * max(0, i - trail) / 18 - (0.9 * (1 - i / trail) if i < trail else 0)
        out.append(f'seg{i + 1:02d} = sphere({r:.2f}) | scale(1.05, 1.05, 0.88) | rot({rx:.1f}, 0, 0) | add(torus({r * 0.94:.2f}, {r * 0.13:.2f}) | rot({rx:.1f}, 0, 0)) | {SM} | move{P(p)} | {M("main" if i % 2 else "accent", "#d8c0b0" if i % 2 else "#b89a8c", 0.3)}')
    hx, hy, hz = pts[-1]; px, py, pz = pts[-2]
    rxh = math.degrees(math.atan2(-(hy - py), hz - pz))
    T = f'scale({mouth_scale:.2f}, {mouth_scale:.2f}, {mouth_scale:.2f}) | rot({rxh:.1f}, 0, 0) | move({hx:.2f}, {hy:.2f}, {hz:.2f})'
    out.append(f'head = cyl(2.8, 2.4, segs=24) | add(torus(2.75, 0.65) | move(0, 0, 1.3)) | {SM} | {T} | {M("main", "#d8c0b0", 0.3)}')
    petals = "".join(f" | add(sphere(1) | scale(1.4, 0.42, 2.2) | rot(-40, 0, 0) | move(0, 2.9, 2.2) | rot(0, 0, {k * 72 + 36}))" for k in range(1, 5))
    out.append(f'headLips = sphere(1) | scale(1.4, 0.42, 2.2) | rot(-40, 0, 0) | move(0, 2.9, 2.2) | rot(0, 0, 36){petals} | {SM} | {T} | {M("accent", "#a8706a", 0.3)}')
    out.append(f'headThroat = cone(2.4, 0.5, 2.6, segs=24) | rot(180, 0, 0) | move(0, 0, 1.5) | {T} | {M("dark", "#3a060c", 0.3)}')
    out.append(f'headGums = torus(2.3, 0.45) | move(0, 0, 1.4) | add(torus(1.65, 0.38) | move(0, 0, 0.85)) | {SM} | {T} | {M("gum", "#8a1424", 0.3)}')
    tt = []
    for ring, (rr, zz, L) in enumerate(((2.35, 1.8, 1.2), (1.75, 1.15, 0.95), (1.2, 0.55, 0.75))):
        nn = 14 - ring * 3
        for k in range(nn):
            a = 360 * (k + ring * 0.5) / nn
            tt.append(f"cone({0.3 * L:.2f}, 0.02, {L:.2f}, segs=5) | rot(0, -125, 0) | move({rr:.2f}, 0, {zz:.2f}) | rot(0, 0, {a:.1f})")
    out.append("headTeeth = " + tt[0] + "".join(f" | add({e})" for e in tt[1:]) + f" | {T} | " + M("cloth", "#efe2c4", 0.3))
    return "\n".join(out)
A["cacing_raksasa"] = cacing3()
A["cacing"] = cacing3(rear=18.0, trail=6)
A["labalaba"] = A["labalaba_raksasa"]


def fish3(L, H, W, col, belly, mouth="closed", lure=False, armor=False, island=False, fluke=False, dorsal=True, eye=None, toothL=None, n_teeth=14, gum="#8a1424", seed=3):
    """a torpedo-shaped fish lofted from oval sections; mouth: closed (a line of teeth showing), open (jaw dropped),
    gape (very wide). Teeth sit inside the lips and lean in."""
    st = [(0.0, 0.05), (0.08, 0.35), (0.2, 0.72), (0.34, 1.0), (0.5, 0.95), (0.66, 0.75), (0.82, 0.42), (0.94, 0.18), (1.0, 0.1)]
    secs = []
    for (u, f) in st:
        w, h = max(0.25, W / 2 * f), max(0.25, H / 2 * f)
        z = L * (1 - u)                         # z = L at the nose
        secs.append(f"({z - L / 2:.2f}, [" + ", ".join(f"({w * math.cos(2 * math.pi * k / 16):.2f}, {h * math.sin(2 * math.pi * k / 16) + (0.12 * H * (1 - f) if u > 0.6 else 0):.2f})" for k in range(16)) + "])")
    zc = H / 2 + 0.3
    body = f"loft([{', '.join(secs)}]) | rot(90, 0, 0) | {SM} | move(0, 0, {zc:.2f})"
    out = [f'body = {body} | {M("main", col, 0.4)}',
           f'belly = sphere(1) | scale({W * 0.42:.2f}, {L * 0.4:.2f}, {H * 0.26:.2f}) | {SM} | move(0, {-L * 0.02:.2f}, {zc - H * 0.24:.2f}) | {M("white", belly, 0.5)}']
    ey = eye or M("dark", "#050507", 0.05)
    out.append(f'eyes = sphere({H * 0.065:.2f}, at=({-W * 0.33:.2f}, {-L * 0.36:.2f}, {zc + H * 0.13:.2f})) | add(sphere({H * 0.065:.2f}, at=({W * 0.33:.2f}, {-L * 0.36:.2f}, {zc + H * 0.13:.2f}))) | {SM} | {ey}')
    # mouth: a dark slit / opening under the snout, and a jaw hinged behind it
    mz, my = zc - H * 0.12, -L * 0.34
    gap = {"closed": 8, "open": 24, "gape": 40}[mouth]
    hinge = f"move(0, {L * 0.12:.2f}, 0) | rot({gap}, 0, 0) | move(0, {my - L * 0.12 + L * 0.1:.2f}, {mz:.2f})"
    out.append(f'mouth = sphere(1) | scale({W * 0.34:.2f}, {L * 0.13:.2f}, {H * 0.2:.2f}) | {SM} | move(0, {my - L * 0.02:.2f}, {mz - H * 0.02:.2f}) | {M("gum", "#4a0610", 0.4)}')
    out.append(f'jaw = sphere(1) | scale({W * 0.36:.2f}, {L * 0.15:.2f}, {H * 0.1:.2f}) | cut(box(80, 80, 40, at=(0, 0, 20))) | {SM} | {hinge} | {M("main", col, 0.4)}')
    out.append(f'jawGum = sphere(1) | scale({W * 0.31:.2f}, {L * 0.13:.2f}, {H * 0.03:.2f}) | {SM} | {hinge} | {M("gum", gum, 0.35)}')
    tl = toothL or H * 0.13
    up = rim(W * 0.3, L * 0.12, 0, my - L * 0.02, mz + H * 0.02, 200, 340, n_teeth)
    out.append("teeth = " + teeth(up, tl * 0.3, tl, True, 18, seed))
    lo = rim(W * 0.28, L * 0.11, 0, L * 0.0, H * 0.02, 205, 335, n_teeth - 2)
    out.append("jawTeeth = " + teeth(lo, tl * 0.3, tl * 0.85, False, 18, seed + 1)[:-len(M("cloth", "#efe6cc", 0.3))] + f"{hinge} | " + M("cloth", "#efe6cc", 0.3))
    out.append(f'gills = box(0.25, {L * 0.012:.2f}, {H * 0.45:.2f}) | move({-W * 0.47:.2f}, {-L * 0.22:.2f}, {zc:.2f}) | add(box(0.25, {L * 0.012:.2f}, {H * 0.45:.2f}), at=[' + ", ".join(f"({sx * W * 0.47:.2f}, {-L * 0.22 + k * L * 0.03:.2f}, {zc:.2f})" for sx in (-1, 1) for k in range(4) if not (sx == -1 and k == 0)) + f']) | {M("dark", "#14141a", 0.5)}')
    if fluke:
        out.append(f'tail = sphere(1) | scale({W * 0.12:.2f}, {L * 0.06:.2f}, {H * 0.1:.2f}) | move(0, {L * 0.5:.2f}, {zc:.2f}) | add(sphere(1) | scale({W * 0.7:.2f}, {L * 0.07:.2f}, {H * 0.035:.2f}) | {SM} | move(0, {L * 0.55:.2f}, {zc:.2f})) | {M("main", col, 0.4)}')
    else:
        out.append(f'tail = sphere(1) | scale({W * 0.1:.2f}, {L * 0.06:.2f}, {H * 0.12:.2f}) | move(0, {L * 0.5:.2f}, {zc:.2f}) | add(cone({L * 0.09:.2f}, 0.05, {H * 0.95:.2f}, segs=8) | scale(0.18, 1, 1) | rot(-38, 0, 0) | move(0, {L * 0.52:.2f}, {zc:.2f})) | add(cone({L * 0.07:.2f}, 0.05, {H * 0.75:.2f}, segs=8) | scale(0.18, 1, 1) | rot(-142, 0, 0) | move(0, {L * 0.52:.2f}, {zc:.2f})) | {SM} | {M("main", col, 0.4)}')
    out.append(f'finL = cone({L * 0.07:.2f}, 0.05, {W * 0.75:.2f}, segs=8) | scale(1, 0.25, 1) | rot(0, -105, -30) | move({-W * 0.4:.2f}, {-L * 0.12:.2f}, {zc - H * 0.25:.2f}) | {SM} | {M("main", col, 0.4)}')
    out.append(f'finR = cone({L * 0.07:.2f}, 0.05, {W * 0.75:.2f}, segs=8) | scale(1, 0.25, 1) | rot(0, 105, 30) | move({W * 0.4:.2f}, {-L * 0.12:.2f}, {zc - H * 0.25:.2f}) | {SM} | {M("main", col, 0.4)}')
    if dorsal:
        out.append(f'dorsal = cone({L * 0.09:.2f}, 0.05, {H * 0.55:.2f}, segs=8) | scale(0.18, 1, 1) | rot(-28, 0, 0) | {SM} | move(0, {-L * 0.02:.2f}, {zc + H * 0.42:.2f}) | {M("main", col, 0.4)}')
    if lure:
        out.append(f'lure = tube([(0, {-L * 0.28:.2f}, {zc + H * 0.42:.2f}), (0, {-L * 0.42:.2f}, {zc + H * 0.95:.2f}), (0, {-L * 0.6:.2f}, {zc + H * 0.8:.2f})], r={H * 0.03:.2f}) | {M("dark", "#2a2a30", 0.6)}')
        out.append(f'lureBulb = sphere({H * 0.09:.2f}) | move(0, {-L * 0.61:.2f}, {zc + H * 0.7:.2f}) | {M("glow", "#a0f0ff", 0.3, glow="#60e8ff", k=5.0)}')
    if armor:
        out.append(f'plates = sphere(1) | scale({W * 0.53:.2f}, {L * 0.2:.2f}, {H * 0.53:.2f}) | cut(box(80, 80, 40, at=(0, 0, {-20 + zc - H * 0.05:.2f}))) | move(0, {-L * 0.27:.2f}, 0) | add(box({W * 0.3:.2f}, {L * 0.05:.2f}, {H * 0.1:.2f}) | rot(0, 0, 0) | move(0, {-L * 0.26:.2f}, {zc + H * 0.5:.2f})) | {SM} | {M("metal", "#5a5246", 0.6, 0.2)}')
    if island:
        out.append(f'islandRock = cyl({W * 0.4:.2f}, {H * 0.22:.2f}, segs=20, at=(0, {-L * 0.02:.2f}, {zc + H * 0.36:.2f})) | scale(1, {L / W * 0.55:.2f}, 1) | {M("rock", "#7a6a50", 0.95)}')
        out.append(f'island = cyl({W * 0.38:.2f}, {H * 0.08:.2f}, segs=20, at=(0, {-L * 0.02:.2f}, {zc + H * 0.5:.2f})) | scale(1, {L / W * 0.55:.2f}, 1) | {M("grass", "#5aa83a", 0.95)}')
    return "\n".join(out)
A["megalodon"] = fish3(22, 5.0, 4.6, "#5a6a7a", "#e4e8ec", mouth="open", toothL=1.1, n_teeth=18)
A["ikan_purba"] = fish3(15, 4.6, 4.0, "#6a5a48", "#c0b090", mouth="gape", armor=True, toothL=1.0, seed=7)
A["paus"] = fish3(36, 8.5, 9.0, "#34506e", "#c8d4dc", mouth="closed", fluke=True, dorsal=False, toothL=0.3, n_teeth=6)
A["ikan_lentera"] = fish3(9, 6.5, 6.0, "#24222e", "#3a3644", mouth="gape", lure=True, dorsal=False, eye=GLOWR, toothL=1.6, n_teeth=12, seed=11)
A["paus_pulau"] = fish3(62, 15.0, 16.0, "#34506e", "#c8d4dc", mouth="closed", fluke=True, dorsal=False, island=True, toothL=0.5, n_teeth=6)
A["purba_pulau"] = fish3(60, 15.0, 15.0, "#5a4e40", "#b0a080", mouth="open", armor=True, dorsal=False, island=True, toothL=2.2, seed=9)


def bigfish_teeth_fixed():
    for name, args in (("ikan_raksasa", dict(col="#9aa0a4", belly="#c8ccd0", gum="#b8142a", tc="#efe2b8", eye=M("dark", "#0a0a0c", 0.05), flat=True, n=12, tl=3.4, wide=1.0, ridge=True)),
                       ("hiu_biru", dict(col="#1f3aa8", belly="#2a4ac8", gum="#a01224", tc="#ffffff", eye=M("glow", "#a8f0ff", 0.2, glow="#60e0ff", k=5.0), flat=False, n=15, tl=3.8, wide=1.12, ridge=False))):
        src = big_mouth_fish(args["col"], args["belly"], args["gum"], args["tc"], args["eye"], flat=args["flat"], n_teeth=args["n"], tooth=args["tl"], wide=args["wide"], ridge=args["ridge"])
        W = 7.4 * args["wide"]
        lines = [l for l in src.split("\n") if not l.startswith("teeth =") and not l.startswith("jawTeeth =")]
        up = rim(W * 0.8, 11 * 0.82, 0, -6, 6.3, 212, 328, args["n"])
        lo = rim(W * 0.74, 10.5 * 0.76, 0, 0, 0.0, 215, 325, args["n"] - 1)
        hinge = "move(0, -8, 0) | rot(34, 0, 0) | move(0, 2.0, 6.5)"
        lines.append("teeth = " + teeth(up, args["tl"] * 0.3, args["tl"], True, 22, 3, M("cloth", args["tc"], 0.3)))
        tl = teeth(lo, args["tl"] * 0.3, args["tl"] * 0.9, False, 22, 4, M("cloth", args["tc"], 0.3))
        lines.append("jawTeeth = " + tl.rsplit(" | ", 1)[0] + f" | {hinge} | " + M("cloth", args["tc"], 0.3))
        A[name] = "\n".join(lines)
bigfish_teeth_fixed()

# ---- ghosts and strange things, rebuilt with detail
A["pocong"] = f"""
body = loft([(0.3, [{", ".join(f"({0.75 * math.cos(2 * math.pi * k / 14):.2f}, {0.65 * math.sin(2 * math.pi * k / 14):.2f})" for k in range(14))}]), (2.6, [{", ".join(f"({0.95 * math.cos(2 * math.pi * k / 14):.2f}, {0.8 * math.sin(2 * math.pi * k / 14):.2f})" for k in range(14))}]), (4.6, [{", ".join(f"({0.85 * math.cos(2 * math.pi * k / 14):.2f}, {0.72 * math.sin(2 * math.pi * k / 14):.2f})" for k in range(14))}])]) | add(sphere(0.95) | scale(1, 0.95, 1.08) | move(0, 0, 5.35)) | add(torus(0.8, 0.12) | move(0, 0, 1.2)) | add(torus(0.92, 0.12) | move(0, 0, 3.0)) | {SM} | {M("cloth", "#e8e2d4", 0.95)}
knots = sphere(0.3) | move(0, 0, 6.5) | add(cone(0.2, 0.02, 0.5, segs=6) | rot(0, 40, 0) | move(0.22, 0, 6.7)) | add(cone(0.2, 0.02, 0.5, segs=6) | rot(0, -40, 0) | move(-0.22, 0, 6.7)) | add(torus(0.82, 0.13) | move(0, 0, 4.65)) | add(torus(0.55, 0.12) | move(0, 0, 0.4)) | add(sphere(0.25) | move(0, 0, 0.15)) | {SM} | {M("accent", "#cfc6b0", 0.95)}
headFace = sphere(1) | scale(0.62, 0.3, 0.72) | {SM} | move(0, -0.72, 5.35) | {M("skin", "#6a7262", 0.6)}
headSockets = sphere(0.15, at=(-0.22, -0.96, 5.5)) | add(sphere(0.15, at=(0.22, -0.96, 5.5))) | add(sphere(1) | scale(0.2, 0.08, 0.1) | move(0, -0.98, 5.02)) | {M("dark", "#120c0a", 0.6)}
headEyes = sphere(0.045, at=(-0.22, -1.08, 5.5)) | add(sphere(0.045, at=(0.22, -1.08, 5.5))) | {M("glow", "#fff6e0", 0.3, glow="#fff0d0", k=2.0)}
"""
hair = "".join(f" | add(box(0.12, 0.12, {3.2 + 1.2 * math.sin(k * 1.7):.2f}) | move({-0.8 + k * 0.1:.2f}, {-0.78 if k % 2 else -0.72}, {4.6 - (3.2 + 1.2 * math.sin(k * 1.7)) / 2 + 1.0:.2f}))" for k in range(1, 17) if not (6 <= k <= 9))
back = "".join(f" | add(box(0.14, 0.14, {4.2 + 0.8 * math.sin(k):.2f}) | move({-0.85 + k * 0.11:.2f}, 0.55, {5.6 - (4.2 + 0.8 * math.sin(k)) / 2:.2f}))" for k in range(1, 16))
hem = "".join(f" | add(cone(0.18, 0.02, 0.7, segs=4) | rot(180, 0, 0) | move({1.5 * math.cos(2 * math.pi * k / 14):.2f}, {1.5 * math.sin(2 * math.pi * k / 14):.2f}, 0.5))" for k in range(1, 14))
A["kunti"] = f"""
body = cone(1.6, 0.55, 4.1, segs=14) | align_z0(0.5) | add(box(1.2, 0.8, 0.7) | bevel(all, 0.25) | move(0, 0, 4.7)){hem} | add(cone(0.18, 0.02, 0.7, segs=4) | rot(180, 0, 0) | move(1.5, 0, 0.5)) | {SM} | {M("cloth", "#e4ded4", 0.95)}
stains = sphere(1) | scale(0.3, 0.08, 0.5) | move(0.4, -1.12, 1.6) | add(sphere(1) | scale(0.2, 0.07, 0.35) | move(-0.4, -0.88, 3.0)) | {M("accent", "#5a3a30", 0.9)}
armL = tube([(-0.8, -0.2, 4.7), (-1.0, -1.2, 4.2), (-0.9, -2.2, 4.3)], r=0.17) | add(cone(0.06, 0.01, 0.6, segs=4) | rot(90, 0, 0) | move(-0.95, -2.6, 4.25)) | add(cone(0.06, 0.01, 0.6, segs=4) | rot(90, 0, 0) | move(-0.8, -2.6, 4.3)) | {SM} | {M("skin", "#c8c0b4", 0.6)}
armR = tube([(0.8, -0.2, 4.7), (1.0, -1.2, 4.2), (0.9, -2.2, 4.3)], r=0.17) | add(cone(0.06, 0.01, 0.6, segs=4) | rot(90, 0, 0) | move(0.95, -2.6, 4.25)) | add(cone(0.06, 0.01, 0.6, segs=4) | rot(90, 0, 0) | move(0.8, -2.6, 4.3)) | {SM} | {M("skin", "#c8c0b4", 0.6)}
head = sphere(0.7) | scale(0.95, 1, 1.12) | {SM} | move(0, 0, 5.6) | {M("skin", "#c8c0b4", 0.6)}
headHair = sphere(0.78) | scale(1.05, 1.05, 0.95) | cut(box(4, 4, 4, at=(0, -2.25, 5.2))) | move(0, 0, 5.75){hair}{back} | {M("dark", "#0a0809", 0.9)}
headEyes = sphere(0.1, at=(-0.2, -0.66, 5.7)) | add(sphere(0.1, at=(0.2, -0.66, 5.7))) | {GLOWR}
headMouth = sphere(1) | scale(0.22, 0.05, 0.08) | move(0, -0.68, 5.25) | {M("gum", "#5a0a0e", 0.4)}
"""
fur = "".join(f" | add(cone(0.32, 0.02, 1.0, segs=4) | rot({-20 + (k % 3) * 20}, {(k * 37) % 50 - 25}, 0) | move({math.cos(k * 2.4) * 2.2:.2f}, {0.6 + math.sin(k * 2.4) * 1.2:.2f}, {6.5 + (k % 5) * 0.6:.2f}))" for k in range(1, 26))
A["genderuwo"] = f"""
legL1 = tube([(-1.3, 0.4, 3.8), (-1.5, -0.3, 2.0), (-1.4, 0.4, 0.4)], r=0.8) | add(sphere(1) | scale(0.9, 1.3, 0.4) | move(-1.4, 0.0, 0.3)) | {SM} | {M("main", "#2e2420", 0.95)}
legR1 = tube([(1.3, 0.4, 3.8), (1.5, -0.3, 2.0), (1.4, 0.4, 0.4)], r=0.8) | add(sphere(1) | scale(0.9, 1.3, 0.4) | move(1.4, 0.0, 0.3)) | {SM} | {M("main", "#2e2420", 0.95)}
body = sphere(1) | scale(2.6, 1.9, 2.4) | move(0, 0.4, 5.4) | add(sphere(1) | scale(3.0, 2.0, 1.8) | move(0, 0.6, 7.6)) | {fur[3:]} | {SM} | {M("main", "#2e2420", 0.95)}
armL = tube([(-3.0, 0.4, 8.0), (-3.6, -0.3, 5.2), (-3.4, -0.8, 2.6)], r=0.75) | add(sphere(0.95, at=(-3.4, -0.9, 2.2))) | add(cone(0.16, 0.01, 0.8, segs=5) | rot(160, 0, 0) | move(-3.6, -1.5, 1.6)) | add(cone(0.16, 0.01, 0.8, segs=5) | rot(160, 0, 0) | move(-3.2, -1.5, 1.6)) | {SM} | {M("main", "#2e2420", 0.95)}
armR = tube([(3.0, 0.4, 8.0), (3.6, -0.3, 5.2), (3.4, -0.8, 2.6)], r=0.75) | add(sphere(0.95, at=(3.4, -0.9, 2.2))) | add(cone(0.16, 0.01, 0.8, segs=5) | rot(160, 0, 0) | move(3.6, -1.5, 1.6)) | add(cone(0.16, 0.01, 0.8, segs=5) | rot(160, 0, 0) | move(3.2, -1.5, 1.6)) | {SM} | {M("main", "#2e2420", 0.95)}
head = sphere(1) | scale(1.4, 1.3, 1.25) | {SM} | move(0, -1.2, 8.6) | add(sphere(1) | scale(1.1, 0.8, 0.7) | {SM} | move(0, -2.1, 8.1)) | {M("main", "#2e2420", 0.95)}
headBrow = sphere(1) | scale(1.3, 0.5, 0.35) | {SM} | move(0, -2.2, 9.1) | {M("accent", "#1e1612", 0.95)}
headEyes = sphere(0.24, at=(-0.55, -2.45, 8.8)) | add(sphere(0.24, at=(0.55, -2.45, 8.8))) | {GLOWR}
headTeeth = cone(0.14, 0.01, 0.55, segs=5) | move(-0.45, -2.75, 7.55) | add(cone(0.14, 0.01, 0.55, segs=5) | move(0.45, -2.75, 7.55)) | add(cone(0.1, 0.01, 0.35, segs=5) | rot(180, 0, 0) | move(-0.2, -2.8, 8.05)) | add(cone(0.1, 0.01, 0.35, segs=5) | rot(180, 0, 0) | move(0.2, -2.8, 8.05)) | {M("cloth", "#d8ccb0", 0.5)}
headMouth = sphere(1) | scale(0.75, 0.2, 0.28) | move(0, -2.75, 7.8) | {M("gum", "#4a0a0e", 0.5)}
"""
fing = lambda sx: f" | add(sphere(0.33, at=({sx * 1.7:.2f}, -0.15, 2.45)))" + "".join(f" | add(tube([({sx * (1.7 + 0.08 * k):.2f}, -0.25, 2.3), ({sx * (1.72 + 0.13 * k):.2f}, -0.65, 1.5), ({sx * (1.62 + 0.16 * k):.2f}, -0.95, 0.55)], r=0.08))" for k in range(-1, 3))
A["jangkung"] = f"""
legL1 = tube([(-0.6, 0.2, 9.2), (-0.8, -0.6, 4.8), (-0.6, 0.3, 0.3)], r=0.3) | add(sphere(0.4, at=(-0.8, -0.6, 4.8))) | add(sphere(1) | scale(0.4, 0.8, 0.2) | move(-0.6, -0.1, 0.2)) | {SM} | {M("main", "#cfc8bc", 0.6)}
legR1 = tube([(0.6, 0.2, 9.2), (0.8, -0.6, 4.8), (0.6, 0.3, 0.3)], r=0.3) | add(sphere(0.4, at=(0.8, -0.6, 4.8))) | add(sphere(1) | scale(0.4, 0.8, 0.2) | move(0.6, -0.1, 0.2)) | {SM} | {M("main", "#cfc8bc", 0.6)}
body = tube([(0, 0.2, 9.2), (0, 0.3, 11.5), (0, -0.3, 14.0)], r=0.75) | add(sphere(1) | scale(1.5, 0.7, 0.6) | move(0, -0.2, 13.8)) | add(torus(0.7, 0.12) | move(0, 0.25, 11.2)) | add(torus(0.72, 0.12) | move(0, 0.22, 11.9)) | add(torus(0.7, 0.12) | move(0, 0.1, 12.6)) | {SM} | {M("main", "#cfc8bc", 0.6)}
armL = tube([(-1.5, -0.2, 13.8), (-1.9, 0.2, 9.0), (-1.7, -0.1, 2.6)], r=0.22) | add(sphere(0.3, at=(-1.9, 0.2, 9.0))){fing(-1)} | {SM} | {M("main", "#cfc8bc", 0.6)}
armR = tube([(1.5, -0.2, 13.8), (1.9, 0.2, 9.0), (1.7, -0.1, 2.6)], r=0.22) | add(sphere(0.3, at=(1.9, 0.2, 9.0))){fing(1)} | {SM} | {M("main", "#cfc8bc", 0.6)}
head = sphere(1) | scale(0.85, 0.95, 1.45) | {SM} | move(0, -0.8, 15.5) | {M("main", "#ddd6cc", 0.5)}
headSlit = sphere(1) | scale(0.14, 0.3, 1.05) | move(0, -1.66, 15.3) | {M("gum", "#3a060a", 0.4)}
headTeeth = {teeth([(0, -1.72, 15.3 + 0.8 - k * 0.32, 90) for k in range(6)], 0.06, 0.25, True, 0, 5, M("cloth", "#efe6cc", 0.3))}
"""
A["raksasa"] = A["raksasa"] + "\n" + f"""boulders = sphere(1) | scale(4.5, 4.0, 3.2) | rot(10, 15, 20) | move(-9, 1, 22) | add(sphere(1) | scale(4.2, 3.8, 3.0) | rot(-10, 20, -15) | move(9, 2, 22.5)) | add(sphere(1) | scale(3.6, 2.6, 3.2) | rot(20, 0, 30) | move(0, -5.4, 15)) | add(sphere(1) | scale(2.6, 2.4, 2.2) | move(-5, -5.2, 11)) | {M("main", "#7a7a72", 0.9)}
cracks = box(0.5, 0.3, 6.0) | rot(0, 15, 0) | move(-3, -5.0, 17) | add(box(0.5, 0.3, 4.0) | rot(0, -25, 0) | move(3.5, -5.0, 13)) | add(box(0.4, 0.3, 3.0) | rot(0, 40, 0) | move(1, -5.0, 20)) | {M("glow", "#ff8a2a", 0.4, glow="#ff6a10", k=2.5)}"""

names = sys.argv[1:] or list(A)
os.makedirs(os.path.join(ROOT, "assets/sculta/monsters"), exist_ok=True); os.makedirs(os.path.join(ROOT, "out/monsters"), exist_ok=True)
bad = []
for n in names:
    src = os.path.join(ROOT, f"assets/sculta/monsters/{n}.sculta")
    open(src, "w").write(A[n].strip() + "\n")
    r = subprocess.run(["node", SCULTA, "eval", "--strict", "--scene", "--out", os.path.join(ROOT, f"public/models/{n}.glb"),
                        "--render", os.path.join(ROOT, f"out/monsters/{n}.png"), "--view", "iso", src], capture_output=True, text=True)
    lines = (r.stdout + r.stderr).strip().splitlines()
    ok = r.returncode == 0 and lines and lines[0].startswith("OK")
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "\n   " + "\n   ".join(lines[:5]))
    if not ok: bad.append(n)
print("failed:", bad)
