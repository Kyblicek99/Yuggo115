"""Britská krátkosrstá kočka, dvoubarevná lilová (#204): tvar z hladkých sloučených těles, kosti, váhy a zbarvení dvou koček.
Výstup modely/kocka.bin = gzip(délka hlavičky u32, JSON, binární data). Pohyby a srst počítá kocky.js. Osy: z dopředu, y nahoru, x doleva; metry."""
import numpy as np, json, gzip, struct, sys
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
import fast_simplification as fs
O = __file__.rsplit("/zdroje/", 1)[0] + "/modely/kocka.bin"; KR = .0028
KOSTI = [("panev", None, (0, .222, -.135)), ("zada", 0, (0, .228, -.02)), ("hrud", 1, (0, .222, .085)), ("krk", 2, (0, .262, .150)), ("hlava", 3, (0, .300, .195)), ("uchoL", 4, (.036, .352, .205)), ("uchoP", 4, (-.036, .352, .205)),
         ("ocas0", 0, (0, .238, -.205)), ("ocas1", 7, (0, .232, -.255)), ("ocas2", 8, (0, .215, -.305)), ("ocas3", 9, (0, .198, -.352)), ("ocas4", 10, (0, .186, -.400))]
for s, x in (("L", 1), ("P", -1)): n = len(KOSTI); KOSTI += [("rameno" + s, 2, (.047 * x, .200, .105)), ("loket" + s, n, (.050 * x, .118, .072)), ("zapesti" + s, n + 1, (.050 * x, .042, .088))]
for s, x in (("L", 1), ("P", -1)): n = len(KOSTI); KOSTI += [("kycel" + s, 0, (.050 * x, .190, -.140)), ("koleno" + s, n, (.056 * x, .118, -.100)), ("hlezno" + s, n + 1, (.052 * x, .062, -.172))]
KON = dict(hlava=(0, .315, .275), uchoL=(.049, .394, .200), uchoP=(-.049, .394, .200), ocas4=(0, .182, -.445), zapestiL=(.050, .012, .112), zapestiP=(-.050, .012, .112), hleznoL=(.052, .012, -.140), hleznoP=(-.052, .012, -.140), panev=(0, .235, -.205), hrud=(0, .23, .14))
HC, HS, HP, ZK = np.array([0, .30, .195]), 1.14, np.array([0, -.012, -.012]), .92                                          # hlava větší a posazená níž k tělu, tělo kratší (britská kočka je podsaditá)
def hlv(p): p = (np.array(p, float) - HC) * [HS, HS, HS / ZK] + HC + HP; return p
def P(*a): return np.array(a, np.float32)
G = [np.arange(-.135, .136, KR), np.arange(-.006, .415, KR), np.arange(-.475, .325, KR)]; X = np.stack(np.meshgrid(*G, indexing="ij"), -1).astype(np.float32)
def el(c, r): q = (X - P(*c)) / P(*r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r) * (.55 + .45 * np.clip(k, 0, 1))
def rc(a, b, ra, rb): a, b = P(*a), P(*b); d = b - a; t = np.clip(((X - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(X - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def sj(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def od(a, b, k): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a * (1 - h) - b * h + k * h * (1 - h)          # a bez b
T = el((0, .192, -.140), (.082, .086, .098)); T = sj(T, el((0, .184, -.02), (.083, .086, .15)), .05); T = sj(T, el((0, .192, .085), (.076, .088, .098)), .05)
T = sj(T, rc((0, .225, .115), (0, .280, .180), .070, .054), .045)
for x in (1, -1):
    T = sj(T, sj(rc((.046 * x, .195, .100), (.050 * x, .118, .075), .040, .0275), sj(rc((.050 * x, .118, .075), (.050 * x, .040, .088), .0265, .0205), el((.050 * x, .0155, .104), (.0235, .0165, .031)), .016), .02), .034)
    T = sj(T, sj(rc((.048 * x, .185, -.140), (.056 * x, .115, -.105), .058, .036), sj(rc((.056 * x, .115, -.105), (.052 * x, .062, -.166), .033, .0205), sj(rc((.052 * x, .062, -.166), (.052 * x, .025, -.155), .0195, .0185), el((.052 * x, .0155, -.136), (.0225, .0165, .035)), .016), .018), .022), .032)
oc = [(0, .225, -.195), (0, .232, -.255), (0, .215, -.305), (0, .198, -.352), (0, .186, -.400), (0, .182, -.440)]; r = [.029, .0235, .0215, .0205, .0195, .0175]
for i in range(5): T = sj(T, rc(oc[i], oc[i + 1], r[i], r[i + 1]), .02 if i == 0 else .008)
X0 = X; X = ((X - HC - HP) / [HS, HS, HS / ZK] + HC).astype(np.float32); H = el((0, .318, .205), (.0615, .054, .056))
for x in (1, -1): H = sj(H, el((.031 * x, .296, .222), (.033, .030, .032)), .02); H = sj(H, el((.0115 * x, .2885, .2615), (.0155, .0125, .0135)), .010)
H = sj(H, el((0, .304, .257), (.0125, .013, .014)), .012); H = sj(H, el((0, .2775, .2555), (.011, .0085, .010)), .008)
for x in (1, -1): H = od(H, el((.0255 * x, .3165, .262), (.0115, .0105, .0105)), .007)
for x in (1, -1):                                                                                                  # uši: malé, široko od sebe, kulatá špička
    a, b = (.034 * x, .345, .205), (.0475 * x, .391, .202); d = P(*b) - P(*a); t = np.clip(((X - P(*a)) @ d) / (d @ d), 0, 1); q = X - P(*a) - t[..., None] * d; s = .0235 * (1 - t) ** .75 + .0045; u = np.sqrt((q[..., 0] / s) ** 2 + ((q[..., 1]) / s) ** 2 + (q[..., 2] / (.0075 + .004 * (1 - t))) ** 2); e = (u - 1) * .006
    H = sj(H, e, .009); H = od(H, el((.0405 * x, .362, .2155), (.0125, .021, .0085)), .005)
X = X0; T = sj(T, H * HS, .024)
v, f, _, _ = marching_cubes(T, 0, spacing=(KR,) * 3); v += [g[0] for g in G]; f = f[:, ::-1]
def hladce(v, f, n, l=.5):
    for i in range(n):
        s = np.zeros_like(v); c = np.zeros(len(v))
        for a, b in ((0, 1), (1, 2), (2, 0)): np.add.at(s, f[:, a], v[f[:, b]]); np.add.at(c, f[:, a], 1)
        v = v + (l if i % 2 == 0 else -l * 1.04) * (s / c[:, None] - v)
    return v
v = hladce(v, f, 6); v, f = fs.simplify(v.astype("f4"), f.astype("i4"), target_count=17000, agg=3); v = v.astype(float); lo = v[:, 1].min(); v[:, 1] -= lo
if np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0: f = f[:, ::-1]
v[:, 2] *= ZK
n = np.zeros_like(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
for i in range(3): np.add.at(n, f[:, i], fn)
n /= np.linalg.norm(n, axis=1)[:, None]
# ---- váhy: vzdálenost ke kostem, jen kosti na stejné straně, pak vyhlazené po síti ----
KOSTI = [(a, b, tuple(hlv(c)) if a in ("hlava", "uchoL", "uchoP") else c) for a, b, c in KOSTI]; KON = {k: tuple(hlv(c)) if k in ("hlava", "uchoL", "uchoP") else c for k, c in KON.items()}
KOSTI = [(a, b, (c[0], c[1] - lo, c[2] * ZK)) for a, b, c in KOSTI]; KON = {k: (c[0], c[1] - lo, c[2] * ZK) for k, c in KON.items()}
vb = v / [1, 1, ZK] + [0, lo, 0]; vh = (vb - HC - HP) / [HS, HS, HS / ZK] + HC; jeh = np.clip((vh[:, 2] - .165) / .02, 0, 1) * np.clip((vh[:, 1] - .235) / .02, 0, 1); vb = vb + (vh - vb) * jeh[:, None]; vt, v0 = v, None     # vb = souřadnice výchozího návrhu, podle nich se barví
J = np.array([k[2] for k in KOSTI], float); jm = [k[0] for k in KOSTI]; E = np.array([KON.get(k[0]) or next((q[2] for q in KOSTI if q[1] == i), k[2]) for i, k in enumerate(KOSTI)], float)
POL = dict(panev=.075, zada=.082, hrud=.075, krk=.055, hlava=.055); D = np.zeros((len(v), len(J)))
for i, k in enumerate(jm):
    d = E[i] - J[i]; t = np.clip(((v - J[i]) @ d) / max(d @ d, 1e-9), 0, 1); q = np.linalg.norm(v - J[i] - t[:, None] * d, axis=1); D[:, i] = np.maximum(q - POL.get(k, .02), .0015)
    if k[-1] in "LP" and k not in ("panev",): D[:, i] += np.where(v[:, 0] * (1 if k[-1] == "L" else -1) < -.004, 1, 0)
    if k.startswith("ocas"): D[:, i] += np.where(v[:, 2] > -.185, .2, 0)
    if k in ("hlava", "krk"): D[:, i] += np.where(v[:, 1] < .2, .2, 0)
    if k.startswith("ucho"): D[:, i] += np.where(vb[:, 1] < .338, .2, 0)
W = 1 / (D + .004) ** 3.2; h = v[:, 1] - lo * 0 > .30; W /= W.sum(1)[:, None]
hl = (vb[:, 2] > .185) & (vb[:, 1] > .262); W[hl & (vb[:, 1] < .345)] = np.eye(len(J))[4]
for _ in range(9): W = hladce(W, f, 1, .55)
W = np.clip(W, 0, None); ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w /= w.sum(1)[:, None]; w8 = np.round(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1)
# ---- zbarvení: lilová (růžově šedá) a bílá; tvář s bílou lysinou, bílé břicho, hrudník a tlapky ----
rng = np.random.default_rng(4); vl = lambda q, s: sum(np.sin(vb @ rng.normal(size=3) * s * (1 + .6 * i) + rng.random() * 6.28) / (1 + .5 * i) for i in range(4)) * q
LIL, SV, BIL, RUZ = np.array([.405, .328, .318]), np.array([.50, .418, .402]), np.array([.90, .87, .83]), np.array([.78, .42, .38]); st = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1))
def barvy(maska):
    c = LIL + (SV - LIL) * np.clip(.35 + vl(.12, 45), 0, 1)[:, None] * .6; c = c * (1 - maska[:, None]) + BIL * maska[:, None]
    uch = st(.20, .2125, vb[:, 2]) * st(.347, .356, vb[:, 1]) * (n[:, 2] > .15) * st(.0165, .010, np.abs(np.abs(vb[:, 0]) - .0405)); c = c * (1 - .7 * uch[:, None]) + RUZ * .7 * uch[:, None]
    nos = np.exp(-(((vb - [0, .3005, .2715]) / [.0088, .0058, .010]) ** 2).sum(1)); c = c * (1 - np.clip(nos * 1.5, 0, 1)[:, None]) + RUZ * .72 * np.clip(nos * 1.5, 0, 1)[:, None]
    us = np.exp(-(((vb[:, 1] - .2835) / .0016) ** 2)) * (vb[:, 2] > .258) * (np.abs(vb[:, 0]) < .016); return c * (1 - .45 * us[:, None])
def maska(lys, bok, zad, ob, pas):
    hlava = (vb[:, 1] > .255) & (vb[:, 2] > .15); m = st(.018, -.018, vb[:, 1] - bok - vl(.016, 34) - .02 * np.cos(vb[:, 2] * 22)); m = np.maximum(m, st(.10, .135, vb[:, 2] + vl(.007, 30)) * st(.275, .245, vb[:, 1]))
    if ob: m = np.maximum(m, st(.018, .004, np.abs(vb[:, 2] - .075 + vl(.008, 26)) - .022))                                      # bílý límec
    if pas: m = np.maximum(m, st(.012, .0, np.hypot(vb[:, 0] - .05, (vb[:, 2] + .06) * .7) - .035 + vl(.007, 40)) * (vb[:, 1] > .2))
    m = np.where(vb[:, 2] < -.20, np.where(vb[:, 2] < zad, 1., 0.), m); g = lys + .55 * np.clip(.325 - vb[:, 1], 0, 1) + 0 * vb[:, 0]; k = st(.007, -.004, np.abs(vb[:, 0]) - g + vl(.0025, 80)) * st(.215, .235, vb[:, 2] + .6 * np.clip(.33 - vb[:, 1], 0, .05)); k = np.maximum(k, st(.291, .283, vb[:, 1] + vl(.002, 60)) * (vb[:, 2] > .19)); return np.where(hlava & (vb[:, 2] > .175), np.maximum(k, st(.27, .262, vb[:, 1])), m)
C = [barvy(maska(.0045, .150, -9, False, False)), barvy(maska(.0095, .178, -.408, True, True))]; sr = lambda c: (np.clip(np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055), 0, 1) * 255).round().astype("u1")
# délka srsti: tvář a tlapky krátká, límec, břicho a ocas delší
L = np.full(len(vb), .0085); L = np.where(vb[:, 1] < .07, .0045, L); L = np.where((vb[:, 2] > .18) & (vb[:, 1] > .27), .0068, L); L = np.where((vb[:, 2] > .235) & (vb[:, 1] > .27), .0026, L); L = np.where((vb[:, 1] > .345), .0028, L); L = np.where(vb[:, 2] < -.23, .010, L); L = np.where((np.abs(vb[:, 2] - .15) < .035) & (vb[:, 1] < .285), .0115, L)
for _ in range(4): L = hladce(L[:, None], f, 1, .6)[:, 0]
nos = np.linalg.norm((vb - [0, .3005, .270]) / [1, 1, 1], axis=1) < .008; L[nos] = .0004
data = [np.round(v * 20000).astype("<i2"), np.round(n * 32000).astype("<i2"), np.stack([sr(C[0][:, i]) for i in range(3)], 1), np.stack([sr(C[1][:, i]) for i in range(3)], 1), ix.astype("u1"), w8.astype("u1"), np.round(L * 20000).astype("u1"), f.astype("<u2")]
ob = {k: [round(float(q), 5) for q in (hlv(c) - [0, lo, 0]) * [1, 1, ZK]] for k, c in dict(oko=(.0250, .3172, .2535), vous=(.016, .291, .266)).items()}
hd = json.dumps(dict(v=len(v), mira=HS, **ob, f=len(f), kosti=[[k[0], k[1], list(np.round(k[2], 4))] for k in KOSTI], konce={k: [round(a, 4), round(b, 4), round(c, 4)] for k, (a, b, c) in KON.items()})).encode(); hd += b" " * (-(4 + len(hd)) % 4)
b = struct.pack("<I", len(hd)) + hd
for d in data: b += d.tobytes(); b += b"\0" * (-len(b) % 4)
open(O, "wb").write(gzip.compress(b, 9)); print("vrcholů", len(v), "trojúhelníků", len(f), "podlaha", round(lo, 4), len(gzip.compress(b, 9)))
