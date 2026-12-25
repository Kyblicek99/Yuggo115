"""Skoda Superb III facelift (2019+) liftback, Laurin & Klement, Mocca brown - implicit-surface model.
Local frame: x lateral (+x = car's left), y up (ground 0), z forward, rear axle z=0, front axle z=WB.
Body = smooth implicit solid (side/plan/section lines of the real car) -> marching cubes -> simplified,
material regions are cut exactly into the mesh (projected 2D outlines), grille/intake/lamps are recessed.
"""
import numpy as np, trimesh, shapely
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely.geometry import Polygon, LineString, Point
from skimage.measure import marching_cubes
import fast_simplification

WB, HT_F, HT_R = 2.841, 0.79, 0.775            # wheelbase, half tracks (centre of tyre)
R_T, R_RIM, W_T = 0.336, 0.2413, 0.235          # 235/40 R19
ZF, ZR = 3.755, -1.114                          # 4869 mm
R_ARCH = 0.388


def P(pts):
    a = np.array(pts, float); f = PchipInterpolator(a[:, 0], a[:, 1], extrapolate=True)
    return lambda z: f(np.clip(np.asarray(z, float), a[0, 0], a[-1, 0]))


# ---------------- lines plan (centre-line top / bottom, belt, shoulder crease, half widths) ----------------
yt = P([(-1.13, 0.93), (-1.11, 1.00), (-1.08, 1.035), (-1.02, 1.052), (-0.93, 1.058), (-0.86, 1.068), (-0.80, 1.085), (-0.62, 1.15), (-0.35, 1.245),
        (-0.05, 1.335), (0.25, 1.405), (0.55, 1.447), (0.85, 1.467), (1.15, 1.471), (1.42, 1.46), (1.62, 1.435), (1.75, 1.405), (1.95, 1.33),
        (2.15, 1.235), (2.33, 1.14), (2.48, 1.06), (2.57, 1.02), (2.70, 0.995), (3.00, 0.958), (3.30, 0.912), (3.45, 0.86), (3.60, 0.815), (3.70, 0.78), (3.78, 0.74)])
yb = P([(-1.13, 0.46), (-1.10, 0.36), (-1.04, 0.31), (-0.90, 0.27), (-0.60, 0.21), (-0.25, 0.175), (0.3, 0.155), (2.5, 0.155), (3.15, 0.18), (3.45, 0.21),
        (3.62, 0.24), (3.72, 0.27), (3.78, 0.32)])
ybelt = P([(-1.13, 0.99), (-0.95, 1.03), (-0.55, 1.035), (-0.20, 1.03), (0.40, 1.01), (1.30, 0.99), (2.00, 0.975), (2.40, 0.968), (2.55, 0.975),
           (2.75, 1.06), (3.20, 1.02), (3.78, 0.90)])
ysh = P([(-1.13, 0.895), (-0.95, 0.915), (-0.40, 0.925), (0.5, 0.922), (1.5, 0.912), (2.4, 0.90), (2.9, 0.885), (3.25, 0.86), (3.50, 0.825), (3.70, 0.785), (3.78, 0.77)])
W0 = P([(-1.13, 0.83), (-1.09, 0.875), (-1.0, 0.905), (-0.75, 0.922), (-0.35, 0.930), (2.9, 0.930), (3.35, 0.921), (3.6, 0.903), (3.78, 0.875)])
Wr = P([(-1.13, 0.50), (-0.85, 0.53), (-0.45, 0.585), (0.2, 0.625), (1.2, 0.635), (1.62, 0.625), (1.80, 0.65), (2.10, 0.72), (2.45, 0.80), (2.65, 0.84), (3.78, 0.84)])
crown = P([(-1.13, 0.02), (-0.90, 0.035), (-0.5, 0.055), (0.0, 0.065), (1.6, 0.065), (2.4, 0.05), (2.7, 0.04), (3.78, 0.03)])
dyt = PchipInterpolator(*np.array([(z, float(yt(z))) for z in np.linspace(-1.13, 3.78, 300)]).T).derivative()


