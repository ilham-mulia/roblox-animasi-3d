"""Makes a TikTok cover (1080 x 1920) from a rendered frame and a short title.
usage: python thumbnail.py <frame.png> "<TITLE with *highlighted* words>" <out.jpg> [--sub "small line"] [--focus 0.5] [--y 0.16]

Render the frame big first, from the finished project (2x of 720 x 960 = 1440 x 1920, the cover's height):
  npx remotion still src/index.ts Final out/<name>_cover_frame.png --props=projects/<name>/final.json --frame=<n> --scale=2 --gl=angle
The frame fills the cover (centre crop; --focus 0..1 moves the crop left/right). The title sits in the upper part,
clear of TikTok's buttons on the right and its caption at the bottom. *Words in stars* are drawn yellow."""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
def opt(name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
sub, focus, ytop = opt("--sub"), float(opt("--focus", 0.5)), float(opt("--y", 0.16))
if len(args) < 3:
    sys.exit(__doc__)
frame_path, title, out = args[:3]
W, H = 1080, 1920
FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "fonts", "Poppins-Bold.ttf")
YELLOW, WHITE = (255, 212, 0), (255, 255, 255)

im = Image.open(frame_path).convert("RGB")
s = max(W / im.width, H / im.height)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
x0 = round((im.width - W) * focus); y0 = (im.height - H) // 2
cover = im.crop((x0, y0, x0 + W, y0 + H))

# darken the top for the title and a little at the bottom for TikTok's caption
shade = Image.new("L", (W, H), 0)
px = shade.load()
for y in range(H):
    a = max(0.0, 1 - y / (H * 0.55)) * 170 + max(0.0, (y - H * 0.8) / (H * 0.2)) * 110
    for x in range(W):
        px[x, y] = int(a)
cover = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), cover, shade)

draw = ImageDraw.Draw(cover)
LEFT, RIGHT = 70, W - 150            # keep clear of the like / comment / share column
words = [(w.strip("*"), w.startswith("*") or w.endswith("*")) for w in title.upper().split()]
spans = re.findall(r"\*([^*]+)\*", title.upper())
hot = {w for sp in spans for w in sp.split()}
words = [(w, w in hot or flag) for w, flag in words]

def layout(size):
    f = ImageFont.truetype(FONT, size)
    lines, cur = [], []
    for w in words:
        test = " ".join(x for x, _ in cur + [w])
        if cur and draw.textlength(test, font=f) > RIGHT - LEFT:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    return f, lines

size = 150
while True:
    f, lines = layout(size)
    if len(lines) <= 4 or size <= 70:
        break
    size -= 6
y = int(H * ytop)
for line in lines:
    lw = draw.textlength(" ".join(w for w, _ in line), font=f)
    x = LEFT + (RIGHT - LEFT - lw) / 2
    for w, h in line:
        draw.text((x, y), w, font=f, fill=YELLOW if h else WHITE, stroke_width=max(6, size // 14), stroke_fill=(0, 0, 0))
        x += draw.textlength(w + " ", font=f)
    y += int(size * 1.12)
if sub:
    fs = ImageFont.truetype(FONT, max(40, size // 3))
    sw = draw.textlength(sub, font=fs)
    draw.text((LEFT + (RIGHT - LEFT - sw) / 2, y + 20), sub, font=fs, fill=WHITE, stroke_width=5, stroke_fill=(0, 0, 0))
cover.save(out, quality=92)
print(f"cover {W}x{H} -> {out} (title {size}px, {len(lines)} lines)")
