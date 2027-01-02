"""Dekorace a zařízení podle vizualizací interiéru od majitele: přehozy, polštáře, vázy, svíčky, knihy, květináče, ručníky, hračky,
lišty na stěnách, závěsy, vestavby a křesla. Tvary i vzory vznikají tady, z obrázků se nic nepřebírá. Rozměry v mm v souřadnicích modelu (z = z scény + 300)."""
import numpy as np, trimesh
import detaily as D
R = np.random.default_rng(71); N3, N4 = 8600., 11400.
HOR = [None]
# ---------------------------------------------------------------- pomůcky
def vrstvy(B, UV):
    """vodorovné plochy celého domu, podle nich se předměty staví na nábytek"""
    L = [t for k, q in B.items() if not k.startswith('dup_') or k == 'dup_int_dub' for t in q if len(t)] + [t for q in UV.values() for t, _ in q] + [t for q in D.OUT.values() for t in q] + [t for _, t, _ in D.UVO]
    T = np.concatenate(L); T = T[T[:, :, 1].min(1) > 8000]; HOR[0] = T[np.abs(D.nor(T)[:, 1]) > .75]
def top(x, z, ymax=1e9, ymin=0):
    """nejvyšší plocha v místě (x, z) pod výškou ymax"""
    T = HOR[0]; k = (T[:, :, 0].min(1) <= x) & (T[:, :, 0].max(1) >= x) & (T[:, :, 2].min(1) <= z) & (T[:, :, 2].max(1) >= z) & (T[:, :, 1].max(1) < ymax) & (T[:, :, 1].min(1) > ymin); T = T[k]
    if not len(T): raise ValueError(f'pod ({x}, {z}) není plocha do výšky {ymax}')
    a, b, c = (T[:, i][:, [0, 2]] for i in range(3)); p = np.array([x, z]); cr = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; d = cr(b - a, c - a); d = np.where(np.abs(d) < 1e-6, 1e-6, d); s = cr(p - a, c - a) / d; t = cr(b - a, p - a) / d; o = (s >= -1e-3) & (t >= -1e-3) & (s + t <= 1.001)
    if not o.any(): raise ValueError(f'pod ({x}, {z}) není plocha do výšky {ymax}')
    return float((T[:, 0, 1] + s * (T[:, 1, 1] - T[:, 0, 1]) + t * (T[:, 2, 1] - T[:, 0, 1]))[o].max())
def otoc(T, x, z, st):
    a = np.radians(st); q = np.asarray(T, float).copy(); u, w = q[..., 0] - x, q[..., 2] - z; q[..., 0] = x + u * np.cos(a) + w * np.sin(a); q[..., 2] = z - u * np.sin(a) + w * np.cos(a); return q
class Otocene:
    """vše, co se přidá uvnitř bloku, se otočí kolem svislé osy v (x, z)"""
    def __init__(s, x, z, st): s.p = (x, z, st)
    def __enter__(s): s.n = {k: len(v) for k, v in D.OUT.items()}; s.o = len(D.OBR)
    def __exit__(s, *e):
        for k, v in D.OUT.items():
            for i in range(s.n.get(k, 0), len(v)): v[i] = otoc(v[i], *s.p)
        for i in range(s.o, len(D.OBR)): D.OBR[i] = (otoc(D.OBR[i][0], *s.p), D.OBR[i][1])
def hrana(m, x0, x1, y0, y1, z0, z1, r=6):
    """kvádr se zkosenými hranami shora"""
    P = lambda y, o: np.array([[x0 + o, y, z0 + o], [x1 - o, y, z0 + o], [x1 - o, y, z1 - o], [x0 + o, y, z1 - o]]); L = [P(y0, 0), P(y1 - r, 0), P(y1, r)]; T = []
    for A, B in zip(L[:-1], L[1:]):
        for i in range(4): j = (i + 1) % 4; T += [[A[i], B[j], A[j]], [A[i], B[i], B[j]]]
    q = L[-1]; T += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]; q = L[0]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; D.add(m, T)
def koule(m, x, y, z, r, sx=1, sy=1, sz=1, d=2): s = trimesh.creation.icosphere(subdivisions=d); D.add(m, (s.vertices * r * [sx, sy, sz] + [x, y, z])[s.faces])
def valec(m, x, y, z, r, h, n=20, r2=None): D.soust(m, x, z, [(0, 0), (r, 0), (r if r2 is None else r2, h), (0, h)], n, y)
# ---------------------------------------------------------------- drobnosti
def kniha(m, x0, x1, z0, z1, y, t): v = min(4, t * .18); D.box(m, x0, x1, y, y + v, z0, z1); D.box(m, x0, x1, y + t - v, y + t, z0, z1); D.box(m, x0, x0 + 4, y, y + t, z0, z1); D.box('int_papir', x0 + 4, x1 - 5, y + v, y + t - v, z0 + 5, z1 - 5)
def stoh(x, z, y, n=3, a=230, b=165, st=0, barvy=(0, 4, 2, 0, 5)):
    """ležící knihy, vrací horní výšku"""
    for i in range(n):
        t = R.uniform(18, 34); s = 1 - .06 * i
        with Otocene(x, z, st + R.uniform(-9, 9)): kniha('int_kniha%d' % barvy[i % len(barvy)], x - a * s / 2, x + a * s / 2, z - b * s / 2, z + b * s / 2, y, t)
        y += t + .4
    return y
def svicka(x, z, y, r=38, h=85, sklo='int_sklo', hori=True):
    D.soust(sklo, x, z, [(0, 0), (r, 0), (r, h), (r - 3, h), (r - 3, 6)], 24, y); valec('int_vosk', x, y + 5, z, r - 4, h * .62, 20); D.tyc('int_cerna', [x, y + h * .62, z], [x, y + h * .62 + 14, z], 1.2, 5)
    if hori: D.soust('int_plamen', x, z, [(0, 0), (4.5, 7), (3.4, 15), (0, 27)], 8, y + h * .62 + 9)
def davkovac(x, z, y, st=0, v=1.):
    """lahvička z hnědého skla s pumpičkou"""
    D.soust('int_sklo_h', x, z, [(0, 0), (31, 0), (33, 5), (33, 105 * v), (24, 122 * v), (13, 128 * v), (13, 136 * v), (0, 136 * v)], 20, y); valec('int_cerna', x, y + 134 * v, z, 15, 14, 14); D.tyc('int_cerna', [x, y + 146 * v, z], [x, y + 170 * v, z], 4, 8); a = np.radians(st)
    D.tyc('int_cerna', [x - 10 * np.cos(a), y + 172 * v, z - 10 * np.sin(a)], [x + 44 * np.cos(a), y + 170 * v, z + 44 * np.sin(a)], 6, 8); b = np.linspace(-.9, .9, 7); q = lambda yy: np.stack([x + 33.6 * np.cos(a + b), np.full(7, yy), z + 33.6 * np.sin(a + b)], 1); A, B = q(y + 26), q(y + 86 * v)
    D.add('int_papir', np.concatenate([np.stack([A[:-1], B[1:], A[1:]], 1), np.stack([A[:-1], B[:-1], B[1:]], 1)]))
