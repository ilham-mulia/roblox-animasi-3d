"""One review image for stage 4: the cast rows with names, the faces strip and the cat / bird / town preview.
usage: .venv/Scripts/python projects/kucing-walikota/make_sheet.py"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out")
FONT = os.path.join(ROOT, "public", "fonts", "Poppins-Bold.ttf")
W = 1060
f_title, f_head, f_name, f_role = (ImageFont.truetype(FONT, s) for s in (32, 22, 15, 12))
BG, HEAD_BG, CYAN = (24, 24, 24), (40, 40, 40), (255, 220, 120)
rows = []


def bar(h, text, font, color=(255, 255, 255), bg=HEAD_BG, center=True):
    im = Image.new("RGB", (W, h), bg); d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=font)
    d.text(((W - tw) / 2 if center else 16, (h - font.size) / 2 - 2), text, font=font, fill=color)
    return im


def names_bar(names, xs):
    im = Image.new("RGB", (W, 54), (32, 32, 32)); d = ImageDraw.Draw(im)
    for (n, role), cx in zip(names, xs):
        for k, (t, f, c) in enumerate(((n, f_name, (255, 255, 255)), (role, f_role, (180, 180, 180)))):
            tw = d.textlength(t, font=f); d.text((cx - tw / 2, 6 + k * 22), t, font=f, fill=c)
    return im


FIVE = [640 + (j - 2) * 197 - 110 for j in range(5)]
rows.append(bar(64, "KUCING ADALAH WALI KOTA DI SINI  -  KARAKTER", f_title, bg=BG))
groups = [("kucing_sheet_a.png", "1. TOKOH UTAMA", FIVE, [("Aku", "narator, 'Si Hatchi'"), ("Ibu", "di pasar"), ("Nenek", "'nunduk dulu'"),
                                                          ("Pak Broto", "kurir, jadi tikus"), ("Bu Broto", "naruh keju")]),
          ("kucing_sheet_b.png", "2. WARGA KOTA", FIVE, [("Pak Polisi", "niup peluit"), ("Pemadam", "x2, nyemprot air"), ("Bu Imah", "penjual ikan"),
                                                         ("Pengantin pria", "pesta"), ("Pengantin wanita", "pesta")]),
          ("kucing_sheet_c.png", "3. ANAK-ANAK YANG NGEJEK", [417, 642], [("Anak 1", "'Si Hatchi!'"), ("Anak 2", "'Si Hatchi!'")])]
for png, head, xs, names in groups:
    im = Image.open(os.path.join(OUT, png)).convert("RGB").crop((110, 205, 1170, 505))
    rows += [bar(40, head, f_head, CYAN, center=False), im, names_bar(names, xs)]

faces = Image.open(os.path.join(OUT, "kucing_faces.png")).convert("RGB").crop((60, 170, 1220, 760))
faces = faces.resize((W, round(faces.height * W / faces.width)))
rows += [bar(40, "4. EKSPRESI WAJAH (dipakai semua karakter)", f_head, CYAN, center=False), faces]

board = os.path.join(OUT, "kucing-preview_board")
labels = json.load(open(os.path.join(ROOT, "projects", "kucing-preview", "labels.json"), encoding="utf-8"))
labels = ["Si Belang tidur di atap balai kota", "Si Belang bangun: 'Ngeong.'", "Pasar ikan dari atas",
          "Anak kucing, helm & tikus berkumis", "Burung raksasa (sayap selebar jalan)", "Musim angin: kucing menatap langit"]
tw = W // 3
for r in range(2):
    th = round((tw - 4) * 960 / 720)
    tiles = Image.new("RGB", (W, th + 30), (32, 32, 32)); d = ImageDraw.Draw(tiles)
    for c in range(3):
        i = r * 3 + c
        fr = Image.open(os.path.join(board, f"element-{i}.jpeg")).convert("RGB").resize((tw - 4, th))
        tiles.paste(fr, (c * tw + 2, 0))
        t = labels[i]; w_ = d.textlength(t, font=f_name); d.text((c * tw + (tw - w_) / 2, th + 5), t, font=f_name, fill=(255, 255, 255))
    if r == 0:
        rows.append(bar(40, "5. SI BELANG, BURUNG RAKSASA & KOTA (dirakit dari balok)", f_head, CYAN, center=False))
    rows.append(tiles)

sheet = Image.new("RGB", (W, sum(r.height for r in rows)), BG)
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
dest = os.path.join(OUT, "kucing-walikota_karakter.jpg")
sheet.save(dest, quality=90)
print("saved", dest, sheet.size)
