"""Ostatní domy v Jugoslávské (105–109a na naší straně, 132–148 naproti): průčelí a předzahrádky podle fotek z ulice (jen jako předloha).

Okna, dveře a garáže jsou odečtené z fotek se stejně dopočítanou kamerou jako u č. 111–117 (sousede.py); přesnost asi ± 10–15 cm,
u domů dál než 15 m od místa focení ± 25 cm. Co na fotkách není vidět (tmavé = odhad), má v popisu odhad=1.
Souřadnice: x scény (m), y = výška (podlaha sklepa č. 115 = 0), d = vzdálenost od líce stěny do ulice.
Volá build_v4.py: pro stěnu do ulice otvory() + dum(), předzahrádky dvory()."""
import numpy as np
from shapely.geometry import box
from sousede import Dum, L, O, BARVA, trojuhelniky
import sousede
BI, HN, CE = "okno_ram", "ram_hnedy", "ram_cerveny"
ZINEK = L(158, 164, 168)
# okno: (x0, x1, y0, y1, poměry křídel zleva doprava podle x, výška nadsvětlíku, [rám])
# strana: +1 naše (domy na jih od ulice), -1 protější; x = rozsah zdi v LOD2; wall = barva omítky
DUM = {
 "109a": dict(x=(34.6, 41.3), z=(-3, 0), barva=O(206, 214, 192), okna=[(36.9, 38.75, 6.0, 7.55, (1, 1), 0), (37.3, 38.25, 2.66, 4.2, (1, 1), 0)],
              boky=[(36.92, 37.3, 2.66, 4.22), (38.25, 38.63, 2.66, 4.22)], pas=[(4.2, 4.25)], kamen=2.56, linka=(2.56, 2.66, L(150, 52, 44)), okap="zlab_svetly", svody=[], cisla=(36.1, 3.3, "109", "")),
 "109al": dict(x=(41.1, 45.1), z=(-3, 0), barva=O(206, 214, 192), okna=[(41.45, 43.2, 6.0, 7.5, (1, 1), 0), (41.45, 43.2, 2.68, 4.22, (1, 1), 0)], pas=[(4.2, 4.25)], kamen=2.56, linka=(2.56, 2.66, L(150, 52, 44)), okap="zlab_svetly", svody=[]),
 "109ap": dict(x=(33.3, 35.7), z=(2, 4), barva=O(206, 214, 192), okna=[], dvere=[dict(x=(34.62, 35.42), y=(1.75, 3.79), typ="oblouk", barva=L(66, 44, 32))], oblozeni=(34.35, 35.5, 1.75, 4.15, L(70, 50, 40)), linka=(4.86, 4.96, L(150, 52, 44)), schody=dict(n=7, zab=None)),
 "109": dict(x=(44.5, 53.2), z=(-3, 0), barva=O(222, 130, 76), okna=[(49.2, 51.1, 5.72, 7.42, (1, 1), 0), (49.2, 51.1, 2.26, 3.97, (1, 1), 0), (45.8, 47.05, 4.35, 6.1, (1, 1), 0), (45.8, 47.05, 7.35, 8.08, (1, 1), 0)],
              dvere=[dict(x=(45.72, 46.95), y=(.78, 3.06), typ="obloucek", barva=L(224, 218, 206), nad=.34)], strisky=[dict(x=(45.4, 48.3), y=3.3, hl=.75, barva=L(112, 92, 80), sloupky=(45.75, 47.95), typ="pult")],
              sokl=(1.3, L(132, 140, 124)), okap="zlab_svetly", svody=[], cisla=(45.18, 3.12, "109", ""), sklep=[(47.5, 48.3, .7, 1.05)], schody=dict(zab="lampa")),
 "107": dict(x=(52.6, 61.3), z=(-3, 0), barva=O(226, 196, 112), okna=[(53.6, 57.22, 5.5, 6.93, (1, 1, 1, 1), 0, "ram_kremovy"), (53.6, 57.22, 2.22, 3.58, (1, 2, 1), 0, "ram_kremovy"), (58.45, 60.45, 6.17, 6.9, (1, 1), 0, "ram_kremovy")],
              dvere=[dict(x=(58.5, 59.6), y=(1.15, 3.5), typ="sklo", barva=L(120, 88, 62))], strisky=[dict(x=(57.9, 60.7), y=3.64, hl=1.0, barva=L(120, 112, 104), typ="deska")], sklep=[], okenko=[(59.95, 60.3, 2.45, 3.25)],
              okap="zlab_svetly", svody=[60.85], schody=dict(zab="lampa")),
 "105": dict(x=(60.8, 69.3), z=(-4, 0), barva=O(214, 168, 122), okna=[(67.05, 68.3, 5.66, 7.2, (1, 1), .45, HN), (64.9, 66.0, 5.66, 7.2, (1, 1), .45, HN), (67.05, 68.25, 2.3, 3.88, (1, 1), .45, HN), (64.85, 66.05, 2.3, 3.88, (1, 1), .45, HN), (62.4, 63.6, 7.05, 7.64, (1, 1), 0, HN), (62.4, 63.6, 4.24, 5.94, (1, 1), 0, HN)],
              dvere=[dict(x=(62.55, 63.6), y=(.62, 2.64), typ="kazety", barva=L(96, 62, 42))], strisky=[dict(x=(62.1, 64.6), y=2.75, hl=.75, barva=L(120, 112, 100), typ="oblouk")], lem=L(232, 214, 176), okap="zlab_svetly", svody=[61.15], schody=dict(zab="lampa")),
 "103": dict(x=(68.9, 77.3), z=(-4, 0), barva=O(150, 146, 134), okna=[(70.0, 71.3, 5.5, 7.1, (1, 1), .45, HN), (70.0, 71.3, 2.4, 3.9, (1, 1), .45, HN), (72.6, 73.9, 5.5, 7.1, (1, 1), .45, HN), (72.6, 73.9, 2.4, 3.9, (1, 1), .45, HN), (75.2, 76.3, 4.3, 5.9, (1, 1), 0, HN)],
              dvere=[dict(x=(75.2, 76.25), y=(.6, 2.7), typ="kazety", barva=L(92, 66, 48))], strisky=[dict(x=(74.8, 76.7), y=2.85, hl=.8, barva=L(120, 116, 108), typ="deska")], sokl=(1.15, L(108, 106, 98)), okap="zlab_svetly", svody=[69.3], schody=dict(zab=None), odhad=1),
 # ---- naproti
 "148": dict(x=(-13.3, 1.5), z=(-27, -22), barva=O(240, 236, 224), okna=[(-.62, .5, 6.27, 7.78, (1, 1), 0), (-.62, .5, 3.05, 4.58, (1, 1), 0), (-4.5, -3.3, 6.29, 7.78, (1, 1), 0), (-4.5, -3.3, 3.05, 4.58, (1, 1), 0), (-7.75, -6.75, 4.75, 6.2, (1, 1), 0), (-11.5, -10.1, 6.26, 7.75, (1, 1), 0), (-11.5, -10.1, 3.1, 4.6, (1, 1), 0)],
              dvere=[dict(x=(-7.8, -6.75), y=(1.25, 3.35), typ="kazety", barva=L(150, 70, 48))], strisky=[dict(x=(-8.4, -6.1), y=3.55, hl=.7, barva=L(150, 146, 140), typ="deska")], sokl=(1.95, L(206, 176, 150)), rimsa=O(226, 176, 92), okap="zlab_svetly", svody=[], schody=dict(zab=None)),
 "146": dict(x=(1.5, 17.0), z=(-27, -22), barva=O(244, 241, 232), okna=[(14.5, 16.25, 6.22, 7.77, (1, 1, 1), 0), (14.5, 16.25, 2.9, 4.57, (1, 1, 1), 0), (10.5, 12.3, 6.24, 7.77, (1, 1, 1), 0), (10.5, 12.3, 2.9, 4.57, (1, 1, 1), 0), (2.88, 4.45, 6.24, 7.8, (1, 1, 1), 0), (2.88, 4.45, 3.0, 4.57, (1, 1, 1), 0), (7.1, 8.15, 4.65, 6.15, (1, 1), 0)],
              dvere=[dict(x=(7.1, 8.2), y=(1.1, 3.3), typ="kazety", barva=L(150, 70, 48))], strisky=[dict(x=(6.5, 8.8), y=3.5, hl=.7, barva=L(150, 146, 140), typ="deska")], sokl=(1.95, L(206, 176, 150)), rimsa=O(226, 176, 92), okap="zlab_svetly", svody=[16.7], cisla=(9.9, 3.1, "146", ""), schody=dict(zab=None)),
 "144": dict(x=(16.7, 24.3), z=(-27, -22), barva=O(246, 244, 238), okna=[(18.45, 20.25, 6.0, 7.61, (1, 1, 1), 0), (18.45, 20.25, 2.49, 4.12, (1, 1, 1), 0), (22.42, 23.08, 7.18, 7.96, (1,), 0, "ram_sedy"), (22.42, 23.08, 4.0, 6.5, (1,), 1.3, "ram_sedy")],
              dvere=[dict(x=(22.3, 23.3), y=(.36, 2.5), typ="pruh", barva=L(168, 88, 40))], garaz=dict(x=(18.2, 20.5), y=(-1.0, .97), barva=L(104, 66, 50), typ="lamely"), strisky=[dict(x=(21.85, 23.85), y=2.66, hl=.9, barva=L(118, 106, 96), typ="valba"), dict(x=(17.75, 21.05), y=1.52, hl=.7, barva=L(118, 106, 96), typ="valba")],
              okap="zlab_cerveny", svody=[], cisla=(21.6, 2.62, "144", ""), schody=dict(zab=None), vikyr=O(206, 132, 112)),
 "142": dict(x=(23.9, 31.4), z=(-27, -22), barva=O(240, 200, 176), okna=[(28.0, 30.02, 5.93, 7.6, (1, 1, 1), 0, HN), (28.0, 30.02, 2.47, 4.12, (1, 1, 1), 0, HN), (25.08, 25.76, 7.2, 7.95, (1,), 0, HN), (25.08, 25.76, 4.17, 6.25, (1,), 1.1, HN)],
              dvere=[dict(x=(24.98, 25.95), y=(.3, 2.42), typ="pruh", barva=L(112, 84, 62))], garaz=dict(x=(27.82, 30.25), y=(-1.0, 1.15), barva=L(140, 104, 88), typ="lamely"), strisky=[dict(x=(24.5, 26.5), y=2.64, hl=.9, barva=L(84, 76, 74), typ="valba"), dict(x=(27.25, 30.7), y=1.68, hl=.9, barva=L(84, 76, 74), typ="valba")],
              sokl=(.85, L(196, 132, 96)), okap="zlab_svetly", svody=[30.95], cisla=(26.75, 2.4, "142", ""), schody=dict(zab=None)),
 "140": dict(x=(31.1, 38.5), z=(-27, -22), barva=O(226, 212, 188), okna=[(32.78, 34.45, 5.84, 7.57, (1, 1, 1), .5, CE), (32.78, 34.45, 2.29, 4.1, (1, 1, 1), .52, CE), (35.77, 36.76, 3.14, 4.08, (1,), .45, CE)], dvere=[dict(x=(37.1, 38.06), y=(1.5, 4.12), typ="skla", barva=L(84, 50, 40), nad=.52)],
              garaz=dict(x=(32.5, 34.65), y=(-1.0, .98), barva=L(112, 62, 46), typ="lamely"), sklep=[(36.1, 36.5, .36, .97)], arkyr=dict(x=(35.72, 38.27), celo=(36.42, 37.5), hl=.5, y=(4.5, None), patka=4.12, okna=[(5.76, 7.5)], sir=(.62, .78), pric=.52, ram=CE),
              spary=[2.2, 1.28, 4.55, 5.72], okap="zlab_svetly", svody=[38.2], schody=dict(zab="lampa"), vikyr=O(136, 72, 54)),
 "138": dict(x=(38.1, 46.7), z=(-27, -22), barva=O(228, 216, 192), okna=[(39.2, 40.1, 4.22, 5.95, (1, 1), .6)], dvere=[dict(x=(39.16, 40.08), y=(.5, 3.0), typ="kazety", barva=L(92, 74, 60), nad=.5)], garaz=dict(x=(42.65, 45.12), y=(-1.0, .87), barva=L(196, 120, 110), typ="kridla"),
              arkyr=dict(x=(42.13, 45.4), celo=(42.88, 44.55), hl=.4, y=(1.2, None), patka=1.2, okna=[(5.74, 7.44), (2.22, 3.95)], sir=(.6, 1.12), pric=.55, ram=BI), okap="zlab_cerveny", svody=[38.7], schody=dict(zab=None), vikyr=O(188, 104, 88)),
 "136": dict(x=(46.2, 53.7), z=(-27, -22), barva=O(244, 242, 234), okna=[(47.62, 49.6, 5.8, 7.5, (1, 1, 1), 0), (47.62, 49.6, 2.22, 3.9, (1, 1, 1), .4), (51.0, 51.6, 5.95, 7.56, (1,), .5), (52.4, 53.0, 5.95, 7.56, (1,), .5), (50.6, 51.55, 3.05, 4.0, (1, 1), 0)],
              dvere=[dict(x=(52.0, 53.0), y=(1.28, 3.95), typ="skla", barva=L(96, 84, 74), nad=.5)], strisky=[dict(x=(50.3, 53.1), y=4.14, hl=.8, barva=O(226, 160, 96), typ="valba")], sokl=(.98, L(168, 166, 160)), rimsa=O(232, 180, 112), okap="zlab_svetly", svody=[53.25], schody=dict(zab="lampa"), vikyr=O(240, 238, 232)),
 "134": dict(x=(53.3, 61.5), z=(-27, -22), barva=O(244, 238, 232), okna=[(57.5, 58.45, 5.76, 7.5, (1,), .5), (59.05, 60.2, 5.76, 7.5, (1, 1), .5), (57.5, 58.45, 2.15, 3.87, (1,), .5), (59.05, 60.2, 2.15, 3.87, (1, 1), .5), (54.3, 55.3, 4.28, 5.8, (1, 1), 0)],
              dvere=[dict(x=(54.25, 55.2), y=(.8, 2.82), typ="kazety", barva=L(206, 176, 140))], sokl=(.9, L(214, 196, 186)), rimsa=O(232, 180, 112), okap="zlab_svetly", svody=[], schody=dict(zab=None)),
 "132": dict(x=(61.1, 68.7), z=(-27, -22), barva=O(242, 236, 222), okna=[(63.05, 64.8, 5.72, 7.48, (1, 1), .5, HN), (63.05, 64.8, 2.08, 3.87, (1, 1), .5, HN), (66.45, 67.4, 5.7, 7.5, (1,), .5, HN), (66.1, 66.95, 2.9, 3.86, (1,), 0, HN)],
              dvere=[dict(x=(67.25, 68.2), y=(1.0, 3.6), typ="kazety", barva=L(104, 70, 50), nad=.45)], strisky=[dict(x=(65.95, 68.35), y=3.95, hl=.8, barva=L(96, 84, 74), typ="valba")], sokl=(.95, L(206, 190, 168)), okap="zlab_svetly", svody=[61.5], schody=dict(zab="lampa")),
}
for k, v in DUM.items(): v["strana"] = 1 if k.startswith("10") else -1; BARVA[k] = v["barva"]
# rampy do garáží naproti: (x0, x1, výška podlahy garáže); na půlmetrové síti ulice
RAMPY = [(17.5, 21.0, -1.0), (27.5, 31.0, -1.0), (32.0, 35.0, -1.0), (42.5, 45.5, -1.0)]; RZ = -19.6

