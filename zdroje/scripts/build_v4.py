"""v2: coloured Brno buildings, orthophoto terrain with hole under the user's plot, trees from DMP-DMT,
cleaned user house. All in the user's SolidWorks assembly frame (X south, Y up, Z west, mm for STL; m for GLB).
usage: build_v2.py WORK OUT_SW OUT_VIEW
"""
import lzma, sys, os, json, pickle, numpy as np, tifffile, trimesh, DracoPy
from PIL import Image
from scipy import ndimage
from matplotlib.path import Path as MPath
from trimesh.visual.material import PBRMaterial, SimpleMaterial
from trimesh.visual import TextureVisuals, ColorVisuals

W, OUT, VIEW = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True); os.makedirs(VIEW, exist_ok=True)
NE = np.array([-596894.48, -1158860.55]); SE = np.array([-596895.22, -1158868.81])
u = (SE - NE) / np.linalg.norm(SE - NE); v = np.array([u[1], -u[0]])
M = (NE + SE) / 2; X0, Z0, Y0 = 4.300, -0.300, 239.83
HOUSE_SEG = 20184; R = 300.0
# user's plot in model frame (m): house + forecourt + garden, terrain removed here
PLOT = dict(x0=-0.10, x1=8.70, z0=-5.30, z1=50.2)

def to_model(P):   # metres
    d = P[:, :2] - M
    return np.column_stack([X0 + d @ u, P[:, 2] - Y0, Z0 + d @ v])
def in_plot_world(E, N, pad=0.0):
    d = np.stack([E - M[0], N - M[1]], -1)
    x = X0 + d @ u; z = Z0 + d @ v
    return (x > PLOT["x0"] - pad) & (x < PLOT["x1"] + pad) & (z > PLOT["z0"] - pad) & (z < PLOT["z1"] + pad)

# ---------- 1. buildings with colours ----------
cache = os.path.join(W, "i3s/cache"); meta = json.load(open(os.path.join(W, "i3s/nodes.json")))
pages = {}
for fn in os.listdir(cache):
    if fn.startswith("nodepages_"): pages[int(fn.split("_")[1])] = json.load(open(os.path.join(cache, fn)))["nodes"]
bynode = {n["mesh"]["geometry"]["resource"]: n for ns in pages.values() for n in ns if "mesh" in n}
near_parts, far_parts, foot_tris, attrs_out, seg_ids, ibo_ids = [], [], [], [], [], []
for nd in meta["nodes"]:
    res = nd["res"]; n = bynode[res]; c = np.array(n["obb"]["center"])
    m = DracoPy.decode(open(os.path.join(cache, f"nodes_{res}_geometries_1"), "rb").read())
    P = np.asarray(m.points, np.float64) + c
    F = np.asarray(m.faces, np.int64).reshape(-1, 3)
    at = {a["unique_id"]: a["data"] for a in m.attributes}
    col = np.asarray(at[2], np.uint8); fidx = np.asarray(at[3]).reshape(-1).astype(int)
    A = nd["attrs"]; ff = fidx[F[:, 0]]
    for k in np.unique(ff):
        sel = F[ff == k]; vid = np.unique(sel); ctr = P[vid, :2].mean(0)
        dist = np.linalg.norm(ctr - M)
        if dist > R: continue
        sid = A["ID_SEG"][k]
        remap = -np.ones(len(P), int); remap[vid] = np.arange(len(vid))
        mesh = trimesh.Trimesh(to_model(P[vid]), remap[sel], process=False)
        mesh.visual = ColorVisuals(mesh, vertex_colors=col[vid])
        foot_tris.append(P[vid][remap[sel]][:, :, :2])
        if sid == HOUSE_SEG: continue
        (near_parts if dist <= 110 else far_parts).append(mesh)
        if dist <= 110: seg_ids.append(int(sid)); ibo_ids.append(int(A['RUIAN_IBO'][k]))
        attrs_out.append({"ID_SEG": int(sid), "RUIAN_kod_objektu": int(A["RUIAN_IBO"][k]), "vzdalenost_m": round(float(dist), 1),
                          "pata_m_n_m": A["PATA_VYSKA"][k], "hreben_m_n_m": A["HREBEN_VYSKA"][k], "max_m_n_m": A["ABS_VYSKA"][k]})
# ---------- 1b. LOD2 walls sit at the roof outline (eaves): pull walls back onto the cadastre footprint ----------
from shapely.geometry import Polygon as _KP, Point as _KPt
from shapely.ops import nearest_points as _knp
KN = {int(k): [_KP(r) for r in rs] for k, rs in json.load(open(os.path.join(W, "dl_kn/kn_model.json"))).items()}
npull = 0
from shapely.geometry import LineString as _KL
def _kn_front(polys, x, opp):
    zs = []
    for pl in polys:
        g = pl.intersection(_KL([(x, -60), (x, 60)]))
        if g.is_empty: continue
        ys = [c[1] for c in (g.coords if hasattr(g, "coords") else [c for gg in g.geoms for c in gg.coords])]
        zs.append(max(ys) if opp else min(ys))
    return (max(zs) if opp else min(zs)) if zs else None
for idx_, (mesh, ibo) in enumerate(zip(near_parts, ibo_ids)):
    if ibo not in KN: continue
    polys = [p for p in KN[ibo] if p.is_valid and p.area > 4]
    if not polys: continue
    T = mesh.vertices[mesh.faces]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(nn, axis=1); nn /= ln[:, None] + 1e-12
    cz = T[:, :, 2].mean(1); cx = T[:, :, 0].mean(1); ybase = mesh.vertices[:, 1].min()
    if not (-43.0 < cx.mean() < 95.0): continue
    opp = cz.mean() < -12
    wallF = (np.abs(nn[:, 2]) > 0.9) & ((nn[:, 2] > 0) if opp else (nn[:, 2] < 0)) & (ln > 1e-9)
    if opp: wallF &= (cz > -31.5) & (cz < -18.5)
    else: wallF &= (cz > -3.5) & (cz < 4.5)
    if not wallF.any(): continue
    zf = cz[wallF].max() if opp else cz[wallF].min()
    wallF &= np.abs(cz - zf) < 0.15
    if not wallF.any(): continue
    xa, xb = T[wallF][:, :, 0].min(), T[wallF][:, :, 0].max()
    xsmp = np.linspace(xa + 0.2, xb - 0.2, 12) if xb - xa > 0.6 else np.array([(xa + xb) / 2])
    tz = [(_x, _kn_front(polys, _x, opp)) for _x in xsmp]; tz = np.array([(p, q) for p, q in tz if q is not None])
    if len(tz) < 2: continue
    b_, a_ = np.polyfit(tz[:, 0], tz[:, 1], 1)
    if abs(b_) > 0.03:                                                 # recessed entrances etc. in the KN outline: keep the facade parallel to the street
        b_ = 0.0; a_ = float(np.max(tz[:, 1]) if opp else np.min(tz[:, 1]))
    line = lambda x: a_ + b_ * x
    d0 = float(np.median(tz[:, 1]) - zf)
    if not (0.05 < (-d0 if opp else d0) < 1.2): continue            # only pull walls back (inwards), never push out
    cols = mesh.visual.vertex_colors[mesh.faces].reshape(-1, 4)
    V = T.reshape(-1, 3).copy()
    wv = np.repeat(wallF, 3)
    sideF = (np.abs(nn[:, 0]) > 0.9) & (ln > 1e-9); sv = np.repeat(sideF, 3)
    zl = line(V[:, 0])
    beyond = (V[:, 2] > zl) if opp else (V[:, 2] < zl)
    mv = np.where(wv | (sv & beyond))[0]
    old = V[mv].copy(); V[mv, 2] = zl[mv]
    roof = nn[:, 1] > 0.3
    if roof.any():
        rm = trimesh.Trimesh(mesh.vertices, mesh.faces[roof], process=False)
        loc, ri, _ = rm.ray.intersects_location(V[mv] + np.array([0, 200.0, 0]), np.tile([0, -1.0, 0], (len(mv), 1)), multiple_hits=False)
        yr = np.full(len(mv), np.nan); yr[ri] = loc[:, 1]
        top = ~np.isnan(yr) & (old[:, 1] > yr - 1.0) & (old[:, 1] < yr + 0.05)
        V[mv[top], 1] = yr[top] - 0.01
    nm_ = trimesh.Trimesh(V, np.arange(len(V)).reshape(-1, 3), process=False); nm_.visual = ColorVisuals(nm_, vertex_colors=cols)
    near_parts[idx_] = nm_; npull += 1
    if ibo in (19123914, 19123957, 19123884): print("  KN pull", ibo, "front", round(zf, 2), "->", round(float(np.median(tz[:, 1])), 2))
print("LOD2 street walls pulled back to the cadastre line:", npull)
for _k, (_m, _ib) in enumerate(zip(near_parts, ibo_ids)):
    if _ib == 19123914:
        _V = _m.vertices.copy()
        _top = (_V[:, 0] < 13.58) & (_V[:, 1] > 10.0) & (_V[:, 1] < 10.95) & (_V[:, 2] < 0)
        _V[_top & (_V[:, 2] > -0.6), 1] = 8.40
        _ov = _top & (_V[:, 2] <= -0.6); _V[_ov, 1] = 8.40; _V[_ov, 2] = -1.04
        _F = _m.faces.copy(); _T = _V[_F]; _n = np.cross(_T[:, 1] - _T[:, 0], _T[:, 2] - _T[:, 0]); _n /= np.linalg.norm(_n, axis=1)[:, None] + 1e-12
        _c = _T.mean(1)                                        # owner #79: leftover wall sliver poking through the roof in front of the dormer
        _sl = (np.abs(_n[:, 1]) < 0.3) & (np.abs(_n[:, 2]) > 0.5) & (_c[:, 1] > 8.5) & (_c[:, 1] < 12.0) & (_c[:, 0] > 8.5) & (_c[:, 0] < 13.95) & (_c[:, 2] < 0.5)
        _keep = np.where(~_sl)[0]
        _mm = trimesh.Trimesh(_V, _F, process=False, visual=_m.visual); _mm.update_faces(_keep) if hasattr(_mm, "update_faces") else None
        near_parts[_k] = _mm
        print("113 front wall lowered to the eave:", int(_top.sum()), "vertices; slivers removed", int(_sl.sum()))
import rada
for _k, (_m, _ib) in enumerate(zip(near_parts, ibo_ids)):                       # 109a: walls back under the overhanging roof (photos)
    _c = _m.vertices.mean(0)
    if 38 < _c[0] < 42 and 2 < _c[2] < 12 and _m.vertices[:, 0].min() > 33 and _m.vertices[:, 0].max() < 45.3:
        _V, _F = rada.uprav_109a(np.asarray(_m.vertices), np.asarray(_m.faces)); _q = trimesh.Trimesh(_V, _F, process=False); _q.visual = ColorVisuals(_q, vertex_colors=_m.visual.vertex_colors[_m.faces].reshape(-1, 4)); near_parts[_k] = _q; print("109a walls moved under the roof", _k)
bnear = trimesh.util.concatenate(near_parts); bfar = trimesh.util.concatenate(far_parts)
print("buildings", len(bnear.faces), len(bfar.faces))

# ---------- 2. garden ground G(x,z) from DMT ----------
dmt = tifffile.imread(os.path.join(W, "dmt.tif")).astype(np.float64)   # 1 m
BX0, BY1 = -597230.0, -1158535.0
dmt_s = ndimage.gaussian_filter(dmt, 1.2)
def world(x, z):
    E = M[0] + (x - X0) * u[0] + (z - Z0) * v[0]; N = M[1] + (x - X0) * u[1] + (z - Z0) * v[1]; return E, N
FX0, FY1, FPS = -596985.0, -1158780.0, 0.25          # DMT 2019 / DMP 2025 0.25 m tiles of the near box (gis.brno.cz OMI ImageServer)
dmtF = np.array(Image.open(os.path.join(W, "dmp/dmt2019.tif"))).astype(np.float64)
dmtF_s = ndimage.gaussian_filter(dmtF, 1.6)
dmpF = ndimage.median_filter(np.array(Image.open(os.path.join(W, "dmp/dmp2025.tif"))).astype(np.float64), 3)
def _coarse_at(E, N, arr):
    return ndimage.map_coordinates(arr, [BY1 - N.ravel() - 0.5, E.ravel() - BX0 - 0.5], order=1, mode="nearest")
def _fine_at(E, N, arr):
    return ndimage.map_coordinates(arr, [(FY1 - N.ravel()) / FPS - 0.5, (E.ravel() - FX0) / FPS - 0.5], order=1, mode="nearest")
def _fine_w(E, N):   # 1 inside the near box, fading to 0 over its outer 6 m
    d = np.minimum.reduce([E - FX0, FX0 + 170 - E, FY1 - N, N - (FY1 - 170)])
    return np.clip((d - 1.0) / 6.0, 0, 1)
def dmt_at(E, N, arr=dmt_s):
    E = np.asarray(E, float); N = np.asarray(N, float); sh = E.shape
    c = _coarse_at(E, N, arr)
    if arr is dmt_s:
        w = _fine_w(E.ravel(), N.ravel()); c = c * (1 - w) + _fine_at(E, N, dmtF_s) * w
    return c.reshape(sh)
def dmp_above(x, z):   # DMP 2025 - DMT 2019 at model points (m): objects standing on the ground
    E, N = world(np.asarray(x, float), np.asarray(z, float))
    return (_fine_at(E, N, dmpF) - _fine_at(E, N, dmtF)).reshape(np.shape(x))
def _old_dmt_at(E, N, arr=dmt_s):
    E = np.asarray(E, float); N = np.asarray(N, float); sh = E.shape
    return ndimage.map_coordinates(arr, [BY1 - N.ravel() - 0.5, E.ravel() - BX0 - 0.5], order=1, mode="nearest").reshape(sh)
def ground_model(x, z):              # model y (m) of the real smoothed ground
    return dmt_at(*world(np.asarray(x, float), np.asarray(z, float))) - Y0
LAWN_Y = 1.30; Z_HOUSE = 9.0
def dy_of(x, z):                     # vertical offset for garden geometry (m)
    ramp = np.clip((np.asarray(z) - 9.5) / 3.0, 0, 1)
    return (ground_model(x, z) - LAWN_Y) * ramp

# ======================= v4 additions =======================
TX = os.path.join(W, "textures"); tiles = json.load(open(os.path.join(TX, "tiles.json")))
_tc = {}
def timg(n, normal=False):
    k = n + ("_n" if normal else "")
    if k not in _tc:
        p = os.path.join(TX, k + ".jpg"); _tc[k] = Image.open(p) if os.path.exists(p) else None
    return _tc[k]
def rimg(n):
    p = os.path.join(TX, n + "_r.jpg"); return Image.open(p) if os.path.exists(p) else None
def pbr(name, tex=None, col=(1, 1, 1), met=0.0, rou=0.9):
    rt = rimg(tex) if tex else None
    return PBRMaterial(name=name, baseColorTexture=timg(tex) if tex else None, normalTexture=timg(tex, True) if tex else None,
                       metallicRoughnessTexture=rt, baseColorFactor=np.array(list(col) + [1.0], float),
                       metallicFactor=(1.0 if rt is not None else met), roughnessFactor=(1.0 if rt is not None else rou), doubleSided=True)
def unweld(V, F):
    T = V[F].reshape(-1, 3); return T, np.arange(len(T)).reshape(-1, 3)

# ---------- forecourt surface of the user's plot (for a smooth junction) ----------
HP = pickle.load(lzma.open(os.path.join(W, "house_v3.pkl.xz")))
fcV, fcF = [(V / 1000.0, F) for p, V, F in HP if "EDDOM" in p[-1].upper()][0]
T_ = fcV[fcF]; n_ = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); n_ /= np.linalg.norm(n_, axis=1)[:, None] + 1e-12
c_ = T_.mean(1); up_ = (n_[:, 1] > 0.85) & (c_[:, 1] < 1.3)
def fc_front_y(x):   # paving height at the street edge of the forecourt
    x = np.atleast_1d(x); out = np.full(len(x), np.nan)
    for i, xx in enumerate(x):
        s = up_ & (np.abs(c_[:, 0] - xx) < 0.6) & (c_[:, 2] < -3.5)
        if s.any(): out[i] = np.median(c_[s, 1])
    return out
print("forecourt front", np.round(fc_front_y(np.arange(0.5, 8.6, 1.0)), 3))