def tacek(m, x, z, y, a, b, h=16): D.box(m, x - a / 2, x + a / 2, y, y + 6, z - b / 2, z + b / 2); [D.box(m, *q) for q in ((x - a / 2, x + a / 2, y, y + h, z - b / 2, z - b / 2 + 8), (x - a / 2, x + a / 2, y, y + h, z + b / 2 - 8, z + b / 2), (x - a / 2, x - a / 2 + 8, y, y + h, z - b / 2, z + b / 2), (x + a / 2 - 8, x + a / 2, y, y + h, z - b / 2, z + b / 2))]
def miska(m, x, z, y, r=70, h=48): D.soust(m, x, z, [(0, 0), (r * .42, 0), (r * .78, h * .35), (r, h), (r - 5, h), (r * .72, h * .42), (r * .3, h * .18), (0, h * .16)], 28, y)
def houba(x, z, y): D.polstar('int_houba', x, y + 24, z, 88, 48, 62, 15, 0, .75)
def ptacek(x, z, y, st=0):
    with Otocene(x, z, st): koule('int_keramika_p', x, y + 34, z, 34, 1.35, .95, .9); koule('int_keramika_p', x + 38, y + 68, z, 20); D.soust('int_keramika_p', x, z, [(0, 0), (22, 0), (20, 8), (0, 8)], 12, y); D.add('int_keramika_p', [[[x + 54, y + 70, z - 5], [x + 54, y + 70, z + 5], [x + 72, y + 64, z]], [[x - 36, y + 44, z - 14], [x - 36, y + 44, z + 14], [x - 88, y + 62, z]], [[x - 36, y + 36, z - 14], [x - 88, y + 62, z], [x - 36, y + 36, z + 14]]])
def rucniky(m, x, z, y, a, b, n, st=0):
    """složené ručníky na sobě"""
    for i in range(n):
        with Otocene(x, z, st + R.uniform(-3, 3)): D.polstar(m, x, y + 19, z, a * R.uniform(.96, 1.02), 40, b * R.uniform(.96, 1.02), e=.22)
        y += 36
    return y + 2
def plocha(m, P, tl=0):
    """látka z mřížky bodů P[i, j, 3]; tl = tloušťka"""
    A, B, C, E = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; T = np.concatenate([np.stack([A, C, B], 2).reshape(-1, 3, 3), np.stack([A, E, C], 2).reshape(-1, 3, 3)]); D.add(m, T)
def rucnik(m, a, b, delka, vlny=2, zad=.8, sm=1, hl=26):
    """ručník přehozený přes tyč mezi body a, b; sm = strana, kam visí přední díl"""
    a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, 15); o = np.cross((b - a) / np.linalg.norm(b - a), [0, 1, 0]) * sm; L = [(-1, -delka * zad), (-1, -delka * zad * .5), (-1, -20), (0, 6), (1, -20), (1, -delka * .35), (1, -delka * .7), (1, -delka)]
    P = np.array([[a + (b - a) * t + o * (s * hl / 2 + (3 + 5 * abs(y) / delka) * np.sin(t * 6.28 * vlny + .6) * abs(s)) + np.array([0, y, 0]) for t in u] for s, y in L]); plocha(m, P); plocha(m, P + o * 5)
def zupan(x, y, z, osa, sm, m='int_vafle', d=780, s=230):
    """ručník nebo župan na háčku: nahoře stažený, dole volný"""
    H = [(0, 14), (60, 40), (160, .30 * s), (330, .40 * s), (560, .46 * s), (d, .5 * s)]; w = np.linspace(-1, 1, 25); P = []
    for h, q in H: c = 16 + 18 * h / d + (9 + 13 * h / d) * np.sin(w * 11 + h * .002); P.append(np.stack([x + sm * c, np.full(25, y - h), z + w * q], 1) if osa == 0 else np.stack([x + w * q, np.full(25, y - h), z + sm * c], 1))
    plocha(m, np.array(P)); e = np.array([1, 0, 0] if osa == 0 else [0, 0, 1]) * sm; p = np.array([x, y + 6, z], float); D.tyc('int_med', p, p + e * 34, 7, 12); D.tyc('int_med', p, p + e * 5, 22, 18)
# ---------------------------------------------------------------- květiny
def list_(L, p, q, u, l, s): q = q / np.linalg.norm(q); w = np.cross(q, u); w /= np.linalg.norm(w) + 1e-6; n = np.cross(w, q); a, b, c, d, e = p, p + q * l * .45 + w * s + n * 3, p + q * l, p + q * l * .45 - w * s + n * 3, p + q * l * .5 - n * 2; L += [[a, b, e], [b, c, e], [c, d, e], [d, a, e]]
def previslost(x, z, y, sm=(1, 0), n=7, v=420, kv='int_keramika_p', r=62, h=95, hr=60):
    """květináč s převislou rostlinou; sm = směr, kam šlahouny padají, hr = vzdálenost hrany police"""
    D.soust(kv, x, z, [(0, 0), (r * .72, 0), (r, h * .55), (r * .95, h), (r * .8, h), (r * .8, h * .85), (0, h * .85)], 22, y); L = []; s = np.array([sm[0], 0, sm[1]], float); b = np.array([-s[2], 0, s[0]])
    for i in range(n + 12):
        if i < n: t = (i + .5) / n * 2 - 1; d = v * R.uniform(.45, 1); C = [np.array([x, y + h * .9, z]), np.array([x, y + h + 50, z]) + s * r * .7 + b * t * r * .7, np.array([x, y + h * .5, z]) + s * (hr + 22) + b * t * r * 1.3, np.array([x, y - d * .5, z]) + s * (hr + 30 + 14 * np.sin(i)) + b * t * r * 1.5, np.array([x, y - d, z]) + s * (hr + 24) + b * t * r * 1.4 + b * 20 * np.sin(i * 2)]
        else: a = R.random() * 6.28; g = np.array([np.cos(a), 0, np.sin(a)]); C = [np.array([x, y + h * .9, z]), np.array([x, y + h + R.uniform(40, 95), z]) + g * r * .7, np.array([x, y + h + R.uniform(5, 60), z]) + g * r * R.uniform(1.1, 1.6)]
        C = np.array(C); t = np.linspace(0, len(C) - 1, 5 * (len(C) - 1) + 1); P = np.stack([np.interp(t, np.arange(len(C)), C[:, k]) for k in range(3)], 1); P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        for p, q in zip(P[:-1:2], P[2::2]): D.tyc('int_kura', p, q, 1.4, 3)
        for j in range(3, len(P)): u = P[j] - P[j - 1]; u /= np.linalg.norm(u) + 1e-6; g = R.normal(size=3); g -= u * (g @ u); g[1] -= .5; list_(L, P[j], g, np.array([0, 1., 0]) + .3 * R.normal(size=3), R.uniform(30, 46), R.uniform(13, 18))
    D.add('int_zelen', L)
def bylinka(x, z, y, r=45, h=80, v=130, kv='int_keramika_p', n=26):
    D.soust(kv, x, z, [(0, 0), (r * .75, 0), (r, h), (r * .85, h), (r * .85, h * .88), (0, h * .88)], 20, y); L = []
    for _ in range(n):
        a = R.random() * 6.28; s = R.uniform(0, .75); u = np.array([np.cos(a) * s, 1, np.sin(a) * s]); u /= np.linalg.norm(u); p0 = np.array([x + np.cos(a) * r * .4, y + h * .85, z + np.sin(a) * r * .4]); d = v * R.uniform(.55, 1); D.tyc('int_kura', p0, p0 + u * d, 1.2, 3)
        for i in range(4): q = R.normal(size=3); q[1] = abs(q[1]) * .5; list_(L, p0 + u * d * (.35 + .2 * i), q, u, R.uniform(22, 34), R.uniform(8, 12))
    D.add('int_zelen', L)
def kytice(x, z, y, h=190, r=52, v=330, sklo='int_sklo', bile=True, n=13):
    """rýhovaná váza s drobnými bílými kvítky"""
    a = np.linspace(0, 2 * np.pi, 49); w = 1 + .05 * np.cos(a * 16); Q = [(0, .62), (.12, .8), (.45, 1.), (.8, .78), (1, .86)]; P = np.array([[[x + r * k * w[i] * np.cos(a[i]), y + h * t, z + r * k * w[i] * np.sin(a[i])] for i in range(49)] for t, k in Q]); plocha(sklo, P); valec(sklo, x, y, z, r * .6, 4, 16); s = trimesh.creation.icosphere(subdivisions=0); K = []
    for _ in range(n):
        b = R.random() * 6.28; g = R.uniform(.1, .6); u = np.array([np.cos(b) * g, 1, np.sin(b) * g]); u /= np.linalg.norm(u); p0 = np.array([x, y + 14, z]); d = h + v * R.uniform(.45, .85) - 20; D.tyc('int_stonek', p0, p0 + u * d * .8, 1.4, 3)
        for _ in range(9): q = p0 + u * d * R.uniform(.72, 1) + R.normal(size=3) * 26; D.tyc('int_stonek', p0 + u * d * .7, q, .8, 3); K.append((s.vertices * R.uniform(5, 8.5) + q)[s.faces])
    D.add('int_papir' if bile else 'int_zelen', np.concatenate(K))
