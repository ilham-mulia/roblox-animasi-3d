"""Collects storyboard frames rendered in batches (subfolders, any naming) into one folder as 000.jpeg, 001.jpeg ...
usage: python gather_frames.py <folder with batch subfolders or frames> <dest folder>
Frame numbers come from the file names (element-7.jpeg, element-086.jpeg), so batch order does not matter."""
import glob, os, re, shutil, sys

src, dest = sys.argv[1:3]
os.makedirs(dest, exist_ok=True)
files = [f for f in glob.glob(os.path.join(src, "**", "*.*"), recursive=True) if f.lower().endswith((".jpeg", ".jpg", ".png")) and os.path.dirname(os.path.abspath(f)) != os.path.abspath(dest)]
n = 0
for f in files:
    m = re.search(r"(\d+)\.(jpe?g|png)$", os.path.basename(f), re.I)
    if m:
        shutil.copy(f, os.path.join(dest, f"{int(m.group(1)):03d}.{m.group(2).lower()}")); n += 1
print(f"{n} frames -> {dest}")