# ---------- street profile (model frame: x along the street, z across, street at -z) ----------
XS0, XS1 = -74.0, 95.0
xs = np.arange(XS0, XS1 + 0.01, 0.5)
def sm(a, s=4): return ndimage.gaussian_filter1d(a, s, mode="nearest")
g_dmt = lambda z: ground_model(xs, np.full_like(xs, z))
s_out1 = sm(g_dmt(-5.3), 4)
fcy = fc_front_y(xs); inplot = (xs > -0.1) & (xs < 8.7) & ~np.isnan(fcy)
fcy_s = np.where(inplot, fcy, np.nan)
w = np.clip(1 - np.minimum(np.abs(xs - 0.2), np.abs(xs - 8.4)) / 2.5, 0, 1); w[inplot] = 1.0
fill = np.interp(xs, xs[inplot], fcy[inplot])
s_out1 = (1 - w) * s_out1 + w * fill
ct1 = s_out1 - 0.02 * 2.55                       # curb top our side (2 % cross fall of the sidewalk)
g1 = sm(np.minimum(g_dmt(-8.0), ct1 - 0.10), 4)   # gutter
g1 = np.minimum(g1, ct1 - 0.10)
# opposite side: the DMT there is lifted by the alley trees / parked cars (owner: in reality the street is not higher there)
g2 = g1 + 0.02                                   # both gutters at the same height, symmetric crown
ct2 = g2 + 0.12
s_out2 = ct2 + 0.02 + 0.02 * 3.4 * 0.5           # opposite sidewalk: 1 % cross fall up to the fence
# driveways: curb lowered, strip paved
DRIVE = [(2.4, 8.2), (14.8, 17.0), (24.0, 29.0)]
KERB_LOW = [(2.4, 17.0), (24.0, 29.0)]           # owner #96: one continuous lowered kerb from our garage to the end of 111
GRASS1 = [(-6.5, 1.0)]                           # owner #97: grass strip with the lime tree and the lamp in front of 117/115
PAVED_STRIP1 = [(-80.0, 17.0)]                   # in front of 113/115 the sidewalk runs to the curb (photo)
def inr(x, rr): return np.any([(x > a) & (x < b) for a, b in rr], axis=0)
# profile points our side -> opposite side: (z, y(xs))
drv = inr(xs, KERB_LOW).astype(float); drv = np.clip(ndimage.uniform_filter1d(drv, 3), 0, 1)
ct1_eff = ct1 - drv * 0.09
prof = [
    (-5.30, s_out1), (-6.00, s_out1 - 0.014), (-6.30, s_out1 - 0.020), (-6.60, s_out1 - 0.026),
    (-7.85, ct1_eff), (-8.00, ct1_eff), (-8.005, g1), (-8.40, g1 + 0.015),
    (-12.0, (g1 + g2) / 2 + 0.06), (-15.60, g2 + 0.015), (-15.995, g2), (-16.0, ct2), (-16.15, ct2),
    (-17.60, ct2 + 0.03), (-21.0, s_out2), (-21.05, np.clip(g_dmt(-21.3) + 0.05, s_out2 - 0.3, s_out2 + 0.3)), (-24.0, np.clip(g_dmt(-24.0) + 0.03, s_out2 - 0.3, s_out2 + 0.35))]
seg_mat1 = ["dlazba", "dlazba_pas", "dlazba", "pas1", "zula", "zula", "asfalt", "asfalt", "asfalt", "asfalt", "zula", "zula", "trava", "dlazba", "zula", "trava"]
def seg_mat(i, x):
    m = seg_mat1[i]
    if m == "pas1":
        if inr(np.array([x]), GRASS1)[0]: return "trava"
        return "dlazba" if (inr(np.array([x]), PAVED_STRIP1)[0] or inr(np.array([x]), DRIVE)[0]) else "trava"
    return m
zs_ = np.array([p[0] for p in prof]); Ys = np.stack([p[1] for p in prof], 1)   # (nx, nprof)
street_parts = {}
def add(name, V, F): street_parts.setdefault(name, []).append((V, F))
for i in range(len(prof) - 1):
    for j in range(len(xs) - 1):
        x0, x1 = xs[j], xs[j + 1]; m = seg_mat(i, (x0 + x1) / 2)
        V = np.array([[x0, Ys[j, i], zs_[i]], [x1, Ys[j + 1, i], zs_[i]], [x1, Ys[j + 1, i + 1], zs_[i + 1]], [x0, Ys[j, i + 1], zs_[i + 1]]])
        if i >= 13 and rada.v_dvore(x0, x1):                                     # 144-138: paved yards and garage ramps are built in rada.py
            if i > 13: continue
            V[2:] = V[:2][::-1] + (V[2:] - V[:2][::-1]) * (19.6 - 17.6) / (21.0 - 17.6)
        add(m, V, np.array([[0, 2, 1], [0, 3, 2]]))
# other forecourts on our side (orthophoto there is mostly shadow): plain paving flush with the sidewalk
for j in range(len(xs) - 1):
    x0, x1 = xs[j], xs[j + 1]
    if (-7.7 < x0 < 17.0) or (-7.7 < x1 < 17.0): continue
    V = np.array([[x0, s_out1[j] + 0.005, -5.3], [x1, s_out1[j + 1] + 0.005, -5.3], [x1, s_out1[j + 1] + 0.005, -0.7], [x0, s_out1[j] + 0.005, -0.7]])
    add("trava" if (x0 < -7.7 or x0 > 29.0) else "dlazba", V, np.array([[0, 2, 1], [0, 3, 2]]))
# opposite side west of 146: 2 m sidewalk, then the front gardens (#54)
for j in range(len(xs) - 1):
    x0, x1 = xs[j], xs[j + 1]
    if rada.v_dvore(x0, x1): continue                # owner #94: front gardens behind the fence along the whole street, except the paved garage forecourts 142/144
    _zt = -19.56 if -14.5 < x0 < 61 else -19.38                                # the measured fences stand right at the sidewalk (photos)
    hi_ = lambda q: Ys[q, 13] + (Ys[q, 14] - Ys[q, 13]) * (19.4 - 17.6) / (21.0 - 17.6) + 0.015   # above the paving below it (#94: z-fighting teeth)
    V = np.array([[x0, hi_(j), -19.4], [x1, hi_(j + 1), -19.4], [x1, s_out2[j + 1] + 0.015, -21.0], [x0, s_out2[j] + 0.015, -21.0]])
    add("trava", V, np.array([[0, 1, 2], [0, 2, 3]]))
    add("zula", np.array([[x0, Ys[j, 13] - 0.05, _zt], [x1, Ys[j + 1, 13] - 0.05, _zt], [x1, Ys[j + 1, 13] + 0.03, _zt], [x0, Ys[j, 13] + 0.03, _zt]]), np.array([[0, 2, 1], [0, 3, 2]]))
# skirts along outer edges and ends
for j in range(len(xs) - 1):
    for i, m in ((0, "dlazba"), (len(prof) - 1, "trava")):
        x0, x1 = xs[j], xs[j + 1]; z = zs_[i]
        if i and rada.v_dvore(x0, x1): continue
        add(m, np.array([[x0, Ys[j, i], z], [x1, Ys[j + 1, i], z], [x1, Ys[j + 1, i] - 0.6, z], [x0, Ys[j, i] - 0.6, z]]), np.array([[0, 1, 2], [0, 2, 3]]))
for j in (0, len(xs) - 1):
    for i in range(len(prof) - 1):
        V = np.array([[xs[j], Ys[j, i], zs_[i]], [xs[j], Ys[j, i + 1], zs_[i + 1]], [xs[j], Ys[j, i + 1] - 0.6, zs_[i + 1]], [xs[j], Ys[j, i] - 0.6, zs_[i]]])
        add("asfalt" if seg_mat1[i] == "asfalt" else "dlazba", V, np.array([[0, 1, 2], [0, 2, 3]]))
def street_y(x, z):
    x = np.clip(x, XS0, XS1); z = np.clip(z, -24.0, -5.3)
    yy = np.array([np.interp(x, xs, Ys[:, k]) for k in range(len(prof))])
    return np.interp(-z, -zs_, yy) if np.ndim(x) == 0 else np.array([np.interp(-zz, -zs_, yy[:, q]) for q, zz in enumerate(z)])

# ---------- street alignment (owner: trees in the road and sidewalks in the front gardens at the ends) ----------
# The real Jugoslávská is not parallel to our facade: Brno open data (chodniky, ulicni_useky) drift ~2 cm/m.
# The profile is built straight, then every street vertex is shifted across by SH(x, z): 0 in front of 113-117,
# following the city's sidewalk lines further out (our half by our sidewalk, opposite half by the opposite one).
def _al_load():
    NE_, SE_ = NE, SE
    tmf = lambda P: np.column_stack([X0 + (np.asarray(P) - M) @ u, Z0 + (np.asarray(P) - M) @ v])
    L = []
    for f in json.load(open(os.path.join(W, "streetdata/chodniky.json")))["features"]:
        for r in f["geometry"].get("paths", []): L.append(tmf(r))
    def samp(x, lo, hi):
        res = []
        for q in L:
            for a, b in zip(q[:-1], q[1:]):
                if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0] and abs(b[0] - a[0]) > 2 * abs(b[1] - a[1]):
                    z = a[1] + (x - a[0]) / (b[0] - a[0]) * (b[1] - a[1])
                    if lo < z < hi: res.append(z)
        return np.median(res) if res else np.nan
    ax_ = np.arange(XS0 - 10, XS1 + 10.1, 1.0)
    out = []
    for lo, hi in ((-9, -1), (-23, -16)):
        zz = np.array([samp(x, lo, hi) for x in ax_]); ok = ~np.isnan(zz)
        zz = np.interp(ax_, ax_[ok], zz[ok]); zz = ndimage.gaussian_filter1d(zz, 5, mode="nearest")
        out.append(zz - np.interp(4.0, ax_, zz))
    blend = np.clip(np.maximum(-8.0 - ax_, ax_ - 17.0) / 12.0, 0, 1); blend = blend * blend * (3 - 2 * blend)
    return ax_, out[0] * blend, out[1] * blend
AL_X, AL_D1, AL_D2 = _al_load()
print("street alignment shift our side", np.round(np.interp([-70, -40, -20, 30, 60, 90], AL_X, AL_D1), 2), "opposite", np.round(np.interp([-70, -40, -20, 30, 60, 90], AL_X, AL_D2), 2))
def SH(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    d1 = np.interp(x, AL_X, AL_D1); d2 = np.interp(x, AL_X, AL_D2)
    w = np.clip((z + 8.4) / (-15.6 + 8.4), 0, 1); d = d1 + w * (d2 - d1)
    f = np.where(z > -5.3, np.clip((z + 0.7) / (-5.3 + 0.7), 0, 1), np.where(z < -21.05, np.clip((z + 24.3) / (-21.05 + 24.3), 0, 1), 1.0))
    return d * f
def warpV(V):
    V = np.array(V, float); V[:, 2] = V[:, 2] + SH(V[:, 0], V[:, 2]); return V

# ---------- boxes / cylinders helpers ----------
def obox(o, t, n, s0, s1, y0, y1, d0, d1):
    """box on a wall: o origin on the wall plane, t tangent, n outward normal (horizontal)."""
    P = []
    for s in (s0, s1):
        for y in (y0, y1):
            for d in (d0, d1):
                P.append(o + t * s + np.array([0, y, 0]) + n * d)
    P = np.array(P)
    F = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    return P, F
def cyl(p0, p1, r, sec=10):
    c = trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=sec); return c.vertices, c.faces
def col_mat(c):
    c = tuple(float(v) for v in c); nm = "c_%02x%02x%02x" % tuple(int(v * 255) for v in c)
    DCOL[nm] = (c, 0.0, 0.85); return nm
DCOL = {}
det = {}
def dadd(name, VF): det.setdefault(name, []).append(VF)

# opposite side front-garden fence (street photos 146/148: concrete posts + reddish wooden boards), gaps for gates
_amo = json.load(open(os.path.join(W, "ruian/am_model.json")))
OPP_DOORS = sorted(x_ + 1.35 for a_, x_, z_, so_ in _amo if -33 < z_ < -25 and x_ > 10 and "Jugosl" in a_)
OPP_OPEN = (15.6, 30.6)        # 144 + 142: paved garage forecourts, no fence (winter photos 2020)
for dx_ in [q for q in OPP_DOORS if q > 61]:                                       # paved garden paths from the gates to the doors across the strip
    if OPP_OPEN[0] - 1 < dx_ < OPP_OPEN[1] + 1: continue
    jj_ = int(np.clip(np.searchsorted(xs, dx_), 1, len(xs) - 1)); hp_ = Ys[jj_, 13] + (Ys[jj_, 14] - Ys[jj_, 13]) * (19.4 - 17.6) / 3.4 + 0.025
    add("dlazba", np.array([[dx_ - 0.6, hp_, -19.4], [dx_ + 0.6, hp_, -19.4], [dx_ + 0.6, s_out2[jj_] + 0.025, -21.0], [dx_ - 0.6, s_out2[jj_] + 0.025, -21.0]]), np.array([[0, 1, 2], [0, 2, 3]]))
for x0 in np.arange(XS0 + 1.0, XS1 - 1.0, 2.6):
    ZF_ = -19.55                                          # owner #94: the fence stands on the sidewalk edge along the whole street
    gd = [dx for dx in OPP_DOORS if x0 - 0.2 < dx < x0 + 2.65]
    if -14.5 < x0 < 61: continue                          # 148-134: fences after the photos (rada.py)
    if x0 > OPP_OPEN[1]:      # 140...128: brown wooden pickets between sandstone-block piers on a low base
        yb = float(np.interp(x0, xs, s_out2)) + 0.03; O_ = np.array([x0, 0, ZF_]); T_ = np.array([1.0, 0, 0]); N_ = np.array([0, 0, -1.0])
        dadd("tvarnice", obox(O_, T_, N_, -0.2, 0.2, yb - 0.1, yb + 1.3, -0.2, 0.2))
        dadd("rimsa_det", obox(O_, T_, N_, -0.23, 0.23, yb + 1.3, yb + 1.36, -0.23, 0.23))
        dadd("tvarnice", obox(O_, T_, N_, 0.2, 2.4, yb - 0.1, yb + 0.25, -0.1, 0.1))
        if gd: continue
        PK = col_mat((0.40, 0.27, 0.19))
        for yy in (yb + 0.42, yb + 1.0): dadd(PK, obox(O_, T_, N_, 0.2, 2.4, yy, yy + 0.06, 0.02, 0.05))
        for ss in np.arange(0.27, 2.36, 0.11): dadd(PK, obox(O_, T_, N_, ss, ss + 0.07, yb + 0.25, yb + 1.18, -0.01, 0.02))
        continue
    if gd:
        yb = float(np.interp(x0, xs, s_out2)) + 0.06
        dadd("plot_sloupek_beton", obox(np.array([x0, 0, ZF_]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), -0.15, 0.15, yb - 0.1, yb + 1.25, -0.15, 0.15))
        for xg in (x0 + 0.15, x0 + 2.45 - 1.0):           # gate leaf (vertical boards) next to the path
            pass
        dadd("plot_prkna", obox(np.array([x0, 0, ZF_]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), 0.15, 0.6, yb + 0.35, yb + 1.15, -0.02, 0.02))
        dadd("plot_prkna", obox(np.array([x0, 0, ZF_]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), 2.0, 2.45, yb + 0.35, yb + 1.15, -0.02, 0.02))
        continue
    yb = float(np.interp(x0, xs, s_out2)) + 0.06
    dadd("plot_sloupek_beton", obox(np.array([x0, 0, ZF_]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), -0.15, 0.15, yb - 0.1, yb + 1.25, -0.15, 0.15))
    dadd("plot_sloupek_beton", obox(np.array([x0, 0, ZF_]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), 0.15, 2.45, yb - 0.55, yb + 0.15, -0.09, 0.09))
    for k, yy in enumerate((0.35, 0.65, 0.95)):
        dadd("plot_prkna", obox(np.array([x0, 0, ZF_]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), 0.15, 2.45, yb + yy, yb + yy + 0.2, -0.02, 0.02))
# street lamps (our side by the curb; one stands at the 115/117 boundary per photo)
for lx in (0.42, -31.8, 28.2, 58.2):      # owner #98: ours stands in front of the tower, not further north
    yb = float(street_y(lx, -7.55))
    dadd("lampa", cyl([lx, yb - 0.3, -7.55], [lx, yb + 7.6, -7.55], 0.075, 12))
    dadd("lampa", cyl([lx, yb + 7.6, -7.55], [lx, yb + 8.1, -8.6], 0.05, 8))
    dadd("lampa", obox(np.array([lx, yb + 8.0, -8.75]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), -0.16, 0.16, 0, 0.12, -0.3, 0.3))

