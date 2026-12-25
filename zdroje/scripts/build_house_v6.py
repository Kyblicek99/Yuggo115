"""House GLB with realistic materials: per-face material classification + box-projected UVs (metres / tile)."""
import lzma, pickle, json, numpy as np, trimesh, zlib
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals
W = "."
TX = f"{W}/textures"; tiles = json.load(open(f"{TX}/tiles.json"))
P = pickle.load(lzma.open(f"{W}/house_v3.pkl.xz"))

def box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0]); b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); return b

def tri_info(V, F):
    T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a2 = np.linalg.norm(n, axis=1)
    n = n / (a2[:, None] + 1e-12); return T, n, T.mean(1), a2 / 2

def facade(T, n, c):
    m = np.full(len(c), "omitka", dtype=object)
    ax, ay, az = np.abs(n).T
    x, y, z = c.T; xmax = T[:, :, 0].max(1)
    tower = xmax <= 2.66
    street = z < 0.2
    m[(ay < 0.97) & (az < 0.97) & (ax < 0.97)] = "rimsa"                     # slanted faces (sills etc.)
    # street side
    s = street & ~tower
    proj = s & (az > 0.97) & (z < -0.4)
    m[proj] = np.where(thin_vertical(T, proj), "rimsa", "omitka")             # bands / frames vs. wide projecting panels (#63)
    m[s & (az < 0.97)] = "rimsa"                                              # reveals, band tops/undersides
    m[s & (az > 0.97) & (z >= -0.4)] = "omitka"
    m[s & (az > 0.9) & (z < -0.215) & (y > 4.6) & (y < 5.4)] = "rimsa"          # front of the cornice band between the floors (#88); facade frame: wall plane at z -0.20
    gar = (az > 0.97) & (x > 5.39) & (x < 7.98) & (y < 1.85) & (z > -0.35) & (z < 0.05)
    m[gar] = "vrata"
    t = street & tower
    m[t] = "rimsa"
    m[t & (az > 0.97) & (z < -0.45) & (z > -0.512)] = "cihla"
    m[t & (ax > 0.97) & ((x > 2.5) | (x < -0.2))] = "cihla"
    m[t & (y < 1.72) & (y > 1.1) & (x > 1.9) & (T[:, :, 2].min(1) < -0.505)] = "rimsa"
    m[tower & (ax > 0.97) & (x > 2.5) & (y > 11.3) & (y < 12.15) & (z < 1.2)] = "cihla"     # tower side above the balcony (#64)
    # rear / elsewhere
    r = ~street
    m[r & (ay > 0.97)] = "rimsa"
    m[r & (ax > 0.97) & (x > -0.2) & (x < 8.7)] = "rimsa"
    # roofs
    roofish = ay > 0.2                                   # only the sloped / horizontal roof surfaces are metal
    m[(y > 11.35) & ~tower & roofish] = "plech"
    m[tower & (y > 12.15) & roofish] = "plech"
    m[(y > 11.35) & ~tower & ~roofish & (m == "rimsa") & (ax > 0.97)] = "omitka"
    for a_, b_ in OPEN:                                   # hoods over windows / doors: their top is flashed with sheet metal
        if b_[1] > 11.3 or b_[2] > 1.0: continue
        hood = (n[:, 1] > 0.5) & (y > b_[1] - 0.02) & (y < b_[1] + 0.6) & (x > a_[0] - 0.35) & (x < b_[0] + 0.35) & (z < a_[2] + 0.02)
        m[hood & (y < 11.2)] = "plech"
    m[tower & (ax > 0.97) & (y > 12.15) & (x < 0.4)] = "omitka"                # tower gable: plaster; only a narrow verge flashing at the roof edge (#33, #34, #80)
    m[(z > 9.3) & (y < 11.7) & (m == "plech")] = "rimsa"                       # rear cornice (#36)
    m[(y > 14.52) & (ay < 0.5) & (x > 0.25) & (x < 2.3)] = "cihla"             # brick chimney stack on the roof (#57)
    # dormer cheeks of the mansard are sheet metal (#11)
    m[(y > 11.35) & (ax > 0.97) & (x > 2.75) & (x < 8.6) & (z > 0.3) & (z < 3.0) & (m == "omitka")] = "plech"
    top = (y > 14.3) & (n[:, 1] > 0.97)
    m[top] = "plech"; m[top & (np.abs(y - 14.49) < 0.03)] = "sedum"
    return m

def thin_vertical(T, sel):
    """faces (normal ~z) of connected coplanar regions narrower than 0.4 m: bands, frames, sills"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out = np.zeros(len(T), bool); ids = np.where(sel)[0]
    if not len(ids): return out[sel]
    keyz = np.round(T[ids][:, :, 2].mean(1) / 0.02).astype(int)
    for kz in np.unique(keyz):
        ii = ids[keyz == kz]
        polys = [Polygon(T[i][:, [0, 1]]).buffer(0.004) for i in ii]
        U = unary_union(polys); parts = list(U.geoms) if hasattr(U, "geoms") else [U]
        for pg in parts:
            w = 2 * pg.area / max(pg.length, 1e-6)
            if w < 0.4:
                for i, pl in zip(ii, polys):
                    if pg.intersects(pl.centroid): out[i] = True
    return out[sel]

def car_body(V, n, c):
    mn, mx = V.min(0), V.max(0); xc = (mn[0] + mx[0]) / 2
    rel = c[:, 1] - mn[1]; dx = np.abs(c[:, 0] - xc)
    m = np.full(len(c), "auto_lak", dtype=object)
    m[(rel > 0.82) & (rel < 1.21) & (np.abs(n[:, 1]) < 0.85)] = "sklo"
    m[(rel > 0.775) & (rel <= 0.83) & (np.abs(n[:, 0]) > 0.5)] = "chrom"                      # beltline trim
    rear = c[:, 2] < mn[2] + 0.28; front = c[:, 2] > mx[2] - 0.32
    m[rear & (rel > 0.55) & (rel < 0.80) & (dx > 0.18) & (n[:, 2] < -0.15)] = "svetlo_zadni"
    m[front & (rel > 0.40) & (rel < 0.62) & (dx > 0.30) & (n[:, 2] > 0.1)] = "svetlo_predni"
    m[front & (rel > 0.18) & (rel < 0.42) & (dx < 0.42) & (n[:, 2] > 0.3)] = "mrizka"
    m[(rel < 0.10) & (np.abs(n[:, 1]) < 0.9)] = "plast"
    return m

def thin_tops(T, n, c):
    """up-facing faces that form narrow strips (< 0.5 m wide): tops of the small walls"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    up = np.where(n[:, 1] > 0.996)[0]; out = np.zeros(len(T), bool)      # truly level faces only (ramps are not copings)
    if not len(up): return out
    keyy = np.round(c[up, 1] / 0.04).astype(int)
    for ky in np.unique(keyy):
        ids = up[keyy == ky]
        polys = [Polygon(T[i][:, [0, 2]]).buffer(0.003) for i in ids]
        U = unary_union(polys); parts = list(U.geoms) if hasattr(U, "geoms") else [U]
        for pg in parts:
            w = 2 * pg.area / max(pg.length, 1e-6)
            if w < 0.5 and pg.area > 0.02:
                for i, pl in zip(ids, polys):
                    if pg.intersects(pl.centroid): out[i] = True
    return out

