"""Knihovna v obýváku: čtyři poklopy v odkládací desce se otevírají do přihrádek pod ní (#307). U televize stojí Nintendo Switch 2 v dokovací stanici (#308). Souřadnice zdrojového modelu v mm."""
import numpy as np, trimesh
import detaily as D, kuchyn as K
Y = 9100.; XA, XB = 7857., 8207.; POKLOPY = ((3224, 3829), (3999, 4604), (4774, 5379), (5549, 6154)); MEZ = {}
bx = lambda *q: trimesh.creation.box(bounds=[[q[0], q[2], q[4]], [q[1], q[3], q[5]]]).triangles
def bez_poklopu(T):
    """vyřízne z desky knihovny plochu poklopů i s jejich spárou"""
    a, b = T.min(1), T.max(1)
    for z0, z1 in POKLOPY: k = (a[:, 0] > XA - 1.5) & (b[:, 0] < XB + 1.5) & (a[:, 2] > z0 - 1.5) & (b[:, 2] < z1 + 1.5) & (a[:, 1] > Y - 12) & (b[:, 1] < Y + 1); T, a, b = T[~k], a[~k], b[~k]
    return T
def vzadu(j, z0, z1, y):
    """za poklopy zbývá pruh 11 cm: jen úzké věci, aby šly otevřít"""
    import dekorace as DK; x = 8262.; m = (z0 + z1) / 2; V = [('r', 'd'), ('k', 'r'), ('d', 'r', 'k'), ('r', 'd')][j]; s = (z1 - z0) / (len(V) + 1)
    for i, q in enumerate(V):
        z = z0 + s * (i + 1)
        if q == 'r': DK.ramecek(x + 18, z, y, 180, 235, 0, 3 + j)
        elif q == 'k': DK.koule('int_keramika_c', x, y + 45, z, 45)
        else: D.soust('int_keramika_p', x, z, [(0, 0), (38, 0), (46, 14), (46, 66), (36, 80), (12, 88), (12, 122), (18, 130), (9, 130)], 22, y)
def obsah(j, z0, z1):
    """co je v přihrádkách: deky, společenské hry, knihy a alba, ovladače a kabely"""
    import dekorace as DK; y = 8642.; m = (z0 + z1) / 2; x = 8050.
    if j == 0:
        for i, (q, h) in enumerate((('int_prehoz_o', 74), ('int_textil_s', 82), ('int_prehoz_r', 70), ('int_vafle', 66))): D.polstar(q, x, y + 37 + 74 * i, m, 330, h, 520, e=.35)
    elif j == 1:
        for i, (q, a, b, h) in enumerate((('int_kniha1', 300, 400, 62), ('int_textil_v', 290, 290, 72), ('int_textil_d', 270, 380, 55), ('int_zluta', 260, 260, 48))): K.krabice(x, m - 110 + 12 * (i % 2), y + sum((62, 72, 55, 48)[:i]) + i, a, b, h, q)
        for i, q in enumerate(('int_kniha2', 'int_oliva', 'int_kniha5')): D.box(q, 7900, 8180, y, y + 250 - 14 * i, m + 150 + 46 * i, m + 192 + 46 * i)
    elif j == 2:
        u = z0 + 10
        for i in range(17): t = 24 + 5 * (i * 7 % 4); v = 215 + 13 * (i * 5 % 5); D.box('int_kniha%d' % (0, 4, 3, 0, 5, 2, 4)[i % 7], 7900, 8060, y, y + v, u, u + t); u += t + 1.5
        DK.stoh(8180, m - 90, y, 5, 150, 210, 90)
    else:
        K.box(x, m - 150, y, 290, 260, 170, 'int_drevo', 'int_antracit'); K.box(x, m + 150, y, 290, 260, 170, 'int_drevo', 'int_cerna'); DK.kos(x, m, y + 182, 280, 420, 110)