def smax(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.maximum(a, b) + h * h * k * 0.25


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def half_width(z, y, ax):
    w0, b, sh, ybl, ytop, cr, wr = W0(z), yb(z), ysh(z), ybelt(z), yt(z), crown(z), Wr(z)
    A = [b, b + 0.07, np.full_like(z, 0.40), np.full_like(z, 0.60), sh - 0.06, sh, ybl, ybl + 0.016, np.maximum(ytop - cr, ybl + 0.03)]
    B = [w0 - 0.075, w0 - 0.038, w0 - 0.013, w0, w0 + 0.002, w0 - 0.022, w0 - 0.058, w0 - 0.082, wr]
    for i in range(1, len(A)): A[i] = np.maximum(A[i], A[i - 1] + 1e-4)
    W = np.where(y <= A[0], B[0], B[-1])
    for i in range(len(A) - 1):
        m = (y > A[i]) & (y <= A[i + 1]); t = (y - A[i]) / (A[i + 1] - A[i])
        W = np.where(m, B[i] + (B[i + 1] - B[i]) * t, W)
    # fender muscles around the wheels, lower door scallop
    for za in (0.0, WB):
        r = np.hypot(z - za, y - R_T)
        W = W + 0.011 * np.exp(-((r - 0.45) / 0.065) ** 2) * sstep(0.22, 0.32, y) * (y < sh - 0.02)
    W = W - 0.007 * np.exp(-((y - 0.43) / 0.045) ** 2) * sstep(0.45, 0.65, z) * (1 - sstep(2.2, 2.4, z))
    return W


def ytop_x(z, ax):
    t = yt(z) - crown(z) * (ax / np.maximum(Wr(z), 0.3)) ** 2
    # bonnet: raised centre panel with V creases converging into the grille
    xc = 0.40 - 0.13 * sstep(2.6, 3.75, z)
    t = t + 0.011 * (1 - sstep(xc - 0.035, xc + 0.01, ax)) * sstep(2.62, 2.78, z)
    return t


def body_field(x, y, z):
    ax = np.abs(x)
    s = ax - half_width(z, y, ax)
    t = (y - ytop_x(z, ax)) / np.sqrt(1 + dyt(np.clip(z, -1.13, 3.78)) ** 2)
    b = yb(z) - y
    zf = ZF - 0.20 * (ax / 0.93) ** 2.5 - 0.075 * np.clip((y - 0.47) / 0.33, 0, None) ** 2 - 0.05 * np.clip((y - 0.47) / 0.33, None, 0) ** 2
    zr = ZR + 0.15 * (ax / 0.93) ** 2.5 + 0.035 * ((y - 0.72) / 0.33) ** 2
    f = smax(s, t, 0.075)
    f = smax(f, b, 0.05)
    f = smax(f, z - zf, 0.10)
    f = smax(f, zr - z, 0.08)
    for za in (0.0, WB):
        r = np.hypot(z - za, y - R_T)
        cut = np.minimum(R_ARCH - r, ax - 0.60)
        f = smax(f, cut, 0.014)
    return f


# ---------------- implicit -> mesh helpers ----------------
class Vol:
    def __init__(self, fn, lo, hi, h, blur=1.0, chunk=24):
        self.lo, self.h = np.array(lo, float), h
        n = np.ceil((np.array(hi) - self.lo) / h).astype(int) + 1
        xs, ys, zs = [self.lo[i] + h * np.arange(n[i]) for i in range(3)]
        F = np.empty(n, np.float32)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        for k0 in range(0, n[2], chunk):
            zz = zs[k0:k0 + chunk]
            F[:, :, k0:k0 + chunk] = fn(X[..., None], Y[..., None], zz[None, None, :] + 0 * X[..., None])
        if blur: F = gaussian_filter(F, blur)
        self.F = F

    def __call__(self, P):
        idx = ((np.asarray(P) - self.lo) / self.h).T
        return map_coordinates(self.F, idx, order=1, mode="nearest")

    def normal(self, P, e=None):
        e = e or self.h * 0.7; P = np.asarray(P)
        g = np.stack([self(P + d) - self(P - d) for d in np.eye(3) * e], 1)
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12)

    def mesh(self, target=None):
        V, F, _, _ = marching_cubes(self.F, 0.0)
        V = V * self.h + self.lo
        m = trimesh.Trimesh(V, F, process=True)
        if m.volume < 0: m.invert()
        if target and len(m.faces) > target:
            V2, F2 = fast_simplification.simplify(m.vertices, m.faces, target_reduction=1 - target / len(m.faces))
            m = trimesh.Trimesh(V2, F2, process=True)
            if m.volume < 0: m.invert()
        return m

    def surf(self, p0, d, tmax=0.6, n=240):
        """first crossing f=0 travelling from p0 (outside) along d"""
        p0, d = np.asarray(p0, float), np.asarray(d, float) / np.linalg.norm(d)
        ts = np.linspace(0, tmax, n); v = self(p0 + ts[:, None] * d)
        i = np.argmax(v < 0)
        if v[i] >= 0: return None
        t = ts[i - 1] + (ts[i] - ts[i - 1]) * v[i - 1] / (v[i - 1] - v[i])
        return p0 + t * d


def split(V, F, s, fmask=None):
    """cut triangles along the zero set of the per-vertex scalar s"""
    pos = s >= 0
    sg = pos[F]; mixed = sg.any(1) & ~sg.all(1)
    if fmask is not None: mixed &= fmask
    if not mixed.any(): return V, F, s
    T = F[mixed]; sgT = sg[mixed]
    lone = np.where(sgT.sum(1) == 1, np.argmax(sgT, 1), np.argmin(sgT, 1))
    a = T[np.arange(len(T)), lone]; b = T[np.arange(len(T)), (lone + 1) % 3]; c = T[np.arange(len(T)), (lone + 2) % 3]
    E = np.vstack([np.stack([a, b], 1), np.stack([a, c], 1)]); Es = np.sort(E, 1)
    uE, inv = np.unique(Es, axis=0, return_inverse=True); inv = inv.ravel()
    sa, sb = s[uE[:, 0]], s[uE[:, 1]]; t = (sa / (sa - sb))[:, None]
    newV = V[uE[:, 0]] + (V[uE[:, 1]] - V[uE[:, 0]]) * t
    base = len(V); pab = base + inv[:len(T)]; pac = base + inv[len(T):]
    newF = np.vstack([np.stack([a, pab, pac], 1), np.stack([pab, b, c], 1), np.stack([pab, c, pac], 1)])
    V = np.vstack([V, newV]); s = np.concatenate([s, np.zeros(len(newV))])
    F = np.vstack([F[~mixed], newF])
    return V, F, s


