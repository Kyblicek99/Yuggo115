"""House GLB with realistic materials: per-face material classification + box-projected UVs (metres / tile)."""
import lzma, pickle, json, numpy as np, trimesh, zlib
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals
W = "."
import sys; sys.path.insert(0, f"{W}/scripts"); import sirka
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
    m[s & (az > 0.9) & (z < -0.21) & (y > 1.17) & (y < 1.747)] = "rimsa"           # panel between the two bands of the plinth has the texture of the bands (#167)
    m[s & (y < 1.18) & (z < 0.02) & (m == "omitka")] = "rimsa"                       # wall below the plinth panel, next to the garage (#229)
    gar = (az > 0.97) & (x > 5.39) & (x < 7.98) & (y < 1.85) & (z > -0.15) & (z < 0.05)      # not the scraps of the wall in the corners of the opening, they are plaster (#321)
    m[gar] = "vrata"
    t = street & tower
    m[t] = "rimsa"
    m[t & (az > 0.97) & (z < -0.45) & (z > -0.512)] = "cihla"
    m[t & (ax > 0.97) & ((x > 2.5) | (x < -0.2))] = "cihla"
    m[t & (y < 1.72) & (y > 1.1) & (x > 1.9) & (T[:, :, 2].min(1) < -0.505)] = "rimsa"
    m[t & (ax > 0.97) & (x > 2.6) & (y < 1.76)] = "rimsa"                             # side of the pillar next to the garage: bands and plinth all the way round (#322)
    m[tower & (ax > 0.97) & (x > 2.5) & (y > 11.3) & (y < 12.15) & (z < 1.2)] = "cihla"     # tower side above the balcony (#64)
    # rear / elsewhere
    r = ~street
    m[r & (ay > 0.97)] = "rimsa"
    m[r & (ax > 0.97) & (x > -0.2) & (x < 8.7)] = "rimsa"
    m[tower & (ax > 0.97) & (x > 2.5) & (y > 11.3) & (y < 14.0) & (z < 0.75) & (z > -0.45)] = "cihla"      # whole side of the tower above the balcony, up to the dormer front (#146)
    # roofs
    roofish = ay > 0.2                                   # only the sloped / horizontal roof surfaces are metal
    m[(y > 11.35) & ~tower & roofish] = "plech"
    m[tower & (y > 12.15) & roofish] = "plech"
    m[(y > 11.35) & ~tower & ~roofish & (m == "rimsa") & (ax > 0.97)] = "omitka"
    for a_, b_ in OPEN:                                   # hoods over windows / doors: their top is flashed with sheet metal
        if b_[1] > 11.3 or b_[2] > 1.0: continue
        hood = (n[:, 1] > 0.5) & (y > b_[1] - 0.02) & (y < b_[1] + 0.6) & (x > a_[0] - 0.35) & (x < b_[0] + 0.35) & (z < a_[2] + 0.12)              # up to the wall (#172)
        m[hood & (y < 11.2)] = "plech"
    m[tower & (ax > 0.97) & (y > 12.15) & (x < 0.4)] = "omitka"                # tower gable: plaster; only a narrow verge flashing at the roof edge (#33, #34, #80)
    m[(z > 9.3) & (y < 11.7) & (m == "plech")] = "rimsa"                       # rear cornice (#36)
    m[(y > 14.52) & (ay < 0.5) & (x > 0.25) & (x < 2.3)] = "cihla"             # brick chimney stack on the roof (#57)
    # dormer cheeks of the mansard are sheet metal (#11)
    m[(y > 11.35) & (ax > 0.97) & (x > 2.75) & (x < 8.6) & (z > 0.3) & (z < 3.0) & (m == "omitka")] = "plech"
    e_ = np.linalg.norm(T - np.roll(T, 1, 1), axis=2); lng = e_.max(1); wid = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / (lng + 1e-9)
    sx = np.ptp(T[:, :, 0], axis=1)
    top = (y > 14.3) & (n[:, 1] > 0.97)
    m[top] = "plech"; m[top & (np.abs(y - 14.49) < 0.03)] = "strecha_kacirek"      # gravel on the flat roof (owner, 1.0.81)
    zmx = T[:, :, 2].max(1)                                                    # rear wall plane at z 10.20
    m[(z > 10.212) & (zmx < 10.5) & (y > 3.0) & (y < 13.995)] = "rimsa"        # everything standing out of the rear wall is one cornice: front, underside and ends (#109-#111)
    m[(z > 9.0) & (y > 14.0) & (y < 14.335) & (ay < 0.5)] = "omitka"           # box under the roof edge: plaster (#113)
    m[(z > 1.0) & (y > 14.335) & (y < 14.545) & (ay < 0.5)] = "plech"          # roof edge flashed all round (#112)
    m[(y > 15.012) & (x > 0.25) & (x < 2.3)] = "plech"                          # flue pots (#108)
    m[(y > 14.53) & (y < 14.60) & np.isin(m, ("omitka", "rimsa"))] = "plech"                                             # seams on the side rims
    m[(y > 11.45) & ((z < 1.7) | (y > 14.3)) & (lng > 0.08) & (wid < 0.06) & (sx < 0.06) & (np.isin(m, ("omitka", "rimsa")) | ((m == "cihla") & (y > 14.5) & (z < 1.9)))] = "plech"      # standing seams are sheet metal on all their faces (#148)
    m[(m == "cihla") & (ax > 0.97) & (x > 2.55) & (x < 2.72) & (y > 13.35)] = "plech"      # edge of the tower roof next to the dormers: no brick strip above the sheet
    m[tower & (ax > 0.97) & (x < -0.15) & (y > 11.35) & (y < 14.28) & (m == "plech")] = "omitka"      # slivers of the gable wall are plaster too, the verge has its own flashing (#264)
    m[(z > 9.9) & (z < 10.6) & (y > 11.6) & (y < 12.7) & (m == "plech")] = "rimsa"                 # window sills towards the garden have the finish of the cornices (#265, #266)
    m[(z > 0.3) & (z < 0.4) & (y > 13.7) & (y < 13.9) & (az > 0.97) & (x > 2.7)] = "plech"         # front edge of the dormer roofs, the gutter hangs on it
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
GCODE[(_gx > 4.3) & (_gz < 10.15)] = 4                                         # under the balcony, no lawn (#38, #39): river pebbles, too dry and shady for plants (#116, #117)
GCODE[(_gx > 5.95) & (_gx < 7.9) & (_gz < 15.6)] = 1            # ramp between the brick walls: paving, no beds (#37)
GCODE[(_gx > 0.6) & (_gx < 3.3) & (_gz < 11.0) & (GCODE == 1)] = 2             # bed in front of the basement window, not paving (#40)
GCODE[(_gx > 0.2) & (_gx < 3.3) & (_gz < 10.2) & (GCODE == 0)] = 2             # perennial bed along the rear wall, no lawn strip (#86)
GCODE[(_gz > 44) & (GCODE == 0)] = 3                                         # the last lawn is hoggin now (#203)
def _majority(T, m, ay):                                  # single faces across the edging take over the surface of their neighbours (#118)
    up = np.where(ay >= 0.5)[0]; E = {}
    for i in up:
        q = [tuple(np.round(p, 3)) for p in T[i]]
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault(tuple(sorted((q[a], q[b]))), []).append(i)
    N = {i: set() for i in up}
    for l in E.values():
        for i in l: N[i].update(k for k in l if k != i)
    o = m.copy(); ch = 0
    for i in up:
        s = {m[k] for k in N[i]}
        if len(s) == 1 and m[i] not in s: o[i] = s.pop(); ch += 1
    print("garden faces matched to their neighbours", ch); return o
