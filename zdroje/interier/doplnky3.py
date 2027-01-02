"""Další vybavení bytu č. 3: věž LG v koupelně (#282), křídla výsuvného sušáku (#281), věšáková stěna s bundami v chodbě (#285) a varianty konferenčního stolku (#283).
Rozměry v mm v souřadnicích modelu (z = z scény + 300)."""
import numpy as np, trimesh
import detaily as D, dvere as DV, kuchyn as K, vybaveni as V
N3 = 8600.
VAR = {}                                                               # varianty stolku: číslo -> {materiál: trojúhelníky}
A = lambda n: np.linspace(0, 2 * np.pi, n + 1)[:-1]
def osa_x(m, y, z, P, n=40, viko=(False, False)):
    """rotační těleso kolem vodorovné osy x; P = [(x, poloměr)]"""
    a = A(n); T = V.plast(np.array([np.stack([np.full(n, x), y + r * np.cos(a), z + r * np.sin(a)], 1) for x, r in P]), viko); D.add(m, T[:, ::-1] if P[-1][0] < P[0][0] else T)
def pismo(m, x, y, z, v, text='LG'):
    """prostý nápis z rovných tahů, čte se při pohledu směrem −x (doprava = −z)"""
    t, s = v * .19, v * .62; b = lambda u0, u1, h0, h1: D.box(m, x, x + 1.2, y + h0, y + h1, z - u1, z - u0); o = 0
    for c in text:
        if c == 'L': b(o, o + t, 0, v); b(o, o + s, 0, t)
        if c == 'G': b(o, o + t, 0, v); b(o, o + s, 0, t); b(o, o + s, v - t, v); b(o + s - t, o + s, 0, v * .5); b(o + s * .45, o + s, v * .5 - t, v * .5)
        o += s + v * .22
def celni_deska(m, x, y0, y1, z0, z1, yc, zc, r, tl=18, n=48):
    """přední plech s kruhovým otvorem"""
    a = A(n); c, s = np.cos(a), np.sin(a); k = np.minimum(np.where(c > 0, y1 - yc, yc - y0) / np.maximum(np.abs(c), 1e-6), np.where(s > 0, z1 - zc, zc - z0) / np.maximum(np.abs(s), 1e-6)); P = lambda R, xx: np.stack([np.full(n, xx), yc + R * c, zc + R * s], 1)
    for q in ((y0, z0), (y0, z1), (y1, z0), (y1, z1)): i = np.argmin(np.abs(np.angle(np.exp(1j * (a - np.arctan2(q[1] - zc, q[0] - yc)))))); k[i] = np.hypot(q[0] - yc, q[1] - zc); c[i], s[i] = (q[0] - yc) / k[i], (q[1] - zc) / k[i]
    D.add(m, V.plast(np.array([P(r, x - tl), P(r, x), P(k, x)])))