def najdi(nr_ibo, n0z, cx, cz, sirka):
    """jméno domu podle čísla popisného v RÚIAN a polohy stěny"""
    for k, v in DUM.items():
        if v["strana"] * n0z < 0 and v["x"][0] < cx < v["x"][1] and v["z"][0] < cz < v["z"][1] and (sirka > 5 or k in ("109al", "109ap") and sirka > 1): return k
    return None
def patri(cx, cz):                                                                  # stavba z této řady (barva zadních stěn, žádná náhodná okna)
    for k, v in DUM.items():
        if k not in ("109al", "109ap") and v["x"][0] < cx < (v["x"][1] if k != "109a" else 45) and (-4 < cz < 14 if v["strana"] > 0 else -40 < cz < -22): return k
    return None
def diry(k):
    v = DUM[k]; R = [o[:4] for o in v["okna"]] + [(*d["x"], *d["y"]) for d in v.get("dvere", [])] + v.get("sklep", []) + v.get("okenko", [])
    if v.get("garaz"): R.append((*v["garaz"]["x"], *v["garaz"]["y"]))
    return R
def uprav_109a(V, F):
    """LOD2 má stěny č. 109a na obrysu střechy; ve skutečnosti střecha přesahuje asi 0,5–1 m (fotky). Posune jen stěny, střecha zůstane."""
    T = V[F].copy(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; w = np.abs(n[:, 1]) < .3
    Q = T[w]; x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; zap = (x < 34.95) & (x > 34.5) & (y < 8.6)
    pr = (z < -1.9); lv = (z > -1.8) & (z < -1.4) & (x > 41)
    zz = z.copy(); zz[pr] = -1.45; zz[lv] = -.72; Q[..., 2] = zz; Q[..., 0][zap] = 35.5; y[(y > 5.2) & (y < 5.35)] = 4.95
    T[w] = Q; s = ~w & (T[..., 1].max(1) < 5.35) & (T[..., 1].min(1) > 5.2); R = T[s]; R[..., 1] = 4.95; R[..., 0][R[..., 0] > 34.5] = 35.5; T[s] = R
    return T.reshape(-1, 3), np.arange(3 * len(T)).reshape(-1, 3)

def dum(k, D, G, xa, xb, eave, de):
    """detaily průčelí domu k; D = sousede.Dum se stěnou, G = výška terénu u paty, xa..xb rozsah stěny, eave/de = okap (výška, přesah)"""
    v = DUM[k]; st = float(np.sign(D.t[0])); K = v["barva"]; S = lambda x: (x - D.o[0]) / D.t[0]; P = lambda a, b: tuple(sorted((S(a), S(b)))); ot = lambda d: d if st > 0 else d[::-1]
    b = lambda m, x0, x1, *r: D.b(m, *P(x0, x1), *r); C = D.barva; plech = C(L(150, 148, 142))
    lem = v.get("lem")
    for o in v["okna"]:
        x0, x1, y0, y1, dily, pr = o[:6]; ram = o[6] if len(o) > 6 else BI
        D.okno((*P(x0, x1), y0, y1), K, ot(dily), hl=.13, ram=ram, pric=pr, parapet=plech if ram == BI else C(L(112, 92, 78)), sparka=.07)
        if lem:
            for a, c, e, f in ((x0 - .11, x0, y0 - .05, y1 + .11), (x1, x1 + .11, y0 - .05, y1 + .11), (x0, x1, y1, y1 + .11)): b(C(lem), a, c, e, f, 0, .025)
    for x0, x1, y0, y1 in v.get("okenko", []): D.okno((*P(x0, x1), y0, y1), K, (1,), hl=.13, ram=HN)
    for x0, x1, y0, y1 in v.get("boky", []):                                       # tmavý obklad po stranách okna
        c = L(70, 50, 42); b(C(c), x0, x1, y0, y1, 0, .025); [b(C(L(54, 38, 32)), x0, x1, q, q + .01, .025, .028) for q in np.arange(y0 + .07, y1, .075)]
    for y0, y1 in v.get("pas", []): b(C(tuple(np.array(L(206, 214, 192)) * .8)), xa, xb, y0, y1, 0, .03)
    for y in v.get("spary", []):                                                   # vodorovné spáry v omítce
        for a, c in zip([xa] + sorted(q[1] for q in diry(k) if q[2] < y < q[3]), sorted(q[0] for q in diry(k) if q[2] < y < q[3]) + [xb]): b(C(tuple(np.array(L(196, 184, 160)))), a, c, y - .012, y + .012, 0, .006)
    if v.get("linka"): y0, y1, c = v["linka"]; b(C(c), xa - .03, xb + .03, y0, y1, 0, .07)
    if v.get("kamen"): D.kamen(*P(xa + .01, xb - .01), G - .3, v["kamen"], [], int(xa * 7), .07)
    if v.get("sokl"):
        y, c = v["sokl"]
        for i, (x0, x1, y0, y1) in enumerate(sousede.obdelniky(xa, xb, G - .4, y, [(q[0], q[1], q[2], q[3]) for q in diry(k)])): b(C(c), x0, x1, y0, y1, 0, .035)
    for x0, x1, y0, y1 in v.get("sklep", []): s = P(x0, x1); D.osteni(L(120, 112, 100), *s, y0, y1, .03, .2); b("okno_interier", x0, x1, y0, y1, -.16, -.15); [D.tyc("lampa", (x, y0, -.03), (x, y1, -.03), .007, 6) for x in np.arange(s[0] + .06, s[1] - .02, .1)]
    if v.get("oblozeni"): x0, x1, y0, y1, c = v["oblozeni"]; [b(C(c), a, e, y0 if i < 2 else v["dvere"][0]["y"][1], y1, 0, .03) for i, (a, e) in enumerate(((x0, v["dvere"][0]["x"][0]), (v["dvere"][0]["x"][1], x1), v["dvere"][0]["x"]))]
    for q in v.get("dvere", []): dvere(D, P, b, q, K)
    if v.get("garaz"): garaz(D, P, b, v["garaz"])
    for q in v.get("strisky", []): striska(D, P, b, q, K)
    if v.get("arkyr"): arkyr(D, P, S, v["arkyr"], K, eave, de, plech)
    if v.get("cisla"):
        x, y, a, _ = v["cisla"]; s = S(x); b(C(L(222, 218, 204)), x - .16, x + .16, y - .05, y + .14, 0, .012); D.cislo(a, s + .12, y, .09, C(L(40, 40, 44)), .016)
    if v.get("rimsa"): c = v["rimsa"]; s = P(xa, xb); D.ctv(c, (s[0], eave - .36, .02), (s[1], eave - .36, .02), (s[1], eave - .06, max(de - .04, .1)), (s[0], eave - .06, max(de - .04, .1)))
    elif v.get("okap"): s = P(xa, xb); D.ctv(K, (s[0], eave - .05, 0), (s[1], eave - .05, 0), (s[1], eave - .03, de), (s[0], eave - .03, de))
    if v.get("okap"):
        m = v["okap"]; b(m, xa - (.9 if k == "109a" else 0), xb, eave - .1, eave + .02, de - .03, de + .1)
        for x in v["svody"]: s = S(x); D.tyc(m, (s, eave - .06, de + .03), (s, eave - .5, .08), .048); D.tyc(m, (s, eave - .5, .08), (s, G, .08), .048)
    if v.get("dvere") and v.get("schody"): schody(D, P, S, v["dvere"][0], G, v["schody"])
    if k == "109a":                                                                # podhled přesahující střechy
        for R in (((xa - .9, .54), (xb, .54), (xb, 0), (xa - .9, 0)), ((xa - .9, 0), (xa, 0), (xa, -9.8), (xa - .9, -9.8))): D.ctv(K, *[(x, eave - .04, d) for x, d in R])
    if k == "109a": b(v["okap"], xa - .97, xa - .85, eave - .1, eave + .02, -9.8, de + .1)
    if k == "109a": b("kamen", xb - .03, xb + .07, G - .3, v["kamen"], -.74, .07); b(C(v["linka"][2]), xb, xb + .08, *v["linka"][:2], -.74, .07)
    if k == "109al": D.ctv(K, *[(x, eave - .04, d) for x, d in ((xa, 1.0), (xb, 1.0), (xb, 0), (xa, 0))])

def dvere(D, P, b, q, K):
    x0, x1 = q["x"]; y0, y1 = q["y"]; C = D.barva; c = q["barva"]; m = C(c); m2 = C(tuple(np.array(c) * .68)); hl = .2; w = x1 - x0; yn = y1 - q.get("nad", 0); t = q["typ"]; B = lambda u, a, e, *r: b(u, x0 + a * w, x0 + e * w, *r)
    D.osteni(K, *P(x0, x1), y0, y1, 0, hl + .08); b("okno_interier", x0, x1, y0, y1, -hl - .08, -hl - .07)
    for a, e, f, g in ((x0, x0 + .06, y0, y1), (x1 - .06, x1, y0, y1), (x0, x1, y1 - .06, y1)): b(m2, a, e, f, g, -hl - .05, -hl + .03)
    if q.get("nad"): b(m2, x0, x1, yn - .03, yn + .03, -hl - .05, -hl + .03); b("okno_sklo", x0 + .06, x1 - .06, yn + .03, y1 - .06, -hl - .02, -hl - .015)
    b(m, x0 + .06, x1 - .06, y0, yn - .03, -hl - .05, -hl); h = yn - y0; z = -hl
    if t == "pruh": B("okno_sklo", .42, .58, y0 + .45 * h, y0 + .93 * h, z, z + .006); [B(m2, a, a + .012, y0 + .03, yn - .08, z, z + .006) for a in (.12, .22, .32, .66, .76, .86)]
    elif t == "sklo": B("okno_sklo", .16, .84, y0 + .12 * h, y0 + .94 * h, z, z + .006); [B(m2, .14, .86, y, y + .025, z, z + .016) for y in np.arange(y0 + .2, yn - .1, .24)]; [B(m2, a, a + .03, y0 + .1 * h, y0 + .95 * h, z, z + .016) for a in (.13, .485, .84)]
    elif t == "skla":
        for a, e in ((.17, .44), (.56, .83)): B("okno_sklo", a, e, y0 + .42 * h, y0 + .92 * h, z, z + .006); B(m2, a, e, y0 + .08 * h, y0 + .34 * h, z, z + .012)
        B(m2, .485, .515, y0 + .02, yn - .04, z, z + .02)
    elif t in ("kazety", "obloucek"):
        if t == "kazety": [B(m2, a, e, y0 + f * h, y0 + g * h, z, z + .012) for a, e in ((.17, .46), (.54, .83)) for f, g in ((.06, .3), (.36, .6), (.66, .92))]
        else:                                                                      # bílé dveře s obloukovým prosklením
            for a, e, f, g in ((.2, .36, .08, .26), (.64, .8, .08, .26), (.2, .36, .32, .72), (.64, .8, .32, .72)): B("okno_sklo", a, e, y0 + f * h, y0 + g * h, z, z + .006)
            f = np.linspace(.15, np.pi - .15, 9); R = lambda r: [(.5 + r * np.cos(i), y0 + .74 * h + r * w * np.sin(i)) for i in f]; A, E = R(.3), R(.15); s0, s1 = P(x0, x1)
            for i in range(8):
                V = np.array([D.bod(s0 + p * (s1 - s0), y, z + .006) for p, y in (A[i], A[i + 1], E[i + 1], E[i])]); D.g["dadd"]("okno_sklo", (V, np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]])))
    elif t == "oblouk":                                                            # dřevěné dveře s obloukem: rohy nad obloukem doplní obklad
        s0, s1 = P(x0, x1); r = (s1 - s0) / 2; f = np.linspace(0, np.pi, 17); cx = (s0 + s1) / 2
        for sg in (0, 1):
            k = f[:9] if sg == 0 else f[8:]; pol = [(cx + r * np.cos(i), y1 - r + r * np.sin(i)) for i in k]; roh = (s1 if sg == 0 else s0, y1)
            for p, u in zip(pol[:-1], pol[1:]): V = np.array([D.bod(*roh, .03), D.bod(*p, .03), D.bod(*u, .03)]); D.g["dadd"](C(L(70, 50, 40)), (V, np.array([[0, 1, 2], [0, 2, 1]])))
        [B(m2, a, a + .012, y0 + .03, yn - .1, z, z + .006) for a in np.arange(.14, .9, .12)]
    b("okno_klika", x0 + .12, x0 + .15, y0 + .95, y0 + 1.15, z, z + .035); b("okno_klika", x0 + .12, x0 + .24, y0 + 1.06, y0 + 1.08, z + .03, z + .045); b("schody", x0, x1, y0 - .03, y0, -hl - .05, .02)
