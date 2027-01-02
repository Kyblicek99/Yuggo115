"""Koupelna ve 3. NP: obezdívka vany a obložené okno s oblouky v rozích (#305, #306, #318) a vnitřek skříně nad i pod žehlicím prknem a sušákem (#302). Souřadnice zdrojového modelu v mm."""
import numpy as np, trimesh, shapely.geometry as sg
import detaily as D, dvere as DV, kuchyn as K, sirka
N3 = 8600.; A3, B3 = np.array(sirka.VANA_X), np.array(sirka.VANA_M)      # x ve zdroji a ve scéně (m)
ven = lambda x: np.interp(x, A3 * 1000, B3 * 1000)                      # kam sirka.py bod posune
zpet = lambda x: np.interp(x, B3 * 1000, A3 * 1000)
X0, X1, R = 254., 2162., 158.                                          # líc obkladu u bočních stěn (ve scéně) a poloměr oblouků; mezi nimi je přesně okno
XA, XB = X0 + R, X1 - R; SL = (XB - XA) / 26; RA = 242.5; Y = 9160.; ZF, ZB = 8749., 9745.      # 26 sloupců obkladaček na šířku okna, řada 242,5 mm, odkládací plocha, čelo vany, líc stěny u okna
def _pas(P, U, V):                                                     # rovinný díl: body (x ve scéně, y, z), u ve sloupcích, v v řadách
    P = np.array(P, float); T = P[[[0, 1, 2], [0, 2, 3]]]; T[..., 0] = zpet(T[..., 0]); u = np.stack([np.array(U, float) / 12, np.array(V, float) / 3], -1); D.UVO.append(('int_zelene', T, u[[[0, 1, 2], [0, 2, 3]]]))
u_ = lambda x: (x - XA) / SL
v_ = lambda y: (y - Y) / RA
def _svisle(x0, z0, x1, z1, y0, y1, u0, u1): _pas([[x0, y0, z0], [x1, y0, z1], [x1, y1, z1], [x0, y1, z0]], [u0, u1, u1, u0], [v_(y0), v_(y0), v_(y1), v_(y1)])
def _lezato(x0, x1, y, z0, z1, u0, u1): _pas([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], [u0, u1, u1, u0], [(z0 - ZF) / RA] * 2 + [(z1 - ZF) / RA] * 2)
UH = np.radians([6, 13, 20, 27, 34]); W = (X1 - X0) / 2 / (8 + np.cos(UH).sum() + 3)      # čelo vany: v půlce 8 rovných obkladaček, 5 natočených podle vany a 3 u stěny, všechny celé
def celo():
    """lomená čára čela od stěny ke stěně (x ve scéně, z): uprostřed vystupuje, ke stěnám ustupuje podle vany; každá obkladačka je rovná a láme se jen ve spáře (#318)"""
    p = [((X0 + X1) / 2 + 8 * W, ZF)]
    for a in [*UH, 0, 0, 0]: p.append((p[-1][0] + W * np.cos(a), p[-1][1] + W * np.sin(a)))
    p[-1] = (X1, p[-1][1]); m = [((X0 + X1) / 2 + i * W, ZF) for i in range(-7, 8)]
    return np.array([(X0 + X1 - x, z) for x, z in p[::-1]] + m + p)
def spara(a, b, s=2.2):
    """hrana na kamenický roh: obkladačky seříznuté na 45° se potkají v tenké spáře, bez lišty"""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); M = trimesh.geometry.align_vectors([0, 0, 1], (b - a) / l); M[:3, 3] = (a + b) / 2
    T = np.array(trimesh.creation.box(extents=[s, s, l], transform=M).triangles); T[..., 0] = zpet(T[..., 0]); D.UVO.append(('int_zelene', T, np.zeros((len(T), 3, 2))))