def sdist(poly, u, v):
    """signed distance (negative inside) of points (u,v) to a shapely polygon"""
    pts = shapely.points(u, v)
    d = shapely.distance(poly.boundary, pts)
    inside = shapely.contains_xy(poly, u, v)
    return np.where(inside, -d, d)


# ---------------- 2D outlines (projections) ----------------
def L(pts, w):  # thin band along a polyline
    return LineString(pts).buffer(w, cap_style=2, join_style=2)


def side_dlo():
    zs = np.linspace(-0.08, 1.64, 60)
    top = [(z, float(yt(z) - crown(z)) - 0.036) for z in zs]
    poly = [(-0.30, float(ybelt(-0.30)) + 0.035)] + top[::1] + [(1.68, float(yt(1.68) - crown(1.68)) - 0.06), (2.30, float(ybelt(2.30)) + 0.03)]
    zb = np.linspace(2.30, -0.30, 30)
    poly += [(z, float(ybelt(z)) + 0.014) for z in zb]
    return Polygon(poly).buffer(0.02, join_style=1).buffer(-0.02, join_style=1)


DLO = side_dlo()
B_PIL = Polygon([(1.215, 0.9), (1.305, 0.9), (1.29, 1.6), (1.205, 1.6)])
Q_DIV = Polygon([(0.245, 0.9), (0.278, 0.9), (0.27, 1.6), (0.237, 1.6)])
REAR_DOOR_EDGE = [(0.32, 1.06)] + [(0.32, 0.674)] + [(float(np.sqrt(0.468 ** 2 - (y - R_T) ** 2)), y) for y in np.linspace(0.674, 0.30, 8)]
DOOR_LINES = [L([(2.372, 1.0), (2.372, 0.30)], 0.0022), L([(1.262, 1.0), (1.262, 0.30)], 0.0022), L(REAR_DOOR_EDGE, 0.0022),
              L([(0.468, 0.30), (2.372, 0.30)], 0.0022), L([(-1.2, 0.742), (-0.21, 0.742)], 0.0022)]
SILL_CHROME = L([(0.50, 0.335), (2.34, 0.335)], 0.006)
FUEL = Point(-0.42, 0.875).buffer(0.082)                                        # right rear (x<0 only)
LK_BADGE = Polygon([(2.47, 0.79), (2.60, 0.79), (2.60, 0.81), (2.47, 0.81)])
TAIL_SIDE = Polygon([(-1.2, 0.885), (-0.95, 0.895), (-0.80, 0.93), (-0.74, 0.965), (-0.86, 0.99), (-1.2, 0.995)])
HEAD_SIDE = Polygon([(3.40, 0.775), (3.50, 0.745), (3.66, 0.70), (3.9, 0.68), (3.9, 0.78), (3.60, 0.80)])

WSCREEN = Polygon([(-0.71, 2.505), (0.71, 2.505), (0.55, 1.72), (-0.55, 1.72)]).buffer(0.03, join_style=1).buffer(-0.03, join_style=1)
RGLASS = Polygon([(-0.47, 0.30), (0.47, 0.30), (0.53, -0.25), (0.49, -0.80), (-0.49, -0.80), (-0.53, -0.25)]).buffer(0.04, join_style=1).buffer(-0.04, join_style=1)
HOOD_TOP = [L([(0.79, 2.6), (0.775, 3.3), (0.745, 3.62)], 0.0022), L([(-0.79, 2.6), (-0.775, 3.3), (-0.745, 3.62)], 0.0022)]
GATE_TOP = [L([(-0.52, 0.335), (0.52, 0.335)], 0.0022)]

GRILLE = Polygon([(0, 0.752), (0.08, 0.733), (0.36, 0.732), (0.405, 0.71), (0.385, 0.60), (0.33, 0.522), (-0.33, 0.522), (-0.385, 0.60), (-0.405, 0.71), (-0.36, 0.732), (-0.08, 0.733)])
HL = Polygon([(0.405, 0.735), (0.60, 0.752), (0.78, 0.768), (0.875, 0.755), (0.915, 0.70), (0.80, 0.672), (0.64, 0.650), (0.43, 0.645)])
DRL = L([(0.44, 0.672), (0.63, 0.688), (0.80, 0.712), (0.88, 0.712)], 0.0055)
FOG = Polygon([(0.50, 0.40), (0.80, 0.425), (0.84, 0.465), (0.78, 0.462), (0.50, 0.435)])
LTRIM = L([(0.86, 0.69), (0.80, 0.52), (0.72, 0.445), (0.48, 0.432)], 0.005)
INTAKE = Polygon([(-0.66, 0.27), (0.66, 0.27), (0.70, 0.31), (0.83, 0.40), (0.80, 0.41), (0.48, 0.39), (0.34, 0.39), (-0.34, 0.39), (-0.48, 0.39), (-0.80, 0.41), (-0.83, 0.40), (-0.70, 0.31)])
FRONT_SHUT = [L([(-0.40, 0.768), (0.40, 0.768)], 0.0022)]
SENSORS = [Point(x, 0.47).buffer(0.011) for x in (-0.62, -0.47, 0.47, 0.62)]

