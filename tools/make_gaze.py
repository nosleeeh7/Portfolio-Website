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
ap.add_argument('--anchors', help='JSON {name: [x, y]} — a point on each face (pixels in the original photo) '
                                  'to line the set up on; use for handheld shots')
ap.add_argument('--size', type=int, default=0, help='crop side in original pixels when using --anchors')
ap.add_argument('--eye-level', type=float, default=0.46, help='where the anchor sits vertically in the crop (0-1)')
args = ap.parse_args()
anchors = {}
if args.anchors:
    import json
    anchors = json.load(open(args.anchors))

from PIL import ImageFilter

def crop_padded(im, left, top, side):
    """Crop a square that may run past the photo's edges; fill the overflow with a blurred copy."""
    w, h = im.size
    if left >= 0 and top >= 0 and left + side <= w and top + side <= h:
        return im.crop((left, top, left + side, top + side))
    # fill with the background colour, sampled from the top strip of the photo (usually wall)
    strip = im.crop((0, 0, w, max(8, h // 25))).resize((1, 1), Image.BOX).getpixel((0, 0))
    bg = Image.new('RGB', (side, side), strip)
    canvas = bg.copy()
    canvas.paste(im, (-left, -top))
    # soften the seam between photo and fill
    mask = Image.new('L', (side, side), 0)
    ImageDraw.Draw(mask).rectangle([-left, -top, -left + w - 1, -top + h - 1], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(18))
    return Image.composite(canvas, bg, mask)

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
    if name in anchors:
        side = args.size or int(min(w, h) / args.zoom)
        ax, ay = anchors[name]
        left, top = int(ax - side / 2), int(ay - side * args.eye_level)
        sq = crop_padded(im, left, top, side).resize((SIZE, SIZE), Image.LANCZOS)
    else:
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
