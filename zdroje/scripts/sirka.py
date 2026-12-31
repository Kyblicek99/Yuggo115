"""Šířka domu podle pasportu: mezi sousedními domy je 8,48 m (x = 0 u č. 117, x = 8,48 u č. 113).
Zdrojové modely (house_v3, interiér) mají líc zdiva na -0,08 a 8,58, tedy o 18 cm širší dům. Tady se boky přisunou, okna, dveře a příčky zůstanou na místě.
Zateplení 20 cm zůstává před lícem zdiva (jen nad střechami sousedů). Vnitřní líc bočních zdí: 1. a 2. NP a schodiště 18 cm od hranice (pasport), byt ve 3. a 4. NP 25 cm (cihla 25 cm)."""
import numpy as np
from vysky import rozrez
L = 8.48
BD, BK = 8.23, .25                                        # vnitřní líc bytu ve 3. a 4. NP
VANA_X, VANA_M = (.166, .366, 1.966, 2.166), (.250, .408, 2.008, 2.166)      # koupelna ve 3. NP u vany: okno je uprostřed místnosti a po stranách zbývá 158 mm na stejné oblouky (#306)
OKNO_V = .042                                             # o tolik se posouvá okno koupelny k jihu, zvenku i zevnitř
def _d(x, xs, ds): return x + np.interp(x, xs, ds)
def venku(V):
    """vnější model: body N×3, z zdrojového modelu"""
    V = np.array(V, float); V[..., 0] = _d(V[..., 0], (-.08, .22, 8.0, 8.58), (.08, 0, 0, -.10))
    k = (V[..., 2] > 9.4) & (V[..., 1] > 9.485) & (V[..., 1] < 11.36); V[..., 0][k] += OKNO_V * np.interp(V[..., 0][k], (.10, .22, 2.12, 2.30), (0, 1, 1, 0))      # okno koupelny
    b = (V[..., 2] > 9.3) & (V[..., 1] < 8.05) & (V[..., 1] > 2.1) & (V[..., 0] > L); V[..., 0][b] = L      # balkony na zahradě nepřesahují k č. 113
    q = (V[..., 2] > 9.27) & (V[..., 1] > 2.1) & (V[..., 1] < 8.05) & (V[..., 0] > 4.2); V[..., 0][q] = _d(V[..., 0][q], (4.72, 6.50), (-.18, 0)); return V      # dnešní balkony jsou podle pasportu 4,19 m dlouhé, volný konec je na 4,29
def _bod(x, y, z, byt, sch, nad):
    """byt: levý bok bytu ve 3. a 4. NP; sch: schodiště; nad: patro od 3. NP výš. U oken se posouvá jen proužek u stěny, jinde se rozdíl rozloží na 2 m."""
    ok = (z > 9.36) | (z < np.where(y > 11.7, .72, -.2))
    l = np.where(byt, np.where(ok, _d(x, (.17, .35), (BK - .17, 0)), _d(x, (.17, 2.1), (BK - .17, 0))), np.where(sch, _d(x, (.17, 2.1), (.01, 0)), _d(x, (.17, .45), (.01, 0))))
    r = np.where(nad, np.where(ok, _d(x, (7.7, 8.33), (0, BD - 8.33)), _d(x, (6.0, 8.33), (0, BD - 8.33))), _d(x, (8.1, 8.33), (0, -.03)))
    l = np.where((z > 8.446) & (x > .12) & (x < 2.2) & (y > 8.9) & (y < 11.6), np.where(x < .166, x + .084, np.interp(x, VANA_X, VANA_M)), l)
    v = np.where(x < 4, l, r); v = np.where(x < .1, np.maximum(x + .08, 0), v); return np.where(x > 8.4, np.minimum(x - .10, L), v)
def uvnitr(T, rez=True):
    """interiér: trojúhelníky v konečných výškách, z ve scéně"""
    T = np.array(T, float)
    if not len(T): return T
    if rez:
        m = (T[:, :, 0].min(1) < 2.1) | (T[:, :, 0].max(1) > 6.0); R = T[m]
        for a, h in ((1, 8.5), (2, 4.31), (1, 2.1)): R = rozrez(R, a, h)
        T = np.concatenate([T[~m], R])
    c = T.mean(1)[:, None]; sch = (c[..., 2] < 4.31) & (c[..., 0] < 2.3); nad = c[..., 1] > 8.5; dole = (c[..., 1] < 2.1) & ~sch
    x = _bod(T[..., 0], T[..., 1], T[..., 2], nad & ~sch, sch, nad); T[..., 0] = np.where(dole, T[..., 0], x); return T
def bod(p): return [round(float(uvnitr(np.array([[p] * 3]), False)[0, 0, 0]), 4), *p[1:]]
