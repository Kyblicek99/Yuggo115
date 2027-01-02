"""Předběžný návrh vytápění celého domu z jedné kotelny ve sklepě: ztráty místností, radiátory v 1. a 2. NP, podlahové topení ve 3. a 4. NP, trasy.
Spuštění ze složky zdroje: python3 scripts/topeni.py   -> ../modely/topeni.json, tabulky vypíše
Souřadnice jsou scénické (x jih, y nahoru, z západ). Metoda: zjednodušené ČSN EN 12831 (prostup s přirážkou 0,05 W/m2K na mosty, větrání 0,5 1/h),
venku -12 °C (Brno), sousední domy vytápěné. Není to projekt."""
import json, math
import shapely
from shapely.geometry import box, LineString, Polygon
TE = -12.; TS = 15.; TG = 10.; CV = .34; N50 = .5; DU = .05
# součinitele prostupu tepla: dnes (cihla 45 cm bez izolace, dvojskla) a po zateplení 20 cm s nástavbou
U = dict(dnes=dict(zed=1.35, okno=1.3, strop=.9), po=dict(zed=.16, okno=.9, strop=0.), nove=dict(zed=.16, okno=.8, strecha=.14), zem=.45, vnitrni=1.5, strop_garaz=1.0)
Y = dict(S=0., A=2.42, B=5.48, C=8.98, D=11.84); V = dict(S=2.35, A=2.63, B=2.64, C=2.5, D=2.5)
# místnost: kód, název, teplota, [obdélníky], délka venkovní zdi, plocha oken, příznaky
def byt(p):
    return [(p + "05", "Obývací pokoj s kuchyní", 20, [(4.33, 2.92, 8.33, 8.30)], 4.0, 4.0), (p + "04", "Pokoj do zahrady", 20, [(.15, 4.72, 4.2, 8.30)], 4.05, 3.08), (p + "06", "Ložnice do ulice", 20, [(4.33, .20, 8.33, 2.60)], 4.0, 3.08),
            (p + "03", "Koupelna", 24, [(.17, 2.95, 2.15, 4.25)], 0, 0), (p + "02", "Chodba", 18, [(2.33, 1.3, 4.23, 4.4)], .7, .91), (p + "07", "WC", 18, [(2.33, .2, 3.4, .98)], 1.1, .95)]
M = [("S01", "Pokoj ve sklepě", 20, [(.33, 4.72, 4.6, 8.30)], 4.3, 2.8), ("S02", "Chodba a WC ve sklepě", 18, [(2.45, .2, 3.3, 4.4)], 0, 0)] + byt("A") + byt("B")
M += [("C1", "Obývací pokoj s kuchyní", 21, [(2.32, -.36, 8.33, 5.99)], 6.0, 5.2), ("C2", "Ložnice", 20, [(2.32, 6.26, 6.59, 9.44)], 4.3, 3.9), ("C3", "Šatna", 18, [(6.67, 6.26, 8.33, 9.44)], 1.7, 1.3), ("C4", "Koupelna", 24, [(.17, 5.8, 2.15, 9.44)], 2.0, 2.4), ("C5", "Vstupní hala a WC", 18, [(.17, 3.05, 2.17, 4.29), (.17, 4.75, 2.17, 5.65)], 0, 0)]
M += [("D1", "Pracovna", 20, [(4.65, .65, 8.33, 2.8), (6.05, 2.8, 8.33, 4.3)], 3.7, 5.0), ("D2", "Pokoj u schodiště", 20, [(.17, 4.75, 4.18, 9.44)], 4.0, 3.9), ("D3", "Pokoj na jih", 20, [(4.32, 4.55, 8.33, 9.44)], 4.0, 3.9), ("D4", "Koupelna", 24, [(2.42, .65, 4.52, 2.8)], 2.1, 1.7), ("D5", "Chodba", 18, [(.17, 2.94, 2.4, 4.29), (2.4, 2.94, 5.95, 4.29)], 0, 0)]
SCHOD = {"03": 2.0, "02": 2.4, "C5": 4., "D5": 2.}       # délka stěny ke schodišti
def ztrata(m, stav):
    k, n, t, R, l, o = m; p = k[0]; S = sum((b - a) * (d - c) for a, c, b, d in R); h = V[p]; u = U["nove"] if p in "CD" else U[stav]; q = 0
    if p == "S": q += (l * 1.2 * .6 - o) * (u["zed"] + DU) * (t - TE) + l * h * .4 * U["zem"] * (t - 5) + S * U["zem"] * (t - 8) * .6
    else: q += max(0, l * (h + .3) - o) * (u["zed"] + DU) * (t - TE)
    q += o * (u["okno"] + DU) * (t - TE)
    if p == "D": q += S * (U["nove"]["strecha"] + DU) * (t - TE)
    if p == "B" and stav == "dnes": q += S * U["dnes"]["strop"] * (t - TE) * .8      # studená půda
    if p == "A" and k[1:] in ("05", "06"): q += S * .85 * U["strop_garaz"] * (t - TG)      # nad garáží
    q += SCHOD.get(k[1:], SCHOD.get(k, 0)) * h * U["vnitrni"] * (t - TS); q += CV * N50 * S * h * (t - TE); return S, q
