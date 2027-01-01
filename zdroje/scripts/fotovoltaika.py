"""Návrh fotovoltaiky na ploché střeše a odhad výroby (hlášení #159) -> ../modely/fotovoltaika.json, kreslí ji fotovoltaika.js.
Spouští se ze zdroje/ po build_house_v6.py a build_v4.py. Záření a teploty jsou dlouhodobé průměry NASA POWER pro okolí Brna (slunce_brno.json).
Přímé slunce po 30 minutách se stíněním okolními domy, komínem, atikou, stromy a řadami panelů mezi sebou; stín na třetině panelu vyřadí celou třetinu."""
import json, numpy as np, trimesh
from multiprocessing import Pool
LAT = np.radians(49.2); UX, UY, VX, VY = -.0892, -.9960, -.9960, .0892              # natočení domu, stejné jako v index.html
PA, PB, WP = 1.762, 1.134, 450; ROOF = 14.93; MEZ = .02                              # panel 1762 x 1134 mm, 450 Wp; mezera mezi panely
STR = (.32, 8.18, 1.65, 9.30); OBST = [(2.63, 5.13, 2.968, 4.268, 15.07), (.32, 2.19, 4.53, 5.02, 15.65)]     # střecha mezi atikami, světlík a komín
KL = json.load(open("slunce_brno.json")); G, D, TA = (np.array(KL[k]) for k in "GDT")
DNY, DNU = (17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344), (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
ZTRATY, TK, SLABE = .14, -.0029, .02                                                 # měnič, kabely, špína a nesoulad 14 % jako ve výchozím PVGIS; teplotní součinitel; slabé světlo
def slunce(n, h):
    d = np.radians(-23.44) * np.cos(2 * np.pi * (n + 10) / 365); H = np.radians(15 * (h - 12)); e = np.arcsin(np.sin(LAT) * np.sin(d) + np.cos(LAT) * np.cos(d) * np.cos(H))
    a = np.arctan2(np.sin(H), np.cos(H) * np.sin(LAT) - np.tan(d) * np.cos(LAT)); E, N = -np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e); return e, np.array([E * UX + N * UY, np.sin(e), E * VX + N * VY])
# panel: střed, směr spádu (jednotkový vodorovný vektor dolů po panelu), sklon, výška spodní hrany nad střechou
def panel(x, z, sx, sz, tilt, low=.10):
    b = np.radians(tilt); q = np.array([sx * np.cos(b), -np.sin(b), sz * np.cos(b)]); p = np.array([-sz, 0, sx], float); n = np.cross(p, q); n *= np.sign(n[1])
    return dict(c=np.array([x, ROOF + low + PB / 2 * np.sin(b), z]), q=q, p=p, n=n, t=tilt)
def rada(xs, z0, k, tilt): return [panel(xs, z0 + PA / 2 + i * (PA + MEZ), 1, 0, tilt) for i in range(k)]             # řada na jih: delší strana podél Z
def dvojice(x0, k, zs, tilt):                                                          # dvojice hřebenem k sobě: spád na východ a na západ, delší strana podél X
    d = PB * np.cos(np.radians(tilt)) / 2 + .02; return [panel(x0 + PA / 2 + i * (PA + MEZ), zs + s * d, 0, s, tilt) for i in range(k) for s in (-1, 1)]
def navrhy():
    h = PB * np.cos(np.radians(15)) / 2
    a = [panel(7.93 - h - r * 2 * h - r * .02, 3.62 + PA / 2 + i * (PA + MEZ), 1, 0, 15) for r in (0, 1) for i in range(3)]        # jeden stůl jako v modelu majitele: horní řada navazuje na spodní
    for p in a[3:]: p["c"][1] += PB * np.sin(np.radians(15))
    j = rada(7.14, 2.95, 3, 10) + rada(5.82, 2.95, 3, 10) + rada(4.40, 4.75, 2, 10) + rada(2.98, 4.75, 2, 10) + rada(1.40, 5.25, 2, 10)
    v = dvojice(2.36, 3, 5.62, 10) + dvojice(.62, 4, 7.93, 10) + dvojice(5.75, 1, 3.15, 10)
    return [dict(id="model", nazev="Jako v modelu", popis="jeden stůl na jih, sklon 15°", P=a), dict(id="jih", nazev="Řady na jih", popis="pět nízkých řad, sklon 10°", P=j), dict(id="vz", nazev="Východ a západ", popis="dvojice hřebenem k sobě, sklon 10°", P=v)]
