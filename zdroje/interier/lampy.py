"""Stropní světla v místnostech, které v modelu ze SolidWorks žádné svítidlo nemají (#297): světlo se rozsvěcí kliknutím přímo na lampu, tak musí mít každá místnost svoji.
Kulaté opálové svítidlo přisazené ke stropu. Místa jsou v metrech scény (x, z), model má z o 300 mm větší."""
import numpy as np, detaily as D
# podlaha v modelu (mm) a místa: pokoj do zahrady, obývací pokoj, ložnice do ulice, koupelna, chodba, WC; ve 3. NP šatna, ve 4. NP koupelna
BYT = [(2.2, 6.5, 190), (6.3, 3.75, 190), (6.3, 6.9, 190), (6.3, 1.4, 190), (1.15, 3.6, 150), (3.3, 2.9, 150), (2.86, .6, 120)]
MISTA = [(2400., BYT), (5500., BYT), (8600., [(7.5, 7.9, 170)]), (11400., [(3.45, 1.9, 160)])]
def vse(B):
    T = np.concatenate([t for k, L in B.items() if 'strop' in k or 'omitka' in k or 'stena' in k for t in L if len(t)]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[np.abs(n[:, 1]) > .7 * np.linalg.norm(n, axis=1)]; c = 0
    for y0, L in MISTA:
        for x, z, r in L:
            x, z = x * 1000, z * 1000 + 300; k = (T[..., 0].min(1) < x) & (T[..., 0].max(1) > x) & (T[..., 2].min(1) < z) & (T[..., 2].max(1) > z) & (T[..., 1].min(1) > y0 + 1900) & (T[..., 1].max(1) < y0 + 3600); Y = []
            for t in T[k]:
                a, b, q = t[0, [0, 2]], t[1, [0, 2]], t[2, [0, 2]]; M = np.array([b - a, q - a]).T
                if abs(np.linalg.det(M)) < 1: continue
                u, v = np.linalg.solve(M, [x - a[0], z - a[1]])
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: Y.append(t[0, 1] + u * (t[1, 1] - t[0, 1]) + v * (t[2, 1] - t[0, 1]))
            if not Y: print('LAMPA bez stropu', y0, x, z); continue
            y = min(Y); D.soust('int_bila', x, z, [(0, 0), (r * .92, 0), (r * .92, -14), (0, -14)], 32, y); D.soust('int_svetlo', x, z, [(r * .9, -12), (r, -18), (r, -48), (r * .93, -66), (r * .7, -78), (.01, -84)], 32, y); c += 1
    print('stropní světla', c)