GCODE = np.load(f"{W}/garden_code.npy").copy(); GX = np.arange(0.1, 8.45, 0.08); GZ = np.arange(9.05, 50, 0.08)
_gx, _gz = np.meshgrid(GX, GZ)
GCODE[(_gx > 4.3) & (_gz < 10.15)] = 1                                         # paved terrace under the balcony, no lawn (#38, #39)
GCODE[(_gx > 5.95) & (_gx < 7.9) & (_gz > 10.1) & (_gz < 15.6)] = 1            # ramp between the brick walls: paving, no beds (#37)
GCODE[(_gx > 0.6) & (_gx < 3.3) & (_gz < 11.0) & (GCODE == 1)] = 2             # bed in front of the basement window, not paving (#40)
GCODE[(_gx > 0.2) & (_gx < 3.3) & (_gz < 10.2) & (GCODE == 0)] = 2             # perennial bed along the rear wall, no lawn strip (#86)
def garden_mat(T, n, c):
    """owner's notes: S-path = same paving as the forecourt, raised edges = perennial beds, circle round the fire pit = hoggin"""
    j = np.clip(np.round((c[:, 0] - GX[0]) / 0.08).astype(int), 0, len(GX) - 1); i = np.clip(np.round((c[:, 2] - GZ[0]) / 0.08).astype(int), 0, len(GZ) - 1)
    k = GCODE[i, j]; ay = np.abs(n[:, 1])
    m = np.array(["trava", "dlazba", "mulc", "mlat"], dtype=object)[k]
    ramp = (c[:, 0] > 5.95) & (c[:, 0] < 7.9) & (c[:, 2] > 10.1) & (c[:, 2] < 15.6)
    m[ramp] = "dlazba"
    m[ay < 0.5] = "zidka"                                  # walls / edgings of the garden (#17)
    cap = ((c[:, 1] > 1.36) & (c[:, 2] < 11.1) & (((c[:, 0] > 0.6) & (c[:, 0] < 0.9)) | ((c[:, 0] > 3.1) & (c[:, 0] < 3.4)))) | \
          ((c[:, 2] < 15.6) & (c[:, 2] > 10.1) & (((c[:, 0] > 5.9) & (c[:, 0] < 6.2)) | ((c[:, 0] > 7.6) & (c[:, 0] < 7.95))) & (c[:, 1] > 1.3))
    m[cap & (ay >= 0.5)] = "zidka"
    return m

def classify(path, V, F):
    T, n, c, a = tri_info(V, F)
    nm = path[-1].upper(); k = len(F)
    one = lambda s: np.full(k, s, dtype=object)
    garden = len(path) > 2 and path[2] == "NAUO638"
    if nm.startswith("FAS"): return facade(T, n, c)
    if garden:
        if "CIHLA" in nm: return one(f"cihla_kus{zlib.crc32('/'.join(path).encode()) % 4}")
        if nm.startswith("ZAHRADA"): return garden_mat(T, n, c)
        if len(path) > 3 and path[3] == "NAUO795": return one("kov_pozink" if "KOTVA" in nm else "drevo")
        if "LAVICE" in nm or (len(path) > 3 and path[3] == "NAUO801"): return one("drevo")
        if "OHNI" in nm: return one("kov_cerny")
        if "WORKER" in nm: return one("clovek")
        return one("ostatni")
    if "OKNO PLASTOV" in nm:
        L = np.max(np.linalg.norm(T - np.roll(T, 1, 1), axis=2), 1); alt = 2 * a / (L + 1e-9)
        return np.where(alt > 0.09, "sklo", "okno_ram").astype(object)
    if "PALETY" in nm: return one("rimsa")
    if "RADL" in nm: return one("zabradli")
    if nm.startswith("PL") and "EK" in nm and len(nm) < 8: return one("kov_cerny")
    if "MEA KAN" in nm: return one("kov_cerny")
    if "EDDOM" in nm:
        m = np.where((n[:, 1] > 0.85) & (c[:, 1] < 1.3), "dlazba", "cihla").astype(object)
        m[thin_tops(T, n, c)] = "cihla_hlava"
        rp = (c[:, 0] > 5.07) & (c[:, 0] < 8.45)                         # garage ramp: paving at its foot and along the sidewalk, no brick strips (#69, #70)
        m[rp & (m == "cihla_hlava") & ((c[:, 1] < 0.3) | ((c[:, 1] > 0.7) & (c[:, 1] < 0.88)))] = "dlazba"
        m[(c[:, 0] > 4.86) & (c[:, 0] < 5.1) & (c[:, 1] > 0.85) & (n[:, 1] > 0.85) & (m == "dlazba")] = "cihla_hlava"   # top of the ramp wall: brick (#71)
        planter = (c[:, 0] > 0.12) & (c[:, 0] < 0.98) & (c[:, 2] > -4.3) & (c[:, 2] < -0.2) & ((c[:, 1] > 0.6) & ~((n[:, 1] > 0.85) & (c[:, 1] < 0.905)))
        m[planter] = "_drop"; return m
    if "POPELNICE" in nm: return one("popelnice")
    if "SUPERB BODY" in nm: return car_body(V, n, c)
    if "JANT" in nm:
        cy, cz = (V[:, 1].min() + V[:, 1].max()) / 2, (V[:, 2].min() + V[:, 2].max()) / 2
        r = np.hypot(c[:, 1] - cy, c[:, 2] - cz)
        return np.where(r > 0.245, "pneu", "disk").astype(object)
    if "SOL" in nm and "PANEL" in nm: return np.where(n[:, 1] > 0.5, "solar", "solar_ram").astype(object)
    if nm.startswith("SKLEP_SKLEP"):
        g = (np.abs(n[:, 2]) > 0.97) & (c[:, 0] > 5.35) & (c[:, 0] < 8.05) & (c[:, 1] < 1.9) & (c[:, 2] > -0.35) & (c[:, 2] < 0.6)
        return np.where(g, "_drop", "ostatni").astype(object)
    if "STROMEK" in nm: return one("zelen")
    if "WORKER" in nm: return one("clovek")
    return one("ostatni")

def tex(name): return Image.open(f"{TX}/{name}.jpg")
def rtex(name):
    try: return Image.open(f"{TX}/{name}_r.jpg")
    except FileNotFoundError: return None
def ntex(name):
    try: return Image.open(f"{TX}/{name}_n.jpg")
    except FileNotFoundError: return None