def pracka():
    x0, x1, z0, z1, zc = 302., 978., 6147., 6743., 6445.; m = 'int_pracka'
    for i, (y, n) in enumerate(((8600., 'Pračka'), (9426., 'Sušička'))):
        h = 822.; y1 = y + h; yc = y + 400; r = 208.; panel = y1 - 118
        D.box(m, x0, x1 - 18, y + 14, y1, z0, z0 + 5); D.box(m, x0, x1 - 18, y + 14, y1, z1 - 5, z1); D.box(m, x0, x1 - 18, y1 - 5, y1, z0, z1); D.box(m, x0, x1 - 18, y + 14, y + 19, z0, z1)
        [D.soust('int_cerna', a, b, [(0, 0), (22, 0), (22, 16), (0, 16)], 12, y - 2) for a in (x0 + 60, x1 - 80) for b in (z0 + 50, z1 - 50)]
        celni_deska(m, x1, y + 96, panel - 3, z0, z1, yc, zc, r + 18); D.box(m, x1 - 18, x1, y + 14, y + 93, z0, z1)      # čelo s otvorem a soklová lišta
        if i: [D.box('int_antracit', x1, x1 + .8, y + 40 + j * 9, y + 44 + j * 9, zc - 190, zc + 190) for j in range(4)]                     # sušička: mřížka výměníku
        else: D.box('int_antracit', x1, x1 + .8, y + 30, y + 78, z0 + 60, z0 + 61.5); D.box('int_antracit', x1, x1 + .8, y + 30, y + 31.5, z0 + 60, z0 + 190); D.box('int_antracit', x1, x1 + .8, y + 78, y + 79.5, z0 + 60, z0 + 190); D.box('int_antracit', x1, x1 + .8, y + 30, y + 79.5, z0 + 190, z0 + 191.5)      # servisní dvířka filtru
        # ovládací panel: vlevo zásuvka na prášek nebo nádržka na vodu, uprostřed volič, vpravo displej
        D.box(m, x1 - 18, x1 + 2, panel, y1, z0, z1); D.box('int_sklo_c', x1 + 2, x1 + 3.4, panel + 22, y1 - 22, z0 + 26, zc - 52)
        D.box('int_antracit', x1 + 2, x1 + 2.6, panel + 12, y1 - 12, zc + 96, zc + 97.4); pismo('int_antracit', x1 + 2, y1 - 44, z1 - 34, 20); D.box(m, x1 + 2, x1 + 9, panel + 14, panel + 34, zc + 104, z1 - 16)
        osa_x('int_hlinik', panel + 59, zc + 14, [(x1 + 2, 41), (x1 + 10, 41), (x1 + 12, 38), (x1 + 28, 35), (x1 + 31, 32)], 40, (False, True)); osa_x('int_sklo_c', panel + 59, zc + 14, [(x1 + 31, 27), (x1 + 31.8, 27)], 32, (False, True)); D.box('int_displej', x1 + 31.8, x1 + 32.4, panel + 76, panel + 84, zc + 12.5, zc + 15.5)
        for k in range(18): t = k * np.pi / 9; D.tyc('int_popis', [x1 + 2, panel + 59 + 48 * np.cos(t), zc + 14 + 48 * np.sin(t)], [x1 + 2.8, panel + 59 + 48 * np.cos(t), zc + 14 + 48 * np.sin(t)], 1.4, 6)
        cas = ('1:28', '2:45')[i]; u = zc - 78                                               # displej: čas do konce a tlačítka
        SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '4': 'fgbc', '5': 'afgcd', '8': 'abcdefg'}
        for c in cas:
            if c == ':': [D.box('int_displej', x1 + 3.4, x1 + 3.8, panel + 50 + q, panel + 53 + q, u - 3, u) for q in (0, 12)]; u -= 9; continue
            w, v, t = 13., 26., 2.4; yb = panel + 46
            for g in SEG[c]: q = dict(a=(0, w, v - t, v), b=(w - t, w, v / 2, v), c=(w - t, w, 0, v / 2), d=(0, w, 0, t), e=(0, t, 0, v / 2), f=(0, t, v / 2, v), g=(0, w, v / 2 - t / 2, v / 2 + t / 2))[g]; D.box('int_displej', x1 + 3.4, x1 + 3.8, yb + q[2], yb + q[3], u - q[1], u - q[0])
            u -= w + 5
        for k in range(6): D.box('int_popis', x1 + 3.4, x1 + 3.8, panel + 34, panel + 36, z0 + 40 + k * 26, z0 + 54 + k * 26); osa_x('int_popis', panel + 78, z0 + 47 + k * 14, [(x1 + 3.4, 2.6), (x1 + 3.8, 2.6)], 10, (False, True))
        with K.sber() as o:                                                                   # buben: nerez s unašeči, prádlo
            osa_x('int_gumove', yc, zc, [(x1 - 2, r + 17), (x1 - 40, r + 2), (x1 - 70, r - 18), (x1 - 74, r + 8)]); osa_x('int_nerez', yc, zc, [(x1 - 74, 248), (x0 + 90, 248), (x0 + 60, 200), (x0 + 60, .1)], 48)
            for k in range(3): t = k * 2 * np.pi / 3 + .5; c, s = np.cos(t), np.sin(t); D.tyc('int_hlinik', [x0 + 110, yc + 236 * c, zc + 236 * s], [x1 - 110, yc + 236 * c, zc + 236 * s], 22, 10)
            R = np.random.default_rng(5 + i)
            for k in range(11): D.polstar(('int_textil_b', 'int_textil_n', 'int_textil_g', 'int_ruzova', 'int_oliva')[k % 5], x0 + 170 + 92 * (k % 5) + R.uniform(-20, 20), yc - 185 + 42 * (k // 5) + R.uniform(-10, 14), zc + R.uniform(-90, 90), 190, 74, 200, R.uniform(0, 180), R.uniform(-14, 14), .8)
        with K.sber() as d:                                                                   # kulatá dvířka: rám, tmavé vypouklé sklo, madlo vlevo opačně než panty
            osa_x('int_antracit', yc, zc, [(x1 + 3, r + 24), (x1 + 26, r + 30), (x1 + 40, r + 22), (x1 + 44, r - 2), (x1 + 38, r - 22)], 56); osa_x('int_hlinik', yc, zc, [(x1 + 40.5, r + 21), (x1 + 45, r + 14), (x1 + 44.5, r)], 56)
            osa_x('int_sklo_c', yc, zc, [(x1 + 38, r - 22), (x1 + 50, r - 60), (x1 + 56, r - 120), (x1 + 58, .1)], 56); osa_x('int_sklo_t', yc, zc, [(x1 + 3, r + 24), (x1 + 2, r - 14), (x1 - 60, r - 44), (x1 - 88, r - 90), (x1 - 92, .1)], 48)
            D.box('int_hlinik', x1 + 34, x1 + 50, yc - 62, yc + 62, zc - r - 26, zc - r - 8)
        K.dvirka(n, d, None, 1, yc - r - 30, yc + r + 30, zc - r - 30, zc + r + 30, zc + r + 30, None, o, x1 + 4, 2.1)
def susak():
    """výsuvný sušák: po vysunutí se na každou stranu rozloží jedno křídlo, mírně šikmo vzhůru (#281)"""
    z0, z1 = 7284., 7916.; ty = lambda p, q, r: trimesh.creation.cylinder(radius=r, segment=[p, q], sections=10).triangles; y = 9566.; xa, xb = 236., 646.; sir = 306.
    bx = lambda *q: trimesh.creation.box(bounds=[[q[0], q[2], q[4]], [q[1], q[3], q[5]]]).triangles
    S = {'int_drevo': V.CELA['susak'], 'int_kov': np.concatenate([bx(186, 660, 9524, 9552, z, z + 12) for z in (z0, z1 - 12)] + [bx(648, 660, 9524, 9552, z0, z1)] + [ty([x, 9546, z0 + 6], [x, 9546, z1 - 6], 4.5) for x in np.arange(196, 640, 40.)])}
    D.add('int_kov', np.concatenate([bx(180, 650, 9512, 9522, z, z + 14) for z in (z0 - 6, z1 - 8)])); i = len(DV.D)
    zav = next(j for j, d in enumerate(DV.D) if d['n'] == 'Žehlicí prkno')
    L = [({k: v for k, v in S.items()}, {})]
    for zz, sm in ((z0 + 6, 1), (z1 - 6, -1)):
        e = zz + sm * sir; T = np.concatenate([ty([xa, y, zz], [xa, y, e], 6), ty([xb, y, zz], [xb, y, e], 6), ty([xa, y, zz], [xb, y, zz], 6), ty([xa, y, e], [xb, y, e], 6)] + [ty([x, y, zz], [x, y, e], 3.6) for x in np.linspace(xa, xb, 11)[1:-1]])
        L.append(({'int_kov': T}, dict(preklop=[zz / 1000 - .3, y / 1000, -sm * np.radians(160), .5, 1, 'x'])))
    for c, k in L:
        d = DV.pridej('Sušák', None, None, None, 0, c, posun=[.44, 0, 0]); d.update(sl=['Rozložit', 'Složit'], maly=1, cas=2.2, faze=[0, .5], par=[j for j in range(i, i + 3) if j != len(DV.D) - 1], nebo=[zav], **k)
    for j in range(zav, zav + 3): DV.D[j]['nebo'] = [i]                # prkno a sušák by se vysunuté srazily
# ---------------------------------------------------------------- chodba: věšáková stěna
def bunda(x, y, delka, mat, w=205., kapuce=True, prosiv=0, zip_='int_kov', rukav=590, s0=0., zed=4568.):
    """bunda pověšená za poutko: ramena spadlá, tělo se záhyby, rukávy volně podél těla; záda ke zdi, směr do chodby = −z"""
    q = A(34); H = np.concatenate([[0, 14, 34, 70, 120, 190], np.linspace(260, delka, 8)]); P = []
    if prosiv: k = (np.arange(int(delka / prosiv) + 1)[:, None] + [0, .07, .15, .28, .5, .72, .85, .93]).ravel() * prosiv; H = np.concatenate([H[:6], k[(k > 200) & (k < delka - 6)], [delka]])   # řádky u každého prošití, jinak je obrys z boku zubatý
    for h in H:
        t = h / delka; hw = np.interp(h, [0, 14, 34, 70, 120, 190, 400, delka], [46, 62, 74, .62 * w, .84 * w, .96 * w, w, 1.07 * w]); hd = np.interp(h, [0, 34, 120, 300, delka], [26, 40, 56, 70, 76]) * (1.14 if prosiv else 1); hd *= 1 - .16 * (np.cos(np.pi * h / prosiv) ** 8) if prosiv else 1
        f = 1 + min(1, h / 300) * (.05 if prosiv else .12) * np.sin(6 * q + s0 + h * .003) + .03 * np.sin(11 * q + h * .006 + s0); c, s = np.cos(q), np.sin(q)
        P.append(np.stack([x + hw * np.sign(c) * np.abs(c) ** .9 * (1 + .3 * (f - 1)), np.full(34, y - h) + (3 * np.sin(3 * q + s0) if h > delka - 2 else 0), zed - hd - hd * np.sign(s) * np.abs(s) ** .85 * f], 1))
    D.add(mat, V.plast(np.array(P), (False, True))); D.add('int_textil_g', V.plast(np.array([P[0], P[0] - [0, 34, 0]]), (False, True)))
    b = A(16)
    for e in (-1, 1):
        R = []
        for h, o, rr in [(74, .60 * w, 40), (110, .84 * w, 54), (170, .98 * w, 60)] + [(170 + k * (rukav - 170) / 9, (1.03 + .02 * k / 9) * w + 6 * np.sin(k * .9 + s0), 59 - 1.7 * k) for k in range(1, 10)] + [(rukav + 4, 1.04 * w, 36)]: v = rr * (1 + .06 * np.sin(h * .045 + s0) + (-.13 * (np.cos(np.pi * h / prosiv) ** 8) if prosiv else 0)); R.append(np.stack([x + e * o + v * .82 * np.cos(b), y - h + 0 * b, zed - 72 - .05 * h * .3 - v * np.sin(b)], 1))
        R = np.array(R); D.add(mat, V.plast(R if e < 0 else R, (True, True)))
    R = np.array(P); p = np.sin(q) >= -1e-9                             # zip a kapsy kopírují povrch, u prošívané bundy by se rovná destička zařezávala do záhybů
    def pasek(m, xs, h0, h1, s=3.):
        zc = [np.interp(xs, r[p, 0][::-1], r[p, 2][::-1]) for r in R]; h = np.unique(np.concatenate([[h0, h1], H[(H > h0) & (H < h1)]])); z = np.interp(h, H, zc)
        D.add(m, V.plast(np.array([[[xs + s, y - a, c - 3], [xs - s, y - a, c - 3], [xs - s, y - a, c + 4], [xs + s, y - a, c + 4]] for a, c in zip(h, z)]), (True, True)))
    pasek(zip_, x, 60, delka - 12); [pasek('int_cerna', x + e * 92, delka * .74 - 130, delka * .74) for e in (-1, 1)]
    if kapuce: k = A(26); D.add(mat, V.plast(np.array([np.stack([x + a * np.cos(k), y - h + 14 * np.sin(k), zed - 74 - c - d * np.sin(k)], 1) for h, a, d, c in ((-26, 62, 26, 0), (-14, 92, 44, 0), (20, 112, 56, 6), (70, 108, 54, 22), (118, 74, 34, 36), (134, 20, 10, 40))]), (True, True)))
    D.tyc(mat, [x, y - 4, zed - 30], [x, y + 26, zed - 26], 3, 6)
def bota(x, y, z, m, kot=0., pod='int_papir', L=268.):
    """bota špičkou ven (−z)"""
    q = A(18); P = []
    for t, w, h in ((0, 26, 62), (.06, 36, 98), (.2, 38, 104 + kot), (.36, 38, 98 + kot * .8), (.5, 41, 78), (.68, 47, 58), (.85, 44, 50), (.96, 30, 42), (1, 12, 32)): P.append(np.stack([x + w * np.cos(q), y + 20 + h / 2 + h / 2 * np.sin(q), np.full(18, z - t * L)], 1))
    D.add(m, V.plast(np.array(P), (True, True))[:, ::-1]); a = A(24); D.add(pod, V.plast(np.array([np.stack([x + (48 - 8 * (np.sin(a) > 0) * np.sin(a)) * np.cos(a), np.full(24, y + h), z - L / 2 + (L / 2 + 8) * np.sin(a)], 1) for h in (0, 24)]), (True, True)))
def chodba():
    x0, x1, w, y0 = 1180., 2126., 4598., 9100.; m = 'int_drevo'
    # sedák a opěradlo ze tří polstrovaných dílů
    D.polstar('int_textil_k', (x0 + x1) / 2, y0 + 26, 4452, x1 - x0 - 8, 62, 268, 0, 0, .22)
    for i in range(4): s = (x1 - x0) / 4; D.polstar('int_textil_k', x0 + (i + .5) * s, y0 + 262, w - 26, s - 5, 400, 56, 0, 0, .24)
    # dubové lamely na tmavém podkladu a police nad nimi
    a, b = y0 + 470, y0 + 1560; D.box('int_cerna', x0, x1, a, b, w - 6, w); n = 27; s = (x1 - x0) / n
    for i in range(n): D.box('int_dub_m', x0 + i * s + 4, x0 + (i + 1) * s - 4, a, b, w - 26, w - 5)
    D.deska(m, x0, x1, b, b + 24, w - 262, w, 0); [D.box('int_cerna', q, q + 8, b - 150, b, w - 28, w - 20) for q in (x0 + 90, x1 - 98)]; [D.tyc('int_cerna', [q + 4, b - 146, w - 26], [q + 4, b, w - 200], 4, 8) for q in (x0 + 90, x1 - 98)]
    D.box('int_svetlo', x0 + 60, x1 - 60, b - 5, b - 1, w - 60, w - 48)
    # lišta s háčky
    yh = b - 215; D.deska(m, x0, x1, yh - 45, yh + 45, w - 44, w - 26, 0); H = [x0 + 118 + i * (x1 - x0 - 236) / 4 for i in range(5)]
    for x in H: D.tyc('int_cerna', [x, yh, w - 44], [x, yh, w - 50], 17, 18); D.tyc('int_cerna', [x, yh, w - 48], [x, yh - 6, w - 88], 7, 10); D.tyc('int_cerna', [x, yh - 6, w - 88], [x, yh + 20, w - 96], 7, 10)
    z = w - 60; bunda(H[0] + 6, yh - 14, 860, 'int_oliva_h', 172, True, 0, 'int_med', 560, .4, z); bunda(H[1] + 16, yh - 14, 660, 'int_textil_m', 176, True, 62, 'int_kov', 540, 1.7, z - 26); bunda(H[2] + 22, yh - 14, 980, 'int_textil_c', 168, False, 0, 'int_kniha5', 570, 2.6, z); bunda(H[3] + 24, yh - 14, 520, 'int_ruzova', 140, True, 52, 'int_bila', 430, 3.9, z - 10)
    # šála a taška na posledním háčku
    x = H[4] + 12
    for o, l, t in ((-34, 700, 0), (30, 560, 1)): q = A(14); D.add('int_vafle', V.plast(np.array([np.stack([x + o * min(1, h / 90) + (30 + h * .012) * np.cos(q), yh - 2 - h + 0 * q, z - 34 - (15 + 5 * np.sin(h * .02 + t)) * np.sin(q)], 1) for h in np.linspace(0, l, 12)]), (True, True)))
    # police: košík, čepice, kniha; botník: boty; deštník v rohu
    y = b + 24; import dekorace as DK; DK.kos(x0 + 190, w - 135, y, 300, 220, 170); DK.kos(x0 + 520, w - 135, y, 300, 220, 170)
    K.S('int_textil_g', x0 + 800, w - 130, [(0, 0), (104, 0), (108, 14), (106, 40), (98, 44), (92, 84), (60, 122), (0, 136)], 26, y); K.koule('int_textil_b', x0 + 800, y + 158, w - 130, 30)
    for x, mm, k, pod in ((1352, 'int_bila', 0, 'int_papir'), (1448, 'int_bila', 0, 'int_papir'), (1640, 'int_kuze_h', 70, 'int_cerna'), (1738, 'int_kuze_h', 70, 'int_cerna'), (1868, 'int_textil_d', 0, 'int_bila'), (1960, 'int_textil_d', 0, 'int_bila')): bota(x, 8636., 4572., mm, k, pod, 250.)
    return yh
# ---------------------------------------------------------------- konferenční stolek
def stolky():
    """šest variant konferenčního stolku (#283); v prohlížeči je vidět jen vybraná"""
    import dekorace as DK
    x, z, y = 5520., 4900., N3 + 12; S = K.S; T = lambda m, a, b, r, n=10: D.tyc(m, a, b, r, n)
    def dekor(x, z, y, vaz=True):
        if vaz: D.vaza(x - 90, y, z - 40, 170, 70, 260, 7)
        ys = DK.stoh(x + 130, z + 60, y, 2, 210, 150, 14, (0, 4)); DK.miska('int_keramika_p', x + 125, z + 60, ys, 58, 34); DK.svicka(x + 30, z - 190, y, 34, 66)
    def valec_(): S('int_travertin', x, z, [(0, 0), (360, 0), (360, 30), (385, 34), (385, 372), (376, 385), (0, 385)], 48, y - 2); dekor(x, z, y + 383)
    def dva():
        S('int_mramor', x - 120, z + 90, [(0, 0), (330, 0), (336, 5), (336, 17), (330, 22), (0, 22)], 56, y + 378); [T('int_mosaz', [x - 120 + 250 * np.cos(t), y, z + 90 + 250 * np.sin(t)], [x - 120 + 250 * np.cos(t), y + 378, z + 90 + 250 * np.sin(t)], 11, 14) for t in (.5, 2.1, 3.67, 5.24)]; q = A(40); [T('int_mosaz', [x - 120 + 250 * np.cos(a), y + 10, z + 90 + 250 * np.sin(a)], [x - 120 + 250 * np.cos(b), y + 10, z + 90 + 250 * np.sin(b)], 8, 8) for a, b in zip(q, np.roll(q, -1))]
        S('int_dub', x + 230, z - 210, [(0, 0), (250, 0), (256, 6), (256, 24), (250, 30), (0, 30)], 48, y + 280); S('int_dub', x + 230, z - 210, [(0, 0), (150, 0), (150, 12), (46, 30), (46, 280), (0, 280)], 36, y); D.vaza(x - 220, y + 400, z + 60, 170, 70, 260, 7); ys = DK.stoh(x - 20, z + 170, y + 400, 2, 210, 150, 14, (0, 4)); DK.svicka(x - 20, z + 170, ys, 34, 66); DK.miska('int_keramika_p', x + 240, z - 210, y + 310, 80, 44)
    def ovalny():
        q = A(56); e = lambda a, b, h: np.stack([x + a * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .8, np.full(56, y + h), z + b * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .8], 1); D.add('int_dub', V.plast(np.array([e(560, 300, 366), e(576, 316, 374), e(576, 316, 392), e(568, 308, 400)]), (True, True))); D.add('int_dub', V.plast(np.array([e(470, 220, 150), e(476, 226, 156), e(470, 220, 168)]), (True, True)))
        for a in (-1, 1):
            for b in (-1, 1): T('int_dub', [x + a * 430, y, z + b * 205], [x + a * 400, y + 370, z + b * 190], 20, 16)
        dekor(x, z - 10, y + 400); DK.stoh(x - 200, z, y + 168, 3, 260, 190, -8, (4, 2, 0)); DK.kos(x + 190, z, y + 168, 270, 210, 100)
    def sklo():
        for h, m in ((388, 'int_sklo_n'), (120, 'int_sklo_t2')): D.box(m, x - 480, x + 480, y + h, y + h + 10, z - 280, z + 280)
        for a in (-1, 1):
            for b in (-1, 1): D.box('int_bronz_s', x + a * 480 - 11, x + a * 480 + 11, y, y + 388, z + b * 280 - 11, z + b * 280 + 11)
            for h in (108, 368): D.box('int_bronz_s', x + a * 480 - 10, x + a * 480 + 10, y + h, y + h + 20, z - 280, z + 280); D.box('int_bronz_s', x - 480, x + 480, y + h, y + h + 20, z + a * 280 - 10, z + a * 280 + 10)
        dekor(x, z, y + 398); DK.stoh(x - 230, z, y + 130, 4, 280, 210, 6, (0, 4, 1, 0))
    def zasuvky():
        D.box('int_dub', x - 500, x + 500, y + 60, y + 350, z - 300, z + 300); D.box('int_travertin_m', x - 512, x + 512, y + 350, y + 374, z - 312, z + 312); D.box('int_cerna', x - 460, x + 460, y, y + 60, z - 260, z + 260)
        for s in (-1, 1): [D.box('int_dub', x - 490 + i * 330, x - 490 + i * 330 + 320, y + 72, y + 340, z + s * 300 - 14, z + s * 300 + 14) for i in range(3)]; [D.box('int_mosaz', x - 390 + i * 330, x - 270 + i * 330, y + 300, y + 308, z + s * 314 - 8, z + s * 314 + 8) for i in range(3)]
        dekor(x, z, y + 374)
    def taburet():
        D.polstar('int_textil_k', x, y + 215, z, 840, 330, 840, 0, 0, .3); [S('int_drevo_t', x + a * 290, z + b * 290, [(0, 0), (20, 0), (26, 62), (0, 62)], 14, y) for a in (-1, 1) for b in (-1, 1)]
        D.box('int_dub', x - 250, x + 250, y + 378, y + 392, z - 180, z + 180); [D.box('int_dub', x - 250, x + 250, y + 392, y + 420, z + a * 175 - 6, z + a * 175 + 6) for a in (-1, 1)]; [D.box('int_dub', x + a * 246 - 6, x + a * 246 + 6, y + 392, y + 420, z - 180, z + 180) for a in (-1, 1)]; D.vaza(x - 130, y + 392, z - 40, 170, 70, 260, 7); ys = DK.stoh(x + 90, z + 40, y + 392, 2, 210, 150, 14, (0, 4)); DK.svicka(x + 90, z + 40, ys, 34, 66)
    for i, f in enumerate((valec_, dva, ovalny, sklo, zasuvky, taburet)):
        n = len(D.UVO), len(D.OBR)
        with K.sber() as o: f()
        for m, t, u in D.UVO[n[0]:]: o[m] = np.concatenate([o.get(m, np.zeros((0, 3, 3))), t])
        del D.UVO[n[0]:]; del D.OBR[n[1]:]; VAR[i] = o
def vse(): pracka(); susak(); print('věšáková stěna, háčky', chodba()); stolky()
