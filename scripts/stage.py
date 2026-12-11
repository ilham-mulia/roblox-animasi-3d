"""Place people by where they should appear on screen and how far away, not by guessing world coordinates.

    sys.path.insert(0, "scripts"); from stage import at, run_at, stand_at, screen
    c = move(...) or cam(...)                       # a camera dict: {"fov", "keys": [{u, pos, target}, ...]}
    x, z = at(c, 0.3, 18)                           # a spot 30 % from the left of the frame, 18 studs from the camera
    a = run_at(A, "raka", c, (0.6, 20), (0.2, 16))  # running from (x 60 %, 20 studs) on the first key to (20 %, 16) on the last
    a = stand_at(A, "nelayan", c, (0.8, 14), yaw=200, face="hollowShock", clip="pointUp")
    sx, sy = screen(c, [x, 4.4, z])                 # where a world point lands on the frame (0..1 from the top-left)

Characters placed on the same camera are checked against each other: one may not hide most of another. In a 9:16
frame a character 12 studs away is already about 40 % of the frame wide, so stagger people in depth.

Every placement is checked: the character's head must land inside the frame, between 12 % and 88 % across and
between 20 % and 66 % down (captions sit at 71 %), and its body must not fill more than 70 % of the frame height.
A placement that breaks this raises ValueError saying what to change. Portrait 9:16 unless `aspect` says otherwise.
Distances: 8 to 14 studs is a close character, 15 to 30 a person in the scene, 30 to 60 a small figure in a wide shot.
"""
import math

HEAD, HEIGHT = 4.4, 5.2      # head centre and full height of a blocky character, in studs
SAFE_X, SAFE_Y = (0.12, 0.88), (0.20, 0.66)