rb_ = np.random.default_rng(1090); icoB = trimesh.creation.icosphere(subdivisions=1)
for xb_ in np.arange(18.5, XS1 - 3, 3.7):
    if inr(np.array([xb_]), DRIVE)[0] or rb_.random() < 0.35: continue
    zb_ = rb_.uniform(-7.6, -6.8); yb_ = float(street_y(xb_, zb_)); r_ = rb_.uniform(0.16, 0.26)
    vv = icoB.vertices * r_ * np.array([1.2, 0.8, 1.0]) * (1 + rb_.uniform(-0.15, 0.15, (len(icoB.vertices), 1))) + [xb_, yb_ + r_ * 0.35, zb_]
    dadd("kamen", (vv, icoB.faces.copy()))
# ---------- neighbours' garden fences on the RUIAN parcel boundaries (aerial views: chain-link / wooden fences between rear gardens) ----------
_pf = json.load(open(os.path.join(W, "parcely/fences_model.json"))); rf_ = np.random.default_rng(77); nfz = 0; NF_STAT = {}
for seg in _pf:
    S_ = np.array(seg); 
    if np.abs(S_[:, 1]).mean() > 75: continue
    # DMP 2025 - DMT 2019 along the boundary: a solid fence/wall shows as a steady 0.9-2.4 m step; chain-link is invisible to the laser
    sx_, sz_ = [], []
    for (xa_, za_), (xb_, zb_) in zip(S_[:-1], S_[1:]):
        L_ = float(np.hypot(xb_ - xa_, zb_ - za_)); nn_ = np.array([-(zb_ - za_), xb_ - xa_]) / max(L_, 1e-6)
        for f_ in np.linspace(0.1, 0.9, max(2, int(L_ / 0.5))):
            q_ = np.array([xa_ + (xb_ - xa_) * f_, za_ + (zb_ - za_) * f_])
            sx_.append([q_[0] + nn_[0] * o_ for o_ in (-0.3, -0.15, 0, 0.15, 0.3)]); sz_.append([q_[1] + nn_[1] * o_ for o_ in (-0.3, -0.15, 0, 0.15, 0.3)])
    hp_ = dmp_above(np.array(sx_), np.array(sz_)).max(1) if sx_ else np.zeros(1)
    med_, iqr_ = float(np.median(hp_)), float(np.subtract(*np.percentile(hp_, [75, 25])))
    if 0.9 <= med_ <= 2.4 and iqr_ < 0.45: kind, hf = "drevo", med_
    else: kind, hf = "pletivo", 1.5
    NF_STAT[kind] = NF_STAT.get(kind, 0) + 1
    for (xa_, za_), (xb_, zb_) in zip(S_[:-1], S_[1:]):
        L_ = float(np.hypot(xb_ - xa_, zb_ - za_)); n_ = max(1, int(np.ceil(L_ / 2.5)))
        for k in range(n_):
            p0 = np.array([xa_, za_]) + (np.array([xb_, zb_]) - np.array([xa_, za_])) * k / n_
            p1 = np.array([xa_, za_]) + (np.array([xb_, zb_]) - np.array([xa_, za_])) * (k + 1) / n_
            y0 = float(ground_model(p0[0], p0[1])); y1 = float(ground_model(p1[0], p1[1]))
            dadd("plot_sloupek", cyl([p0[0], y0 - 0.2, p0[1]], [p0[0], y0 + hf + 0.05, p0[1]], 0.03, 6))
            V_ = np.array([[p0[0], y0 + 0.02, p0[1]], [p1[0], y1 + 0.02, p1[1]], [p1[0], y1 + hf, p1[1]], [p0[0], y0 + hf, p0[1]]])
            F_ = np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]])
            if kind == "pletivo": dadd("plot_pletivo", (V_, F_))
            else:
                for q in range(int(hf / 0.16)):
                    ya, yb = 0.05 + q * 0.16, 0.05 + q * 0.16 + 0.12
                    Vq = np.array([[p0[0], y0 + ya, p0[1]], [p1[0], y1 + ya, p1[1]], [p1[0], y1 + yb, p1[1]], [p0[0], y0 + yb, p0[1]]])
                    dadd("plot_prkna_zahr", (Vq, F_))
            nfz += 1
print("neighbour garden fence panels", nfz, "segments by DMP:", NF_STAT)
# ---------- street furniture after Street View: parallel parking on the opposite kerb, manholes, gullies, patches ----------
import parked_cars as PC
_pc = PC.template(); rp = np.random.default_rng(2026)
PCOL = [(0.02, 0.02, 0.025), (0.80, 0.80, 0.80), (0.48, 0.49, 0.51), (0.04, 0.07, 0.16), (0.45, 0.05, 0.04), (0.22, 0.23, 0.24), (0.70, 0.71, 0.72), (0.10, 0.11, 0.12)]
xp = XS0 + 4.0; ncar = 0
while xp < XS1 - 4.0:
    sc_ = rp.uniform(0.86, 1.0); L_ = 4.87 * sc_
    if rp.random() > 0.12:                                  # a few gaps, like on Street View
        xc = xp + L_ / 2; zc = -14.95 + rp.uniform(-0.08, 0.08)
        yc = float(street_y(xc, zc)); hd = 1 if rp.random() > 0.15 else -1
        ci = int(rp.integers(0, len(PCOL)))
        for k, (V_, F_) in PC.place(_pc, xc, yc, zc, hd, sc_).items():
            nm = {"lak": "parkauto_lak%d" % ci, "sklo": "parkauto_sklo", "plast": "parkauto_plast", "kolo": "parkauto_kolo"}[k]
            dadd(nm, (V_, F_)); ncar += 1
    xp += L_ + rp.uniform(0.6, 1.6)
PARK_MAT = {"parkauto_lak%d" % ci: (c_, 0.45, 0.32) for ci, c_ in enumerate(PCOL)}
PARK_MAT.update({"parkauto_sklo": ((0.03, 0.035, 0.04), 0.2, 0.05), "parkauto_plast": ((0.04, 0.04, 0.045), 0, 0.8), "parkauto_kolo": ((0.03, 0.03, 0.03), 0, 0.9)})
print("parked cars", ncar // 4)
for xm in np.arange(XS0 + 9.0, XS1 - 5, 23.0):              # manhole covers in the carriageway
    zm = -11.4 + rp.uniform(-0.6, 0.6); ym = float(street_y(xm, zm))
    dadd("poklop", cyl([xm, ym - 0.01, zm], [xm, ym + 0.012, zm], 0.32, 24))
    dadd("poklop_ram", cyl([xm, ym - 0.012, zm], [xm, ym + 0.008, zm], 0.37, 24))
for zg in (-8.25, -15.75):                                  # gully grates by both kerbs
    for xg in np.arange(XS0 + 14.0 + (0 if zg > -10 else 7), XS1 - 5, 31.0):
        yg = float(street_y(xg, zg))
        dadd("poklop", obox(np.array([xg, 0, zg]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), -0.25, 0.25, yg - 0.01, yg + 0.008, -0.17, 0.17))
        for k in range(6):
            dadd("poklop_ram", obox(np.array([xg, 0, zg]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), -0.22 + 0.08 * k, -0.20 + 0.08 * k, yg + 0.008, yg + 0.012, -0.14, 0.14))
for k in range(40):                                         # asphalt patches and sealed cracks (worn street on Street View)
    xa_ = rp.uniform(XS0 + 2, XS1 - 4); za_ = rp.uniform(-15.6, -8.4); w_ = rp.uniform(0.6, 3.2); d_ = rp.uniform(0.4, 1.6)
    if rp.random() < 0.4: w_, d_ = rp.uniform(2, 6), 0.05             # long tar seam
    za_ = min(max(za_, -15.6 + d_), -8.4)
    P = np.array([[xa_, 0, za_], [xa_ + w_, 0, za_], [xa_ + w_, 0, za_ - d_], [xa_, 0, za_ - d_]])
    P[:, 1] = [float(street_y(p[0], p[2])) + 0.004 for p in P]
    dadd("asfalt_zaplata" if d_ > 0.1 else "asfalt_spara", (P, np.array([[0, 2, 1], [0, 3, 2]])))
# ---------- garden fences (from the user's photo: green chain-link on a concrete base towards 113 (+x),
#             wooden/reed screen towards 117 (-x); rear fence assumed chain-link) ----------
GX, GY, GZ = np.load(os.path.join(W, "garden_grid.npy")) / 1000.0
def garden_y(x, z):
    xi = np.clip((x - GX[0, 0]) / (GX[0, 1] - GX[0, 0]), 0, GX.shape[1] - 1); zi = np.clip((z - GZ[0, 0]) / (GZ[1, 0] - GZ[0, 0]), 0, GZ.shape[0] - 1)
    return ndimage.map_coordinates(GY, [[zi], [xi]], order=1, mode="nearest")[0]
fence = {}
def fadd(n, VF): fence.setdefault(n, []).append(VF)
def fence_line(p0, p1, kind):
    p0 = np.array(p0, float); p1 = np.array(p1, float); L = np.linalg.norm(p1 - p0); t = (p1 - p0) / L
    nrm = np.array([-t[2], 0, t[0]])
    nseg = max(1, int(np.ceil(L / 2.5)))
    for k in range(nseg + 1):
        p = p0 + t * (L * k / nseg); y = garden_y(p[0], p[2])
        if kind == "pletivo":
            fadd("plot_sloupek", cyl([p[0], y - 0.3, p[2]], [p[0], y + 1.6, p[2]], 0.024, 8))
        else:
            fadd("plot_drevo", obox(np.array([p[0], 0, p[2]]), t, nrm, -0.05, 0.05, y - 0.2, y + 1.85, -0.05, 0.05))
    for k in range(nseg):
        a = p0 + t * (L * k / nseg); b = p0 + t * (L * (k + 1) / nseg)
        ya, yb = garden_y(a[0], a[2]), garden_y(b[0], b[2])
        if kind == "pletivo":
            V = np.array([[a[0], ya - 0.05, a[2]], [b[0], yb - 0.05, b[2]], [b[0], yb + 0.25, b[2]], [a[0], ya + 0.25, a[2]]])
            fadd("plot_podhrab", (np.vstack([V + nrm * 0.025, V - nrm * 0.025]), np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [3, 2, 6], [3, 6, 7]])))
            V = np.array([[a[0], ya + 0.25, a[2]], [b[0], yb + 0.25, b[2]], [b[0], yb + 1.58, b[2]], [a[0], ya + 1.58, a[2]]])
            fadd("plot_pletivo", (V, np.array([[0, 1, 2], [0, 2, 3]])))
        else:
            V = np.array([[a[0], ya, a[2]], [b[0], yb, b[2]], [b[0], yb + 1.8, b[2]], [a[0], ya + 1.8, a[2]]])
            fadd("plot_rakos", (np.vstack([V + nrm * 0.02, V - nrm * 0.02]), np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [3, 2, 6], [3, 6, 7]])))
fence_line([8.66, 0, 9.4], [8.66, 0, 48.24], "pletivo")
fence_line([-0.06, 0, 9.4], [-0.06, 0, 49.67], "rakos")
fence_line([-0.06, 0, 49.67], [8.66, 0, 48.24], "pletivo")

# ---------- terrain: smooth junction + carved street ----------
in_street = lambda x, z: (x > XS0 - 0.3) & (x < XS1 + 0.3) & (z > -24.3) & (z < -5.25)
def terrain(step, fine=False):           # heights of the ground grid (lowered under the house, garden and the detailed street)
    if fine:     # 0.5 m grid from the 0.25 m DMT, lightly smoothed, blended to the 1 m model at the box edge
        ii, jj = np.meshgrid(np.arange(0, dmtF.shape[0], step), np.arange(0, dmtF.shape[1], step), indexing="ij")
        E = FX0 + (jj + 0.5) * FPS; N = FY1 - (ii + 0.5) * FPS
        H = dmt_at(E, N); H_s = H.copy()
    else:
        rows, cols = dmt.shape
        ii, jj = np.meshgrid(np.arange(0, rows, step), np.arange(0, cols, step), indexing="ij")
        E = BX0 + jj + 0.5; N = BY1 - ii - 0.5; H = dmt[ii, jj].copy(); H_s = dmt_s[ii, jj]
    d = np.stack([E - M[0], N - M[1]], -1); x = X0 + d @ u; z = Z0 + d @ v
    inp = in_plot_world(E, N, pad=0.6)
    body = inp & (z >= -0.2) & (z < Z_HOUSE)
    front = inp & (z < -0.2) & (z > -5.3) & (x > -0.1) & (x < 8.7)
    garden = inp & (z >= Z_HOUSE)
    H[body] = Y0 - 0.4
    H[front] = Y0 - 0.4
    H[garden] = H_s[garden] - 0.12
    # never above the owner's garden model (ramp, light well, beds): sample its height raster (STEP frame = model z + 0.30)
    _GHr = np.load(os.path.join(W, "garden_H.npy"))
    gi = np.round((z + 0.30 - 9.05) / 0.08).astype(int); gj = np.round((x - 0.1) / 0.08).astype(int)
    okg = inp & (gi >= 0) & (gi < _GHr.shape[0]) & (gj >= 0) & (gj < _GHr.shape[1])
    ghv = np.full(H.shape, np.nan); ghv[okg] = _GHr[gi[okg], gj[okg]]
    ghm = ndimage.minimum_filter(np.nan_to_num(ghv, nan=99.0), 3) if ghv.ndim == 2 else ghv
    lowr = okg & (ghm < 90)
    H[lowr] = np.minimum(H[lowr], Y0 + ghm[lowr] - 0.10)
    zw = z - SH(x, z); zw = z - SH(x, zw)                                              # base (straight) street frame
    nf = (x > -7.7) & (x < 17.0) & (z > -5.4) & (z < -0.6) & ~(body | front | garden)     # forecourts of 113 / 117
    H[nf] = np.minimum(H[nf], Y0 + np.interp(x[nf], xs, s_out1) - np.where(((x[nf] > 13.25) & (x[nf] < 17.0)) | ((x[nf] > -7.7) & (x[nf] < -4.75)), 1.3, 0.15))
    gr = (((x > 13.25) & (x < 17.0)) | ((x > -7.7) & (x < -4.75))) & (z >= -0.6) & (z < 1.3) & ~(body | front | garden)     # garages of 113 / 117: the grid must not climb before the door
    H[gr] = np.minimum(H[gr], Y0 + np.interp(x[gr], xs, s_out1) - 1.3)
    nf2 = (zw > -5.45) & (zw < -0.3) & (x > XS0) & (x < XS1) & ~((x > -7.7) & (x < 17.0)) & ~(body | front | garden)
    H[nf2] = Y0 + np.interp(x[nf2], xs, s_out1) - 0.03       # other forecourts on our side: flush with the sidewalk
    for _a, _b in rada.DVORY: _yd = (x > _a - 0.1) & (x < _b + 0.1) & (zw < -19.4) & (z > -28.5); H[_yd] = np.minimum(H[_yd], Y0 - 1.35)
    st = in_street(x, zw) & ~(body | front | garden)
    if st.any():
        sy = street_y(x[st], zw[st]); H[st] = np.minimum(H[st], Y0 + sy - 0.15)
    return E, N, H
import pickle, shapely, teren
from shapely.geometry import box as _box, Point as _Pt
NEAR_BB = (-596985.0, -1158950.0, -596815.0, -1158780.0)
_pv = pickle.load(open(os.path.join(W, "viz/povrchy.pkl"), "rb"))                              # surfaces from povrchy.py
import dvory; dvory.sterk(_pv["plochy"], _pv["domy"], world)
_nb = _box(NEAR_BB[0] + 1, NEAR_BB[1] + 1, NEAR_BB[2] - 1, NEAR_BB[3] - 1); _disk = _Pt(*M).buffer(R, 48)
_En, _Nn, _Hn = terrain(2, fine=True); _Ef, _Nf, _Hf = terrain(2)
TER = {"near": teren.sit(_En, _Nn, _Hn, _pv["plochy"], _pv["domy"], _nb), "far": teren.sit(_Ef, _Nf, _Hf, _pv["plochy"], _pv["domy"], _disk.difference(_nb))}
_po = lambda g: shapely.union_all([shapely.make_valid(p) for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == "Polygon" and p.area > 0.5]).buffer(0)
_lo = {}; _don = shapely.Polygon()       # simplified outlines must not overlap: streets first
for _k in sorted(_pv["plochy"], key=lambda k: ["vozovka", "chodnik", "pas_zelene"].index(k) if k in ("vozovka", "chodnik", "pas_zelene") else 9):
    _g = _po(_pv["plochy"][_k].simplify(0.5).buffer(0)); _lo[_k] = _po(_g.difference(_don)); _don = _don.union(_lo[_k]).buffer(0)
