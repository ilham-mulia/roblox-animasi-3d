"""Town kit in the style studied on the reference video: plaster houses with clay-tile gable roofs, framed windows,
panel doors, porches, fences; glass office towers; shophouses with striped awnings; market stalls; asphalt roads with
lane marks, kerbs and paver pavements; street and globe lamps; voxel trees and clouds; hills; and a cartoon monster.
Every builder returns prop items for the "props" effect (box / cyl / sphere / prism, optional surface `mat` and bevel).
Units: studs; a person is about 5.2 studs tall. Models face +Z; Frame(x, y, z, yaw) places them."""
import math, random


def _r(v):
    return [round(float(x), 3) for x in v]


def item(shape, pos, size, color=None, mat=None, rot=(0, 0, 0), **kw):
    d = {"shape": shape, "pos": _r(pos), "size": _r(size)}
    if color:
        d["color"] = color
    if mat:
        d["mat"] = mat
    if any(abs(r) > 1e-6 for r in rot):
        d["rotX"], d["rotY"], d["rotZ"] = [round(r, 2) for r in rot]
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def orient(p1, p2):
    """rotation (0, ry, rz) in degrees that turns the +Y axis from p1 toward p2, the length and the midpoint"""
    v = [p2[i] - p1[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in v))
    vx, vy, vz = (x / L for x in v)
    rz = math.acos(max(-1, min(1, vy)))
    ry = math.atan2(vz, -vx) if math.sin(rz) > 1e-6 else 0
    return (0, math.degrees(ry), math.degrees(rz)), L, [(p1[i] + p2[i]) / 2 for i in range(3)]


class Frame:
    """places parts of a model built facing +Z at (x, y, z), turned by yaw (degrees) and scaled by s"""
    def __init__(self, x=0.0, y=0.0, z=0.0, yaw=0.0, s=1.0):
        self.x, self.y, self.z, self.yaw, self.s = x, y, z, yaw, s

    def p(self, lx, ly, lz):
        a = math.radians(self.yaw)
        lx, lz = lx * self.s, lz * self.s
        return (self.x + lx * math.cos(a) + lz * math.sin(a), self.y + ly * self.s, self.z - lx * math.sin(a) + lz * math.cos(a))

    def box(self, c, size, color=None, mat=None, yaw=0, **kw):
        return item("box", self.p(*c), [v * self.s for v in size], color, mat, (0, self.yaw + yaw, 0), **kw)

    def cyl(self, c, r, h, color=None, mat=None, r2=None, **kw):
        return item("cyl", self.p(*c), [r * self.s, h * self.s, (r if r2 is None else r2) * self.s], color, mat, (0, self.yaw, 0), **kw)

    def sphere(self, c, r, color=None, mat=None, **kw):
        rr = r if isinstance(r, (list, tuple)) else (r, r, r)
        return item("sphere", self.p(*c), [v * self.s for v in rr], color, mat, (0, self.yaw, 0), **kw)

    def prism(self, c, size, color=None, mat=None, yaw=0, **kw):
        return item("prism", self.p(*c), [v * self.s for v in size], color, mat, (0, self.yaw + yaw, 0), **kw)

    def seg(self, a, b, r, color=None, mat=None, r2=None, **kw):
        """a round rod from a to b (r at a, r2 at b: r2 = 0.01 makes a cone pointing at b)"""
        rot, L, mid = orient(self.p(*a), self.p(*b))
        return item("cyl", mid, [(r if r2 is None else r2) * self.s, L, r * self.s], color, mat, rot, **kw)

    def slab(self, a, b, width, thick, color=None, mat=None, **kw):
        """a flat board running from a to b, `width` wide (horizontal, across the run) and `thick` thick: roofs, awnings"""
        rot, L, mid = orient(self.p(*a), self.p(*b))
        return item("box", mid, [thick * self.s, L, width * self.s], color, mat, rot, **kw)


TRIM = "#f6f3ec"


