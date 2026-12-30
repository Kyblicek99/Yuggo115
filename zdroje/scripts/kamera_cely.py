"""Místo pro kameru Tapo C530WS, odkud je v jednom pevném záběru vidět celý prostor před domem. Spouští se z kořene repozitáře, volitelný parametr je počet vypsaných míst.
Počítá se se skutečným záběrem 88° × 46°. Stříška nad vchodem a truhlíky stínit mohou, okna a římsy jsou vynechané. Souřadnice scény v metrech."""
import sys, numpy as np
sys.path.insert(0, 'zdroje/scripts'); import kamera as K
H, V_ = 88., 46.; ODS = .17; MISTO = (.28, 5.17, -.782)          # cihlový pruh u okna schodiště (#354), odkud jde kabel k zásuvkám; výšku jde v aplikaci měnit
def plocha():
    """celý prostor od domu k chodníku a od zdi ke zdi, na zemi a ve výšce hrudi a hlavy"""
    x, z = K.mriz(.1, 8.3, -4.9, -.9); y = K.zem(x, z); n = len(x); return np.concatenate([np.stack([x, y + d, z], 1) for d in (.05, 1.45)]), np.stack([x, z], 1), n
# květiny v truhlíku pod oknem schodiště, v modelu domu nejsou: plný kvádr, ve skutečnosti mezi nimi něco prosvítá, od listopadu do dubna tam nejsou
KVETY = K.trimesh.creation.box(bounds=[[.50, 4.50, -1.0], [1.87, 4.92, -.62]]); TRUHLIK = K.rs.EmbreeScene(); K.TriangleMesh(TRUHLIK, KVETY.triangles.astype('f4'))
P, XZ, N = plocha(); KDE = {n: (XZ[:, 0] > b[0]) & (XZ[:, 0] < b[1]) & (XZ[:, 1] > b[2]) & (XZ[:, 1] < b[3]) for n, b in K.C.items() if n != 'chodník'}
def videt(o, kvety=True):
    d = P - o; l = np.linalg.norm(d, axis=1); r = K.sc.run(np.repeat([o], len(P), 0).astype('f4'), (d / l[:, None]).astype('f4'), query='DISTANCE'); q = TRUHLIK.run(np.repeat([o], len(P), 0).astype('f4'), (d / l[:, None]).astype('f4'), query='DISTANCE'); return (r > l - .03) & ((q > l - .03) | (not kvety))
def zaber(o, yaw, sklon):
    a, b = np.radians(yaw), np.radians(sklon); f = np.array([np.sin(a) * np.cos(b), -np.sin(b), -np.cos(a) * np.cos(b)]); r = np.array([np.cos(a), 0, np.sin(a)]); u = np.cross(r, f); d = P - o
    x, y, z = d @ r, d @ u, d @ f; l = np.hypot(x, y) + 1e-9; t = np.degrees(np.arctan2(l, z)); return (np.abs(t * x / l) < H / 2) & (np.abs(t * y / l) < V_ / 2)
def nej(o, Y=range(-60, 61, 10), Q=range(30, 81, 5)):
    """nejlepší natočení: kolik procent plochy je v záběru a zároveň nezakryté"""
    v = videt(o); b = max(((float((v & zaber(o, y, s)).mean()), y, s) for y in Y for s in Q)); return max((float((v & zaber(o, y, s)).mean()), y, s) for y in range(b[1] - 8, b[1] + 9, 4) for s in range(b[2] - 4, b[2] + 5, 2) if s <= 85) + (v,)
def popis(o, y, s, v):
    k = zaber(o, y, s); q = lambda m: ' / '.join('%.0f' % (100 * m[i:i + N].mean()) for i in (0, N)); w = v & k
    return f"x {o[0]:.2f} y {o[1]:.2f} ({o[1] - .87:.1f} m nad dlažbou) otočení {y}° sklon {s}° | v záběru {q(k)} | vidět {q(w)} | " + ', '.join(f"{n} {100 * w[:N][m].mean():.0f} / {100 * w[N:][m].mean():.0f}" for n, m in KDE.items())
