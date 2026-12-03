"""Turn 9 raw photos into the hero's gaze set: assets/gaze/<direction>.webp

Usage:
    python3 tools/make_gaze.py <folder-with-raw-photos> [--zoom 1.0] [--up 0.0]

The folder must hold one photo per direction, named by where the eyes point
*as you see it in the photo* (any image extension):

    center  up  up-right  right  down-right  down  down-left  left  up-left

Every photo gets the same square crop, so shoot them without moving the camera.
  --zoom  >1 crops tighter around the face (e.g. 1.3)
  --up    shifts the crop upward as a fraction of the photo height (e.g. 0.05)

Also writes tools/src/gaze-contact-sheet.jpg so you can check the set in one look.
"""
import sys, os, argparse
from PIL import Image, ImageOps, ImageDraw

NAMES = ['up-left', 'up', 'up-right', 'left', 'center', 'right', 'down-left', 'down', 'down-right']
SIZE = 576  # 2x the ~288px display size

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('--zoom', type=float, default=1.0)
ap.add_argument('--up', type=float, default=0.0)
args = ap.parse_args()

files = {}
for f in os.listdir(args.src):
    stem, ext = os.path.splitext(f)
    if stem.lower() in NAMES and ext.lower() in ('.jpg', '.jpeg', '.png', '.webp', '.heic'):
        files[stem.lower()] = os.path.join(args.src, f)
missing = [n for n in NAMES if n not in files]
if 'center' in missing:
    sys.exit('need at least center.jpg (or .png/.webp)')
if missing:
    print('warning: missing', ', '.join(missing), '- the site will fall back to center for those')

os.makedirs('assets/gaze', exist_ok=True)
out = {}
for name, path in files.items():
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    w, h = im.size
    side = int(min(w, h) / args.zoom)
    cx, cy = w // 2, int(h // 2 - args.up * h)
    left = max(0, min(w - side, cx - side // 2))
    top = max(0, min(h - side, cy - side // 2))
    sq = im.crop((left, top, left + side, top + side)).resize((SIZE, SIZE), Image.LANCZOS)
    sq = ImageOps.autocontrast(sq, cutoff=1)
    sq.save(f'assets/gaze/{name}.webp', quality=82, method=6)
    out[name] = sq
    print('wrote', f'assets/gaze/{name}.webp')

# contact sheet in the same 3x3 layout as the directions
cell = 220
sheet = Image.new('RGB', (cell * 3, cell * 3), (12, 12, 15))
d = ImageDraw.Draw(sheet)
for i, name in enumerate(NAMES):
    x, y = (i % 3) * cell, (i // 3) * cell
    if name in out:
        sheet.paste(out[name].resize((cell - 6, cell - 6)), (x + 3, y + 3))
    d.text((x + 10, y + cell - 22), name, fill=(255, 255, 255))
os.makedirs('tools/src', exist_ok=True)
sheet.save('tools/src/gaze-contact-sheet.jpg', quality=85)
print('wrote tools/src/gaze-contact-sheet.jpg')