_s4 = slice(None, None, 2); TER["lo"] = teren.sit(_Ef[_s4, _s4], _Nf[_s4, _s4], _Hf[_s4, _s4], _lo, _pv["domy"], _disk)   # 4 m grid for the overview
def ter_h(e, n):                         # height of the drawn ground (S-JTSK, Bpv)
    if np.ndim(e) == 0: return float(ter_h(np.array([e]), np.array([n]))[0])
    e = np.asarray(e, float); n = np.asarray(n, float); g = lambda E_, N_, H_: ndimage.map_coordinates(H_, [(N_[0, 0] - n) / (E_[0, 1] - E_[0, 0]), (e - E_[0, 0]) / (E_[0, 1] - E_[0, 0])], order=1, mode="nearest")
    nr_ = (e > NEAR_BB[0] + 1) & (e < NEAR_BB[2] - 1) & (n > NEAR_BB[1] + 1) & (n < NEAR_BB[3] - 1); return np.where(nr_, g(_En, _Nn, _Hn), g(_Ef, _Nf, _Hf))
def _det_street(e, n):                   # the detailed Jugoslavska street has its own kerbs
    d = np.column_stack([np.ravel(e) - M[0], np.ravel(n) - M[1]]); x = X0 + d @ u; z = Z0 + d @ v; return in_street(x, z - SH(x, z - SH(x, z)))
_kerb = teren.obrubniky(_pv["plochy"]["vozovka"].intersection(_disk), _disk, ter_h, _det_street)
print("ground", {t: {k: len(a) for k, a in v_.items()} for t, v_ in TER.items()}, "kerb", len(_kerb))

# ---------- building textures + street facade detail ----------
# facade colours: the Brno LOD2 colours are uniform, so each building gets a tone from the palette seen
# on the street photos (ochre, cream, light grey, salmon, pink-beige, yellow, white) - illustrative, not per-house survey
PAL_W = np.array([[214, 170, 96], [236, 222, 178], [176, 172, 160], [226, 168, 132], [232, 200, 178], [232, 204, 120],
                  [240, 236, 226], [222, 196, 160], [205, 150, 110], [228, 214, 196]], float)
PAL_R = np.array([[200, 90, 62], [186, 80, 58], [172, 76, 58], [206, 108, 74], [150, 82, 66], [190, 96, 70]], float)   # aerial views: bright red-orange tiles, a few older brown roofs

# ---------- per-house appearance (address via RUIAN stavebni objekt = LOD2 RUIAN_IBO), estimated from the user's
#            Street View screenshots and own photos; dimensions are estimates, not survey ----------
_am = json.load(open(os.path.join(W, "ruian/am_model.json")))
IBO_NR = {}
for a_, x_, z_, so_ in _am:
    if "Jugosl" in a_: IBO_NR.setdefault(so_, []).append(a_.split(",")[0].split("/")[-1])
WHITE, BROWNF, REDF, GREENF = (0.94, 0.94, 0.93), (0.33, 0.21, 0.13), (0.50, 0.18, 0.12), (0.14, 0.33, 0.22)
ROW = dict(axes=3, ww=1.5, wh=1.45, g0=1.35, door=0.72, plinth=(1.0, (0.55, 0.53, 0.50)), frame=WHITE, mull=1)
HOUSE = {
 "121": dict(wall=[242, 204, 184], roof=[196, 90, 64], axes=None, ww=1.7, wh=1.45, g0=1.15, mull=2, frame=WHITE, plinth=(1.0, (0.36, 0.27, 0.24)),
             door=[0.25, 0.75], door_col=(0.45, 0.25, 0.15), portal=(0.80, 0.72, 0.56),
             strips=[(0.25, 1.9, (0.77, 0.43, 0.35)), (0.75, 1.9, (0.77, 0.43, 0.35)), (0.5, 2.6, (0.84, 0.71, 0.58))], pipes=(0.92, 0.92, 0.92)),
 "111": dict(ROW, wall=[150, 136, 116], roof=[176, 80, 60]),
 "109a": dict(ROW, wall=[212, 224, 200], roof=[208, 76, 56], plinth=(1.6, "kamen"), door=0.85, door_col=(0.30, 0.20, 0.14), surround=(0.36, 0.26, 0.20), fence_style="kamen_cervena"),
 "109": dict(ROW, wall=[232, 140, 82], roof=[198, 84, 60], plinth=(0.9, (0.45, 0.47, 0.42)), door=0.25),
 "107": dict(ROW, wall=[236, 202, 98], roof=[164, 92, 70], ww=2.2, mull=3, door=0.55, plinth=(1.1, (0.74, 0.70, 0.62))),
 "105": dict(ROW, wall=[224, 170, 118], roof=[196, 88, 62], frame=BROWNF, door=0.5, surround=(0.94, 0.86, 0.68), plinth=(0.9, (0.72, 0.42, 0.30))),
 "103": dict(ROW, wall=[150, 146, 134], roof=[190, 84, 60], frame=BROWNF, door=0.3, plinth=(1.0, (0.42, 0.41, 0.38)), surround=None),
 "101": dict(ROW, wall=[234, 234, 230], roof=[186, 86, 62], door=0.55, plinth=(0.9, (0.62, 0.62, 0.60))),
 "99":  dict(ROW, wall=[176, 120, 90], roof=[180, 84, 62], frame=REDF, door=0.45, plinth=(0.8, (0.45, 0.40, 0.36))),
 "150": dict(wall=[242, 208, 190], roof=[196, 90, 64], axes=None, ww=1.6, wh=1.45, g0=1.15, mull=2, frame=WHITE, plinth=(0.9, (0.36, 0.25, 0.25)),
             door=[0.5], door_col=(0.45, 0.25, 0.15), portal=(0.80, 0.72, 0.56), strips=[(0.5, 1.9, (0.80, 0.44, 0.38))], pipes=(0.92, 0.92, 0.92)),
 "148": dict(wall=[236, 206, 160], roof=[198, 92, 64], axes=None, ww=1.6, wh=1.45, g0=1.1, mull=2, frame=WHITE, plinth=(0.9, (0.46, 0.38, 0.32)),
             door=[0.55], door_col=(0.50, 0.30, 0.18), portal=(0.84, 0.74, 0.58), pipes=(0.92, 0.92, 0.92)),
 "146": dict(ROW, wall=[168, 160, 122], roof=[192, 88, 62], frame=GREENF, shutters=GREENF, door=0.6, plinth=(0.8, (0.40, 0.40, 0.36)), pipes=(0.30, 0.50, 0.42)),
}
for k_, fr_ in zip(["144", "142", "140", "138", "136", "134", "132", "130", "128", "152", "154"],
                   [REDF, WHITE, BROWNF, REDF, WHITE, REDF, WHITE, BROWNF, WHITE, WHITE, WHITE]):
    wv_ = {"144": [244, 240, 230], "142": [236, 228, 208], "140": [246, 244, 238], "138": [238, 232, 216], "136": [240, 226, 200], "134": [244, 240, 232],
           "132": [236, 224, 204], "130": [242, 238, 226], "128": [234, 230, 222]}.get(k_, [242, 238, 228])
    HOUSE[k_] = dict(ROW, wall=wv_, roof=[200, 92, 64], frame=fr_, dormers=2 if k_ in ("144", "140", "136", "132", "128") else 1, door=0.68,
                     plinth=(0.9, (0.50, 0.48, 0.45)), door_col=(0.42, 0.24, 0.14) if fr_ != WHITE else (0.30, 0.20, 0.13), pipes=(0.55, 0.36, 0.24))
HOUSE["119"] = HOUSE["121"]
HOUSE["128"]["nastavba"] = True
for k_ in ("121", "150", "148"): HOUSE[k_].update(garden="hedge")
for k_ in ("146", "144", "142", "140", "138", "136", "134", "132", "130", "128", "111", "109a", "109", "107", "105", "103", "101", "99"): HOUSE[k_]["garden"] = "shrubs"
for k_ in ("109", "107", "105", "103", "101", "99"): HOUSE[k_]["fence_style"] = "zelena"
# opposite side after the winter photos (2019/2020; buildings unchanged since): 144 white with garage, 142 salmon with garage,
# 140 beige with bay windows and red-brown frames
HOUSE["144"].update(wall=[244, 242, 236], frame=WHITE, garage=0.3, door_col=(0.55, 0.32, 0.18))
HOUSE["142"].update(wall=[240, 198, 172], frame=BROWNF, garage=0.25, door_col=(0.30, 0.22, 0.16))
HOUSE["140"].update(wall=[226, 214, 192], frame=REDF)
def spec_of(bi):
    if bi >= len(ibo_ids): return None
    for nr in IBO_NR.get(ibo_ids[bi], []):
        if nr in HOUSE: return HOUSE[nr]
    return None
SPECIAL_IBO = {19123914: "113", 19123957: "117"}

SPECIAL = {}
for _bi, _ib in enumerate(ibo_ids):
    if _ib == 19123914: SPECIAL[_bi] = dict(name='113', wall=[236, 224, 178], roof=[190, 80, 60])
    if _ib == 19123957: SPECIAL[_bi] = dict(name='117', wall=[160, 163, 144], roof=[186, 84, 62])
print('special', SPECIAL.keys())
SPECIAL_DONE = set()
if os.environ.get("DOMY"):               # building parts for odhad_okoli.py, nothing else is built
    _q = lambda L: [(np.asarray(m.vertices), np.asarray(m.faces), None) for m in L]
    pickle.dump(dict(near=_q(near_parts), far=_q(far_parts), M=M, X0=X0, Z0=Z0, u=u, v=v, Y0=Y0), open(os.environ["DOMY"], "wb")); raise SystemExit
ODHAD = json.load(open(os.path.join(W, "geodata/odhad_okoli.json"))); BARVY = dvory.Barvy(ODHAD); PLECH = {}
import sousede
def recolour(col, n, bi, T):
    rng = np.random.default_rng(1000 + bi); c = col.astype(float).copy()
    wcol = BARVY.fasada(TAG, bi)                                                        # estimate from the owner's 3D capture, walls of the street row by hand
    if TAG == 'near' and bi in SPECIAL: wcol = np.array(sousede.BARVA[SPECIAL[bi]["name"]]) * 255
    elif TAG == 'near' and (spec_of(bi) is HOUSE['111'] or (26 < T[:, :, 0].min() < 27 and T[:, :, 0].max() < 30 and 0 < T[:, :, 2].min() < 3)): wcol = np.array(sousede.BARVA['111']) * 255
    elif TAG == 'near' and spec_of(bi): wcol = np.array(spec_of(bi)['wall'], float)
    wall = np.abs(n[:, 1]) < 0.3; c[wall, :, :3] = wcol
    _rd = rada.patri(T[:, :, 0].mean(), T[:, :, 2].mean()) if TAG == 'near' else None
    if _rd:
        c[wall, :, :3] = np.array(sousede.BARVA[_rd]) * 255; _vk = rada.DUM[_rd].get("vikyr")
        if _vk: c[wall & (T[:, :, 1].mean(1) > 9.0) & (np.ptp(T[:, :, 1], axis=1) < 3.2) & (T[:, :, 2].mean(1) > -30), :, :3] = np.array(_vk) * 255
    PLECH[bi] = np.zeros(len(n), bool)
    if (~wall).any(): _c, PLECH[bi][~wall] = BARVY.strecha(TAG, bi, T[~wall], n[~wall] * np.where(n[~wall, 1:2] < 0, -1, 1)); c[~wall, :, :3] = _c[:, None]
    return np.clip(c, 0, 255).astype(np.uint8)
