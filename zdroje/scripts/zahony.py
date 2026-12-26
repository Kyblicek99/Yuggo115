"""Trvalkové záhony: plány (rozložení rostlin 0..1) přenese na skutečné tvary záhonů v zahradě.
použití: python3 scripts/zahony.py CESTA/plany.json   (plány jsou licencovaný podklad majitele, do repozitáře nepatří)
výstup: ../modely/zahony.json (jen výsledné rozmístění v zahradě a počty)
Každý úsek má kolem 6 m2 a dostane jeden celý plán s přesným počtem kusů. u = zleva doprava při pohledu z cesty, v = od cesty k plotu."""
import sys, json, base64, struct, numpy as np
from scipy import ndimage as nd
from skimage import measure
from shapely.geometry import Polygon
PL = {v["nazev"]: v for v in json.load(open(sys.argv[1])).values()}
C = np.load("garden_code.npy").copy(); H = np.load("garden_H.npy"); S = .08
GX = np.arange(.1, 8.45, S); GZ = np.arange(9.05, 50, S); gx, gz = np.meshgrid(GX, GZ)
C[(gx > 4.3) & (gz < 10.15)] = 1; C[(gx > 5.95) & (gx < 7.9) & (gz > 10.1) & (gz < 15.6)] = 1       # same corrections as build_house_v6.py
C[(gx > .6) & (gx < 3.3) & (gz < 11) & (C == 1)] = 2; C[(gx > .2) & (gx < 3.3) & (gz < 10.2) & (C == 0)] = 2
b = base64.b64decode(json.load(open("../modely/oslun_zahrady.json"))["b"]); nx, nz = struct.unpack("<HH", b[:4]); N = nx * nz; o = 4 + 2 * N
D = np.frombuffer(b[o:o + N], np.uint8).reshape(nx, nz); o += N
sun = np.stack([np.frombuffer(b[o + k * N:o + k * N + N], np.uint8).reshape(nx, nz) for k in range(6)]).mean(0) / 10
w = nd.gaussian_filter((D == 2) * 1., 1); s = nd.gaussian_filter(sun * (D == 2), 1) / np.maximum(w, 1e-6)
SUN = nd.map_coordinates(s, [(gx - .1) / .2, (gz - .3 - 8.75) / .2], order=1, mode="nearest")
Hn = np.where(np.isnan(H), -9, H); mask = (C == 2) & ~np.isnan(H) & (np.hypot(*np.gradient(nd.median_filter(Hn, 3), S)) < 1); mask = nd.binary_opening(mask, iterations=2)
for tr in json.load(open('../modely/stromy.json')):                                                  # keep the trunks free
    mask &= np.hypot(gx - tr['x'], gz - .3 - tr['z']) > .16
top = gx > np.interp(gz, [9, 20, 22, 33, 41.6], [6.8, 6.0, 4.6, 2.6, 2.6])
ang = np.mod(np.arctan2(gx - 5.4, -(gz - 37.2)) + 1.2, 2 * np.pi)
ZP, KS, PA, OM, PT, RK, KP, MZ = "Trvalkový živý plot 2", "Kvetoucí stín", "Pohádkový les", "Odpočinek na mezi", "Pastelový záhon – teplé barvy", "Roztančený kuličkový záhon", "Klidný paraván", "Záhon pro malou zahradu I"
CH = [("severní pás", mask & ~top, gz, [KS, KP, OM, KP, ZP, PT, RK, MZ, ZP, KP, OM]),
      ("jižní pás", mask & top & (gz < 33.2), gz, [PA, KS, PA, KS]),
      ("u ohniště", mask & top & (gz >= 33.2), ang, [RK, OM, KP, PT, OM])]
