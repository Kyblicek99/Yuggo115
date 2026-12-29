"""Světlo uvnitř domu. V mřížce po 20 cm spočítá osvětlenost ze všech směrů: denní světlo okny a světlo lamp, obojí i s odrazy od stěn (sledování paprsků).
Výsledek modely/svetlo.bin: tři sady (den, hlavní světla, náladová světla; místa a lumeny svítidel jsou v lampy.py), v každé buňce střední osvětlenost v luxech a směr, odkud přichází (kulové harmonické 1. řádu)."""
import pickle, json, sys, numpy as np, gzip, time
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import distance_transform_edt
from komp import komp
K = .2; A0 = np.array([0., -.1, -.5]); N = np.array([44, 75, 53]); NR = 240; ODRAZY = 5
t0 = time.time(); P = pickle.load(open('pec.pkl', 'rb')); T, al, sv = [], [], []
VYN = ('int_svetlo', 'int_svetlo_h', 'int_stinidlo_h', 'int_sklo', 'int_sklo_r', 'int_stinidlo', 'int_zelen', 'int_kura', 'int_med', 'int_mosaz', 'int_kuchyn_b', 'int_box_p', 'int_sklo_n')
for k, t, c in P['dily']:
    if k in ('int_svetlo', 'int_svetlo_h', 'int_stinidlo'): sv.append((k, t))
    if k in VYN or k.startswith('dup_int_okno') and False: continue
    a = np.clip(np.asarray(c, float), .02, .85); a = np.clip(a, .25, .8) if k.endswith(('zrcadlo', 'mosaz', 'med', 'kov')) else a; T.append(t); al.append(np.repeat(a[None], len(t), 0))
for t in P['zav']: T.append(t); al.append(np.full((len(t), 3), .05))
T = np.concatenate(T).astype('f4'); al = np.concatenate(al).astype('f4'); Nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); Nn /= np.linalg.norm(Nn, axis=1)[:, None] + 1e-12
sc = rs.EmbreeScene(); TriangleMesh(sc, T); print('trojúhelníků', len(T))
def luc(o, d):
    r = sc.run(o.astype('f4'), d.astype('f4'), query='INTERSECT', output=1); return r['primID'], r['tfar']
def videt(a, b):
    d = b - a; l = np.linalg.norm(d, axis=1); d = d / l[:, None]; p, t = luc(a, d); return (p < 0) | (t > l - .06)
# ---- lampy: svítidla z modelu, kde žádné není, stropní světlo
L = []; TYP = []
def lampa(p, lm, R, sada, typ='', uhel=0): L.append((np.array(p, float), lm, R, sada, 0 if not uhel else np.log(.5) / np.log(np.cos(np.radians(uhel / 2))))); TYP.append(typ)
def svit(v, d2, lm, R, n):
    """osvětlenost kolmo na paprsek (v = ke svítidlu); bodovka svítí kuželem dolů"""
    I = lm / (4 * np.pi) if not n else lm * (n + 1) / (2 * np.pi) * np.maximum(v[:, 1] / np.sqrt(d2), 0) ** n
    if n: I = I * np.clip((v[:, 1] - .15) / .3, 0, 1)      # těsně pod bodovkou by světlo jen shora ztmavilo strop kolem ní
    return I / np.maximum(d2, max(R, .12) ** 2)
def odezdi(m):
    """nástěnné svítidlo se počítá aspoň 26 cm od zdi, dál než první buňka mřížky, jinak by za ním vyšla tmavá skvrna"""
    S4 = np.array([[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1.]]); p, t = luc(np.repeat(m[None], 4, 0) + S4 * .06, S4); t = np.where(p >= 0, t, 9) + .06; i = int(t.argmin()); return m - S4[i] * max(0, .26 - t[i])