def bld_textured(parts, tag, detail):
    global TAG; TAG = tag
    groups = {}
    for bi, mesh in enumerate(parts):
        V = mesh.vertices; F = mesh.faces; col = mesh.visual.vertex_colors
        T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-9
        n[ok] /= ln[ok, None]; ybase = V[:, 1].min()
        colF = recolour(col[F], n, bi, T)
        wall = np.abs(n[:, 1]) < 0.3
        # coplanar wall groups
        key = np.round(np.column_stack([n[:, 0] * 10, n[:, 2] * 10, (T[:, 0] * n).sum(1) / 0.3]))
        _c = T.mean(1); _far = ~(detail & (_c[:, 0] > XS0) & (_c[:, 0] < XS1 + 10) & (_c[:, 2] > -40) & (_c[:, 2] < 15))       # outside Jugoslavska: both windings of one wall belong together
        _s = np.where(np.abs(n[:, 0]) > 0.35, np.sign(n[:, 0]), np.sign(n[:, 2])); _s[_s == 0] = 1; _n2 = n * _s[:, None]
        _d2 = (T[:, 0] * _n2).sum(1); _cl = []                                     # planes matched with a tolerance (rounding used to tear walls apart)
        for _i in np.nonzero(_far & wall & ok)[0]:
            for _q, (_nn, _dd) in enumerate(_cl):
                if _nn @ _n2[_i] > 0.998 and abs(_dd - _d2[_i]) < 0.2: break
            else: _q = len(_cl); _cl.append((_n2[_i], _d2[_i]))
            key[_i] = (1e6 + _q, 0, 0)
        for fi in range(len(F)):
            if not ok[fi]: continue
            p = T[fi]; c = col[F[fi]]
            if wall[fi]:
                t = np.array([-n[fi, 2], 0, n[fi, 0]]); t /= np.linalg.norm(t) + 1e-12
                k = (bi, *key[fi]); groups.setdefault(k, []).append(fi)
            continue
        for k, fl in [(k, f) for k, f in groups.items() if k[0] == bi]:
            fl = np.array(fl); n0 = n[fl[0]].copy()
            cpart = parts[bi].vertices.mean(0); cw = T[fl].reshape(-1, 3).mean(0)
            if (cw - cpart)[[0, 2]] @ n0[[0, 2]] < 0: n0 = -n0            # some LOD2 parts have inward-facing walls
            t = np.array([-n0[2], 0, n0[0]]); t /= np.linalg.norm(t)
            s = T[fl] @ t; smin, smax = s.min(), s.max(); L = max(smax - smin, 0.5)
            rep = max(1, round(L / 3.0)); uu = (s - smin) / L * rep
            vv = (T[fl][:, :, 1] - ybase) / 3.0
            ctr = T[fl].reshape(-1, 3).mean(0)
            street = detail and XS0 < ctr[0] < XS1 and abs(n0[2]) > 0.9 and (
                (n0[2] < 0 and -3.5 < ctr[2] < 4.5) or (n0[2] > 0 and -31.5 < ctr[2] < -18.5))
            H = T[fl][:, :, 1].max() - ybase
            side = detail and abs(n0[0]) > 0.9 and -40 < ctr[2] < 15 and XS0 < ctr[0] < XS1 + 10   # gable/party walls of the street rows: no painted windows
            mat = "fasada_plna"; okn = not (street and H > 3)                   # windows are geometry, the plaster has none painted
            if okn and L > 1.2 and abs(n0[1]) < 0.15: NWIN[0] += veci.okna(VECI, not side, T[fl], _out(ctr, n0), t, smin, L, ybase, _VRNG, _hidden, ODHAD["okna_domu"][tag].get(str(bi)), bool(side))
            gy0, gy1 = T[fl][:, :, 1].min(), T[fl][:, :, 1].max()
            if detail and abs(n0[2]) > 0.9 and XS0 < ctr[0] < XS1 and bi not in SPECIAL and gy0 > ybase + 4.0 and L > 0.9 and gy1 - gy0 > 0.9 and (
                    (n0[2] < 0 and -6 < ctr[2] < 8) or (n0[2] > 0 and -36 < ctr[2] < -18.5)):          # LOD2 dormer front: give it a window
                o_ = T[fl].reshape(-1, 3)[0].copy(); o_ = o_ - t * (o_ @ t); o_[1] = 0
                sp_ = spec_of(bi) or {}; _rd = tag == "near" and rada.patri(ctr[0], ctr[2])
                _iv = []                                                       # two dormers in one plane: each gets its own window
                for _a, _b in sorted((q_.min(), q_.max()) for q_ in s):
                    if _iv and _a < _iv[-1][1] + 0.05: _iv[-1][1] = max(_iv[-1][1], _b)
                    else: _iv.append([_a, _b])
                for _a, _b in _iv:
                    if _b - _a < 0.8: continue
                    _in = (s.min(1) > _a - 0.01) & (s.max(1) < _b + 0.01); _y0, _y1 = T[fl][_in][:, :, 1].min(), T[fl][_in][:, :, 1].max()
                    wc_ = (_a + _b) / 2; ww_ = min(_b - _a - (0.3 if _rd else 0.5), 1.6 if _rd else 1.3)
                    win(o_, t, n0, wc_ - ww_ / 2, wc_ + ww_ / 2, max(_y0 + 0.3, _y1 - 1.5), _y1 - 0.2, ram=col_mat(WHITE if _rd else sp_.get("frame", WHITE)), mull=1 if ww_ > 0.8 else 0, sill=True, surround=False)
            _nr = None                                                     # houses 111, 113, 117: real openings cut into the street wall (sousede.py)
            if not okn and n0[2] < 0 and tag == "near":
                if bi in SPECIAL and bi not in SPECIAL_DONE and L > 5: _nr = SPECIAL[bi]["name"]
                elif 16 < ctr[0] < 26 and L > 8 and "111" in IBO_NR.get(ibo_ids[bi] if bi < len(ibo_ids) else 0, []): _nr = "111"
                elif 27 < ctr[0] < 28.6 and 1.5 < ctr[2] < 3.5 and L > 2: _nr = "111p"
            if not okn and tag == "near" and _nr is None and L > 1 and gy0 < 3: _nr = rada.najdi(None, n0[2], ctr[0], ctr[2], L); _nr = None if _nr in RADA_DONE else _nr
            if _nr:
                SPECIAL_DONE.add(bi); RADA_DONE.add(_nr); _o = T[fl].reshape(-1, 3)[0].copy(); _o = _o - t * (_o @ t); _o[1] = 0; _o = _o + n0 * ((T[fl].reshape(-1, 3)[0] - _o) @ n0); print("soused", _nr, _o.round(3), round(smin, 2), round(smax, 2), round(gy1, 2))
                _T = sousede.otvory(_nr, T[fl], _o, t, n0, rada.diry(_nr) if _nr in rada.DUM else None); _uv = lambda q: np.stack([(q @ t) / 3.0, q[:, :, 1] / 3.0], -1); _wc = lambda q, c: np.tile(np.r_[np.array(c) * 255, 255].round().astype(np.uint8), (len(q), 3, 1))
                yield mat, _T, _uv(_T), _wc(_T, sousede.BARVA[_nr if _nr in rada.DUM else _nr[:3]])
                _D = sousede.Dum(_nr, _o, t, n0, globals())
                if _nr in rada.DUM: rada_detail(T[fl], n0, t, parts[bi], _nr, _D)
                else: special_detail(bi, T[fl], n0, t, parts[bi], _nr, _D)
                if getattr(_D, "strecha", None) is not None:
                    _q = _D.strecha; _i = np.nonzero((n[:, 1] > 0.3) & (n[:, 1] < 0.95) & (n[:, 2] * n0[2] > 0.2))[0]
                    if len(_i): yield "strecha_tasky", _q, np.stack([_q[:, :, 0] / 2.0, _q[:, :, 2] / 1.8], -1), np.repeat(colF[_i[:1]][:, :1], len(_q), 0).repeat(3, 1)
                for _q, _c in _D.om: yield mat, _q, np.stack([(_q @ t + _q @ n0) / 3.0, _q[:, :, 1] / 3.0], -1), _wc(_q, _c)
                continue
            yield mat, T[fl], np.stack([uu, vv], -1), colF[fl]
            if not okn:
                if bi not in SPECIAL and L > 2.5 and not (tag == 'near' and rada.patri(parts[bi].vertices[:, 0].mean(), parts[bi].vertices[:, 2].mean())):
                    facade_detail(T[fl], n0, t, smin, smax, ybase, bi, ctr, parts[bi])
        rf = ~wall & ok
        if tag == 'near' and (bi in SPECIAL or spec_of(bi) is HOUSE['111']): rf &= ~((np.abs(n[:, 1]) > 0.95) & (T[:, :, 1].max(1) < ybase + 0.3))
        for fi in np.where(rf)[0]:
            pass
        idx = np.where(rf)[0]
        if len(idx):
            Tr = T[idx]; nr_ = n[idx]
            flat = PLECH[bi][idx]
            if flat.any():
                Tf = Tr[flat]; yield "strecha_plocha", Tf, np.stack([Tf[:, :, 0] / 3.0, Tf[:, :, 2] / 3.0], -1), colF[idx[flat]]
            sl = ~flat
            if sl.any():
                Ts = Tr[sl]; ns = nr_[sl]
                th = np.stack([-ns[:, 2], np.zeros(len(ns)), ns[:, 0]], 1); th /= np.linalg.norm(th, axis=1)[:, None] + 1e-12
                dn = np.cross(th, ns)                       # along slope
                uu = np.einsum("tkj,tj->tk", Ts, th) / 2.0; vv = np.einsum("tkj,tj->tk", Ts, dn) / 2.0
                yield "strecha_tasky", Ts, np.stack([uu, vv], -1), colF[idx[sl]]
        if detail and len(idx):
            chimneys(V, bi)
_FEAT = json.load(open(os.path.join(W, "dmp/feat.json")))
CHIMNEYS = [o for o in _FEAT if 0.25 <= o["A"] <= 3.0 and max(o["dx"], o["dz"]) <= 2.6 and min(o["dx"], o["dz"]) >= 0.3 and o["rough"] < 0.8 and o["hmax"] >= 0.6]
print("DMP 2025 chimneys:", len(CHIMNEYS))
def chimneys(V, bi):
    """chimneys at the positions and heights measured in the Brno surface model DMP 2025 (0.25 m)"""
    if bi >= len(ibo_ids): return
    for o in CHIMNEYS:
        if o["ib"] != ibo_ids[bi]: continue
        _r = rada.patri(o["x"], o["z"])                                        # opposite row: on the street slope the laser saw dormers, real chimneys stand at the ridge (photos)
        if _r and rada.DUM[_r]["strana"] < 0 and o["z"] > -24.63 - 0.0177 * (o["x"] - 1.72) - 3.6: continue
        hx = float(np.clip(o["dx"] / 2 - 0.12, 0.22, 0.6)); hz = float(np.clip(o["dz"] / 2 - 0.12, 0.22, 0.6))
        top = o["top_raw"] - 0.1; c = np.array([o["x"], 0, o["z"]]); ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
        dadd("komin", obox(c, ex, ez, -hx, hx, top - o["hmax"] - 0.6, top, -hz, hz))
        dadd("komin_hlava", obox(c, ex, ez, -hx - 0.06, hx + 0.06, top, top + 0.1, -hz - 0.06, hz + 0.06))
def abox(o, A, B, C):
    """box o + a*A + b*B + c*C for a,b,c in [0,1]"""
    P = np.array([o + a * A + b * B + c * C for a in (0, 1) for b in (0, 1) for c in (0, 1)])
    F = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    return P, F
def roof_at(mesh, x, z):
    """height and normal of the LOD2 roof above (x, z), or None"""
    T = mesh.vertices[mesh.faces]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    best = None
    for i in np.where(n[:, 1] > 0.2)[0]:
        a, b, c = T[i][:, [0, 2]]; v0, v1, v2 = b - a, c - a, np.array([x, z]) - a
        d = v0[0] * v1[1] - v0[1] * v1[0]
        if abs(d) < 1e-12: continue
        l1 = (v2[0] * v1[1] - v2[1] * v1[0]) / d; l2 = (v0[0] * v2[1] - v0[1] * v2[0]) / d
        if l1 >= -1e-6 and l2 >= -1e-6 and l1 + l2 <= 1 + 1e-6:
            y = T[i][0, 1] + l1 * (T[i][1, 1] - T[i][0, 1]) + l2 * (T[i][2, 1] - T[i][0, 1])
            if best is None or y > best[0]: best = (y, n[i])
    return best
_WRNG = np.random.default_rng(4242)
def win(o, t, n0, a, b, y0, y1, ram="okno_ram", mull=1, sill=True, surround=True):
    """window after the Street View look: recessed white frame + sashes, glass, interior with curtains / blinds"""
    R = 0.075                                                    # glass plane in front of the wall (wall faces are solid)
    dadd("okno_interier", obox(o, t, n0, a, b, y0, y1, 0.0, 0.036))
    st = _WRNG.integers(0, 5); w_ = b - a; h_ = y1 - y0
    if st in (1, 2):                                             # sheer curtains with folds
        cov = 1.0 if st == 1 else 0.33
        for side in ((a, a + w_ * cov),) if st == 1 else ((a, a + w_ * cov), (b - w_ * cov, b)):
            xs_ = np.arange(side[0], side[1] - 1e-3, 0.06)
            for k, xx in enumerate(xs_):
                dd = 0.042 + 0.008 * (k % 2)
                dadd("okno_zaclona", obox(o, t, n0, xx, min(xx + 0.06, side[1]), y0 + 0.02, y1 - 0.02, dd, dd + 0.003))
    elif st == 3:                                                # half-lowered blind
        yb_ = y1 - h_ * _WRNG.uniform(0.25, 0.6)
        dadd("okno_zaluzie", obox(o, t, n0, a + 0.03, b - 0.03, yb_, y1 - 0.02, 0.045, 0.049))
        for yy in np.arange(yb_, y1 - 0.03, 0.05): dadd("okno_zaluzie2", obox(o, t, n0, a + 0.03, b - 0.03, yy, yy + 0.008, 0.049, 0.052))
    dadd("okno_sklo", obox(o, t, n0, a + 0.02, b - 0.02, y0 + 0.02, y1 - 0.02, R, R + 0.004))
    F_ = 0.06; d0, d1 = 0.0, R + 0.03
    fr = [(a, a + F_, y0, y1), (b - F_, b, y0, y1), (a, b, y0, y0 + F_), (a, b, y1 - F_, y1)]
    cuts = [a + (b - a) * k / (mull + 1) for k in range(1, mull + 1)]
    for m_ in cuts: fr.append((m_ - 0.04, m_ + 0.04, y0, y1))
    for (p, q, r_, s_) in fr: dadd(ram, obox(o, t, n0, p, q, r_, s_, d0, d1))
    # sashes (inner profile, slightly proud of the glass) + handles; tall windows get a transom
    edges = [a + F_] + [m_ + 0.04 for m_ in cuts]; ends = [m_ - 0.04 for m_ in cuts] + [b - F_]
    trans = h_ > 1.7
    yt_ = y1 - F_ - (0.45 if trans else 0)
    if trans: dadd(ram, obox(o, t, n0, a, b, yt_ - 0.035, yt_ + 0.035, d0, d1))
    for p, q in zip(edges, ends):
        for (yy0, yy1) in ([(y0 + F_, yt_ - 0.035), (yt_ + 0.035, y1 - F_)] if trans else [(y0 + F_, y1 - F_)]):
            for (pp, qq, rr, ss) in ((p, p + 0.045, yy0, yy1), (q - 0.045, q, yy0, yy1), (p, q, yy0, yy0 + 0.045), (p, q, yy1 - 0.045, yy1)):
                dadd(ram, obox(o, t, n0, pp, qq, rr, ss, R - 0.01, R + 0.022))
        hx = q - 0.03 if (q - p) > 0.25 else (p + q) / 2
        hy = y0 + F_ + (yt_ - y0 - F_) * 0.5
        dadd("okno_klika", obox(o, t, n0, hx - 0.008, hx + 0.008, hy - 0.06, hy + 0.01, R + 0.022, R + 0.045))
    if sill:
        dadd("parapet", obox(o, t, n0, a - 0.05, b + 0.05, y0 - 0.035, y0, 0.0, R + 0.17))
        dadd("parapet", obox(o, t, n0, a - 0.05, b + 0.05, y0 - 0.06, y0 - 0.035, R + 0.14, R + 0.17))
    if surround:
        S = 0.10; Dp = R + 0.07                                  # plaster reveals: window reads as recessed
        dadd("ostenie", obox(o, t, n0, a - S, b + S, y1, y1 + S, 0, Dp))
        dadd("ostenie", obox(o, t, n0, a - S, a, y0 - 0.06, y1, 0, Dp)); dadd("ostenie", obox(o, t, n0, b, b + S, y0 - 0.06, y1, 0, Dp))
def stone_wall(o, t, n0, a, b, y0, y1, d=0.06, seed=0):
    """random rubble stones (Street View: dark grey quarry stone with light joints) on a wall strip"""
    from shapely.geometry import MultiPoint, box as sbox
    from shapely.ops import voronoi_diagram
    rg = np.random.default_rng(seed)
    n = max(int((b - a) * (y1 - y0) / 0.045), 4)
    pts = np.c_[rg.uniform(a, b, n), rg.uniform(y0, y1, n)]
    rect = sbox(a, y0, b, y1)
    dadd("kamen_spara", obox(o, t, n0, a, b, y0, y1, 0, d * 0.5))
    for cell in voronoi_diagram(MultiPoint([tuple(p) for p in pts]), envelope=rect.buffer(1)).geoms:
        c = cell.intersection(rect).buffer(-0.012, join_style=1)
        if c.is_empty or c.geom_type != "Polygon" or c.area < 0.002: continue
        c = c.simplify(0.01)
        P2 = np.array(c.exterior.coords[:-1]); m = len(P2)
        dz = d * rg.uniform(0.75, 1.15); ctr = P2.mean(0)
        top = [o + t * u + np.array([0, v, 0]) + n0 * dz for u, v in ctr + (P2 - ctr) * 0.86]
        base = [o + t * u + np.array([0, v, 0]) + n0 * (d * 0.4) for u, v in P2]
        V = np.array(top + base + [o + t * ctr[0] + np.array([0, ctr[1], 0]) + n0 * (dz + 0.008)])
        F = [[2 * m, i, (i + 1) % m] for i in range(m)]
        for i in range(m):
            j = (i + 1) % m; F += [[i, m + i, m + j], [i, m + j, j]]
        dadd("kamen%d" % rg.integers(1, 5), (V, np.array(F)))
def gable_dormer(mesh, o, t, n0, sc, w, wallc, roofc, framec):
    up = np.array([0, 1.0, 0]); p = o + t * sc - n0 * 0.9
    r_ = roof_at(mesh, p[0], p[2])
    if r_ is None: return
    yb = r_[0] - 0.05; yc = yb + 1.45; yr = yc + 0.65
    depth = 0.5
    for k in range(1, 60):
        q = p - n0 * (0.1 * k); rr = roof_at(mesh, q[0], q[2])
        if rr is None or rr[0] > yr: depth = 0.1 * k; break
    A = p - t * (w / 2); A[1] = yb
    dadd(col_mat(wallc), abox(A, t * w, up * (yc - yb), -n0 * depth))
    ov = 0.15
    for sgn in (-1, 1):
        e0 = p + t * sgn * (w / 2 + ov); e0[1] = yc - 0.1
        r0 = p.copy(); r0[1] = yr
        P = np.array([e0 + n0 * ov, r0 + n0 * ov, r0 - n0 * depth, e0 - n0 * depth])
        dadd(col_mat(roofc), (np.vstack([P, P + up * 0.06]), np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]])))
    g0p, g1p, g2p = p + t * (w / 2), p - t * (w / 2), p.copy()
    g0p[1] = g1p[1] = yc; g2p[1] = yr
    dadd(col_mat(wallc), (np.array([g0p, g1p, g2p]) + n0 * 0.001, np.array([[0, 1, 2], [0, 2, 1]])))
    win(p * np.array([1, 0, 1]) - t * ((p * np.array([1, 0, 1])) @ t), t, n0, sc - 0.4, sc + 0.4, yb + 0.35, yc - 0.15, ram=col_mat(framec), mull=1, sill=False, surround=False)

