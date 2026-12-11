# Builds every character accessory with sculta: writes assets/sculta/acc/<name>.sculta and exports public/models/<name>.glb.
# Frames (sculta is Z-up; the GLB turns Z into the engine's Y, and the avatar's FRONT is sculta -Y):
#   head:  origin at the chin, head = cylinder r 0.6, 1.2 tall; eyes at z 0.67, mouth at z 0.18, forehead z 1.0
#   chest: origin at the waist, chest top z 1.25, shoulders at x +-1, front face y -0.5, back face y +0.5
#   body:  origin at the feet, hips z 2..2.75 (1.96 wide, 0.98 deep)
#   hand:  origin at the end of the forearm (the fist); the hanging arm points -Z, "forward" is -Y
# Material names are the tint keys: main, accent, metal, glass, glow, dark.
#   python assets/sculta/make_accessories.py [name ...]
import subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCULTA = os.path.join(ROOT, "tools/sculta/node_modules/sculta-3d/bin/sculta.mjs")

def c(h):
    h = h.lstrip("#"); return "(%.3f, %.3f, %.3f)" % tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def M(name, col, metal=0.0, rough=0.7, glow=None, k=2.0):
    s = f'mat("{name}", color={c(col)}, metallic={metal}, roughness={rough}'
    if glow: s += f", emissive={c(glow)}, emissive_strength={k}"
    return s + ")"

