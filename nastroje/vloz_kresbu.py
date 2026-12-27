# Vloží kresbu do úvodní obrazovky: python3 nastroje/vloz_kresbu.py vystup.png   (potřebuje Pillow)
import sys, io, re, base64
from PIL import Image
i = Image.open(sys.argv[1]).convert("RGB").crop((20, 60, 2380, 2480)); b = io.BytesIO()
i.resize((round(1200 * i.width / i.height), 1200), Image.LANCZOS).save(b, "WEBP", quality=68, method=6)
s = open("index.html", encoding="utf8").read()
s, n = re.subn(r'(<div id="load">.{0,60}?<img )[^>]*>', lambda m: m[1] + 'width="1170" height="1200" alt="Kreslený pohled na dům z ulice" src="data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode() + '">', s, count=1, flags=re.S)
assert n == 1; open("index.html", "w", encoding="utf8").write(s); print("kB", len(b.getvalue()) // 1024)
