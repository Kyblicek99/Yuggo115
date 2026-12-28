"""Pes na vodítku (středně velký, typ labradora): tvar z hladkých sloučených těles, kosti, váhy a dvě barvy srsti.
Stejný zápis a stejná jména kostí jako kocka.py, aby pohyb a srst počítal kocky.js. Kreslí se ve velikosti kočky, v aplikaci se zvětší 1,9krát (kohoutek asi 56 cm).
Výstup modely/pes.bin. Osy: z dopředu, y nahoru, x doleva; metry."""
import numpy as np, json, gzip, struct
from skimage.measure import marching_cubes
import fast_simplification as fs
O = __file__.rsplit("/zdroje/", 1)[0] + "/modely/pes.bin"; KR = .0024
KOSTI = [("panev", None, (0, .232, -.130)), ("zada", 0, (0, .238, -.03)), ("hrud", 1, (0, .232, .075)), ("krk", 2, (0, .262, .135)), ("hlava", 3, (0, .325, .190)), ("uchoL", 4, (.031, .347, .190)), ("uchoP", 4, (-.031, .347, .190)),
         ("ocas0", 0, (0, .246, -.192)), ("ocas1", 7, (0, .234, -.232)), ("ocas2", 8, (0, .216, -.268)), ("ocas3", 9, (0, .198, -.302)), ("ocas4", 10, (0, .184, -.335))]