def garaz(D, P, b, q):
    x0, x1 = q["x"]; y0, y1 = q["y"]; C = D.barva; m = C(q["barva"]); m2 = C(tuple(np.array(q["barva"]) * .7)); D.osteni(L(150, 144, 134), *P(x0, x1), y0, y1, 0, .26)
    b(m, x0, x1, y0, y1, -.26, -.22); n = 5 if q["typ"] == "lamely" else 2
    if q["typ"] == "lamely":
        for i in range(1, n): y = y0 + (y1 - y0) * i / n; b(m2, x0, x1, y - .008, y + .008, -.22, -.214)
        for i in range(n):
            for a in np.linspace(x0, x1, 7)[:-1]: b(m2, a + .06, a + .3, y0 + (y1 - y0) * (i + .5) / n - .004, y0 + (y1 - y0) * (i + .5) / n + .004, -.22, -.216)
    else:                                                                          # starší plechová křídlová vrata
        xm = (x0 + x1) / 2; b(m2, xm - .012, xm + .012, y0, y1, -.22, -.21); [b(m2, a, a + .03, y0, y1, -.22, -.205) for a in (x0, xm - .6, xm + .6, x1 - .03)]; b("okno_klika", xm - .12, xm - .05, y0 + .95, y0 + 1.1, -.22, -.19)
    b("rimsa_det", x0 - .12, x1 + .12, y1, y1 + .1, 0, .03)