R = {m[0]: dict(n=m[1], t=m[2], r=m[3], S=round(ztrata(m, "po")[0], 1), po=round(ztrata(m, "po")[1]), dnes=round(ztrata(m, "dnes")[1])) for m in M}
# ---- radiátory: Q pro 1 m délky při 75/65/20 (typ 22 a 21, výška 600), přepočet exponentem 1,3 ----
W1 = {"22": 1700, "21": 1320, "11": 1000}; DEL = [.4, .5, .6, .7, .8, .9, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0]
f = lambda tp, tz, t: (((tp - tz) / math.log((tp - t) / (tz - t))) / 49.83) ** 1.3
P2 = (55, 45); P1 = (70, 55); OT = []
def radiator(k, x, z, osa, y, maxd, podil=1., typ="22"):
    r = R[k]; q = r["po"] * podil; q0 = r["dnes"] * podil; d = next((d for d in DEL if d * W1[typ] * f(*P2, r["t"]) >= q and d * W1[typ] * f(*P1, r["t"]) >= q0), DEL[-1]); d = min(d, maxd)
    OT.append(dict(k=k, typ=typ, d=d, h=.6, p=[x, y, z], osa=osa, W55=round(d * W1[typ] * f(*P2, r["t"])), W70=round(d * W1[typ] * f(*P1, r["t"])))); return OT[-1]
radiator("S01", 2.0, 8.24, "x", .15, 1.8); radiator("S02", 3.24, 3.0, "z", .15, .8, typ="21")
for p in "AB":
    y = Y[p] + .12
    radiator(p + "05", 5.7, 8.24, "x", y, 1.4, .72); radiator(p + "05", 8.27, 4.2, "z", y, 1.2, .28); radiator(p + "04", 2.2, 8.24, "x", y, 2.0); radiator(p + "06", 6.33, .26, "x", y, 2.0); radiator(p + "02", 3.72, .26, "x", y, .6, typ="21"); radiator(p + "07", 2.95, .26, "x", y, .5, typ="11")
    q = R[p + "03"]; OT.append(dict(k=p + "03", typ="žebřík", d=.6, h=1.5, p=[.23, Y[p] + .25, 3.6], osa="z", W55=round(760 * f(*P2, 24)), W70=round(760 * f(*P1, 24))))
# ---- podlahové topení: smyčky 16×2 mm, rozteč 15 cm (koupelny 10 cm), dvojitý had ----
SM = []; LEAD = []
def had(b, s):
    """dvojitý had v obdélníku: přívod a zpátečka vedle sebe, začátek v rohu (x0, z0)"""
    a, c, d, e = b; w = 2 * s; sir = (d - a) >= (e - c); L = (d - a) if sir else (e - c); K = (e - c) if sir else (d - a); n = max(1, int(round(K / w))); g = K / n; P = []
    for i in range(n): q = g * (i + .5); P += [(s, q), (L - s, q)] if i % 2 == 0 else [(L - s, q), (s, q)]
    P = [(a + u, c + v) if sir else (a + v, c + u) for u, v in P]; o = LineString(P).buffer(g / 4, cap_style="flat", join_style="mitre"); r = list(o.exterior.coords)[:-1]
    A = P[0]; B = P[1]; t = math.hypot(B[0] - A[0], B[1] - A[1]); nx, nz = -(B[1] - A[1]) / t * g / 4, (B[0] - A[0]) / t * g / 4; i = min(range(len(r)), key=lambda i: math.dist(r[i], (A[0] + nx, A[1] + nz))); r = r[i:] + r[:i]
    if math.dist(r[1], (A[0] - nx, A[1] - nz)) < .01: r = [r[0]] + r[:0:-1]
    return r
