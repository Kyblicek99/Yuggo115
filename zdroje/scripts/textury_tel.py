# Menší textury pro telefon: modely/textury -> modely/textury_tel (stejná jména).
# Dům a zahrada (klíče h…) nejvýš 1024 px, okolí (klíče c…) nejvýš 512 px, normály a drsnost poloviční. Spustit po každé změně textur v lod.json.
import json, os
from PIL import Image
K = os.path.join(os.path.dirname(__file__), '..', '..', 'modely')
cil = os.path.join(K, 'textury_tel'); os.makedirs(cil, exist_ok=True); chci = {}
for k, sl in json.load(open(os.path.join(K, 'lod.json')))['mats'].items():
    for s, f in sl.items():
        v = (1024 if k[0] == 'h' else 512) // (1 if s == 'map' else 2); chci[f] = max(v, chci.get(f, 0))
for f in os.listdir(cil):
    if 'textury/' + f not in chci: os.remove(os.path.join(cil, f))
b = 0
for f, v in chci.items():
    im = Image.open(os.path.join(K, f)); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') and 'transparency' in im.info or im.mode == 'RGBA' else 'RGB'); m = max(im.size)
    if m > v: im = im.resize((max(1, im.width * v // m), max(1, im.height * v // m)), Image.LANCZOS)
    o = os.path.join(cil, os.path.basename(f)); im.save(o, 'WEBP', quality=86, method=6); b += os.path.getsize(o)
print(len(chci), 'textur', round(b / 1e6, 1), 'MB')
