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
        elif 'CHAIR' in n and lo[1] < 9000: continue                    # židle u jídelního stolu má na starosti jidelna.py
        elif 'CHAIR' in n or 'BAROVA' in n:
            k = b[b[:, 1] > lo[1] + .75 * (hi[1] - lo[1])].mean(0); s = c - k; dej('barovou židli' if 'BAROVA' in n else 'židli', 'sed', c[0], lo[1] + (647 if 'BAROVA' in n else 490), c[2], s[0], s[2])
    # pohovky, postele a lavice: opěradla podle modelu
    y3, y4 = 8600, 11400
    for x in (5750, 6550): dej('pohovku', 'sed', x, y3 + 420, 3820, 0, 1)
    dej('pohovku', 'leh', 7060, y3 + 430, 3560, 0, 1)
    dej('pohovku', 'sed', 5500, y4 + 440, 2045, 1, 0)                  # pracovna v podkroví, zády k x 4680
    dej('pohovku', 'sed', 5450, 2826, 6700, 1, 0); dej('pohovku', 'sed', 5450, 2826, 7700, 1, 0)   # byt v 1. NP
    dej('postel', 'leh', 7294, 2640, 1500, 0, 1)
    for x in (4560, 5530): dej('postel', 'leh', x, y3 + 560, 7050, 0, 1)
    dej('postel', 'leh', 560, y4 + 540, 7990, 1, 0); dej('postel', 'leh', 7930, y4 + 540, 7920, -1, 0)
    dej('rozložený gauč', 'leh', 5580, y4 + 475, 2070, 1, 0)
    dej('lavici', 'sed', 6889, y3 + 450, 8254, 1, 0)
    dej('puf', 'sed', 3025, y3 + 462, 8822, -1, 0)                 # u toaletního stolku (stolek.py)
    V = []
    for n, druh, p, s in R:
        x, y, z = p[0] / 1000, p[1] / 1000, p[2] / 1000 - .3; y = vysky.bod(x, y, z); q = sirka.bod([x, y, z]); s = np.array(s, float); s /= np.linalg.norm(s)
        V.append([n, druh, [round(float(v), 3) for v in q], [round(float(v), 3) for v in s]])
    print('míst k sezení', len(V)); return V
def doloz(V, dily):
    """Podle hotové geometrie srovná výšku sedáků a u lůžek najde polohu, ve které hlava leží na polštáři a ne v něm.
    K místu 'leh' přidá [oči, kyčle, sklon trupu (rad), výška pat]. Rozměry těla odpovídají člověku 175 cm (telo.js)."""
    import trimesh
    T = np.concatenate([t for k, t, _ in dily if not re.search('svetlo|zelen|sklo', k)]).astype(float); m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)
    def vys(P, y): P = np.asarray(P, float); o = np.c_[P[:, 0], np.full(len(P), y), P[:, 1]]; loc, ri, _ = m.ray.intersects_location(o, np.tile([0., -1, 0], (len(o), 1)), multiple_hits=False); h = np.full(len(P), y - 3.); h[ri] = loc[:, 1]; return h
    V.append(['do vany', 'leh', [.50, 9.17, 8.95], [1., 0.], [[.59, 9.93, 8.95], [.90, 9.33, 8.95], .90, 9.31]])      # trup opřený o čelo vany proti baterii, kolena pokrčená (#327)
    for q in V:
        if len(q) > 4: continue
        if q[0] == 'rozložený gauč': x, y, z = q[2]; q.append([[x + .02, round(y + .20, 3), z], [round(x + .655, 3), round(y + .105, 3), z], .15, round(y + .07, 3)]); continue      # lůžko tu při výpočtu ještě není vysunuté
        x, y, z = q[2]; d = np.array(q[3]); b = np.array([-d[1], d[0]])
        if q[1] == 'sed':
            h = np.median(vys([[x + i, z + j] for i in (-.06, 0, .06) for j in (-.06, 0, .06)], y + .30))
            if abs(h - y) < .16: q[2][1] = round(float(h), 3)
            else: print('sedák', q[0], q[2], 'naměřeno', round(float(h), 3))
            continue
        t = np.arange(-.75, 2.65, .025); s = np.arange(-.2, .21, .05); H = vys([[x + d[0] * a + b[0] * c, z + d[1] * a + b[1] * c] for a in t for c in s], y + .75).reshape(len(t), len(s)); tt, ss = np.meshgrid(t, s, indexing='ij')
        plocha = lambda a, w=.12, p=60: float(np.percentile(H[(np.abs(tt - a) < w) & (np.abs(ss) < .15)], p)); best = None
        for te in np.arange(-.45, .95, .025):
            r = np.hypot(tt - te, ss); k = r < .19; oy = float((H[k] + np.sqrt(.19 ** 2 - r[k] ** 2)).max())        # hlava (koule 19 cm) nesmí do ničeho zasahovat
            for _ in range(3):
                be = 0.; ky = 0.
                for _ in range(6): th = te + .64 * np.cos(be) - .27 * np.sin(be); ky = plocha(th) + .105; be = float(np.arcsin(np.clip((max(oy, ky + .27) - ky - .27 * np.cos(be)) / .64, 0, .9)))
                oy = max(oy, ky + .27 * np.cos(be) + .64 * np.sin(be))
            cena = be * 1.0 + abs(te) * .5 + max(0, .55 - plocha(th + .8) + y - .55) * 2 + max(0, abs(plocha(th + .75) - plocha(th)) - .12) * 3
            osa = np.where(t < th, ky + (th - t) * np.tan(be), ky); K_ = (t > te + .12) & (t < th + .80); cena += 6 * max(0, float((np.percentile(H[:, 2:7], 70, axis=1) - osa)[K_].max()) - .02)      # tělo neprochází polštářem ani opěrkou
            if best is None or cena < best[0]: best = (cena, te, oy, th, ky, be, plocha(th + .84, .06) + .07)
        _, te, oy, th, ky, be, pa = best; B = lambda a, v: [round(float(c), 3) for c in (x + d[0] * a, v, z + d[1] * a)]
        q.append([B(te, oy), B(th, ky), round(be, 3), round(min(max(pa, ky - .06), ky + .05), 3)]); print('leh', q[0], q[2], '→', q[4])
    return V