MAT = {  # name: (texture or None, colour, metal, rough)
    "cihla": ("cihla", [1, 1, 1], 0, 0.92), "omitka": ("omitka_krem", [1.0, 0.975, 0.91], 0, 0.95), "rimsa": ("rimsa", [0.80, 0.80, 0.81], 0, 0.9),
    "cihla_hlava": ("cihla", [0.86, 0.84, 0.84], 0, 0.9), "zabradli": (None, [0.06, 0.06, 0.065], 0.55, 0.38), "tasky": ("strecha_tasky", [0.80, 0.40, 0.27], 0, 0.85),
    "truhlik": (None, [0.16, 0.16, 0.17], 0.1, 0.6), "kvet_cerv": (None, [0.78, 0.06, 0.10], 0, 0.7), "kvet_ruz": (None, [0.92, 0.38, 0.62], 0, 0.7), "kvet_fial": (None, [0.48, 0.24, 0.70], 0, 0.7),
    "kvet_bila": (None, [0.92, 0.91, 0.88], 0, 0.7), "kvet_zluta": (None, [0.95, 0.76, 0.12], 0, 0.7), "trava_okras": (None, [0.62, 0.58, 0.36], 0, 0.9), "trava_okras2": (None, [0.33, 0.42, 0.20], 0, 0.9),
    "plech": ("plech", [0.78, 0.78, 0.78], 0.3, 0.5), "sedum": ("sedum", [1, 1, 1], 0, 1), "trava": ("trava", [1, 1, 1], 0, 1),
    "corten": (None, [0.40, 0.16, 0.06], 0.35, 0.78), "zemina": ("zemina", [1, 1, 1], 0, 1), "dlazba": ("dlazba_user", [1, 1, 1], 0, 0.88), "vrata": (None, [0.022, 0.023, 0.025], 0.1, 0.55), "vrata_spara": (None, [0.006, 0.006, 0.007], 0, 0.9),
    "drevo": ("drevo", [1, 1, 1], 0, 0.85), "solar": ("solar", [1, 1, 1], 0.2, 0.25),
    "cihla_kus0": ("cihla_kus", [0.95, 0.9, 0.88], 0, 0.9), "cihla_kus1": ("cihla_kus", [0.84, 0.76, 0.75], 0, 0.9),
    "cihla_kus2": ("cihla_kus", [1.0, 1.0, 1.0], 0, 0.9), "cihla_kus3": ("cihla_kus", [0.92, 0.84, 0.8], 0, 0.9),
    "okno_ram": (None, [0.025, 0.025, 0.028], 0.2, 0.45), "sklo": (None, [0.045, 0.052, 0.06], 0, 0.03), "zaclona": (None, [0.85, 0.84, 0.81], 0, 0.95), "zaluzie": (None, [0.78, 0.77, 0.74], 0, 0.8), "popelnice": (None, [0.10, 0.13, 0.11], 0, 0.6), "zelen2": (None, [0.15, 0.27, 0.11], 0, 0.95), "zelen3": (None, [0.25, 0.38, 0.17], 0, 0.95),
    "kov_cerny": (None, [0.035, 0.035, 0.04], 0.6, 0.45), "kov_pozink": (None, [0.58, 0.59, 0.6], 0.85, 0.4), "solar_ram": (None, [0.62, 0.63, 0.65], 0.8, 0.35),
    "auto_lak": (None, [0.068, 0.031, 0.013], 0.35, 0.34), "auto_kola": (None, [0.11, 0.115, 0.12], 0.85, 0.3),
    "pneu": (None, [0.018, 0.018, 0.02], 0, 0.92), "disk": (None, [0.50, 0.51, 0.53], 0.85, 0.28),
    "chrom": (None, [0.85, 0.86, 0.88], 1.0, 0.08), "svetlo_zadni": (None, [0.38, 0.015, 0.018], 0.2, 0.08),
    "svetlo_predni": (None, [0.30, 0.32, 0.35], 0.85, 0.12), "chrom_lista": (None, [0.80, 0.81, 0.83], 0.85, 0.22), "mrizka": (None, [0.03, 0.03, 0.035], 0.7, 0.2),
    "plast": (None, [0.045, 0.045, 0.05], 0, 0.7), "sklo_auto": (None, [0.02, 0.024, 0.028], 0.1, 0.03), "chrom_cerny": (None, [0.012, 0.012, 0.014], 0.2, 0.12), "spara": (None, [0.01, 0.01, 0.01], 0, 0.9), "svetlo_led": (None, [0.9, 0.93, 1.0], 0, 0.2), "svetlo_led_r": (None, [0.85, 0.04, 0.04], 0, 0.15), "interier": (None, [0.05, 0.045, 0.04], 0, 0.8),
    "brzda": (None, [0.35, 0.34, 0.33], 0.9, 0.45), "trmen": (None, [0.08, 0.08, 0.09], 0.3, 0.5), "sklo_zrcatko": (None, [0.6, 0.62, 0.65], 1.0, 0.02),
    "svetlo_oranz": (None, [0.9, 0.42, 0.05], 0.1, 0.15), "klempir": (None, [0.42, 0.44, 0.46], 0.7, 0.35),
    "spz": ("spz", [1, 1, 1], 0, 0.5),
    "zelen": (None, [0.2, 0.33, 0.14], 0, 0.9), "mlat": ("mlat", [1, 1, 1], 0, 0.95), "mulc": ("mulc", [1, 1, 1], 0, 0.97), "zidka": ("cihla", [1, 1, 1], 0, 0.92), "trvalky1": (None, [0.17, 0.25, 0.11], 0, 0.95), "trvalky2": (None, [0.28, 0.31, 0.16], 0, 0.95), "trvalky3": (None, [0.33, 0.29, 0.34], 0, 0.95), "trvalky4": (None, [0.50, 0.44, 0.28], 0, 0.95), "dlazba_balkon": ("dlazba_user", [1, 1, 1], 0, 0.88), "clovek": (None, [0.6, 0.6, 0.6], 0, 0.9), "ostatni": (None, [0.86, 0.85, 0.82], 0, 0.9),
}

import fast_simplification
from scipy import ndimage
def slice_axis(mesh, axis, val):
    nrm = np.zeros(3); nrm[axis] = 1; org = np.zeros(3); org[axis] = val
    a = trimesh.intersections.slice_mesh_plane(mesh, nrm, org, cap=False)
    b = trimesh.intersections.slice_mesh_plane(mesh, -nrm, org, cap=False)
    return trimesh.util.concatenate([m for m in (a, b) if m is not None and len(m.faces)])
CARS = {}; OPEN = [(mn_, mx_) for path_, V_, F_ in P if len(F_) and "OKNO" in path_[-1].upper() for mn_, mx_ in [(V_.astype(float).min(0) / 1000, V_.astype(float).max(0) / 1000)]]
OPEN.append((np.array([5.39, 0.0, -0.3]), np.array([7.98, 1.89, -0.15])))
def drop_over(V, F, back=0.12):
    """faces of non-window parts lying across a window/door opening (within the window depth)"""
    Tq = V[F]; cq0 = Tq.mean(1); nq = np.cross(Tq[:, 1] - Tq[:, 0], Tq[:, 2] - Tq[:, 0]); nq /= np.linalg.norm(nq, axis=1)[:, None] + 1e-12
    over = np.zeros(len(F), bool)
    for cq in [cq0] + [(cq0 + Tq[:, i]) / 2 for i in range(3)]:
        for a_, b_ in OPEN:
            th_ = int(np.argmin(b_ - a_)); k_ = np.abs(nq[:, th_]) > 0.8
            for ax_i in [k for k in range(3) if k != th_]: k_ &= (cq[:, ax_i] > a_[ax_i] + 0.03) & (cq[:, ax_i] < b_[ax_i] - 0.03)
            k_ &= (cq0[:, th_] > a_[th_] - back) & (cq0[:, th_] < b_[th_] + 0.005)
            over |= k_
    return F[~over]