def garden_mat(T, n, c):
    """owner's notes: S-path = same paving as the forecourt, raised edges = perennial beds, circle round the fire pit = hoggin"""
    j = np.clip(np.round((c[:, 0] - GX[0]) / 0.08).astype(int), 0, len(GX) - 1); i = np.clip(np.round((c[:, 2] - GZ[0]) / 0.08).astype(int), 0, len(GZ) - 1)
    k = GCODE[i, j]; ay = np.abs(n[:, 1])
    m = np.array(["trava", "dlazba", "mulc", "mlat", "kacirek"], dtype=object)[k]
    ramp = (c[:, 0] > 5.95) & (c[:, 0] < 7.9) & (c[:, 2] > 10.1) & (c[:, 2] < 15.6)
    m[ramp] = "dlazba"
    m = _majority(T, m, ay)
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
        if nm.startswith("ZAHRADA"):
            m = garden_mat(T, n, c); m[(c[:, 1] > 2.0) & (c[:, 1] < 2.3) & (c[:, 2] < 10.6) & (c[:, 0] > 3.6)] = "_drop"      # second slab right under the balcony: left over from another version of the model (#115)
            return m
        if "KOTVA" in nm and 42.8 < V[:, 2].mean() < 43.2 and V[:, 1].min() > 3.1: return one("_drop")      # post base left hanging in the air (#346)
        if len(path) > 3 and path[3] == "NAUO795": return one("kov_pozink" if "KOTVA" in nm else "drevo")
        if "LAVICE" in nm: return one("_drop")      # block bench by the fire, copies of the front log bench stand there instead (#374)
        if len(path) > 3 and path[3] == "NAUO801": return one("drevo")
        if "OHNI" in nm: return one("kov_cerny")
        if "WORKER" in nm: return one("_drop")      # postavu kreslí prohlížeč z modely/clovek.glb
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
    if "WORKER" in nm: return one("_drop")      # postavu kreslí prohlížeč z modely/clovek.glb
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
    "plech": ("plech", [0.78, 0.78, 0.78], 0.3, 0.5), "strecha_kacirek": ("kacirek_strecha", [1, 1, 1], 0, 0.85), "trava": ("trava", [0.68, 0.80, 0.78], 0, 1),
    "corten": (None, [0.40, 0.16, 0.06], 0.35, 0.78), "zemina": ("zemina", [1, 1, 1], 0, 1), "dlazba": ("dlazba_user", [1, 1, 1], 0, 0.88), "vrata": (None, [0.022, 0.023, 0.025], 0.1, 0.55), "vrata_spara": (None, [0.006, 0.006, 0.007], 0, 0.9),
    "drevo": ("drevo", [1, 1, 1], 0, 0.85), "drevo_mustek": ("drevo", [1.35, 1.22, 1.02], 0, 0.8), "mustek_podklad": (None, [0.035, 0.028, 0.022], 0, 1), "solar": ("solar", [1, 1, 1], 0.2, 0.25),
    "malta": (None, [0.52, 0.485, 0.43], 0, 0.95), "cihla_kus0": ("cihla_kus", [0.95, 0.9, 0.88], 0, 0.9), "cihla_kus1": ("cihla_kus", [0.84, 0.76, 0.75], 0, 0.9),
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
    
    "zelen": (None, [0.2, 0.33, 0.14], 0, 0.9), "sloup_zb": ("beton_sloup", [1, 1, 1], 0, 0.8), "mlat": ("mlat_zahrada", [1, 1, 1], 0, 0.95), "kacirek": ("kacirek", [1, 1, 1], 0, 0.8), "kacirek1": (None, [0.62, 0.59, 0.54], 0, 0.75), "kacirek2": (None, [0.45, 0.43, 0.41], 0, 0.75), "kacirek3": (None, [0.72, 0.68, 0.60], 0, 0.75), "mulc": ("mulc", [1, 1, 1], 0, 0.97), "zidka": ("cihla", [1, 1, 1], 0, 0.92), "trvalky1": (None, [0.17, 0.25, 0.11], 0, 0.95), "trvalky2": (None, [0.28, 0.31, 0.16], 0, 0.95), "trvalky3": (None, [0.33, 0.29, 0.34], 0, 0.95), "trvalky4": (None, [0.50, 0.44, 0.28], 0, 0.95), "dlazba_balkon": ("dlazba_user", [1, 1, 1], 0, 0.88), "clovek": (None, [0.6, 0.6, 0.6], 0, 0.9), "ostatni": (None, [0.86, 0.85, 0.82], 0, 0.9),
}

import fast_simplification
from scipy import ndimage
def slice_axis(mesh, axis, val):
    nrm = np.zeros(3); nrm[axis] = 1; org = np.zeros(3); org[axis] = val
    a = trimesh.intersections.slice_mesh_plane(mesh, nrm, org, cap=False)
    b = trimesh.intersections.slice_mesh_plane(mesh, -nrm, org, cap=False)
    return trimesh.util.concatenate([m for m in (a, b) if m is not None and len(m.faces)])
ZED113 = .40; CIH = []; CARS = {}; OPEN = [(mn_, mx_) for path_, V_, F_ in P if len(F_) and "OKNO" in path_[-1].upper() for mn_, mx_ in [(V_.astype(float).min(0) / 1000, V_.astype(float).max(0) / 1000)]]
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
# objects moved by the owner in the viewer (#128, #129, #130)
POSUN = [(lambda n, p: len(p) > 3 and p[3] == "NAUO801", [.295, -.015, -.141]), (lambda n, p: "OHNI" in n, [.081, .044, .891])]
SLOUPY, SLOUP_Z, SLOUP_R = (.18, 4.65, 8.30), 9.575 + .30, .175                             # round concrete columns, the same axes as in konstrukce.js (model z = scene z + 0.30)
def bok_zabradli(V, F):
    """side railing of a garden balcony divided anew: whole ornaments between the wall post, the column and the corner post, rails end in the concrete (#257)"""
    T = V[F]; z0 = T[..., 2].min(); y0 = T[..., 1].min(); d = 0 if T[..., 0].mean() < 6 else .118; h = np.sqrt(SLOUP_R ** 2 - d * d); f1, f2 = SLOUP_Z - h, SLOUP_Z + h; k = z0 + .058, z0 + .866
    def cut(a, b, m=None):
        q = trimesh.Trimesh(V, F if m is None else F[m], process=False)
        for o, n_ in ((a, 1), (b, -1)): q = q.slice_plane([0, 0, o], [0, 0, n_], cap=False)
        return q.vertices[q.faces]
    zl, zh = T[..., 2].min(1) - z0, T[..., 2].max(1) - z0; orn = (zl > .0685) & (zh < .1905) & (np.abs(T[..., 0] - T[..., 0].mean()).max(1) < .009); O = T[orn]; o_ = z0 + .1295
    kol = cut(z0 + .1905, z0 + .2045); kol = kol; prut = cut(z0 + .0800, z0 + .1890, ~orn); a_, b_ = z0 + .0800, z0 + .1890
    out = [cut(z0 - 1, z0 + .0735, ~orn), cut(z0 + .8505, z0 + 2, ~orn)]
    def dil(p, q, n_, kraj):
        """n_ ornaments between p and q, baluster between them; kraj: the rails run to p and q"""
        r = prut.copy(); r[..., 2] = kraj[0] + (r[..., 2] - a_) / (b_ - a_) * (kraj[1] - kraj[0]); out.append(r); w = (q - p) / n_; m = np.clip((w - .015) / .1215, .85, 1.12)
        for i in range(n_):
            o = O.copy(); o[..., 2] = p + w * (i + .5) + (o[..., 2] - o_) * m; out.append(o)
            if i: b = kol.copy(); b[..., 2] += p + w * i - (z0 + .1975); out.append(b)
    dil(k[0], f1, max(1, round((f1 - k[0]) / .135)), (z0 + .0735, f1 + .02)); dil(f2, k[1], 1, (f2 - .02, z0 + .8505)); T = np.concatenate(out)
    return T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3)
