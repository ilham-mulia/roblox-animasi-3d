import sys, json, glob, os, numpy as np, cv2

frames_dir, labels_path, dest = sys.argv[1:4]
COLS_ARG = int(sys.argv[4]) if len(sys.argv) > 4 else 5
TITLE = sys.argv[5] if len(sys.argv) > 5 else 'DUNIA YANG TERSEDIA - BLOCKY 3D STORY'
labels = json.load(open(labels_path, encoding="utf-8-sig"))
files = sorted(glob.glob(os.path.join(frames_dir, "*.jpeg")))
assert len(files) == len(labels), (len(files), len(labels))
TW = int(sys.argv[6]) if len(sys.argv) > 6 else 320
_h, _w = cv2.imread(files[0]).shape[:2]
TH, BAR, COLS = round(TW * _h / _w), 40, COLS_ARG
font = cv2.FONT_HERSHEY_DUPLEX
tiles = []
for i, (f, L) in enumerate(zip(files, labels)):
    im = cv2.resize(cv2.imread(f), (TW, TH), interpolation=cv2.INTER_AREA)
    bar = np.full((BAR, TW, 3), 30, np.uint8)
    t = f"{i + 1}. {L}"
    (w, _), _ = cv2.getTextSize(t, font, 0.5, 1)
    cv2.putText(bar, t, ((TW - w) // 2, 26), font, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    tile = np.vstack([im, bar])
    tiles.append(cv2.copyMakeBorder(tile, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=(18, 18, 18)))
while len(tiles) % COLS:
    tiles.append(np.full_like(tiles[0], 18))
grid = np.vstack([np.hstack(tiles[r:r + COLS]) for r in range(0, len(tiles), COLS)])
title = np.full((64, grid.shape[1], 3), 18, np.uint8)
t = TITLE
(w, _), _ = cv2.getTextSize(t, font, 0.95, 2)
cv2.putText(title, t, ((grid.shape[1] - w) // 2, 42), font, 0.95, (255, 255, 255), 2, cv2.LINE_AA)
cv2.imwrite(dest, np.vstack([title, grid]), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("saved", dest)