TAIL = Polygon([(0.43, 0.885), (0.66, 0.89), (0.82, 0.90), (0.875, 0.93), (0.87, 0.995), (0.62, 0.99), (0.44, 0.965)])
TAIL_LED = L([(0.47, 0.935), (0.66, 0.945), (0.80, 0.955), (0.83, 0.94), (0.80, 0.925)], 0.0045)
GATE_SHUT = [L([(-0.43, 0.905), (-0.43, 0.67), (-0.30, 0.635), (0.30, 0.635), (0.43, 0.67), (0.43, 0.905)], 0.0022)]
PLATE_R = Polygon([(-0.30, 0.70), (0.30, 0.70), (0.30, 0.83), (-0.30, 0.83)])
DIFF = Polygon([(-0.66, 0.30), (0.66, 0.30), (0.72, 0.36), (0.62, 0.42), (-0.62, 0.42), (-0.72, 0.36)])
DIFF_CHROME = L([(-0.66, 0.425), (0.66, 0.425)], 0.006)
REFL = [Polygon([(s * 0.66, 0.47), (s * 0.84, 0.47), (s * 0.84, 0.49), (s * 0.66, 0.49)]) for s in (1, -1)]
LETTERS = [Polygon([(x - 0.022, 0.865), (x + 0.022, 0.865), (x + 0.022, 0.888), (x - 0.022, 0.888)]) for x in np.linspace(-0.2, 0.2, 5)]


def mirror_x(poly):
    return shapely.affinity.scale(poly, xfact=-1, origin=(0, 0))


def both(polys):
    out = []
    for p in polys: out += [p, mirror_x(p)]
    return shapely.unary_union(out)


# ---------------- car assembly ----------------
class Car:
    def __init__(self): self.parts = {}

    def add(self, name, V, F, N=None):
        self.parts.setdefault(name, []).append((np.asarray(V, float), np.asarray(F, int), None if N is None else np.asarray(N, float)))


def regions(V, F, vol):
    """cut all outlines into the body and assign a material per face"""
    def nrm(V, F):
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    proj = {"side": lambda P: (P[:, 2], P[:, 1]), "front": lambda P: (P[:, 0], P[:, 1]), "rear": lambda P: (P[:, 0], P[:, 1]), "top": lambda P: (P[:, 0], P[:, 2])}
    filt = {"side": lambda n, c: np.abs(n[:, 0]) > 0.35, "front": lambda n, c: (n[:, 2] > 0.30) & (c[:, 2] > 2.9), "rear": lambda n, c: (n[:, 2] < -0.30) & (c[:, 2] < 0.0),
            "top": lambda n, c: n[:, 1] > 0.30}
    spec = [  # (projection, polygon, material, extra test on centroid)
        ("side", B_PIL, "chrom_cerny", "dlo"), ("side", Q_DIV, "chrom_cerny", "dlo"),
        ("side", DLO, "sklo_auto", None), ("side", DLO.buffer(0.016).difference(DLO), "chrom_lista", None),
        ("top", WSCREEN, "sklo_auto", None), ("top", RGLASS, "sklo_auto", None),
        ("front", both([HL]), "svetlo_predni", None), ("side", HEAD_SIDE, "svetlo_predni", None),
        ("front", GRILLE.buffer(0.016).difference(GRILLE), "chrom_lista", None), ("front", GRILLE, "mrizka", None),
        ("front", INTAKE, "mrizka", None), ("front", both([FOG]), "svetlo_led", None), 
        
        ("rear", both([TAIL]), "svetlo_zadni", None), ("side", TAIL_SIDE, "svetlo_zadni", None),
        ("rear", DIFF, "plast", None), ("rear", shapely.unary_union(REFL), "svetlo_zadni", None),
        ("rear", shapely.unary_union(LETTERS), "chrom_lista", None),
        ("side", LK_BADGE, "chrom_lista", None), 
        
        
    ]
    for pj, poly, mat, ex in spec:
        u, v = proj[pj](V)
        s = sdist(poly, u, v)
        c = V[F].mean(1); fm = filt[pj](nrm(V, F), c)
        V, F, _ = split(V, F, s, fm)
    c = V[F].mean(1); n = nrm(V, F)
    mat = np.full(len(F), "auto_lak", dtype=object)
    for pj, poly, m, ex in spec[::-1]:  # first entry wins -> paint in reverse order
        u, v = proj[pj](c)
        sel = filt[pj](n, c) & shapely.contains_xy(poly, u, v)
        if pj == "top": sel &= c[:, 1] > 1.0
        if pj == "side" and m in ("sklo_auto", "chrom_lista", "chrom_cerny") and poly is not SILL_CHROME and poly is not LK_BADGE: sel &= c[:, 1] > 0.95
        if ex == "dlo": sel &= shapely.contains_xy(DLO, np.abs(c[:, 2]) * 0 + c[:, 2], c[:, 1])
        if ex == "right": sel &= c[:, 0] < 0
        mat[sel] = m
    # wheel wells, underbody
    for za in (0.0, WB):
        mat[np.hypot(c[:, 2] - za, c[:, 1] - R_T) < R_ARCH - 0.002] = "plast"
    mat[(n[:, 1] < -0.55) & (c[:, 1] < 0.32)] = "plast"
    return V, F, mat