WINS = []; buckets = {}; extra = []; fac = None; windows = []; forecourt = None
for path, V, F in P:
    if len(F) == 0: continue
    V = V.astype(np.float64) / 1000
    mn, mx = V.min(0), V.max(0)
    g_ = len(path) > 2 and path[2] == "NAUO638"
    nmU = path[-1].upper()
    if g_ and nmU.startswith("STROM"): continue
    ext = g_ or (mx - mn).max() > 2.0 or mn[0] < 0.3 or mx[0] > 8.3 or mn[2] < 0.0 or mx[2] > 8.7 or mx[1] > 12.5
    if not ext and not any(k in nmU for k in ('OKNO', 'PALETY')): continue
    if nmU.startswith("FAS"):
        msh = trimesh.Trimesh(V, F, process=False)
        for ax_, val in ((1, 11.35), (1, 12.15), (1, 14.3), (0, 2.64), (1, 1.85), (0, 5.35), (0, 8.05)):
            msh = slice_axis(msh, ax_, val)
        V, F = msh.vertices, msh.faces
        Tq = V[F]; cq = Tq.mean(1); nq = np.cross(Tq[:, 1] - Tq[:, 0], Tq[:, 2] - Tq[:, 0]); nq /= np.linalg.norm(nq, axis=1)[:, None] + 1e-12
        over = np.zeros(len(F), bool)
        for a_, b_ in OPEN:
            th_ = int(np.argmin(b_ - a_)); ax2 = [k for k in range(3) if k != th_]
            k_ = np.abs(nq[:, th_]) > 0.9
            for ax_i in ax2: k_ &= (cq[:, ax_i] > a_[ax_i] + 0.03) & (cq[:, ax_i] < b_[ax_i] - 0.03)
            k_ &= (cq[:, th_] > a_[th_] - 1.2) & (cq[:, th_] < b_[th_] + 0.03)
            over |= k_
        print("facade faces over openings removed:", int(over.sum()))
        F = F[~over]; fac = (V, F)
    if "OKNO PLASTOV" in nmU and "DVE" not in nmU: windows.append((V.min(0), V.max(0)))
    if "PALETY" in nmU:
        mn_, mx_ = V.min(0), V.max(0); th = int(np.argmin(mx_ - mn_)); ax_ = [a for a in range(3) if a != th]
        cc_ = V[F].mean(1); TT_ = V[F]
        nn_ = np.cross(TT_[:, 1] - TT_[:, 0], TT_[:, 2] - TT_[:, 0]); nn_ /= np.linalg.norm(nn_, axis=1)[:, None] + 1e-12
        front_ = np.abs(nn_[:, th]) > 0.9                            # only faces lying in the opening plane can span it
        inner = front_.copy()
        for a in ax_: inner &= (cc_[:, a] > mn_[a] + 0.2) & (cc_[:, a] < mx_[a] - 0.2)
        span = front_.copy()
        for a in ax_: span &= (TT_[:, :, a].max(1) - TT_[:, :, a].min(1)) > 0.35
        F = F[~(inner | span)]
    if not any(k in nmU for k in ("OKNO", "PALETY", "FAS", "ZÁBRADL", "Z\x02RADL")) and "BALK" not in nmU: F = drop_over(V, F)
    if len(F) == 0: continue
    if "EDDOM" in nmU: forecourt = (V, F)
    if "SUPERB BODY" in nmU or "JANT" in nmU:
        CARS.setdefault(path[-3] if len(path) > 2 else "car", {"body": None, "wheels": []})
        if "SUPERB BODY" in nmU: CARS[path[-3]]["body"] = (V, F)
        else: CARS[path[-3]]["wheels"].append((V, F))
        continue
    m = classify(path, V, F)
    for name in np.unique(m):
        if name == "_drop": continue
        buckets.setdefault(name, []).append((V, F[m == name]))
    if "OKNO" in nmU:                                             # explicit dark pane: never see into the building
        mn_, mx_ = V.min(0), V.max(0); ext_ = mx_ - mn_; th = int(np.argmin(ext_))
        lo = mn_ + 0.045; hi = mx_ - 0.045; mid = (mn_[th] + mx_[th]) / 2; lo[th] = mid - 0.004; hi[th] = mid + 0.004
        if (hi - lo).min() > 0: extra.append(("sklo", box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])))
        # dark backing plate just behind the frame: closes the gap between frame and reveal
        bl = mn_ - 0.12; bh = mx_ + 0.12
        ctr_ = (mn_ + mx_) / 2; inward = 1 if ctr_[th] < (4.3 if th == 0 else (4.5 if th == 2 else 0)) else -1
        if inward > 0: bl[th] = mx_[th] + 0.004; bh[th] = mx_[th] + 0.012
        else: bl[th] = mn_[th] - 0.012; bh[th] = mn_[th] - 0.004
        extra.append(("okno_ram", box(bl[0], bh[0], bl[1], bh[1], bl[2], bh[2])))
        WINS.append((mn_.copy(), mx_.copy(), th, inward))

def box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0]); b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); return b
def cyl(p0, p1, r, sec=12):
    return trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=sec)
# window sills (stone, light grey) under street and rear windows below the mansard
ns = 0
for wmn, wmx in windows:
    if wmx[1] > 11.3 or wmn[1] < 0.3: continue
    if wmx[2] < 1.0:
        plane = -0.5 if wmx[0] <= 2.66 else -0.2
        z0, z1 = plane - 0.06, wmn[2]
    elif wmn[2] > 8.5:
        z0, z1 = wmx[2], 9.29
    else: continue
    if z1 - z0 < 0.03: continue
    extra.append(("rimsa", box(wmn[0] - 0.04, wmx[0] + 0.04, wmn[1] - 0.05, wmn[1] + 0.005, z0, z1))); ns += 1
# gutters + downpipes along the mansard eaves (from the classified facade)
Vf, Ff = fac; Tf, nf, cf, af = tri_info(Vf, Ff); mf = facade(Tf, nf, cf)
pl = (mf == "plech") & (cf[:, 0] > 2.7) & (np.abs(nf[:, 1]) < 0.97) & (cf[:, 1] > 11.0)
def fc_height(x, z):
    Vq, Fq = forecourt; Tq, nq, cq, aq = tri_info(Vq, Fq); up = (nq[:, 1] > 0.85) & (np.hypot(cq[:, 0] - x, cq[:, 2] - z) < 0.8)
    return cq[up, 1].max() if up.any() else 0.9
for side in ("ulice",):
    sel = pl & ((cf[:, 2] < 1.5) if side == "ulice" else (cf[:, 2] > 8.0))
    ye = Tf[sel][:, :, 1].min()
    zs = Tf[sel][:, :, 2]; ze = zs.min() if side == "ulice" else zs.max()
    off = -0.08 if side == "ulice" else 0.08
    extra.append(("klempir", cyl([2.7, ye - 0.03, ze + off], [8.75, ye - 0.03, ze + off], 0.07, 10)))
    zp = (-0.2 - 0.07) if side == "ulice" else 9.23 + 0.07
    ybot = fc_height(8.55, -0.6) if side == "ulice" else 1.3
    extra.append(("klempir", cyl([8.58, ye - 0.03, ze + off], [8.58, ye - 0.25, zp], 0.05, 10)))
    extra.append(("klempir", cyl([8.58, ye - 0.25, zp], [8.58, ybot + 0.05, zp], 0.05, 10)))
print("sills", ns, "eaves ok")
# perennial beds (owner: the raised edges of the garden are perennial beds): low clumps on mulch
_GH = np.load(f"{W}/garden_H.npy"); _rp = np.random.default_rng(2812); _ico = trimesh.creation.icosphere(subdivisions=1)
_cl = {k: [] for k in ("trvalky1", "trvalky2", "trvalky3", "trvalky4", "trava_okras", "trava_okras2", "kvet_cerv", "kvet_ruz", "kvet_fial", "kvet_bila", "kvet_zluta")}
_ico0 = trimesh.creation.icosphere(subdivisions=0)
def _blade(base, h, w, lean, rng):                      # tapered, bent grass blade (two triangles + tip)
    d = np.array([np.cos(lean[0]), 0, np.sin(lean[0])]); sd = np.array([-d[2], 0, d[0]])
    p0 = base - sd * w / 2; p1 = base + sd * w / 2; mid = base + np.array([0, h * 0.55, 0]) + d * h * lean[1] * 0.35
    tip = base + np.array([0, h, 0]) + d * h * lean[1]
    V = np.array([p0, p1, mid + sd * w * 0.3, mid - sd * w * 0.3, tip]); F = np.array([[0, 1, 2], [0, 2, 3], [3, 2, 4]])
    return trimesh.Trimesh(V, F, process=False)