SC = []
for k, t in sv:
    for q in komp(t, 3):
        b = q.reshape(-1, 3); a, c = b.min(0), b.max(0)
        for i, (k2, a2, c2) in enumerate(SC):
            if k2 == k and np.all(a - .12 < c2) and np.all(c + .12 > a2): SC[i] = (k, np.minimum(a, a2), np.maximum(c, c2)); break
        else: SC.append((k, a, c))
for l in P['lampy']: lampa(l['p'], l['lm'], l['R'], 1 if l['h'] else 2, l['t'], l['u'])
NAV = np.array([l['p'] for l in P['lampy']])
for k, a, c in SC:                                                                               # svítidla, která už v modelu byla
    e = c - a; m = (a + c) / 2; sada = 1 if k == 'int_svetlo_h' else 2
    if (np.abs(NAV - m) < [.3, .3, .3]).all(1).any() or k == 'int_svetlo_h' and e[1] > .03: continue      # nová svítidla mají přesné údaje z lampy.py
    if e.max() > .5 and e[1] < .06 and max(e[0], e[2]) > 4 * sorted(e)[1] and sorted(e)[1] < .05:   # LED pásky: linka silněji, police jen tence
        n = max(1, int(e.max() / .4)); ax = int(e.argmax()); s = -1 if m[0] > 8.0 else 1; lm = 900 if m[0] < 3 and 9 < m[1] < 11 else 200
        for i in range(n): p = m.copy(); p[ax] = a[ax] + e[ax] * (i + .5) / n; p[0] += .10 * s if ax != 0 else 0; p[1] -= .03; lampa(p, lm * e.max() / n, .05, sada, 'pas')
    elif e[1] < .08 and e.max() > .4: lampa(m - [0, .10, 0], 2600 * e.max() / 1.2, .2, sada, 'panel')            # LED panely
    elif e[1] < .06 and e.max() > .15: lampa(m - [0, .06, 0], 200, .05, sada, 'obraz')
    elif k == 'int_stinidlo': lampa(m, 1000, .12, sada, 'stojaci')
    else: lampa(odezdi(m) if .11 <= e.max() and e.min() <= .12 and e[1] < .22 else m, *((400, .06, sada, 'stolni') if e.max() < .11 else (450, .075, sada, 'koule') if e.min() > .12 else (1300, .15, sada, 'jidelna') if e[1] > .22 else (380, .04, sada, 'koupelnove') if e[1] < .15 else (420, .04, sada, 'nastenne')))
print('lamp', len(L), 'hlavních', sum(l[3] == 1 for l in L))
# ---- mřížka: buňky ve zdech poznají paprsky, které narazí na rub
ix = np.stack(np.meshgrid(*[np.arange(n) for n in N], indexing='ij'), -1).reshape(-1, 3); C = A0 + (ix + .5) * K; r = np.random.default_rng(1)
i = np.arange(NR) + .5; ph = np.arccos(1 - 2 * i / NR); th = np.pi * (1 + 5 ** .5) * i; S = np.stack([np.sin(ph) * np.cos(th), np.cos(ph), np.sin(ph) * np.sin(th)], 1)
def nahodne(n):
    q = r.normal(size=(n, 4)); q /= np.linalg.norm(q, axis=1)[:, None]; w, x, y, z = q.T; return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
nv = len(C); HIT = np.full((nv, NR), -1, 'i4'); CIL = np.zeros((nv, NR), 'i4'); DD = np.zeros((nv, NR, 3), 'f4'); rub = np.zeros(nv)
idx = lambda p: np.ravel_multi_index(np.clip(((p - A0) / K).astype(int), 0, N - 1).T, N)
for a in range(0, nv, 20000):
    s = slice(a, min(nv, a + 20000)); m = s.stop - a; d = np.einsum('nij,kj->nki', nahodne(m), S).astype('f4'); o = np.repeat(C[s], NR, 0); p, t = luc(o, d.reshape(-1, 3)); h = p >= 0; dd = d.reshape(-1, 3)
    bk = np.zeros(len(p), bool); bk[h] = (Nn[p[h]] * dd[h]).sum(1) > 0; blizko = h & (t < .35); rub[s] = (bk & blizko).reshape(m, NR).mean(1); q = o + dd * np.where(h, t, 0)[:, None]; n = np.where(h[:, None], np.where(bk[:, None], -1, 1) * Nn[np.maximum(p, 0)], 0); HIT[s] = p.reshape(m, NR); CIL[s] = idx(q + n * .14).reshape(m, NR); DD[s] = d
    if a == 0: PLN = []
    PLN.append(n.astype('f4').reshape(m, NR, 3))