def deboss(V, F, mat, sel_mat, depth, vol, wall="mrizka", front=True):
    """push faces of material sel_mat inward by depth, add side walls"""
    fm = mat == sel_mat
    if front: fm &= V[F].mean(1)[:, 2] > 2.5
    else: fm &= V[F].mean(1)[:, 2] < 0.0
    used = np.unique(F[fm]); remap = np.full(len(V), -1); remap[used] = len(V) + np.arange(len(used))
    Nv = vol.normal(V[used])
    V = np.vstack([V, V[used] - Nv * depth])
    Fin = remap[F[fm]]
    # boundary edges of region
    E = np.vstack([F[fm][:, [0, 1]], F[fm][:, [1, 2]], F[fm][:, [2, 0]]])
    key = np.sort(E, 1); u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    bd = E[cnt[inv.ravel()] == 1]
    a, b = bd[:, 0], bd[:, 1]; a2, b2 = remap[a], remap[b]
    W = np.vstack([np.stack([a, a2, b2], 1), np.stack([a, b2, b], 1)])
    F = np.vstack([F[~fm], Fin, W])
    mat = np.concatenate([mat[~fm], np.full(len(Fin), sel_mat, object), np.full(len(W), wall, object)])
    return V, F, mat


def lathe(profile, n=72):
    pr = np.asarray(profile, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.array([[d, r * np.cos(t), r * np.sin(t)] for r, d in pr for t in a])
    F = []
    for i in range(len(pr) - 1):
        for j in range(n):
            p, q = i * n + j, i * n + (j + 1) % n; F += [[p, p + n, q], [q, p + n, q + n]]
    return V, np.array(F)


def wheel(car, cx, cz, side):
    """19" Laurin & Klement multi-spoke wheel, machined face; side=+1 outer face toward +x"""
    def put(name, V, F):
        V = np.asarray(V, float).copy(); V[:, 0] *= side
        F = np.asarray(F)
        if side < 0: F = F[:, ::-1]
        car.add(name, V + [cx, R_T, cz], F)
    h = W_T / 2
    tyre = [(R_RIM + 0.004, -h + 0.012), (R_RIM + 0.028, -h - 0.002), (R_T - 0.045, -h + 0.004), (R_T - 0.012, -h + 0.018), (R_T - 0.001, -h + 0.045),
            (R_T + 0.002, 0.0), (R_T - 0.001, h - 0.045), (R_T - 0.012, h - 0.018), (R_T - 0.045, h - 0.004), (R_RIM + 0.028, h + 0.002), (R_RIM + 0.004, h - 0.012)]
    put("pneu", *lathe(tyre, 120))
    put("disk", *lathe([(R_RIM + 0.007, h - 0.010), (R_RIM - 0.003, h - 0.004), (R_RIM - 0.013, h - 0.013), (R_RIM - 0.016, -h + 0.03)], 120))
    put("chrom_cerny", *lathe([(R_RIM - 0.016, h - 0.06), (0.07, h - 0.11)], 60))
    n_sp = 10                                               # 10 twin spokes, turbine twist like the L&K wheel
    for k in range(n_sp):
        for da in (-0.07, 0.07):
            a0 = 2 * np.pi * k / n_sp + da
            r = np.linspace(0.07, R_RIM - 0.014, 9); fr = (r - 0.07) / (R_RIM - 0.084)
            w = 0.019 + 0.006 * (1 - fr) - 0.004 * np.sin(np.pi * fr)
            dep = h - 0.016 - 0.03 * np.sin(np.pi * fr * 0.9)
            Vs = []
            for rr, ww, dd, ff in zip(r, w, dep, fr):
                ang = a0 + 0.20 * ff * np.sign(da) * 0.5 + 0.12 * ff
                rad = np.array([np.cos(ang), np.sin(ang)]); tw = np.array([-rad[1], rad[0]]); c = rad * rr
                for e, d in ((-1, dd), (1, dd), (1, dd - 0.04), (-1, dd - 0.04)):
                    p = c + tw * e * ww / 2; Vs.append([d, p[0], p[1]])
            Vs = np.array(Vs); Fa, Fb = [], []
            for i in range(len(r) - 1):
                b0, b1 = i * 4, (i + 1) * 4
                for e in range(4):
                    q = [[b0 + e, b1 + e, b0 + (e + 1) % 4], [b0 + (e + 1) % 4, b1 + e, b1 + (e + 1) % 4]]
                    (Fa if e == 0 else Fb).extend(q)
            put("disk", Vs, Fa); put("chrom_cerny", Vs, Fb)
    put("disk", *lathe([(0.0, h - 0.012), (0.035, h - 0.013), (0.058, h - 0.02), (0.075, h - 0.032), (0.075, h - 0.06)], 48))
    put("chrom_cerny", *lathe([(0.0, h - 0.0105), (0.03, h - 0.0115)], 32))
    put("brzda", *lathe([(0.07, h - 0.085), (0.17, h - 0.085), (0.17, h - 0.112), (0.07, h - 0.112)], 64))
    cal = trimesh.creation.box([0.05, 0.10, 0.07]); cal.apply_translation([h - 0.075, 0.12, 0.10 * (1 if cz > 1 else -1)])
    put("trmen", cal.vertices, cal.faces)


def small_implicit(fn, lo, hi, h=0.005):
    v = Vol(fn, lo, hi, h, blur=0.8, chunk=64); return v.mesh(), v


def rbox(p, c, hs, r):
    q = np.abs(p - c) - (np.asarray(hs) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def details(car, vol):
    # mirrors (body-colour cap, black base, glass, indicator)
    for s in (1, -1):
        def fm(x, y, z):
            P_ = np.stack(np.broadcast_arrays(x * s, y, z), -1)
            cap = rbox(P_, [0.975, 1.085, 2.20], [0.105, 0.058, 0.05], 0.035)
            sq = (z - 2.20 + 0.02) - 0.06 * ((x * s - 0.975) / 0.12) ** 2           # rounded front, flat back
            cap = smax(cap, -(z - 2.155), 0.004)                                       # flat glass plane
            arm = rbox(P_, [0.88, 1.04, 2.24], [0.06, 0.022, 0.05], 0.015)
            return np.minimum(cap, arm)
        lo = [min(0.80 * s, 1.10 * s) - 0.01, 0.97, 2.12]; hi = [max(0.80 * s, 1.10 * s) + 0.01, 1.16, 2.30]
        m, v = small_implicit(fm, lo, hi)
        c = m.triangles_center; n = m.face_normals; ax = np.abs(c[:, 0])
        mat = np.where(n[:, 2] < -0.8, "sklo_zrcatko", np.where(ax < 0.905, "chrom_cerny", np.where(c[:, 1] < 1.045, "chrom_cerny", "auto_lak")))
        mat = np.where((n[:, 2] > 0.3) & (ax > 1.0) & (c[:, 1] < 1.07) & (c[:, 1] > 1.05), "svetlo_oranz", mat)
        Nm = v.normal(m.vertices)
        for mm in np.unique(mat): car.add(mm, m.vertices, m.faces[mat == mm], Nm)
    # door handles (chrome)
    for zc in (1.50, 0.56):
        for s in (1, -1):
            p = vol.surf([s * 1.2, 0.885, zc], [-s, 0, 0])
            if p is None: continue
            hnd = trimesh.creation.capsule(height=0.15, radius=0.013, count=[16, 16])
            hnd.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
            hnd.apply_scale([0.9, 1.0, 1.0]); hnd.apply_translation(p + [s * 0.006, 0, 0])
            car.add("chrom_lista", hnd.vertices, hnd.faces)
    # wipers
    for x0, x1 in ((-0.62, 0.05), (0.08, 0.62)):
        for t in np.linspace(0, 1, 2):
            pass
        pa = vol.surf([x0, 1.4, 2.49], [0, -1, 0]); pb = vol.surf([x1, 1.4, 2.42], [0, -1, 0])
        if pa is None or pb is None: continue
        d = pb - pa; ln = np.linalg.norm(d); bx = trimesh.creation.box([ln, 0.012, 0.03])
        Rm = trimesh.geometry.align_vectors([1, 0, 0], d / ln); Rm[:3, 3] = (pa + pb) / 2 + [0, 0.012, 0]
        bx.apply_transform(Rm); car.add("chrom_cerny", bx.vertices, bx.faces)
    # shark fin
    def fin(x, y, z):
        P_ = np.stack(np.broadcast_arrays(x, y, z), -1)
        base = float(yt(0.05))
        e = np.sqrt((x / 0.022) ** 2 + ((y - base) / 0.065) ** 2 + ((z - 0.05) / 0.08) ** 2) - 1
        return np.maximum(e * 0.02, -(z - 0.05 + 0.08 - 0.12 * (y - base) / 0.065 * 0))
    m, v = small_implicit(fin, [-0.03, float(yt(0.05)) - 0.02, -0.05], [0.03, float(yt(0.05)) + 0.075, 0.15], 0.003)
    car.add("chrom_cerny", m.vertices, m.faces)
    # grille ribs (twin vertical chrome slats) and the bonnet badge
    for xr in np.arange(-0.36, 0.361, 0.036):
        ys = [y for y in np.linspace(0.52, 0.76, 49) if GRILLE.buffer(-0.012).contains(Point(xr, y))]
        if len(ys) < 3: continue
        for dx in (-0.006, 0.006):
            p0 = vol.surf([xr + dx, ys[0], 4.2], [0, 0, -1]); p1 = vol.surf([xr + dx, ys[-1], 4.2], [0, 0, -1])
            if p0 is None or p1 is None: continue
            d = p1 - p0; ln = np.linalg.norm(d); bx = trimesh.creation.box([0.006, ln, 0.022])
            Rm = trimesh.geometry.align_vectors([0, 1, 0], d / ln); Rm[:3, 3] = (p0 + p1) / 2 + [0, 0, -0.013]
            bx.apply_transform(Rm); car.add("chrom_lista", bx.vertices, bx.faces)
    pb = vol.surf([0, 0.80, 4.2], [0, 0, -1])
    if pb is not None:
        cyl = trimesh.creation.cylinder(radius=0.036, height=0.008, sections=40)
        Rm = trimesh.geometry.align_vectors([0, 0, 1], vol.normal(pb[None])[0]); Rm[:3, 3] = pb; cyl.apply_transform(Rm)
        car.add("chrom_lista", cyl.vertices, cyl.faces)
    # exhaust trims (chrome) in the diffuser, third brake light
    for s in (1, -1):
        p = vol.surf([s * 0.52, 0.36, -1.6], [0, 0, 1])
        if p is not None:
            bx = trimesh.creation.box([0.22, 0.05, 0.03]); bx.apply_translation(p + [0, 0, -0.004]); car.add("chrom_lista", bx.vertices, bx.faces)
            bi = trimesh.creation.box([0.19, 0.03, 0.032]); bi.apply_translation(p + [0, 0, -0.006]); car.add("chrom_cerny", bi.vertices, bi.faces)


DIRS = {"side": (lambda u, v, sx: [sx * 1.3, v, u], lambda sx: [-sx, 0, 0]), "front": (lambda u, v, sx: [u, v, 4.3], lambda sx: [0, 0, -1]),
        "rear": (lambda u, v, sx: [u, v, -1.7], lambda sx: [0, 0, 1]), "top": (lambda u, v, sx: [u, 1.9, v], lambda sx: [0, -1, 0])}


def ribbon(car, vol, pj, pts, w, mat, sides=(1, -1), mirror=False, off=0.0015, closed=False):
    """thin strip lying on the body surface along a 2D polyline in projection pj"""
    ls = LineString(list(pts) + ([pts[0]] if closed else []))
    n = max(int(ls.length / 0.008), 2)
    S = [ls.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)]
    lists = [S]
    if mirror: lists.append([(-u, v) for u, v in S])
    for SS in lists:
        for sx in (sides if pj == "side" else (1,)):
            P0 = [vol.surf(DIRS[pj][0](u, v, sx), DIRS[pj][1](sx), tmax=1.6, n=500) for u, v in SS]
            ok = [p is not None for p in P0]
            P0 = np.array([p if p is not None else [np.nan] * 3 for p in P0])
            if sum(ok) < 2: continue
            P0[~np.array(ok)] = P0[np.array(ok)][0]
            Nn = vol.normal(P0)
            T = np.gradient(P0, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
            B = np.cross(Nn, T); B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-12
            C = P0 + Nn * off
            V = np.vstack([C - B * w / 2, C + B * w / 2]); m = len(C)
            F = []
            for i in range(m - 1):
                if ok[i] and ok[i + 1]: F += [[i, i + 1, m + i], [i + 1, m + i + 1, m + i]]
            F = np.array(F)
            if not len(F): continue
            # orient towards outside
            fn = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])
            if np.dot(fn, Nn[0]) < 0: F = F[:, ::-1]
            car.add(mat, V, F, np.vstack([Nn, Nn]))