def smycka(k, b, s, cesta, nab=None):
    r = had(b, s); del_ = sum(math.dist(p, q) for p, q in zip(r, r[1:])); priv = 2 * sum(math.dist(p, q) for p, q in zip(cesta, cesta[1:])) + 2 * math.dist(cesta[-1], r[0]); S = (b[2] - b[0]) * (b[3] - b[1])
    SM.append(dict(k=k, S=round(S, 1), s=s, L=round(del_ + priv), l=[[round(x, 3), round(z, 3)] for x, z in r], c=[[round(x, 3), round(z, 3)] for x, z in cesta]))
H = (1.65, 4.18)      # rozdělovač 4. NP ve stěně s průduchy v chodbě
HC = (.22, 3.7)       # rozdělovač 3. NP ve štítové stěně haly za zrcadlem (#391), hned vedle stoupaček
dv = [HC, (2.45, 3.7)]
smycka("C1", (3.05, -.2, 8.15, 1.75), .15, dv + [(2.95, 3.7), (2.95, .0)]); smycka("C1", (3.05, 1.85, 8.15, 3.8), .15, dv + [(3.0, 3.7), (3.0, 2.0)]); smycka("C1", (3.05, 3.9, 7.95, 5.9), .15, dv + [(3.0, 3.7), (3.0, 4.1)])
chod = dv + [(2.7, 3.7), (2.7, 6.5), (2.9, 6.6), (2.9, 7.1)]
smycka("C2", (2.45, 7.05, 6.5, 9.35), .15, chod); smycka("C3", (6.75, 6.9, 7.65, 9.35), .15, chod + [(2.9, 6.95), (6.55, 6.95)])
smycka("C4", (.9, 5.95, 2.1, 9.3), .10, dv + [(2.6, 3.7), (2.6, 6.2), (2.0, 6.2)]); smycka("C5", (.32, 3.15, 2.1, 4.0), .15, [HC, (.35, 3.6)])
ch4 = [H, (1.65, 3.9)]
smycka("D1", (4.75, .75, 8.2, 2.7), .15, ch4 + [(5.0, 3.9), (6.0, 3.6), (6.3, 3.6), (6.3, 2.75)]); smycka("D1", (6.35, 2.85, 8.2, 4.2), .15, ch4 + [(6.2, 3.9), (6.3, 3.6)])
smycka("D2", (.32, 4.95, 3.5, 7.1), .15, ch4 + [(2.95, 3.9), (2.95, 4.85)]); smycka("D2", (.32, 7.2, 3.5, 9.35), .15, ch4 + [(2.95, 3.9), (2.95, 4.85), (3.52, 4.85), (3.52, 7.15)])
smycka("D3", (4.95, 4.65, 8.2, 6.95), .15, ch4 + [(5.3, 3.9), (5.3, 4.6)]); smycka("D3", (4.95, 7.05, 8.2, 9.35), .15, ch4 + [(5.3, 3.9), (5.3, 4.55), (4.9, 4.6), (4.9, 7.0)])
smycka("D4", (3.2, .75, 4.4, 2.7), .10, ch4 + [(3.6, 3.9), (3.6, 2.75)]); smycka("D5", (2.45, 3.0, 5.9, 4.2), .15, ch4)
# výkon podlahy: charakteristika 16×2 v anhydritu 50 mm; dřevo/vinyl R = 0,05, dlažba 0,01; přívod 38 °C, zpátečka 31 °C
KH = {(.15, .05): 4.3, (.15, .01): 5.4, (.10, .01): 6.3}
for k in list(R):
    if k[0] not in "CD": continue
    r = R[k]; L = [s for s in SM if s["k"] == k]; q = 0
    for s in L: u = KH[(s["s"], .01 if s["s"] < .12 or k in ("C5",) else .05)]; dt = (7 / math.log((38 - r["t"]) / (31 - r["t"]))); s["W"] = round(u * dt * s["S"]); q += s["W"]
    r["podl"] = q; r["pokr"] = round(q / r["po"], 2)
# ---- souhrn ----
su = lambda p, s: sum(r[s] for k, r in R.items() if k[0] in p)
C = dict(sklep=su("S", "po"), np1=su("A", "po"), np2=su("B", "po"), np34=su("CD", "po"), po=su("SABCD", "po"), dnes=su("SAB", "dnes"), sklep0=su("S", "dnes"), np1_0=su("A", "dnes"), np2_0=su("B", "dnes"))
C["celkem_bez"] = C["dnes"] + C["np34"]
def dn(W, dt, v=.55):
    m = W / (4186 * dt); return m * 3600, next(((n, d) for n, d in (("18×1", 16), ("22×1", 20), ("28×1,5", 25), ("35×1,5", 32)) if m / 1000 / (math.pi * (d / 2000) ** 2) <= v), ("35×1,5", 32))