# ---------------------------------------------------------------- textil
def prehoz(m, S, x0, x1, z0, z1, dole, tras=2, tl=13, kr=26, vlna=5, delka=70):
    """pletený přehoz přes nábytek: jde po povrchu, okraje dolů, na dvou koncích třásně. tras = osa, na jejíchž koncích jsou třásně"""
    from scipy.ndimage import maximum_filter, gaussian_filter
    X = np.arange(x0, x1 + 1, kr); Z = np.arange(z0, z1 + 1, kr); H = np.array([[max(dole, D.nahore(S, x, z) or dole) for z in Z] for x in X]); H = np.maximum(maximum_filter(H, 3), gaussian_filter(maximum_filter(H, 5), 1.0)); f = R.random(4) * 6.28
    H = H + tl + np.array([[vlna * (1 + np.sin(x * .021 + z * .006 + f[0]) * np.sin(z * .017 + f[1])) for z in Z] for x in X]); XX, ZZ = np.meshgrid(X, Z, indexing='ij'); P = np.stack([XX + 6 * np.sin(ZZ * .02 + f[2]), H, ZZ + 6 * np.sin(XX * .02 + f[3])], -1); plocha(m, P)
    for e in ((0, 1), (-1, -2)):                                       # třásně
        A, B = (P[:, e[0]], P[:, e[1]]) if tras == 2 else (P[e[0]], P[e[1]]); s = np.linspace(0, len(A) - 1, int(np.linalg.norm(np.diff(A, axis=0), axis=1).sum() / 15)); I = lambda Q: np.stack([np.interp(s, np.arange(len(Q)), Q[:, k]) for k in range(3)], 1); a, b = I(A), I(B); d = a - b; d /= np.linalg.norm(d, axis=1)[:, None]; L = []
        for p, q in zip(a, d):
            q = q + R.normal(size=3) * .10; k = p + q * delka * R.uniform(.8, 1.1)
            if p[1] - dole > 40: k = p + (q * .35 + np.array([0, -1, 0])) * delka * R.uniform(.8, 1.1)
            k[1] = max(k[1], dole + 3); w = np.array([d[0][2], 0, -d[0][0]]); w = w / (np.linalg.norm(w) + 1e-6) * 4 if np.linalg.norm(w) > .1 else np.array([4., 0, 0]) if tras == 2 else np.array([0, 0, 4.]); L += [[p - w, p + w, k + w * .4], [p - w, k + w * .4, k - w * .4]]
        D.add(m, L)
def perina(S, x0, x1, z0, z1, dole, m='int_textil_b', ctv=165):
    """prošívaná peřina přes matraci"""
    X = np.arange(x0, x1 + 1, 27.5); Z = np.arange(z0, z1 + 1, 27.5); H = np.array([[max(dole, D.nahore(S, x, z) or dole) for z in Z] for x in X]); from scipy.ndimage import gaussian_filter, maximum_filter
    H = gaussian_filter(maximum_filter(H, 3), .7); XX, ZZ = np.meshgrid(X, Z, indexing='ij'); q = np.abs(np.sin((XX - x0) / ctv * np.pi) * np.sin((ZZ - z0) / ctv * np.pi)) ** .42; o = np.minimum(np.minimum(XX - x0, x1 - XX), np.minimum(ZZ - z0, z1 - ZZ)); H = H + 16 + 26 * q * np.clip(o / 60 + .25, 0, 1) + 5 * np.sin(XX * .011 + 1) * np.sin(ZZ * .013); H[[0, -1]] -= 14; H[:, [0, -1]] -= 14; P = np.stack([XX, H, ZZ], -1); plocha(m, P); D.add(m, []) if 0 else None; T = D.OUT[m][-1]; return np.concatenate([S, T])
def polstar2(m, x, y, z, sx, sy, tl, ry=0, rx=0):
    """polštář s ušima v rozích a lemem"""
    n = 13; a = np.linspace(-1, 1, n); U, V = np.meshgrid(a, a, indexing='ij'); t = np.sqrt(np.clip(1 - U ** 2, 0, 1) * np.clip(1 - V ** 2, 0, 1)) ** .75; k = 1 - .07 * (1 - U ** 2) * 0 - .06 * (np.abs(U) * (1 - V ** 2) + 0); k2 = 1 - .06 * np.abs(V) * (1 - U ** 2); T = []
    for s in (1, -1): P = np.stack([U * sx / 2 * k, V * sy / 2 * k2, s * t * tl / 2], -1); A, B, C, E = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; q = np.concatenate([np.stack([A, B, C], 2).reshape(-1, 3, 3), np.stack([A, C, E], 2).reshape(-1, 3, 3)]); T.append(q if s > 0 else q[:, ::-1])
    T = np.concatenate(T); uv = T[:, :, :2] / 300; c, b = np.radians(rx), np.radians(ry); T = T @ np.array([[1, 0, 0], [0, np.cos(c), -np.sin(c)], [0, np.sin(c), np.cos(c)]]).T; T = T @ np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]).T + [x, y, z]
    if m == 'int_vzor': D.UVO.append((m, T, uv))
    else: D.add(m, T)
def zaves(x0, x1, z, y0, y1, hl=46, sir=95, m='int_zaves'):
    """rovně visící závěs s hustými záhyby"""
    n = max(2, int((x1 - x0) / sir * 1.6)); s = np.linspace(0, 1, n * 8 + 1); f = s * n * 2 * np.pi; P = np.array([[[x0 + (x1 - x0) * t + 9 * np.sin(2 * g), y, z + hl * k * np.sin(g) * (1 + .12 * np.sin(t * 23))] for t, g in zip(s, f)] for y, k in ((y1, .72), (y1 - 260, .92), ((y0 + y1) / 2, 1.), (y0, 1.04))]); plocha(m, P)
def zaves_svazany(x0, c, z, y0, y1, m='int_zaves'):
    """neprůsvitný závěs od kraje okna x0 ke středu c, v dolní třetině stažený šňůrou se střapcem k boku a pod ní volně rozevřený"""
    S = 1 if c > x0 else -1; W = abs(c - x0); yt = y0 + .36 * (y1 - y0); G = 104.; n = 9; s = np.linspace(0, 1, n * 10 + 1); R = []
    for t in np.r_[np.linspace(1, 0, 23), -np.linspace(.03, 1, 14)]:
        if t >= 0: w = G + (W - G) * np.sin(np.pi / 2 * t) ** .8; y = yt + (y1 - yt) * t - 90 * np.sin(np.pi * t) ** 1.2 * (1 - t) * s ** 1.5; h = 21 + 15 * (1 - t) ** 2
        else: w = G + 128 * np.sin(np.pi / 2 * -t) ** .75; y = yt + (yt - y0) * t + 0 * s; h = 36 - 6 * np.sin(np.pi / 2 * -t)
        R.append(np.stack([x0 + S * (w * s + 3 * np.sin(4 * np.pi * n * s)), y, z + h * np.sin(2 * np.pi * n * s + .5 * np.sin(5 * s)) * (1 + .15 * np.sin(23 * s))], 1))
    plocha(m, np.array(R)); xs = x0 + S * (G / 2 + 2)
    K = [[xs + 62 * np.cos(a), yt + 10 * np.cos(a) * -S, z + 47 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 25)]
    for d in (-7, 7):
        for p, q in zip(K[:-1], K[1:]): D.tyc('int_mosaz', [p[0], p[1] + d, p[2]], [q[0], q[1] + d, q[2]], 7.5, 7)
    xt = x0 + S * (G - 18); D.tyc('int_mosaz', [xt, yt, z + 42], [xt, yt - 70, z + 46], 4, 6); D.soust('int_mosaz', xt, z + 46, [(0, -250), (23, -248), (17, -130), (12, -112), (17, -102), (17, -86), (9, -74), (0, -68)], 14, yt)