oblouk = lambda p: (np.abs(p[:, 0] - 1.208) > .796) & (np.abs(p[:, 0] - 1.208) < 1.0) & (p[:, 2] > 9.287) & (p[:, 2] < 9.6) & (p[:, 1] > 8.9) & (p[:, 1] < 11.5) & (np.hypot(np.abs(p[:, 0] - 1.208) - .796, p[:, 2] - 9.287) > .15)      # dutiny za oblouky u okna v koupelně 3. NP: z nich lezla tma na desku kolem vany
NH = np.concatenate(PLN); del PLN; byt = lambda p: (p[:, 1] > 8.9) & ((p[:, 0] > 2.2) | (p[:, 2] > 3.2) & (p[:, 1] < 11.6) | (p[:, 2] > 4.5)); zdi = lambda p: (p[:, 0] < np.where(byt(p), .25, .18)) | (p[:, 0] > np.where(p[:, 1] > 8.9, 8.23, 8.30)) | oblouk(p)      # dutina ve štítových zdech: svítilo do ní nebe a prosakovalo do rohů (#259, #261)
ok = (rub < .22) & ~zdi(C); print('paprsky', round(time.time() - t0), 's, volných buněk', ok.mean().round(2))
# ---- buňky ve zdech převezmou hodnotu nejbližší volné buňky
near = distance_transform_edt(~ok.reshape(N), return_distances=False, return_indices=True).reshape(3, -1); NEAR = np.ravel_multi_index(near, N); CIL = NEAR[CIL]
y = DD[..., 1]; nebe = np.where(y > .30, 1., np.where(y > 0, .30, .10)).astype('f4'); venku = HIT < 0; ALB = al[np.maximum(HIT, 0)]; W = 4 * np.pi / NR
def oz(E, n, c):                                                        # osvětlenost plochy s normálou n z koeficientů v buňce c
    e = E[c]; return np.maximum(e[..., 0, :] + (e[..., 1:, :] * n[..., None]).sum(-2), 0)
VID = []                                                                  # sousední volné buňky, mezi kterými nestojí stěna
for ax in range(3):
    v = np.zeros(tuple(N), bool); g = np.arange(nv).reshape(N); a = np.delete(g, -1, ax).ravel(); b = np.delete(g, 0, ax).ravel(); k = ok[a] & ok[b]; a, b = a[k], b[k]; k = videt(C[a], C[b] + np.eye(3)[ax] * .06); VID.append((a[k], b[k]))
def vyhlad(E, kol=4):
    """zjemní zrno z náhodných paprsků, ale nikdy přes stěnu"""
    for _ in range(kol):
        s = E * 2; w = np.full(nv, 2., 'f4')
        for a, b in VID: np.add.at(s, a, E[b]); np.add.at(s, b, E[a]); np.add.at(w, a, 1); np.add.at(w, b, 1)
        E = s / w[:, None, None]
    return E
def dopln(E):
    """buňky ve zdech: průměr volných sousedů, dál od nich nejbližší volná buňka"""
    from scipy.ndimage import uniform_filter
    G = np.where(ok[:, None, None], E, 0).reshape(*N, 4, 3); w = uniform_filter(ok.reshape(N).astype('f4'), 3, mode='constant'); s = uniform_filter(G, (3, 3, 3, 1, 1), mode='constant').reshape(nv, 4, 3); w = w.ravel()
    F = np.where(w[:, None, None] > .03, s / np.maximum(w, 1e-3)[:, None, None], E[NEAR]); return np.where(ok[:, None, None], E, F).astype('f4')