def ribbons(car, vol):
    G = 0.0035
    rd = [(z, y) for z, y in REAR_DOOR_EDGE]
    for pts in ([(2.372, 1.0), (2.372, 0.31)], [(1.262, 1.0), (1.262, 0.31)], rd, [(0.47, 0.30), (2.372, 0.30)], [(-1.12, 0.742), (-0.21, 0.742)]):
        ribbon(car, vol, "side", pts, G, "spara")
    ribbon(car, vol, "side", [(0.50, 0.338), (2.33, 0.338)], 0.011, "chrom_lista")
    ribbon(car, vol, "side", list(FUEL.exterior.coords), G, "spara", sides=(-1,))
    for sg in (1, -1):
        ribbon(car, vol, "top", [(sg * 0.79, 2.58), (sg * 0.775, 3.3), (sg * 0.745, 3.64)], G, "spara")
    ribbon(car, vol, "top", [(-0.52, 0.335), (0.52, 0.335)], G, "spara")
    ribbon(car, vol, "front", [(-0.40, 0.775), (0.40, 0.775)], G, "spara")
    ribbon(car, vol, "rear", [(-0.43, 0.88), (-0.43, 0.67), (-0.30, 0.64), (0.30, 0.64), (0.43, 0.67), (0.43, 0.88)], G, "spara")
    ribbon(car, vol, "front", [(0.44, 0.665), (0.63, 0.676), (0.80, 0.695), (0.89, 0.71)], 0.009, "svetlo_led", mirror=True, off=0.009)
    ribbon(car, vol, "front", [(0.87, 0.70), (0.80, 0.52), (0.72, 0.476), (0.48, 0.452)], 0.011, "chrom_lista", mirror=True)
    ribbon(car, vol, "rear", [(0.47, 0.93), (0.66, 0.935), (0.80, 0.945), (0.85, 0.965), (0.82, 0.975), (0.6, 0.97)], 0.008, "svetlo_led_r", mirror=True, off=0.003)
    ribbon(car, vol, "rear", [(-0.66, 0.428), (0.66, 0.428)], 0.012, "chrom_lista")
    for x in (-0.62, -0.47, 0.47, 0.62):
        ribbon(car, vol, "front", [(x - 0.01, 0.47), (x + 0.01, 0.47)], 0.02, "spara")