# perennial beds, owner (#44): plants with real volume - ornamental grasses, flowering perennials, leafy mounds
for _i in range(2, len(GZ) - 2, 4):
    for _j in range(2, len(GX) - 2, 4):
        if GCODE[_i, _j] != 2 or np.isnan(_GH[_i, _j]): continue
        if _rp.random() < 0.12: continue
        _x = GX[_j] + _rp.uniform(-0.15, 0.15); _z = GZ[_i] + _rp.uniform(-0.15, 0.15); _y = _GH[_i, _j]
        kind = _rp.choice(["trava", "kvet", "list"], p=[0.30, 0.40, 0.30])
        if kind == "trava":                                # fountain of 26-40 blades
            gm = "trava_okras" if _rp.random() < 0.5 else "trava_okras2"; hh = _rp.uniform(0.45, 0.85)
            for _b in range(_rp.integers(26, 41)):
                a_ = _rp.uniform(0, 6.283); r0 = _rp.uniform(0, 0.06)
                base = np.array([_x + r0 * np.cos(a_), _y - 0.02, _z + r0 * np.sin(a_)])
                _cl[gm].append(_blade(base, hh * _rp.uniform(0.6, 1.05), 0.018, (a_, _rp.uniform(0.2, 0.7)), _rp))
        elif kind == "kvet":                               # leafy mound with flower heads on short stems
            _r = _rp.uniform(0.14, 0.24); _h = _rp.uniform(0.6, 0.9)
            _vv = _ico.vertices.copy(); _vv[:, 1] = np.maximum(_vv[:, 1], -0.35)
            _cl[_rp.choice(["trvalky1", "trvalky2"])].append(trimesh.Trimesh(_vv * _r * np.array([1, _h, 1]) * (1 + _rp.uniform(-0.2, 0.2, (len(_vv), 1))) + [_x, _y + _r * _h * 0.3, _z], _ico.faces.copy(), process=False))
            fc = _rp.choice(["kvet_cerv", "kvet_ruz", "kvet_fial", "kvet_bila", "kvet_zluta"], p=[0.15, 0.25, 0.3, 0.15, 0.15])
            for _f in range(_rp.integers(7, 15)):
                a_ = _rp.uniform(0, 6.283); rr = _rp.uniform(0, _r * 1.05)
                fp = np.array([_x + rr * np.cos(a_), _y + _r * _h * 1.2 + _rp.uniform(0.02, 0.22), _z + rr * np.sin(a_)])
                _cl[fc].append(trimesh.Trimesh(_ico0.vertices * _rp.uniform(0.028, 0.05) * np.array([1, 0.6, 1]) + fp, _ico0.faces.copy(), process=False))
        else:                                              # broad-leaved mound (hosta / sage)
            _r = _rp.uniform(0.12, 0.26); _h = _rp.uniform(0.45, 0.8)
            _vv = _ico.vertices.copy(); _vv[:, 1] = np.maximum(_vv[:, 1], -0.35)
            _v = _vv * _r * np.array([1, _h, 1]) * (1 + _rp.uniform(-0.25, 0.25, (len(_vv), 1))) + [_x, _y + _r * _h * 0.3, _z]
            _cl[_rp.choice(["trvalky1", "trvalky2", "trvalky3", "trvalky4"], p=[0.35, 0.3, 0.2, 0.15])].append(trimesh.Trimesh(_v, _ico.faces.copy(), process=False))
for _k, _l in _cl.items():
    if _l: extra.append((_k, trimesh.util.concatenate(_l)))
print("perennial clumps", sum(len(l) for l in _cl.values()))
# fire pit already in the model; hoggin circle around it comes from the garden surface classes
# balcony deck in front of the mansard doors was missing: one could look through the house (#9, #10)
extra.append(("dlazba_balkon", box(2.66, 8.76, 11.30, 11.385, -0.52, 0.71)))
# verge flashing: sheet-metal strip along the mansard edge on the 113-side gable (#12)
_sel = (mf == "plech") & (np.abs(nf[:, 1]) > 0.2) & (Tf[:, :, 0].max(1) > 8.6)
_E = []
for tri in Tf[_sel]:
    for i_ in range(3):
        p_, q_ = tri[i_], tri[(i_ + 1) % 3]
        if p_[0] > 8.6 and q_[0] > 8.6 and np.linalg.norm(p_ - q_) > 0.05: _E.append((p_, q_))
xsd = max(max(p_[0], q_[0]) for p_, q_ in _E) if _E else None
for p_, q_ in _E:
    d_ = q_ - p_; d_[0] = 0; L_ = np.linalg.norm(d_)
    if L_ < 0.05 or abs(d_[1]) / L_ < 0.15 and p_[1] < 11.6: continue
    dn = np.array([0, -d_[2], d_[1]]) / L_
    if dn[1] > 0: dn = -dn
    P0 = np.array([xsd, p_[1], p_[2]]); P1 = np.array([xsd, q_[1], q_[2]])
    Vq = np.array([P0, P1, P1 + dn * 0.22, P0 + dn * 0.22, P0 + [0.025, 0, 0], P1 + [0.025, 0, 0], P1 + dn * 0.22 + [0.025, 0, 0], P0 + dn * 0.22 + [0.025, 0, 0]])
    extra.append(("plech", trimesh.convex.convex_hull(Vq)))
print("verge flashing segments", len(_E))
# verge flashing on the tower roof (117 side) as on the 113 side (#34)
_sel = (mf == "plech") & (np.abs(nf[:, 1]) > 0.2) & (Tf[:, :, 0].min(1) < -0.15)
_E = []
for tri in Tf[_sel]:
    for i_ in range(3):
        p_, q_ = tri[i_], tri[(i_ + 1) % 3]
        if p_[0] < -0.15 and q_[0] < -0.15 and np.linalg.norm(p_ - q_) > 0.05: _E.append((p_, q_))
xsm = min(min(p_[0], q_[0]) for p_, q_ in _E) if _E else None
for p_, q_ in _E:
    d_ = q_ - p_; d_[0] = 0; L_ = np.linalg.norm(d_)
    if L_ < 0.05 or abs(d_[1]) / L_ < 0.15 and p_[1] < 12.4: continue
    dn = np.array([0, -d_[2], d_[1]]) / L_
    if dn[1] > 0: dn = -dn
    P0 = np.array([xsm, p_[1], p_[2]]); P1 = np.array([xsm, q_[1], q_[2]])
    Vq = np.array([P0, P1, P1 + dn * 0.12, P0 + dn * 0.12, P0 - [0.025, 0, 0], P1 - [0.025, 0, 0], P1 + dn * 0.12 - [0.025, 0, 0], P0 + dn * 0.12 - [0.025, 0, 0]])
    extra.append(("plech", trimesh.convex.convex_hull(Vq)))
print("tower verge segments", len(_E))
# window reveals: plaster liner from the facade plane to the frame, no see-through gap (#48)
nrv = 0
for wmn, wmx in windows:
    if wmx[2] > 1.0 or wmx[1] > 11.3: continue
    plane = -0.5 if wmx[0] <= 2.66 else -0.2
    z0, z1 = plane - 0.005, wmn[2] + 0.01
    if z1 - z0 < 0.03: continue
    nb_ = lambda xs_: any((o_[0][0] - 0.06 < xs_ < o_[1][0] + 0.06) and o_[1][2] < 1.0 and min(o_[1][1], wmx[1]) - max(o_[0][1], wmn[1]) > 0.3
                          and not (np.allclose(o_[0], wmn) and np.allclose(o_[1], wmx)) for o_ in windows)
    if not nb_(wmn[0]): extra.append(("rimsa", box(wmn[0], wmn[0] + 0.012, wmn[1], wmx[1], z0, z1)))
    if not nb_(wmx[0]): extra.append(("rimsa", box(wmx[0] - 0.012, wmx[0], wmn[1], wmx[1], z0, z1)))     # not between coupled windows (#81)
    extra.append(("rimsa", box(wmn[0], wmx[0], wmx[1] - 0.012, wmx[1], z0, z1))); nrv += 1