def striska(D, P, b, q, K):
    s0, s1 = P(*q["x"]); y, h = q["y"], q["hl"]; c = q["barva"]; C = D.barva; m = C(c); t = q["typ"]
    F = np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]])
    if t == "deska": D.b("rimsa_det", s0, s1, y, y + .09, 0, h); D.b(m, s0 - .02, s1 + .02, y + .09, y + .11, 0, h + .03); return
    if t == "pult":                                                                # tenká šikmá stříška na sloupcích
        y2 = y - .22; A = [(s0, y, 0), (s1, y, 0), (s1, y2, h), (s0, y2, h)]; V = np.array([D.bod(*p) for p in A] + [D.bod(p[0], p[1] + .05, p[2]) for p in A]); D.g["dadd"](m, (V, np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]])))
        D.b("rimsa_det", s0, s1, y2 - .02, y2 + .07, h, h + .03)
        for x in q["sloupky"]: s = P(x, x)[0]; D.tyc("lampa", (s, D.g["_GR"], h - .1), (s, y2, h - .1), .025)
        return
    if t == "oblouk":
        f = np.linspace(0, np.pi / 2, 8); R = [(y + .28 * np.cos(i), h * np.sin(i)) for i in f]
        for p, u in zip(R[:-1], R[1:]): D.g["dadd"](m, (np.array([D.bod(s0, *p), D.bod(s1, *p), D.bod(s1, *u), D.bod(s0, *u)]), F))
        for s in (s0, s1): D.g["dadd"](m, (np.array([D.bod(s, y, 0)] + [D.bod(s, *p) for p in R]), np.array([[0, i, i + 1] for i in range(1, 8)] + [[0, i + 1, i] for i in range(1, 8)])))
        D.b(m, s0, s1, y - .03, y, 0, h); return
    # valba: omítnutá deska zužující se dolů, nahoře nízká krytina
    e = .28; U = [(s0 + e, y - .14, 0), (s1 - e, y - .14, 0), (s1 - e, y - .14, h - e), (s0 + e, y - .14, h - e)]; N = [(s0, y, 0), (s1, y, 0), (s1, y, h), (s0, y, h)]; H = [(s0 + .1, y + .2, 0), (s1 - .1, y + .2, 0), (s1 - .1, y + .2, .12), (s0 + .1, y + .2, .12)]
    D.ctv(K, *U); [D.ctv(K, U[i], U[(i + 1) % 4], N[(i + 1) % 4], N[i]) for i in (1, 2, 3)]; D.b("rimsa_det", s0 - .02, s1 + .02, y, y + .05, 0, h + .02)
    N = [(p[0] + (-.05 if p[0] == s0 else .05), y + .05, p[2] and h + .05) for p in N]
    for i in (1, 2, 3): D.g["dadd"](m, (np.array([D.bod(*p) for p in (N[i], N[(i + 1) % 4], H[(i + 1) % 4], H[i])]), F))
    D.g["dadd"](m, (np.array([D.bod(*p) for p in H]), F))
