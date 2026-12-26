"""Povrchy terénu bez ortofota: vozovky, chodníky, zeleň, dvory, zahrady jako přesné plochy (S-JTSK).
Hranice: katastr (ČÚZK RÚIAN), chodníky, pasport zeleně, placené stání (Brno). Uvnitř zahrad a dvorů se druh povrchu odhaduje
z barvy ortofota ČÚZK a z výšek nad terénem (DMP - DMT); snímek sám se ve výsledku nepoužije.
výstup: viz/povrchy.pkl {plochy: {druh: MultiPolygon}, ...}"""
import json, pickle, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage import measure, color
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union
import shapely
X0, Y1, PS, N = -597230.0, -1158535.0, 0.25, 2640
D = json.load(open("geodata/vektory.json"))
def grid(n): return np.cumsum(np.load(f"geodata/{n}_025.npz")["d"].astype(np.int32), 1) / 100.0 + 200
DMT, DMP = grid("dmt"), grid("dmp"); H = DMP - DMT
def poly(f):
    p = None
    for r in f["rings"]:                      # esri rings: holes run the other way; xor builds both
        q = Polygon([c[:2] for c in r]).buffer(0); p = q if p is None else p.symmetric_difference(q)
    return p.buffer(0)
def lines(L): return unary_union([LineString([c[:2] for c in p]) for f in L for p in f["paths"] if len(p) > 1])
def ras(g):
    im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); px = lambda r: [((x - X0) / PS, (Y1 - y) / PS) for x, y in r.coords]
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty: continue
        d.polygon(px(p.exterior), fill=1)
        for h in p.interiors: d.polygon(px(h), fill=0)
    return np.array(im) > 0
clean = lambda g, a=0.3: unary_union([p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > a]) if not g.is_empty else g
AREA = box(X0, Y1 - N * PS, X0 + N * PS, Y1)
bld0 = bld = unary_union([poly(f) for f in D["stavebni_objekty_opendata"]] + [poly(f) for f in D["objekty"]])
P = [(f, poly(f)) for f in D["parcely"]]
# halls missing in the registers: flat, high, not green in the height model
_rgb = color.rgb2lab(np.asarray(Image.open("orto_far_clean.jpg").convert("RGB")).astype(np.uint8))
def _halls():
    m = (nd.median_filter(H, 5) > 2.8) & ~ras(bld0.buffer(1.0)) & (np.abs(nd.sobel(nd.gaussian_filter(DMP, 1), 0)) + np.abs(nd.sobel(nd.gaussian_filter(DMP, 1), 1)) < 1.2) & (_rgb[..., 1] > -7)
    m = nd.binary_opening(m, iterations=10); lb, n = nd.label(m); o = []
    for k, sl in enumerate(nd.find_objects(lb), 1):
        q = lb[sl] == k
        if q.sum() * PS * PS < 140: continue
        yy, xx = np.nonzero(nd.binary_dilation(np.pad(q, 6), iterations=5)); g = shapely.MultiPoint(np.column_stack([X0 + (xx - 6 + sl[1].start + .5) * PS, Y1 - (yy - 6 + sl[0].start + .5) * PS])).minimum_rotated_rectangle
        if q.sum() * PS * PS > 0.62 * g.area: o.append((g, float(np.median(DMP[sl][q])), float(np.median(DMT[sl][q]))))
    return o
halls = _halls(); print("haly mimo evidenci", [(round(g.area), round(t - b, 1)) for g, t, b in halls]); bld = unary_union([bld0] + [g for g, _, _ in halls])
sportp = unary_union([g for f, g in P if g.contains(Point(-596930, -1159015)) or g.contains(Point(-597202, -1158615))])
kerbl = lines(D["chodniky"]); axes = lines([f for f in D["z_ulice"]])
def is_street(f, g):
    if f["druhpozemkukod"] != 14: return False
    if f["zpusobyvyuzitipozemku"] in (17, 16): return g.intersection(kerbl).length > 4 or g.intersection(axes).length > 6
    k = g.intersection(kerbl).length
    return g.intersection(axes).length > 12 or (k > 14 and g.area < 9 * k)
street = unary_union([g for f, g in P if is_street(f, g)]).buffer(0.02).buffer(-0.02).difference(bld)
green = unary_union([poly(f) for f in D["plochy_zelene"] if "bez vegeta" not in f["druh_bio_kod"]])
beds = unary_union([poly(f) for f in D["plochy_zelene"] if "keř" in f["druh_bio_kod"] or "trval" in f["druh_bio_kod"] or "ploty" in f["druh_bio_kod"]])
tech = {}
for f in D["pasport_zelene_tech_prvky"]:
    k = f["druh_bio_kod"]; t = "mlat" if "mlat" in k or "štěrk" in k else "pisek" if "Pískov" in k else "asfalt" if "živič" in k else "dlazba"
    tech.setdefault(t, []).append(poly(f))