print("reveal liners", nrv)
# window boxes with flowers on the tower windows behind the ornamental railings (#65-#67)
rgf = np.random.default_rng(65)
for wmn, wmx in windows:
    if not (wmx[0] <= 2.7 and wmx[2] < 1.0 and 3.0 < wmn[1] < 11.3): continue
    xa_, xb_ = wmn[0] + 0.06, wmx[0] - 0.06; zf_ = -0.5 - 0.02; zb_ = zf_ + 0.17; yb_ = wmn[1] - 0.03
    extra.append(("truhlik", box(xa_, xb_, yb_, yb_ + 0.17, zf_, zb_)))
    for xx in np.arange(xa_ + 0.06, xb_ - 0.04, 0.09):
        for zz in (zf_ + 0.05, zf_ + 0.12):
            cp_ = np.array([xx + rgf.uniform(-0.03, 0.03), yb_ + 0.2 + rgf.uniform(0, 0.06), zz])
            extra.append((rgf.choice(["zelen", "zelen3"]), trimesh.Trimesh(_ico0.vertices * rgf.uniform(0.05, 0.08) + cp_, _ico0.faces.copy(), process=False)))
    for k in range(int((xb_ - xa_) / 0.045)):                 # petunia / pelargonium flowers, some hanging over the edge
        cp_ = np.array([rgf.uniform(xa_, xb_), yb_ + rgf.uniform(0.1, 0.3), rgf.uniform(zf_ - 0.04, zb_ - 0.02)])
        if cp_[2] < zf_: cp_[1] -= rgf.uniform(0.0, 0.12)
        extra.append((rgf.choice(["kvet_cerv", "kvet_ruz", "kvet_fial", "kvet_bila"], p=[0.4, 0.3, 0.15, 0.15]),
                      trimesh.Trimesh(_ico0.vertices * rgf.uniform(0.025, 0.04) + cp_, _ico0.faces.copy(), process=False)))
# paving strip closing the 3.5 cm crack between the sidewalk (ends z -5.30) and the forecourt (starts z -5.265): walkers fell through it (#89)
_GS = [[-0.1, 0.897], [0.15, 0.8923], [0.4, 0.8902], [0.65, 0.8894], [0.9, 0.8894], [1.15, 0.8947], [1.4, 0.9035], [1.65, 0.897], [1.9, 0.8802], [2.15, 0.8735], [2.4, 0.8735], [2.65, 0.8648], [2.9, 0.8527], [3.15, 0.8498], [3.4, 0.8469], [3.65, 0.8446], [3.9, 0.8446], [4.15, 0.8431], [4.4, 0.8406], [4.65, 0.8396], [4.9, 0.8395], [5.15, 0.8396], [5.4, 0.8392], [5.65, 0.8344], [5.9, 0.8309], [6.15, 0.828], [6.4, 0.8252], [6.65, 0.8223], [6.9, 0.8194], [7.15, 0.8165], [7.4, 0.8136], [7.65, 0.8107], [7.9, 0.8078], [8.15, 0.8049], [8.4, 0.8036], [8.65, 0.8065]]
_gv, _gf = [], []
for _k, (_x, _y) in enumerate(_GS):
    _gv += [[_x, _y + 0.002, -5.315], [_x, _y + 0.002, -5.25], [_x, _y - 0.10, -5.315], [_x, _y - 0.10, -5.25]]
    if _k:
        a_, b_ = 4 * (_k - 1), 4 * _k
        _gf += [[a_, b_, a_ + 1], [a_ + 1, b_, b_ + 1], [a_ + 2, a_ + 3, b_ + 2], [a_ + 3, b_ + 3, b_ + 2], [a_, a_ + 2, b_], [a_ + 2, b_ + 2, b_], [a_ + 1, b_ + 1, a_ + 3], [a_ + 3, b_ + 1, b_ + 3]]
extra.append(("dlazba", trimesh.Trimesh(np.array(_gv), np.array(_gf), process=False)))
# end wall between the bin niche and the planter: no hole into the forecourt wall (#61)
extra.append(("cihla", box(0.10, 0.77, 0.6, 1.97, -4.46, -4.30)))           # flush with the front wall of the niche (#72, #73)
extra.append(("cihla_hlava", box(0.10, 0.77, 1.97, 2.00, -4.46, -4.30)))    # same top (2.00) as the other niche walls, no overhang (#90)
# tiled roof on the pergola rafters (owner #43): asymmetric gable, ridge at z 46.1
def _roofplane(za, ya, zb, yb, x0, x1, th=0.03):
    V = np.array([[x0, ya, za], [x1, ya, za], [x1, yb, zb], [x0, yb, zb]]); V2 = V + [0, th, 0]
    F = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [3, 7, 6], [3, 6, 2], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]])
    return trimesh.Trimesh(np.vstack([V, V2]), F, process=False)
extra.append(("tasky", _roofplane(41.2, 4.73, 46.12, 5.32, -0.05, 8.5)))
extra.append(("tasky", _roofplane(46.1, 5.32, 47.6, 4.84, -0.05, 8.5)))
extra.append(("plech", box(-0.05, 8.5, 5.33, 5.40, 46.0, 46.22)))                       # ridge tile row
# licence plates on cars
import sys; sys.path.insert(0, f"{W}/scripts"); import car_v4 as car_v3
CAR_WHEELS = [(4.472, 1.185, -1.411), (2.948, 1.203, -1.398), (2.925, 1.203, -4.25), (4.449, 1.186, -4.262)]   # Superb in front of the house
DZ_HOUSE = -0.30          # cadastre: street facade at z -0.30 + 0.20 insulation -> -0.50 (STEP had -0.20)
def house_dz(z):          # full shift at/behind the facade, fading to 0 at the sidewalk edge (forecourt slightly compressed)
    z = np.asarray(z, float); return z + DZ_HOUSE * np.clip((z + 5.3) / 5.1, 0, 1)
_cz = np.mean([w[2] for w in CAR_WHEELS]); CAR_WHEELS = [(x, y, z + (house_dz(_cz) - _cz)) for x, y, z in CAR_WHEELS]
for nm_, b_ in car_v3.plates(CAR_WHEELS): extra.append((nm_, b_))
# perennial bed behind the railing instead of the shrubs, outline drawn by the owner = planter outline in the STEP (#95):
# wider by the street, narrowing to the house; corten edging as along the garden paths
FB_X0, FB_Z0, FB_Z1 = 0.13, -4.25, -0.56
_fz = np.linspace(FB_Z0, FB_Z1, 38)
def fb_x(z): return np.interp(z, [-4.25, -3.70, -3.40, -3.10, -2.75, -2.40, -2.05, -0.56], [0.76, 0.76, 0.735, 0.68, 0.595, 0.53, 0.505, 0.50])
_fx = ndimage.gaussian_filter1d(fb_x(_fz), 1.5, mode="nearest")
_fv, _ff = [], []
for _k in range(len(_fz)):                                # soil, slightly domed, on top of the paving
    for _t, _dy in ((0.0, 0.975), (0.5, 1.0), (1.0, 0.975)): _fv.append([FB_X0 + (_fx[_k] - FB_X0) * _t, _dy, _fz[_k]])
    if _k:
        for _c in (0, 1): a_, b_ = 3 * (_k - 1) + _c, 3 * _k + _c; _ff += [[a_, b_, a_ + 1], [a_ + 1, b_, b_ + 1]]