def spocti(sada):
    Z = np.zeros((nv, 4, 3), 'f4')                                       # E(n) = Z0 + Zxyz . n
    if sada == 0:
        Ln = (venku * nebe)[..., None] * np.array([.93, .98, 1.06], 'f4') * (10000 * 1.25 / np.pi * .72); Z[:, 0] = Ln.sum(1) * W / 4; Z[:, 1:] = np.einsum('nkc,nkd->ndc', Ln, DD) * W / 2
    else:
        b = np.array([1.12, 1., .80]) if sada == 2 else np.array([1.08, 1., .86])
        for p, lm, R, sd, nk in L:
            if sd != sada: continue
            v = p - C; d2 = (v ** 2).sum(1); k = np.where(d2 < 100)[0]; k = k[videt(C[k], np.repeat(p[None], len(k), 0))]; E = svit(v[k], d2[k], lm, R, nk); u = v[k] / np.sqrt(d2[k])[:, None]
            Z[k, 0] += (E / 4)[:, None] * b; Z[k, 1:] += (E / 2)[:, None, None] * u[:, :, None] * b
    E = Z.copy()
    for o in range(ODRAZY):
        E = E[NEAR]; Lr = np.empty((nv, NR, 3), 'f4')
        for a in range(0, nv, 40000): s = slice(a, a + 40000); Lr[s] = np.where(venku[s][..., None], 0, ALB[s] * oz(E, NH[s], CIL[s]) / np.pi)
        E = Z + np.concatenate([Lr.sum(1)[:, None] * W / 4, np.einsum('nkc,nkd->ndc', Lr, DD) * W / 2], 1)
    return dopln(vyhlad(E))
import os; from multiprocessing import get_context
if os.environ.get('JEN_STINY'): _z = np.load('svetlo.npz'); sady = [_z[f'arr_{i}'] for i in range(3)]      # jen přepočet jemných stínů
else:
    with get_context('fork').Pool(3) as pool: sady = pool.map(spocti, range(3))
np.savez('svetlo.npz', *sady, ok=ok)
JAS_ = np.array([.2126, .7152, .0722]); MIST = {'garáž': (6.6, 1.2, 4), 'sklep pokoj': (2, 1.2, 6.5), 'sklep chodba': (2.8, 1.2, 3), 'WC sklep': (2.8, 1.2, 1), 'schody vstup': (1.2, 2.3, .4), 'podesta 1NP': (1.7, 3.5, 2.3), 'obyvák střed': (5.5, 9.8, 4), 'jídelna u okna': (6.5, 9.8, .8), 'koupelna': (1.2, 9.8, 7.5), 'WC': (1.5, 9.8, 5.2), 'chodba 4NP': (3, 12.6, 3.6), 'pokoj': (2, 12.6, 7), 'schodiště 4NP': (1, 12.6, 1), '1NP': (6, 3.6, 4), 'ložnice': (5, 9.8, 8)}
for k, p in MIST.items(): c = NEAR[idx(np.array([p]))[0]]; print(f'{k:16}', *[f'{s[c, 0, 1]:7.0f}' for s in sady], 'lx')
# ---- přehled po místnostech: osvětlenost vodorovné plochy z výpočtu (i s odrazy) a svítidla, čte ho vypinace.js a osvetleni.js
VY = dict(S=(-.4, 2.3), A=(2.3, 5.3), B=(5.3, 8.7), C=(8.7, 11.65), D=(11.65, 15)); PO = dict(S=0., A=2.42, B=5.48, C=8.98, D=11.84); ROOM = json.load(open('mistnosti.json')); PR = {}; nah = np.array([0., 1, 0]); kam = {k: [] for k in ROOM}
for (p, lm, R, sd, nk), t in zip(L, TYP):
    q = [(max(max(a - p[0], p[0] - c, b - p[2], p[2] - d, 0) for a, b, c, d in [r]), k) for k, m in ROOM.items() if VY[k[0]][0] < p[1] < VY[k[0]][1] for r in m['r']]
    if q and min(q)[0] < .3: kam[min(q)[1]].append((t, sd, lm, p))