tech = {k: unary_union(v) for k, v in tech.items()}
# sidewalk: band around the city's sidewalk axis, closed up to the private parcels
walk = kerbl.buffer(1.25, cap_style="flat").intersection(street)
priv = AREA.difference(street)
gap = street.difference(walk).difference(green)
gap = clean(gap.intersection(priv.buffer(3.2)).intersection(kerbl.buffer(4.2)).buffer(-0.05), 0.2)
# only the strip between the walk and the house front, not the one towards the road
near_road = axes.buffer(0.5)
gap = unary_union([p for p in getattr(gap, "geoms", [gap]) if p.geom_type == "Polygon" and p.distance(priv) < 0.15 and p.distance(axes) > 2.2 and (p.boundary.intersection(priv.buffer(0.15)).length > 0.3 * p.boundary.length / 2)])
walk = clean(unary_union([walk, gap.buffer(0.06)]).intersection(street).difference(green.difference(kerbl.buffer(0.9))), 0.6)
sgreen = clean(green.intersection(street).difference(walk), 0.3)
road = clean(street.difference(walk).difference(sgreen).difference(unary_union(list(tech.values()))), 0.3)
# ---------- inside parcels: colour + height ----------
rgb = np.asarray(Image.open("orto_far_clean.jpg").convert("RGB")).astype(float) / 255
nr = Image.open("orto_near_clean.jpg").convert("RGB"); w = int(170 / PS); q = np.asarray(nr.resize((w, w), Image.LANCZOS)).astype(float) / 255
r0, c0 = int((Y1 + 1158780) / PS), int((-596985 - X0) / PS); rgb = rgb.copy(); rgb[r0:r0 + w, c0:c0 + w] = q
lab = color.rgb2lab(rgb); hsv = color.rgb2hsv(rgb)
Lm, a, b = [nd.gaussian_filter(lab[..., k], 1.2) for k in range(3)]; Sx = nd.gaussian_filter(hsv[..., 1], 1.2)
Hs = nd.median_filter(H, 3); rough = nd.generic_filter if False else np.sqrt(np.maximum(nd.uniform_filter(H ** 2, 5) - nd.uniform_filter(H, 5) ** 2, 0))
veg = (a < -7) & (b > -2)                       # green
Rb = ras(bld.buffer(0.4)); low = Hs < 0.45
R = {k: ras(g) for k, g in (("street", street), ("road", road), ("walk", walk), ("sgreen", sgreen))}
par = {5: ras(unary_union([g for f, g in P if f["druhpozemkukod"] == 5])), 13: ras(unary_union([g for f, g in P if f["druhpozemkukod"] == 13])),
       14: ras(unary_union([g for f, g in P if f["druhpozemkukod"] == 14]).difference(street))}
seen = low & (Lm > 38) & ~Rb                    # sunlit ground really visible in the picture
cls = np.zeros((N, N), np.int8)                 # 0 unknown 1 grass 2 paving 3 soil 4 asphalt/concrete 5 red sport 6 green sport
cls[seen & veg] = 1
cls[seen & ~veg & (Sx < 0.16) & (Lm > 58)] = 2
cls[seen & ~veg & (a > 1) & (b > 8) & (Sx >= 0.16)] = 3
cls[seen & (a > 24) & (b > 14)] = 5
cls[seen & ~veg & (cls == 0) & (Sx < 0.2)] = 2
big = par[14] & ~R["street"]; cls[big & (cls == 2)] = 4
print("known share in gardens", round(float((cls[par[5] & ~Rb] > 0).mean()), 2))
# unknown (shade, under crowns): the nearest known class in the same kind of parcel, grass wins in gardens
def fill(mask, default, reach):
    k = (cls > 0) & mask; d, (i, j) = nd.distance_transform_edt(~k, return_indices=True)
    u = mask & (cls == 0); v = cls[i[u], j[u]].copy(); v[d[u] * PS > reach] = default
    if default == 1: v[(v == 2) | (v == 3)] = np.where(d[u][(v == 2) | (v == 3)] * PS > 0.7, 1, v[(v == 2) | (v == 3)])
    return u, v
for m, df, rc in ((par[5] & ~Rb, 1, 6), (par[13] & ~Rb, 2, 4), (big & ~Rb, 4, 8)):
    u, v = fill(m, df, rc); cls[u] = v
# majority smoothing
def smooth(c, s):
    best = np.full(c.shape, -1.0); o = np.zeros_like(c)
    for k in range(1, 7):
        m = nd.gaussian_filter((c == k).astype(np.float32), s); t = m > best; best[t] = m[t]; o[t] = k
    return o