def window(F, cx, cy, cz, face=0, w=2.4, h=2.4, glass="#6d9ccc", trim=TRIM, shutters=None, flowers=False, bars=True):
    """a framed window on a wall: outer frame, recessed glass, a cross of glazing bars, a sill and a lintel.
    (cx, cy, cz) = centre on the wall surface, face = outward direction (degrees: 0 +Z, 90 +X, 180 -Z, 270 -X)"""
    a = math.radians(face)
    n, r = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    P = lambda u, v, d: (cx + r[0] * u + n[0] * d, cy + v, cz + r[1] * u + n[1] * d)
    it = [F.box(P(0, 0, 0.06), (w + 0.5, h + 0.5, 0.2), trim, bevel=0.05, yaw=face),
          F.box(P(0, 0, 0.175), (w, h, 0.04), glass, "glass", yaw=face)]   # the glass sits just proud of the frame board
    if bars:
        it += [F.box(P(0, 0, 0.22), (0.14, h, 0.08), trim, yaw=face), F.box(P(0, 0, 0.22), (w, 0.14, 0.08), trim, yaw=face)]
    it += [F.box(P(u, 0, 0.22), (0.22, h + 0.44, 0.1), trim, yaw=face) for u in (-w / 2 - 0.11, w / 2 + 0.11)]   # side jambs
    it += [F.box(P(0, v, 0.22), (w + 0.44, 0.22, 0.1), trim, yaw=face) for v in (-h / 2 - 0.11, h / 2 + 0.11)]   # head and sill rails
    it += [F.box(P(0, -h / 2 - 0.35, 0.25), (w + 0.9, 0.2, 0.6), trim, bevel=0.04, yaw=face),
           F.box(P(0, h / 2 + 0.38, 0.14), (w + 0.8, 0.26, 0.34), trim, bevel=0.04, yaw=face)]
    if shutters:
        for s in (-1, 1):
            it.append(F.box(P(s * (w / 2 + 0.75), 0, 0.12), (0.9, h + 0.3, 0.14), shutters, "wood", yaw=face, bevel=0.03))
    if flowers:
        it.append(F.box(P(0, -h / 2 - 0.75, 0.45), (w + 0.4, 0.55, 0.6), "#8a5a34", "wood", yaw=face))
        for k in range(5):
            u = -w / 2 + 0.1 + k * (w - 0.2) / 4
            it.append(F.sphere(P(u, -h / 2 - 0.35, 0.5), 0.36, "#62b440", "leaf"))
            it.append(F.sphere(P(u + 0.15, -h / 2 - 0.12, 0.72), 0.13, ["#ff6a8a", "#ffd23a", "#ffffff"][k % 3], noShadow=True))
    return it