A = {}
A["hardhat"] = f"""
_d = sphere(0.72) | scale(1, 1.06, 0.78) | cut(box(3, 3, 2, at=(0, 0, -1)))
hat = _d | add(box(0.2, 1.42, 0.12, at=(0, 0, 0.52))) | move(0, 0, 0.9) | {M("main", "#f2c21b", rough=0.45)}
brim = cyl(0.8, 0.05, segs=40, at=(0, 0, 0.92)) | add(box(1.0, 0.45, 0.05, at=(0, -0.72, 0.92))) | {M("main", "#f2c21b", rough=0.45)}
"""
A["goggles"] = f"""
strap = torus(0.63, 0.045) | scale(1, 1, 1.4) | move(0, 0, 1.0) | {M("accent", "#4a3a2a", rough=0.8)}
rims = pipe(0.21, 0.15, 0.16) | rot(90, 0, 0) | move(0.24, -0.66, 1.02) | add(pipe(0.21, 0.15, 0.16) | rot(90, 0, 0) | move(-0.24, -0.66, 1.02)) | add(box(0.12, 0.08, 0.06, at=(0, -0.66, 1.02))) | {M("metal", "#b08840", metal=0.85, rough=0.3)}
glass = cyl(0.16, 0.05, axis=y, at=(0.24, -0.7, 1.02)) | add(cyl(0.16, 0.05, axis=y, at=(-0.24, -0.7, 1.02))) | {M("glass", "#7ec8d8", metal=0.2, rough=0.08, glow="#2a5a66", k=0.6)}
"""
A["gasmask"] = f"""
mask = box(0.84, 0.34, 0.5) | bevel(all, 0.12, segs=2) | move(0, -0.62, 0.3) | {M("main", "#5d6448", rough=0.8)}
filt = cyl(0.17, 0.26, axis=y, at=(0.28, -0.88, 0.22)) | add(cyl(0.17, 0.26, axis=y, at=(-0.28, -0.88, 0.22))) | {M("metal", "#a8823a", metal=0.8, rough=0.35)}
grill = cyl(0.12, 0.05, axis=y, at=(0.28, -1.02, 0.22)) | add(cyl(0.12, 0.05, axis=y, at=(-0.28, -1.02, 0.22))) | {M("dark", "#222222", rough=0.6)}
band = torus(0.62, 0.035) | move(0, 0, 0.32) | {M("accent", "#3b3328", rough=0.8)}
"""
A["headphones"] = f"""
band = tube([(0.68 * cos(pi * i / 16), 0, 0.72 + 0.72 * sin(pi * i / 16)) for i in range(17)], r=0.07) | {M("main", "#1d1d22", rough=0.4)}
cups = cyl(0.3, 0.22, axis=x, at=(0.7, 0, 0.62)) | add(cyl(0.3, 0.22, axis=x, at=(-0.7, 0, 0.62))) | {M("main", "#1d1d22", rough=0.4)}
ring = torus(0.24, 0.035) | rot(0, 90, 0) | move(0.82, 0, 0.62) | add(torus(0.24, 0.035) | rot(0, 90, 0) | move(-0.82, 0, 0.62)) | {M("glow", "#ff2a3a", glow="#ff2a3a", k=2.5)}
"""
A["visor"] = f"""
lens = box(1.24, 0.16, 0.3) | bevel(all, 0.06, segs=2) | move(0, -0.6, 0.7) | {M("glow", "#ff3df0", rough=0.15, glow="#b02ae0", k=1.6)}
arms = box(0.06, 1.1, 0.1, at=(0.63, -0.05, 0.72)) | add(box(0.06, 1.1, 0.1, at=(-0.63, -0.05, 0.72))) | {M("main", "#ffffff", rough=0.3)}
"""
A["cyberhelm"] = f"""
shell = sphere(0.8) | scale(1, 1, 0.95) | move(0, 0, 0.62) | cut(box(3, 3, 1, at=(0, 0, -0.42))) | {M("main", "#18181c", rough=0.35)}
stripe = box(0.22, 1.7, 0.1) | move(0, 0.05, 1.38) | {M("accent", "#d4202a", rough=0.4)}
visor = box(1.3, 0.3, 0.36) | bevel(all, 0.1, segs=2) | move(0, -0.66, 0.66) | {M("glow", "#ff2a2a", rough=0.15, glow="#ff1a1a", k=2.2)}
ears = cyl(0.3, 0.2, axis=x, at=(0.82, 0, 0.6)) | add(cyl(0.3, 0.2, axis=x, at=(-0.82, 0, 0.6))) | {M("accent", "#d4202a", rough=0.4)}
"""
A["widehat"] = f"""
brim = cyl(1.12, 0.06, segs=48, at=(0, 0, 1.0)) | {M("main", "#1c1a20", rough=0.8)}
crown = cone(0.62, 0.48, 0.55) | align_z0(1.0) | {M("main", "#1c1a20", rough=0.8)}
band = cyl(0.63, 0.12, segs=40, at=(0, 0, 1.1)) | {M("accent", "#c9a23a", metal=0.6, rough=0.4)}
"""
A["wizardhat"] = f"""
brim = cyl(1.05, 0.06, segs=48, at=(0, 0, 1.0)) | {M("main", "#4a2a7a", rough=0.8)}
cone1 = cone(0.64, 0.3, 0.8) | align_z0(1.0) | {M("main", "#4a2a7a", rough=0.8)}
tip = cone(0.31, 0.04, 0.7) | rot(-28, 0, 0) | move(0, 0.16, 2.05) | {M("main", "#4a2a7a", rough=0.8)}
band = cyl(0.65, 0.12, segs=40, at=(0, 0, 1.1)) | {M("accent", "#e8c24a", metal=0.6, rough=0.4)}
"""
A["tricorn"] = f"""
_b = cyl(1.0, 0.36, segs=3) | rot(0, 0, 30) | bevel(vertical, 0.3, segs=3) | shell(0.05, open_top=true)
brim = _b | align_z0(0.92) | {M("main", "#2a2230", rough=0.75)}
crown = cyl(0.6, 0.42, segs=32) | align_z0(0.95) | {M("main", "#2a2230", rough=0.75)}
trim = torus(0.6, 0.035) | move(0, 0, 1.0) | {M("accent", "#d8b040", metal=0.7, rough=0.35)}
feather = sphere(0.14) | scale(0.5, 1, 3.2) | rot(-30, 0, 0) | move(0.5, 0.3, 1.5) | {M("glow", "#e83a4a", rough=0.6)}
"""
A["knighthelm"] = f"""
_h = cyl(0.74, 1.15, segs=40) | align_z0(-0.06) | add(sphere(0.74) | scale(1, 1, 0.55) | move(0, 0, 1.09))
helm = _h | cut(box(1.0, 0.5, 0.1, at=(0, -0.72, 0.7))) | cut(box(0.1, 0.5, 0.5, at=(0, -0.72, 0.45))) | {M("main", "#d8a630", metal=0.85, rough=0.28)}
ridge = box(0.1, 1.6, 0.26) | move(0, 0, 1.38) | {M("main", "#d8a630", metal=0.85, rough=0.28)}
plume = sphere(0.2) | scale(1, 2.6, 1.3) | move(0, 0.35, 1.68) | {M("accent", "#c82030", rough=0.7)}
"""
A["spacehelm"] = f"""
_s = sphere(0.98) | move(0, 0, 0.62) | shell(0.06, open_top=false) | cut(cyl(0.6, 2, axis=y, at=(0, -1.0, 0.64)))
helm = _s | cut(box(3, 3, 1, at=(0, 0, -0.62))) | {M("main", "#f2f2f2", rough=0.35)}
ring = torus(0.62, 0.07) | rot(90, 0, 0) | move(0, -0.82, 0.64) | add(torus(0.92, 0.08) | move(0, 0, -0.08)) | {M("accent", "#d03030", rough=0.4)}
"""
A["armyhelm"] = f"""
_d = sphere(0.76) | scale(1, 1.05, 0.72) | cut(box(3, 3, 2, at=(0, 0, -1)))
helm = _d | move(0, 0, 0.84) | add(cone(0.84, 0.76, 0.14) | align_z0(0.78)) | {M("main", "#4d5a34", rough=0.85)}
strap = torus(0.66, 0.05) | scale(1, 1, 1.0) | move(0, 0, 1.06) | {M("dark", "#2a2a22", rough=0.8)}
lens = cyl(0.17, 0.12, axis=y, at=(0.24, -0.72, 1.12)) | add(cyl(0.17, 0.12, axis=y, at=(-0.24, -0.72, 1.12))) | {M("glass", "#2a2f38", metal=0.3, rough=0.1)}
"""
A["santahat"] = f"""
hat = cone(0.64, 0.1, 1.1) | rot(-35, 0, 0) | move(0, 0.3, 1.4) | {M("main", "#d42a2a", rough=0.8)}
fur = torus(0.64, 0.13) | move(0, 0, 0.98) | {M("accent", "#f6f2ea", rough=0.95)}
pom = sphere(0.17) | move(0, 0.75, 1.75) | {M("accent", "#f6f2ea", rough=0.95)}
"""
A["chefhat"] = f"""
band = cyl(0.63, 0.42, segs=40) | align_z0(0.92) | {M("main", "#f7f7f2", rough=0.9)}
puff = sphere(0.66) | scale(1.08, 1.08, 0.62) | move(0, 0, 1.45) | add(sphere(0.32, at=(0.42, 0, 1.55))) | add(sphere(0.32, at=(-0.42, 0, 1.55))) | add(sphere(0.32, at=(0, 0.42, 1.58))) | add(sphere(0.32, at=(0, -0.42, 1.55))) | {M("main", "#f7f7f2", rough=0.9)}
"""
A["cap"] = f"""
dome = sphere(0.67) | scale(1, 1, 0.72) | cut(box(3, 3, 2, at=(0, 0, -1))) | move(0, 0, 0.88) | {M("main", "#2a6ad8", rough=0.7)}
bill = box(1.0, 0.6, 0.06) | bevel(vertical, 0.2, segs=3) | move(0, -0.78, 0.9) | {M("accent", "#1a1a22", rough=0.7)}
button = sphere(0.07) | move(0, 0, 1.37) | {M("accent", "#1a1a22", rough=0.7)}
"""
A["flowercrown"] = f"""
vine = torus(0.63, 0.05) | move(0, 0, 1.02) | {M("accent", "#4c9a3c", rough=0.8)}
petals = sphere(0.11) | move(0.66, 0, 1.05) | add(sphere(0.11), at=[(0.66 * cos(2 * pi * i / 9), 0.66 * sin(2 * pi * i / 9), 1.05) for i in range(1, 9)]) | {M("main", "#ff7ab0", rough=0.7)}
hearts = sphere(0.06) | move(0.66 * cos(0.35), 0.66 * sin(0.35), 1.08) | add(sphere(0.06), at=[(0.66 * cos(2 * pi * i / 9 + 0.35), 0.66 * sin(2 * pi * i / 9 + 0.35), 1.08) for i in range(1, 9)]) | {M("glow", "#ffe060", rough=0.6)}
"""
A["boxhead"] = f"""
_b = box(1.5, 1.4, 1.4) | bevel(all, 0.03) | move(0, 0, 0.6)
head = _b | cut(box(0.3, 0.3, 0.22, at=(0.32, -0.7, 0.78))) | cut(box(0.3, 0.3, 0.22, at=(-0.32, -0.7, 0.78))) | cut(box(0.7, 0.3, 0.1, at=(0, -0.7, 0.3))) | {M("main", "#c49a64", rough=0.95)}
tape = box(1.52, 0.3, 0.06, at=(0, 0, 1.31)) | {M("accent", "#9a7448", rough=0.7)}
eyes = box(0.28, 0.1, 0.2, at=(0.32, -0.6, 0.78)) | add(box(0.28, 0.1, 0.2, at=(-0.32, -0.6, 0.78))) | add(box(0.66, 0.1, 0.08, at=(0, -0.6, 0.3))) | {M("dark", "#141414", rough=0.9)}
ant = cyl(0.04, 0.5, at=(0.3, 0, 1.55)) | {M("metal", "#8a8a8a", metal=0.8, rough=0.4)}
bulb = sphere(0.1) | move(0.3, 0, 1.82) | {M("glow", "#ff4a3a", glow="#ff2a1a", k=2.0)}
"""
A["chain"] = f"""
links = tube([(0.58 * sin(pi * (i / 16 - 0.5)) * 1.0, -0.53, 1.24 - 0.5 * cos(pi * (i / 16 - 0.5))) for i in range(17)], r=0.045) | {M("main", "#e8b830", metal=0.9, rough=0.25)}
medal = cyl(0.15, 0.05, axis=y, at=(0, -0.56, 0.6)) | {M("main", "#e8b830", metal=0.9, rough=0.25)}
gem = sphere(0.07) | move(0, -0.6, 0.6) | {M("glow", "#40c0ff", rough=0.1, glow="#2080ff", k=1.0)}
"""
A["belt"] = f"""
_r = box(2.06, 1.06, 0.22) | cut(box(1.9, 0.9, 0.5))
belt = _r | move(0, 0, 2.1) | {M("main", "#3a2c1e", rough=0.7)}
pouch = box(0.36, 0.2, 0.32) | bevel(all, 0.04) | move(0.55, -0.6, 2.05) | add(box(0.36, 0.2, 0.32) | bevel(all, 0.04) | move(-0.55, -0.6, 2.05)) | add(box(0.2, 0.36, 0.32) | bevel(all, 0.04) | move(1.1, 0.1, 2.05)) | {M("accent", "#6b5a3a", rough=0.8)}
buckle = box(0.28, 0.06, 0.22, at=(0, -0.55, 2.1)) | {M("metal", "#c0a050", metal=0.85, rough=0.3)}
"""
A["epaulettes"] = f"""
pads = box(0.9, 1.0, 0.12) | bevel(all, 0.05) | move(0.55, 0, 1.3) | add(box(0.9, 1.0, 0.12) | bevel(all, 0.05) | move(-0.55, 0, 1.3)) | {M("main", "#e0b840", metal=0.8, rough=0.3)}
fringe = cyl(0.04, 0.3, at=(1.0, -0.4, 1.12)) | add(cyl(0.04, 0.3), at=[(1.0, -0.4 + 0.2 * i, 1.12) for i in range(1, 5)]) | add(cyl(0.04, 0.3), at=[(-1.0, -0.4 + 0.2 * i, 1.12) for i in range(5)]) | {M("main", "#e0b840", metal=0.8, rough=0.3)}
"""
A["sword"] = f"""
grip = cyl(0.09, 0.5, axis=x) | {M("accent", "#5a3a22", rough=0.8)}
guard = box(0.16, 0.16, 0.7, at=(0, -0.15, 0)) | {M("metal", "#c8a040", metal=0.85, rough=0.3)}
blade = box(0.08, 2.1, 0.32) | move(0, -1.25, 0) | add(box(0.08, 0.3, 0.16, at=(0, -2.35, 0))) | {M("main", "#7ae8ff", metal=0.5, rough=0.2, glow="#2aa0c0", k=0.6)}
"""
A["flamesword"] = f"""
grip = cyl(0.09, 0.5, axis=x) | {M("accent", "#3a2a22", rough=0.8)}
guard = box(0.16, 0.16, 0.7, at=(0, -0.15, 0)) | {M("metal", "#3a3a3a", metal=0.85, rough=0.3)}
blade = box(0.09, 2.0, 0.34) | move(0, -1.2, 0) | add(box(0.09, 0.3, 0.16, at=(0, -2.3, 0))) | {M("dark", "#2a2220", rough=0.5)}
lava = box(0.1, 1.8, 0.1) | move(0, -1.2, 0) | {M("glow", "#ff7a1a", glow="#ff5a0a", k=3.0)}
"""
A["hammer"] = f"""
handle = cyl(0.07, 1.4, axis=y, at=(0, -0.4, 0)) | {M("accent", "#7a5232", rough=0.85)}
head = box(0.34, 0.36, 0.7) | bevel(all, 0.04) | move(0, -1.1, 0) | {M("metal", "#5a5a60", metal=0.85, rough=0.35)}
"""
A["orb"] = f"""
orb = sphere(0.28) | move(0, -0.3, -0.25) | {M("glow", "#b04aff", rough=0.1, glow="#9a2aff", k=3.0)}
halo = torus(0.38, 0.025) | rot(70, 0, 0) | move(0, -0.3, -0.25) | {M("glow", "#e0b0ff", glow="#c080ff", k=2.0)}
"""
A["iceorb"] = f"""
orb = sphere(0.26) | move(0, -0.28, -0.25) | {M("glow", "#7ae8ff", rough=0.1, glow="#2ab8ff", k=3.0)}
shards = cone(0.08, 0.0, 0.4) | rot(0, 30, 0) | move(0.22, -0.3, -0.05) | add(cone(0.07, 0.0, 0.34) | rot(0, -35, 0) | move(-0.2, -0.32, -0.08)) | add(cone(0.06, 0.0, 0.3) | rot(-30, 0, 0) | move(0, -0.5, -0.05)) | {M("glow", "#bff6ff", rough=0.1, glow="#6ad8ff", k=2.0)}
"""
A["katana"] = f"""
sheath = box(0.12, 0.2, 2.4) | bevel(vertical, 0.05) | {M("main", "#1a1a1e", rough=0.4)}
tsuba = cyl(0.17, 0.06, at=(0, 0, 1.24)) | {M("metal", "#b89040", metal=0.8, rough=0.3)}
grip = box(0.1, 0.14, 0.6, at=(0, 0, 1.58)) | {M("accent", "#c82030", rough=0.8)}
"""
A["glasses"] = f"""
_f = box(0.4, 0.06, 0.3) | bevel(vertical, 0.06) | cut(box(0.3, 0.3, 0.2))
frames = _f | move(0.25, -0.63, 0.68) | add(_f | move(-0.25, -0.63, 0.68)) | add(box(0.12, 0.05, 0.05, at=(0, -0.63, 0.72))) | add(box(0.05, 0.6, 0.05, at=(0.45, -0.33, 0.72))) | add(box(0.05, 0.6, 0.05, at=(-0.45, -0.33, 0.72))) | {M("main", "#1a1a1a", rough=0.4)}
"""
A["backpack"] = f"""
bag = box(1.5, 0.6, 1.2) | bevel(all, 0.15, segs=2) | move(0, 0.82, 0.62) | {M("main", "#3a6a4a", rough=0.85)}
flap = box(1.3, 0.1, 0.5) | bevel(all, 0.05) | move(0, 1.12, 0.5) | {M("accent", "#2a4a34", rough=0.85)}
"""
A["hood"] = f"""
_s = sphere(0.82) | scale(1, 1.05, 1.0) | move(0, 0.06, 0.66) | shell(0.06, open_top=false)
hood = _s | cut(cyl(0.6, 2, axis=y, at=(0, -1.0, 0.6))) | cut(box(3, 3, 1, at=(0, 0, -0.45))) | {M("main", "#18181e", rough=0.9)}
"""
A["ninjamask"] = f"""
mask = cyl(0.64, 0.5, segs=40) | align_z0(-0.02) | {M("main", "#18181e", rough=0.9)}
"""
A["scarf"] = f"""
wrap = torus(0.66, 0.16) | scale(1, 0.85, 1) | move(0, 0, 1.3) | {M("main", "#d83a3a", rough=0.95)}
tail = box(0.34, 0.14, 0.9) | bevel(all, 0.05) | rot(0, 0, 0) | move(0.35, -0.55, 0.85) | {M("main", "#d83a3a", rough=0.95)}
"""
A["pirathook"] = f"""
hook = tube([(0, -0.1 - 0.25 * sin(pi * i / 10), -0.25 - 0.25 * cos(pi * i / 10)) for i in range(11)], r=0.05) | {M("metal", "#b8b8c0", metal=0.9, rough=0.25)}
"""