def plate_pos():
    return {"spz_r": (ZR + 0.03, 0.705), "spz_f": (ZF - 0.03, 0.40)}


_MODEL = None


def local_model():
    global _MODEL
    if _MODEL is not None: return _MODEL
    car = Car()
    vol = Vol(body_field, [-0.98, 0.10, -1.20], [0.98, 1.52, 3.84], 0.010, blur=1.0)
    m = vol.mesh(target=170000)
    V, F = np.asarray(m.vertices), np.asarray(m.faces)
    V, F, mat = regions(V, F, vol)
    for mm, d, wall in (("mrizka", 0.022, "chrom_cerny"), ("svetlo_predni", 0.008, "chrom_cerny")):
        V, F, mat = deboss(V, F, mat, mm, d, vol, wall)
    V, F, mat = deboss(V, F, mat, "plast", 0.0, vol, "plast", front=False) if False else (V, F, mat)
    N = vol.normal(V)
    for mm in np.unique(mat):
        sel = mat == mm
        if mm in ("auto_lak", "sklo_auto", "chrom_lista", "spara", "svetlo_zadni", "svetlo_led_r", "svetlo_led", "plast"):
            car.add(mm, V, F[sel], N)
        else:
            car.add(mm, V, F[sel])
    details(car, vol)
    ribbons(car, vol)
    for cz, ht in ((0.0, HT_R), (WB, HT_F)):
        for s in (1, -1): wheel(car, s * ht, cz, s)
    car.vol = vol
    _MODEL = car
    return car