def dp(q_lh, d, L):      # tlaková ztráta hladké trubky, voda 35 °C, + 30 % na tvarovky
    v = q_lh / 3.6e6 / (math.pi * (d / 2000) ** 2); Re = v * d / 1000 / .73e-6; lam = 64 / Re if Re < 2300 else .3164 / Re ** .25; return lam * L / (d / 1000) * 994 * v * v / 2 * 1.3 / 1000
for s in SM: s["q"] = round(max(s["W"] * 1.1, 60) / (4.186 * 7) * 3.6); s["dp"] = round(dp(s["q"], 12, s["L"]), 1)
OK = {"R1": C["sklep"] + C["np1"], "R2": C["np2"], "P": C["np34"]}; OK0 = {"R1": C["sklep0"] + C["np1_0"], "R2": C["np2_0"], "P": C["np34"]}
C["okruhy"] = {k: dict(W=OK[k], W0=OK0[k], q=round(dn(OK0[k], 15 if k != "P" else 7)[0]), trubka=dn(OK0[k], 15 if k != "P" else 7)[1][0]) for k in OK}
osob = 8; C["voda"] = dict(osob=osob, l_den=osob * 40, zasobnik=300, kWh=round(300 * 4.186 * 50 / 3600, 1), min25=round(300 * 4.186 * 50 / 3600 / 25 * 60))
hd = 222 * (19 - 4) * 24 / 1000 * .75; kwh = lambda w: round(w / 32 * hd / 100) * 100; C["rok"] = dict(po=kwh(C["po"]), bez=kwh(C["celkem_bez"]), voda=round(osob * 40 * 365 * 4.186 * 45 / 3600 / 100) * 100)
ob = sum(s["L"] for s in SM) * math.pi * .06 ** 2 * 10 / 10 + 14 * 6 + 60; C["objem"] = round(sum(s["L"] for s in SM) * .113 + 15 * 5.5 + 45); C["trubek"] = sum(s["L"] for s in SM)
# ---- trasy ----
PR = lambda x, y, z: [round(x, 3), round(y, 3), round(z, 3)]; T = []
def tr(d, *P, r=.014): T.append(dict(d=d, r=r, l=[PR(*p) for p in P]))
ZP = 4.49      # průduchy ve střední zdi: jen odkouření, ostatní volné
# stoupačky v šachtě v rohu u č. 117 (#247): dnes vede od kotelny do 3. NP, pokračuje do 4. NP
ZS = 4.20; F = dict(kour=1.33, p34=.38, z34=.42, p2=.46, z2=.50, p1=.54, z1=.58, tv=.625, cirk=.665); SACHTA = [.17, 4.10, .69, 4.29]
KX = 1.33; ST = 2.0      # kotel a výška rozvodů pod stropem kotelny
T.append(dict(d="kour", r=.04, l=[PR(KX, 1.75, 4.05), PR(KX, 1.95, 4.05), PR(KX, 1.95, ZP), PR(KX, 15.6, ZP)]))
SB = [(2.02, y) for y in (0,)]
# rozdělovač v kotelně na východní stěně výklenku u kotle
RX = [1.75, 1.88, 2.01]; RY = 1.25; RZ = 4.17
for i, (n, x) in enumerate(zip(("R1", "R2", "P"), RX)): pass
tr("priv", (1.45, 1.0, 4.1), (1.45, .85, 4.1), (1.72, .85, 4.1), (1.72, RY, 4.1), r=.014); tr("zpet", (1.21, 1.0, 4.1), (1.21, .75, 4.1), (1.62, .75, 4.1), (1.62, RY - .25, 4.1), r=.014)
tr("priv", (1.55, 1.0, 4.12), (1.55, .92, 4.12), (1.02, .92, 4.0), (1.02, 1.05, 3.9)); tr("zpet", (1.12, 1.0, 4.12), (1.12, .6, 4.1), (1.02, .6, 3.9))
# stoupačky: sklep + 1. NP pod stropem, 2. NP a nástavba průduchy
def vedeni(p, z, x, y1, r=.011):
    q = 3.97      # pod stropem před kouřovodem
    tr(p, (x[0], RY + .1, 4.1), (x[0], ST, 4.1), (x[0], ST, q), (x[1], ST, q), (x[1], ST, ZS), (x[1], y1, ZS), r=r); tr(z, (x[0] + .06, RY - .15, 4.1), (x[0] + .06, ST - .07, 4.1), (x[0] + .06, ST - .07, q), (x[2], ST - .07, q), (x[2], ST - .07, ZS), (x[2], y1 - .08, ZS), r=r)
