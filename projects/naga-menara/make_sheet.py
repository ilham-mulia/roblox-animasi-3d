"""One review image for stage 4: both cast rows with names, the faces strip and the dragon-tower preview.
usage: .venv/Scripts/python projects/naga-menara/make_sheet.py"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out")
FONT = os.path.join(ROOT, "public", "fonts", "Poppins-Bold.ttf")
W = 1060
f_title, f_head, f_name = (ImageFont.truetype(FONT, s) for s in (34, 22, 15))
BG, HEAD_BG, CYAN = (24, 24, 24), (40, 40, 40), (255, 220, 120)

rows = []
def bar(h, text, font, color=(255, 255, 255), bg=HEAD_BG, center=True):
    im = Image.new("RGB", (W, h), bg); d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=font)
    d.text(((W - tw) / 2 if center else 16, (h - font.size) / 2 - 2), text, font=font, fill=color)
    return im

def names_bar(names):
    im = Image.new("RGB", (W, 54), (32, 32, 32)); d = ImageDraw.Draw(im)
    for j, (n, role) in enumerate(names):
        cx = 640 + (j - 2) * 197 - 110
        for k, (t, f, c) in enumerate(((n, f_name, (255, 255, 255)), (role, ImageFont.truetype(FONT, 12), (180, 180, 180)))):
            tw = d.textlength(t, font=f); d.text((cx - tw / 2, 6 + k * 22), t, font=f, fill=c)
    return im

rows.append(bar(64, "NAGA TIDUR DI ATAS MENARA JAM  -  KARAKTER", f_title, bg=BG))
groups = [("naga_sheet_a.png", "1. TOKOH UTAMA", [("Aku", "narator, cegukan"), ("Ibu", "syal merah"), ("Bang Ojan", "konten kreator"), ("Gadis es krim", "di sebelah Ojan"), ("Kakek Darmo", "penjaga jam")]),
          ("naga_sheet_b.png", "2. WARGA KOTA", [("Pak Wali", "wali kota"), ("Pemadam", "x2, pemukul drum"), ("Pedagang", "pasar"), ("Anak 1", "yang ngejek"), ("Anak 2", "yang ngejek")])]
for png, head, names in groups:
    im = Image.open(os.path.join(OUT, png)).convert("RGB").crop((110, 205, 1170, 505))
    rows += [bar(40, head, f_head, CYAN, center=False), im, names_bar(names)]

faces = Image.open(os.path.join(OUT, "naga_faces.png")).convert("RGB").crop((60, 170, 1220, 760))
faces = faces.resize((W, round(faces.height * W / faces.width)))
rows += [bar(40, "3. EKSPRESI WAJAH (dipakai semua karakter)", f_head, CYAN, center=False), faces]

board = os.path.join(OUT, "naga-preview_board")
labels = ["Senja: naga tidur", "1 mata terbuka", "Jam macet di 12 + asap", "Aku & Ibu, menara"]
tw = W // 4
tiles = Image.new("RGB", (W, round(tw * 960 / 720) + 30), (32, 32, 32)); d = ImageDraw.Draw(tiles)
for i in range(4):
    fr = Image.open(os.path.join(board, f"element-{i}.jpeg")).convert("RGB").resize((tw - 4, round((tw - 4) * 960 / 720)))
    tiles.paste(fr, (i * tw + 2, 0))
    t = labels[i]; w_ = d.textlength(t, font=f_name); d.text((i * tw + (tw - w_) / 2, fr.height + 5), t, font=f_name, fill=(255, 255, 255))
rows += [bar(40, "4. NAGA MERAH DI MENARA JAM (dibangun dari props)", f_head, CYAN, center=False), tiles]

sheet = Image.new("RGB", (W, sum(r.height for r in rows)), BG)
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
dest = os.path.join(OUT, "naga-menara_karakter.jpg")
sheet.save(dest, quality=90)
print("saved", dest, sheet.size)
