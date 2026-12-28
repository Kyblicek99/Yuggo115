"""Rozkládací gauč v pracovně 4. NP (#246): z čela vyjedou dva díly s matrací, stolek uhne ke dveřím. Díly se pohybují jako posuvné dveře (dvere.py, dvere.js)."""
import collections, numpy as np
import detaily as D, dvere as DV
N4 = 11400.; X0, X1, Z0, Z1 = 4920., 5760., 1130., 3010.                      # gauč zády k X0, stejná místa jako v detaily.pohovka
T0, T1 = (6200., 2050.), (6560., 3490.)                                       # stolek: běžné místo a místo při rozloženém gauči
def dil(casti, posun, **k): d = DV.pridej('Gauč', None, None, None, 0, casti, posun=[p / 1000 for p in posun]); d.update(maly=1, skryt=1, gauc=1, **k); return len(DV.D) - 1
def nove(f):
    """co funkce nakreslila, vyjme z pevného vybavení"""
    n = {k: len(v) for k, v in D.OUT.items()}; f(); R = {}
    for k in list(D.OUT):
        L = D.OUT[k][n.get(k, 0):]
        if L: R[k] = np.concatenate(L); del D.OUT[k][n.get(k, 0):]
    return R
def vse():
    a, b = Z0 + 196, Z1 - 196; L = 700.; I = []; m = 'int_textil_k'
    def bedna(o, celo):
        def f():
            for u, v in ((a + o, a + o + 18), (b - o - 18, b - o)): D.box(m, X1 - L, X1 - 14, N4 + 62, N4 + 318, u, v)
            if celo:
                D.box(m, X1 - 14, X1 + 16, N4 + 56, N4 + 330, a, b); [D.box('int_drevo', X1 - 46, X1 - 14, N4 + 13, N4 + 62, u, u + 34) for u in (a + 30, b - 64)]
            else: D.box(m, X1 - 32, X1 - 14, N4 + 62, N4 + 318, a + o, b - o)
        return f
    matrace = lambda y: lambda: D.polstar('int_textil_b', X1 - 14 - L / 2, N4 + y, (a + b) / 2, L, 120, b - a - 46, e=.17)
    I += [dil(nove(bedna(0, 1)), (2 * L, 0, 0)), dil(nove(bedna(22, 0)), (L, 0, 0)), dil(nove(matrace(255)), (2 * L, 160, 0)), dil(nove(matrace(130)), (L, 285, 0))]
    # stolek se vším, co na něm stojí
    S = collections.defaultdict(list)
    for k in list(D.OUT):
        zb = []
        for T in D.OUT[k]:
            q = T.reshape(-1, 3); lo, hi = q.min(0), q.max(0); c = (lo + hi) / 2
            (S[k] if len(q) and lo[1] > N4 + 11 and hi[1] < N4 + 1300 and np.hypot(c[0] - T0[0], c[2] - T0[1]) < 340 and max(hi[0] - lo[0], hi[2] - lo[2]) < 760 else zb).append(T)
        D.OUT[k][:] = zb
    I.append(dil({k: np.concatenate(v) for k, v in S.items()}, (T1[0] - T0[0], -10, T1[1] - T0[1])))
    d = DV.D[I[0]]; d['par'] = I[1:]; d['sl'] = ['Rozložit', 'Složit']; print('gauč', len(I), 'dílů, stolek', {k: len(v) for k, v in S.items()})