def fasada():
    """místa na zdi, kde je aspoň 10 cm kolem dokola rovná omítka nebo cihla: x, y, hloubka zdi"""
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    import trimesh; T = []; N_ = []
    for u in K.s.graph.nodes_geometry:
        M, g = K.s.graph[u]
        if g.startswith(('auto', 'kamera')): continue
        m = K.s.geometry[g]; v = trimesh.transform_points(m.vertices, M)[m.faces]; k = (v[..., 2].min(1) < .3) & (v[..., 1].max(1) > 2.5) & (v[..., 1].min(1) < 10); T.append(v[k]); N_ += [g] * int(k.sum())
    f = rs.EmbreeScene(); TriangleMesh(f, np.concatenate(T).astype('f4')); X, Y = np.meshgrid(np.arange(.1, 8.41, .1), np.arange(3.6, 7.9, .1)); n = X.size
    o = np.stack([X.ravel(), Y.ravel(), np.full(n, -3.)], 1).astype('f4'); d = np.repeat([[0, 0, 1]], n, 0).astype('f4'); z = (f.run(o, d, query='DISTANCE') - 3).reshape(X.shape); i = f.run(o, d, query='INTERSECT'); m = np.isin(np.array(N_)[np.maximum(i, 0)], ('omitka', 'cihla')).reshape(X.shape)
    return [(X[a, b], Y[a, b], z[a, b]) for a in range(1, X.shape[0] - 1, 3) for b in range(1, X.shape[1] - 1, 2) if m[a - 1:a + 2, b - 1:b + 2].all() and np.ptp(z[a - 1:a + 2, b - 1:b + 2]) < .02]
if __name__ == '__main__':
    R = []
    for x, y, z in fasada(): o = np.array([x, y, z - ODS]); R.append((o,) + nej(o, range(-60, 61, 15), range(35, 81, 8)))
    R.sort(key=lambda r: -r[1]); print(len(R), 'míst, pokrytí země / hrudi a hlavy v procentech, jeden pevný záběr')
    for r in R[:int(sys.argv[1]) if len(sys.argv) > 1 else 8]: print(popis(r[0], *r[2:]))
    print('nejlepší v každé výšce')
    for y in sorted({r[0][1] for r in R}): print(popis(*(lambda r: (r[0],) + r[2:])(next(r for r in R if r[0][1] == y))))
    print('tabulka pro kamera.js: výška nad dlažbou, natočení a sklon pro celý prostor, vchod a nájezd, viditelná zem a hruď s hlavou v procentech')
    G = [(a, s) for a in range(-10, 71, 2) for s in range(30, 80, 2)]; D = {n: np.concatenate([m, m]) for n, m in KDE.items()}; D['celý prostor'] = np.ones(2 * N, bool)
    for h in np.arange(3.1, 5.21, .3):
        o = np.array([MISTO[0], .87 + h, MISTO[2] - ODS]); v = videt(o); Z = [zaber(o, *g) for g in G]; r = [round(float(h), 1)]
        for n in ('celý prostor', 'před vchodem', 'nájezd'):
            q = np.array([(v & z)[D[n]].mean() for z in Z]); b = np.array(G)[q > q.max() - .006]; m = np.median(b, 0) if n != 'celý prostor' else np.array(G)[q.argmax()]; r += [int(m[0]), int(m[1])]
        k = v & zaber(o, r[1], r[2]); r += [round(100 * k[:N].mean()), round(100 * k[N:].mean())]; print(r, '| před vchodem %.0f / %.0f, nájezd %.0f / %.0f' % tuple(100 * k[s:s + N][KDE[n]].mean() for n in ('před vchodem', 'nájezd') for s in (0, N)))