vedeni("priv", "zpet", (RX[0], F["p1"], F["z1"]), Y["A"] + .1); vedeni("priv", "zpet", (RX[1], F["p2"], F["z2"]), Y["B"] + .1); vedeni("ppriv", "pzpet", (RX[2], F["p34"], F["z34"]), Y["D"] + .1, .014)
for p in "CD":      # ze šachty v podlaze k rozdělovačům
    if p == "C":      # krátká přípojka od stoupaček přímo do výklenku za zrcadlem
        for d, x, o in (("ppriv", F["p34"], 0.), ("pzpet", F["z34"], .06)): tr(d, (x, Y[p] - .05, ZS), (x, Y[p] - .05, 3.86 - o), (.11, Y[p] - .05, 3.86 - o), (.11, Y[p] + .5, 3.86 - o), r=.014)
        continue
    for d, x, o in (("ppriv", F["p34"], 0.), ("pzpet", F["z34"], .06)): tr(d, (x, Y[p] - .05, ZS), (x, Y[p] - .05, 4.12 - o), (1.36 + o, Y[p] - .05, 4.12 - o), (1.36 + o, Y[p] - .05, 4.25), (1.36 + o, Y[p] + .34, 4.25), r=.014)
ZT = ZS
tr("tv", (.62, 1.72, 3.9), (.62, ST + .06, 3.9), (F["tv"], ST + .06, 3.9), (F["tv"], ST + .06, ZT), (F["tv"], Y["D"] + .4, ZT), r=.011); tr("cirk", (.8, 1.2, 3.85), (.95, 1.2, 3.85), (.95, ST, 3.85), (F["cirk"], ST, 3.85), (F["cirk"], ST, ZT), (F["cirk"], Y["D"] + .4, ZT), r=.007); tr("sv", (.62, .2, 3.6), (.62, .2, 3.35), (1.9, .2, 3.35), (1.9, .2, 3.0), r=.011)
# ležaté rozvody radiátorů: po obvodu podlaží v podlahové liště, ve sklepě pod stropem
def patro(y, start):
    for d, o in (("priv", 0.), ("zpet", .05)):
        yy = y + .05 + o; x = start + (0 if d == "priv" else .04)
        tr(d, (x, yy, ZS), (x, yy, 4.76), (.22 + o, yy, 4.76), (.22 + o, yy, 8.22 - o), (4.12, yy, 8.22 - o), (4.40, yy, 8.22 - o), (8.25 - o, yy, 8.22 - o), (8.25 - o, yy, 4.2), r=.009); tr(d, (x, yy, ZS), (2.40 + o, yy, ZS), (2.40 + o, yy, .32 + o), (4.18, yy, .32 + o), (4.40, yy, .32 + o), (6.6, yy, .32 + o), r=.009)
        tr(d, (x, yy, ZS), (.22 + o, yy, ZS), (.22 + o, yy, 3.75 - 6 * o), r=.009)
patro(Y["B"], F["p2"]); patro(Y["A"], F["p1"])
for d, x, o in (("priv", F["p1"], 0.), ("zpet", F["z1"], .06)): yy = ST - o * 7 / 6; tr(d, (x, yy, ZS), (x, yy, 4.8), (.4 + o, yy, 4.8), (.4 + o, .08 + o, 4.8), (.4 + o, .08 + o, 8.2), (1.5, .08 + o, 8.2), r=.009)
# přípojky ke smyčkám podlahy
for s in SM:
    y = Y[s["k"][0]] - .045; c = s["c"] + [s["l"][0]]