# ---------------------------------------------------------------- stěny a nábytek
def lista(osa, w, sm, a, b, prof, m):
    """profil [(výška nad stěnou, posun napříč)] natažený mezi body a, b (podél, y); napříč je kolmo k tahu v ploše stěny"""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); q = lambda p, h: [w + sm * h, p[1], p[0]] if osa == 0 else [p[0], p[1], w + sm * h]; P = np.array([[q(e + n * o, h) for h, o in prof] for e in (a, b)]); plocha(m, P)
RAM = [(0, -15), (9, -13), (14, -6), (10, 0), (12, 6), (5, 14), (0, 15)]
def panel(osa, w, sm, u0, u1, y0, y1, m): [lista(osa, w, sm, a, b, RAM, m) for a, b in (((u0 - 15, y0), (u1 + 15, y0)), ((u0 - 15, y1), (u1 + 15, y1)), ((u0, y0 - 15), (u0, y1 + 15)), ((u1, y0 - 15), (u1, y1 + 15)))]
def rimsa(osa, w, sm, u0, u1, y, m, h=62): k = h / 62; lista(osa, w, sm, (u0, y), (u1, y), [(0, -31 * k), (10, -29 * k), (12, -16 * k), (24, -8 * k), (26, 12 * k), (14, 18 * k), (16, 27 * k), (0, 31 * k)], m)
def lampa(x, z, y, v=1.):
    """stolní lampa: mosazná noha a kopule"""
    D.soust('int_mosaz', x, z, [(0, 0), (72 * v, 0), (72 * v, 10), (60 * v, 16), (9, 20), (8, 270 * v), (0, 270 * v)], 28, y); a = np.linspace(0, np.pi / 2, 9); D.soust('int_mosaz', x, z, [(125 * v * np.cos(t), 235 * v + 118 * v * np.sin(t)) for t in a] + [(7, 368 * v), (0, 369 * v)], 32, y); D.soust('int_mosaz', x, z, [(122 * v * np.cos(t), 235 * v + 114 * v * np.sin(t)) for t in a], 32, y); D.soust('int_svetlo', x, z, [(0, 238 * v), (28, 250 * v), (30, 272 * v), (0, 300 * v)], 14, y)
def fado(x, y, z):
    """stolní lampa IKEA FADO: opálová skleněná koule na bílé patce, průměr 25 a výška 24 cm (#340)"""
    import lampy; w = np.linspace(-1.06, np.pi / 2, 20); D.soust('int_bila', x, z, [(0, 0), (58, 0), (62, 3), (62, 14), (0, 14)], 32, y); D.soust('int_svetlo', x, z, [(max(.01, 125 * np.cos(t)), 115 + 125 * np.sin(t)) for t in w], 40, y); D.tyc('int_bila', [x + 40, y + 5, z + 40], [x + 70, y + 4, z + 125], 3, 8)
    lampy.zapis('stolni', [x, y + 160, z], 470, R=125); lampy.pocitej('stolni')
def psaci(i, *a, **k):
    """křeslo u stolu jako samostatný díl bz{i}: po sednutí se odsune a zůstane odsunuté (#411)"""
    n = {q: len(v) for q, v in D.OUT.items()}; kreslo(*a, **k)
    for q in list(D.OUT):
        if '~' not in q and len(D.OUT[q]) > n.get(q, 0): L = D.OUT[q]; D.OUT.setdefault(f'bz{i}~{q}', []).extend(L[n.get(q, 0):]); del L[n.get(q, 0):]
def kreslo(x, z, st, y, m='int_textil_k', kov='int_mosaz', opery=False):
    """otočné čalouněné křeslo; st = natočení, při 0 kouká k +z"""
    with Otocene(x, z, st):
        D.polstar(m, x, y + 440, z, 500, 105, 490, e=.42); a = np.linspace(-1.25, 1.25, 15); L = []
        for h, q, t in ((395, .93, 26), (470, 1., 30), (600, 1.03, 30), (720, 1.02, 27), (800, .95, 20), (815, .90, 6)):    # opěradlo objímá sedák, po stranách je nižší
            s = np.clip(1.25 - np.abs(a), 0, 1) ** .55; hh = 395 + (h - 395) * (.34 + .66 * s) if not opery else h; w = 1 if not opery else .62
            c = lambda rr: np.stack([x + rr * q * 262 * np.sin(a * w), np.broadcast_to(y + hh, a.shape), z - rr * q * 262 * np.cos(a * w) * (1 if not opery else .92) + (0 if not opery else 10)], 1); L.append((c(1 + t / 262), c(1 - t / 262)))
        A, B = np.array([p[0] for p in L]), np.array([p[1] for p in L]); plocha(m, A); plocha(m, B); plocha(m, np.array([A[-1], B[-1]])); plocha(m, np.array([A[0], B[0]])); [plocha(m, np.stack([A[:, i], B[:, i]], 1)) for i in (0, -1)]
        if opery:
            for e in (-1, 1): p = lambda dx, dy, dz: np.array([x + e * dx, y + dy, z + dz]); D.box('int_kuze_h', *sorted((x + e * 262, x + e * 300)), y + 640, y + 664, z - 170, z + 170); D.tyc(kov, p(281, 400, 120), p(281, 640, 120), 11, 10); D.tyc(kov, p(281, 400, 120), p(200, 400, 110), 11, 10); D.tyc(kov, p(281, 640, -165), p(225, 640, -205), 11, 10)
        D.tyc(kov, [x, y + 95, z], [x, y + 390, z], 21, 16); D.tyc(kov, [x, y + 384, z], [x, y + 392, z], 95, 20)
        for i in range(5): b = i * 2 * np.pi / 5 + .3; e = np.array([np.sin(b), 0, np.cos(b)]); c = np.array([x, y, z]); D.tyc(kov, c + [0, 112, 0] + e * 18, c + [0, 72, 0] + e * 285, 13, 8); s = np.array([e[2], 0, -e[0]]); D.tyc('int_cerna', c + [0, 28, 0] + e * 282 - s * 16, c + [0, 28, 0] + e * 282 + s * 16, 28, 14)
def kos(x, z, y, a, b, h, m='int_kos'): hrana(m, x - a / 2, x + a / 2, y, y + h, z - b / 2, z + b / 2, 5); D.box('int_kniha4', x - a / 2 + 14, x + a / 2 - 14, y + h - 1, y + h + 1.5, z - b / 2 + 14, z + b / 2 - 14)
def ramecek(x, z, y, s, v, st, i, kov='int_drevo'):
    """fotografie v rámečku opřená na polici; st = natočení, při 0 kouká k -x"""
    with Otocene(x, z, st): D.ram(0, x, z, y + v / 2 + 2, s, v, -1, kov, i, .16)