def obezdivka(vana):
    """čelo tvarované podle vany, odkládací plocha s výřezem, stěna u okna a dva stejné oblouky, které navazují tečně na boční stěny i na okno"""
    H = 11099.; ZO = 9929.; YP, YN = 9238., 10796.; C = celo(); K0 = -3
    for i, ((a, za), (b, zb)) in enumerate(zip(C, C[1:])): _svisle(a, za, b, zb, N3, Y, K0 + i, K0 + i + 1); spara((a, Y, za), (b, Y, zb))
    s = np.asarray(trimesh.intersections.mesh_plane(trimesh.Trimesh(vana.reshape(-1, 3), np.arange(len(vana) * 3).reshape(-1, 3), process=False), [0, 1, 0], [0, Y + 6, 0]))[:, :, [0, 2]].reshape(-1, 2); s = np.stack([ven(s[:, 0]), s[:, 1]], 1)
    P = sg.Polygon([*map(tuple, C), (X1, ZB), (X0, ZB)]).difference(sg.MultiPoint(s).convex_hull.buffer(-6)); ZM = ZF + 3 * RA
    def plocha(x, k0, z0, z1):                                           # sloupce desky: vpředu pokračují z čela, vzadu ze stěny u okna; mění se ve spáře v půlce vany
        for k, (a, b) in enumerate(zip(x, x[1:])):
            q = P.intersection(sg.box(a, z0, b, z1))
            for p in (q.geoms if hasattr(q, 'geoms') else [q]):
                if p.area < 1: continue
                v, g = trimesh.creation.triangulate_polygon(p, engine='earcut'); f = v[g]; e, h = f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]; o = e[:, 0] * h[:, 1] - e[:, 1] * h[:, 0]; f[o > 0] = f[o > 0][:, ::-1]
                D.UVO.append(('int_zelene', np.stack([zpet(f[..., 0]), np.full(f.shape[:2], Y), f[..., 1]], -1), np.stack([(k0 + k + (f[..., 0] - a) / (b - a) * (1 if b - a > 50 or not k else (b - a) / SL)) / 12, (f[..., 1] - ZF) / RA / 3], -1)))
    plocha(C[:, 0], K0, ZF - 1, ZM); g = XA + SL * np.arange(-2, 29); plocha(np.concatenate([[XA - 3 * SL], g, [XB + 3 * SL]]), -3, ZM, ZB)
    _svisle(XA, ZB, XB, ZB, Y, YP, 0, 26); _svisle(XA, ZB, XB, ZB, YN, H, 0, 26)
    w = np.linspace(0, np.pi / 2, 13)                                    # oblouk = 4 sloupce, každý ze tří plošek
    for i in range(12):
        (a, b), k = w[i:i + 2], i / 3; q = lambda t: (R - R * np.cos(t), ZB - R + R * np.sin(t)); (xa, za), (xb, zb) = q(a), q(b)
        _svisle(X0 + xa, za, X0 + xb, zb, Y, H, k - 4, k + 1 / 3 - 4); _svisle(X1 - xb, zb, X1 - xa, za, Y, H, 30 - k - 1 / 3, 30 - k)
        spara((X0 + xa, Y, za), (X0 + xb, Y, zb)); spara((X1 - xb, Y, zb), (X1 - xa, Y, za))
    _svisle(XA, ZO, XA, ZB, YP, YN, -3, 0); _svisle(XB, ZB, XB, ZO, YP, YN, 26, 29); _lezato(XA, XB, YP, ZB, ZO, 0, 26); _lezato(XA, XB, YN, ZB, ZO, 0, 26)
    spara((XA, Y, ZB), (XB, Y, ZB)); spara((XA, YP, ZB), (XB, YP, ZB)); spara((XA, YN, ZB), (XB, YN, ZB)); [spara((x, YP, ZB), (x, YN, ZB)) for x in (XA, XB)]
    for x in (X0, X1): spara((x, Y, ZB - R), (x, H, ZB - R)); spara((x, Y, C[0][1]), (x, Y, ZB - R)); spara((x, N3, C[0][1]), (x, Y, C[0][1]))
def pevne_x(T):
    """díl na stěně u vany, který se šířkou domu nesmí zmáčknout"""
    T = T.copy(); T[..., 0] = np.where(T[..., 0] < A3[-1] * 1000, zpet(np.maximum(T[..., 0], 250)), T[..., 0]); return T
# ---------------------------------------------------------------- skříň
S = K.S; bx = lambda m, *q: D.box(m, *q)
def rozprasovac(x, z, y, m, v=250., r=36., hl='int_bila'):
    S(m, x, z, [(0, 0), (r, 0), (r, v * .55), (13, v * .72), (13, v * .80), (0, v * .80)], 18, y); S('int_papir', x, z, [(r + .6, v * .12), (r + .6, v * .46)], 18, y); bx(hl, x - 18, x + 46, y + v * .84, y + v * .98, z - 11, z + 11); S(hl, x, z, [(0, v * .78), (15, v * .78), (15, v * .86), (0, v * .86)], 12, y); D.tyc(hl, [x + 26, y + v * .84, z], [x + 34, y + v * .64, z], 4, 6)