# garage ramp: 11 courses of whole 60 x 41 cm slabs, every course is flat and the slope changes only in the joints; weights = slope of each course (owner, #320, #342, #355)
NAJ_Z = np.linspace(-5.315, -.45, 12); NAJ_W = np.array([.33, .67] + [1.] * 8 + [.75]); NAJ_H = .822; NAJ_Y = NAJ_H * (1 - np.concatenate([[0], np.cumsum(NAJ_W)]) / NAJ_W.sum())
def naj_y(x, z):          # the top edge follows the sidewalk, its cross fall fades evenly down the ramp
    hx = np.interp(x, [5.15, 5.4, 5.9, 6.4, 6.9, 7.4, 7.9, 8.4], [.8396, .8392, .8309, .8252, .8194, .8136, .8078, .8036]); return np.interp(z, NAJ_Z, NAJ_Y) + (hx - NAJ_H) * np.clip((NAJ_Z[-1] - z) / (NAJ_Z[-1] - NAJ_Z[0]), 0, 1)
def naj_uv(T, UV):        # each course shows one course of the texture, half a slab at one wall and then at the other
    c = T.mean(1); nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = (np.abs(nn[:, 1]) > .85 * np.linalg.norm(nn, axis=1)) & (c[:, 0] > 5.07) & (c[:, 0] < 8.39) & (c[:, 2] > NAJ_Z[0] - .001) & (c[:, 2] < NAJ_Z[-1]) & (c[:, 1] < 1)
    r = np.clip(np.searchsorted(NAJ_Z, c[:, 2]) - 1, 0, 10); B = np.array([0, 298, 578, 880, 1180]) / 1181.
    q = np.array([(0, 0), (1, 0), (2, .5), (3, .5), (0, .5), (1, .5), (2, 0), (3, 0), (0, 0), (1, 0), (2, .5)]); s = q[r, 0].astype(int); w = (T[..., 2] - NAJ_Z[r][:, None]) / (NAJ_Z[1] - NAJ_Z[0])
    U = np.stack([(T[..., 0] - 5.077) / 1.2 + q[r, 1][:, None], B[s][:, None] + w * (B[s + 1] - B[s])[:, None]], -1); UV = UV.reshape(-1, 3, 2); UV[k] = U[k]; print("ramp faces", int(k.sum())); return UV.reshape(-1, 2)
def najezd(V, F):
    """reshapes the ramp of the STEP model, model z = scene z + 0.30 at the house, the same at the sidewalk"""
    T = V[F]; z1 = NAJ_Z[-1]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    k = (n[:, 1] > .85) & (T[..., 0].min(1) > 5.07) & (T[..., 0].max(1) < 8.39) & (T[..., 2].max(1) < z1 + .02)
    from embreex import rtcore_scene as rs_; from embreex.mesh_construction import TriangleMesh as TM_
    U = T[k]; sc_ = rs_.EmbreeScene(); TM_(sc_, U.astype("f4")); zu = float(U[..., 2].min())
    def old(x, z):                                                                  # the surface before the change, 2 mm inside its outline
        o = np.stack([np.clip(x, 5.079, 8.375), np.full(len(x), 3.), np.clip(z, zu + .002, z1 - .002)], 1).astype("f4"); return 3. - sc_.run(o, np.repeat([[0, -1, 0]], len(x), 0).astype("f4"), query="DISTANCE")
    r_ = (T[..., 0].min(1) > 5.07) & (T[..., 0].max(1) < 8.39); V0, F0 = V, F[~r_]; msh = trimesh.Trimesh(V, F[r_], process=False)      # only the ramp is cut, the paving next to it keeps its faces
    for z in NAJ_Z[1:]: msh = slice_axis(msh, 2, z)
    V = np.array(msh.vertices); m = (V[:, 0] > 5.07) & (V[:, 0] < 8.39) & (V[:, 2] < z1 + 1e-6) & (np.abs(V[:, 1] - old(V[:, 0], V[:, 2])) < .008)
    V[m, 1] = naj_y(V[m, 0], V[m, 2]); print("garage ramp: vertices moved", int(m.sum())); return np.concatenate([V0, V]), np.concatenate([F0, np.asarray(msh.faces) + len(V0)])
import sys as _sys; _sys.path.insert(0, f"{W}/scripts"); import pergola
WINS = []; buckets = {}; extra = []; fac = None; windows = []; forecourt = None
for path, V, F in P:
    if len(F) == 0: continue
    V = V.astype(np.float64) / 1000
    mn, mx = V.min(0), V.max(0)
    g_ = len(path) > 2 and path[2] == "NAUO638"
    nmU = path[-1].upper()
    if g_ and nmU.startswith("STROM"): continue
    if "FERI" in nmU: continue                                                      # old lamps under the hoods, the viewer draws the new ones (#164, #165)
    if len(path) == 3 and path[1] in ("NAUO84", "NAUO91") and "RADL" in nmU: V, F = bok_zabradli(V, F)
    if g_ and len(path) > 3 and path[3] == "NAUO795" and "KOTVA" not in nmU: V, F = pergola.vyrez_drevo(V, F)      # battens and rafters end at the opening for the walnut (#351)
    plot_ = False
    if nmU.startswith("PL") and "EK" in nmU and len(nmU) < 8 and mx[2] < -.7 and mx[0] - mn[0] < .1:      # fences on the side walls in front stand in the middle of the wall head (#403)
        V = V + [(.016 if mx[0] < 4 else 8.477) - (mn[0] + mx[0]) / 2, 0, 0]; plot_ = True      # the walls keep their place, so the fence must not go through sirka.venku either
    if nmU.startswith("SLOUPEK"): continue                                          # posts under the balcony removed (#131)
    for q_, d_ in POSUN: 
        if g_ and q_(nmU, path): V = V + d_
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
    if "EDDOM" in nmU: V, F = najezd(V, F); forecourt = (V, F)
    if nmU.startswith("PL") and nmU.endswith("EK") and mn[0] > 8.4 and mx[2] < 0: V = V + [0, ZED113, 0]
    if "EDDOM" in nmU:                                                 # our wall towards 113 rises above the neighbour's raised yard (1.355), which was seen from below (#399)
        k_ = (V[:, 0] > 8.3) & (V[:, 0] < 8.65) & (V[:, 2] < -.2) & (np.abs(V[:, 1] - 1.1) < .012)
        if k_.any(): V = V.copy(); V[k_, 1] += ZED113; print("wall to 113 raised", nmU, int(k_.sum()))
    if "SUPERB BODY" in nmU or "JANT" in nmU:
        CARS.setdefault(path[-3] if len(path) > 2 else "car", {"body": None, "wheels": []})
        if "SUPERB BODY" in nmU: CARS[path[-3]]["body"] = (V, F)
        else: CARS[path[-3]]["wheels"].append((V, F))
        continue
    m = classify(path, V, F)
    if len(path) > 2 and nmU.startswith("ZAHRADA"): ZAHR = (V, F, m); _kt = V[F[(m == "kacirek") & (tri_info(V, F)[1][:, 1] > 0.5)]]
    for name in np.unique(m):
        if name == "_drop": continue
        dum_ = not g_ and not plot_ and not any(k in nmU for k in ("EDDOM", "POPELNICE", "STROMEK"))
        buckets.setdefault(name, []).append((sirka.venku(V) if dum_ else V, F[m == name]))      # width of the house from the survey
        if name.startswith("cihla_kus"): CIH.append((V.min(0), V.max(0)))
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
    # no gutter along the balcony edge: it doubled the cornice (#145); the pipe drains the balcony through the cornice
    zp = (-0.2 - 0.07) if side == "ulice" else 9.23 + 0.07
    ybot = fc_height(8.55, -0.6) if side == "ulice" else 1.3