def _basis(pos, target):
    f = [target[i] - pos[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = [-f[2], 0.0, f[0]]                                 # f x up(0, 1, 0)
    rn = math.hypot(r[0], r[2]) or 1e-9; r = [v / rn for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    return f, r, u


def _key(camera, key):
    k = camera["keys"][key]
    return k["pos"], k["target"], camera.get("fov", 50)


def screen(camera, p, key=0, aspect=9 / 16):
    """(sx, sy) of world point p on the frame, 0..1 from the top-left; None when it is behind the camera"""
    pos, tgt, fov = _key(camera, key)
    f, r, u = _basis(pos, tgt)
    d = [p[i] - pos[i] for i in range(3)]
    zf = sum(d[i] * f[i] for i in range(3))
    if zf <= 0.01:
        return None
    th = math.tan(math.radians(fov) / 2)
    nx = sum(d[i] * r[i] for i in range(3)) / zf / (th * aspect)
    ny = sum(d[i] * u[i] for i in range(3)) / zf / th
    return ((nx + 1) / 2, (1 - ny) / 2)


def at(camera, sx, dist, key=0, aspect=9 / 16, check=True):
    """the ground spot `dist` studs from the camera (horizontally) that shows `sx` across the frame"""
    pos, tgt, fov = _key(camera, key)
    f, r, _ = _basis(pos, tgt)
    th = math.tan(math.radians(fov) / 2)
    nx = 2 * sx - 1
    # a horizontal direction whose screen x is sx: the forward direction on the ground, turned by the lens angle
    fh = [f[0], f[2]]; n = math.hypot(*fh) or 1e-9; fh = [fh[0] / n, fh[1] / n]
    rh = [r[0], r[2]]
    # with the camera pitched, screen x of a ground point depends a little on depth: solve by bisection
    lo, hi = -2.5, 2.5
    for _ in range(50):
        m = (lo + hi) / 2
        d = [fh[0] + m * rh[0], fh[1] + m * rh[1]]; dn = math.hypot(*d)
        p = [pos[0] + d[0] / dn * dist, HEAD, pos[2] + d[1] / dn * dist]
        s = screen(camera, p, key, aspect)
        if s is None or s[0] < sx: lo = m
        else: hi = m
    x, z = round(p[0], 2), round(p[2], 2)
    if check:
        s = screen(camera, [x, HEAD, z], key, aspect)
        top, feet = screen(camera, [x, HEIGHT, z], key, aspect), screen(camera, [x, 0, z], key, aspect)
        name = f"spot ({sx}, {dist} studs) on camera key {key}"
        if s is None:
            raise ValueError(f"{name} is behind the camera")
        if not (SAFE_X[0] <= s[0] <= SAFE_X[1]):
            raise ValueError(f"{name}: the head lands {s[0]:.2f} across, outside {SAFE_X}")
        if not (SAFE_Y[0] <= s[1] <= SAFE_Y[1]):
            hint = "move the camera down or tilt it up" if s[1] > SAFE_Y[1] else "move the camera up or tilt it down"
            raise ValueError(f"{name}: the head lands {s[1]:.2f} down, outside {SAFE_Y} ({hint}, or change the distance)")
        if top and feet and feet[1] - top[1] > 0.7:
            raise ValueError(f"{name}: the character fills {feet[1] - top[1]:.0%} of the frame height; move them further away")
    return [x, z]


WIDTH = 2.6   # a blocky character's width with the arms, in studs


def _width(camera, dist, key, aspect):
    pos, tgt, fov = _key(camera, key)
    return WIDTH / (2 * dist * math.tan(math.radians(fov) / 2) * aspect)


def _claim(camera, ch, sx, dist, key, aspect):
    """remember where a character stands on this camera; refuse one that would hide behind another"""
    placed = camera.setdefault("_placed", {}).setdefault(key, [])
    w = _width(camera, dist, key, aspect)
    for (other, ox, od, ow) in placed:
        gap = abs(sx - ox) - (w + ow) / 2
        if gap < -0.3 * min(w, ow):
            near, far = (ch, other) if dist < od else (other, ch)
            raise ValueError(f"{near} would hide {far} on camera key {key}: at {dist} and {od} studs they are {w:.0%} and {ow:.0%} "
                             f"of the frame wide but only {abs(sx - ox):.0%} apart. Spread them out across the frame or in depth")
    placed.append((ch, sx, dist, w))


def clean(camera):
    """drop the placement record before the camera dict goes into the story"""
    camera.pop("_placed", None)
    return camera


def run_at(A, ch, camera, s0, s1, face="scream", clip="runLeaning", aspect=9 / 16):
    """a character running from (sx, dist) on the first camera key to (sx, dist) on the last"""
    p0 = at(camera, *s0, key=0, aspect=aspect); p1 = at(camera, *s1, key=-1, aspect=aspect)
    _claim(camera, ch, s0[0], s0[1], 0, aspect); _claim(camera, ch, s1[0], s1[1], -1, aspect)
    a = A(ch, p0[0], p0[1], 0, face, clip, [{"u": 0, "pos": p0}, {"u": 1, "pos": p1}])
    a.pop("yaw", None)
    return a


def stand_at(A, ch, camera, s, yaw=None, face="hollowShock", clip="idle", aspect=9 / 16):
    """a character standing at (sx, dist) for the whole shot (checked on the first and the last camera key)"""
    x, z = at(camera, *s, aspect=aspect)
    last = screen(camera, [x, HEAD, z], -1, aspect)
    if last is None or not (SAFE_X[0] - 0.08 <= last[0] <= SAFE_X[1] + 0.08 and SAFE_Y[0] <= last[1] <= SAFE_Y[1] + 0.04):
        raise ValueError(f"{ch} at {s} leaves the safe frame by the end of the shot (head at {last}): the camera moves too much for them")
    _claim(camera, ch, s[0], s[1], 0, aspect)
    if yaw is None:
        p = camera["keys"][0]["pos"]; yaw = math.degrees(math.atan2(p[0] - x, p[2] - z))
    return A(ch, x, z, round(yaw, 1), face, clip)