extra.append(("zemina", trimesh.Trimesh(np.array(_fv), np.array(_ff), process=False)))
def _strip(P, y0, y1, th):                                # vertical steel strip along the polyline P (x, z), thickness th to the +x side
    V, F = [], []
    for k, (x, z) in enumerate(P):
        V += [[x, y0, z], [x, y1, z], [x + th, y1, z], [x + th, y0, z]]
        if k:
            a, b = 4 * (k - 1), 4 * k
            for q in range(3): F += [[a + q, b + q, a + q + 1], [a + q + 1, b + q, b + q + 1]]
    n = 4 * (len(P) - 1); F += [[0, 1, 2], [0, 2, 3], [n, n + 2, n + 1], [n, n + 3, n + 2]]
    return trimesh.Trimesh(np.array(V), np.array(F), process=False)
extra.append(("corten", _strip(list(zip(_fx, _fz)), 0.86, 1.01, 0.012)))
for _z in (FB_Z0, FB_Z1): extra.append(("corten", box(FB_X0, float(fb_x(_z)) + 0.012, 0.86, 1.01, _z - 0.006, _z + 0.006)))
_rq = np.random.default_rng(95); _fc = {}
def _fadd(k, m): _fc.setdefault(k, []).append(m)
_z = FB_Z0 + 0.14; _n = 0
while _z < FB_Z1 - 0.10:
    _w = float(fb_x(_z)) - FB_X0; _rows = [0.30, 0.74] if _w > 0.5 else [0.5]
    for _q, _t in enumerate(_rows):
        _x = FB_X0 + _w * _t + _rq.uniform(-0.03, 0.03); _zz = _z + _rq.uniform(-0.03, 0.03) + 0.10 * _q; _y = 0.985
        if _zz > FB_Z1 - 0.10: continue
        kind = ("kvet", "trava", "kvet", "list")[(_n + _q) % 4]; _n += 1
        if kind == "trava":
            gm = "trava_okras" if _rq.random() < 0.5 else "trava_okras2"; hh = _rq.uniform(0.42, 0.62)
            for _b in range(_rq.integers(26, 38)):
                a_ = _rq.uniform(0, 6.283); r0 = _rq.uniform(0, 0.05)
                _fadd(gm, _blade(np.array([_x + r0 * np.cos(a_), _y - 0.02, _zz + r0 * np.sin(a_)]), hh * _rq.uniform(0.6, 1.05), 0.014, (a_, _rq.uniform(0.12, 0.42)), _rq))
            continue
        _r = _rq.uniform(0.11, 0.15); _h = _rq.uniform(0.7, 1.0); _vv = _ico.vertices.copy(); _vv[:, 1] = np.maximum(_vv[:, 1], -0.35)
        _fadd(_rq.choice(["trvalky1", "trvalky2"] if kind == "kvet" else ["trvalky1", "trvalky2", "trvalky3", "trvalky4"]),
              trimesh.Trimesh(_vv * _r * np.array([1, _h, 1]) * (1 + _rq.uniform(-0.2, 0.2, (len(_vv), 1))) + [_x, _y + _r * _h * 0.3, _zz], _ico.faces.copy(), process=False))
        if kind == "kvet":
            fc = ("kvet_fial", "kvet_ruz", "kvet_bila", "kvet_fial", "kvet_cerv", "kvet_zluta")[_n // 2 % 6]
            for _f in range(_rq.integers(10, 17)):
                a_ = _rq.uniform(0, 6.283); rr = _rq.uniform(0, _r)
                _fadd(fc, trimesh.Trimesh(_ico0.vertices * _rq.uniform(0.018, 0.032) * np.array([1, 0.7, 1]) + [_x + rr * np.cos(a_), _y + _r * _h * 1.15 + _rq.uniform(0.02, 0.16), _zz + rr * np.sin(a_)], _ico0.faces.copy(), process=False))
    _z += 0.215
for _k, _l in _fc.items(): extra.append((_k, trimesh.util.concatenate(_l)))
print("front perennial bed plants", _n)
# sectional garage door, black, set flush right behind the reveal (closes the opening, no see-through gap)
for k in range(4):
    y0_, y1_ = -0.02 + k * 0.48, -0.02 + (k + 1) * 0.48 - 0.012
    extra.append(("vrata", box(5.40, 7.98, y0_, min(y1_, 1.93), -0.185, -0.15)))
extra.append(("vrata_spara", box(5.40, 7.98, -0.03, 1.93, -0.15, -0.12)))     # dark backing visible in the panel joints
extra.append(("dlazba", box(5.36, 8.02, -0.06, 0.005, -0.36, -0.12)))     # paving runs to the door
# ---- curtains / blinds behind the glass (glass is semi-transparent in the viewer) ----
rgw = np.random.default_rng(115)
for mn_, mx_, th, inward in WINS:
    lat = 0 if th == 2 else 2
    d = (mx_[th] - 0.006) if inward > 0 else (mn_[th] + 0.006)
    a0, a1 = mn_[lat] + 0.05, mx_[lat] - 0.05; y0w, y1w = mn_[1] + 0.05, mx_[1] - 0.05
    if a1 - a0 < 0.2 or y1w - y0w < 0.3: continue
    st = rgw.integers(0, 4)
    def strip(p, q, ya, yb, dd, nm):
        lo = [0, ya, 0]; hi = [0, yb, 0]; lo[lat], hi[lat] = p, q; lo[th], hi[th] = dd - 0.002, dd + 0.002
        extra.append((nm, box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])))
    if st in (0, 1):
        cov = 0.3 if st == 0 else 1.0
        for (p0, p1) in (((a0, a0 + (a1 - a0) * cov), (a1 - (a1 - a0) * cov, a1)) if st == 0 else ((a0, a1),)):
            for k, xx in enumerate(np.arange(p0, p1 - 1e-3, 0.07)):
                strip(xx, min(xx + 0.07, p1), y0w, y1w, d - inward * 0.012 * (k % 2), "zaclona")
    elif st == 2:
        yb_ = y1w - (y1w - y0w) * rgw.uniform(0.2, 0.5)
        strip(a0, a1, yb_, y1w, d, "zaluzie")
# ---- the STEP sheet carries raised seam strips every ~1 m that read as extra / doubled seams: drop them (#30, #82) ----
_ns = 0
for _k, (V_, F_) in enumerate(buckets["plech"]):
    T_ = V_[F_]; c_ = T_.mean(1); xe = T_[:, :, 0].max(1) - T_[:, :, 0].min(1)
    L_ = np.stack([np.linalg.norm(T_[:, i] - T_[:, (i + 1) % 3], axis=1) for i in range(3)], 1).max(1)
    strip = (xe < 0.06) & (L_ > 0.3) & (c_[:, 1] > 11.3) & (c_[:, 1] < 14.45) & (c_[:, 0] > 0.0) & (c_[:, 0] < 8.45) & (np.abs(c_[:, 0] - 2.66) > 0.08)
    if strip.any(): buckets["plech"][_k] = (V_, F_[~strip]); _ns += int(strip.sum())
for _k, (V_, F_) in enumerate(buckets["rimsa"]):                 # the same strips on the tower roof were classified as trim (white lines)
    T_ = V_[F_]; c_ = T_.mean(1); xe = T_[:, :, 0].max(1) - T_[:, :, 0].min(1)
    L_ = np.stack([np.linalg.norm(T_[:, i] - T_[:, (i + 1) % 3], axis=1) for i in range(3)], 1).max(1)
    strip = (xe < 0.06) & (L_ > 0.3) & (c_[:, 1] > 12.2) & (c_[:, 1] < 14.45) & (c_[:, 0] > 0.3) & (c_[:, 0] < 2.62)
    if strip.any(): buckets["rimsa"][_k] = (V_, F_[~strip]); _ns += int(strip.sum())