print("sills", ns, "eaves ok")
# steel edging between lawn / hoggin and the beds, as high as the one along the path (#133)
_NAD = .055; _Vz, _Fz, _mz = ZAHR; _Tz, _nz, _cz, _ = tri_info(_Vz, _Fz)
_Hg = np.load(f"{W}/garden_H.npy"); _Hg = np.where(np.isnan(_Hg), -9, _Hg)
def _kod(x, z, r):                                          # which surfaces lie within r of the point
    i0, i1 = int((z - r - GZ[0]) / .08), int((z + r - GZ[0]) / .08) + 2; j0, j1 = int((x - r - GX[0]) / .08), int((x + r - GX[0]) / .08) + 2
    a = slice(max(i0, 0), i1), slice(max(j0, 0), j1); k = np.hypot(_gx[a] - x, _gz[a] - z) < r; return GCODE[a][k], _Hg[a][k]
_seg = {}; _nob = 0
for _t in np.nonzero((np.abs(_nz[:, 1]) < .5) & (_cz[:, 2] > 10.3) & (_cz[:, 2] < 41.4) & (_mz == "zidka"))[0]:
    q = _Tz[_t]
    if np.ptp(q[:, 1]) > .3 or (5.85 < _cz[_t, 0] < 8 and _cz[_t, 2] < 15.8): continue
    k, h = _kod(_cz[_t, 0], _cz[_t, 2], .22)
    if not ((k == 2).any() and np.isin(k, (0, 3)).any()) or (k == 1).any(): continue
    d = np.hypot(*(q[:, None, [0, 2]] - q[None][:, :, [0, 2]]).transpose(2, 0, 1)); a, b = np.unravel_index(d.argmax(), d.shape)
    if d[a, b] < .01: continue
    A, B = sorted((tuple(np.round(q[a][[0, 2]], 3)), tuple(np.round(q[b][[0, 2]], 3)))); _seg[A, B] = 1
def _ytop(p):
    k, h = _kod(p[0], p[1], .3); h = h[np.isin(k, (0, 3)) & (h > 0)]; return float(np.median(h)) + _NAD if len(h) else None
for A, B in _seg:
    ya, yb = _ytop(A), _ytop(B)
    if ya is None or yb is None: continue
    A, B = np.array(A), np.array(B); t = (B - A) / np.linalg.norm(B - A); A, B = A - t * .004, B + t * .004; w = np.array([-t[1], t[0]]) * .005
    Q = [[p[0], y, p[1]] for p, yt in ((A - w, ya), (A + w, ya), (B + w, yb), (B - w, yb)) for y in (yt - .17, yt)]
    extra.append(("corten", trimesh.convex.convex_hull(np.array(Q)))); _nob += 1
for A, B, ya, yb in (((3.860, 33.328), (3.565, 33.280), 2.071, 2.074), ((4.092, 35.168), (3.790, 35.245), 2.139, 2.146), ((3.510, 38.560), (3.235, 38.415), 2.254, 2.252)):      # dojezd obrubníku až k cestě (#238)
    A, B = np.array(A) + (0, .30), np.array(B) + (0, .30);      # souřadnice scény -> skriptu
    t = (B - A) / np.linalg.norm(B - A); w = np.array([-t[1], t[0]]) * .005
    extra.append(("corten", trimesh.convex.convex_hull(np.array([[q[0], y, q[1]] for q, yt in ((A - w, ya), (A + w, ya), (B + w, yb), (B - w, yb)) for y in (yt - .17, yt)])))); _nob += 1
print("edging lawn/bed", _nob, "segments", round(sum(float(np.hypot(*(np.array(a) - b))) for a, b in _seg), 1), "m")
# timber crossing: larch boards across the path so that one can walk from lawn to lawn (#137)
from shapely.geometry import Polygon as _Pg, Point as _Pt, box as _bx
from shapely.ops import unary_union as _uu
from shapely import affinity as _af
# the owner wants a plain rectangle (#160): both ends square to the path and parallel, 13 equal boards; the axis is fitted to the edges of the path
MUST_L, MUST_N, MUST_S = 1.50, 13, np.array([4.41, 22.045])                               # board length = width of the path, number of boards, middle (model z = scene z + 0.30)
_dl = (_mz == "dlazba") & (_nz[:, 1] > .7) & (np.abs(_cz[:, 2] - 22.3) < 4); _pth = _uu([_Pg(t[:, [0, 2]]).buffer(.002) for t in _Tz[_dl]]).buffer(-.002)
_pp = _Tz[_dl].reshape(-1, 3); _pp = _pp[np.hypot(_pp[:, 0] - 4.3, _pp[:, 2] - 22.3) < 2.5]
_co = np.linalg.lstsq(np.column_stack([_pp[:, 0], _pp[:, 2], np.ones(len(_pp))]), _pp[:, 1], rcond=None)[0]
from shapely.geometry import LineString as _Ls
_ax = np.array([.518, -.8553]); _hl = (MUST_N * .146 - .006) / 2
for _ in range(4):                                                                       # axis and middle of the path between both ends
    _nn = np.array([-_ax[1], _ax[0]]); _q = []
    for _s in np.linspace(-_hl, _hl, 15):
        _o = MUST_S + _ax * _s; _l = _pth.intersection(_Ls([_o - _nn * 1.2, _o + _nn * 1.2])); _e = np.concatenate([(np.array(g.coords) - _o) @ _nn for g in getattr(_l, "geoms", [_l])]); _q.append((_s, _e.min(), _e.max()))
    _q = np.array(_q); _k = np.polyfit(_q[:, 0], _q[:, 1:].mean(1), 1); MUST_S = MUST_S + _nn * _k[1]; _ax = _ax + _nn * _k[0]; _ax /= np.linalg.norm(_ax)
print("crossing: path width", (_q[:, 2] - _q[:, 1]).round(3).min(), (_q[:, 2] - _q[:, 1]).round(3).max(), "edge off by max", round(float(np.abs(np.abs(_q[:, 1:]) - MUST_L / 2).max()), 3), "m")
MUST_UH = float(np.arctan2(_nn[1], _nn[0])); _nb = 0
_c0 = _af.rotate(_Pt(*MUST_S), -np.degrees(MUST_UH), origin=(4.3, 22.3)); _r0 = _bx(_c0.x - MUST_L / 2, _c0.y - _hl, _c0.x + MUST_L / 2, _c0.y + _hl); _u0, _v0, _u1, _v1 = _r0.bounds
_reg = _af.rotate(_r0, np.degrees(MUST_UH), origin=(4.3, 22.3))
def _deska(g, y0, y1, name):
    for q in getattr(g, "geoms", [g]):
        if q.area < .002: continue
        b = trimesh.creation.extrude_polygon(q, 1.); v = b.vertices.copy(); x, z = v[:, 0], v[:, 1]
        b = trimesh.Trimesh(np.column_stack([x, _co[0] * x + _co[1] * z + _co[2] + np.where(v[:, 2] > .5, y1, y0), z]), b.faces[:, ::-1], process=False); extra.append((name, b))