def house(x, z, yaw=0, wall="#efe4cc", roof="#ee7c3a", door="#7a4a2a", w=12.0, d=10.0, h=6.6, fence=True, yard=True, seed=1):
    """a one-storey plaster house with a clay-tile gable roof (ridge front to back, gable over the front door)"""
    F, it, R = Frame(x, 0, z, yaw), [], random.Random(seed)
    base, top = 0.6, 0.6 + h
    gh = w * 0.3                                     # gable height (about 31 degrees)
    if yard:
        it.append(F.box((0, 0.03, 2.5), (w + 5, 0.06, d + 10), mat="grass", noShadow=True))
        it.append(F.box((0, 0.07, d / 2 + 3.5), (2.6, 0.06, 7), mat="paver", noShadow=True))
    it.append(F.box((0, base / 2, 0), (w + 0.5, base, d + 0.5), mat="stoneBase", bevel=0.06))
    it.append(F.box((0, base + h / 2, 0), (w, h, d), wall, "plaster", bevel=0.06))
    for sx in (-1, 1):
        for sz in (-1, 1):
            it.append(F.box((sx * (w / 2 - 0.05), base + h / 2, sz * (d / 2 - 0.05)), (0.45, h, 0.45), TRIM, bevel=0.06))
    it.append(F.box((0, top - 0.2, 0), (w + 0.25, 0.4, d + 0.25), TRIM, bevel=0.05))
    for sz in (-1, 1):                               # gable ends
        it.append(F.prism((0, top + gh / 2, sz * (d / 2 - 0.16)), (w, gh, 0.3), wall, "plaster"))
        it.append(F.sphere((0, top + gh * 0.45, sz * (d / 2 - 0.0)), (0.55, 0.55, 0.12), TRIM))   # a round vent
        it.append(F.sphere((0, top + gh * 0.45, sz * (d / 2 + 0.06)), (0.38, 0.38, 0.08), "#4a4a52"))
    ov, eave_drop = 1.0, (w / 2 + 1.0) * gh / (w / 2)
    ridge = top + gh + 0.22
    for sx in (-1, 1):                               # the two roof planes, the fascia, the gutter
        a, b = (0, ridge, 0), (sx * (w / 2 + ov), ridge - eave_drop, 0)
        it.append(F.slab(a, b, d + 1.9, 0.36, roof, "tileRoof", flipV=True))
        it.append(F.slab((0, ridge - 0.32, 0), (sx * (w / 2 + ov - 0.1), ridge - eave_drop - 0.3, 0), d + 1.7, 0.08, TRIM))   # soffit
        ex, ey = sx * (w / 2 + ov), ridge - eave_drop
        it.append(F.box((ex, ey - 0.2, 0), (0.16, 0.5, d + 1.9), TRIM))
        it.append(F.seg((ex + sx * 0.18, ey - 0.4, -(d / 2 + 0.95)), (ex + sx * 0.18, ey - 0.4, d / 2 + 0.95), 0.17, "#8c949c", "metal"))
        it.append(F.seg((ex + sx * 0.18, ey - 0.4, sx * (d / 2 + 0.7)), (ex + sx * 0.18, 0.2, sx * (d / 2 + 0.7)), 0.1, "#8c949c", "metal"))
    it.append(F.seg((0, ridge + 0.14, -(d / 2 + 0.95)), (0, ridge + 0.14, d / 2 + 0.95), 0.3, roof, "tileRoof"))   # ridge cap
    for sz in (-1, 1):   # barge boards along the gable edges
        for sx in (-1, 1):
            it.append(F.slab((0, ridge + 0.05, sz * (d / 2 + 0.95)), (sx * (w / 2 + ov), ridge - eave_drop + 0.05, sz * (d / 2 + 0.95)), 0.16, 0.5, TRIM))
    # front: panel door with frame and step, a porch canopy on two posts, two windows with flower boxes
    fz = d / 2
    it += [F.box((0, base + 2.1, fz + 0.06), (2.9, 4.4, 0.24), TRIM, bevel=0.05),
           F.box((0, base + 1.95, fz + 0.12), (2.2, 3.9, 0.2), door, "wood"),
           F.box((0, base + 2.85, fz + 0.24), (1.5, 1.3, 0.08), door, bevel=0.03), F.box((0, base + 1.0, fz + 0.24), (1.5, 1.4, 0.08), door, bevel=0.03),
           F.sphere((0.75, base + 1.95, fz + 0.32), 0.12, "#d8b84a", "metal"),
           F.box((0, base - 0.15, fz + 0.9), (3.6, 0.3, 1.6), mat="concrete", bevel=0.05)]
    it.append(F.box((0, top - 0.6, fz + 1.6), (4.6, 0.3, 3.2), TRIM, "concrete", bevel=0.08))
    for sx in (-1, 1):
        it.append(F.box((sx * 2.0, base + (h - 1.2) / 2 - 0.3, fz + 2.9), (0.4, h - 1.2 + 0.6, 0.4), "#8a5a34", "wood", bevel=0.05))
    for sx in (-1, 1):
        it += window(F, sx * (w / 2 - 2.6), base + 3.3, fz, 0, flowers=True, shutters="#4a7a9a" if seed % 2 else None)
    # sides: two windows each; an AC unit on the right; back: a small window and a back door
    for sx in (-1, 1):
        for zz in (-d / 4, d / 4):
            it += window(F, sx * w / 2, base + 3.4, zz, 90 if sx > 0 else 270, w=2.0, h=2.2)
    it += [F.box((w / 2 + 0.45, base + 1.3, 0), (0.8, 1.2, 2.0), "#e8eaec", bevel=0.08), F.box((w / 2 + 0.87, base + 1.3, 0), (0.05, 0.8, 1.6), "#9aa0a6")]
    it += window(F, 2.5, base + 3.6, -fz, 180, w=1.6, h=1.6)
    it += [F.box((-2.5, base + 1.8, -fz - 0.06), (2.3, 3.9, 0.22), TRIM, bevel=0.04), F.box((-2.5, base + 1.7, -fz - 0.12), (1.7, 3.5, 0.2), "#6a5a4a", "wood")]
    it += [F.cyl((-w / 2 + 1.5, top + gh * 0.2 + 0.6, -d / 2 + 1.8), 0.8, 1.6, "#3a6ab8", bevel=None),   # water tank on the roof
           F.cyl((-w / 2 + 1.5, top + gh * 0.2 - 0.3, -d / 2 + 1.8), 0.95, 0.25, "#8c949c", "metal")]
    if yard:   # a tree in the front corner of the yard
        tx, tz = F.p(w / 2 + 1.2, 0, d / 2 + 3.2)[0], F.p(w / 2 + 1.2, 0, d / 2 + 3.2)[2]
        it += tree(tx, tz, 0.75, seed=seed + 11)
    if fence:   # low plaster wall with pillars, open at the gate
        fzz = d / 2 + 6.0
        for sx in (-1, 1):
            x0, x1 = sx * 1.6, sx * (w / 2 + 2.3)
            it.append(F.box(((x0 + x1) / 2, 0.55, fzz), (abs(x1 - x0), 1.1, 0.4), wall, "plaster", bevel=0.05))
            it.append(F.box(((x0 + x1) / 2, 1.17, fzz), (abs(x1 - x0) + 0.1, 0.14, 0.55), TRIM))
            for px in (x0, x1, (x0 + x1) / 2):
                it.append(F.box((px, 0.8, fzz), (0.6, 1.6, 0.6), TRIM, bevel=0.06))
                it.append(F.box((px, 1.66, fzz), (0.75, 0.14, 0.75), TRIM))
        for k in range(3):   # potted plants by the door
            sx = -1 if k < 2 else 1
            it += [F.cyl((sx * (2.0 + k * 0.4), 0.45, fz + 4.4 + k * 0.6), 0.4, 0.9, "#b8643a", r2=0.32),
                   F.sphere((sx * (2.0 + k * 0.4), 1.25, fz + 4.4 + k * 0.6), 0.65, "#62b440", "leaf")]
    return it