def rohy(p): return np.array([p["c"] + s * p["p"] * PA / 2 + t * p["q"] * PB / 2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def kontrola(v):
    from shapely.geometry import Polygon, box
    R = [Polygon(rohy(p)[:, [0, 2]]) for p in v["P"]]; k = min(min(r.bounds[0] - STR[0], STR[1] - r.bounds[2], r.bounds[1] - STR[2], STR[3] - r.bounds[3]) for r in R)
    o = min(r.distance(box(b[0], b[2], b[1], b[3])) for r in R for b in OBST); m = max(a.intersection(b).area for i, a in enumerate(R) for b in R[:i]); assert m < 1e-3 and o > .1, (v["id"], m, o)
    return round(float(k), 2), round(float(o), 2)
def tris():
    o = []
    for f, r in (("viz/house_v6.glb", 30), ("viz/context_v4.glb", 150)):
        for g in trimesh.load(f).dump():
            if g.metadata.get("name", "").startswith("lod2_dnesni") or getattr(g.visual.material, "name", "").startswith(("solar", "strecha_kacirek")): continue      # skrytý dnešní dům a panely z modelu
            T = np.asarray(g.triangles); c = T.mean(1); o.append(T[(np.hypot(c[:, 0] - 4.2, c[:, 2] - 5.5) < r) & (T[:, :, 1].max(1) > ROOF + .07)])
    return np.concatenate(o)
def zasah(T, O, d):                                                                   # pro každý bod O: stíní mu některý trojúhelník ve směru d?
    A, U, V = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; P = np.cross(d, V); det = (U * P).sum(1); i = 1 / np.where(abs(det) < 1e-9, np.inf, det); r = np.zeros(len(O), bool)
    for k, o in enumerate(O):
        w = o - A; u = (w * P).sum(1) * i; m = np.nonzero((u >= 0) & (u <= 1))[0]; Q = np.cross(w[m], U[m]); v = (Q @ d) * i[m]; t = (V[m] * Q).sum(1) * i[m]; r[k] = ((v >= 0) & (u[m] + v <= 1) & (t > .02)).any()
    return r
def koruny(S, O, d, listi):
    w = S[None, :, :3] - O[:, None]; b = w @ d; h = ((w ** 2).sum(2) - b ** 2 < S[:, 3] ** 2) & (b > 0); return np.where(h.any(1), .2 if listi else .65, 1.)
def mesic(a):
    k, V, T, S = a; n = DNY[k]; P = V["P"]; N = len(P); hs = np.arange(.25, 24, .5); out = np.zeros(48); bez = np.zeros(48); e0 = 1 + .033 * np.cos(2 * np.pi * n / 365)
    G0 = np.array([max(0, np.sin(slunce(n, h)[0])) for h in hs]) * 1361 * e0; r = [rohy(p) for p in P]; T = np.concatenate([T] + [np.array([q[[0, 1, 2]], q[[0, 2, 3]]]) for q in r])
    O = np.concatenate([[p["c"] + p["n"] * .03 + s * p["p"] * PA + t * p["q"] * PB for t in (-.34, 0, .34) for s in (-.4, -.14, .14, .4)] for p in P]); nn = np.array([p["n"] for p in P]); beta = np.radians([p["t"] for p in P])
    for i, h in enumerate(hs):
        H = int(h); m = G0[2 * H:2 * H + 2].mean()
        if G0[i] < 5 or m < 5 or G[H, k] <= 0: continue
        g = G[H, k] / m * G0[i]; df = min(D[H, k] / G[H, k], 1) * g; e, d = slunce(n, h); se = max(np.sin(e), .05); bh = g - df; dni = min(bh / se, 900); A = dni / (1361 * e0)
        cs = np.maximum(nn @ d, 0); f = np.where(zasah(T, O, d), 0, koruny(S, O, d, 3 <= k <= 9)).reshape(N, 3, 4).min(2).mean(1); iam = 1 - .05 * (1 / np.maximum(cs, .1) - 1)
        for F, X in ((f, out), (np.ones(N), bez)):
            I = dni * cs * iam * F + df * (A * cs / se * F + (1 - A) * (1 + np.cos(beta)) / 2 * .97) + g * .2 * (1 - np.cos(beta)) / 2
            tc = TA[H, k] + 2 + 28 * 1.4 * I / 1000; X[i] = (I / 1000 * WP / 1000 * (1 + TK * (tc - 25)) * (1 - SLABE) * (1 - ZTRATY)).sum()
    return out, bez
if __name__ == "__main__":
    T = tris(); S = np.array([[t["x"] + c[0], t["y"] + c[1], t["z"] + c[2], c[3]] for t in json.load(open("../modely/stromy.json")) for c in t["cl"] if np.hypot(t["x"] - 4, t["z"] - 5) < 90 and t["y"] + c[1] + c[3] > ROOF]).reshape(-1, 4)
    print(len(T), "trojúhelníků a", len(S), "shluků listí nad střechou"); vys = []
    with Pool(3) as pool:
        for V in navrhy():
            kr, ob = kontrola(V); R = pool.map(mesic, [(k, V, T, S) for k in range(12)]); mes = [round(float(a.sum() * .5 * d)) for (a, b), d in zip(R, DNU)]; bez = sum(b.sum() * .5 * d for (a, b), d in zip(R, DNU)); n = len(V["P"]); kwp = n * WP / 1000; rok = sum(mes)
            print(V["nazev"], n, "panelů", kwp, "kWp", rok, "kWh/rok", round(rok / kwp), "kWh/kWp, stín ubere", round(100 * (1 - rok / bez), 1), "%, od kraje", kr, "m, od překážek", ob, "m", mes, flush=True)
            vys.append(dict(id=V["id"], nazev=V["nazev"], popis=V["popis"], n=n, kwp=round(kwp, 2), rok=rok, mes=mes, stin=round(100 * (1 - rok / bez), 1), den=[[round(float(R[k][0][2 * h:2 * h + 2].mean()), 2) for h in range(24)] for k in (5, 11)],
                            P=[[*np.round(p["c"], 3).tolist(), *np.round(p["q"], 4).tolist(), *np.round(p["p"], 4).tolist()] for p in V["P"]]))
    json.dump(dict(panel=[PA, PB, WP], varianty=vys), open("../modely/fotovoltaika.json", "w"), ensure_ascii=False, separators=(",", ":"))