_deska(_reg, -.03, .003, "mustek_podklad")
for _k, _v in enumerate(_v0 + .146 * np.arange(MUST_N)):
    _deska(_af.rotate(_r0.intersection(_bx(_u0 - 1, _v, _u1 + 1, min(_v + .140, _v1))), np.degrees(MUST_UH), origin=(4.3, 22.3)), -.01, .013, "drevo_mustek"); _nb += 1
print("timber crossing", round(_reg.area, 2), "m2", _nb, "boards")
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
# perennial beds: plants are placed by scripts/zahony.py and drawn by the viewer (rostliny3d.js), the model holds only the mulch
# fire pit already in the model; hoggin circle around it comes from the garden surface classes
# balcony deck in front of the mansard doors was missing: one could look through the house (#9, #10)
# round reinforced concrete columns of 35 cm carrying the upper storeys (#224): at 117, in the middle and at 113. The balconies are the existing ones, the middle column passes through them inside the railing
for _x in SLOUPY: extra.append(("sloup_zb", cyl([_x, -.10, SLOUP_Z], [_x, 8.16, SLOUP_Z], SLOUP_R, 56)))
# side railing at 113 ends at the column: curved steel plates bolted to the concrete under the ends of the rails (#224, #257)
for _x, _dx in ((8.499, .118),):                                                         # 8.499 becomes 8.418 in sirka.venku, 118 mm off the axis of the column
    for _y in (2.40, 5.50):
        for _s in (-1, 1):
            _a0 = np.arctan2(_dx, _s * np.sqrt(SLOUP_R ** 2 - _dx ** 2)); _cx = _x - _dx
            for _y0, _y1, _sr in ((.955, 1.150, ((-.029, .985), (.029, .985), (-.029, 1.075), (.029, 1.075))), (.004, .090, ((-.029, .066), (.029, .066)))):
                _u = np.linspace(_a0 - .045 / SLOUP_R, _a0 + .045 / SLOUP_R, 13); _ob = _Pg([(_cx + _q * np.sin(k), SLOUP_Z + _q * np.cos(k)) for _q, _L in ((SLOUP_R - .002, _u), (SLOUP_R + .006, _u[::-1])) for k in _L])
                _pl = trimesh.creation.extrude_polygon(_ob, _y1 - _y0); _v = _pl.vertices.copy(); _pl = trimesh.Trimesh(np.stack([_v[:, 0], _y + _y0 + _v[:, 2], _v[:, 1]], 1), _pl.faces[:, ::-1], process=False); extra.append(("zabradli", _pl))
                for _q, _k in _sr: _w = _a0 + _q / SLOUP_R; extra.append(("chrom", cyl([_cx + SLOUP_R * np.sin(_w), _y + _k, SLOUP_Z + SLOUP_R * np.cos(_w)], [_cx + (SLOUP_R + .012) * np.sin(_w), _y + _k, SLOUP_Z + (SLOUP_R + .012) * np.cos(_w)], .006, 8)))
# hoods over the garage and the entrance: sheet metal also over the front and the sides, with a small upstand at the wall (#168, #172)
for _x0, _x1, _y, _z0, _z1 in ((5.014, 8.365, 2.335, -.683, -.200), (.223, 2.151, 3.51, -.989, -.500)):
    for q in ((_x0 - .004, _x1 + .004, _y, _y + .003, _z0 - .004, _z1), (_x0 - .004, _x1 + .004, _y - .042, _y + .003, _z0 - .004, _z0 - .001), (_x0 - .004, _x0 - .001, _y - .042, _y + .003, _z0 - .004, _z1), (_x1 + .001, _x1 + .004, _y - .042, _y + .003, _z0 - .004, _z1),
              (_x0 - .004, _x1 + .004, _y, _y + .06, _z1 - .004, _z1 + .001), (_x0 - .012, _x1 + .012, _y - .046, _y - .041, _z0 - .012, _z0 - .001), (_x0 - .012, _x0 - .001, _y - .046, _y - .041, _z0 - .012, _z1), (_x1 + .001, _x1 + .012, _y - .046, _y - .041, _z0 - .012, _z1)): extra.append(("plech", box(*q)))
# house number in the typeface of the loading screen (#166); outlines from Gelasio (SIL OFL), metrically the same as Georgia
_cj = json.load(open("cislo115.json")); _ch, _cw = .25, sum(_cj[c]["w"] for c in "115"); _cx = .09 + _cw * _ch / 2
for _c in "115":
    _g = _Pg(_cj[_c]["l"][0], _cj[_c]["l"][1:]).buffer(0); _b = trimesh.creation.extrude_polygon(_g, .012 / _ch); _v = _b.vertices.copy() * _ch
    extra.append(("kov_cerny", trimesh.Trimesh(np.column_stack([_cx - _v[:, 0], 2.955 + _v[:, 1], -.506 - _v[:, 2]]), _b.faces, process=False))); _cx -= _cj[_c]["w"] * _ch
extra.append(("dlazba_balkon", box(2.66, 8.76, 11.30, 11.385, -0.52, 0.71)))
extra.append(("dlazba_balkon", box(2.44, 8.57, 11.36, 11.402, -0.29, 0.355)))      # the slab of the model is 1.5 cm higher and showed as a white patch
for _a, _b in ((3.118, 3.914), (5.229, 7.625)):                        # paving and a steel sill in the window reveals, up to the frame (#216, #218)
    extra.append(("dlazba_balkon", box(_a, _b, 11.36, 11.404, .35, .672))); extra.append(("kov_cerny", box(_a, _b, 11.36, 11.409, .672, .702)))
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
    if L_ < 0.05 or abs(d_[1]) / L_ < 0.15 and (p_[1] < 11.6 or (14.2 < p_[1] < 14.4 and p_[2] > 9.8)): continue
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
    if L_ < 0.05 or abs(d_[1]) / L_ < 0.15 and (p_[1] < 12.4 or (14.2 < p_[1] < 14.4 and p_[2] > 9.8)): continue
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
# reveals of the balcony doors in the mansard: jambs and lintel from the surround (z 0.50) to the frame (z 0.70), one could look past them (#147)
for x0_, x1_ in ((3.12, 3.92), (5.23, 7.63)):
    extra.append(("rimsa", box(x0_ - 0.012, x0_ + 0.002, 11.38, 13.612, 0.36, 0.78))); extra.append(("rimsa", box(x1_ - 0.010, x1_ + 0.012, 11.38, 13.612, 0.36, 0.78)))
    extra.append(("rimsa", box(x0_ - 0.012, x1_ + 0.012, 13.598, 13.612, 0.36, 0.78)))
