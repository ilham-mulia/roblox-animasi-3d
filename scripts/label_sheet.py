"""A labelled contact sheet of rendered frames: usage: python label_sheet.py <frames dir> <labels.json> <out.jpg> [cols] [tile width]"""
import sys, json, glob, os
from PIL import Image, ImageDraw, ImageFont
d, lab, out = sys.argv[1:4]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 7
TW = int(sys.argv[5]) if len(sys.argv) > 5 else 360
files = sorted(glob.glob(os.path.join(d, "*.jpeg")) + glob.glob(os.path.join(d, "*.jpg")) + glob.glob(os.path.join(d, "*.png")))
L = json.load(open(lab, encoding="utf-8"))
F = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "..", "public", "fonts", "Poppins-Bold.ttf"), max(14, TW // 18))
im0 = Image.open(files[0]); TH = round(TW * im0.height / im0.width); BAR = TW // 9
rows = (len(files) + cols - 1) // cols
c = Image.new("RGB", (cols * TW, rows * (TH + BAR)), (18, 18, 22)); dr = ImageDraw.Draw(c)
for i, (f, l) in enumerate(zip(files, L)):
    x, y = (i % cols) * TW, (i // cols) * (TH + BAR)
    c.paste(Image.open(f).convert("RGB").resize((TW, TH)), (x, y))
    dr.text((x + 8, y + TH + BAR * 0.15), f"{i + 1}. {l}", font=F, fill="white")
c.save(out, quality=88); print(out, c.size)