def knihy2(x0, x1, z0, z1, y, h, cel=-1, hustota=.5, co=(), barvy=(0, 0, 4, 4, 0, 3, 0, 2, 4)):
    """obsah police: skupiny knih, mezi nimi vázy, mísy a rámečky podle seznamu co; cel = strana, kam police kouká"""
    n = len(co); s = (z1 - z0) / max(1, n); c = (x0 + x1) / 2
    for i, q in enumerate(co):
        a, b = z0 + i * s + 12, z0 + (i + 1) * s - 12; m = (a + b) / 2
        if q == 'k':
            u = a
            while u < b - 18:
                t = R.uniform(16, 38); v = min(h - 45, R.uniform(180, 262)); g = R.uniform(135, 190)
                if u + t > b: break
                k = 'int_kniha%d' % barvy[R.integers(0, len(barvy))]; X = (x0 + 22, x0 + 22 + g) if cel < 0 else (x1 - 22 - g, x1 - 22); D.box(k, *X, y, y + v, u, u + t - 1.5)
                if v > 200: e = X[0] - .6 if cel < 0 else X[1] + .6; D.box('int_mosaz' if R.random() < .3 else 'int_papir', e - .4, e + .4, y + v * .72, y + v * .76, u + 3, u + t - 4.5)
                u += t
        elif q == 'l': yy = stoh(c, m, y, 3, 170, min(225, s - 30), 0); miska('int_keramika_p', c, m, yy, 48, 40)
        elif q == 'v': D.soust('int_keramika_p', c, m, [(0, 0), (34, 0), (66, 62), (60, 112), (20, 148), (22, 182), (27, 190), (17, 190)], 22, y)
        elif q == 'c': D.soust('int_keramika_c', c, m, [(0, 0), (40, 0), (72, 48), (64, 92), (22, 118), (25, 142), (17, 142)], 22, y)
        elif q == 'd': D.soust('int_keramika_p', c, m, [(0, 0), (44, 0), (52, 14), (52, 66), (40, 78), (12, 84), (12, 118), (18, 126), (9, 126)], 22, y)
        elif q == 'm': miska('int_keramika_c', c, m, y, 62, 58)
        elif q == 'r': ramecek(c - 20 * cel * -1, m, y, min(190, s - 24), min(240, h - 40), 0 if cel < 0 else 180, int(R.integers(0, 12)))
        elif q == 'o': kos(c, m, y, min(240, x1 - x0 - 50), min(230, s - 24), min(150, h - 60))
        elif q == 'b': bylinka(c, m, y, 48, 78, 105)
        elif q == 'p': previslost(c, m, y, (cel, 0), 7, 520, 'int_keramika_c', 58, 88, (x1 - x0) / 2)
        elif q == 'k0': koule('int_keramika_c', c, y + 46, m, 46)
# ---------------------------------------------------------------- místnosti
def obyvak():
    S = D.CASTI_['Rohova']; prehoz('int_prehoz_o', S, 5075, 5520, 3090, 4330, N3 + 40, 2)
    for px, pz, m, r in ((5720, 3480, 'int_oliva_h', 10), (6140, 3480, 'int_textil_s', -8), (6950, 3480, 'int_oliva', 9), (7330, 3510, 'int_textil_s', -14)):
        h = D.nahore(S, px, pz + 260) or N3 + 430; polstar2(m, px, h + 215, pz + 55, 460, 460, 170, r, -16)
    # jídelní stůl (prostírání dělá jidelna.py)
    y = N3 + 770; svicka(7450, 1460, y, 36, 78); valec('int_keramika_c', 7460, y, 1580, 30, 58, 18)
    # ostrůvek
    y = top(4450, 2100, N3 + 1000); D.soust('int_stul_m', 4640, 2140, [(0, 0), (58, 0), (105, 22), (152, 66), (145, 68), (98, 30), (0, 14)], 30, y)
    for i in range(9): a = i * 2.4; r = 0 if i == 0 else 52 + 22 * (i % 2); px, pz = 4640 + r * np.cos(a), 2140 + r * np.sin(a); q = y + (52 if i else 84); koule('int_hruska', px, q, pz, 31, 1, .96, 1); D.soust('int_hruska', px, pz, [(24, 0), (15, 26), (9, 38), (0, 41)], 10, q + 14); D.tyc('int_kura', [px, q + 52, pz], [px + 5, q + 70, pz + 3], 1.6, 4)
    for i, (px, pz) in enumerate(((4300, 420), (4370, 360))): D.soust('int_sklo_o' if i else 'int_keramika_p', px, pz, [(0, 0), (29, 0), (29, 118), (12, 150), (10, 196), (14, 200), (0, 200)], 18, y); valec('int_mosaz', px, y + 200, pz, 6, 26, 10)
    # otevřené police na konci ostrůvku
    P = sorted({round(top(4450, 2370, q, 8640) / 6) * 6 for q in (8900, 9130, 9300, 9440)}); print('police ostrůvku', P)
    for y, co in zip(P, ('miska', 'knihy', 'kvet')):
        if co == 'miska': D.soust('int_stul_m', 4400, 2380, [(0, 0), (52, 0), (100, 40), (118, 78), (111, 78), (90, 40), (0, 12)], 28, y); bylinka(4600, 2370, y, 26, 46, 40, 'int_keramika_p', 8)
        elif co == 'knihy': stoh(4390, 2375, y, 3, 230, 160, 6, (0, 4, 0)); D.soust('int_sklo_h', 4620, 2370, [(0, 0), (26, 0), (26, 58), (12, 68), (12, 76), (0, 76)], 14, y); [D.tyc('int_kura', [4620, y + 60, 2370], [4620 + 24 * np.cos(i * 1.7), y + 150, 2370 + 24 * np.sin(i * 1.7)], 1.3, 4) for i in range(5)]
        else: bylinka(4420, 2372, y, 62, 88, 95, 'int_keramika_p', 30); koule('int_keramika_c', 4610, y + 26, 2370, 26, 1.2, 1, 1)
    # kuchyňská linka: prkénka opřená o obklad, bylinky, košík, váza u okna
    y = top(2560, 1700, 9700); q = 2329.
    for i, (zz, s, v) in enumerate(((1900, 210, 330), (1760, 160, 270))):
        k = len(D.OUT['int_dub_m']); D.box('int_dub_m' if i else 'int_stul_m', q + 26 * i, q + 26 * i + 18, y, y + v, zz - s / 2, zz + s / 2)
    bylinka(2420, 1365, y, 46, 80, 110); bylinka(2480, 480, y, 46, 80, 110); kos(2430, 210, y, 150, 190, 130); D.soust('int_keramika_p', 2780, 480, [(0, 0), (34, 0), (38, 60), (30, 74), (0, 74)], 18, y)
    # skříňka pod televizí
    y = top(7650, 6100, 9400); fado(7650, y, 6100); y = top(5200, 6050, 9400); ys = stoh(5330, 6040, y, 2, 260, 190, -6, (0, 4)); svicka(5270, 6060, ys, 40, 92); D.soust('int_sklo_t2', 5080, 6060, [(0, 0), (62, 0), (68, 20), (68, 150), (34, 205), (30, 262), (36, 268), (28, 262), (30, 205), (62, 150), (62, 24), (0, 10)], 26, y); vetve(5080, 6060, y + 230, 380, 8); y = top(7400, 6040, 9400); stoh(7385, 6040, y, 2, 235, 175, 4, (4, 0))
def vetve(x, z, y, v, n):
    L = []
    for _ in range(n):
        a = R.random() * 6.28; s = R.uniform(.12, .6); u = np.array([np.cos(a) * s, 1, np.sin(a) * s]); u /= np.linalg.norm(u); p0 = np.array([x, y, z], float); d = v * R.uniform(.6, 1.1); D.tyc('int_kura', p0 - u * 60, p0 + u * d, 2, 4)
        for i in range(12): q = R.normal(size=3); q[1] = abs(q[1]) * .6; q -= u * (q @ u) * .5; list_(L, p0 + u * d * (.15 + .85 * i / 11), q, u, R.uniform(40, 62), R.uniform(8, 11))
    D.add('int_zelen', L)
def wc():
    """WC ve 3. NP: nika nad záchodem, umyvadlo, štětka, ručník"""
    y = top(300, 5495, 9900, 9560); previslost(330, 5190, y, (1, 0), 6, 330, 'int_keramika_p', 55, 82, 60); svicka(330, 5430, y, 40, 78, 'int_sklo_h'); miska('int_keramika_p', 330, 5560, y, 48, 34); rucniky('int_vafle', 300, 5745, y, 150, 190, 2)
    valec('int_med', 480, N3 + 1, 5160, 45, 250, 22); D.tyc('int_med', [480, N3 + 250, 5160], [480, N3 + 420, 5160], 7, 10); valec('int_med', 480, N3 + 251, 5160, 47, 12, 22)
    y = top(1620, 5120, 9700); tacek('int_travertin_m', 1590, 5105, y, 105, 100, 14); davkovac(1570, 5110, y + 6, 110, .8); D.soust('int_keramika_p', 1625, 5095, [(0, 0), (20, 0), (30, 30), (14, 58), (17, 68), (11, 68)], 16, y + 6); kytice(1625, 5095, y + 4, 70, 5, 130, 'int_stonek', True, 6)
    zupan(1800, 9560, 5048, 2, 1, 'int_vafle', 520, 200)
