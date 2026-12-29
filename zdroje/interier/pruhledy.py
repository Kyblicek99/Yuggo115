"""Která okna a dveře ven jsou vidět z které místnosti. Prohlížeč podle toho uvnitř domu nekreslí okolí za zdmi (pruhledy.js).
Otvory najde podle paprsků, které z místností uniknou uliční nebo zahradní stěnou, a pro každou místnost zjistí viditelné otvory se zavřenými a s otevřenými vnitřními dveřmi."""
import pickle, json, numpy as np
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import label, find_objects, binary_dilation
VYN = ('int_svetlo', 'int_svetlo_h', 'int_stinidlo_h', 'int_sklo', 'int_sklo_r', 'int_stinidlo', 'int_zelen', 'int_kura', 'int_sklo_n')
P = pickle.load(open('pec.pkl', 'rb')); T = np.concatenate([t for k, t, c in P['dily'] if k not in VYN]).astype('f4'); Z = np.concatenate(P['zav']).astype('f4')
for d in json.load(open('extra.json'))['dvere']:                 # zavřené vnitřní dveře
    if d.get('maly') or d.get('gauc') or d['ven'] or d['typ'] == 'vrata': continue
    x0, y0, z0, x1, y1, z1 = d['b']; f = [[(x0 + x1) / 2, z0 - .03, (x0 + x1) / 2, z1 + .03], [x0 - .03, (z0 + z1) / 2, x1 + .03, (z0 + z1) / 2]][int(x1 - x0 > z1 - z0)]; y0 -= .05; y1 += .05
    a, b, c, e = [f[0], y0, f[1]], [f[2], y0, f[3]], [f[2], y1, f[3]], [f[0], y1, f[1]]; Z = np.concatenate([Z, np.array([[a, b, c], [a, c, e]], 'f4')])
R = json.load(open('mistnosti.json')); Y = dict(S=0., A=2.42, B=5.48, C=8.98, D=11.84); rng = np.random.default_rng(1)
sc = [rs.EmbreeScene(), rs.EmbreeScene()]; TriangleMesh(sc[1], T); TriangleMesh(sc[0], np.concatenate([T, Z]))
def body(m, k, n):
    r = np.array(m['r']); S = (r[:, 2] - r[:, 0]) * (r[:, 3] - r[:, 1]); i = rng.choice(len(r), n, p=S / S.sum()); u = rng.random((n, 3)); lo, hi = ((-.6 if k == 'S0' else -1.6, 2.6) if m.get('sch') else (.35, 2.15))
    return np.stack([r[i, 0] + (r[i, 2] - r[i, 0]) * (.06 + .88 * u[:, 0]), Y[k[0]] + lo + (hi - lo) * u[:, 1], r[i, 1] + (r[i, 3] - r[i, 1]) * (.06 + .88 * u[:, 2])], 1)
def unik(k, m, n):
    a = body(m, k, n); d = rng.normal(size=(n, 3)); d[:, 1] *= .6; d /= np.linalg.norm(d, axis=1)[:, None]; p = sc[1].run(a.astype('f4'), d.astype('f4'), query='INTERSECT', output=1)['primID'] < 0; return a[p], d[p]
U = {k: unik(k, m, 250000) for k, m in R.items()}; G = .1; H = {}
for k, (a, d) in U.items():                                       # průchody rovinou obvodové stěny, zvlášť pro každé podlaží (3. a 4. NP přečnívá)
    for s, zr in ((-1, -.45 if R[k].get('sch') or k[0] == 'C' else .3 if k[0] == 'D' else .15), (1, 9.55 if k[0] in 'CD' else 8.9 if k[0] == 'S' else 8.5)):
        q = d[:, 2] * s > .12; t = (zr - a[q, 2]) / d[q, 2]; x = a[q] + d[q] * t[:, None]; x = x[(t > 0) & (x[:, 0] > 0) & (x[:, 0] < 8.6) & (x[:, 1] > -.5) & (x[:, 1] < 14.9)]
        np.add.at(H.setdefault((s, zr), np.zeros((90, 160))), (np.floor(x[:, 0] / G).astype(int), np.floor((x[:, 1] + .5) / G).astype(int)), 1)
OT = []
for (s, zr), h in H.items():
    l, n = label(binary_dilation(h > 6, iterations=1))
    for i, (x, y) in enumerate(find_objects(l)):
        if h[l == i + 1].sum() < 90 or x.stop - x.start < 5 or y.stop - y.start < 5: continue
        OT.append([round(v, 2) for v in (x.start * G - .1, y.start * G - .6, x.stop * G + .1, y.stop * G - .4, zr)]); print(len(OT) - 1, OT[-1], int(h[l == i + 1].sum()))
V = {}; zb = []
for k, m in R.items():
    b = [0, 0]
    for j, o in enumerate(OT):
        for q in (0, 1):
            n = 6000; a = body(m, k, n); c = np.stack([rng.uniform(o[0], o[2], n), rng.uniform(o[1], o[3], n), np.full(n, o[4])], 1); d = c - a; l = np.linalg.norm(d, axis=1); d /= l[:, None]
            r = sc[q].run(a.astype('f4'), d.astype('f4'), query='INTERSECT', output=1)
            if ((r['primID'] < 0)).any(): b[q] |= 1 << j
    V[k] = [b[0], b[0] | b[1]]
    a, d = U[k]; ok = np.zeros(len(a), bool)
    for j, o in enumerate(OT):
        if V[k][1] >> j & 1: t = (o[4] - a[:, 2]) / d[:, 2]; x = a + d * t[:, None]; ok |= (t > 0) & (x[:, 0] > o[0]) & (x[:, 0] < o[2]) & (x[:, 1] > o[1]) & (x[:, 1] < o[3])
    print(k, 'zavřené', [j for j in range(len(OT)) if b[0] >> j & 1], 'otevřené', [j for j in range(len(OT)) if V[k][1] >> j & 1], 'únik mimo', int((~ok).sum()), 'z', len(a)); zb.append((a[~ok], d[~ok]))
A, D = (np.concatenate([z[i] for z in zb]) for i in (0, 1)); 
for i in range(0, len(A), max(1, len(A) // 24)): z = .2 if D[i, 2] < 0 else 8.5; t = (z - A[i, 2]) / D[i, 2]; print(np.round(A[i], 1), np.round(D[i], 2), np.round(A[i] + D[i] * t, 2))
json.dump(dict(otvory=OT, mistnosti={k: dict(r=m['r'], v=V[k], **({'sch': 1} if m.get('sch') else {})) for k, m in R.items()}), open('pruhledy.json', 'w'), separators=(',', ':'))
