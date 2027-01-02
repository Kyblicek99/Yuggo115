"""Kládové lavičky kolem ohniště (#374): přesné kopie přední kládové lavičky z modelu majitele, stejný tvar, rozměry, výška i kresba dřeva, jen otočené do kruhu.
Kruh mlatu má poloměr 1,98 m a vchází se do něj z dlažby (strana -x). Lavička je dlouhá 2 m, takže se vejdou čtyři a vstup zůstává široký přes 2 m."""
import numpy as np
STRED, UHLY, R0 = np.array([5.23, 37.07]), (-100.5, -29.5, 41.5, 112.5), 1.60      # střed mlatu, směry laviček, vzdálenost osy lavičky od středu
SKLON = (-.01114, .03467, .90573)                                                    # rovina mlatu y = a x + b z + c, lavičky na ní leží
PRED = ((1.45, 1.5, 18.3), (2.1, 1.85, 20.4)); DNO, VRCH = 1.5738, 1.7752            # kvádr, ve kterém je v modelu přední lavička, její spodek a vršek
def zem(x, z): return SKLON[0] * x + SKLON[1] * z + SKLON[2]
def smery(u): w = np.radians(u); return np.array([np.cos(w), np.sin(w)]), np.array([-np.sin(w), np.cos(w)])
def kopie(T, U, dz):
    """T = trojúhelníky materiálu drevo, U = jejich uv, dz = posun z do scény; vrátí je i se čtyřmi lavičkami navíc"""
    Q = T + [0, 0, dz]; k = ((Q > PRED[0]) & (Q < PRED[1])).all((1, 2)); L = Q[k]; p = L.reshape(-1, 3)[:, [0, 2]]; assert k.sum() > 1000, k.sum()
    i = ((p[:, None] - p[None, ::7]) ** 2).sum(-1); a, b = np.unravel_index(i.argmax(), i.shape); o = p[a] - p[::7][b]; o = o / np.linalg.norm(o); q = np.stack([-o[1], o[0]]); c = o * (np.ptp(p @ o) / 2 + (p @ o).min()) + q * (np.ptp(p @ q) / 2 + (p @ q).min()); W = [L[..., 0] - c[0], L[..., 2] - c[1]]; s, d = W[0] * o[0] + W[1] * o[1], W[0] * q[0] + W[1] * q[1]
    if np.cross([*q, 0], [*o, 0])[2] * np.cross([*smery(0)[0], 0], [*smery(0)[1], 0])[2] < 0: s = -s      # otočení, ne zrcadlení
    A, B = [T], [U]
    for u in UHLY:
        n, t = smery(u); m = STRED + n * R0; x, z = m[0] + t[0] * s + n[0] * d, m[1] + t[1] * s + n[1] * d
        A.append(np.stack([x, L[..., 1] - DNO + zem(x, z) - .004, z - dz], -1)); B.append(U[k])
    print("benches around the fire", k.sum(), "triangles each, length", round(float(np.ptp(s)), 3), "width", round(float(np.ptp(d)), 3)); return np.concatenate(A), np.concatenate(B)
def objekty():
    """záznam pro posouvání v prohlížeči; všechny čtyři se posouvají spolu"""
    P = np.array([STRED + n * (R0 + d) + t * s for n, t in map(smery, UHLY) for s in (-1.01, 1.01) for d in (-.11, .11)]); a, b = P.min(0) - .01, P.max(0) + .01; y = [zem(*p) for p in P]
    return [["Lavičky u ohniště", STRED[0], round(min(y), 3), STRED[1], [round(a[0], 3), round(min(y) - .02, 3), round(a[1], 3)], [round(b[0], 3), round(max(y) + VRCH - DNO + .01, 3), round(b[1], 3)], ["drevo"]]]
def mista():
    """místa k sezení pro sezeni.js, rozteč jako na přední lavičce"""
    L = []
    for n, t in map(smery, UHLY):
        for s in (-.4, .4): p = STRED + n * R0 + t * s; L.append([[round(p[0], 3), round(zem(*p) + VRCH - DNO, 3), round(p[1], 3)], (-n).round(3).tolist()])
    return L
if __name__ == '__main__': print(objekty(), mista(), sep='\n')