def licni(z, y, osa, a, b, sm):
    """líc svislé plochy kolmé na osu x v bodě (y, z) mezi a a b, na kterou se dívá místnost"""
    T = VSE_[0]; n = D.nor(T); k = (np.abs(n[:, 0]) > .9) & (T[:, :, 0].min(1) > a) & (T[:, :, 0].max(1) < b) & (T[:, :, 1].min(1) <= y) & (T[:, :, 1].max(1) >= y) & (T[:, :, 2].min(1) <= z) & (T[:, :, 2].max(1) >= z); x = T[k][:, :, 0].mean(1)
    if not len(x): raise ValueError(f'žádná svislá plocha v y {y}, z {z}')
    return float(x.max() if sm > 0 else x.min())
def hrana_x(m, x0, x1, y0, y1, z0, z1): D.box(m, x0, x1, y0, y1, z0, z1)
VSE_ = [None]
def koupelna():
    """zelená koupelna ve 3. NP"""
    y = top(2050, 7560, 9700); tacek('int_dub_m', 2030, 8020, y, 150, 210); houba(2030, 7965, y + 7); svicka(2030, 8070, y + 6, 32, 66); davkovac(2070, 7380, y, 180); davkovac(2070, 7465, y, 180, .82)
    y = top(1300, 9640, 9500); svicka(1500, 9690, y, 36, 74); svicka(1590, 9670, y, 30, 58, 'int_sklo_h'); rucniky('int_vafle', 850, 9700, y, 260, 150, 2, 4); miska('int_travertin_m', 700, 9700, y, 50, 36)
    D.soust('int_travertin_m', 330, 8590, [(0, 0), (132, 0), (138, 6), (138, 28), (92, 36), (82, 60), (82, 380), (94, 402), (138, 410), (138, 436), (132, 442), (0, 442)], 32, N3 + 2); D.soust('int_keramika_c', 300, 8560, [(0, 0), (34, 0), (56, 52), (48, 92), (18, 120), (20, 150), (13, 150)], 20, N3 + 444); vetve(300, 8560, N3 + 590, 260, 6); svicka(385, 8650, N3 + 444, 30, 60)
    zupan(2166, 10330, 7090, 0, -1, 'int_vafle', 900, 300)
def koupelna4():
    """krémová koupelna ve 4. NP"""
    import skrinky; f = skrinky.LIC; y = top(f - 90, 1250, 12800, 12405); previslost(f - 95, 1090, y, (1, 0), 6, 260, 'int_keramika_p', 50, 76, 80); svicka(f - 90, 1270, y, 36, 70); rucniky('int_vafle', f - 105, 1430, y, 150, 170, 2)
    y = top(2475, 2080, 12600); davkovac(2472, 2080, y, 0)
    y = top(4290, 1500, 12600, 11600); tacek('int_dub_m', 4290, 1150, y, 230, 260); svicka(4260, 1100, y + 6, 38, 80); miska('int_keramika_p', 4310, 1210, y + 6, 56, 38); D.vaza(4330, y, 1480, 190, 72, 360, 9); rucniky('int_vafle', 4290, 1850, y, 250, 330, 3); kos(4290, 2130, y, 250, 170, 130)
    D.box('int_koberec', 3230, 3830, N4 + 1, N4 + 15, 1300, 2200); zupan(4516, 13350, 2850, 0, -1, 'int_vafle', 850, 280)
def pokoj():
    """dětský pokoj"""
    m = 'int_stena_k'; z = 9749.; yd, yr, yh = N4 + 120, N4 + 900, 13620.
    for a, b in ((5140, 5900), (7010, 8975), (9070, 9660)): panel(0, 166, 1, a, b, yr + 110, yh, m)
    for a, b in ((5140, 5900), (9070, 9660)): panel(0, 166, 1, a, b, yd, yr - 90, m)
    rimsa(0, 166, 1, 5045, 9749, yr, m); rimsa(2, 5045, 1, 166, 2166, yr, m); [panel(2, 5045, 1, a, b, yr + 110, yh, m) for a, b in ((270, 1110), (1210, 2060))]; [panel(2, 5045, 1, a, b, yd, yr - 90, m) for a, b in ((270, 1110), (1210, 2060))]
    [panel(2, z, -1, a, b, yd, 11810, m) for a, b in ((960, 2020), (2120, 3200))]
    for a, c in ((516, 1172), (1814, 1158)): zaves_svazany(a, c, -14, 10428, 12392)      # závěsy v nice okna na schodišti, svázané do stran (#389)
    D.tyc('int_mosaz', [510, 12400, -14], [1820, 12400, -14], 9, 12); [D.tyc('int_mosaz', [x_, 12400, -14], [x_ + s_ * 14, 12400, -14], 15, 14) for x_, s_ in ((512, -1), (1818, 1))]
    zaves(560, 930, z - 95, N4 + 12, 13780); zaves(3190, 3585, z - 95, N4 + 12, 13780); D.tyc('int_mosaz', [520, 13800, z - 95], [3586, 13800, z - 95], 11, 12)
    D.ram(2, 5045, 690, 13060, 380, 500, 1, 'int_drevo', 8); D.ram(2, 5045, 1635, 13060, 380, 500, 1, 'int_drevo', 9)
    # vestavba se zásuvkami a otevřenými policemi
    x0, x1, z0, z1, k = 166., 540., 5990., 6930., 'int_kasmir'; y1 = N4 + 2180; D.box(k, x0, x1 - 20, N4 + 60, N4 + 820, z0, z1); D.box(k, x0, x1 - 45, N4, N4 + 60, z0 + 10, z1 - 10); hrana(k, x0, x1 + 12, N4 + 820, N4 + 846, z0 - 8, z1 + 8, 6)
    for i in range(3):
        for j in range(2): a, b = z0 + 6 + j * (z1 - z0 - 6) / 2, z0 + (j + 1) * (z1 - z0) / 2 - 3; c, d = N4 + 66 + i * 251, N4 + 312 + i * 251; D.box(k, x1 - 20, x1, c, d, a, b); panel(0, x1, 1, a + 45, b - 45, c + 45, d - 45, k); q = (a + b) / 2; D.tyc('int_mosaz', [x1, (c + d) / 2, q], [x1 + 14, (c + d) / 2, q], 5, 10); koule('int_mosaz', x1 + 22, (c + d) / 2, q, 14)
    Y = [N4 + 846, N4 + 1230, N4 + 1590, N4 + 1920]; g = (z0 + z1) / 2
    D.box(k, x0, x0 + 14, Y[0], y1, z0, z1); [D.box(k, x0, x1 - 60, Y[0], y1, a, a + 22) for a in (z0, g - 11, z1 - 22)]; [D.box(k, x0, x1 - 60, y - 22, y, z0, z1) for y in Y[1:] + [y1]]; rimsa(0, x1 - 60, 1, z0 - 14, z1 + 14, y1 + 22, k, 80); D.box(k, x0, x1 - 60, y1, y1 + 60, z0, z1)
    for y, h, L in zip(Y, (360, 338, 308, 238), ((('k', 'r'), ('k', 'v')), (('o', 'o'), ('p', 'k')), (('l', 'k'), ('k', 'd')), (('k0', 'k'), ('o', 'm')))): [knihy2(x0 + 14, x1 - 60, a, b, y, h, 1, co=c) for (a, b), c in zip(((z0 + 22, g - 11), (g + 11, z1 - 22)), L)]
    zajic(400, 6700, N4 + 846, 90, .72)
    # noční stolek
    y = N4 + 500; hrana('int_dub_m', 186, 590, y - 26, y, 9020, 9420, 5); D.box('int_dub_m', 196, 575, N4 + 130, y - 26, 9030, 9410); D.box('int_dub_m', 575, 583, N4 + 300, y - 32, 9040, 9400); D.box('int_dub_m', 575, 583, N4 + 138, N4 + 294, 9040, 9400); [koule('int_mosaz', 592, h, 9220, 11) for h in (N4 + 218, N4 + 384)]; [D.tyc('int_dub_m', [a, N4, b], [a, N4 + 132, b], 15, 10) for a in (220, 545) for b in (9050, 9390)]
    lampa(330, 9290, y, .9); stoh(470, 9130, y, 2, 170, 130, 20, (4, 0)); bylinka(300, 9090, y, 34, 56, 70, 'int_keramika_p', 14)
    # postel: peřina, polštáře, přehoz, hračky
    M = perina(D.CASTI_['MALM1'], 840, 2330, 6985, 9000, N4 + 330); prehoz('int_prehoz_r', M, 1560, 2240, 6940, 9050, N4 + 60, 2); yb = top(700, 7990, N4 + 900)
    polstar2('int_vzor', 400, yb + 200, 7520, 640, 420, 190, 78, -14); polstar2('int_vzor', 400, yb + 200, 8450, 640, 420, 190, 82, -14); polstar2('int_textil_s', 560, yb + 190, 7620, 420, 420, 150, 74, -22); polstar2('int_ruzova', 580, yb + 200, 8330, 430, 430, 160, 86, -22); dyne(640, 7990, yb, 'int_prehoz_t', 150); zajic(700, 8010 - 270, yb + 2, 80, 1.45); medved(1010, 5700, N4 + 11, 200, 1.05)
    # stůl
    y = top(700, 5400, N4 + 900); lampa(430, 5260, y); kytice(1700, 5250, y, 190, 56, 330); valec('int_keramika_p', 640, y, 5230, 36, 95, 18)
    for i in range(6): a = i * 1.05; D.tyc(('int_hruska', 'int_ruzova', 'int_oliva', 'int_dub_m', 'int_mosaz', 'int_textil_n')[i], [640 + 9 * np.cos(a), y + 8, 5230 + 9 * np.sin(a)], [640 + 26 * np.cos(a), y + 168, 5230 + 26 * np.sin(a)], 3.6, 6)
    with Otocene(1080, 5560, 8): kniha('int_kniha4', 1080 - 150, 1080 + 150, 5560 - 110, 5560 + 110, y, 14); D.box('int_papir', 938, 1222, y + 14, y + 15.5, 5458, 5662); D.tyc('int_dub_m', [1150, y + 20, 5520], [1230, y + 20, 5640], 3.5, 6)
    yy = stoh(1390, 5240, y, 3, 220, 160, 4, (0, 2, 4)); ptacek(1390, 5240, yy, 200)
    D.UVO.append(('int_koberec_p', *obdelnik(720, 3200, N4 + 13, 5960, 6880))); hrana('int_textil_s', 720, 3200, N4 + 1, N4 + 12.4, 5960, 6880, 4)
    psaci(5, 1020, 5990, 152, N4 + 14)