print("reveal liners", nrv)
# window boxes on the tower windows behind the ornamental railings (#65-#67); plants: scripts/truhliky.py (#150)
_hot = set()
for wmn, wmx in windows:
    if not (wmx[0] <= 2.7 and wmx[2] < 1.0 and 3.0 < wmn[1] < 11.3) or (k_ := (round(wmn[0], 1), round(wmn[1], 1))) in _hot: continue
    _hot.add(k_); xa_, xb_ = wmn[0] + 0.06, wmx[0] - 0.06; zf_ = -0.5 - 0.02; zb_ = zf_ + 0.17; yb_ = wmn[1] - 0.03
    print("window box x", round(xa_, 3), round(xb_, 3), "y", round(yb_, 3), "z scene", round(zf_ - .3, 3), round(zb_ - .3, 3))
    for a_ in (box(xa_, xb_, yb_, yb_ + 0.17, zf_, zf_ + .012), box(xa_, xb_, yb_, yb_ + 0.17, zb_ - .012, zb_), box(xa_, xa_ + .012, yb_, yb_ + .17, zf_, zb_), box(xb_ - .012, xb_, yb_, yb_ + .17, zf_, zb_), box(xa_, xb_, yb_, yb_ + .012, zf_, zb_),
               box(xa_ - .008, xb_ + .008, yb_ + .155, yb_ + .175, zf_ - .008, zf_ + .014), box(xa_ - .008, xb_ + .008, yb_ + .155, yb_ + .175, zb_ - .014, zb_ + .008)): extra.append(("truhlik", a_))
    extra.append(("zemina", box(xa_ + .012, xb_ - .012, yb_ + .05, yb_ + .145, zf_ + .012, zb_ - .012)))
# loose pebbles on the pebble bed under the balcony (#116, #117)
_kr = np.random.default_rng(116); _ka = trimesh.triangles.area(_kt); _ks = {1: [], 2: [], 3: []}; _kn = int(_ka.sum() * 260)
for _i in _kr.choice(len(_kt), _kn, p=_ka / _ka.sum()):
    _r1, _r2 = np.sqrt(_kr.random()), _kr.random(); _p = _kt[_i][0] * (1 - _r1) + _kt[_i][1] * _r1 * (1 - _r2) + _kt[_i][2] * _r1 * _r2
    _s = _kr.uniform(0.014, 0.034); _a = _kr.uniform(0, np.pi); _v = _ico0.vertices * [_s * _kr.uniform(1.0, 1.5), _s * 0.62, _s]
    _v = np.column_stack([_v[:, 0] * np.cos(_a) - _v[:, 2] * np.sin(_a), _v[:, 1], _v[:, 0] * np.sin(_a) + _v[:, 2] * np.cos(_a)])
    _ks[_kr.integers(1, 4)].append(trimesh.Trimesh(_v + _p + [0, _s * 0.3, 0], _ico0.faces.copy(), process=False))
for _k, _l in _ks.items():
    if _l: extra.append((f"kacirek{_k}", trimesh.util.concatenate(_l)))
print("pebbles", _kn, "area", round(float(_ka.sum()), 2))
# paving strip closing the 3.5 cm crack between the sidewalk (ends z -5.30) and the forecourt (starts z -5.265): walkers fell through it (#89)
_GS = [[-0.1, 0.897], [0.15, 0.8923], [0.4, 0.8902], [0.65, 0.8894], [0.9, 0.8894], [1.15, 0.8947], [1.4, 0.9035], [1.65, 0.897], [1.9, 0.8802], [2.15, 0.8735], [2.4, 0.8735], [2.65, 0.8648], [2.9, 0.8527], [3.15, 0.8498], [3.4, 0.8469], [3.65, 0.8446], [3.9, 0.8446], [4.15, 0.8431], [4.4, 0.8406], [4.65, 0.8396], [4.9, 0.8395], [5.15, 0.8396], [5.4, 0.8392], [5.65, 0.8344], [5.9, 0.8309], [6.15, 0.828], [6.4, 0.8252], [6.65, 0.8223], [6.9, 0.8194], [7.15, 0.8165], [7.4, 0.8136], [7.65, 0.8107], [7.9, 0.8078], [8.15, 0.8049], [8.4, 0.8036], [8.65, 0.8065]]
_gv, _gf = [], []
for _k, (_x, _y) in enumerate(_GS):
    _yi = float(naj_y(_x, -5.25)) + .001 if 5.1 < _x < 8.45 else _y + .002; _gv += [[_x, _y + 0.002, -5.315], [_x, _yi, -5.25], [_x, _y - 0.10, -5.315], [_x, _y - 0.10, -5.25]]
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
_vx0, _vx1, _vz = pergola.VYREZ; _yv = float(np.interp(_vz + .3, [46.1, 47.6], [5.32, 4.84]))      # opening for the walnut (#351)
extra += [("tasky", _roofplane(46.1, 5.32, 47.6, 4.84, -0.05, _vx0)), ("tasky", _roofplane(46.1, 5.32, _vz + .3, _yv, _vx0, _vx1)), ("tasky", _roofplane(46.1, 5.32, 47.6, 4.84, _vx1, 8.5))]
_per, PER_T, PER_UV = pergola.vse(); MAT.update(pergola.MAT); PER_T = PER_T + [0, 0, .3]             # pergola furniture, walls and shed (#343 to #353), scene z = model z - 0.30
import lavicky
for _n, _m in _per: _m.apply_translation([0, 0, .3]); extra.append((_n, _m))
extra.append(("drevo_per", trimesh.Trimesh(PER_T.reshape(-1, 3), np.arange(len(PER_T) * 3).reshape(-1, 3), process=False)))
extra.append(("plech", box(-0.05, 8.5, 5.33, 5.40, 46.0, 46.22)))                       # ridge tile row
# licence plates on cars
import sys; sys.path.insert(0, f"{W}/scripts"); import car_v4 as car_v3, vysky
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
# plants of this bed: scripts/zahony.py
# sectional garage door, black, on the inner face of the wall (#208, #222); the niche in front of it is plastered and paved
for k in range(4): extra.append(("vrata", box(5.43, 7.945, .465 * k, .465 * (k + 1) - .012, .462, .492)))
extra.append(("vrata_spara", box(5.43, 7.945, 0, 1.86, .492, .50)))     # dark backing visible in the panel joints
_nk = lambda x0, x1, y1, z0, z1: [box(x0 - .01, x0, -.02, y1, z0, z1), box(x1, x1 + .01, -.02, y1, z0, z1), box(x0 - .01, x1 + .01, y1, y1 + .01, z0, z1)]
for _a, _b in ((5.335, 5.395), (7.978, 8.055)): extra.append(("omitka", box(_a, _b, 1.745, 1.865, -.1985, -.190)))      # plaster behind the frame, a sliver of the old wall was missing there (#321)
for _b in _nk(5.35, 8.05, 1.85, -.19, .0) + _nk(5.492, 7.882, 1.789, .0, .452) + [box(5.35, 5.492, -.02, 1.86, -.004, .0), box(7.882, 8.05, -.02, 1.86, -.004, .0), box(5.35, 8.05, 1.789, 1.86, -.004, .0)]: extra.append(("rimsa", _b))      # same render as the bands (#229)
extra.append(("dlazba", box(5.35, 8.05, -.06, .005, -.36, .47)))     # paving runs to the door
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
        cov = 0.16 if st == 0 else 1.0                                                  # drawn curtains hang straight
        for (p0, p1) in (((a0, a0 + (a1 - a0) * cov), (a1 - (a1 - a0) * cov, a1)) if st == 0 else ((a0, a1),)):
            for k, xx in enumerate(np.arange(p0, p1 - 1e-3, 0.07)):
                strip(xx, min(xx + 0.07, p1), y0w, y1w, d - inward * 0.012 * (k % 2), "zaclona")
    elif st == 2:
        yb_ = y1w - (y1w - y0w) * rgw.uniform(0.2, 0.5)
        strip(a0, a1, yb_, y1w, d, "zaluzie")
