"""Writes place names on the map view (frame 0 of out/naga-dunia_board)."""
import sys
from PIL import Image, ImageDraw, ImageFont
src, dest, font = sys.argv[1:4]
im = Image.open(src).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im); f = ImageFont.truetype(font, 17)
F = (H / 2) / 0.43481 / 290          # pixels per stud for the camera 290 up, fov 47
P = lambda x, z: (W / 2 + x * F, H / 2 + z * F)
for (x, z), (dx, dy), t in [((0, 0), (70, -70), "MENARA JAM + NAGA"), ((-20, -24), (-150, 30), "ALUN-ALUN"), ((0, -48), (-170, -40), "BALAI KOTA (Pak Wali)"),
                            ((16, -62), (110, -40), "POS PEMADAM"), ((28, 10), (120, 20), "PASAR"), ((10, 46), (110, 60), "TOKO ES KRIM (Bang Ojan)"),
                            ((-46, 14), (-60, 100), "RUMAH AKU & IBU")]:
    px, py = P(x, z); tx, ty = px + dx, py + dy
    d.line([(px, py), (tx, ty)], fill=(255, 230, 80), width=3); d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 230, 80))
    tw = d.textlength(t, font=f); bx = min(max(tx - tw / 2 - 6, 4), W - tw - 16)
    d.rectangle([bx, ty - 14, bx + tw + 12, ty + 14], fill=(20, 20, 20)); d.text((bx + 6, ty - 11), t, font=f, fill=(255, 230, 80))
im.save(dest, quality=95)