MIN, MAX = {KS: 0, PA: 0, OM: 2.9, KP: 2.0, ZP: 3, PT: 5.2, RK: 6, MZ: 5}, {KS: 4, PA: 3.2, OM: 6, KP: 5.5, ZP: 8, PT: 9, RK: 9, MZ: 9}
open_ = nd.binary_dilation((C != 2) & (gz < 41.6), iterations=2)                               # paths, lawn, fire pit = side people look from
edge = (gx < .2) | (gx > 8.34) | ((gz > 41.35) & (gz < 41.7))                                       # fences and the far end = back
dF, dB = nd.distance_transform_edt(~open_) * S, nd.distance_transform_edt(~edge) * S
rng = np.random.default_rng(115); out = []; bad = []
def place(m, plan, u_dir=None, front=None):
    """equal-area coordinates (u, v) of the patch m, then every plant goes to the free cell with the closest (u, v)"""
    i, j = np.nonzero(m); P = np.column_stack([gx[m], gz[m]]); v0 = front[m] if front is not None else (dF / (dF + dB + 1e-6))[m]
    A = np.column_stack([P - P.mean(0), np.ones(len(P))]); g = np.linalg.lstsq(A, v0, rcond=None)[0][:2]; f = g / (np.linalg.norm(g) + 1e-9)
    r = np.array([-f[1], f[0]])                                                                       # right-hand side of a viewer looking along f (x south, z west)
    ev, E = np.linalg.eigh(np.cov(P.T)); L = E[:, 1] * (1 if E[:, 1] @ r >= 0 else -1)                       # long axis of the patch, oriented like r
    t = P @ (L if ev[1] > 1.6 * ev[0] else r); n = len(P); u = np.argsort(np.argsort(t)) / (n - 1); v = np.zeros(n); q = 14; e = np.linspace(0, 1.0001, q + 1); c = (e[1:] + e[:-1]) / 2
    V = np.stack([np.searchsorted(np.sort(v0[np.abs(u - k) <= .06]), v0) / max(1, (np.abs(u - k) <= .06).sum()) for k in c])
    kk = np.clip((u - c[0]) / (c[1] - c[0]), 0, q - 1.001); a = kk.astype(int); v = V[a, np.arange(n)] * (1 - kk + a) + V[a + 1, np.arange(n)] * (kk - a)
    ln = np.sqrt(n * S * S); W, dp = (plan["rozmer"][0], plan["rozmer"][1]); asp = np.array([np.sqrt(W / dp), np.sqrt(dp / W)]) * ln
    inner = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1][m] * S; X = []; sp = []
    for sp_, pu, pv, mult in sorted(plan["body"], key=lambda b: b[3]):
        d = np.hypot((u - pu) * asp[0], (v - pv) * asp[1]) + np.where(inner < .1, .6, 0)
        if mult == 1: X.append(P[np.argmin(d)]); sp.append(sp_)
        else:                                                                                           # a clump of bulbs
            c0 = P[np.argmin(d)]
            for k in range(mult): a_ = 6.283 * (k + rng.random() * .5) / mult; X.append(c0 + np.array([np.cos(a_), np.sin(a_)]) * rng.uniform(.05, .10)); sp.append(sp_)
    X = np.array(X); big = np.array([x not in BULB for x in sp])
    want = np.where(big, .8 * np.sqrt(n * S * S / max(1, big.sum())), .07)
    for it in range(60):                                                                                # push apart plants that ended up too close, stay inside the bed
        dd = X[:, None] - X[None]; q_ = np.hypot(dd[..., 0], dd[..., 1]) + np.eye(len(X)) * 9; need = np.where(big[:, None] & big[None], np.minimum(want[:, None], want[None]), .06)
        push = np.where(q_ < need, (need - q_) / 2, 0)[..., None] * dd / q_[..., None]; X = X + push.sum(1) * .5
        k = np.argmin((X[:, None, 0] - P[None, :, 0]) ** 2 + (X[:, None, 1] - P[None, :, 1]) ** 2 + np.where(inner < .1, .02, 0)[None], 1); far = (np.hypot(*(X - P[k]).T) > S * .8) | (inner[k] < .1); X[far] = P[k][far]
    return X, sp
BULB = {"al_purple", "camassia_c", "camassia_l", "puschkinia", "nar_thalia", "hyac", "tul_green", "anem_blanda", "tul_sylv", "nar_lososovy", "tul_ruz", "tul_bily", "al_sphaer", "tul_lili", "al_atro", "al_nigrum"}
Hs = nd.median_filter(Hn, 3); yat = lambda x, z: float(nd.map_coordinates(Hs, [[(z - 9.05) / S], [(x - .1) / S]], order=1, mode="nearest")[0])
def outline(m):
    g = nd.gaussian_filter(np.pad(np.kron(m, np.ones((2, 2))), 4), 1.0); c = max(measure.find_contours(g, .5), key=len) - 4
    p = Polygon([(GX[0] - S / 2 + (x + .5) * S / 2, GZ[0] - S / 2 + (z + .5) * S / 2) for z, x in c]).buffer(0)
    p = max(getattr(p, "geoms", [p]), key=lambda q: q.area).buffer(-.02).simplify(.02); p = max(getattr(p, "geoms", [p]), key=lambda q: q.area); return list(p.exterior.coords)