def facade_detail(Tw, n0, t, smin, smax, ybase, bi, ctr, mesh=None):
    o = Tw.reshape(-1, 3)[0].copy(); o = o - t * (o @ t); o[1] = 0
    d_w = (Tw.reshape(-1, 3)[0] - o) @ n0; o = o + n0 * d_w
    ytop = Tw[:, :, 1].max(); L = smax - smin; rng = np.random.default_rng(bi * 7 + int(L * 10))
    sp = spec_of(bi) or {}
    G = float(np.interp(ctr[0], xs, s_out1 if n0[2] < 0 else s_out2)); G = max(G, ybase) if ybase > G - 1.5 else G
    if n0[2] > 0:
        G = float(ground_model(ctr[0] + n0[0] * 1.0, ctr[2] + n0[2] * 1.0)) + 0.03
    ww = sp.get("ww", rng.choice([1.2, 1.4, 1.6])); wh = sp.get("wh", 1.45); mull = sp.get("mull", 1)
    frame = col_mat(sp.get("frame", WHITE)); g0 = G + sp.get("g0", rng.choice([0.9, 1.2])); fh = 3.0
    axes = sp.get("axes", None)
    if axes: ncol = axes if L > 5.5 else max(1, axes - 1); pitch = (L - 0.6) / ncol
    else: pitch = max(ww + 1.2, 2.7); ncol = max(1, int((L - 0.8) // pitch))
    s0 = smin + (L - ncol * pitch) / 2 + pitch / 2
    nfl = max(1, int((ytop - 0.45 - g0 - wh) // fh) + 1)
    pos = lambda f: smax - f * L                                   # fraction measured from the left as seen from the street
    doors = sp.get("door", 0.5 if L > 5 else None); doors = doors if isinstance(doors, list) else ([doors] if doors is not None else [])
    door_s = [pos(f) for f in doors]
    if n0[2] > 0 and sp.get("dormers"):
        dx_ = [(x_ - o[0]) / t[0] for x_ in OPP_DOORS]
        dx_ = [d for d in dx_ if smin + 0.8 < d < smax - 0.8]
        if dx_: door_s = dx_
    door_cols = set(int(np.argmin([abs(s0 + c * pitch - ds) for c in range(ncol)])) for ds in door_s)
    ph, pc = sp.get("plinth", (0.9, (0.42, 0.38, 0.34)))
    dadd("kamen" if pc == "kamen" else col_mat(pc), obox(o, t, n0, smin, smax, G - 0.4, G + ph, 0, 0.04))
    dadd("rimsa_det", obox(o, t, n0, smin, smax, ytop - 0.2, ytop - 0.02, 0, 0.3))
    for (f, w_, c_) in sp.get("strips", []):
        dadd(col_mat(c_), obox(o, t, n0, pos(f) - w_ / 2, pos(f) + w_ / 2, G + ph, ytop - 0.2, 0, 0.012))
    if sp.get("pipes"):
        for ss in (smin + 0.25, smax - 0.25):
            dadd(col_mat(sp["pipes"]), cyl(o + t * ss + n0 * 0.12 + np.array([0, ytop, 0]), o + t * ss + n0 * 0.12 + np.array([0, G, 0]), 0.05, 8))
    surround = sp.get("surround", (0.95, 0.94, 0.90))
    if n0[2] > 0:
        for ds in door_s:
            px = (o + t * ds)[0]; zf = (o + n0 * 0.05)[2]; zs = np.linspace(zf + 0.3 * n0[2] + 0.6, -21.4, 8)
            ys_ = [float(ground_model(px, zz)) + 0.12 for zz in zs]
            V_, F_ = [], []
            for i_, (zz, yy) in enumerate(zip(zs, ys_)):
                V_ += [[px - 0.6, yy, zz], [px + 0.6, yy, zz]]
                if i_: F_ += [[2 * i_ - 2, 2 * i_, 2 * i_ - 1], [2 * i_ - 1, 2 * i_, 2 * i_ + 1]]
            V_ = np.array(V_); F_ = np.array(F_); dadd("chodnik_det", (V_, np.vstack([F_, F_[:, ::-1]])))
    if n0[2] < 0 and abs(-5.3 - o[2]) > 1.0:
        for ds in door_s:
            px = (o + t * ds)[0]; yp = float(np.interp(px, xs, s_out1)) + 0.014; d1_ = abs(-5.3 - o[2])
            P = np.array([o + t * (ds - 0.7) + n0 * 0.2, o + t * (ds + 0.7) + n0 * 0.2, o + t * (ds + 0.7) + n0 * d1_, o + t * (ds - 0.7) + n0 * d1_]); P[:, 1] = yp
            dadd("chodnik_det", (P, np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]])))
    for ds in door_s:
        dw = 1.15 if sp.get("portal") else 1.0; yd = G + max(0.0, sp.get("g0", 1.0) - 1.0)
        dadd(col_mat(sp.get("door_col", (0.40, 0.25, 0.15))), obox(o, t, n0, ds - dw / 2, ds + dw / 2, yd, yd + 2.25, -0.06, 0.02))
        if sp.get("portal"):
            for (a, b, y0, y1) in ((ds - dw / 2 - 0.3, ds - dw / 2, G, yd + 2.55), (ds + dw / 2, ds + dw / 2 + 0.3, G, yd + 2.55), (ds - dw / 2 - 0.3, ds + dw / 2 + 0.3, yd + 2.25, yd + 2.55)):
                dadd(col_mat(sp["portal"]), obox(o, t, n0, a, b, y0, y1, 0, 0.06))
        dadd("rimsa_det", obox(o, t, n0, ds - 1.0, ds + 1.0, yd + 2.6, yd + 2.72, 0, 1.0))
        nst = int(round((yd - G) / 0.18))
        for k in range(nst): dadd("schody", obox(o, t, n0, ds - 0.65, ds + 0.65, G - 0.05, yd - 0.18 * k, 0, 0.3 + 0.3 * k))
    for fl in range(nfl):
        y0 = g0 + fl * fh; y1 = y0 + wh
        if y1 > ytop - 0.3: continue
        if fl > 0 and sp.get("bands", True) and not sp.get("strips"): dadd("rimsa_det", obox(o, t, n0, smin, smax, y0 - 0.5, y0 - 0.42, 0, 0.04))
        for cI in range(ncol):
            sc_ = s0 + cI * pitch
            if cI in door_cols and fl == 0: continue
            w_ = ww if not (cI in door_cols) else min(ww, 0.9)
            if cI in door_cols and sp.get("strips"): y0s = y0 + fh * 0.5 - 0.5; y1s = y0s + 1.2       # stair landing windows
            else: y0s, y1s = y0, y1
            if any(abs(sc_ - ds) < 1.2 for ds in door_s) and fl == 0: continue
            win(o, t, n0, sc_ - w_ / 2, sc_ + w_ / 2, y0s, y1s, ram=frame, mull=mull if w_ > 1.0 else 0, surround=surround is not None)
            if sp.get("shutters"):
                for sg in (-1, 1): dadd(col_mat(sp["shutters"]), obox(o, t, n0, sc_ + sg * (w_ / 2 + 0.05) - 0.25, sc_ + sg * (w_ / 2 + 0.05) + 0.25, y0s, y1s, 0.01, 0.045))
    fs = sp.get("fence_style"); dzf = abs(-5.3 - o[2]) if n0[2] < 0 else 0
    if fs and dzf > 0.5:
        d0 = dzf - 0.35; d1 = dzf - 0.05                                  # fence on the sidewalk edge
        gate_s = [ds for ds in door_s]
        if fs == "kamen_cervena":                                         # 109a: rubble-stone wall, stone piers, red bar fence + red gates
            RED = col_mat((0.66, 0.20, 0.14)); piers = list(np.arange(smin + 0.15, smax, 2.6)) + [smax - 0.25]
            for ds in gate_s: piers += [ds - 0.75, ds + 0.45]
            piers = sorted(piers)
            stone_wall(o + n0 * d0, t, n0, smin, smax, G - 0.1, G + 0.55, 0.06, bi * 3 + 1)
            dadd("kamen_spara", obox(o, t, n0, smin, smax, G - 0.1, G + 0.55, d0 - 0.1, d0 + 0.05))
            dadd("kamen", obox(o, t, n0, smin, smax, G + 0.55, G + 0.62, d0 - 0.12, d0 + 0.08))
            for pp in piers:
                stone_wall(o + n0 * (d0 + 0.18), t, n0, pp - 0.2, pp + 0.2, G - 0.1, G + 1.45, 0.05, int(pp * 10) + bi)
                dadd("kamen_spara", obox(o, t, n0, pp - 0.2, pp + 0.2, G - 0.1, G + 1.45, d0 - 0.18, d0 + 0.2))
                dadd("kamen", obox(o, t, n0, pp - 0.24, pp + 0.24, G + 1.45, G + 1.53, d0 - 0.22, d0 + 0.24))
            for a_, b_ in zip(piers[:-1], piers[1:]):
                gate = any(a_ < ds < b_ for ds in gate_s) and (b_ - a_) < 1.4
                yb_ = G + (0.0 if gate else 0.62)
                for yy in (yb_ + 0.05, G + 1.30): dadd(RED, obox(o, t, n0, a_ + 0.2, b_ - 0.2, yy, yy + 0.04, d0 - 0.02, d0 + 0.02))
                for ss in np.arange(a_ + 0.3, b_ - 0.25, 0.13): dadd(RED if not gate else RED, obox(o, t, n0, ss, ss + 0.022, yb_, G + 1.36, d0 - 0.011, d0 + 0.011))
                if gate: dadd(RED, obox(o, t, n0, a_ + 0.22, b_ - 0.22, G + 0.05, G + 0.55, d0 - 0.008, d0 + 0.008))
    if sp.get("garage") is not None and n0[2] > 0:                       # opposite side: garage door at the plinth + paved forecourt
        gs = pos(sp["garage"]); zf = o[2]
        dadd("garaz", obox(o, t, n0, gs - 1.2, gs + 1.2, G + 0.02, G + 1.28, -0.04, 0.03))
        dadd("rimsa_det", obox(o, t, n0, gs - 1.4, gs + 1.4, G + 1.3, G + 1.38, 0, 0.45))
        px0, px1 = (o + t * (gs - 1.5))[0], (o + t * (gs + 1.5))[0]
        zs_g = np.linspace(zf + 0.05, -21.3, 6); V_, F_ = [], []
        for i_, zz in enumerate(zs_g):
            yy = float(np.interp(i_, [0, len(zs_g) - 1], [G + 0.04, float(np.interp((px0 + px1) / 2, xs, s_out2)) + 0.02]))
            V_ += [[min(px0, px1), yy, zz], [max(px0, px1), yy, zz]]
            if i_: F_ += [[2 * i_ - 2, 2 * i_, 2 * i_ - 1], [2 * i_ - 1, 2 * i_, 2 * i_ + 1]]
        F_ = np.array(F_); dadd("chodnik_det", (np.array(V_), np.vstack([F_, F_[:, ::-1]])))
        for xx in (min(px0, px1) - 0.25, max(px0, px1)):                 # low sandstone-block side walls
            dadd("tvarnice", obox(np.array([xx, 0, -21.3]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0, 0.25, G - 0.3, G + 0.9, 0, abs(zf + 21.3)))
    if sp.get("fence"):
        dz = abs(-5.3 - o[2]) if n0[2] < 0 else 0
        if dz > 0.5:
            for ss in np.arange(smin + 0.1, smax, 2.0): dadd(col_mat(sp["fence"]), obox(o, t, n0, ss, ss + 0.05, G, G + 1.2, dz - 0.2, dz - 0.15))
            for yy in (G + 0.4, G + 1.15): dadd(col_mat(sp["fence"]), obox(o, t, n0, smin, smax, yy, yy + 0.05, dz - 0.2, dz - 0.15))
    # ---------- front gardens after the street photos: trimmed hedges along the sidewalk (apartment blocks),
    #            shrubs + columnar thujas behind the fences (terraced houses); gaps at paths, garages, drives ----------
    gmode = sp.get("garden")
    if gmode:
        dz_g = abs(-5.3 - o[2]) if n0[2] < 0 else abs(-21.25 - o[2])
        if dz_g > 1.6:
            rg_ = np.random.default_rng(bi * 13 + 5); ICO = trimesh.creation.icosphere(subdivisions=2)
            gaps = [(ds - 0.85, ds + 0.85) for ds in door_s]
            if sp.get("garage") is not None: gaps.append((pos(sp["garage"]) - 1.7, pos(sp["garage"]) + 1.7))
            def free(ss):
                px_ = (o + t * ss)[0]
                if any(a_ < ss < b_ for a_, b_ in gaps): return False
                if n0[2] < 0 and inr(np.array([px_]), DRIVE)[0]: return False
                if n0[2] > 0 and OPP_OPEN[0] < px_ < OPP_OPEN[1]: return False
                return True
            def blob(ss, dd, rx, ry, rz, mat, yoff=0.0):
                cp_ = o + t * ss + n0 * dd; cp_[1] = float(ground_model(cp_[0], cp_[2])) + ry * 0.9 + yoff
                sc_ = np.array([rx, ry, rz]) * (1 + rg_.uniform(-0.1, 0.1, (len(ICO.vertices), 1)))
                R_ = np.stack([t, [0, 1, 0], n0], 1)
                dadd(mat, ((ICO.vertices * sc_) @ R_.T + cp_, ICO.faces.copy()))
            hd = dz_g - (0.75 if n0[2] < 0 else 0.6)
            if gmode == "hedge":
                hh = sp.get("hedge_h", 0.55)
                for ss in np.arange(smin + 0.3, smax - 0.2, 0.55):
                    if free(ss): blob(ss + rg_.uniform(-0.05, 0.05), hd, 0.48, hh, 0.42, rg_.choice(["zivy_plot", "zivy_plot2"]))
                for k in range(max(1, int((smax - smin) / 9))):           # a few free-growing shrubs / conifers in the lawn
                    ss = rg_.uniform(smin + 1, smax - 1)
                    if free(ss): blob(ss, rg_.uniform(1.4, max(1.5, dz_g - 1.6)), 0.8, 0.9, 0.8, rg_.choice(["zivy_plot", "zivy_plot3"]))
            else:
                for ss in np.arange(smin + 0.6, smax - 0.4, 1.35):
                    if not free(ss) or rg_.random() < 0.3: continue
                    r_ = rg_.uniform(0.4, 0.75)
                    blob(ss + rg_.uniform(-0.3, 0.3), rg_.uniform(hd - 0.6, hd), r_, r_ * rg_.uniform(0.7, 1.0), r_, rg_.choice(["zivy_plot", "zivy_plot2", "zivy_plot3"]))
                for k in range(rg_.integers(1, 3)):                     # columnar thuja
                    ss = rg_.uniform(smin + 0.8, smax - 0.8)
                    if not free(ss): continue
                    h_ = rg_.uniform(1.4, 2.2)
                    blob(ss, rg_.uniform(1.0, max(1.1, hd - 0.4)), 0.42, h_, 0.42, "zivy_plot2")
    fs2 = sp.get("fence_style")
    if fs2 == "zelena" and n0[2] < 0:                                     # green welded-mesh panels on a low concrete base, gate at the path
        dz_f = abs(-5.3 - o[2])
        if dz_f > 0.8:
            d0 = dz_f - 0.2; GN = col_mat((0.16, 0.30, 0.20))
            for ss in np.arange(smin + 0.05, smax - 0.05, 2.5):
                s1_ = min(ss + 2.5, smax - 0.05); px_ = (o + t * (ss + s1_) / 2)[0]
                if inr(np.array([px_]), DRIVE)[0]: continue
                yb_ = float(street_y(px_, -5.2)) + 0.02
                dadd("plot_podhrab", obox(o, t, n0, ss, s1_, yb_ - 0.1, yb_ + 0.25, d0 - 0.08, d0 + 0.08))
                dadd(GN, obox(o, t, n0, ss, ss + 0.06, yb_ + 0.25, yb_ + 1.3, d0 - 0.03, d0 + 0.03))
                gate = any(ss < ds < s1_ for ds in door_s)
                for rr in np.arange(ss + 0.16, s1_ - 0.02, 0.2): dadd(GN, obox(o, t, n0, rr, rr + 0.012, yb_ + 0.27, yb_ + 1.25, d0 - 0.006, d0 + 0.006))
                for yy in np.arange(yb_ + 0.47, yb_ + 1.2, 0.2): dadd(GN, obox(o, t, n0, ss + 0.06, s1_, yy, yy + 0.01, d0 - 0.004, d0 + 0.004))
                for yy in (yb_ + 0.27, yb_ + 1.21): dadd(GN, obox(o, t, n0, ss + 0.06, s1_, yy, yy + 0.04, d0 - 0.015, d0 + 0.015))
    if sp.get("nastavba") and mesh is not None:
        TT_ = mesh.vertices; yr_ = 11.55 - 0.34; dep_ = float(np.ptp(TT_[:, 2])) - 0.4
        WN = col_mat((0.93, 0.93, 0.91))
        dadd(WN, obox(o, t, n0, smin, smax, ytop - 0.25, yr_ + 0.15, -dep_, 0.02))
        dadd("rimsa_det", obox(o, t, n0, smin - 0.05, smax + 0.05, yr_ + 0.15, yr_ + 0.32, -dep_ - 0.05, 0.12))
        dadd(col_mat((0.36, 0.37, 0.39)), obox(o, t, n0, smin + 0.1, smax - 0.1, yr_ + 0.32, yr_ + 0.34, -dep_ + 0.1, -0.05))
        nw_ = max(1, int((smax - smin) // 2.4))
        for k in range(nw_):
            sc_ = smin + (k + 0.5) * (smax - smin) / nw_
            win(o + n0 * 0.02, t, n0, sc_ - 0.8, sc_ + 0.8, ytop + 0.3, min(yr_ - 0.2, ytop + 2.3), ram=col_mat((0.25, 0.25, 0.27)), mull=1, surround=False)
    has_lod2_dormer = False
    if mesh is not None:
        TT = mesh.vertices[mesh.faces]; nn_ = np.cross(TT[:, 1] - TT[:, 0], TT[:, 2] - TT[:, 0]); nn_ /= np.linalg.norm(nn_, axis=1)[:, None] + 1e-12
        cy_ = TT[:, :, 1].mean(1); ar_ = np.linalg.norm(np.cross(TT[:, 1] - TT[:, 0], TT[:, 2] - TT[:, 0]), axis=1) / 2
        has_lod2_dormer = ar_[(np.abs(nn_[:, 1]) < 0.2) & (np.abs(nn_[:, 2]) > 0.6) & (cy_ > ytop + 0.4)].sum() > 0.5
    if False:
        nd = sp["dormers"]
        for k in range(nd):
            gable_dormer(mesh, o, t, n0, smin + L * (k + 1) / (nd + 1), 1.4, [v / 255 for v in sp["wall"]], [v / 255 * 0.72 for v in sp["roof"]], sp.get("frame", WHITE))


# ---------- neighbours 113 (+x, LOD2 part 36) and 117 (-x, part 6) after the user's street photos ----------
AUTA113 = []
RADA_DONE = set(); RADA_ZED = {}; DET_PRIMO = {}                                  # DET_PRIMO: details of the house walls, never shifted by the street alignment
def rada_detail(Tw, n0, t, mesh, nm_, D):
    o = D.o; xa, xb = Tw[:, :, 0].min(), Tw[:, :, 0].max(); ytop = Tw[:, :, 1].max(); xm = (xa + xb) / 2
    G = float(np.interp(xm, xs, s_out1)) if n0[2] < 0 else float(ground_model(xm, o[2] + 1.0)) + 0.03
    if n0[2] > 0 and rada.v_dvore(xm, xm + .1): G = 0.34
    _T = mesh.vertices[mesh.faces]; nn = np.cross(_T[:, 1] - _T[:, 0], _T[:, 2] - _T[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
    _e = _T[(nn[:, 1] > 0.3) & (nn[:, 2] * n0[2] > 0.2)].reshape(-1, 3); _e = _e[(_e[:, 0] > xa - 0.3) & (_e[:, 0] < xb + 0.3)]; eave = float(_e[:, 1].min()) if len(_e) else ytop
    _q = _e[np.abs(_e[:, 1] - eave) < 0.05] if len(_e) else _e; de = float(np.clip(((_q - o) @ n0).max(), 0.1, 1.2)) if len(_q) else 0.1
    print("  rada", nm_, "x %.2f..%.2f z %.2f okap %.2f presah %.2f teren %.2f" % (xa, xb, o[2], eave, de, G)); RADA_ZED[nm_] = (xa, xb, o.copy(), t.copy())
    if de < 0.3:                                                                  # LOD2 roofs end at the wall: flat eaves course with a real overhang (photos)
        e_ = 0.5 if n0[2] > 0 else 0.35; _h = [roof_at(mesh, x_, float(o[2] + t[2] * (x_ - o[0]) / t[0] - 0.6 * n0[2])) for x_ in np.linspace(xa + 0.4, xb - 0.4, 9)]; _h = [q_[0] for q_ in _h if q_]
        yi = float(np.median(_h)) + 0.03 if _h else eave + 0.6; eave, de = float(ytop) + 0.1, e_; _s = [(x_ - o[0]) / t[0] for x_ in (xa, xb)]
        A_, B_, C_, E_ = (D.bod(s_, y_, d_) for s_, y_, d_ in ((_s[0], yi, -0.6), (_s[1], yi, -0.6), (_s[1], eave, de), (_s[0], eave, de))); D.strecha = np.array([[A_, B_, C_], [A_, C_, E_], [A_, C_, B_], [A_, E_, C_]])
        for s_ in _s: D.ctv(rada.DUM[nm_]["barva"], (s_, eave - 0.3, 0), (s_, eave - 0.03, de), (s_, eave, de), (s_, yi, -0.6))
    _g = dict(globals()); _g["_GR"] = G; _g["dadd"] = lambda m, VF: DET_PRIMO.setdefault(m, []).append(VF); D.g = _g
    _gz = rada.DUM[nm_].get("garaz"); _yb = float(Tw[:, :, 1].min())
    if _gz and _yb > -1.3:                                                         # the LOD2 wall ends above the garage ramp: carry it down beside the door
        _c = D.barva(rada.DUM[nm_]["sokl"][1] if rada.DUM[nm_].get("sokl") else rada.DUM[nm_]["barva"])
        for _a, _b in ((xa, _gz["x"][0]), (_gz["x"][1], xb)): D.b(_c, *sorted(((_a - o[0]) / t[0], (_b - o[0]) / t[0])), -1.35, _yb + 0.02, -0.25, 0.0)
        print("    wall bottom", round(_yb, 2))
    rada.dum(nm_, D, G, xa, xb, eave, de)
def special_detail(bi, Tw, n0, t, mesh, nm_, D):
    o = Tw.reshape(-1, 3)[0].copy(); o = o - t * (o @ t); o[1] = 0
    d_w = (Tw.reshape(-1, 3)[0] - o) @ n0; o = o + n0 * d_w
    xa, xb = Tw[:, :, 0].min(), Tw[:, :, 0].max(); ytop = Tw[:, :, 1].max()
    G = float(np.interp((xa + xb) / 2, xs, s_out1))
    B = lambda m, a, b, y0, y1, d0, d1, oo=o: dadd(m, obox(oo, t, n0, a, b, y0, y1, d0, d1))
    def quad(m, a, b, d0, d1, y):
        P = np.array([o + t * a + n0 * d0, o + t * b + n0 * d0, o + t * b + n0 * d1, o + t * a + n0 * d1]); P[:, 1] = y
        add(m, P, np.array([[0, 1, 2], [0, 2, 3]]))
    dfront = float(-5.3 - o[2]) * float(np.sign(n0[2]))   # distance wall -> sidewalk edge
    _T = mesh.vertices[mesh.faces]; nn = np.cross(_T[:, 1] - _T[:, 0], _T[:, 2] - _T[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
    _e = _T[(nn[:, 1] > 0.3) & (nn[:, 2] < -0.2)][:, :, 1]; eave = _e.min() if len(_e) else ytop
    _q = _T.reshape(-1, 3); _q = _q[(np.abs(_q[:, 1] - eave) < 0.05)]; de = float(np.clip(((_q - o) @ n0).max(), 0.1, 0.8)) if len(_q) else 0.3; print('  okap', nm_, round(float(eave), 2), round(de, 2))     # roof overhang of the LOD2 shape
    if nm_ == '113': sousede.d113(D, G, xa, xb, eave, mesh, de)
    if nm_ == '117': sousede.d117(D, G, xa, xb, eave, dfront, de)
    if nm_ == '111':
        zem_ = lambda x_: float(np.interp(x_, xs, s_out1)); sousede.d111(D, G, xa, xb, eave, dfront, zem_, de)
        for x0_, x1_ in ((16.8, 20.2), (20.2, 23.45)):                                                        # lawn behind the fence, paving only at the gate
            P = np.array([o + t * x0_ + n0 * 0.1, o + t * x1_ + n0 * 0.1, o + t * x1_ + n0 * (dfront - 0.4), o + t * x0_ + n0 * (dfront - 0.4)]); P[:, 1] = [zem_(v_) + 0.045 for v_ in (x0_, x1_, x1_, x0_)]
            add("trava", P, np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]]))
    if nm_ == '111p': sousede.d111p(D, G, xa, xb, ytop); quad("dlazba", 26.5, 29.0, -0.0, dfront, G + 0.014)
    if nm_ == '113':   # 113: cream house, rubble-stone plinth, garage below street level, terracotta bay, stairs, flat dormer
        zw = o[2]; xg0, xg1 = 13.9, xb                                   # ramp wider (owner #78)
        GR = G - 0.95                                                    # garage floor (below the street, like at no. 115)
        for xx in (xg0 - 0.2, xg1 - 0.2):                               # low curbs along the ramp (photo)
            dadd("tvarnice", obox(o, t, n0, xx, xx + 0.2, GR - 0.1, G + 0.15, 0.09, dfront - 0.05))
        P = np.array([o + t * xg0 + n0 * 0.03, o + t * xg1 + n0 * 0.03, o + t * xg1 + n0 * dfront, o + t * xg0 + n0 * dfront])   # paved ramp down to the garage
        P[:2, 1] = GR; P[2:, 1] = G
        add("dlazba", P, np.array([[0, 2, 1], [0, 3, 2]]))
        YD = G + 0.55                                                    # raised front yard
        XP = 11.06                                                       # owner #77, #398: street-level parking bay between the yard and the ramp, its wall runs right by the gate pillar; the neighbour's Octavia is parked there
        AUTA113.append([0, round((XP + .2 + xg0 - .2) / 2, 2), round(G + .07, 3), -2.9, 1, 2, 1.571])
        P = np.array([o + t * (xa + 0.02) + n0 * 0.0, o + t * XP + n0 * 0.0, o + t * XP + n0 * (dfront - 0.35), o + t * (xa + 0.02) + n0 * (dfront - 0.35)]); P[:, 1] = YD
        add("dlazba", P, np.array([[0, 2, 1], [0, 3, 2]]))
        P = np.array([o + t * XP + n0 * 0.0, o + t * (xg0 - 0.2) + n0 * 0.0, o + t * (xg0 - 0.2) + n0 * dfront, o + t * XP + n0 * dfront]); P[:, 1] = [G + 0.13, G + 0.13, G + 0.012, G + 0.012]
        add("dlazba", P, np.array([[0, 2, 1], [0, 3, 2]]))
        dadd("tvarnice", obox(o, t, n0, XP, XP + 0.2, G - 0.15, YD + 0.05, 0.0, dfront - 0.05))      # side wall of the raised yard
        SX0, SX1 = 9.62, 10.68                                           # owner #76: steps in line with the front door
        for (a_, b_) in ((xa + 0.02, SX0), (SX1, XP)):
            dadd("tvarnice", obox(o, t, n0, a_, b_, G - 0.15, YD + 0.05, dfront - 0.35, dfront - 0.05))
        for k in range(3): B("schody", SX0, SX1, G - 0.05, G + 0.18 * (k + 1), dfront - 0.35 - 0.3 * (k + 1), dfront - 0.05 - 0.3 * k)
        for a_, b_, h_ in ((SX1, SX1 + 0.36, 1.3), (xa + 0.35, SX0, 1.55)):                                   # gate pillars of sandstone blocks, the mailbox in the wider one
            B("tvarnice", a_, b_, G - 0.1, G + h_, dfront - 0.45, dfront - 0.05); B(col_mat((0.62, 0.52, 0.36)), a_ - 0.03, b_ + 0.03, G + h_, G + h_ + 0.06, dfront - 0.48, dfront - 0.02)
            for yy in np.arange(G + 0.19, G + h_ - 0.05, 0.2): B(col_mat((0.42, 0.34, 0.22)), a_ - 0.002, b_ + 0.002, yy, yy + 0.008, dfront - 0.452, dfront - 0.048)
        B("lampa", 9.05, 9.42, G + 1.15, G + 1.42, dfront - 0.07, dfront - 0.03); B("zlab_tmavy", 9.07, 9.4, G + 1.37, G + 1.4, dfront - 0.03, dfront - 0.025)
        # two roof windows left of the dormer
        for xc in (14.55, 15.45):
            r_ = roof_at(mesh, xc, zw + 1.6 * -n0[2])
            if r_:
                nr = r_[1]; sl = np.cross(nr, np.array([1.0, 0, 0])); sl = sl if sl[1] > 0 else -sl; sl /= np.linalg.norm(sl)
                oo = np.array([xc - 0.36, r_[0], zw + 1.6 * -n0[2]]) - sl * 0.5 + nr * 0.02
                dadd("okno_ram", abox(oo, np.array([0.72, 0, 0]), sl * 1.0, nr * 0.07))
                dadd("okno_sklo", abox(oo + np.array([0.06, 0, 0]) + sl * 0.06 + nr * 0.02, np.array([0.6, 0, 0]), sl * 0.88, nr * 0.06))
    if nm_ == '117':    # 117: grey house, green copper trims, door with canopy and porthole, front garden with hedge
        Z = "ram_zeleny"; DX = (xb - 0.02) + 0.85                         # owner #74/#85: steps, path, door and gate right by the 115 boundary
        P = np.array([o + t * (-1.72) + n0 * 1.9, o + t * (xb - 0.06) + n0 * 1.9, o + t * (xb - 0.06) + n0 * (dfront - 0.1), o + t * (-1.72) + n0 * (dfront - 0.1)]); P[:, 1] = G + 0.012
        add("dlazba", P, np.array([[0, 2, 1], [0, 3, 2]]))
        XG0, XG1 = xa, -4.95                                           # 117: garage below the street at its far end (owner's note)
        quad("trava", XG1 + 0.2, xb, 0.0, dfront, G - 0.02)
        GR = G - 0.95
        B("garaz_117", XG0 + 0.35, XG1 - 0.3, GR + 0.02, GR + 2.0, 0.05, 0.07)
        B("sokl", XG0 + 0.2, XG1 - 0.15, GR, GR + 2.1, 0.0, 0.045)
        B("rimsa_det", XG0 + 0.2, XG1 - 0.15, GR + 2.05, GR + 2.17, 0.0, 0.35)
        P = np.array([o + t * XG0 + n0 * 0.07, o + t * XG1 + n0 * 0.07, o + t * XG1 + n0 * dfront, o + t * XG0 + n0 * dfront])
        P[:2, 1] = GR; P[2:, 1] = G
        add("dlazba", P, np.array([[0, 2, 1], [0, 3, 2]]))
        for xx in (XG1, ):
            dadd("tvarnice", obox(o, t, n0, xx, xx + 0.2, GR - 0.1, G + 0.15, 0.06, dfront - 0.05))
        rh = np.random.default_rng(117); ico = trimesh.creation.icosphere(subdivisions=2)
        for sx in np.arange(XG1 + 0.45, -1.95, 0.32):          # trimmed hedge behind the low wall, right up to the gate (owner #85)
            for dd in (dfront - 1.15, dfront - 0.9, dfront - 0.62):
                for yy in (G + 0.3, G + 0.7, G + 1.1, G + 1.5):
                    r_ = rh.uniform(0.26, 0.36); cpt = o + t * (sx + rh.uniform(-0.08, 0.08)) + n0 * (dd + rh.uniform(-0.05, 0.05)); cpt[1] = yy + rh.uniform(-0.08, 0.08)
                    vv = ico.vertices * r_ * (1 + rh.uniform(-0.12, 0.12, (len(ico.vertices), 1))) * np.array([1, 0.85, 1]) + cpt
                    dadd(rh.choice(["zivy_plot", "zivy_plot2", "zivy_plot3"]), (vv, ico.faces.copy()))

# ======================= assemble + export =======================
def boxuv(T, tile):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ax = np.argmax(np.abs(n), 1)
    u_ = np.where(ax[:, None] == 0, T[:, :, 2], T[:, :, 0]); v_ = np.where(ax[:, None] == 1, T[:, :, 2], T[:, :, 1])
    return np.stack([u_ / tile, v_ / tile], -1)
def mk(name, T, UV, mat, col=None):
    T = T.reshape(-1, 3, 3); m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)
    m.visual = TextureVisuals(uv=UV.reshape(-1, 2), material=mat)
    if col is not None: m.visual.vertex_attributes["color"] = col.reshape(-1, 4).astype(np.uint8)
    return m
def mkw(name, T, UV, mat, col=None):     # like mk, equal corners merged (smooth shading, smaller file)
    P = np.column_stack([np.round(T.reshape(-1, 3), 4), np.round(UV.reshape(-1, 2), 4)]); _, i, inv = np.unique(P, axis=0, return_index=True, return_inverse=True)
    m = trimesh.Trimesh(P[i, :3], inv.reshape(-1, 3), process=False); m.visual = TextureVisuals(uv=P[i, 3:], material=mat)
    if col is not None: m.visual.vertex_attributes["color"] = col.reshape(-1, 4)[i]
    return m
import veci; veci.MAT.update(dvory.MAT)
VECI = veci.Veci(); _VRNG = np.random.default_rng(2025); NWIN = [0]
_dp = np.cumsum(np.load(os.path.join(W, "geodata/dmp_025.npz"))["d"].astype(np.int32), 1) / 100.0 + 200 - Y0; _dt = np.cumsum(np.load(os.path.join(W, "geodata/dmt_025.npz"))["d"].astype(np.int32), 1) / 100.0 + 200 - Y0
_dm = pickle.load(open(os.path.join(W, "viz/povrchy.pkl"), "rb"))["domy"]; shapely.prepare(_dm)
def _out(c, n0):                         # outward normal checked against the cadastre footprints
    a, b = (shapely.contains_xy(_dm, *world(c[0] + q * n0[0], c[2] + q * n0[2])) for q in (.7, -.7)); return -n0 if a and not b else n0
def _hidden(x, z, y):                    # wall covered by the neighbouring building (footprint + surface model higher than y)
    e, n = world(np.asarray(x, float), np.asarray(z, float)); i = np.clip(((-1158535.0 - n) / .25).astype(int), 0, 2639); j = np.clip(((e + 597230.0) / .25).astype(int), 0, 2639)
    return shapely.contains_xy(_dm, e, n) & (_dp[i, j] > np.asarray(y) + .3)
sc = trimesh.Scene(); stl_out = {}
BMAT = {"fasada_plna": pbr("fasada_plna", "fasada_plna", rou=0.92),
        "strecha_tasky": pbr("strecha_tasky", "strecha_tasky", rou=0.85), "strecha_plocha": pbr("strecha_plocha", "strecha_plocha", rou=0.95)}
def _bright(n, f):
    im = timg(n); _tc[n] = Image.fromarray(np.clip(np.asarray(im, float) * f, 0, 255).astype(np.uint8))
_bright("asfalt", 1.45)
SMAT_LATE = True
for tag, parts, detail in (("near", near_parts, True), ("far", far_parts, False)):
    acc = {}
    for mat, T, UV, C in bld_textured(parts, tag, detail):
        a = acc.setdefault(mat, [[], [], []]); a[0].append(T); a[1].append(UV); a[2].append(C)
    for mat, (Ts, UVs, Cs) in acc.items():
        nm = f"budovy_{tag}_{mat}"
        sc.add_geometry(mk(nm, np.concatenate(Ts), np.concatenate(UVs), BMAT[mat], np.concatenate(Cs)), node_name=nm, geom_name=nm)
    print(tag, {k: sum(len(t) for t in v[0]) for k, v in acc.items()})
def _rz(x):                              # facade plane on the opposite side
    for _a, _b, _o, _t in RADA_ZED.values():
        if _o[2] < -20 and _a - .05 <= x <= _b + .05: return float(_o[2] + _t[2] * (x - _o[0]) / _t[0])
    return -24.6 - 0.0177 * (x - 1.7)
rada.dvory(globals(), _rz)
# street alignment warp (see SH)
for _k in street_parts: street_parts[_k] = [(warpV(V_), F_) for V_, F_ in street_parts[_k]]
def _wd(VF):
    if hasattr(VF, "vertices"): VF = (np.asarray(VF.vertices), np.asarray(VF.faces))
    V_, F_ = VF; V_ = np.asarray(V_, float)
    if V_[:, 2].max() < -24.3 or V_[:, 2].min() > -0.7 or V_[:, 0].min() > XS1 + 1 or V_[:, 0].max() < XS0 - 1: return (V_, F_)
    return (warpV(V_), F_)
for _k in det: det[_k] = [_wd(VF) for VF in det[_k]]
for _k, _v in DET_PRIMO.items(): det.setdefault(_k, []).extend([(np.asarray(a, float), np.asarray(b)) for a, b in _v])
# street
SMAT = {"asfalt": pbr("ulice_asfalt", "asfalt", rou=0.95), "zula": pbr("ulice_zula", "zula", rou=0.8), "dlazba": pbr("ulice_dlazba", "dlazba", rou=0.9),
        "dlazba_pas": pbr("ulice_dlazba_pas", "dlazba", col=(0.62, 0.62, 0.64), rou=0.9), "trava": pbr("ulice_trava", "trava", rou=1.0)}
allst = []
for m, lst in street_parts.items():
    V = np.concatenate([np.asarray(a, float)[f] for a, f in lst]); 
    nm = "ulice_" + m
    UV = boxuv(V, tiles["dlazba" if m == "dlazba_pas" else m])
    sc.add_geometry(mk(nm, V, UV, SMAT[m]), node_name=nm, geom_name=nm); allst.append(V)
    print(nm, len(V))
DMAT = {"lampa": ((0.55, 0.57, 0.6), 0.6, 0.4), "poklop": ((0.10, 0.10, 0.10), 0.6, 0.6), "poklop_ram": ((0.16, 0.15, 0.14), 0.5, 0.6), "asfalt_zaplata": ((0.16, 0.16, 0.17), 0, 0.95), "asfalt_spara": ((0.05, 0.05, 0.05), 0, 0.7), "komin": ((0.52, 0.27, 0.2), 0, 0.95), "komin_hlava": ((0.6, 0.6, 0.6), 0, 0.9),
        "sokl": ((0.42, 0.38, 0.34), 0, 0.95), "rimsa_det": ((0.88, 0.86, 0.82), 0, 0.9), "dvere": ((0.30, 0.20, 0.13), 0, 0.6),
        "okno_sklo": ((0.10, 0.13, 0.16), 0.5, 0.05), "okno_ram": ((0.93, 0.93, 0.92), 0, 0.45),
        "okno_interier": ((0.07, 0.065, 0.06), 0, 0.95), "okno_zaclona": ((0.86, 0.85, 0.82), 0, 0.95), "okno_zaluzie": ((0.80, 0.79, 0.76), 0, 0.8),
        "okno_zaluzie2": ((0.62, 0.61, 0.58), 0, 0.8), "okno_klika": ((0.85, 0.85, 0.85), 0.6, 0.35), "kamen_spara": ((0.52, 0.48, 0.41), 0, 0.95),
        "kamen1": ((0.27, 0.235, 0.19), 0, 0.92), "kamen2": ((0.35, 0.305, 0.24), 0, 0.92), "kamen3": ((0.21, 0.19, 0.16), 0, 0.92), "kamen4": ((0.40, 0.34, 0.25), 0, 0.92),
        "tuje": ((0.10, 0.20, 0.09), 0, 1.0), "tuje2": ((0.14, 0.26, 0.11), 0, 1.0), "parapet": ((0.75, 0.75, 0.74), 0.3, 0.5),
        "ostenie": ((0.95, 0.94, 0.9), 0, 0.9), "kamen": ((0.50, 0.43, 0.35), 0, 0.95), "garaz": ((0.45, 0.25, 0.15), 0, 0.6), "garaz_117": ((0.30, 0.31, 0.30), 0.3, 0.5),
        "terakota": ((0.74, 0.47, 0.31), 0, 0.92), "dvere_dub": ((0.70, 0.42, 0.16), 0, 0.5), "schody": ((0.55, 0.55, 0.53), 0, 0.9),
        "tvarnice": ((0.66, 0.51, 0.31), 0, 0.95), "zlab_tmavy": ((0.18, 0.18, 0.18), 0.5, 0.5), "ram_zeleny": ((0.055, 0.16, 0.13), 0.2, 0.5), "ram_hnedy": ((0.10, 0.055, 0.035), 0, 0.5), "ram_cerveny": ((0.26, 0.055, 0.03), 0, 0.5), "ram_kremovy": ((0.66, 0.58, 0.42), 0, 0.5), "ram_sedy": ((0.55, 0.56, 0.56), 0, 0.5), "zlab_svetly": ((0.42, 0.44, 0.45), 0.5, 0.45), "zlab_cerveny": ((0.38, 0.12, 0.09), 0.2, 0.5),
        "med": ((0.17, 0.32, 0.26), 0.6, 0.45), "zivy_plot": ((0.20, 0.34, 0.15), 0, 1.0), "chodnik_det": ((0.58, 0.56, 0.53), 0, 0.95), "zivy_plot2": ((0.16, 0.29, 0.12), 0, 1.0), "zivy_plot3": ((0.25, 0.40, 0.17), 0, 1.0),
        "plot_sloupek": ((0.10, 0.32, 0.22), 0.4, 0.5), "plot_podhrab": ((0.72, 0.72, 0.70), 0, 0.95), "plot_pletivo": ((0.12, 0.36, 0.25), 0.3, 0.7), "plot_prkna_zahr": ((0.42, 0.32, 0.22), 0, 0.9),
        "plot_drevo": ((0.36, 0.27, 0.19), 0, 0.9), "plot_sloupek_beton": ((0.62, 0.61, 0.58), 0, 0.95), "plot_prkna": ((0.52, 0.24, 0.17), 0, 0.85), "plot_rakos": ((0.48, 0.40, 0.30), 0, 0.95)}
DMAT.update(PARK_MAT)
def solid(name, lst, prefix):
    V = []; F = []; off = 0
    for a, f in lst: V.append(np.asarray(a, float)); F.append(np.asarray(f) + off); off += len(a)
    m = trimesh.Trimesh(np.vstack(V), np.vstack(F), process=False)
    c, met, rou = DMAT[name] if name in DMAT else DCOL[name]
    m.visual = TextureVisuals(material=PBRMaterial(name=prefix + name, baseColorFactor=np.array(list(c) + [1.0]), metallicFactor=met, roughnessFactor=rou, doubleSided=True))
    return m
def _scn(E_, N_): d = np.column_stack([np.ravel(E_) - M[0], np.ravel(N_) - M[1]]); return X0 + d @ u, Z0 + d @ v
_vek = json.load(open(os.path.join(W, "geodata/vektory.json"))); _kul = pickle.load(open(os.path.join(W, "viz/kulny.pkl"), "rb"))
veci.okoli(VECI, _vek, _pv["haly"], _kul, _scn, lambda e, n: ter_h(e, n) - Y0, None)
_uh = shapely.box(-7.7, -6, 17, 14)          # 113, own house, 117: hand-made
_kx = np.array([[o["x"], o["z"]] for o in CHIMNEYS])
def _skip(x, z, co):
    if co < 3 and shapely.contains_xy(_uh, x, z): return True
    if co == 1: return np.hypot(*(_kx - [x, z]).T).min() < 1.4
    return co == 2 and XS0 < x < XS1 and -36 < z < 14
dvory.strechy(VECI, ODHAD, _skip)
_hm = lambda x, z: float(ter_h(*world(x, z))) - Y0
def _hd(x, z, r):
    e, n = world(x, z); i, j = int((-1158535.0 - n) / .25), int((e + 597230.0) / .25); k = int(r / .25); return np.median((_dp - _dt)[i - k:i + k + 1, j - k:j + k + 1])
dvory.predmety(VECI, _hm, _hd)
import lavicky
# movable objects for the viewer (#119): name, foot x y z, box min, box max, mesh names, source; the owner's garden pieces come from the STEP (z - 0.30)
_own = [["Kládová lavička", 1.773, 1.57, 19.354, [1.483, 1.57, 18.364], [2.063, 1.78, 20.344], ["drevo"]], *lavicky.objekty(), ["Ohniště", 5.077, 2.145, 37.087, [4.682, 2.145, 36.687], [5.472, 2.445, 37.487], ["kov_cerny"]]]
json.dump([o + ["tvůj model"] for o in _own] + VECI.obj, open(os.path.join(W, "../modely/objekty.json"), "w"), ensure_ascii=False, separators=(",", ":"))
import povrchy_ras
_cars = veci.auta(ndimage.median_filter(_dp - _dt, 3), _dt, povrchy_ras.ras(_pv["plochy"]["vozovka"].buffer(-.2)), povrchy_ras.ras(_pv["plochy"]["asfalt_dvur"].union(_pv["plochy"]["sterk"]).buffer(-.4)), -597230.0, -1158535.0, .25, _scn)
_cars = [c for c in _cars if not (XS0 - 8 < c[1] < XS1 + 8 and -26 < c[2] < 0)]                   # Jugoslavska has its own cars
_cars = dvory.auta(_cars, world)
json.dump([[c[4], round(c[1], 2), round(float(ter_h(*c[0])) - Y0 - teren.DROP * bool(_pv["plochy"]["vozovka"].contains(_Pt(c[0]))), 3), round(c[2], 2), 1, c[5], round(c[3], 3)] for c in _cars] + AUTA113, open(os.path.join(W, "../modely/auta_dal.json"), "w"), separators=(",", ":"))
print("windows", NWIN[0], "cars", len(_cars), {k: sum(len(a) for a in v_) for k, v_ in VECI.T.items()})
for _k, _L in VECI.T.items():
    _T = np.concatenate(_L); c, met, rou = veci.MAT[_k]; _nm = ("budovy_" if _k.startswith(("okna", "lo_")) else "veci_") + _k
    _m = trimesh.Trimesh(_T.reshape(-1, 3), np.arange(len(_T) * 3).reshape(-1, 3), process=False); _m.visual = TextureVisuals(material=PBRMaterial(name="detail_okna_sklo" if _k == "lo_okna" else "detail_" + _k, baseColorFactor=np.array(list(c) + [1.0]), metallicFactor=met, roughnessFactor=rou, doubleSided=True))
    if _k in VECI.C: _m.visual.vertex_attributes["color"] = np.concatenate(VECI.C[_k])
    sc.add_geometry(_m, node_name=_nm, geom_name=_nm)
for name, lst in det.items():
    m = solid(name, lst, "detail_"); sc.add_geometry(m, node_name="budovy_near_det_" + name, geom_name="budovy_near_det_" + name); stl_out.setdefault("detail", []).append(m)
    print(name, len(m.faces))
for name, lst in fence.items():
    m = solid(name, lst, "zahrada_"); sc.add_geometry(m, node_name="plot_" + name, geom_name="plot_" + name); stl_out.setdefault("plot", []).append(m)
    print(name, len(m.faces))
def tex(mesh, uv, img):
    mesh = mesh.copy(); mesh.visual = TextureVisuals(uv=uv, material=PBRMaterial(baseColorTexture=Image.open(img), metallicFactor=0, roughnessFactor=1)); return mesh
TMAT = {k: pbr("teren_" + k, a[0], rou=a[3]) for k, a in teren.MATS.items()}
for _t, _d in TER.items():
    for _k, _T in _d.items():
        _T3 = to_model(_T.reshape(-1, 3)).reshape(-1, 3, 3); _nm = f"teren_{_t}_{_k}"
        sc.add_geometry(mkw(_nm, _T3, _T3[:, :, [0, 2]] / teren.MATS[_k][1], TMAT[_k], teren.tint(_T[:, :, 0].ravel(), _T[:, :, 1].ravel(), _k)), node_name=_nm, geom_name=_nm)
_K3 = to_model(_kerb.reshape(-1, 3)).reshape(-1, 3, 3); sc.add_geometry(mkw("teren_obrubnik", _K3, boxuv(_K3, 1.0), SMAT["zula"]), node_name="teren_obrubnik", geom_name="teren_obrubnik")
l = trimesh.load(os.path.join(OUT, "stavajici_dum_671_LOD2_Brno.stl")); l.apply_scale(0.001)
l.visual = TextureVisuals(material=PBRMaterial(baseColorFactor=[.85, .25, .17, 1], metallicFactor=0, roughnessFactor=1))
sc.add_geometry(l, node_name="lod2_dnesni", geom_name="lod2_dnesni")
sc.export(os.path.join(VIEW, "context_v4.glb"))
# SolidWorks STLs (mm)
def mm(m):
    m2 = m.copy(); m2.apply_scale(1000.0); return m2
for _t, _f in (("near", "teren_do_80m.stl"), ("far", "teren_80-300m.stl")):   # STL for SolidWorks
    _a = to_model(np.concatenate(list(TER[_t].values())).reshape(-1, 3)); mm(trimesh.Trimesh(_a, np.arange(len(_a)).reshape(-1, 3))).export(os.path.join(OUT, _f))
Vs = np.concatenate(allst); mm(trimesh.Trimesh(Vs.reshape(-1, 3), np.arange(len(Vs) * 3).reshape(-1, 3))).export(os.path.join(OUT, "ulice_vozovka_chodniky_obrubniky.stl"))
mm(trimesh.util.concatenate(stl_out["detail"])).export(os.path.join(OUT, "okoli_detaily_fasad_ulice.stl"))
mm(trimesh.util.concatenate(stl_out["plot"])).export(os.path.join(OUT, "ploty_zahrady.stl"))
print("done")