A["caping"] = f"""
hat = cone(1.25, 0.08, 0.55) | align_z0(1.02) | {M("main", "#d8b878", rough=0.95)}
rim = torus(1.22, 0.04) | move(0, 0, 1.04) | {M("accent", "#9a7a48", rough=0.9)}
"""
A["policecap"] = f"""
crown = cyl(0.72, 0.3, segs=40) | align_z0(1.06) | scale(1, 1.06, 1) | {M("main", "#5a4630", rough=0.6)}
band = cyl(0.64, 0.16, segs=40) | align_z0(0.92) | {M("dark", "#1a1a1a", rough=0.5)}
peak = box(0.9, 0.42, 0.05) | bevel(vertical, 0.18, segs=3) | rot(-12, 0, 0) | move(0, -0.68, 0.95) | {M("dark", "#1a1a1a", rough=0.25)}
badge = cyl(0.11, 0.04, axis=y, at=(0, -0.74, 1.18)) | {M("metal", "#e0b840", metal=0.9, rough=0.25)}
"""
A["peci"] = f"""
peci = box(1.24, 1.12, 0.42) | bevel(vertical, 0.45, segs=6) | align_z0(0.88) | {M("main", "#18181c", rough=0.7)}
"""
A["hijab"] = f"""
_s = sphere(0.74) | scale(1.02, 1.04, 1.06) | move(0, 0.04, 0.62) | shell(0.05, open_top=false)
wrap = _s | cut(cyl(0.48, 2, axis=y, at=(0, -1.0, 0.5))) | cut(box(3, 3, 1, at=(0, 0, -0.5))) | {M("main", "#3a7a8a", rough=0.85)}
drape = cone(1.04, 0.7, 0.55) | scale(1.08, 0.75, 1) | align_z0(-0.32) | {M("main", "#3a7a8a", rough=0.85)}
"""
A["nursecap"] = f"""
cap = box(0.8, 0.5, 0.28) | bevel(vertical, 0.08) | rot(-20, 0, 0) | move(0, -0.2, 1.22) | {M("main", "#f6f6f2", rough=0.8)}
cross = box(0.22, 0.04, 0.07, at=(0, -0.48, 1.24)) | add(box(0.07, 0.04, 0.22, at=(0, -0.48, 1.24))) | {M("accent", "#d83030", rough=0.6)}
"""
A["motorhelm"] = f"""
_h = sphere(0.86) | scale(1, 1.05, 0.95) | move(0, 0.02, 0.66) | cut(box(3, 3, 1, at=(0, 0, -0.32)))
helm = _h | cut(box(1.1, 1, 0.62, at=(0, -0.8, 0.62))) | {M("main", "#2a7a3a", rough=0.35)}
visor = box(1.12, 0.06, 0.6) | bevel(vertical, 0.2) | move(0, -0.78, 0.66) | {M("glass", "#2a3038", metal=0.3, rough=0.05)}
stripe = box(0.14, 1.75, 0.06) | move(0, 0.05, 1.46) | {M("accent", "#f2f2f2", rough=0.4)}
"""
A["firehelm"] = f"""
_d = sphere(0.76) | scale(1, 1.08, 0.8) | cut(box(3, 3, 2, at=(0, 0, -1)))
helm = _d | move(0, 0, 0.88) | add(cone(0.98, 0.78, 0.12) | align_z0(0.82)) | add(box(0.16, 1.5, 0.16, at=(0, 0.02, 1.42))) | {M("main", "#d82a1a", rough=0.35)}
shield = box(0.38, 0.08, 0.42) | bevel(vertical, 0.08) | move(0, -0.8, 1.2) | {M("metal", "#e0b840", metal=0.85, rough=0.3)}
"""
A["stethoscope"] = f"""
tubes = tube([(0.42 * sin(pi * (i / 16 - 0.5)), -0.53, 1.24 - 0.45 * cos(pi * (i / 16 - 0.5))) for i in range(17)], r=0.04) | {M("main", "#2a2a2e", rough=0.4)}
bell = cyl(0.1, 0.06, axis=y, at=(0.15, -0.56, 0.62)) | {M("metal", "#c8ccd4", metal=0.9, rough=0.2)}
"""
A["mailbag"] = f"""
strap = tube([(-0.95, -0.56, 1.25), (0.0, -0.56, 0.6), (0.85, -0.56, 0.05)], r=0.06) | {M("accent", "#5a3a22", rough=0.8)}
bag = box(0.8, 0.4, 0.65) | bevel(all, 0.08) | move(1.05, -0.2, -0.05) | {M("main", "#c87a2a", rough=0.85)}
flap = box(0.82, 0.08, 0.32) | bevel(all, 0.04) | move(1.05, -0.42, 0.14) | {M("accent", "#5a3a22", rough=0.8)}
"""
A["cangkul"] = f"""
handle = cyl(0.06, 1.8, axis=y, at=(0, -0.4, 0)) | {M("accent", "#8a6238", rough=0.9)}
blade = box(0.6, 0.06, 0.55) | bevel(vertical, 0.05) | move(0, -1.28, -0.24) | {M("metal", "#6a6a70", metal=0.8, rough=0.4)}
"""
A["bakul"] = f"""
_b = cone(0.4, 0.55, 0.42) | align_z0(0) | shell(0.04, open_top=true)
basket = _b | move(0, -0.35, -0.5) | {M("main", "#c8a060", rough=0.95)}
veg = sphere(0.18, at=(0.12, -0.35, -0.05)) | add(sphere(0.16, at=(-0.14, -0.3, -0.08))) | {M("accent", "#4ca03c", rough=0.8)}
tomato = sphere(0.12, at=(0, -0.55, -0.06)) | {M("glow", "#e0402a", rough=0.6)}
"""
A["broom"] = f"""
stick = cyl(0.05, 2.2, axis=y, at=(0, -0.3, 0)) | {M("accent", "#8a6238", rough=0.9)}
bristle = cone(0.06, 0.4, 0.9) | rot(90, 0, 0) | move(0, -1.4, 0) | scale(1, 1, 0.4) | {M("main", "#c8a860", rough=0.95)}
"""
A["wrench"] = f"""
bar = box(0.12, 0.9, 0.05, at=(0, -0.4, 0)) | {M("metal", "#b8bcc4", metal=0.9, rough=0.3)}
jaw = pipe(0.16, 0.08, 0.05) | rot(90, 0, 0) | move(0, -0.92, 0) | cut(box(0.12, 0.3, 0.3, at=(0, -1.06, 0))) | {M("metal", "#b8bcc4", metal=0.9, rough=0.3)}
"""
A["book"] = f"""
book = box(0.6, 0.12, 0.8) | bevel(all, 0.02) | move(0, -0.25, -0.2) | {M("main", "#2a5aa8", rough=0.7)}
pages = box(0.56, 0.1, 0.76) | move(0.03, -0.25, -0.2) | {M("accent", "#f4f0e4", rough=0.9)}
"""
A["rod"] = f"""
rod = cyl(0.03, 2.8, axis=y, at=(0, -1.3, 0)) | rot(-35, 0, 0) | {M("main", "#3a3a3e", rough=0.4)}
reel = cyl(0.12, 0.1, axis=x, at=(0.08, -0.05, 0.1)) | {M("metal", "#c8ccd4", metal=0.9, rough=0.3)}
"""
A["parcel"] = f"""
box1 = box(0.9, 0.7, 0.6) | bevel(all, 0.03) | move(0, -0.45, -0.15) | {M("main", "#c49a64", rough=0.95)}
tape = box(0.92, 0.72, 0.1, at=(0, -0.45, -0.15)) | {M("accent", "#e8d8a0", rough=0.6)}
"""
A["cane"] = f"""
cane = cyl(0.05, 1.9, at=(0, -0.2, -0.85)) | {M("main", "#6a4428", rough=0.7)}
top = tube([(0, -0.2 + 0.18 * sin(pi * i / 8), 0.1 + 0.15 * cos(pi * i / 8) - 0.15) for i in range(9)], r=0.055) | {M("main", "#6a4428", rough=0.7)}
"""
A["topiSD"] = f"""
dome = sphere(0.67) | scale(1, 1, 0.68) | cut(box(3, 3, 2, at=(0, 0, -1))) | move(0, 0, 0.88) | {M("main", "#d42a2a", rough=0.7)}
bill = box(1.0, 0.56, 0.06) | bevel(vertical, 0.2, segs=3) | move(0, -0.76, 0.9) | {M("accent", "#f2f2f2", rough=0.6)}
badge = cyl(0.12, 0.04, axis=y, at=(0, -0.62, 1.12)) | {M("glow", "#f0d040", rough=0.5)}
"""

names = sys.argv[1:] or list(A)
os.makedirs(os.path.join(ROOT, "assets/sculta/acc"), exist_ok=True)
bad = []
for n in names:
    src = os.path.join(ROOT, f"assets/sculta/acc/{n}.sculta")
    open(src, "w").write(A[n].strip() + "\n")
    r = subprocess.run(["node", SCULTA, "eval", "--strict", "--scene", "--out", os.path.join(ROOT, f"public/models/{n}.glb"),
                        "--render", os.path.join(ROOT, f"out/acc/{n}.png"), "--view", "iso", src], capture_output=True, text=True)
    first = (r.stdout + r.stderr).strip().splitlines()
    ok = r.returncode == 0 and first and first[0].startswith("OK")
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "\n   " + "\n   ".join(first[:6]))
    if not ok: bad.append(n)
print("failed:", bad)