def obdelnik(x0, x1, y, z0, z1): q = np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], float); T = q[[[0, 2, 1], [0, 3, 2]]]; return T, T[:, :, [0, 2]] / 1000
def zajic(x, z, y, st, v=1.):
    with Otocene(x, z, st):
        m = 'int_plys'; koule(m, x, y + 78 * v, z, 78 * v, 1, 1.05, .9); koule(m, x, y + 190 * v, z + 8 * v, 54 * v, 1, .95, .95)
        for e in (-1, 1): D.polstar(m, x + e * 24 * v, y + 285 * v, z - 4 * v, 34 * v, 140 * v, 18 * v, e * 8, -8, .9); koule(m, x + e * 52 * v, y + 24 * v, z + 62 * v, 27 * v, .9, .8, 1.5); koule(m, x + e * 72 * v, y + 100 * v, z + 24 * v, 20 * v, .9, 2.1, .9); koule('int_cerna', x + e * 22 * v, y + 200 * v, z + 55 * v, 5 * v, d=1)
        koule('int_ruzova', x, y + 183 * v, z + 60 * v, 6 * v, d=1)
def medved(x, z, y, st, v=1.):
    with Otocene(x, z, st):
        m = 'int_plys_h'; koule(m, x, y + 100 * v, z, 98 * v, 1, 1.05, .85); koule(m, x, y + 238 * v, z + 6 * v, 72 * v, 1.05, .95, .95); koule('int_plys', x, y + 222 * v, z + 66 * v, 26 * v, 1.1, .85, .8); koule('int_cerna', x, y + 232 * v, z + 87 * v, 8 * v, d=1)
        for e in (-1, 1): koule(m, x + e * 56 * v, y + 296 * v, z, 25 * v, 1, 1, .6); koule(m, x + e * 66 * v, y + 34 * v, z + 92 * v, 36 * v, .95, .95, 1.7); koule(m, x + e * 100 * v, y + 135 * v, z + 30 * v, 28 * v, .9, 2., .9); koule('int_cerna', x + e * 26 * v, y + 254 * v, z + 68 * v, 6.5 * v, d=1)
def dyne(x, z, y, m, r):
    a = np.linspace(0, 2 * np.pi, 49); L = [(.05, .02), (.55, -.02), (.92, .22), (1., .5), (.86, .82), (.45, 1.), (.08, .86)]; w = 1 - .16 * np.abs(np.cos(a * 4)) ** 8; P = np.array([[[x + r * p * (1 - (1 - w[i]) * p) * np.cos(a[i]), y + r * 1.1 * h, z + r * p * (1 - (1 - w[i]) * p) * np.sin(a[i])] for i in range(49)] for p, h in L]); plocha(m, P); koule(m, x, y + r * .98, z, 14)
def pokoj2():
    """druhý pokoj v podkroví: stejný ráz, přehoz olivový"""
    m = 'int_stena_k'; yd, yr, yh, z = N4 + 120, N4 + 900, 13620., 9749.
    for a, b in ((5780, 6830), (6945, 8900), (9000, 9660)): panel(0, 8327, -1, a, b, yr + 110, yh, m)
    for a, b in ((5780, 6830), (9000, 9660)): panel(0, 8327, -1, a, b, yd, yr - 90, m)
    [panel(2, 4842, 1, a, b, yr + 110, yh, m) or panel(2, 4842, 1, a, b, yd, yr - 90, m) for a, b in ((5990, 7060), (7160, 8230))]; rimsa(2, 4842, 1, 5875, 8327, yr, m); panel(2, 4842, 1, 5010, 5840, 13580, 13770, m)      # stěna s dveřmi (#362)
    rimsa(0, 8327, -1, 4860, 9749, yr, m); [panel(2, z, -1, a, b, yd, 11810, m) for a, b in ((5290, 6350), (6450, 7530))]; zaves(4910, 5262, z - 95, N4 + 12, 13780); zaves(7560, 7960, z - 95, N4 + 12, 13780); D.tyc('int_mosaz', [4910, 13800, z - 95], [8000, 13800, z - 95], 11, 12)
    for u, i in ((7430, 10), (7920, 0), (8410, 11)): D.ram(0, 8327, u, 12950, 360, 480, -1, 'int_drevo', i)
    M = perina(D.CASTI_['MALM2'], 6165, 7660, 6915, 8930, N4 + 330); prehoz('int_prehoz_o', M, 6250, 6920, 6870, 8980, N4 + 60, 2); yb = top(7750, 7920, N4 + 900)
    for u, q in ((7450, 'int_textil_s'), (8380, 'int_textil_s')): polstar2(q, 8080, yb + 200, u, 640, 420, 190, -80, -14)
    polstar2('int_oliva_h', 7910, yb + 200, 7560, 430, 430, 160, -84, -22); polstar2('int_textil_k', 7910, yb + 190, 8280, 430, 430, 160, -78, -22); y = top(7300, 5200, N4 + 900); lampa(8080, 5080, y); D.vaza(6800, y, 5060, 180, 68, 300, 8); stoh(7850, 5120, y, 3, 220, 160, 5); psaci(6, 7450, 5790, 180, N4 + 2, 'int_textil_t')
