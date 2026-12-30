"""Co kamera Tapo C530WS na navrženém místě vidí v jednom záběru, bez otáčení, a co až po otočení. Spouští se jako kamera.py z kořene repozitáře.
Záběr podle údajů výrobce: 88° vodorovně, 46° svisle (objektiv 4 mm, snímač 1/2,7"), obraz 2880 × 1620."""
import numpy as np
import kamera as K
OKO = np.array([2.45, 3.565, -.95]); H, V_ = 88., 46.
def zaber(p, yaw, sklon):
    """body v záběru; yaw 0 = kolmo od domu (−z), kladně doprava při pohledu z domu, sklon dolů. Objektiv na širokém konci soudkuje: přepočet úhel → obraz je lineární."""
    a, b = np.radians(yaw), np.radians(sklon); f = np.array([np.sin(a) * np.cos(b), -np.sin(b), -np.cos(a) * np.cos(b)]); r = np.array([np.cos(a), 0, np.sin(a)]); u = np.cross(r, f)
    d = p - OKO; x, y, z = d @ r, d @ u, d @ f; t = np.degrees(np.arctan2(np.hypot(x, y), z)); l = np.hypot(x, y) + 1e-9; return (np.abs(t * x / l) < H / 2) & (np.abs(t * y / l) < V_ / 2)
def body():
    P = {}
    for n, b in K.C.items():
        x, z = K.mriz(*b)
        for vn, dv in K.V.items():
            p = np.stack([x, K.zem(x, z) + dv, z], 1); d = p - OKO; l = np.linalg.norm(d, axis=1); r = K.sc.run(np.repeat([OKO], len(p), 0).astype('f4'), (d / l[:, None]).astype('f4'), query='DISTANCE'); P[n, vn] = (p, r > l - .03)
    return P
if __name__ == '__main__':
    P = body(); print('celkem dostupné po otočení:', {f'{n}, {v}': int(round(100 * k.mean())) for (n, v), (p, k) in P.items()})
    pct = lambda y, s: {q: 100 * (k & zaber(p, y, s)).mean() for q, (p, k) in P.items()}; R = []
    for y in range(-90, 91, 5):
        for s in range(5, 71, 5): c = pct(y, s); R.append((y, s, c))
    vaha = lambda c, w: sum(c[q] * w.get(q[0], 0) * (1.5 if q[1] != 'zem' else 1) for q in c)
    pis = lambda t, r: print(f'{t}: otočení {r[0]}°, sklon {r[1]}° |', ', '.join(f'{n} {v} {c:.0f}' for (n, v), c in r[2].items()))
    pis('nejlepší jeden záběr na vchod i předprostor', max(R, key=lambda r: vaha(r[2], {'před vchodem': 1.5, 'zbytek předprostoru': 1, 'nájezd': .7})))
    pis('jen vchod', max(R, key=lambda r: vaha(r[2], {'před vchodem': 1}))); pis('jen nájezd', max(R, key=lambda r: vaha(r[2], {'nájezd': 1}))); pis('jen předprostor', max(R, key=lambda r: vaha(r[2], {'zbytek předprostoru': 1})))
    # dvě a tři uložené polohy dohromady
    B = [(y, s, {q: k & zaber(p, y, s) for q, (p, k) in P.items()}) for y in range(-90, 91, 10) for s in range(15, 61, 10)]; W = {'před vchodem': 1.5, 'zbytek předprostoru': 1, 'nájezd': 1}
    sou = lambda L: {q: 100 * np.logical_or.reduce([b[2][q] for b in L]).mean() for q in P}
    d = max(((a, b) for i, a in enumerate(B) for b in B[i:]), key=lambda L: vaha(sou(L), W)); print('dvě polohy', [(q[0], q[1]) for q in d], {f'{n} {v}': round(c) for (n, v), c in sou(d).items()})
    t = max((tuple(d) + (b,) for b in B), key=lambda L: vaha(sou(L), W)); print('tři polohy', [(q[0], q[1]) for q in t], {f'{n} {v}': round(c) for (n, v), c in sou(t).items()})