def arkyr(D, P, S, q, K, eave, de, plech):
    """mělký lomený arkýř: čelo a dvě šikmé strany, každá s oknem nad sebou"""
    x0, x1 = P(*q["x"]); c0, c1 = P(*q["celo"]); h = q["hl"]; y0 = q["y"][0]; y1 = eave - .05; B = [(x0, 0), (c0, h), (c1, h), (x1, 0)]
    for i, (p, u) in enumerate(zip(B[:-1], B[1:])):
        o = D.bod(p[0], 0, p[1]); e = D.bod(u[0], 0, u[1]); t = (e - o) / np.linalg.norm(e - o); n = np.array([-t[2], 0, t[0]]); n = n if n @ D.n > 0 else -n; l = float(np.linalg.norm(e - o))
        M = Dum(D.jm, o, t, n, D.g); M.om = D.om; w = q["sir"][1 if i == 1 else 0]; a = (l - w) / 2; f = box(0, y0, l, y1)
        for v0, v1 in q["okna"]: f = f.difference(box(a, v0, a + w, v1)); M.okno((a, a + w, v0, v1), K, (1, 1) if i == 1 and w > 1 else (1,), hl=.12, ram=q["ram"], pric=q["pric"], parapet=plech, zavoj=False)
        M.deska(K, f, 0)
    yp = q["patka"]; Z = [(x0, 0), (c0, h), (c1, h), (x1, 0)]                        # spodek (u č. 140 šikmá patka)
    for p, u in zip(Z[:-1], Z[1:]): D.ctv(K, (p[0], y0, p[1]), (u[0], y0, u[1]), ((u[0] - x0) * .9 + x0 + .1, yp, 0), ((p[0] - x0) * .9 + x0 + .1, yp, 0))
    D.ctv(K, (x0, y0, 0), (c0, y0, h), (c1, y0, h), (x1, y0, 0)) if yp == y0 else None
