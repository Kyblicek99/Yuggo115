"""Lavičky kolem ohniště (#374): kulatina s rovným sedákem na dvou příčných kládách, stejná jako přední kládová lavička, jen silnější a vyšší na sezení.
Kruh mlatu má poloměr 1,98 m a vchází se do něj z dlažby (strana -x). Volným vstupem se vejdou čtyři lavičky dlouhé 1,5 m, blíž než metr a půl ke středu žádná nestojí kvůli žáru."""
import numpy as np, trimesh
STRED, UHLY, DEL, DNO = (5.23, 37.07), (-88.5, -25.5, 37.5, 100.5), 1.50, (2.080, 2.098, 2.162, 2.193)      # střed mlatu, směry laviček, délka, výška mlatu pod nohama
R0, KL, RK, SED = 1.61, .165, .088, .43                                # vzdálenost osy lavičky od středu, poloměr kulatiny a příčné klády, výška sedáku
def _valec(r, d, n, rez=None):
    """kulatina podél osy s (0), průřez (t, y); rez = výška, ve které je nahoře seříznutá; uv: kresba jednoho prkna se po obvodu zrcadlí, spára mezi prkny se nedotkne"""
    a = np.linspace(0, 2 * np.pi, n + 1) + np.pi / 2; P = np.stack([r * np.cos(a), r * np.sin(a)], 1); P *= (1 + .012 * np.sin(3 * a + 1) + .008 * np.sin(5 * a))[:, None]
    if rez is not None: P[:, 1] = np.minimum(P[:, 1], rez)
    h = d / 2; f = .012; S = [(-h, 1 - f / r), (-h + f, 1), (h - f, 1), (h, 1 - f / r)]; T, U = [], []
    for (s0, k0), (s1, k1) in zip(S[:-1], S[1:]):
        for i in range(n): q = [np.array([s, *(P[j] * k)]) for s, k, j in ((s0, k0, i), (s1, k1, i), (s1, k1, i + 1), (s0, k0, i + 1))]; u = [(abs((j + 3) % 6 - 3) * .0255 + .003, s / 1.5) for s, j in ((s0, i), (s1, i), (s1, i + 1), (s0, i + 1))]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; U += [[u[0], u[1], u[2]], [u[0], u[2], u[3]]]
    for s, k, e in ((-h, S[0][1], 1), (h, S[3][1], -1)):
        for i in range(n): q = [np.array([s, 0, 0]), np.array([s, *(P[i] * k)]), np.array([s, *(P[i + 1] * k)])][::e]; T.append(q); z = [0, np.hypot(*P[i]), np.hypot(*P[i + 1])][::e]; U.append([(.003 + v * .45, w * .004) for v, w in zip(z, (i + .5, i, i + 1)[::e])])      # čelo: letokruhy
    T, U = np.array(T), np.array(U); m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)
    return (T, U) if m.volume > 0 else (T[:, ::-1], U[:, ::-1])
def vse():
    """trojúhelníky ve scéně a jejich uv do textury dřeva (dvanáct prken po 14 cm, 1,5 m)"""
    A, B = [], []
    for k, (u, y) in enumerate(zip(UHLY, DNO)):
        w = np.radians(u); n, t = np.array([np.cos(w), np.sin(w)]), np.array([-np.sin(w), np.cos(w)]); c = np.array(STRED) + n * R0; rez = .125; yl = SED - rez
        for j, (T, U) in enumerate([_valec(KL, DEL, 26, rez)] + [_valec(RK, .46, 18)] * 2):
            if j == 0: s, d, h = T[..., 0], T[..., 1], T[..., 2] + yl
            else: s, d, h = -T[..., 1] + (-.48, .48)[j - 1], T[..., 0], T[..., 2] + RK      # příčná kláda
            A.append(np.stack([c[0] + t[0] * s + n[0] * d, y + h, c[1] + t[1] * s + n[1] * d], -1)); q = (k * 5 + j * 3 + 1) % 12; B.append(np.stack([q / 12 + U[..., 0], U[..., 1] + k * .37 + j * .21], -1))
    T = np.concatenate(A); m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)
    return T, np.concatenate(B)
def objekty():
    """záznamy pro posouvání v prohlížeči; všechny čtyři se posouvají spolu"""
    P = vse()[0].reshape(-1, 3); a, b = P.min(0) - .01, P.max(0) + .01; return [["Lavičky u ohniště", STRED[0], round(float(a[1]), 3), STRED[1], a.round(3).tolist(), b.round(3).tolist(), ["drevo_per"]]]
def mista():
    """místa k sezení pro sezeni.js"""
    L = []
    for u, y in zip(UHLY, DNO): w = np.radians(u); n, t = np.array([np.cos(w), np.sin(w)]), np.array([-np.sin(w), np.cos(w)]); L += [[(np.array(STRED) + n * R0 + t * s).round(3).tolist(), round(y + SED, 3), (-n).round(3).tolist()] for s in (-.36, .36)]
    return L
if __name__ == '__main__': T, U = vse(); print(len(T), objekty(), mista(), sep='\n')