num = {}
for where, m0, par, plans in CH:
    qs = np.sort(par[m0]); k = len(plans); cut = [qs[int(len(qs) * i / k)] for i in range(k)] + [1e9]
    for i, nm in enumerate(plans):
        m = m0 & (par >= cut[i]) & (par < cut[i + 1]); lb, n = nd.label(m)
        if n > 1:                                                                                      # loose bits stay mulch
            sz = np.bincount(lb.ravel()); sz[0] = 0; keep = [q for q in range(1, n + 1) if sz[q] * S * S > .8]; m = np.isin(lb, keep)
        h = SUN[m]; mean = float(h.mean()); num[nm] = num.get(nm, 0) + 1; X, sp = place(m, PL[nm])
        got = {}; [got.__setitem__(x, got.get(x, 0) + 1) for x in sp]; assert got == PL[nm]["pocty"], (nm, got)
        if not MIN[nm] <= mean <= MAX[nm]: bad.append((nm, round(mean, 1)))
        lbs = [outline(lb == q) for q in range(1, n + 1) if (lb == q).sum() * S * S > .8] if n > 1 else [outline(m)]
        out.append(dict(id=len(out) + 1, plan=nm, kus=num[nm], misto=where, slunce=round(mean, 1), slunce_od=round(float(np.percentile(h, 10)), 1), slunce_do=round(float(np.percentile(h, 90)), 1), plocha=round(m.sum() * S * S, 1), dil=1,
            okraj=[[[round(x, 2), round(yat(x, z), 2), round(z - .3, 2)] for x, z in l] for l in lbs], rostliny=[[a, round(float(p[0]), 2), round(yat(*p), 2), round(float(p[1]) - .3, 2)] for a, p in zip(sp, X)]))
        print(out[-1]["id"], nm, where, out[-1]["plocha"], "m2, slunce", out[-1]["slunce"], (out[-1]["slunce_od"], out[-1]["slunce_do"]), len(X), "ks, casti", n)
# small bed in front of the house, east side: morning sun -> Klidný paraván, 40 % of the plan (corten outline from build_house_v6.py)
fz = np.linspace(-4.25, -.56, 38); fx = nd.gaussian_filter1d(np.interp(fz, [-4.25, -3.70, -3.40, -3.10, -2.75, -2.40, -2.05, -.56], [.76, .76, .735, .68, .595, .53, .505, .50]), 1.5, mode="nearest")
fr = ["molinia"] * 2 + ["gillenia"] + ["heuchera"] * 3 + ["hosta_guac"] * 2 + ["carex_kyoto"] * 3 + ["carex_mont"] * 5; order = "carex_mont carex_kyoto heuchera carex_mont hosta_guac carex_mont gillenia carex_kyoto heuchera carex_mont molinia hosta_guac carex_mont heuchera carex_kyoto molinia".split()
assert sorted(fr) == sorted(order); L = []
for k, a in enumerate(order):
    z = -4.25 + 3.69 * (k + .5) / len(order); wd = float(np.interp(z, fz, fx)) - .13; L.append([a, round(.13 + wd * (.32 if k % 2 else .68), 2), .985, round(float(z), 2)])
for a, n in (("puschkinia", 12), ("hyac", 12), ("tul_sylv", 12)):
    for k in range(n): z = rng.uniform(-4.12, -.7); wd = float(np.interp(z, fz, fx)) - .13; L.append([a, round(.13 + wd * rng.uniform(.15, .85), 2), .985, round(float(z), 2)])
out.append(dict(id=len(out) + 1, plan=KP, kus=num[KP] + 1, misto="před domem", slunce=None, plocha=round(float(np.trapezoid(fx - .13, fz)), 1), dil=.4,
    okraj=[[[.13, .99, -4.25], *[[round(float(x), 2), .99, round(float(z), 2)] for x, z in zip(fx, fz)], [.13, .99, -.56], [.13, .99, -4.25]]], rostliny=L))
print("mimo doporučené slunce:", bad)
json.dump(dict(zahony=out), open("../modely/zahony.json", "w"), ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    from PIL import Image, ImageDraw
    K = 50; im = Image.new("RGB", (int(33.6 * K), int(8.6 * K)), "white"); d = ImageDraw.Draw(im); T = lambda x, z: ((z - 8.5) * K, (8.6 - x) * K)
    COL = {KS: (200, 220, 200), PA: (150, 180, 220), OM: (210, 190, 230), KP: (190, 225, 150), ZP: (250, 200, 215), PT: (255, 225, 170), RK: (255, 240, 130), MZ: (245, 180, 160)}
    cols = {}
    for b_ in out:
        for l in b_["okraj"]: d.polygon([T(x, z) for x, y, z in l], fill=COL[b_["plan"]], outline="black")
        for sp, x, y, z in b_["rostliny"]:
            c = cols.setdefault(sp, tuple(int(q) for q in np.random.default_rng(len(cols)).integers(20, 200, 3))); r = 3 if sp in BULB else 9; a, e = T(x, z); d.ellipse((a - r, e - r, a + r, e + r), fill=c)
        q = np.mean([p for p in b_["okraj"][0]], 0); d.text(T(q[0], q[2]), f'{b_["id"]} {b_["plan"][:14]}', fill="black")
    im.save("viz/zahony.png")