def pracovna():
    m = 'int_stena_k'; yd, yr, yh = N4 + 120, N4 + 900, 13500.
    panel(0, 8327, -1, 1250, 2750, yr + 110, yh, m); panel(0, 8327, -1, 2870, 4420, yr + 110, yh, m); rimsa(0, 8327, -1, 1000, 4554, yr, m)
    # vestavěná knihovna nad pohovkou v barvě stěny
    x0, x1, z0, z1, k = 4680., 4925., 1180., 3060., 'int_kasmir'; Y = [12330, 12680, 13030, 13380]; g = 1690.; D.box(k, x0, x0 + 8, 12290, 13400, z0, z1); [D.box(k, x0, x1, 12290, 13400, a, a + 24) for a in (z0, g, z1 - 24)]; [D.box(k, x0, x1 - 4, y - 26, y, z0, z1) for y in Y]; D.box(k, x0, x1, 11400, 12304, z0, z1)
    for i, (y, L) in enumerate(zip(Y[:3], ((('k',), ('k', 'l', 'k')), (('k',), ('k', 'r', 'c')), (('d',), ('k', 'k0', 'p', 'k'))))): [knihy2(x0 + 8, x1, a, b, y, 320, 1, co=c, barvy=(0, 4, 3, 0, 2, 4, 0, 5)) for (a, b), c in zip(((z0 + 24, g), (g + 24, z1 - 24)), L)]; [D.box('int_svetlo', x0 + 12, x0 + 20, y + 312, y + 320, a, b) for a, b in ((z0 + 30, g - 6), (g + 30, z1 - 30))]
    # pohovka
    S = np.concatenate(D.OUT['int_textil_k'][:D.POHOVKA]); prehoz('int_prehoz_t', S, 5010, 5640, 2420, 2840, N4 + 30, 0, 14)
    for u, q, r in ((1420, 'int_textil_s', 82), (1800, 'int_oliva', 96), (2440, 'int_vzor', 84), (2740, 'int_textil_s', 100)): polstar2(q, 5330 + (45 if q in ('int_oliva', 'int_vzor') else 0), N4 + 690, u, 430, 430, 165, r, -16)
    x, z = 6200., 2050.; y = top(x + 200, z, N4 + 600); ys = stoh(x + 40, z + 165, y, 2, 250, 180, 15, (4, 0)); [D.soust('int_mosaz', a, b, [(0, 0), (22, 0), (36, 22), (34, 34), (31, 34), (30, 20), (0, 8)], 18, ys) for a, b in ((x + 85, z + 150), (x - 20, z + 190))]
    # stoly: kožená podložka, notebook, mramorová dóza, knihy, lampa, tužky, váza
    y = top(7850, 3700, N4 + 900); hrana('int_kuze_h', 7510, 7960, y, y + 4, 3330, 4090, 2); hrana('int_hlinik', 7570, 7800, y + 4, y + 13, 3545, 3875, 3); a = np.radians(108)
    P = np.array([[7800, y + 13, 3545], [7800, y + 13, 3875]]); e = np.array([-np.cos(a) * 225, np.sin(a) * 225, 0]); D.add('int_hlinik', [[P[0], P[1] + e, P[1]], [P[0], P[0] + e, P[1] + e]]); q = np.array([-2., .5, 0]); i = np.array([0, 0, 9.]); D.add('int_sklo_c', [[P[0] + q + i + e * .05, P[1] + q - i + e * .05, P[1] + q - i + e * .95], [P[0] + q + i + e * .05, P[1] + q - i + e * .95, P[0] + q + i + e * .95]]); D.box('int_cerna', 7690, 7780, y + 13, y + 13.8, 3570, 3850)
    D.soust('int_mramor', 7900, 3230, [(0, 0), (52, 0), (52, 30), (0, 30)], 30, y); D.soust('int_mosaz', 7900, 3230, [(0, 30), (53, 30), (53, 36), (0, 36)], 30, y); D.soust('int_mramor', 7900, 3230, [(0, 36), (52, 36), (52, 58), (46, 62), (0, 62)], 30, y); stoh(8100, 4260, y, 3, 220, 170, 3, (4, 0, 2))
    y = top(7850, 1900, N4 + 900); lampa(8080, 2480, y, 1.1); stoh(7900, 2200, y, 2, 270, 200, -8, (2, 5)); D.soust('int_mosaz', 7950, 2020, [(0, 0), (36, 0), (36, 100), (33, 100), (33, 6), (0, 6)], 22, y); [D.tyc(q, [7950 + 8 * np.cos(i * 1.3), y + 10, 2020 + 8 * np.sin(i * 1.3)], [7950 + 26 * np.cos(i * 1.3), y + 170, 2020 + 26 * np.sin(i * 1.3)], 3.4, 6) for i, q in enumerate(('int_dub_m', 'int_cerna', 'int_mosaz', 'int_kuze_h', 'int_dub_m'))]; D.vaza(8040, y, 1330, 280, 105, 480, 13)
    psaci(7, 7540, 3760, 90 + 7, N4 + 2, 'int_textil_t', opery=True); psaci(8, 7570, 1510, 90 + 13, N4 + 2, 'int_textil_t', opery=True)
def schody():
    """okno na schodišti: váza s větvičkami, knihy a hrnek"""
    y = top(700, -120, 10900, 10200); D.soust('int_keramika_p', 760, -120, [(0, 0), (52, 0), (84, 70), (88, 130), (56, 195), (38, 222), (46, 248), (34, 248), (28, 222)], 26, y); vetve(760, -120, y + 235, 430, 11); ys = stoh(1430, -120, y, 2, 220, 150, 6, (0, 4)); valec('int_keramika_c', 1450, ys, -115, 36, 74, 22, 40)
    for z0, z1, a, b in ((1250, 1730, 10100, 10870), (1820, 2300, 9770, 11200), (2390, 2870, 9430, 11540)): panel(0, 1221, 1, z0 + 300, z1 + 300, a - 380, b - 380, 'int_stena_s')      # stěna v chodbě 3. NP pod ramenem do 4. NP (#409)
def loznice():
    P = perina(D.CASTI_['Mija'], 4115, 5965, 7330, 8720, N3 + 330); prehoz('int_prehoz_o', P, 3960, 6130, 7850, 8560, N3 + 60, 0); yb = top(4600, 7300, N3 + 900)
    for u, q in ((4560, 'int_textil_s'), (5540, 'int_textil_s')): polstar2(q, u, yb + 185, 6930, 660, 430, 190, 0, -18)
    polstar2('int_oliva_h', 4840, yb + 185, 7080, 430, 430, 160, 6, -24); polstar2('int_textil_k', 5290, yb + 185, 7080, 430, 430, 160, -6, -24)
    for u, q in ((3790, 1), (6290, -1)): y = top(u, 6900, N3 + 800); stoh(u, 6900, y, 2, 170, 130, 8, (0, 4)); (svicka if q > 0 else lambda a, b, c: bylinka(a, b, c, 34, 56, 70, 'int_keramika_p', 14))(u + 110 * q, 6720, y)
def vse(B, UV):
    vrstvy(B, UV); VSE_[0] = np.concatenate([t for k, q in B.items() if not k.startswith('dup_') for t in q if len(t)] + [t for q in UV.values() for t, _ in q])
    for f in (obyvak, wc, koupelna, koupelna4, pokoj, pokoj2, pracovna, schody, loznice):
        try: f()
        except ValueError as e: print('DEKORACE', f.__name__, e)