def tower(x, z, yaw=0, floors=8, w=14.0, d=12.0, glass="#6f97c4"):
    """a glass office tower: stone podium with a glass lobby, gridded glass facade, concrete corner piers and bands, roof plant"""
    F, it = Frame(x, 0, z, yaw), []
    ph, fh = 4.5, 4.0
    H = ph + floors * fh
    it.append(F.box((0, ph / 2, 0), (w + 1, ph, d + 1), "#d8d4cc", "concrete", bevel=0.08))
    it.append(F.box((0, ph / 2 - 0.3, d / 2 + 0.52), (w - 3, ph - 1.2, 0.1), "#9fc2e6", "glass"))
    it.append(F.box((0, ph - 0.4, d / 2 + 2.0), (6, 0.25, 3.0), "#e8ecf0", "metal"))   # entrance canopy
    for sx in (-1, 1):
        it.append(F.seg((sx * 2.8, 0, d / 2 + 3.3), (sx * 2.8, ph - 0.4, d / 2 + 3.3), 0.12, "#5e6670", "metal"))
    it.append(F.box((0, ph + floors * fh / 2, 0), (w, floors * fh, d), glass, "glassGrid", tile=8))
    for sx in (-1, 1):
        for sz in (-1, 1):
            it.append(F.box((sx * (w / 2 - 0.3), ph + floors * fh / 2, sz * (d / 2 - 0.3)), (0.9, floors * fh + 0.2, 0.9), "#e4e2dc", "concrete", bevel=0.06))
    for k in range(0, floors + 1, 2):
        it.append(F.box((0, ph + k * fh, 0), (w + 0.3, 0.35, d + 0.3), "#e4e2dc", "concrete"))
    it.append(F.box((0, H + 0.6, 0), (w + 0.3, 1.2, d + 0.3), "#e4e2dc", "concrete", bevel=0.06))
    it += [F.box((-2.5, H + 1.8, -1), (4, 2.2, 3.5), "#c9ccd0", "metal", bevel=0.1), F.box((3, H + 1.5, 1.5), (2.5, 1.6, 2.5), "#b8bcc2", "metal", bevel=0.1),
           F.seg((4, H + 1.2, -3), (4, H + 7, -3), 0.12, "#8c949c", "metal"), F.sphere((4, H + 7.1, -3), 0.22, "#ff4a3a", glow=1.2)]
    return it


def shophouse(x, z, yaw=0, wall="#f2d9a8", awning=("#d8463a", "#f6f3ec"), sign="#2a6ab8", w=9.0, d=8.0):
    """two-storey shophouse: glass shop front, striped awning, a sign board, upstairs windows with a balcony rail"""
    F, it = Frame(x, 0, z, yaw), []
    H = 9.5
    it.append(F.box((0, H / 2, 0), (w, H, d), wall, "plaster", bevel=0.06))
    it.append(F.box((0, H + 0.3, 0), (w + 0.4, 0.6, d + 0.4), TRIM, bevel=0.05))
    it.append(F.box((0, 1.9, d / 2 + 0.05), (w - 1.4, 3.4, 0.12), "#a8c8e8", "glass"))
    for u in (-w / 4, 0, w / 4):
        it.append(F.box((u, 1.9, d / 2 + 0.12), (0.16, 3.4, 0.12), "#5e6670", "metal"))
    it.append(F.box((0, 3.75, d / 2 + 0.1), (w - 1.2, 0.2, 0.2), "#5e6670", "metal"))
    n = 7
    for k in range(n):   # stripes of the awning, sloping out and down
        u = -w / 2 + 0.3 + (k + 0.5) * (w - 0.6) / n
        it.append(F.slab((u, 4.6, d / 2 + 0.1), (u, 3.7, d / 2 + 2.4), (w - 0.6) / n + 0.01, 0.1, awning[k % 2], "cloth"))
    it.append(F.box((0, 5.3, d / 2 + 0.2), (w - 1.5, 1.1, 0.25), sign, bevel=0.06, glow=0.25))
    it.append(F.box((0, 5.3, d / 2 + 0.34), (w - 3.0, 0.42, 0.06), "#ffffff", glow=0.6))
    for u in (-w / 4, w / 4):
        it += window(F, u, 7.3, d / 2, 0, w=2.2, h=2.4)
    it.append(F.box((0, 6.1, d / 2 + 0.7), (w - 0.6, 0.2, 1.4), TRIM, "concrete"))
    it.append(F.box((0, 6.9, d / 2 + 1.35), (w - 0.6, 0.1, 0.1), "#3a3a42"))
    for k in range(9):
        it.append(F.box((-w / 2 + 0.6 + k * (w - 1.2) / 8, 6.5, d / 2 + 1.35), (0.08, 0.8, 0.08), "#3a3a42"))
    return it


