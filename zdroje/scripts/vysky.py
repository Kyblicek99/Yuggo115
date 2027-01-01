"""Výšky nástavby podle návrhu podlah. Zdrojové modely (house_v3, interiér) mají stropy silné jen 30 cm; tady se 3. a 4. NP posune na výšky z návrhu.
1. a 2. NP se nemění. Všechno v metrech scény (0 = podlaha sklepa, ±0,000 = 2,40), z je v souřadnicích zdrojového modelu (scéna + 0,30).

Podlaha 3. NP nad dnešním stropem 2. NP: sundaná mazanina a násyp -0,15 | mezera 0,03 | nosníky 0,40 | deska na trapézovém plechu 0,10 | podlaha 0,10  -> +6,580
Strop nad 3. NP a podlaha 4. NP: omítka 0,01 | železobeton 0,25 | podlaha 0,10  -> 0,36 m. Světlá výška obou podlaží 2,50 m."""
import numpy as np
N3, S3, N4, S4 = 8.98, 11.48, 11.84, 14.34                             # podlaha a strop 3. NP, podlaha a strop 4. NP
D3, DS3, D4, DS4 = N3 - 8.60, S3 - 11.10, N4 - 11.40, S4 - 13.90       # o kolik se co zvedá proti zdrojovému modelu
XV = 2.62                                                             # schodišťová věž končí
F = lambda *b: (np.array([p[0] for p in b]), np.array([p[1] for p in b]))
SKLO4 = [(12.90, D4), (13.30, DS4)]                                    # okna a dveře 4. NP: vyšší o rozdíl světlé výšky, rámy beze změny
VNE = F((8.483, 0), (9.0, D3), (10.905, D3), (10.945, D4), *SKLO4)      # fasáda: zdivo mezi římsou a okny 3. NP, nadpraží, sklo 4. NP
VEZ = F((9.42, 0), (10.30, DS4))                                       # věž: zdivo mezi dvěma schodišťovými okny
UVN = F((8.45, 0), (8.59, D3), (10.82, D3), (11.08, DS3), (11.12, DS3), (11.39, D4), (13.62, D4), (13.88, DS4))
UVF = F((8.45, 0), (8.59, D3), (10.82, D3), (11.08, DS3), (11.12, DS3), (11.39, D4), *SKLO4)
SCH = F((8.30, 0), (8.60, D3), (11.40, D4), (13.62, D4), (13.88, DS4))                             # schodiště 3. až 4. NP: všechny stupně stejně vysoké
SCS = F((8.30, 0), (8.60, D3), (11.40, D4), (11.95, DS4))               # stěny šachty a šikmý strop nad ní
def f(y, m): return y + np.interp(y, *m)
def rozrez(T, osa, h=0):
    """trojúhelníky přes rovinu osa = h rozdělí, ostatní nechá; osa smí být i funkce bodů, dělí se tam, kde je nula"""
    d = osa(T) if callable(osa) else T[:, :, osa] - h; d = np.where(np.abs(d) < 1e-6, 0, d); k = (d.min(1) < 0) & (d.max(1) > 0)
    if not k.any(): return T
    o = [T[~k]]
    for t, s in zip(T[k], d[k]):
        for z in (1, -1):
            P = []
            for i in range(3):
                j = (i + 1) % 3
                if s[i] * z >= 0: P.append(t[i])
                if s[i] * s[j] < 0: P.append(t[i] + (t[j] - t[i]) * s[i] / (s[i] - s[j]))
            for i in range(1, len(P) - 1): o.append(np.array([[P[0], P[i], P[i + 1]]]))
    return np.concatenate(o)
def rozrez_vse(T, roviny):
    m = T[:, :, 1].max(1) > 8.3; R = T[m]
    for a, h in roviny: R = rozrez(R, a, h)
    return np.concatenate([T[~m], R])
def dum(T):
    """vnější model domu"""
    T = rozrez_vse(np.asarray(T, float), ((0, XV), (2, .75))); c = T.mean(1); v = (c[:, 0] < XV) & (c[:, 2] < .75); y = T[..., 1]; r = np.where(v[:, None], f(y, VEZ), f(y, VNE))
    p = (np.abs(y - 8.60) < .03).all(1) & ~v; r[p] = y[p] + D3; T = T.copy(); T[..., 1] = r; return T
def uvnitr(T, rez=True):
    """interiér: nábytek se posouvá celý, natahují se jen stěny u stropu; sklo a ostění 4. NP a věž jako zvenku"""
    T = np.asarray(T, float)
    if not len(T): return T
    if rez:                                                             # řeže se jen tam, kde se posun na rovině opravdu mění
        g = lambda T, m, r: np.concatenate([T[~m], rozrez_vse(T[m], r)]) if m.any() else T
        T = g(T, (T[:, :, 2].min(1) < 3.24) & (T[:, :, 1].max(1) > 8.6), ((0, 2.25),)); T = g(T, T[:, :, 0].mean(1) < 2.25, ((2, 0.), (2, 3.24), (2, 1.6))); T = g(T, T[:, :, 1].max(1) > 12.9, ((2, .955), (2, 9.745)))
    c = T.mean(1); x, z = c[:, 0], c[:, 2]; y = T[..., 1]; r = f(y, UVN); s = lambda m, q: np.copyto(r, f(y, q), where=np.broadcast_to(m[:, None], r.shape))
    s((z > 9.745) | (z < .955), UVF); sch = (x < 2.25) & ((z < 3.24) | (np.abs(T[:, :, 2] - 3.247) < .002).all(1) & (y.max(1) < 8.77)); s(sch, SCS); s(sch & (z > 1.6), SCH); s((x < 2.25) & (z < .002), VEZ); T = T.copy(); T[..., 1] = r; return T
def spolecne(T):
    """stěny ve společném schodišti pod rameny bytu (nové výšky, z ve scéně): vrátí díly bytu a díly společné"""
    y0 = f(9.995, SCH); k1, k2 = (.6 * (N4 - N3) / 2.96, .66 * (N4 - N3) / 2.96)      # spodek podesty bytu a sklon obou ramen
    m = (T[:, :, 0].min(1) > .1) & (T[:, :, 0].max(1) < 2.25) & (T[:, :, 2].max(1) < 3.05) & (T[:, :, 1].min(1) < N4 - .14); R = T[m]
    pr = lambda P: np.where(P[..., 0] < 1.14, y0 + k1 * np.maximum(P[..., 2] - .7, 0), y0 - k2 * np.maximum(P[..., 2] - .4, 0))
    for a, h in ((0, 1.14), (2, .4), (2, .7)): R = rozrez(R, a, h)
    R = rozrez(R, lambda P: P[..., 1] - np.where(P.mean(1)[:, None, 0] < 1.14, y0 + k1 * np.where(P.mean(1)[:, None, 2] > .7, P[..., 2] - .7, 0), y0 - k2 * np.where(P.mean(1)[:, None, 2] > .4, P[..., 2] - .4, 0)))
    c = R.mean(1); k = c[:, 1] < pr(c); return np.concatenate([T[~m], R[~k]]), R[k]
def bod(x, y, z):
    """jeden bod interiéru, z ve scéně"""
    return float(uvnitr(np.array([[[x, y, z + .3]] * 3]), False)[0, 0, 1])
