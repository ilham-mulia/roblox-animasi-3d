import sys, numpy as np, cv2

out_dir, dest = sys.argv[1], sys.argv[2]
groups = [
    ("g1", "KELUARGA", ["Rafi (tokoh utama)", "Mama", "Papa", "Adik", "Nenek"]),
    ("g2", "TEMAN SEKOLAH", ["Bima", "Sinta", "Dodo", "Lala", "Tomi"]),
    ("g3", "WARGA KOTA", ["Tukang roti", "Polisi", "Dokter", "Petani", "Penjual es"]),
    ("g4", "TOKOH SPESIAL", ["Raja", "Penyihir", "Pemadam", "Penjahat", "Kapten"]),
]
X0, X1, Y0, Y1 = 110, 1170, 205, 505
W = X1 - X0
font = cv2.FONT_HERSHEY_DUPLEX
rows = []
title = np.full((70, W, 3), 24, np.uint8)
t = "20 CONTOH KARAKTER - BLOCKY 3D STORY"
(tw, _), _ = cv2.getTextSize(t, font, 1.0, 2)
cv2.putText(title, t, ((W - tw) // 2, 46), font, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
rows.append(title)
for i, (g, name, names) in enumerate(groups):
    im = cv2.imread(f"{out_dir}/karakter_{g}.png")[Y0:Y1, X0:X1]
    head = np.full((40, W, 3), 40, np.uint8)
    cv2.putText(head, f"{i + 1}. {name}", (14, 28), font, 0.75, (120, 220, 255), 1, cv2.LINE_AA)
    bar = np.full((40, W, 3), 32, np.uint8)
    for j, n in enumerate(names):
        cx = 640 + (j - 2) * 197 - X0
        (nw, _), _ = cv2.getTextSize(n, font, 0.55, 1)
        cv2.putText(bar, n, (cx - nw // 2, 26), font, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    rows += [head, im, bar]
cv2.imwrite(dest, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("saved", dest)