for k, m in ROOM.items():
    h = PO[k[0]] + (.12 if m.get('u') else .85); z = np.zeros(nv, bool)
    for a, b, c, d in m['r']: z |= (C[:, 0] > a + .1) & (C[:, 0] < c - .1) & (C[:, 2] > b + .1) & (C[:, 2] < d - .1)
    if m.get('sch'): z &= ok & (C[:, 1] > VY[k[0]][0]) & (C[:, 1] < VY[k[0]][1])
    else: z &= ok & (np.abs(C[:, 1] - h) < K * .55)
    c = np.where(z)[0]; f = lambda E, q=50: int(round(float(np.percentile((oz(E, np.repeat(nah[None], len(c), 0), c) * JAS_).sum(1), q)))) if len(c) else 0
    s = {}
    for t, sd, lm, p in kam[k]: a = s.setdefault((t, sd), [0, 0]); a[0] += 1; a[1] += lm
    PR[k] = dict(n=m['n'], r=m['r'], hl=f(sady[1]), na=f(sady[2]), hlmax=f(sady[1], 95), namax=f(sady[2], 95), sv=[[t, sd, a[0], round(a[1])] for (t, sd), a in s.items()], S=round(sum((c - a) * (d - b) for a, b, c, d in m['r']), 1)); print(k, m['n'][:26].ljust(26), PR[k]['hl'], PR[k]['na'], PR[k]['hlmax'], PR[k]['sv'])