def fit_transform(world_wheels):
    W = np.asarray(world_wheels, float)
    front = W[:, 2] > np.median(W[:, 2])
    loc = []
    for w, f in zip(W, front):
        others = W[front == f]; lat = w[0] - others[:, 0].mean(); ht = HT_F if f else HT_R
        loc.append([ht * np.sign(lat), R_T, WB if f else 0.0])
    L_ = np.array(loc); cl, cw = L_.mean(0), W.mean(0)
    H = (L_ - cl).T @ (W - cw); U, S, Vt = np.linalg.svd(H); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T; t = cw - R @ cl
    return R, t


def build_world(world_wheels, local=False):
    R, t = (np.eye(3), np.zeros(3)) if local else fit_transform(world_wheels)
    car = local_model(); res = []
    for name, lst in car.parts.items():
        Vs, Ns = [], []
        for V, F, N in lst:
            if not len(F): continue
            if N is None:
                mm = trimesh.Trimesh(V, F, process=False)
                if name in ("disk", "pneu", "chrom_lista", "brzda"): N = mm.vertex_normals
                else: N = None
            if N is None:
                fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
                NN = np.repeat(fn, 3, 0)
            else:
                NN = N[F].reshape(-1, 3)
            Vs.append(V[F].reshape(-1, 3) @ R.T + t); Ns.append(NN @ R.T)
        if Vs: res.append((name, np.vstack(Vs), np.vstack(Ns)))
    return res, R, t


def plates(world_wheels, local=False):
    R, t = (np.eye(3), np.zeros(3)) if local else fit_transform(world_wheels)
    car = local_model(); vol = car.vol; out = []
    for nm, (zz, y) in plate_pos().items():
        d = 1 if nm == "spz_r" else -1
        p = vol.surf([0, y + 0.055, zz - d * 0.5], [0, 0, d]) if nm == "spz_r" else vol.surf([0, y + 0.055, zz + 0.5], [0, 0, -1])
        b = trimesh.creation.box([0.52, 0.11, 0.012]); b.apply_translation(p + [0, 0, -d * 0.008] if nm == "spz_r" else p + [0, 0, 0.008])
        b.vertices = b.vertices @ R.T + t; out.append((nm, b))
    return out