# ---- standing seams: the sheet of the mansard has them in the model every 0.62 m, the flat rim of the roof gets the same ones (#149) ----
def _seam(p, q, up=(0, 1, 0), w=0.02, h=0.03):
    p, q, up = np.array(p, float), np.array(q, float), np.array(up, float); d = q - p; L_ = np.linalg.norm(d); d /= L_; s_ = np.cross(up, d); b = trimesh.creation.box([w, h, L_]); M_ = np.eye(4); M_[:3, 0] = s_; M_[:3, 1] = up; M_[:3, 2] = d; M_[:3, 3] = (p + q) / 2 + up * h / 2; b.apply_transform(M_); extra.append(("plech", b))
_YR, _n = 14.54, 0
for _x in np.arange(0.215, 8.6, 0.6195):                      # rear rim: same lines as the seams of the front slope, folded over the edge
    _seam([_x, _YR, 9.60], [_x, _YR, 10.50]); _seam([_x, _YR + 0.03, 10.50], [_x, 14.36, 10.50], (0, 0, 1), h=0.025); _n += 1
# both side rims have their seams in the model already, every 0.9 m
print("rim seams", _n)
for name, msh in extra:
    key = "spz" if name.startswith("spz") else name
    lo_, hi_ = msh.bounds; dum_ = lo_[2] > -1.15 and hi_[2] < 10.65 and name not in ("corten", "zemina", "sloup_zb") and not name.startswith(("kacirek", "drevo", "mustek"))
    buckets.setdefault(key, []).append((sirka.venku(msh.vertices) if dum_ else msh.vertices, msh.faces))

def zvedni(V, F):
    V = np.asarray(V, float)
    if not len(F) or V[:, 1].max() < 8.4: return V, F
    T = vysky.dum(V[F]); v, i = np.unique(np.round(T.reshape(-1, 3), 6), axis=0, return_inverse=True); f = i.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; return v, f
def terasa(name, V, F):
    """dlažba terasy 4. NP a žlábek u dveří: s vakuovou izolací vyjdou o 2,3 cm výš než podlaha uvnitř (skladba v statika.js)"""
    if name not in ("dlazba_balkon", "kov_cerny") or not len(F): return V, F
    x, y, z = V.T; z = house_dz(z); k = (x > 2.4) & (x < 8.5) & (z < .41) & ((np.abs(y - 11.80) < .006) | (np.abs(y - 11.845) < .006)) & (z > (.36 if name == "kov_cerny" else -.6))
    V = V.copy(); V[k, 1] += .020; return V, F
# ---- gutters of the street side, in final scene coordinates (#263, #267, #268) ----
def _zpet(z): z = np.asarray(z, float); return np.where(z < -.5, (z + .3 * 5.3 / 5.1) / (1 - .3 / 5.1), z + .3)      # scene z -> model z, inverse of house_dz
HOT = []                                                    # parts that skip the change of width and storey heights
def _hot(m, mat="plech"): v = np.array(m.vertices, float); v[:, 2] = _zpet(v[:, 2]); HOT.append((mat, v, np.array(m.faces)))
def _zlab(x0, x1, y, z, r):
    """half-round gutter with closed ends, a bead along the front edge and hooks"""
    a = np.linspace(0, np.pi, 19); k = lambda q: [(z - q * np.cos(u), y - q * np.sin(u)) for u in a]
    def tah(P, xa, xb): m = trimesh.creation.extrude_polygon(_Pg(P), xb - xa); v = m.vertices; return trimesh.Trimesh(np.stack([xa + v[:, 2], v[:, 1], v[:, 0]], 1), m.faces[:, ::-1], process=False)
    _hot(tah(k(r) + k(r - .003)[::-1], x0, x1)); _hot(cyl([x0, y, z - r], [x1, y, z - r], .007, 10))
    for q in (x0, x1 - .003): _hot(tah(k(r + .003), q, q + .003))
    n = max(2, int(round((x1 - x0) / .9)) + 1)
    for q in np.linspace(x0 + .12, x1 - .12, n): _hot(tah(k(r + .005) + k(r)[::-1], q - .013, q + .013)); _hot(box(q - .010, q + .010, y - .003, y + .003, z - r, z + r))
def _svod(P, r=.035, obj=()):
    """downpipe along the points P with round elbows; obj = heights of the clamps"""
    for p, q in zip(P[:-1], P[1:]): _hot(cyl(p, q, r, 18))
    for p in P[1:-1]: m = trimesh.creation.icosphere(subdivisions=2, radius=r); m.apply_translation(p); _hot(m)
    for x, yo, z in obj: _hot(cyl([x, yo - .012, z], [x, yo + .012, z], r + .005, 18))
_vpust = lambda x, y, z, r: _hot(cyl([x, y - r + .003, z], [x, y - r + .006, z], .030, 18), "kov_cerny")              # outlet in the bottom of the gutter
# the camera on the facade is drawn by kamera.js, its height can be changed in the app (#354)
_zlab(2.645, 8.67, 11.830, -.872, .080); _vpust(8.42, 11.830, -.872, .080); _svod([[8.42, 11.755, -.868], [8.42, 11.700, -.862], [8.42, 11.600, -.770], [8.42, 11.40, -.700]])       # terrace: the pipe goes down inside the insulation
_zlab(-.19, 2.612, 12.781, -.965, .060); _vpust(2.555, 12.781, -.965, .060)                       # brick bay, its water runs into the gutter of the terrace
_svod([[2.555, 12.725, -.965], [2.555, 12.640, -.965], [2.700, 12.420, -.872], [2.700, 11.800, -.872]], obj=[(2.700, 12.36, -.872), (2.700, 11.95, -.872)])
for _a, _b in ((2.65, 2.955), (4.080, 5.060), (7.795, 8.67)): _zlab(_a, _b, 13.872, .096, .050)      # eaves between the dormers
for _x in (2.705, 4.570, 8.300): _vpust(_x, 13.872, .096, .050); _svod([[_x, 13.825, .096], [_x, 13.790, .096], [_x, 13.690, .156], [_x, 11.930, .156], [_x, 11.875, .095]], obj=[(_x, 13.55, .156), (_x, 12.75, .156), (_x, 12.05, .156)])
for _a, _b, _x, _c in ((2.935, 4.095, 4.040, 4.200), (5.045, 7.805, 5.100, 4.940)):                # dormers
    _zlab(_a, _b, 14.258, -.002, .050); _vpust(_x, 14.258, -.002, .050); _svod([[_x, 14.212, -.002], [_x, 14.165, -.002], [_c, 13.985, .096], [_c, 13.850, .096]])
def dokonc(name, V, F):
    """last changes in scene coordinates: old gutters out, surrounds of the balcony doors only 5 cm deep instead of 14 (#262)"""
    if name not in ("plech", "rimsa", "omitka", "cihla") or not len(F): return V, F
    S_ = np.array(V, float); S_[:, 2] = house_dz(S_[:, 2]); T_ = S_[F]; ven = np.zeros(len(F), bool)
    for y, z, r, k, x in ((11.830, -.8717, .080, .0865, 2.5), (12.7814, -.9625, .048, .056, -1)): ven |= ((np.hypot(T_[..., 1] - y, T_[..., 2] - z) < k) & (T_[..., 1] < y + .012) & (T_[..., 0] > x)).all(1)
    if name == "rimsa":
        x, y, z = S_.T; k = (((x > 2.95) & (x < 4.08)) | ((x > 5.07) & (x < 7.79))) & (y > 11.815) & (y < 14.2) & (z > .055) & (z < .2); V = np.array(V, float); V[k, 2] = _zpet(.2 - (.2 - z[k]) * .36)
    return V, F[~ven]