for s, x in (("L", 1), ("P", -1)): n = len(KOSTI); KOSTI += [("rameno" + s, 2, (.034 * x, .195, .100)), ("loket" + s, n, (.037 * x, .135, .068)), ("zapesti" + s, n + 1, (.036 * x, .050, .080))]
for s, x in (("L", 1), ("P", -1)): n = len(KOSTI); KOSTI += [("kycel" + s, 0, (.034 * x, .205, -.138)), ("koleno" + s, n, (.041 * x, .135, -.105)), ("hlezno" + s, n + 1, (.038 * x, .074, -.178))]
KON = dict(hlava=(0, .318, .300), uchoL=(.047, .300, .200), uchoP=(-.047, .300, .200), ocas4=(0, .172, -.368), zapestiL=(.036, .012, .100), zapestiP=(-.036, .012, .100), hleznoL=(.038, .012, -.150), hleznoP=(-.038, .012, -.150), panev=(0, .24, -.19), hrud=(0, .22, .14))
def P(*a): return np.array(a, np.float32)
G = [np.arange(-.075, .0751, KR), np.arange(-.006, .385, KR), np.arange(-.385, .325, KR)]; X = np.stack(np.meshgrid(*G, indexing="ij"), -1).astype(np.float32)
def el(c, r): q = (X - P(*c)) / P(*r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r) * (.55 + .45 * np.clip(k, 0, 1))
def rc(a, b, ra, rb): a, b = P(*a), P(*b); d = b - a; t = np.clip(((X - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(X - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def sj(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def od(a, b, k): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a * (1 - h) - b * h + k * h * (1 - h)
# trup: hluboký hrudník, vtažené břicho, svalnatá záď
T = el((0, .196, .070), (.051, .073, .090)); T = sj(T, el((0, .214, -.030), (.046, .050, .120)), .04); T = sj(T, el((0, .213, -.128), (.045, .052, .070)), .04); T = sj(T, el((0, .200, .125), (.036, .050, .036)), .03)
T = sj(T, rc((0, .226, .112), (0, .306, .180), .050, .035), .035)
for x in (1, -1):
    T = sj(T, sj(sj(rc((.030 * x, .205, .100), (.036 * x, .138, .070), .033, .0205), rc((.036 * x, .138, .070), (.036 * x, .052, .080), .0185, .0125), .012), sj(rc((.036 * x, .052, .080), (.036 * x, .020, .086), .0125, .0125), el((.036 * x, .0128, .097), (.0165, .0128, .024)), .010), .010), .022)
    T = sj(T, sj(sj(rc((.026 * x, .206, -.136), (.038 * x, .142, -.110), .045, .026), rc((.038 * x, .142, -.110), (.038 * x, .076, -.176), .0225, .0115), .014), sj(rc((.038 * x, .076, -.176), (.038 * x, .022, -.166), .0112, .0115), el((.038 * x, .0128, -.151), (.0160, .0128, .024)), .010), .010), .024)
oc = [(0, .238, -.180), (0, .234, -.232), (0, .216, -.268), (0, .198, -.302), (0, .184, -.335), (0, .174, -.362)]; r = [.0170, .0150, .0128, .0105, .0080, .0055]
for i in range(5): T = sj(T, rc(oc[i], oc[i + 1], r[i], r[i + 1]), .016 if i == 0 else .006)
# hlava: široká lebka, stop, hranatější čenich, převislé pysky, svěšené uši
H = el((0, .338, .198), (.0385, .0345, .044)); H = sj(H, el((0, .322, .185), (.034, .032, .036)), .02)
H = sj(H, rc((0, .327, .238), (0, .324, .284), .0225, .0175), .012); H = sj(H, el((0, .314, .262), (.0195, .0150, .032)), .010)
for x in (1, -1): H = sj(H, el((.0105 * x, .315, .272), (.0105, .0125, .022)), .008); H = od(H, el((.0205 * x, .346, .2330), (.0085, .0070, .0080)), .006); H = sj(H, el((.0165 * x, .357, .222), (.011, .006, .012)), .008)
H = sj(H, el((0, .330, .3005), (.0098, .0072, .0068)), .004)
for x in (1, -1): H = od(H, el((.0048 * x, .3285, .3080), (.0021, .0021, .0040)), .0015)
for x in (1, -1):
    a, b = P(.030 * x, .355, .190), P(.0465 * x, .303, .202); d = b - a; t = np.clip(((X - a) @ d) / (d @ d), 0, 1); q = X - a - t[..., None] * d; nx = P(.95 * x, .30, 0); nx = nx / np.linalg.norm(nx); w = q @ nx; o = q - w[..., None] * nx; s = .0125 + .0115 * np.sin(np.clip(t * 1.15, 0, 1) * np.pi * .8)
    H = sj(H, (np.sqrt((np.linalg.norm(o, axis=-1) / s) ** 2 + (w / .0052) ** 2) - 1) * .0052, .005)
T = sj(T, H, .018)
v, f, _, _ = marching_cubes(T, 0, spacing=(KR,) * 3); v += [g[0] for g in G]; f = f[:, ::-1]
def hladce(v, f, n, l=.5):
    for i in range(n):
        s = np.zeros_like(v); c = np.zeros(len(v))
        for a, b in ((0, 1), (1, 2), (2, 0)): np.add.at(s, f[:, a], v[f[:, b]]); np.add.at(c, f[:, a], 1)
        v = v + (l if i % 2 == 0 else -l * 1.04) * (s / c[:, None] - v)
    return v
v = hladce(v, f, 4); v, f = fs.simplify(v.astype("f4"), f.astype("i4"), target_count=14000, agg=3); v = v.astype(float); lo = v[:, 1].min(); v[:, 1] -= lo
if np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0: f = f[:, ::-1]
vb = v + [0, lo, 0]                                         # vb = souřadnice návrhu, podle nich se barví
def pomer(p):                                             # delší nohy a kratší trup, hlava beze změny
    p = np.array(p, float); y, z = p[..., 1].copy(), p[..., 2].copy(); t = np.clip((y - .055) / .10, 0, 1); p[..., 1] = y + .040 * t; p[..., 2] = np.where(z < .14, z * .86, z - .0196); return p
v = pomer(v)
n = np.zeros_like(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
for i in range(3): np.add.at(n, f[:, i], fn)
n /= np.linalg.norm(n, axis=1)[:, None]
po = lambda c: tuple(pomer(np.array(c) - [0, lo, 0])); KOSTI = [(a, b, po(c)) for a, b, c in KOSTI]; KON = {k: po(c) for k, c in KON.items()}
J = np.array([k[2] for k in KOSTI], float); jm = [k[0] for k in KOSTI]; E = np.array([KON.get(k[0]) or next((q[2] for q in KOSTI if q[1] == i), k[2]) for i, k in enumerate(KOSTI)], float)
POL = dict(panev=.046, zada=.046, hrud=.055, krk=.040, hlava=.035); D = np.zeros((len(v), len(J)))
for i, k in enumerate(jm):
    d = E[i] - J[i]; t = np.clip(((v - J[i]) @ d) / max(d @ d, 1e-9), 0, 1); q = np.linalg.norm(v - J[i] - t[:, None] * d, axis=1); D[:, i] = np.maximum(q - POL.get(k, .013), .0015)
    if k[-1] in "LP" and k != "panev": D[:, i] += np.where(v[:, 0] * (1 if k[-1] == "L" else -1) < -.003, 1, 0)
    if k.startswith("ocas"): D[:, i] += np.where(vb[:, 2] > -.178, .2, 0)
    if k in ("hlava", "krk"): D[:, i] += np.where(vb[:, 1] < .21, .2, 0)
    if k[:-1] in ("kycel", "koleno"): D[:, i] += np.clip((vb[:, 2] + .100) / .03, 0, 1) * .05
    if k.startswith("ucho"): D[:, i] += np.where(np.abs(vb[:, 0]) < .0375, .2, 0)
W = 1 / (D + .004) ** 3.2; W /= W.sum(1)[:, None]
hl = (vb[:, 2] > .200) & (vb[:, 1] > .285) & (np.abs(vb[:, 0]) < .0375); W[hl] = np.eye(len(J))[4]
for _ in range(9): W = hladce(W, f, 1, .55)
W = np.clip(W, 0, None); ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w /= w.sum(1)[:, None]; w8 = np.round(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1)
# ---- srst: zlatá a hnědá ----
rng = np.random.default_rng(7); vl = lambda q, s: sum(np.sin(vb @ rng.normal(size=3) * s * (1 + .6 * i) + rng.random() * 6.28) / (1 + .5 * i) for i in range(4)) * q
st = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1))
def barvy(zak, sv, tm):
    c = zak + (sv - zak) * np.clip(st(.02, -.9, n[:, 1]) * .8 + st(.09, .03, vb[:, 1]) * .25 + vl(.07, 40), 0, 1)[:, None]; u = st(.036, .041, np.abs(vb[:, 0])) * (vb[:, 1] > .285) * (vb[:, 2] > .16); c = c * (1 - .55 * u[:, None]) + tm * .55 * u[:, None]
    nos = np.clip(1.6 * np.exp(-(((vb - [0, .3300, .3020]) / [.0105, .0078, .0085]) ** 2).sum(1)), 0, 1)[:, None]; c = c * (1 - nos) + np.array([.018, .015, .015]) * nos
    ust = np.exp(-(((vb[:, 1] - .3115) / .0016) ** 2)) * (vb[:, 2] > .262) * (np.abs(vb[:, 0]) < .024); ok = np.exp(-(((np.abs(vb[:, 0]) - .0195) / .0085) ** 2 + ((vb[:, 1] - .3455) / .0062) ** 2 + ((vb[:, 2] - .2335) / .010) ** 2)); return c * (1 - .7 * ust[:, None]) * (1 - .75 * np.clip(ok * 1.2, 0, 1)[:, None])
C = [barvy(np.array([.56, .36, .165]), np.array([.78, .62, .40]), np.array([.36, .20, .08])), barvy(np.array([.115, .062, .036]), np.array([.17, .098, .058]), np.array([.07, .036, .02]))]
sr = lambda c: (np.clip(np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055), 0, 1) * 255).round().astype("u1")
L = np.full(len(vb), .0048); L = np.where(vb[:, 1] < .10, .0026, L); L = np.where((vb[:, 2] > .16) & (vb[:, 1] > .28), .0026, L); L = np.where((vb[:, 2] > .235) & (vb[:, 1] > .28), .0012, L); L = np.where(vb[:, 2] < -.20, .0058, L); L = np.where((np.abs(vb[:, 2] - .13) < .04) & (vb[:, 1] < .27) & (vb[:, 1] > .14), .0062, L)
for _ in range(4): L = hladce(L[:, None], f, 1, .6)[:, 0]
L[np.linalg.norm((vb - [0, .3300, .3020]) / [1.2, 1, 1], axis=1) < .0095] = .0001
data = [np.round(v * 20000).astype("<i2"), np.round(n * 32000).astype("<i2"), np.stack([sr(C[0][:, i]) for i in range(3)], 1), np.stack([sr(C[1][:, i]) for i in range(3)], 1), ix.astype("u1"), w8.astype("u1"), np.round(np.clip(L, 0, 1) * 20000).astype("u1"), f.astype("<u2")]
ob = {k: [round(float(q), 5) for q in pomer(np.array(c) - [0, lo, 0])] for k, c in dict(oko=(.0185, .3450, .2312), vous=(.012, .318, .285)).items()}
hd = json.dumps(dict(v=len(v), mira=.52, **ob, f=len(f), kosti=[[k[0], k[1], [round(float(q), 4) for q in k[2]]] for k in KOSTI], konce={k: [round(float(a), 4) for a in c] for k, c in KON.items()})).encode(); hd += b" " * (-(4 + len(hd)) % 4)
b = struct.pack("<I", len(hd)) + hd
for d in data: b += d.tobytes(); b += b"\0" * (-len(b) % 4)
open(O, "wb").write(gzip.compress(b, 9)); print("vrcholů", len(v), "trojúhelníků", len(f), "podlaha", round(lo, 4), len(gzip.compress(b, 9)))
