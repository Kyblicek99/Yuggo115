"""Kotelna ve sklepě podle hlášení #239: závěsný kotel na střední zdi, zásobník teplé vody v rohu, rozdělovač s čerpadly a expanzní nádoby.
Rozměry v mm v souřadnicích modelu (z = z scény + 300). Polohy odpovídají scripts/topeni.py."""
import numpy as np
import detaily as D, dekorace as E
ZED = 4545
def trubka(m, *P, r=11):
    P = [np.array(p, float) for p in P]
    for a, b in zip(P, P[1:]): D.tyc(m, a, b, r, 12)
    for p in P[1:-1]: E.koule(m, *p, r * 1.02)
def izol(*P, r=20): trubka('int_antracit', *P, r=r)
def kotel(x=1330, y=1000):
    b, z = 220, ZED - 315
    E.hrana('int_bila', x - b, x + b, y, y + 750, z, ZED - 12, 14); D.box('int_kov', x - b + 30, x + b - 30, y + 30, y + 700, ZED - 12, ZED)
    D.box('int_cerna', x - b + 2, x + b - 2, y + 96, y + 100, z - .8, z + 4); D.box('int_sklo_c', x - 78, x + 78, y + 34, y + 72, z - 3, z + 2); D.box('int_displej', x - 34, x + 34, y + 42, y + 64, z - 3.6, z - 2.6)
    D.soust('int_kov', x + 130, z, [(0, 0), (1, 0), (1, 1), (0, 1)], 8, y + 50)
    E.valec('int_bila', x, y + 750, ZED - 160, 62, 30, 28); trubka('int_bila', (x, y + 770, ZED - 160), (x, y + 905, ZED - 160), (x, y + 905, ZED + 5), r=40); E.valec('int_bila', x, y + 860, ZED - 160, 47, 14, 24)
    D.add('int_bila', D.trimesh.creation.cylinder(radius=70, segment=[(x, y + 905, ZED - 8), (x, y + 905, ZED)], sections=32).triangles)
    for i, (d, m) in enumerate(zip((-150, -75, 0, 75, 150), ('int_stul_m', 'int_stul_m', 'int_mosaz', 'int_stul_m', 'int_stul_m'))):      # zpátečka, nabíjení, plyn, nabíjení, přívod
        trubka(m, (x + d, y + 6, ZED - 120), (x + d, y - 70, ZED - 120), r=11); D.tyc('int_mosaz', (x + d, y - 30, ZED - 120), (x + d, y - 62, ZED - 120), 17, 6); D.box('int_hneda' if i == 2 else 'int_kov', x + d - 5, x + d + 5, y - 52, y - 40, ZED - 172, ZED - 134)
def zasobnik(x=680, z=4180, r=310, h=1620, y=80):
    for a in (.8, 2.9, 5.0): E.valec('int_cerna', x + np.cos(a) * r * .7, 0, z + np.sin(a) * r * .7, 24, y, 12)
    D.soust('int_bila', x, z, [(0, 0), (r - 10, 0), (r, 12), (r, h - 40), (r - 14, h - 8), (r - 50, h), (0, h)], 56, y); D.soust('int_antracit', x, z, [(r + 1, 0), (r + 1, 34), (r - 4, 34)], 56, y); D.soust('int_kov', x, z, [(0, 0), (38, 0), (38, 12), (0, 12)], 20, y + h)
    u = np.array([np.sin(.75), 0, -np.cos(.75)]); c = np.array([x, 0, z])      # čelo k místnosti: teploměr, revizní příruba, topné těleso
    def kolo(m, v, R, t): p = c + u * (r - 4) + [0, v, 0]; D.add(m, D.trimesh.creation.cylinder(radius=R, segment=[p, p + u * (t + 4)], sections=28).triangles)
    kolo('int_kov', y + 1240, 46, 6); kolo('int_bila', y + 1240, 40, 8); kolo('int_antracit', y + 420, 98, 26); kolo('int_kov', y + 420, 30, 60); kolo('int_antracit', y + 880, 34, 70)
def rozdelovac():
    X, Y0, Z = (1750, 1880, 2010), 1250, ZED - 145
    D.box('int_kov', 1640, 2130, Y0 - 330, Y0 - 300, ZED - 20, ZED); D.box('int_kov', 1640, 2130, Y0 + 20, Y0 + 50, ZED - 20, ZED)
    for y, m in ((Y0 - 260, 'int_antracit'), (Y0 + 40, 'int_antracit')): D.box(m, 1660, 2140, y - 40, y + 40, Z - 40, Z + 40); D.box('int_kov', 1700, 1716, y - 10, y + 10, Z + 40, ZED - 18); D.box('int_kov', 2080, 2096, y - 10, y + 10, Z + 40, ZED - 18)
    for i, x in enumerate(X):
        a, b = x - 26, x + 30
        trubka('int_stul_m', (a, Y0 + 80, Z), (a, 1990, Z), r=11); trubka('int_stul_m', (b, Y0 - 220, Z - 62), (b, 1920, Z - 62), r=11); trubka('int_stul_m', (b, Y0 - 222, Z), (b, Y0 - 222, Z - 62), r=11)
        E.koule('int_cerna', a, Y0 + 230, Z, 46, 1, 1.1, 1); D.add('int_cerna', D.trimesh.creation.cylinder(radius=43, segment=[(a, Y0 + 230, Z), (a, Y0 + 230, Z - 96)], sections=24).triangles); D.add('int_hneda', D.trimesh.creation.cylinder(radius=30, segment=[(a, Y0 + 230, Z - 96), (a, Y0 + 230, Z - 99)], sections=24).triangles)
        for y in (Y0 + 150, Y0 + 320): D.tyc('int_mosaz', (a, y - 16, Z), (a, y + 16, Z), 18, 6)
        D.box('int_hneda', a - 4, a + 4, Y0 + 345, Y0 + 375, Z - 40, Z - 14); D.box('int_textil_d', b - 4, b + 4, Y0 + 345, Y0 + 375, Z - 102, Z - 76)
    x = X[2] - 26; D.box('int_mosaz', x - 24, x + 60, Y0 + 100, Y0 + 128, Z - 60, Z + 14); D.box('int_cerna', x - 30, x + 26, Y0 + 86, Y0 + 142, Z - 130, Z - 60)      # směšovací ventil s pohonem pro podlahy