# mortar between the bricks of the garden walls (#272): every brick gets a core that reaches to the middle of the joint on the sides where another brick is, and lies 4 mm deep on the exposed sides
_A, _B = np.array([a for a, _ in CIH]), np.array([b for _, b in CIH]); _ma, _mb = _A.copy(), _B.copy()
for i in range(len(_A)):
    for d in range(3):
        e, f = [q for q in range(3) if q != d]; pr = lambda q: np.clip(np.minimum(_B[:, q], _B[i, q]) - np.maximum(_A[:, q], _A[i, q]), 0, None); pl = pr(e) * pr(f); cel = (_B[i, e] - _A[i, e]) * (_B[i, f] - _A[i, f])
        for s, g in ((1, _A[:, d] - _B[i, d]), (-1, _A[i, d] - _B[:, d])):
            k = (g > -.002) & (g < .026) & (pl > 0); k[i] = False; u = g[k].max() / 2 + .0004 if pl[k].sum() > .55 * cel else -.004
            if s > 0: _mb[i, d] += u
            else: _ma[i, d] -= u
_mal = trimesh.util.concatenate([trimesh.creation.box(bounds=[a, b]) for a, b in zip(_ma, _mb)]); buckets["malta"] = [(_mal.vertices, _mal.faces)]; print("mortar", len(_ma))
# cuts between stacked wall pieces: hidden inside the walls, but they reach 4 mm past the finish of the rooms and show as a line (#259)
_REZY = np.array([.5, 2.1, 2.9, 5.2, 6.0, 8.3, 9.48, 11.54, 12.34, 14.34])
def rezy(T):          # final scene coordinates
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12)
    return (n > .99) & (np.abs(T[:, :, 1].mean(1)[:, None] - _REZY).min(1) < .006) & (T[:, :, 2].min(1) > .05) & (T[:, :, 2].max(1) < 9.75) & (T[:, :, 0].min(1) > -.02) & (T[:, :, 0].max(1) < 8.5)
SIMPL = {"kov_pozink": 0.6, "clovek": 0.7, "mulc": 0.5, "zidka": 0.5}
sc = trimesh.Scene(); stats = {};
for name, parts in buckets.items():
    texname, col, met, rou = MAT[name]
    if name != "spz": parts = [dokonc(name, *terasa(name, *zvedni(V, F))) for V, F in parts] + [(V, F) for q, V, F in HOT if q == name]      # storey heights from the floor design (vysky.py)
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
        if name == "drevo_mustek":                      # one plank of the texture per board, grain along the board
            c_, s_ = np.cos(MUST_UH), np.sin(MUST_UH); a_ = (Ts[..., 0] - 4.3) * c_ + (Ts[..., 2] - 22.3) * s_; b_ = 22.3 - (Ts[..., 0] - 4.3) * s_ + (Ts[..., 2] - 22.3) * c_
            k_ = np.floor((b_.mean(1) - _v0) / .146)[:, None]; UV = np.stack([(k_ * 5 % 12 + .5) / 12 + (b_ - _v0 - k_ * .146 - .07) / .14 / 12 * .8, a_ / 1.5 + k_ * .37], -1).reshape(-1, 2)
        if name == "dlazba": UV = naj_uv(Ts, UV)
        if name == "drevo":                             # four copies of the front log bench around the fire (#374)
            Ts, UV = lavicky.kopie(Ts, UV.reshape(-1, 3, 2), DZ_HOUSE); UV = UV.reshape(-1, 2)
        if name == "drevo_per": UV = PER_UV.reshape(-1, 2)      # every board has its own plank of the texture, grain along the board
        mesh = trimesh.Trimesh(Ts.reshape(-1, 3), np.arange(len(Ts) * 3).reshape(-1, 3), process=False)
        if name == "sloup_zb":                          # the texture is wrapped once around the column, each column turned and shifted; smooth normals (#257)
            xs_ = np.array(SLOUPY)[np.abs(Ts[..., 0].mean(1)[:, None] - np.array(SLOUPY)).argmin(1)][:, None]; a_ = np.arctan2(Ts[..., 0] - xs_, Ts[..., 2] - SLOUP_Z) / (2 * np.pi); c_ = np.angle(np.exp(2j * np.pi * a_).mean(1))[:, None] / (2 * np.pi); a_ = c_ + (a_ - c_ + .5) % 1 - .5
            UV = np.stack([a_ + xs_ * .37, Ts[..., 1] / tv + xs_ * .61], -1).reshape(-1, 2); bok = np.abs(n[:, 1]) < .5 * np.linalg.norm(n, axis=1); r_ = Ts - np.stack([xs_, 0 * xs_, 0 * xs_ + SLOUP_Z], -1); r_[..., 1] = 0; r_ /= np.linalg.norm(r_, axis=2, keepdims=True) + 1e-9
            n_ = np.where(bok[:, None, None], r_, (n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12))[:, None]); mesh = trimesh.Trimesh(mesh.vertices, mesh.faces, vertex_normals=n_.reshape(-1, 3), process=False)
        rt = rtex(texname)
        mat = PBRMaterial(name=name, baseColorTexture=tex(texname), normalTexture=ntex(texname), baseColorFactor=np.array(col + [1.0], dtype=float),
                          metallicRoughnessTexture=rt, metallicFactor=(1.0 if rt is not None else met), roughnessFactor=(1.0 if rt is not None else rou), doubleSided=True)
        mesh.visual = TextureVisuals(uv=UV, material=mat)
    if name != "spz":                                   # house to the street line: facade with 20 cm ETICS on the KN line
        vv = mesh.vertices.copy(); vv[:, 2] = house_dz(vv[:, 2])
        k_ = (vv[:, 1] > 14.33) & (vv[:, 0] > 2.58) & (vv[:, 0] < 5.2) & (vv[:, 2] > 3.0) & (vv[:, 2] < 4.45); vv[k_, 2] -= .102      # roof window moved to the middle of the corridor (#361), same shift as OKNO_S in interier/stav.py
        mesh.vertices = vv
    if name == "ostatni": _r = rezy(mesh.triangles); mesh.update_faces(~_r); print("cuts in walls", _r.sum())
    if name in ("solar", "solar_ram"): continue          # panels are drawn by fotovoltaika.js, three variants (#159)
    sc.add_geometry(mesh, node_name=name, geom_name=name); stats[name] = len(mesh.faces)
res_car, _, _ = car_v3.build_world(CAR_WHEELS)           # procedural Superb B9 L&K (garage car is behind the closed door: omitted)
for name, Vc, Nc in res_car:
    texname, col, met, rou = MAT[name]
    mesh = trimesh.Trimesh(Vc, np.arange(len(Vc)).reshape(-1, 3), process=False); mesh.vertex_normals = Nc
    mesh.visual = TextureVisuals(material=PBRMaterial(name=name, baseColorFactor=np.array(col + [1.0], dtype=float), metallicFactor=met, roughnessFactor=rou, doubleSided=True))
    sc.add_geometry(mesh, node_name=f"auto0_{name}", geom_name=f"auto0_{name}"); stats[f"auto0_{name}"] = len(mesh.faces)
print(stats)
sc.export(f"{W}/viz/house_v6.glb")