json.dump(PR, open('osvetleni.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# ---- zápis: RGBA8 na sadu; R = odmocninově stlačená osvětlenost, GBA = směr; barva odrazů zvlášť v půlené mřížce není potřeba
JAS = np.array([.2126, .7152, .0722]); MAX = 20000.; H = dict(n=[int(v) for v in N], k=K, a=[float(v) for v in A0], max=MAX, sad=3); D = []
for E in sady:
    e = (E * JAS).sum(-1); q = np.clip(e[:, 0] / MAX, 0, 1) ** (1 / 4); v = np.clip(e[:, 1:] / np.maximum(e[:, :1], 1e-3) / 2 * .5 + .5, 0, 1); D.append(np.concatenate([q[:, None], v], 1).reshape(*N, 4).transpose(2, 1, 0, 3))
    c = E[:, 0] / np.maximum(e[:, :1], 1e-3); D.append(np.concatenate([np.clip(c / 2, 0, 1), np.ones((nv, 1))], 1).reshape(*N, 4).transpose(2, 1, 0, 3)) if 0 else None
raw = b''.join((d * 255 + .5).astype('u1').tobytes() for d in D); h = json.dumps(H).encode(); h += b' ' * ((4 - len(h) % 4) % 4); out = gzip.compress(np.uint32(len(h)).tobytes() + h + raw, 9, mtime=0); open('svetlo.bin', 'wb').write(out); print('svetlo.bin', len(out), 'celkem', round(time.time() - t0), 's')
# ==== jemné stíny bytu ve 3. a 4. NP (modely/stiny.bin): mřížka po 10 cm a podlahy po 2,5 cm. Směr světla zůstává z hrubé mřížky, tady je jen jeho množství.
t1 = time.time(); K2 = .1; A2 = np.array([0., 8.35, -.5]); N2 = np.array([86, 65, 103]); NF = 384; KP = .025; NP = np.array([344, 412]); PODL = (8.98, 11.84); NPR = 224
E3 = [E * 1. for E in sady]; W2 = 4 * np.pi / NF; i = np.arange(NF) + .5; ph = np.arccos(1 - 2 * i / NF); th = np.pi * (1 + 5 ** .5) * i; S2 = np.stack([np.sin(ph) * np.cos(th), np.cos(ph), np.sin(ph) * np.sin(th)], 1)
def zare(o, d):
    """jas (jen světlost) ze směru d pro tři sady, vzdálenost a zda paprsek narazil na rub"""
    p, t = luc(o, d); h = p >= 0; pm = np.maximum(p, 0); n = Nn[pm]; bk = h & ((n * d).sum(1) > 0); n = np.where(bk[:, None], -n, n); c = NEAR[idx(o + d * np.where(h, t, 0)[:, None] + n * .14)]; a = al[pm]; R = np.zeros((len(o), 3), 'f4'); y = d[:, 1]
    for s in range(3): R[:, s] = np.where(h, ((a * oz(E3[s], n, c)) * JAS).sum(1) / np.pi, 0)
    R[:, 0] += np.where(h, 0, np.where(y > .30, 1., np.where(y > 0, .30, .10)) * 10000 * 1.25 / np.pi * .72 * .98); return R, np.where(h, t, 1e9), bk
def lampy(o, n, vz, rr):
    """přímé světlo lamp s měkkým stínem (vzorky na povrchu svítidla); bez normály střední osvětlenost ze všech stran"""
    R = np.zeros((len(o), 3), 'f4')
    for p, lm, Rl, sd, nk in L:
        if p[1] < A2[1] - .5: continue
        v = p - o; d2 = (v ** 2).sum(1); k = np.where(d2 < 49)[0]
        if n is not None: k = k[(v[k] * n).sum(1) > 0]
        if not len(k): continue
        vi = np.zeros(len(k))
        for _ in range(vz): q = rr.normal(size=(len(k), 3)); q *= max(Rl, .07) / np.linalg.norm(q, axis=1)[:, None]; vi += videt(o[k], p + q)
        E = svit(v[k], d2[k], lm, Rl, nk) * vi / vz; R[k, sd] += E / 4 if n is None else E * (v[k] * n).sum(1) / np.sqrt(d2[k])
    return R
def dil(u):
    co, a, b, sem = u; rr = np.random.default_rng(sem)
    if co < 0:                                                               # mřížka
        o = CF[a:b]; m = len(o); q = rr.normal(size=(m, 4)); q /= np.linalg.norm(q, axis=1)[:, None]; w, x, y, z = q.T; M = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
        d = np.einsum('nij,kj->nki', M, S2).reshape(-1, 3).astype('f4'); R, t, bk = zare(np.repeat(o, NF, 0), d); ru = (bk & (t < .25)).reshape(m, NF).mean(1); return R.reshape(m, NF, 3).sum(1) * W2 / 4 + lampy(o, None, 3, rr), ru
    o = np.c_[PX[a:b, 0], np.full(b - a, PODL[co] + .022), PX[a:b, 1]]; m = len(o); pr = PRO[a:b, None]; g = (np.arange(NPR)[None] + (pr + .5) / 25) / NPR; f = np.pi * (1 + 5 ** .5) * np.arange(NPR)[None] + (pr * 7 % 25) / 25 * 6.2832; s = np.sqrt(g);      # sousedních 5 x 5 bodů má každý jiné paprsky, průměr přes ně zrno zruší
    d = np.stack([s * np.cos(f), np.sqrt(1 - s * s), s * np.sin(f)], -1).reshape(-1, 3).astype('f4')
    R, t, bk = zare(np.repeat(o, NPR, 0), d); return R.reshape(m, NPR, 3).mean(1) * np.pi + lampy(o, np.array([0., 1, 0]), 8, rr), (bk & (t < .4)).reshape(m, NPR).mean(1)
CF = A2 + (np.stack(np.meshgrid(*[np.arange(n) for n in N2], indexing='ij'), -1).reshape(-1, 3) + .5) * K2; PX = np.array([0., -.5]) + (np.stack(np.meshgrid(*[np.arange(n) for n in NP], indexing='ij'), -1).reshape(-1, 2) + .5) * KP
_g = np.stack(np.meshgrid(np.arange(NP[0]) % 5, np.arange(NP[1]) % 5, indexing='ij'), -1).reshape(-1, 2); PRO = (_g[:, 0] * 5 + _g[:, 1]) * 11 % 25
def davky(co, n, k): return [(co, a, min(n, a + k), 1000 * (co + 2) + a) for a in range(0, n, k)]
UK = davky(-1, len(CF), 6000) + davky(0, len(PX), 5000) + davky(1, len(PX), 5000)
with get_context('fork').Pool(4) as pool: V_ = pool.map(dil, UK, chunksize=1)
def sber(co): q = [v for u, v in zip(UK, V_) if u[0] == co]; return np.concatenate([a for a, _ in q]), np.concatenate([b for _, b in q])
G, ru = sber(-1); vol = (ru < .22) & ~zdi(CF); g = np.arange(len(CF)).reshape(N2); VID2 = []
for ax in range(3): a = np.delete(g, -1, ax).ravel(); b = np.delete(g, 0, ax).ravel(); k = vol[a] & vol[b]; a, b = a[k], b[k]; k = videt(CF[a], CF[b] + np.eye(3)[ax] * .04); VID2.append((a[k], b[k]))
for _ in range(4):
    s = G * 2; w = np.full(len(G), 2.)
    for a, b in VID2: np.add.at(s, a, G[b]); np.add.at(s, b, G[a]); np.add.at(w, a, 1); np.add.at(w, b, 1)
    G = s / w[:, None]
nb = np.ravel_multi_index(distance_transform_edt(~vol.reshape(N2), return_distances=False, return_indices=True).reshape(3, -1), N2); G = np.where(vol[:, None], G, G[nb])
def kod(E): return (np.clip(E / MAX, 0, 1) ** .25 * 4095 + .5).astype('i4')      # 12 bitů: v osmi byly v šeru na stěnách vidět skoky po 7 % (#242)
from scipy.ndimage import gaussian_filter, uniform_filter
PL = []
for co in (0, 1):
    E, ru = sber(co); v = ((ru < .12) & ~zdi(np.c_[PX[:, 0], np.full(len(PX), PODL[co] + .1), PX[:, 1]])).reshape(NP); E = E.reshape(*NP, 3); hl = lambda a: gaussian_filter(uniform_filter(a, 5), .7); w = hl(v.astype(float)); F = np.stack([hl(E[..., s] * v) / np.maximum(w, 1e-4) for s in range(3)], -1); ii = distance_transform_edt(w < .3, return_distances=False, return_indices=True); PL.append(kod(F[ii[0], ii[1]]).transpose(1, 0, 2))
def rozdily(a):
    """rozdíl proti předchozí hodnotě v řádku, dolní a horní bajty zvlášť, ať se dobře balí"""
    a = np.moveaxis(a, -1, 0); d = np.diff(a, axis=-1, prepend=0).astype('i2').view('u2'); return (d & 255).astype('u1').tobytes() + (d >> 8).astype('u1').tobytes()
raw = rozdily(kod(G).reshape(*N2, 3).transpose(2, 1, 0, 3)) + b''.join(rozdily(p) for p in PL); h = json.dumps(dict(v=2, n=[int(v) for v in N2], k=K2, a=[float(v) for v in A2], pn=[int(v) for v in NP], pk=KP, pa=[0., -.5], py=list(PODL))).encode(); h += b' ' * ((4 - len(h) % 4) % 4)
out = gzip.compress(np.uint32(len(h)).tobytes() + h + raw, 9, mtime=0); open('stiny.bin', 'wb').write(out); np.savez('stiny.npz', *PL); print('stiny.bin', len(out), 'jemné stíny', round(time.time() - t1), 's')