sp = ras(sportp.difference(bld)) & (nd.median_filter(H, 5) < 2)
red = nd.binary_closing(sp & (a > 7) & (Lm > 40), iterations=6); cls[red & sp] = 5; cls[sp & ~red & (cls != 1)] = 6; cls[sp & ~red & (Lm > 52) & (a > -13)] = 6
out = smooth(cls, 2.0)
for k in range(1, 7):                           # islands under 2.5 m2 join their surroundings
    lb, n = nd.label(out == k); sz = np.bincount(lb.ravel()); small = (sz[lb] * PS * PS < 2.5) & (out == k); out[small] = 0
hole = out == 0; idx = nd.distance_transform_edt(hole, return_distances=False, return_indices=True); out = out[idx[0], idx[1]]
def vec(mask):                                  # smooth outline of a raster class
    m = np.pad(nd.gaussian_filter(mask.astype(np.float32), 1.1), 1); g = None; ps = []
    for c in measure.find_contours(m, 0.5):
        if len(c) < 8: continue
        c = c - 1; q = Polygon([(X0 + (x + 0.5) * PS, Y1 - (y + 0.5) * PS) for y, x in c]).buffer(0)
        if q.area > 0.8: ps.append(q)
    ps.sort(key=lambda p: -p.area)
    for q in ps: g = q if g is None else g.symmetric_difference(q)
    return g.simplify(0.07).buffer(0) if g is not None else Polygon()
inner = clean(AREA.difference(street).difference(unary_union(list(tech.values()))), 0.3)
G5 = unary_union([g for f, g in P if f["druhpozemkukod"] == 5]); G14 = unary_union([g for f, g in P if f["druhpozemkukod"] == 14])
F = {}; rest = inner.intersection(AREA)
for name, k in (("tartan", 5), ("hriste", 6), ("zemina", 3), ("asfalt_dvur", 4), ("dlazba_dvur", 2)):
    g = vec(out == k).intersection(rest); g = clean(g, 0.8)
    if name in ("tartan", "hriste"): g = clean(g.intersection(sportp), 25)
    if g.is_empty: continue
    F[name] = g; rest = rest.difference(g)
F["trava"] = clean(rest, 0.02)
gr_in = green.intersection(F["trava"])
bedp = clean(beds, 0.3)
F.update(vozovka=road.difference(bedp), chodnik=walk, pas_zelene=sgreen.difference(bedp), **{"t_" + k: clean(v.difference(walk), 0.2) for k, v in tech.items()})
F["mulc"] = clean(bedp.difference(walk).difference(unary_union(list(tech.values()))), 0.3)
for k in list(F):
    if k in ("trava", "zemina", "dlazba_dvur", "asfalt_dvur"): F[k] = clean(F[k].difference(F["mulc"]), 0.02)
pickle.dump(dict(plochy={k: shapely.set_precision(v.intersection(AREA), 0.001) for k, v in F.items()}, domy=bld0, haly=halls, ulice=street), open("viz/povrchy.pkl", "wb"))
np.savez_compressed("viz/povrchy_rastr.npz", cls=out.astype(np.int8), rb=Rb)
print({k: (round(v.area), len(getattr(v, "geoms", [v]))) for k, v in F.items()}, "sum", round(sum(v.area for v in F.values())), "area", AREA.area)
if __name__ == "__main__":
    C = dict(trava=(110, 160, 70), zemina=(130, 95, 60), asfalt_dvur=(150, 150, 150), dlazba_dvur=(205, 195, 180), tartan=(200, 90, 60), hriste=(120, 190, 160), vozovka=(80, 80, 85), chodnik=(225, 225, 225), pas_zelene=(60, 200, 60), mulc=(100, 60, 30), t_mlat=(230, 200, 130), t_pisek=(255, 235, 150), t_asfalt=(110, 110, 120), t_dlazba=(240, 170, 170))
    im = Image.new("RGB", (N, N), (255, 0, 255)); d = ImageDraw.Draw(im)
    def dr(g, c):
        for p in getattr(g, "geoms", [g]):
            if p.geom_type != "Polygon": continue
            t = Image.new("L", im.size) if p.interiors else None; px = lambda r: [((x - X0) / PS, (Y1 - y) / PS) for x, y in r.coords]
            if t is None: d.polygon(px(p.exterior), fill=c)
            else:
                e = ImageDraw.Draw(t); e.polygon(px(p.exterior), fill=255); [e.polygon(px(h), fill=0) for h in p.interiors]; im.paste(c, mask=t)
    for k, g in F.items(): dr(g, C[k])
    dr(bld, (170, 60, 50)); im.save("viz/povrchy.png")