def schody(D, P, S, q, G, r):
    """přímé schody od dveří k ulici, podle výšky prahu"""
    yd = q["y"][0]; n = int(round((yd - G) / .175)); s0, s1 = P(q["x"][0] - .15, q["x"][1] + .15)
    if n < 1: return
    h = (yd - G) / n
    for k in range(n): y = yd - h * k; d = .55 + .29 * k; D.b("schody", s0, s1, G - .15, y - .04, 0, d - .02); D.b("tvarnice" if 0 else "schody", s0 - .01, s1 + .01, y - .04, y - .002, 0, d)
    if r.get("zab") and n > 2:
        m = r["zab"]; e = .55 + .29 * (n - 1)
        for s in (s0 + .03, s1 - .03):
            for v in (.92, .5): D.tyc(m, (s, yd + v, .05), (s, yd + v, .5), .018); D.tyc(m, (s, yd + v, .5), (s, G + h + v, e), .018)
            for d, y in ((.05, yd), (.5, yd), (e, G + h)): D.tyc(m, (s, y - .05, d), (s, y + .92, d), .018)

# ---------------------------------------------------------------- předzahrádky (v rovné soustavě ulice, build_v4.py je pak srovná podle chodníků)
DVORY = [(17.0, 35.0), (39.0, 46.0)]                                  # naproti: dvory a rampy místo trávníku, na půlmetrové síti ulice
def v_dvore(x0, x1): return any(x1 > a + .01 and x0 < b - .01 for a, b in DVORY)
_h = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def dvory(g, zed):
    """zed(x) = z průčelí naproti; g = globals() z build_v4.py"""
    ox, cy, dadd, col, add, xs = g["obox"], g["cyl"], g["dadd"], g["col_mat"], g["add"], g["xs"]; X, N, NN = np.array([1., 0, 0]), np.array([0, 0, 1.]), np.array([0, 0, -1.])
    ch = lambda x: float(np.interp(x, xs, (g["ct2"] + .03) * .412 + g["s_out2"] * .588));   # chodník v rovině plotů (z = -19,6)
    na = lambda x: float(np.interp(x, xs, g["s_out1"]))
    
    def B(m, x0, x1, y0, y1, z0, z1):
        V, F = ox(np.zeros(3), X, N, x0, x1, y0, y1, z0, z1)
        if min(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)) > .1: V, F = np.asarray(V)[F].reshape(-1, 3), np.arange(3 * len(F)).reshape(-1, 3)      # silné kusy s ostrou hranou
        dadd(m, (V, F))
    T = lambda m, a, b, r=.02, k=6: dadd(m, cy(list(a), list(b), r, k))
    ICO = g["trimesh"].creation.icosphere(subdivisions=2); rg = np.random.default_rng(138)
    def ker(x, y, z, rx, ry, rz, m): dadd(m, (ICO.vertices * np.array([rx, ry, rz]) * (1 + rg.uniform(-.1, .1, (len(ICO.vertices), 1))) + [x, y + ry * .88, z], ICO.faces.copy()))
    def plocha(m, x0, x1, f, zs=(-19.57, -20.3, -21.0, -21.8, -22.6, -23.4, -24.3, None), krok=.25):
        gx = np.linspace(x0, x1, max(2, int(round((x1 - x0) / krok)) + 1)); nz = len(zs) + 1; V = []            # první řada je čelo k chodníku
        for x in gx:
            zw = zed(x) - .34; zz = [zw if z is None else z for z in zs]; V += [[x, f(x, (zz[0] + 19.6) / (zw + 19.6)) - .3, zz[0]]] + [[x, f(x, (z + 19.6) / (zw + 19.6)), z] for z in zz]
        F = [q for i in range(len(gx) - 1) for j in range(nz - 1) for q in ([i * nz + j, (i + 1) * nz + j, (i + 1) * nz + j + 1], [i * nz + j, (i + 1) * nz + j + 1, i * nz + j + 1])]; add(m, np.array(V), np.array(F))
    def bok(x, f0, z0=-19.9, h=.0, w=.2, m="tvarnice", kryt="sokl"):                # zídka kolmo k ulici, koruna jde podle f0
        zz = np.linspace(z0, zed(x), 6)
        for a, c in zip(zz[:-1], zz[1:]): y = f0((a + c) / 2) + h; B(m, x - w / 2, x + w / 2, -1.2, y - .05, c, a); B(kryt, x - w / 2 - .03, x + w / 2 + .03, y - .05, y, c, a)
    ryc = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)
    # 144 + 142: dlážděný dvůr, šikmý sjezd ke garáži 144, sjezd 142 mezi zídkami
    ploche = lambda m, V, F: dadd(m, (V[F].reshape(-1, 3), np.arange(3 * len(F)).reshape(-1, 3)))       # ostré hrany
    def sjezd(x0, x1, f, yv, lem, zab=None):                                          # rampa s opěrným obrubníkem na hraně k vyššímu dvoru
        plocha("dlazba", x0, x1, f); zz = np.linspace(-19.9, zed(lem), 9); hor = lambda z: yv(lem, (z + 19.6) / (zed(lem) + 19.6)) + .05
        for a, c in zip(zz[:-1], zz[1:]):
            V = np.array([[x, y, z] for x in (lem - .09, lem + .09) for z, y in ((a, -1.2), (a, hor(a)), (c, hor(c)), (c, -1.2))]); ploche("sokl", V, np.array([[1, 5, 6], [1, 6, 2], [1, 6, 5], [1, 2, 6], [0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2], [4, 6, 5], [4, 7, 6], [4, 5, 6], [4, 6, 7]] + ([[0, 4, 5], [0, 5, 1], [0, 5, 4], [0, 1, 5]] if a == zz[0] else [])))
        if zab: q = [(z, hor(z)) for z in np.linspace(-20.9, zed(lem) + .15, 4)]; [T(zab, (lem, y, z), (lem, y + .5, z), .018) for z, y in q]; T(zab, (lem, q[0][1] + .5, q[0][0]), (lem, q[-1][1] + .5, q[-1][0]), .018)
    Y0_ = lambda x, t: ryc(ch(x) + .004, .34, t); plocha("dlazba", 21.15, 27.0, Y0_); sjezd(17.0, 21.15, lambda x, t: ryc(ch(x) + .004, -1.0, _h(t, .05, 1)), Y0_, 21.15)
    Y2 = lambda x, t: ryc(ch(x) + .004, -1.0, _h(t, .05, 1)); plocha("dlazba", 27.0, 30.9, Y2); rov = lambda x: (lambda z: ryc(ch(x) + .004, .34, (z + 19.6) / (zed(x) + 19.6)))
    bok(27.05, rov(27), -20.9, .5); bok(30.9, rov(30.9), -19.9, .3); plocha("trava", 30.9, 31.5, lambda x, t: ryc(ch(x), .34, t) + .15); ker(31.2, .4, -23.3, .32, .34, .6, "zivy_plot3"); ker(31.2, .45, -22.0, .28, .22, .5, "zivy_plot")
    plocha("trava", 15.4, 17.0, lambda x, t: ryc(ch(x), float(g["ground_model"](x, zed(x) + .8)) + .03, t) - .01); bok(17.0, rov(17), -21.4, .1); bok(39.0, lambda z: ryc(ch(39) + .004, .45, (z + 19.6) / (zed(39) + 19.6)), -19.9, .03, .1)
    bok(24.15, rov(24), -21.6, .72); B("tvarnice", 23.0, 24.25, .2, 1.1, -21.9, -21.65); B("sokl", 22.97, 24.28, 1.1, 1.15, -21.93, -21.62)
    po, vi = col((.10, .11, .11)), col((.06, .065, .07))                             # popelnice mezi vchody
    for x in (23.35, 24.75): B(po, x - .27, x + .27, .38, 1.3, -24.35, -23.8); B(vi, x - .3, x + .3, 1.3, 1.38, -24.4, -23.75)
    ci = col(L(150, 74, 58)); plocha("trava", 17.0, 20.2, lambda x, t: ch(x) + .12, (-19.7, -20.5, -21.3)); B(ci, 16.95, 20.35, ch(18) - .2, ch(18) + .26, -19.72, -19.5); B(ci, 20.2, 20.4, .2, ch(19) + .24, -21.4, -19.6); B(ci, 17.0, 20.4, -.6, ch(19) + .2, -21.45, -21.25); [ker(x, ch(18) + .05, -20.5, .5, .32, .45, m) for x, m in ((17.8, "zivy_plot2"), (19.2, "zivy_plot"))]
    # 140: sjezd do garáže, plaňkový plot a branka mezi pískovcovými pilíři
    plocha("dlazba", 32.1, 35.0, Y2); plocha("trava", 31.5, 32.1, lambda x, t: ryc(ch(x), .3, t) + .08); bok(32.1, rov(32), -19.9, .25); bok(35.0, rov(35), -19.9, .3)
    PL = col(L(112, 84, 68)); Z = -19.72
    def pilir(x0, x1, y, m="tvarnice", h=1.0, k="sokl"): B(m, x0, x1, y - .3, y + h, Z - .19, Z + .17); B(k, x0 - .03, x1 + .03, y + h, y + h + .06, Z - .22, Z + .2)
    def planky(x0, x1, y, m, h=.95, s=.085, r=.13, pod=.12, zid="tvarnice"):
        if zid: B(zid, x0, x1, y - .3, y + pod, Z - .1, Z + .1)
        for v in (pod + .2, h - .17): B(m, x0, x1, y + v, y + v + .07, Z - .05, Z - .015)
        for x in np.arange(x0 + .03, x1 - s + .01, r): B(m, x, x + s, y + pod + .03, y + h, Z - .015, Z + .01)
    def sit(x0, x1, y0, y1, m, r=.12):                                              # svařovaná síť v rámu
        for v in (y0, y1 - .04): B(m, x0, x1, v, v + .04, Z - .02, Z + .02)
        for x in (x0, x1 - .04): B(m, x, x + .04, y0, y1, Z - .02, Z + .02)
        for x in np.arange(x0 + r, x1 - .04, r): B(m, x, x + .008, y0, y1, Z - .004, Z + .004)
        for v in np.arange(y0 + r, y1 - .04, r): B(m, x0, x1, v, v + .008, Z - .004, Z + .004)
    planky(35.35, 36.63, ch(36), PL); pilir(36.63, 37.0, ch(37)); planky(37.06, 38.0, ch(37.5), PL, 1.0, pod=.05, zid=None); pilir(38.05, 38.42, ch(38)); pilir(35.0, 35.35, ch(35))
    plocha("dlazba", 37.0, 38.05, lambda x, t: ryc(ch(x) + .035, .16, t), (-19.6, -20.3, -21.0, -21.8, -22.6)); [ker(x, .45, -21.2, .5, .45, .5, m) for x, m in ((35.9, "zivy_plot2"), (36.5, "zivy_plot3"))]
    # 138: branka vlevo, vrata, dvůr klesá doprava ke garáži, podél sjezdu nízké červené zábradlí
    Y3 = lambda x, t: ryc(ch(x) + .004, .45, t); plocha("dlazba", 39.0, 41.9, Y3); CR = col(L(168, 84, 72)); CP = col(L(190, 110, 96)); y = ch(39); sjezd(41.9, 45.6, lambda x, t: ryc(ch(x) + .004, -1.0, _h(t, .05, 1)), Y3, 41.9, CR)
    plocha("trava", 38.3, 39.0, lambda x, t: ryc(ch(x), .3, t) - .02); plocha("trava", 45.6, 46.1, lambda x, t: ryc(ch(x), .3, t) + .1); bok(45.6, rov(45.6), -19.9, .25); B("sokl", 45.5, 46.15, ch(46) - .3, ch(46) + .005, -19.75, -19.5); B("tvarnice", 38.42, 39.05, y - .3, y + .32, Z - .12, Z + .12); sit(38.5, 39.0, y + .36, y + 1.15, CR)
    for x in (39.07, 41.9): B(CR, x - .04, x + .04, y - .2, y + 1.2, Z - .04, Z + .04)
    for x0, x1 in ((41.98, 43.4), (43.45, 44.9), (44.95, 46.1)): y = ch((x0 + x1) / 2); sit(x0, x1, y + .36, y + 1.15, CR); B(CP, x0, x1, y + .05, y + .34, Z - .012, Z + .012); B(CR, x1 - .01, x1 + .05, y - .2, y + 1.18, Z - .03, Z + .03)
    # 136 a 134: nízká betonová zídka, červená síť, branky k domovním dveřím
    be = "plot_sloupek_beton"
    for x0 in np.arange(46.2, 61.0, 2.0):
        y = ch(x0 + 1); br = [q for q in (52.5, 54.7) if x0 - .1 < q < x0 + 2.1]; B(be, x0 - .09, x0 + .09, y - .3, y + 1.05, Z - .09, Z + .09)
        if br: sit(x0 + .12, x0 + 1.88, y + .08, y + 1.05, CR); plocha("dlazba", br[0] - .6, br[0] + .6, lambda x, t: ryc(ch(x) + .035, float(g["ground_model"](x, zed(x) + .8)) + .04, t), krok=.6); continue
        B(be, x0 + .09, x0 + 1.91, y - .3, y + .22, Z - .07, Z + .07); sit(x0 + .12, x0 + 1.88, y + .26, y + 1.0, CR)
    for x in np.arange(46.8, 61, 1.5):
        if min(abs(x - 52.5), abs(x - 54.7)) > .95 and rg.random() < .75: r = rg.uniform(.35, .65); ker(x, float(g["ground_model"](x, -21.4)), rg.uniform(-22.2, -20.7), r, r * .9, r, rg.choice(["zivy_plot", "zivy_plot2", "zivy_plot3"]))
    # 146 a 148: omítnuté pilíře s tmavou hlavou, šedohnědé plaňky, živý plot; u vchodu 146 dva sloupovité túje
    SP = col(L(140, 124, 106)); OM = col(L(206, 196, 176)); Q = np.arange(16.3, -13.2, -3.45)
    for i, x in enumerate(Q):
        y = ch(x); pilir(x - .3, x + .3, y, OM, .88, "kamen")
        if i + 1 < len(Q):
            x0, x1 = Q[i + 1] + .32, x - .32; br = [q for q in (7.65, -7.3) if x0 < q < x1]; yy = ch((x0 + x1) / 2)
            for a, c in ([(x0, br[0] - .62), (br[0] + .62, x1)] if br else [(x0, x1)]):
                if c - a > .2: planky(a, c, yy, SP, .9, .075, .125, .1, OM)
                for q in np.arange(a + .2, c, .5): ker(q, yy, -20.3, .36, .42, .32, rg.choice(["zivy_plot", "zivy_plot3"]))
            if br: planky(br[0] - .55, br[0] + .55, yy, SP, .92, .075, .125, .04, None); plocha("dlazba", br[0] - .6, br[0] + .6, lambda x, t: ryc(ch(x) + .035, float(g["ground_model"](x, zed(x) + .8)) + .06, t), krok=.6)
    for x, h in ((9.1, 1.75), (10.0, 1.2)): y = float(g["ground_model"](x, -23.4)); ker(x, y, -23.4, .5, h, .5, "zivy_plot2"); ker(x, y + h * .9, -23.4, .3, h * .6, .3, "zivy_plot2")
    for x in np.arange(-12, 16, .8):
        if min(abs(x - 7.65), abs(x + 7.3)) > 1 and rg.random() < .55: ker(x, float(g["ground_model"](x, -23.9)), -23.9 + rg.uniform(-.1, .2), .55, .3, .4, rg.choice(["zivy_plot", "zivy_plot3"]))
    # ---- naše strana: 109a lomový kámen s červenokrémovým plotem, 109 otevřená dlažba, 107 pískovcová zídka
    RE, KR = col(L(160, 52, 44)), col(L(214, 204, 172)); z = -5.05; sw = g["stone_wall"]
    def kam(x0, x1, y0, y1, w=.36):
        if w > .4: sw(np.array([x0, 0, z]), N, np.array([-1., 0, 0]), -w / 2, w / 2, y0, y1, .05, int(x0 * 7)); sw(np.array([x1, 0, z]), N, X, -w / 2, w / 2, y0, y1, .05, int(x1 * 7) + 1)
        sw(np.array([0, 0, z - w / 2 - .0]), X, NN, x0, x1, y0, y1, .05, int(x0 * 10)); B("kamen_spara", x0, x1, y0, y1, z - w / 2 - .01, z + w / 2); B("kamen", x0 - .03, x1 + .03, y1, y1 + .07, z - w / 2 - .09, z + w / 2 + .04)
    def tyce(x0, x1, y0, y1, plne=0):
        for v in (y0, y1 - .04): B(RE, x0, x1, v, v + .04, z - .02, z + .02)
        if plne: B(RE, x0, x1, y0, y0 + plne, z - .012, z + .012)
        for i, x in enumerate(np.arange(x0 + .1, x1 - .04, .125)): B(RE if i % 8 == 7 else KR, x, x + .022, y0 + max(plne, .04), y1 - .04, z - .011, z + .011)
    for x0, x1 in ((30.9, 31.5), (33.9, 34.35), (35.27, 35.7), (43.85, 44.75)): kam(x0, x1, na(x0) - .2, na(x0) + 1.5, .42)
    for x0, x1 in ((31.5, 33.9), (35.7, 40.95)): y = na((x0 + x1) / 2); kam(x0, x1, y - .2, y + .5, .3); tyce(x0 + .03, x1 - .03, y + .62, y + 1.34)
    y = na(34.8); tyce(34.4, 35.22, y + .06, y + 1.42, .55); y = na(42.3)
    for x0, x1 in ((41.0, 42.27), (42.33, 43.62)): tyce(x0, x1, y + .06, y + 1.36, .5)
    for x in (40.97, 43.65): B(RE, x - .05, x + .05, y - .1, y + 1.45, z - .05, z + .05)
    def D1(m, x0, x1, z0, z1, e=.022):                                               # dlažba těsně nad trávníkem, s čelem k chodníku
        gx = np.linspace(x0, x1, max(2, int((x1 - x0) / .5) + 1)); V = np.array([[x, na(x) + d, z] for x in gx for d, z in ((-.06, z0), (e, z0), (e, z1))])
        add(m, V, np.array([q for i in range(0, 3 * len(gx) - 3, 3) for k in (0, 1) for q in ([i + k, i + k + 1, i + k + 4], [i + k, i + k + 4, i + k + 3])]))
    D1("dlazba", 34.3, 35.3, -5.34, 2.6); D1("dlazba", 41.0, 43.7, -5.34, -.75); D1("dlazba", 46.2, 52.1, -5.34, -1.0); D1("dlazba", 45.3, 46.2, -4.4, -1.0)
    B("tvarnice", 44.8, 46.15, na(45) - .2, na(45) + .74, z - .15, z + .15); B("sokl", 44.77, 46.18, na(45) + .74, na(45) + .8, z - .19, z + .19); B("tvarnice", 52.1, 52.4, 0, 1.15, -5.2, -1.3); B("sokl", 52.07, 52.43, 1.15, 1.2, -5.23, -1.3); B("tvarnice", 52.0, 52.5, 0, 1.3, -5.4, -4.95); B("sokl", 51.96, 52.54, 1.3, 1.36, -5.44, -4.91)
    for x, zz, r, h, m in ((32.9, -1.0, .8, 2.7, "zivy_plot2"), (33.3, -.6, .6, 2.1, "zivy_plot2"), (32.7, -3.7, .95, 1.3, "zivy_plot"), (36.3, -2.6, .45, .8, "zivy_plot2"), (39.6, -3.3, .6, .5, "zivy_plot3"), (37.9, -3.9, .5, .35, "zivy_plot3"), (44.9, -2.6, .5, .55, "zivy_plot"), (53.2, -3.9, .55, .5, "zivy_plot3"), (54.6, -3.6, .5, .4, "zivy_plot2")): ker(x, na(x), zz, r, h, r, m)
    SE = col(L(176, 180, 180)); Z = z
    for x0 in np.arange(52.6, 77.0, 2.0):                                            # 107, 105, 103: světle šedý plot na nízké zídce
        y = na(x0 + 1); br = [q for q in (59.05, 63.1, 75.7) if x0 <= q < x0 + 2]; B(SE, x0, x0 + .06, y - .1, y + 1.25, Z - .03, Z + .03)
        if br: sit(x0 + .08, x0 + 1.98, y + .06, y + 1.2, SE, .14); D1("dlazba", br[0] - .7, br[0] + .7, -5.34, -1.6); continue
        B("tvarnice" if x0 < 61 else be, x0 + .06, x0 + 2, y - .2, y + .3, Z - .09, Z + .09); sit(x0 + .08, x0 + 1.98, y + .34, y + 1.2, SE, .14)
    for x in np.arange(55.8, 77, 1.5):
        if min(abs(x - q) for q in (59.05, 63.1, 75.7)) > 1 and rg.random() < .7: r = rg.uniform(.35, .7); ker(x, na(x), rg.uniform(-4.3, -3.2), r, r * .9, r, rg.choice(["zivy_plot", "zivy_plot2", "zivy_plot3"]))
