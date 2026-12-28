"""Místa k sezení a ležení v domě pro prohlížeč (#227): název, sed/leh, bod na sedáku a směr pohledu.
Směr se bere z polohy opěradla. Vstup v mm původního modelu, výstup v metrech scény po změně výšek a šířky."""
import re, numpy as np
import vysky, sirka
JMENA = [('Rohova', None), ('GAUO', None), ('CHAIR', 'židle'), ('BAROVA', 'barová židle'), ('zitting', 'židle')]
def seznam(P, norm):
    R = []; D = [(norm(' '.join(map(str, p[-2:]))), T.reshape(-1, 3).astype(float)) for p, T in P]
    zada = [(b.min(0) + b.max(0)) / 2 for n, b in D if 'rugleuning' in n]
    def dej(n, druh, x, y, z, sx, sz): R.append((n, druh, (x, y, z), (sx, sz)))
    for n, b in D:
        lo, hi = b.min(0), b.max(0); c = (lo + hi) / 2
        if np.ptp(b, axis=0).max() < 350: continue
        if 'zitting' in n:                                              # kancelářské židle: opěradlo je samostatný díl
            q = min(zada, key=lambda a: np.linalg.norm(a - c)); s = c - q; dej('židli', 'sed', c[0], hi[1], c[2], s[0], s[2])
        elif 'CHAIR' in n or 'BAROVA' in n:
            k = b[b[:, 1] > lo[1] + .75 * (hi[1] - lo[1])].mean(0); s = c - k; dej('barovou židli' if 'BAROVA' in n else 'židli', 'sed', c[0], lo[1] + (647 if 'BAROVA' in n else 490), c[2], s[0], s[2])
    # pohovky, postele a lavice: opěradla podle modelu
    y3, y4 = 8600, 11400
    for x in (5750, 6550): dej('pohovku', 'sed', x, y3 + 420, 3820, 0, 1)
    dej('pohovku', 'leh', 7330, y3 + 430, 3560, 0, 1)
    dej('pohovku', 'sed', 5500, y4 + 440, 2045, 1, 0)                  # pracovna v podkroví, zády k x 4680
    dej('pohovku', 'sed', 5450, 2826, 6700, 1, 0); dej('pohovku', 'sed', 5450, 2826, 7700, 1, 0)   # byt v 1. NP
    dej('postel', 'leh', 7294, 2640, 1500, 0, 1)
    for x in (4560, 5530): dej('postel', 'leh', x, y3 + 560, 7050, 0, 1)
    dej('postel', 'leh', 560, y4 + 540, 7990, 1, 0); dej('postel', 'leh', 7930, y4 + 540, 7920, -1, 0)
    dej('lavici', 'sed', 6889, y3 + 450, 8254, 1, 0)
    V = []
    for n, druh, p, s in R:
        x, y, z = p[0] / 1000, p[1] / 1000, p[2] / 1000 - .3; y = vysky.bod(x, y, z); q = sirka.bod([x, y, z]); s = np.array(s, float); s /= np.linalg.norm(s)
        V.append([n, druh, [round(float(v), 3) for v in q], [round(float(v), 3) for v in s]])
    print('míst k sezení', len(V)); return V