def nadoba(x, z, r, h, m):
    for a in (.5, 2.6, 4.7): D.tyc(m, (x + np.cos(a) * r * .75, 0, z + np.sin(a) * r * .75), (x + np.cos(a) * r * .75, 90, z + np.sin(a) * r * .75), 6, 6)
    a = np.linspace(-1.35, 1.35, 9); D.soust(m, x, z, [(0, 0)] + [(r * np.cos(t) ** .6, h / 2 + (h / 2) * np.sin(t) / np.sin(1.35)) for t in a] + [(0, h)], 32, 70); D.soust(m, x, z, [(r, 0), (r + 5, 4), (r + 5, 12), (r, 16)], 32, 62 + h / 2)
def privod(x=377., y=1000., r=14):
    """hlavní přívod studené vody na zdi k č. 117 metr nad podlahou (#375): uzávěr, filtr s odkalením a redukcí, odbočka k zásobníku a stoupačka pod strop k dalším místnostem"""
    trubka('int_kov', (x, 700, 305), (x, 700, 1330), (x, y, 1530), (x, y, 3850),      # pod vstupní podestou klesne pod zkosený strop
            (x, 2036, 3850), (2140, 2036, 3850), (2140, 2036, 3330), (2215, 2036, 3330), r=r); trubka('int_kov', (x, y, 3850), (x, 420, 3850), (590, 420, 3920), r=11)
    for z in range(700, 3800, 600): v = 700 if z < 1400 else y; D.box('int_kov', 337, x - r, v - 6, v + 6, z - 10, z + 10); D.tyc('int_cerna', (x, v, z - 11), (x, v, z + 11), r + 4, 14)
    for px in (800, 1300, 1800): D.box('int_kov', px - 10, px + 10, 2036 + r, 2100, 3844, 3856); D.tyc('int_cerna', (px - 11, 2036, 3850), (px + 11, 2036, 3850), r + 4, 14)
    for z in (1980, 2420): D.tyc('int_mosaz', (x, y, z - 34), (x, y, z + 34), r + 7, 6); D.tyc('int_mosaz', (x, y, z), (x + 34, y, z), 8, 8); D.box('int_hneda', x + 32, x + 40, y - 9, y + 9, z - 62, z + 12)      # uzávěry před filtrem a za ním
    z = 2210.; D.tyc('int_mosaz', (x, y, z - 62), (x, y, z + 62), r + 9, 8); D.soust('int_mosaz', x + 6, z, [(0, -44), (34, -44), (38, -30), (38, 26), (26, 44), (0, 44)], 28, y); D.soust('int_sklo_r', x + 6, z, [(0, -190), (20, -188), (31, -172), (32, -44), (0, -44)], 28, y); D.soust('int_cerna', x + 6, z, [(0, -222), (11, -222), (13, -190), (0, -188)], 16, y)
    D.soust('int_textil_d', x + 6, z, [(0, 44), (23, 46), (23, 92), (19, 97), (0, 97)], 20, y); D.add('int_bila', D.trimesh.creation.cylinder(radius=25, segment=[(x + 40, y + 8, z), (x + 58, y + 8, z)], sections=24).triangles)      # redukce tlaku a tlakoměr
def vse():
    kotel(); zasobnik(); rozdelovac(); nadoba(1950, 4330, 150, 400, 'int_hneda'); nadoba(1610, 4370, 125, 330, 'int_bila')
    y = 2020; Z = ZED - 145      # pod stropem do šachty v rohu u č. 117 (#247)
    q, V = 4270, ZED - 40      # vodorovně před kouřovodem, svisle v rohu až do stropu
    for x, d in ((1724, 540), (1854, 460), (1984, 380)): izol((x, 1990, Z), (x, y, Z), (x, y, q), (d, y, q), (d, y, V), (d, 2400, V), r=15)
    for x, d in ((1780, 580), (1910, 500), (2040, 420)): izol((x, 1920, Z - 62), (x, y - 62, Z - 62), (x, y - 62, q), (d, y - 62, q), (d, y - 62, V), (d, 2400, V), r=15)
    izol((1480, 930, ZED - 120), (1480, 860, ZED - 120), (1600, 860, ZED - 120), (1600, 1290, ZED - 120), (1662, 1290, ZED - 130), r=17); izol((1180, 930, ZED - 120), (1180, 790, ZED - 120), (1628, 790, ZED - 120), (1628, 990, ZED - 130), (1662, 990, ZED - 130), r=17)
    izol((1255, 930, ZED - 120), (1255, 700, ZED - 120), (980, 700, ZED - 200), r=17); izol((1405, 930, ZED - 120), (1405, 880, ZED - 180), (960, 1040, ZED - 230), r=17)
    izol((680, 1712, 4180), (680, 1880, 4180), (625, 1880, 4180), (625, 1880, V), (625, 2400, V), r=16); izol((900, 1250, 4400), (900, 1840, 4400), (665, 1840, 4400), (665, 1840, V), (665, 2400, V), r=12)
    privod()