def prihradky():
    for j, (z0, z1) in enumerate(POKLOPY):
        a, b, u, w = XA, XB, z0 - 28., z1 + 28.; T = [bx(a - 14, 8302, 8628, 8640, u, w)] + [bx(a - 14, a - 2, 8640, Y - 19, u, w), bx(8290, 8302, 8640, Y - 19, u, w), bx(a - 2, 8290, 8640, Y - 19, u, u + 12), bx(a - 2, 8290, 8640, Y - 19, w - 12, w)]
        T += [bx(a - 14, a, Y - 19, Y - .2, u, w), bx(b, 8302, Y - 19, Y - .2, u, w), bx(a, b, Y - 19, Y - .2, u, z0), bx(a, b, Y - 19, Y - .2, z1, w)]      # deska kolem otvoru
        with K.sber() as o: obsah(j, z0, z1); D.add('int_drevo', np.concatenate(T))
        K.dil('Přihrádka', {'int_drevo': bx(a + 2, b - 2, Y - 18, Y, z0 + 2, z1 - 2), 'int_bronz_s': np.concatenate([bx(a + 14, a + 22, Y - 1, Y + 1.2, (z0 + z1) / 2 - 45, (z0 + z1) / 2 + 45), bx(b - 6, b + 2, Y - 20, Y - 17, z0 + 60, z0 + 130), bx(b - 6, b + 2, Y - 20, Y - 17, z1 - 130, z1 - 60)])}, uvnitr=o, preklop=[b / 1000, Y / 1000, -1.42, 0, 1], cas=1.1)
def switch2():
    """herní konzole v dokovací stanici: stojan 201 x 115 x 51 mm, konzole 272 x 116 x 14 mm s ovladači po stranách"""
    x, y, z = 7162., Y, 6192.; P = lambda m, cx, cy, cz, a, b, c, e: D.polstar(m, cx, cy, cz, a, b, c, e=e)
    P('int_cerna', x, y + 55, z - 15, 201, 110, 17, .18); P('int_cerna', x, y + 55, z + 18, 201, 110, 24, .18); D.box('int_cerna', x - 98, x + 98, y, y + 14, z - 23, z + 30)      # přední a zadní díl, mezi nimi stojí konzole
    D.box('int_antracit', x - 101, x + 101, y + 18, y + 128, z - 5.5, z + 5); D.box('int_sklo_c', x - 99, x + 99, y + 20, y + 126, z - 6.2, z - 5.4)
    for s, m in ((-1, 'int_joy_c'), (1, 'int_joy_m')):                   # z pohledu z pohovky je modrý ovladač vlevo
        c = x + s * 118.5; P('int_cerna', c, y + 73, z, 34, 112, 14.5, .30); D.box(m, x + s * 101.2 - .9, x + s * 101.2 + .9, y + 19, y + 127, z - 6, z + 5.6); u = y + (99 if s > 0 else 62); D.tyc(m, [c, u, z - 7], [c, u, z - 9.5], 10, 20); D.tyc('int_cerna', [c, u, z - 9], [c, u, z - 15], 7.5, 18)
        v = y + (66 if s > 0 else 98); [D.tyc('int_antracit', [c + a, v + b, z - 6.5], [c + a, v + b, z - 9], 3.6, 12) for a, b in ((-8, 0), (8, 0), (0, 8), (0, -8))]; D.box('int_antracit', c - 4, c + 4, y + 117, y + 119, z - 8.4, z - 7)
    D.tyc('int_displej', [x + 88, y + 12, z - 24.2], [x + 88, y + 12, z - 23], 1.6, 8); q = [[x - 60, y + 34, z + 30], [x - 70, y + 22, z + 58], [x - 170, y + 8, z + 74], [x - 210, y + 60, z + 82]]; [D.tyc('int_cerna', a, b, 3.2, 7) for a, b in zip(q, q[1:])]
def vse(): prihradky(); switch2()