# zařízení: kvádry [x0,y0,z0,x1,y1,z1], válce [x,y0,z,r,h]
Z = [dict(d="kotel", kv=[KX - .22, 1.0, 3.93, KX + .22, 1.75, 4.25]), dict(d="zasobnik", va=[.68, .08, 3.88, .31, 1.62]), dict(d="rozdelovac", kv=[1.66, RY - .3, 4.0, 2.14, RY - .22, 4.08]), dict(d="rozdelovac", kv=[1.66, RY, 4.0, 2.14, RY + .08, 4.08]), dict(d="expanze", va=[1.98, .1, 3.98, .17, .42]), dict(d="expanze", va=[1.62, .1, 4.03, .13, .36])]
Z.append(dict(d="sachta", kv=[SACHTA[0], ST + .1, SACHTA[1], SACHTA[2], Y["D"] + .75, SACHTA[3]]))
Z.append(dict(d="rozpodl", kv=[.065, Y["C"] + .42, 3.25, .17, Y["C"] + 1.0, 3.95])); Z.append(dict(d="rozpodl", kv=[1.28, Y["D"] + .3, 4.27, 2.03, Y["D"] + .95, 4.38]))
for x in RX: Z.append(dict(d="cerpadlo", va=[x, RY + .2, 4.1, .05, .13]))
# ---- studie: tepelné čerpadlo místo plynového kotle (#253) ----
# z="k" je jen u kotle, z="t" jen u čerpadla; jednotka stojí v kačírku u zahradní fasády mezi sloupem a zídkou rampy, pod balkonem 1. NP (spodek +2,20 scény)
for z in Z:
    if z["d"] == "kotel": z["z"] = "k"
for t in T:
    if t["d"] == "kour": t["z"] = "k"
TCX, TCZ = (4.60, 5.90), (8.95, 9.38); TCY = (1.40, 2.12)
Z += [dict(d="venkovni", z="t", kv=[TCX[0], TCY[0], TCZ[0], TCX[1], TCY[1], TCZ[1]]), dict(d="hydro", z="t", kv=[KX - .22, 1.0, 3.93, KX + .22, 1.75, 4.25]), dict(d="aku", z="t", va=[1.25, .08, 4.0, .19, .47])]
for i, (d, o) in enumerate((("tcpriv", 0.), ("tczpet", .09))):      # za jednotkou ke zdi, skrz zeď a pod stropem sklepa do kotelny
    tr(d, (4.95 - o, 1.52, 8.95), (4.95 - o, 1.52, 8.83 + o / 3), (4.40 - o, 1.52, 8.83 + o / 3), (4.40 - o, 1.52, 8.18), (4.40 - o, 2.2, 8.18), (4.40 - o, 2.2, 4.95 + o), (1.22 + o, 2.2, 4.95 + o), (1.22 + o, 2.02, 4.95 + o), (1.22 + o, 2.02, 4.1), (1.22 + o, 1.75, 4.1), r=.018); T[-1]["z"] = "t"
ST_, SV_, ETA = 3.6, 2.7, .92; el = C["rok"]["po"] / ST_ + C["rok"]["voda"] / SV_; ply = (C["rok"]["po"] + C["rok"]["voda"]) / ETA
r_ = math.dist((5.25, 1.7, 9.2), (8.48, 3.0, 9.2)); hl = lambda Lw, Q: round(Lw + 10 * math.log10(Q / (4 * math.pi * r_ ** 2)))      # hluk na hranici s č. 113, jednotka u zdi a pod balkonem
C["tc"] = dict(kW=8, kWh=round(el / 100) * 100, plyn=round(ply / 100) * 100, topfaktor=round((C["rok"]["po"] + C["rok"]["voda"]) / el, 1), pomer=round(ply / el, 1), r=round(r_, 1), h55=[hl(55, 4), hl(55, 8)], h50=[hl(50, 4), hl(50, 8)])
O = dict(mistnosti=R, radiatory=OT, smycky=SM, trubky=T, zarizeni=Z, cisla=C, Y=Y); json.dump(O, open("../modely/topeni.json", "w"), ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    for k, r in R.items(): print(f"{k:4} {r['n'][:26]:26} {r['t']} °C {r['S']:5} m²  dnes {r['dnes']:5} W  po {r['po']:5} W ({r['po'] / r['S']:.0f} W/m²)", f"podlaha {r['podl']} W, {r['pokr'] * 100:.0f} %" if "podl" in r else " + ".join(f"{o['typ']} {o['d']:.1f} m {o['W55']}/{o['W70']} W" for o in OT if o["k"] == k))
    for s in SM: print(s["k"], s["S"], "m²", s["L"], "m", s["W"], "W", s["q"], "l/h", s["dp"], "kPa")
    print(json.dumps(C, ensure_ascii=False, indent=1)); import os; print(os.path.getsize("../modely/topeni.json"))