def kanystr(x, z, y, m, vic, v=265., a=95., b=150.):
    D.polstar(m, x, y + v * .42, z, a, v * .84, b, e=.18); S(vic, x, z + b * .24, [(0, 0), (19, 0), (19, 34), (0, 34)], 16, y + v * .82); D.tyc(m, [x, y + v * .80, z - b * .34], [x, y + v * .98, z - b * .20], 9, 8); D.tyc(m, [x, y + v * .98, z - b * .20], [x, y + v * .90, z + b * .10], 9, 8); bx('int_papir', x + a / 2 - 2, x + a / 2 + 1, y + v * .2, y + v * .62, z - b * .34, z + b * .34)
def flakon(x, z, y, m, r=20., v=90., vic='int_med'): S(m, x, z, [(0, 0), (r, 0), (r, v * .68), (r * .4, v * .74), (r * .4, v * .78), (0, v * .78)], 18, y); S(vic, x, z, [(0, v * .77), (r * .55, v * .77), (r * .55, v), (0, v)], 14, y)
def kelimek(x, z, y, m, r=29., v=42., vic='int_mosaz'): S(m, x, z, [(0, 0), (r - 3, 0), (r, 4), (r, v * .62), (0, v * .62)], 22, y); S(vic, x, z, [(0, v * .62), (r + 1, v * .62), (r + 1, v), (0, v)], 22, y)
def tuba(x, z, y, m, v=130., a=44.): D.polstar(m, x, y + 24 + (v - 24) / 2, z, 26, v - 24, a, e=.35); S('int_bila', x, z, [(0, 0), (13, 0), (13, 26), (0, 26)], 14, y)
def davk(x, z, y, m, v=170., r=30.): S(m, x, z, [(0, 0), (r, 0), (r, v * .66), (12, v * .74), (0, v * .74)], 20, y); S('int_cerna', x, z, [(0, v * .73), (13, v * .73), (13, v * .82), (4, v * .82), (4, v * .95), (0, v * .95)], 12, y); bx('int_cerna', x - 6, x + 34, y + v * .94, y + v, z - 6, z + 6)
def uklid():
    """vlevo kbelík s ždímačem a mopem, vpravo poličky s mycími prostředky"""
    y = 9641.; x, z = 405., 6938.; w = 2 * np.pi * np.arange(24) / 24
    S('int_textil_n', x, z, [(0, 6), (112, 0), (118, 6), (138, 262), (146, 266), (146, 274), (134, 274), (114, 12), (0, 12)], 32, y); S('int_bila', x + 30, z, [(92, 262), (98, 276), (90, 276), (56, 196), (0, 190), (0, 184), (58, 190)], 28, y)
    q = [[x, y + 262 + 96 * np.sin(t), z + 146 * np.cos(t)] for t in np.linspace(0, np.pi, 9)]; [D.tyc('int_kov', [x + 118, a[1] - 120 * (i > 0 or 1) * 0 - 60 * np.sin(np.pi * i / 8), a[2]], [x + 118, b[1] - 60 * np.sin(np.pi * (i + 1) / 8), b[2]], 3, 6) for i, (a, b) in enumerate(zip(q, q[1:]))]
    D.tyc('int_hlinik', [x + 20, y + 200, z], [230, 11030, 6868], 11, 14); D.tyc('int_textil_d', [262, 10880, 6880], [229, 11040, 6867], 14, 14)
    for i in range(14): a = i * .45; D.tyc('int_textil_w', [x + 24, y + 236, z], [x + 24 + 46 * np.cos(a), y + 176, z + 46 * np.sin(a)], 6, 6)
    for i, h in enumerate((9930., 10260., 10600.)): bx('int_drevo', 176, 640, h, h + 16, 7082, 7255)
    bx('int_drevo', 176, 640, 9640, 11080, 7080, 7092)
    kanystr(560, 7178, y, 'int_textil_n', 'int_textil_d'); kanystr(430, 7178, y, 'int_ruzova', 'int_bila', 250); kanystr(300, 7178, y, 'int_papir', 'int_oliva', 262)
    for i, (m, hl) in enumerate((('int_sklo_z', 'int_bila'), ('int_textil_n', 'int_cerna'), ('int_zluta', 'int_bila'), ('int_sklo_n', 'int_ruzova'))): rozprasovac(590 - 95 * (i // 2), 7135 + 82 * (i % 2), 9946, m, 250 - 12 * i, 33, hl)
    K.lahev(390, 7140, 9946, 'int_oliva', 34, 240, 'int_bila'); K.lahev(390, 7215, 9946, 'int_bila', 32, 225, 'int_textil_d')
    for i in range(3): D.polstar(('int_zluta', 'int_kuchyn_v', 'int_textil_n')[i], 575, 10276 + 15 + 30 * i, 7172, 110, 30, 76, e=.3)
    K.krabice(430, 7170, 10276, 110, 130, 180, 'int_oliva'); [K.lahev(300, 7135 + 74 * i, 10276, m, 32, 215, 'int_bila') for i, m in enumerate(('int_ruzova', 'int_bila'))]
    for i in range(5): D.polstar(('int_textil_n', 'int_textil_s', 'int_oliva', 'int_vafle', 'int_textil_g')[i], 520, 10616 + 14 + 27 * i, 7172, 200, 27, 142, e=.35)
    K.box(290, 7172, 10616, 190, 150, 150)
def vysavac():
    """sáčkový vysavač na boku skříně, hadice kolem něj, vedle trubka a hubice"""
    y = 8651.; x, z = 415., 7450.
    D.polstar('int_antracit', x, y + 128, z, 400, 176, 268, e=.45); D.polstar('int_textil_v', x + 40, y + 196, z, 250, 70, 214, e=.5); D.polstar('int_cerna', x - 40, y + 66, z, 330, 80, 236, e=.4)
    for s in (-1, 1): D.tyc('int_cerna', [x - 118, y + 78, z + s * 118], [x - 118, y + 78, z + s * 146], 76, 26); D.tyc('int_kov', [x - 118, y + 78, z + s * 146], [x - 118, y + 78, z + s * 148], 44, 22); D.tyc('int_cerna', [x + 128, y + 30, z + s * 60], [x + 128, y + 30, z + s * 82], 29, 18)
    D.tyc('int_cerna', [x - 70, y + 250, z], [x + 90, y + 250, z], 11, 10); [D.tyc('int_cerna', [x + a, y + 226, z], [x + b, y + 250, z], 11, 10) for a, b in ((-92, -70), (112, 90))]
    t = np.linspace(0, 1, 46); q = np.stack([x + 150 * np.cos(2 * np.pi * 1.6 * t + .4) * (1 - .25 * t), y + 330 + 190 * t + 26 * np.sin(7 * t), z + 122 * np.sin(2 * np.pi * 1.6 * t + .4)], 1); q[0] = [x + 186, y + 150, z]; [D.tyc('int_cerna', a, b, 19, 12) for a, b in zip(q, q[1:])]
    p = np.array([560., y + 36, 7800.]); g = np.array([330., y + 770, 7842.]); D.tyc('int_kov', p, g, 17, 16); D.tyc('int_cerna', g - (g - p) * .16, g, 21, 14); D.polstar('int_cerna', 545, y + 20, 7790, 92, 38, 236, 0, e=.35)
    D.tyc('int_kov', [430, y + 30, 7700], [330, y + 660, 7690], 17, 16); bx('int_papir', 200, 330, y, y + 170, 7640, 7780)
def kosmetika():
    """dole líčení, na poličce péče o pleť"""
    y = 9641.; h = 9985.; bx('int_drevo', 176, 640, h, h + 16, 7275, 7925); b = h + 16
    # líčení: průhledné zásuvky s rtěnkami, štětce, paletky, zrcátko
    bx('int_box_p', 250, 470, y, y + 150, 7300, 7520); [bx('int_med', 470, 474, y + 24 + 48 * i, y + 28 + 48 * i, 7390, 7430) for i in range(3)]; [bx('int_box_p', 252, 468, y + 48 * (i + 1), y + 50 + 48 * i, 7302, 7518) for i in range(2)]
    C = ('int_ruzova', 'int_textil_v', 'int_hneda', 'int_kniha2', 'int_textil_c')
    for i in range(12): a, c = 285 + 50 * (i // 3), 7340 + 66 * (i % 3); S('int_cerna', a, c, [(0, 0), (10, 0), (10, 34), (0, 34)], 12, y + 150); S('int_mosaz', a, c, [(0, 34), (8, 34), (8, 48), (0, 48)], 12, y + 150); S(C[i % 5], a, c, [(0, 48), (6, 48), (6, 60), (0, 68)], 10, y + 150)
    for j, (cx, cz) in enumerate(((560, 7345), (560, 7440))):
        S('int_keramika_p', cx, cz, [(0, 0), (36, 0), (38, 96), (34, 96), (32, 8), (0, 6)], 22, y)
        for i in range(7): a = i * .9 + j; e = np.array([cx + 34 * np.cos(a), y + 178 + 12 * (i % 3), cz + 34 * np.sin(a)]); D.tyc('int_mosaz' if i % 2 else 'int_cerna', [cx + 14 * np.cos(a), y + 10, cz + 14 * np.sin(a)], e, 3.6, 7); D.polstar('int_kura' if i % 3 else 'int_ruzova', *e, 20 + 5 * (i % 2), 34, 20 + 5 * (i % 2), e=.9)
    for i, m in enumerate(('int_cerna', 'int_ruzova', 'int_keramika_p')): bx(m, 380, 520, y + 13 * i, y + 13 * i + 12, 7560, 7680 - 8 * i)
    [S(C[i], 410 + 38 * (i % 3), 7590 + 34 * (i // 3), [(0, 0), (13, 0), (13, 1.5), (0, 1.5)], 14, y + 38) for i in range(5)]
    S('int_mosaz', 420, 7800, [(0, 0), (62, 0), (62, 6), (7, 12), (7, 120), (0, 120)], 26, y); T = trimesh.creation.cylinder(radius=88, segment=[[412, y + 206, 7800], [420, y + 206, 7800]], sections=40).triangles; D.add('int_mosaz', T); D.add('int_kov_b', trimesh.creation.cylinder(radius=81, segment=[[419, y + 206, 7800], [422, y + 206, 7800]], sections=40).triangles)
    for i, (m, r, v) in enumerate((('int_sklo_o', 24, 108), ('int_sklo_h', 21, 92), ('int_ruzova', 23, 100), ('int_sklo_z', 20, 84))): flakon(560 - 20 * (i % 2), 7560 + 52 * i, y, m, r, v)
    # péče o pleť
    P = [('int_keramika_b', 1), ('int_sklo_h', 0), ('int_kniha0', 2), ('int_keramika_p', 3), ('int_sklo_z', 0), ('int_bila', 1), ('int_ruzova', 2), ('int_kniha4', 3), ('int_sklo_h', 0), ('int_keramika_b', 3), ('int_oliva', 2), ('int_bila', 1)]
    for i, (m, d) in enumerate(P):
        z = 7322 + 50 * i + (8 if d == 3 else 0); x = 570 - 34 * (i % 2)
        if d == 0: flakon(x, z, b, m, 19, 104, 'int_cerna')
        elif d == 1: davk(x, z, b, m, 172 - 4 * i, 25)
        elif d == 2: tuba(x, z, b, m, 142 - 3 * i)
        else: kelimek(x, z, b, m, 24, 46)
    for i, (m, d) in enumerate((('int_bila', 1), ('int_kniha4', 1), ('int_keramika_p', 3), ('int_sklo_n', 4), ('int_textil_n', 2), ('int_kniha0', 2), ('int_keramika_b', 3), ('int_oliva', 1))):
        z = 7330 + 76 * i; x = 420
        if d == 1: davk(x, z, b, m, 200, 32)
        elif d == 2: tuba(x, z, b, m, 175, 52)
        elif d == 3: kelimek(x, z, b, m, 34, 56); kelimek(x, z, b + 56, m, 30, 44)
        else: S('int_sklo_n', x, z, [(0, 0), (44, 0), (44, 130), (0, 130)], 22, b); D.polstar('int_textil_w', x, b + 60, z, 74, 104, 74, e=.8); S('int_med', x, z, [(0, 130), (46, 130), (46, 144), (0, 144)], 22, b)
    K.box(260, 7480, b, 150, 300, 120, 'int_drevo', 'int_kuchyn_v'); K.box(260, 7790, b, 150, 220, 120, 'int_drevo', 'int_ruzova')
def rucniky():
    import dekorace as DK; y = 10361.
    for i, (z, m) in enumerate(((7395, 'int_vafle'), (7600, 'int_textil_w'), (7805, 'int_vafle'))): DK.rucniky(m, 440, z, y, 190, 330, 5 - i % 2)
    for i in range(6): S('int_papir', 300 + 118 * (i // 3) * 0, 7350 + 118 * (i % 3), [(20, 0), (54, 0), (54, 98), (20, 98), (20, 0)], 22, y + 330 + 100 * (i // 3))
    bx('int_drevo', 176, 640, 10672, 10688, 7275, 7925)
def nad_susickou():
    """skříňka nad pračkou a sušičkou: dole prací prostředky, nahoře ručníky a deky (#328)"""
    h = 10690.
    for q in ((172, 180, 10290, 11090, 6102, 6768), (172, 962, 10284, 10298, 6102, 6768), (172, 962, 11080, 11094, 6102, 6768), (172, 962, 10298, 11080, 6099, 6107), (172, 962, 10298, 11080, 6763, 6771), (190, 900, h, h + 16, 6107, 6763)): bx('int_drevo', *q)
    y = 10298.; kanystr(850, 6190, y, 'int_textil_n', 'int_textil_d', 285, 100, 160); kanystr(850, 6365, y, 'int_ruzova', 'int_bila', 285, 100, 150); K.krabice(860, 6530, y, 100, 140, 210, 'int_oliva'); K.box(830, 6680, y, 150, 120, 130)
    for i, m in enumerate(('int_bila', 'int_zluta', 'int_papir')): K.lahev(690, 6170 + 90 * i, y, m, 36, 250, 'int_textil_d')
    y = h + 16
    for z, L in ((6220, ('int_vafle', 'int_textil_b', 'int_vafle', 'int_textil_g')), (6435, ('int_textil_g', 'int_textil_g', 'int_textil_b')), (6650, ('int_vafle', 'int_textil_k', 'int_textil_b', 'int_vafle'))): [D.polstar(m, 700, y + 32 + 58 * i, z, 360, 60, 195, e=.28) for i, m in enumerate(L)]
CELA = {}
def skrin():
    """otevírací dvířka: pod prknem robot, nad ním úklid, pod sušákem vysavač, nad ním kosmetika, úplně nahoře ručníky"""
    B = lambda *q: trimesh.creation.box(bounds=[[q[0], q[2], q[4]], [q[1], q[3], q[5]]]).triangles; F = CELA; f = 681.
    for n, T, z0, z1, y0, y1, pant, fn in (('Robotický vysavač', F['robot'], 6775, 7264, 8645, 9409, 6775, None), ('Úklid', B(666, f, 9631, 11098, 6775, 7264), 6775, 7264, 9631, 11098, 6775, uklid), ('Vysavač', F['vysavac'], 7266, 7945, 8645, 9489, 7945, vysavac),
                                          ('Kosmetika', F['kosmetika'], 7266, 7945, 9631, 10349, 7945, kosmetika), ('Ručníky', B(666, f, 10351, 11098, 7266, 7945), 7266, 7945, 10351, 11098, 7945, rucniky)):
        o = None
        if fn:
            with K.sber() as o: fn()
        else:
            with K.sber() as o: bx('int_drevo', 176, 640, 9215, 9231, 6795, 7255); [K.krabice(300 + 150 * i, 7025, 9231, 110, 300, 120 + 20 * i, m) for i, m in enumerate(('int_kniha0', 'int_kuchyn_v', 'int_oliva'))]      # nad dokem sáčky a náhradní kartáče
        K.dvirka(n, T, 'int_drevo', 1, y0, y1, z0, z1, pant, uvnitr=o, x=f, uhel=1.60 if pant > 7000 else 1.55)      # dvojice se otevírá od středu, pravé křídlo se opře před bok věže (#401)
    with K.sber() as o: nad_susickou()
    K.dvirka('Skříňka nad sušičkou', B(966, 981, 10282, 11097, 6098, 6772), 'int_drevo', 1, 10282, 11097, 6098, 6772, 6098, uvnitr=o, x=981., uhel=1.54)      # plné čelo nad věží LG se otevírá ke zdi (#328, #402)
    D.add('int_drevo', np.concatenate([B(167, 175, 8650, 11080, 6795, 7925)]))                                       # záda skříně