def stall(x, z, yaw=0, awning=("#2f7fc8", "#f6f3ec"), goods=("#e8762a", "#d8c23a", "#6ab84a")):
    """a market stall: wooden counter, four posts, a striped sloping awning, crates of produce"""
    F, it = Frame(x, 0, z, yaw), []
    it.append(F.box((0, 0.9, 0.8), (5, 1.8, 1.6), "#9a6a3a", "wood", bevel=0.05))
    it.append(F.box((0, 1.85, 0.8), (5.3, 0.12, 1.9), "#b88a5a", "wood"))
    for sx in (-1, 1):
        for zz in (-0.6, 1.6):
            it.append(F.box((sx * 2.5, 2.0, zz), (0.22, 4.0 + (0.8 if zz < 0 else 0), 0.22), "#7a4a2a", "wood"))
    for k in range(6):
        u = -2.75 + (k + 0.5) * 5.5 / 6
        it.append(F.slab((u, 4.75, -0.8), (u, 3.95, 2.4), 5.5 / 6 + 0.01, 0.08, awning[k % 2], "cloth"))
    for k, c in enumerate(goods):
        cx = -1.6 + k * 1.6
        it.append(F.box((cx, 2.15, 0.8), (1.3, 0.5, 1.2), "#c8a070", "wood"))
        for j in range(6):
            it.append(F.sphere((cx - 0.4 + (j % 3) * 0.4, 2.5, 0.5 + (j // 3) * 0.5), 0.22, c))
    return it


def road(x0, z0, x1, z1, w=12.0, side=4.0, along="z", dashes=True):
    """an asphalt road with dashed centre line, kerbs, paver pavements; along 'z' or 'x' from (x0, z0) to (x1, z1)"""
    it = []
    if along == "z":
        L, cx, cz = abs(z1 - z0), x0, (z0 + z1) / 2
        it.append(item("box", (cx, 0.04, cz), (w, 0.08, L), "#5d6067", "asphalt", noShadow=True))
        if dashes:
            z = min(z0, z1) + 2
            while z < max(z0, z1) - 2:
                it.append(item("box", (cx, 0.09, z), (0.3, 0.02, 2.6), "#f4f4f0", noShadow=True))
                z += 6
        for s in (-1, 1):
            it.append(item("box", (cx + s * (w / 2 - 0.5), 0.09, cz), (0.25, 0.02, L), "#f4f4f0", noShadow=True))
            it.append(item("box", (cx + s * (w / 2 + 0.2), 0.18, cz), (0.4, 0.36, L), "#c9c6bf", "concrete", bevel=0.05))
            it.append(item("box", (cx + s * (w / 2 + 0.4 + side / 2), 0.15, cz), (side, 0.3, L), "#d6d4ce", "paver"))
    else:
        L, cx, cz = abs(x1 - x0), (x0 + x1) / 2, z0
        it.append(item("box", (cx, 0.04, cz), (L, 0.08, w), "#5d6067", "asphalt", noShadow=True))
        if dashes:
            x = min(x0, x1) + 2
            while x < max(x0, x1) - 2:
                it.append(item("box", (x, 0.09, cz), (2.6, 0.02, 0.3), "#f4f4f0", noShadow=True))
                x += 6
        for s in (-1, 1):
            it.append(item("box", (cx, 0.09, cz + s * (w / 2 - 0.5)), (L, 0.02, 0.25), "#f4f4f0", noShadow=True))
            it.append(item("box", (cx, 0.18, cz + s * (w / 2 + 0.2)), (L, 0.36, 0.4), "#c9c6bf", "concrete", bevel=0.05))
            it.append(item("box", (cx, 0.15, cz + s * (w / 2 + 0.4 + side / 2)), (L, 0.3, side), "#d6d4ce", "paver"))
    return it


def crossing(x, z, w=12.0):
    """zebra crossing stripes across a road running along z, at z"""
    return [item("box", (x - w / 2 + 1 + k * 1.25, 0.095, z), (0.7, 0.02, 3.2), "#f4f4f0", noShadow=True) for k in range(int((w - 1.5) / 1.25))]


def street_lamp(x, z, yaw=0):
    F = Frame(x, 0, z, yaw)
    return [F.cyl((0, 0.3, 0), 0.32, 0.6, "#4e5660", "metal"), F.cyl((0, 4.0, 0), 0.14, 8.0, "#5e6670", "metal"),
            F.seg((0, 7.8, 0), (0, 8.1, 1.8), 0.09, "#5e6670", "metal"), F.box((0, 8.0, 2.0), (0.7, 0.3, 1.2), "#4e5660", "metal", bevel=0.08),
            F.box((0, 7.82, 2.0), (0.5, 0.06, 0.9), "#fff6d8", glow=1.0)]


def globe_lamp(x, z):
    F = Frame(x, 0, z)
    return [F.cyl((0, 0.25, 0), 0.25, 0.5, "#2e3238", "metal"), F.cyl((0, 2.2, 0), 0.1, 3.8, "#2e3238", "metal"),
            F.sphere((0, 4.4, 0), 0.5, "#fffbea", glow=0.9)]


def tree(x, z, s=1.0, seed=1, leaf="#6cbf45"):
    """a voxel tree: a wooden trunk and a cluster of soft-edged leafy cubes"""
    F, R = Frame(x, 0, z, 0, s), random.Random(seed)
    it = [F.box((0, 2.2, 0), (0.9, 4.4, 0.9), "#7a5234", "wood", bevel=0.08)]
    for k in range(7):
        sz = 2.2 + R.random() * 1.6
        c = (R.uniform(-1.6, 1.6), 5.2 + R.uniform(-0.6, 1.8), R.uniform(-1.6, 1.6)) if k else (0, 5.8, 0)
        sh = [leaf, "#7ccf52", "#5aae3a"][k % 3]
        it.append(F.box(c, (sz, sz * 0.9, sz), sh, "leaf", yaw=R.uniform(-20, 20), bevel=0.18))
    return it


def bush(x, z, s=1.0):
    F = Frame(x, 0, z, 0, s)
    return [F.box((0, 0.6, 0), (2.2, 1.2, 1.4), "#62b440", "leaf", bevel=0.2), F.box((0.5, 1.0, 0.1), (1.2, 0.9, 1.1), "#62b048", "leaf", bevel=0.2)]


def cloud(x, y, z, s=1.0, seed=1):
    """a voxel cloud: overlapping soft white blocks, a little self-lit so they stay bright"""
    F, R = Frame(x, y, z, 0, s), random.Random(seed)
    it = []
    for k in range(9):
        w = 6 + R.random() * 6
        c = (R.uniform(-7, 7), R.uniform(-1, 2.5) + (1.5 if abs(k - 4) < 2 else 0), R.uniform(-3, 3))
        it.append(F.box(c, (w, w * 0.6, w * 0.8), "#ffffff", bevel=0.8, glow=0.28, noShadow=True))
    return it


def hill(x, z, r=40.0, h=12.0, color="#8cc46a"):
    return [item("sphere", (x, -h * 0.35, z), (r, h, r * 0.8), color, "grass", tile=14, noShadow=True)]


def bench(x, z, yaw=0):
    F = Frame(x, 0, z, yaw)
    it = [F.box((0, 1.05, 0), (3.6, 0.18, 1.1), "#b8844a", "wood"), F.box((0, 1.8, -0.5), (3.6, 0.9, 0.14), "#b8844a", "wood")]
    for sx in (-1.4, 1.4):
        it += [F.box((sx, 0.5, 0.3), (0.15, 1.0, 0.15), "#2e3238", "metal"), F.box((sx, 0.5, -0.4), (0.15, 1.0, 0.15), "#2e3238", "metal")]
    return it


def hydrant(x, z):
    F = Frame(x, 0, z)
    return [F.cyl((0, 0.6, 0), 0.3, 1.2, "#d83a2a"), F.sphere((0, 1.25, 0), 0.3, "#d83a2a"), F.seg((-0.45, 0.8, 0), (0.45, 0.8, 0), 0.12, "#c8302a")]


def car(x, z, yaw=0, color="#d83a3a"):
    F = Frame(x, 0, z, yaw)
    it = [F.box((0, 1.15, 0), (3.6, 1.3, 7.2), color, bevel=0.3, rough=0.35), F.box((0, 2.3, -0.4), (3.2, 1.2, 3.8), color, bevel=0.3, rough=0.35),
          F.box((0, 2.3, 1.48), (2.9, 0.95, 0.06), "#2a3a4a", "glass"), F.box((0, 2.3, -2.28), (2.9, 0.95, 0.06), "#2a3a4a", "glass")]
    for sx in (-1, 1):
        it.append(F.box((sx * 1.61, 2.3, -0.4), (0.06, 0.9, 3.4), "#2a3a4a", "glass"))
        for zz in (-2.4, 2.4):
            it += [item("cyl", F.p(sx * 1.6, 0.6, zz), (0.62, 0.5, 0.62), "#1c1c20", None, (0, F.yaw, 90)),
                   item("cyl", F.p(sx * 1.86, 0.6, zz), (0.32, 0.06, 0.32), "#c8ccd0", "metal", (0, F.yaw, 90))]
    it += [F.box((sx * 1.1, 1.3, 3.62), (0.7, 0.35, 0.06), "#fff6d8", glow=0.6) for sx in (-1, 1)]
    it += [F.box((sx * 1.2, 1.3, -3.62), (0.6, 0.3, 0.06), "#ff3a2a", glow=0.6) for sx in (-1, 1)]
    return it


# ================================================================ the monster
def monster(x, z, yaw=0, s=1.0, mouth=0.6, color="#7a4ab8", belly="#c8a8f0"):
    """'Si Gembul': a round cartoon monster, about 3 people tall, with a huge mouth that opens (mouth 0..1),
    glowing eyes, little horns, stubby arms and legs. It swallows people whole (GLEK), cartoon style, no gore."""
    F, it = Frame(x, 0, z, yaw, s), []
    by = 8.0
    it += [F.sphere((0, by, 0), (6.0, 6.4, 5.4), color, rough=0.55), F.sphere((0, by - 1.2, 2.4), (4.2, 4.4, 3.2), belly, rough=0.6)]
    for sx in (-1, 1):   # legs and feet
        it += [F.cyl((sx * 2.6, 2.2, 0.3), 1.5, 3.2, color, r2=1.7), F.sphere((sx * 2.7, 0.7, 1.0), (1.9, 0.8, 2.3), color, rough=0.55)]
        for k in (-0.7, 0, 0.7):
            it.append(F.seg((sx * 2.7 + k, 0.5, 2.8), (sx * 2.7 + k * 1.1, 0.35, 3.5), 0.25, "#f4f0e4", r2=0.02))   # claws
        it += [F.seg((sx * 5.2, by + 0.5, 0.5), (sx * 7.4, by - 1.6, 1.8), 0.9, color, r2=0.75), F.sphere((sx * 7.6, by - 1.9, 2.0), 0.95, color)]   # arms
        it += [F.seg((sx * 2.6, by + 5.4, -0.6), (sx * 3.6, by + 7.6, -0.2), 0.6, "#f2e6c8", r2=0.05)]   # horns
        it += [F.sphere((sx * 2.0, by + 3.6, 3.75), (1.25, 1.35, 0.9), "#ffffff", rough=0.3),
               F.sphere((sx * 2.0, by + 3.5, 4.5), (0.62, 0.7, 0.3), "#ffe23a", glow=1.4), F.sphere((sx * 2.0, by + 3.5, 4.73), (0.3, 0.4, 0.15), "#1a0a10")]
        it.append(F.slab((sx * 0.9, by + 5.15, 3.7), (sx * 3.1, by + 4.65 + 0.4 * mouth, 3.1), 0.5, 0.3, "#3a1a5a"))   # brows
    def front(x, y):   # the frontmost face surface (body, belly) at (x, y)
        z = 0.0
        for (cy, rx, ry, rz, cz) in ((by, 6.0, 6.4, 5.4, 0.0), (by - 1.2, 4.2, 4.4, 3.2, 2.4)):
            q = 1 - (x / rx) ** 2 - ((y - cy) / ry) ** 2
            if q > 0:
                z = max(z, cz + rz * math.sqrt(q))
        return z

    if mouth <= 0.05:   # mouth shut after a meal: a wide satisfied grin (a curve of dark beads), two fangs, pink cheeks
        gy = by - 0.3
        for k in range(15):
            u = -2.8 + k * 0.4
            y = gy + 0.32 * (u / 2.8) ** 2 * 2.2
            it.append(F.sphere((u, y, front(u, y) - 0.12), (0.3, 0.17, 0.25), "#2a0814", rough=0.8))
        for sx in (-1, 1):
            fy = gy + 0.32 * (1.2 / 2.8) ** 2 * 2.2
            it += [F.seg((sx * 1.2, fy - 0.05, front(sx * 1.2, fy) + 0.02), (sx * 1.15, fy - 0.75, front(sx * 1.15, fy - 0.75) + 0.12), 0.24, "#fbf8ee", r2=0.03),
                   F.sphere((sx * 3.3, by + 1.4, front(sx * 3.3, by + 1.4) - 0.2), (0.8, 0.5, 0.3), "#f08aa8", rough=0.6)]
        for k in range(9):
            a = k / 9 * math.pi * 2
            it.append(F.seg((math.cos(a) * 1.8, by + 5.8, math.sin(a) * 1.6), (math.cos(a) * 2.4, by + 7.0, math.sin(a) * 2.0), 0.45, color, r2=0.03))
        return it
    # the mouth: a dark lens that sits ON the face, below the eyes (it never reaches them), with the belly kept under it,
    # a tongue inside, and teeth rooted on the rim pointing in, every piece pushed just in front of what is behind it
    W_, my = 3.3, by - 0.7
    mh = 0.8 + 2.3 * mouth

    lens_c, lens_d = front(0, my) - 0.75, 1.05
    it += [F.sphere((0, my, lens_c), (W_, mh, lens_d), "#2a0814", rough=0.8),
           F.sphere((0, my - mh * 0.58, lens_c + lens_d - 0.2), (W_ * 0.55, mh * 0.3, 0.45), "#e8607a", rough=0.4)]

    def lens(x, y):
        q = 1 - (x / W_) ** 2 - ((y - my) / mh) ** 2
        return lens_c + lens_d * math.sqrt(max(0.0, q))

    tl = 0.45 + 0.55 * mouth   # tooth length
    for row, n, size in ((1, 6, 0.34), (-1, 5, 0.28)):
        for k in range(n):
            u = (k - (n - 1) / 2) * (W_ * 1.55 / n)
            ry = my + row * mh * 0.93 * math.sqrt(max(0.0, 1 - (u / W_) ** 2))
            fang = row == 1 and k in (0, n - 1)
            L = tl * (1.35 if fang else 1.0) * (0.85 if row < 0 else 1.0)
            ty = ry - row * L
            zr = max(front(u, ry), lens(u, ry)) + 0.08
            zt = max(front(u, ty), lens(u, ty)) + 0.12
            it.append(F.seg((u, ry, zr), (u * 0.94, ty, zt), size * (1.2 if fang else 1.0), "#fbf8ee", r2=0.03, rough=0.35))
    for k in range(9):   # a few fur tufts on top
        a = k / 9 * math.pi * 2
        it.append(F.seg((math.cos(a) * 1.8, by + 5.8, math.sin(a) * 1.6), (math.cos(a) * 2.4, by + 7.0, math.sin(a) * 2.0), 0.45, color, r2=0.03))
    return it


# ================================================================ a whole town
def town(seed=3):
    """a small town: a main road north-south crossed by a road east-west; houses along the west and south, a row of
    shophouses and market stalls on the east, glass towers to the north, a park with trees and globe lamps,
    hills and clouds around"""
    R, it = random.Random(seed), []
    it.append(item("box", (0, -0.05, 0), (420, 0.1, 420), "#7cc54a", "grass", noShadow=True))
    it += road(0, -120, 0, 120, along="z") + road(-120, 0, 120, 0, along="x")
    it += [item("box", (0, 0.1, 0), (12, 0.08, 12), "#5d6067", "asphalt", noShadow=True)]
    it += crossing(0, -10) + crossing(0, 10)
    walls = ["#efe4cc", "#f2d6c0", "#dfe8ee", "#f4ecd2", "#e6eedc", "#f0dcc8"]
    roofs = ["#ee7c3a", "#e46a2e", "#f28c48", "#e07434"]
    k = 0
    for z in (22, 44, 66, 88):   # houses facing the main road from the west, and the east road from the south
        it += house(-22, z, 90, walls[k % 6], roofs[k % 4], seed=k); k += 1
        it += house(22, z, 270, walls[k % 6], roofs[k % 4], seed=k); k += 1
    for x in (-44, -66, -88):
        it += house(x, 22, 180, walls[k % 6], roofs[k % 4], seed=k); k += 1
        it += house(x, -22, 0, walls[k % 6], roofs[k % 4], seed=k); k += 1
    for i, x in enumerate((20, 30, 40, 50)):   # shophouses on the east road, facing it from the north
        it += shophouse(x, -15, 0, ["#f2d9a8", "#cfe2f0", "#f4c8b8", "#e2f0d0"][i], [("#d8463a", "#f6f3ec"), ("#2f7fc8", "#f6f3ec"), ("#3aa860", "#f6f3ec"), ("#e8a23a", "#f6f3ec")][i],
                        ["#2a6ab8", "#d83a3a", "#2a8a5a", "#8a3ab8"][i])
    for i, x in enumerate((60, 68, 76)):
        it += stall(x, 13, 180, [("#2f7fc8", "#f6f3ec"), ("#d8463a", "#f6f3ec"), ("#3aa860", "#f6f3ec")][i])
    it += tower(-26, -40, 0, 9) + tower(-22, -66, 0, 12, glass="#7aa2cc") + tower(26, -48, 0, 7, glass="#6a8fbc") + tower(46, -70, 0, 10)
    # the park in the south-east
    it.append(item("box", (52, 0.12, 55), (50, 0.06, 50), "#7cc54a", "grass", noShadow=True))
    it += [item("box", (52, 0.16, 55), (4, 0.06, 50), "#c25a48", "redPaver", noShadow=True), item("box", (52, 0.17, 55), (50, 0.06, 4), "#c25a48", "redPaver", noShadow=True)]
    it += [item("cyl", (52, 0.6, 55), (5, 1.2, 5), "#d6d4ce", "paver"), item("cyl", (52, 1.25, 55), (4.3, 0.2, 4.3), "#6ab8e8", "glass"),
           item("cyl", (52, 2.4, 55), (0.6, 2.6, 0.9), "#d6d4ce", "concrete"), item("sphere", (52, 3.9, 55), (1.1, 0.5, 1.1), "#9ad8f4", "glass")]
    for j in range(10):
        if j in (7, 8):   # keep the path into the park open
            continue
        a = j / 10 * math.pi * 2
        it += tree(52 + math.cos(a) * 17, 55 + math.sin(a) * 17, 1.0 + R.random() * 0.3, seed=j)
    for (lx, lz) in ((46, 49), (58, 49), (46, 61), (58, 61)):
        it += globe_lamp(lx, lz)
    for (bx, bz, by) in ((44, 55, 90), (60, 55, 270)):
        it += bench(bx, bz, by)
    for z in range(-110, 120, 24):   # lamps and trees along the main road
        if abs(z) > 8:
            it += street_lamp(-8.6, z + 6, 90) + street_lamp(8.6, z - 6, 270)
    it += hydrant(8.2, 16) + car(3, 36, 0, "#d83a3a") + car(-3, -30, 180, "#3a7ad8") + car(30, 3, 90, "#f2f2f2") + car(-40, -3, 270, "#e8c23a")
    for (hx, hz, r, h) in ((-160, -140, 80, 26), (0, -200, 90, 30), (150, -150, 80, 24), (190, 30, 70, 20), (-190, 40, 70, 22)):
        it += hill(hx, hz, r, h, ["#8cc46a", "#9ccf7a", "#7ab85a"][int(abs(hx)) % 3])
    for j, (cx, cy, cz) in enumerate(((-60, 62, -120), (40, 70, -150), (120, 58, -90), (-130, 66, -40), (10, 76, -60))):
        it += cloud(cx, cy, cz, 1.6, seed=j)
    return it