print("seam strip faces removed", _ns)
# ---- standing seams on the sloped metal roof (visualization: vertical seams every ~0.5 m) ----
from shapely.geometry import Polygon as SPoly, LineString as SLine
from shapely.ops import unary_union as sunion
Vp = np.vstack([V for V, F in buckets["plech"]]); Fp = np.vstack([F + o for (V, F), o in zip(buckets["plech"], np.cumsum([0] + [len(V) for V, F in buckets["plech"]])[:-1])])
Tp, np_, cp_, ap_ = tri_info(Vp, Fp)
slope = (np_[:, 1] > 0.15) & (np_[:, 1] < 0.97) & (ap_ > 1e-5)
keys = np.round(np_[slope] * 20).astype(int); seams = 0
for key in []:                       # the sheet already has its seams in the model: added ones doubled them (#30, #82)
    idx = np.where(slope)[0][(keys == key).all(1)]
    if ap_[idx].sum() < 0.8: continue
    nrm = np_[idx].mean(0); nrm /= np.linalg.norm(nrm)
    fall = np.array([0, -1.0, 0]) - nrm * (-nrm[1]); fall /= np.linalg.norm(fall)
    acr = np.cross(nrm, fall); org = cp_[idx[0]]
    for plane_off in np.unique(np.round((cp_[idx] - org) @ nrm, 2)):
        sel = idx[np.abs((cp_[idx] - org) @ nrm - plane_off) < 0.02]
        polys = [SPoly([((p - org) @ acr, (p - org) @ fall) for p in Tp[i]]).buffer(0.002) for i in sel]
        reg = sunion(polys).buffer(-0.04)
        if reg.is_empty: continue
        u0, v0, u1, v1 = reg.bounds
        for u in np.arange(u0 + 0.25, u1, 0.52):
            seg = reg.intersection(SLine([(u, v0 - 1), (u, v1 + 1)]))
            for g in getattr(seg, "geoms", [seg]):
                if g.is_empty or g.length < 0.3: continue
                (ua, va), (ub, vb) = g.coords[0], g.coords[-1]
                pa = org + nrm * plane_off + acr * ua + fall * va; pb = org + nrm * plane_off + acr * ub + fall * vb
                L_ = np.linalg.norm(pb - pa); bx = trimesh.creation.box([0.022, 0.028, L_])
                M_ = np.eye(4); M_[:3, 0] = acr; M_[:3, 1] = nrm; M_[:3, 2] = (pb - pa) / L_; M_[:3, 3] = (pa + pb) / 2 + nrm * 0.014
                bx.apply_transform(M_); extra.append(("plech", bx)); seams += 1
print("standing seams", seams)
for name, msh in extra:
    key = "spz" if name.startswith("spz") else name
    buckets.setdefault(key, []).append((msh.vertices, msh.faces))

SIMPL = {"zabradli": 0.25, "kov_pozink": 0.6, "clovek": 0.7, "mulc": 0.5, "zidka": 0.5}
sc = trimesh.Scene(); stats = {}
for name, parts in buckets.items():
    texname, col, met, rou = MAT[name]
    if texname is None:
        mesh = trimesh.util.concatenate([trimesh.Trimesh(V, F, process=False) for V, F in parts])
        mesh.remove_unreferenced_vertices()
        if name in SIMPL:
            vv, ff = fast_simplification.simplify(mesh.vertices.astype(np.float32), mesh.faces.astype(np.int32), target_reduction=SIMPL[name])
            mesh = trimesh.Trimesh(vv, drop_over(vv.astype(float), ff, back=0.4), process=False)
        mat = PBRMaterial(name=name, baseColorFactor=np.array(col + [1.0], dtype=float), metallicFactor=met, roughnessFactor=rou, doubleSided=True)
        mesh.visual = TextureVisuals(material=mat)
    elif name == "spz":
        Ts = np.vstack([V[F] for V, F in parts]); n = np.cross(Ts[:, 1] - Ts[:, 0], Ts[:, 2] - Ts[:, 0])
        xs = Ts[:, :, 0]; ys = Ts[:, :, 1]
        UV = np.zeros((len(Ts), 3, 2))
        for i in range(len(Ts)):
            # each plate box: map its x/y extent of the whole box; find box by proximity (8 boxes small) -> use face bbox per plate
            pass
        # simple: per plate, u from x within plate, v from y within plate
        allv = Ts.reshape(-1, 3); UVf = []
        for k in range(0, len(Ts), 12):
            blk = Ts[k:k + 12]; bmn = blk.reshape(-1, 3).min(0); bmx = blk.reshape(-1, 3).max(0)
            uu = (blk[:, :, 0] - bmn[0]) / (bmx[0] - bmn[0]); vv = 1 - (blk[:, :, 1] - bmn[1]) / (bmx[1] - bmn[1])
            if blk[:, :, 2].mean() < -2: uu = 1 - uu
            UVf.append(np.stack([uu, vv], -1))
        UV = np.vstack(UVf).reshape(-1, 2)
        mesh = trimesh.Trimesh(Ts.reshape(-1, 3), np.arange(len(Ts) * 3).reshape(-1, 3), process=False)
        mesh.visual = TextureVisuals(uv=UV, material=PBRMaterial(name=name, baseColorTexture=tex("spz"), metallicFactor=0, roughnessFactor=0.5, doubleSided=True))
    else:
        Ts = np.vstack([V[F] for V, F in parts])
        n = np.cross(Ts[:, 1] - Ts[:, 0], Ts[:, 2] - Ts[:, 0]); ax = np.argmax(np.abs(n), 1)
        u = np.where(ax[:, None] == 0, Ts[:, :, 2], Ts[:, :, 0])
        v = np.where(ax[:, None] == 1, Ts[:, :, 2], Ts[:, :, 1])
        sgn = np.sign(n[np.arange(len(n)), ax])[:, None]; u = np.where(ax[:, None] == 1, u, u * np.where(ax[:, None] == 0, -sgn, sgn))
        tile = tiles[texname]
        tu, tv = (tile if isinstance(tile, list) else [tile, tile])
        UV = np.stack([u / tu, v / tv], -1).reshape(-1, 2)
        mesh = trimesh.Trimesh(Ts.reshape(-1, 3), np.arange(len(Ts) * 3).reshape(-1, 3), process=False)
        rt = rtex(texname)
        mat = PBRMaterial(name=name, baseColorTexture=tex(texname), normalTexture=ntex(texname), baseColorFactor=np.array(col + [1.0], dtype=float),
                          metallicRoughnessTexture=rt, metallicFactor=(1.0 if rt is not None else met), roughnessFactor=(1.0 if rt is not None else rou), doubleSided=True)
        mesh.visual = TextureVisuals(uv=UV, material=mat)
    if name != "spz":                                   # house to the street line: facade with 20 cm ETICS on the KN line
        vv = mesh.vertices.copy(); vv[:, 2] = house_dz(vv[:, 2]); mesh.vertices = vv
    sc.add_geometry(mesh, node_name=name, geom_name=name); stats[name] = len(mesh.faces)
res_car, _, _ = car_v3.build_world(CAR_WHEELS)           # procedural Superb B9 L&K (garage car is behind the closed door: omitted)
for name, Vc, Nc in res_car:
    texname, col, met, rou = MAT[name]
    mesh = trimesh.Trimesh(Vc, np.arange(len(Vc)).reshape(-1, 3), process=False); mesh.vertex_normals = Nc
    mesh.visual = TextureVisuals(material=PBRMaterial(name=name, baseColorFactor=np.array(col + [1.0], dtype=float), metallicFactor=met, roughnessFactor=rou, doubleSided=True))
    sc.add_geometry(mesh, node_name=f"auto0_{name}", geom_name=f"auto0_{name}"); stats[f"auto0_{name}"] = len(mesh.faces)
print(stats)
sc.export(f"{W}/viz/house_v6.glb")
