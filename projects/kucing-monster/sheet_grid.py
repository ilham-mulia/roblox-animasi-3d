"""Stacks the rendered sheet frames into one labelled image. usage: python sheet_grid.py <frames dir> <labels.json> <out.jpg> [cols]"""
import json, glob, re, sys
from PIL import Image, ImageDraw, ImageFont
fr, lab, out = sys.argv[1:4]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
labels = json.load(open(lab, encoding='utf-8'))
fs = sorted(glob.glob(fr + '/*.jpeg'), key=lambda p: int(re.findall(r'(\d+)\.jpeg', p)[0]))
TW, TH, BAR = 360, 640, 54; rows = (len(fs) + cols - 1) // cols
g = Image.new('RGB', (TW * cols, (TH + BAR) * rows), (24, 24, 28)); d = ImageDraw.Draw(g)
font = ImageFont.truetype('public/fonts/Poppins-Bold.ttf', 17)
for i, (f, l) in enumerate(zip(fs, labels)):
    x, y = (i % cols) * TW, (i // cols) * (TH + BAR)
    g.paste(Image.open(f).resize((TW, TH)), (x, y))
    line, lines = '', []
    for w in f"{i + 1}. {l}".split():
        if d.textlength(line + ' ' + w, font=font) > TW - 12: lines.append(line); line = w
        else: line = (line + ' ' + w).strip()
    lines.append(line)
    for k, t in enumerate(lines[:2]): d.text((x + 6, y + TH + 4 + k * 22), t, font=font, fill=(255, 255, 255))
g.save(out, quality=88); print(g.size)
