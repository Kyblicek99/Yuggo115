"""Řez po patrech: z úseků stěn (rez.mjs) spočítá, kde je v dané výšce plné zdivo. Od místností a zvenku se plocha zaplaví, co zbyde, je stěna.
Spuštění: node rez.mjs ../../modely/dum_detail.glb ../../modely/interier.glb rez.json; python3 rez.py rez.json ../../modely/rez.png"""
import json, re, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D = json.load(open(sys.argv[1])); X0, Z0, X1, Z1, K = -.35, -1.6, 8.85, 10.5, .01; W, H = round((X1 - X0) / K), round((Z1 - Z0) / K)
ST = re.compile(r'^(ostatni|omitka|rimsa|klempir|sloup_zb|okno_ram|vrata|plech|dup_.*|int_(omitka|sklep_z|stena_.|stuk|zelene|kremove|travertin|obklad.*|okno|beton|strop))$')
MIST = {k: [] for k in 'SABCD'}
for k, m in json.load(open('../../modely/topeni.json'))['mistnosti'].items(): MIST[k[0]] += [((a + c) / 2, (b + d) / 2) for a, b, c, d in m['r']]
MIST['S'] += [(6.5, 2), (6.5, 7), (1.2, 3.6), (1.7, 1.5), (1.2, .0)]
for k in 'AB': MIST[k] += [(1.2, 1.5), (3.1, 2)]
MIST['C'] += [(1.0, .4), (1.9, 1.5), (.7, 1.8)]; MIST['D'] += [(1.2, 1.5)]
O = []
for k in 'SABCD':
    im = Image.new('L', (W * 2, H * 2)); d = ImageDraw.Draw(im)
    for m, s in D['R'][k].items():
        if ST.match(m):
            for a, b, c, e in zip(*[iter(s)] * 4): d.line([((a - X0) / K * 2, (b - Z0) / K * 2), ((c - X0) / K * 2, (e - Z0) / K * 2)], fill=255, width=2)
    lin = np.asarray(im) > 0; lab, n = nd.label(~lin); volno = {lab[2, 2]} | {lab[int((z - Z0) / K * 2), int((x - X0) / K * 2)] for x, z in MIST[k]}
    v = nd.sum(np.ones_like(lab), lab, range(n + 1)) * K * K / 4; plne = ~np.isin(lab, list(volno))
    plne = nd.binary_opening(plne, iterations=3)                                                      # samotné čáry (podlahy, rámy) zmizí, stěny od 5 cm zůstanou
    print(k, 'zdivo', round(plne.sum() * K * K / 4, 1), 'm2'); O.append(Image.fromarray((plne * 255).astype('u1')).resize((W, H), Image.BOX))
o = Image.new('L', (W, H * 5)); [o.paste(i, (0, j * H)) for j, i in enumerate(O)]; o.save(sys.argv[2], optimize=True)
