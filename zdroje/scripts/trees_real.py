"""Realistic tree layout: crown = clumps (sub-spheres) + trunk + main branches, per species.
Writes viz/trees_real.json (for the viewer, which dresses clumps with leaf cards) and SolidWorks STL massing."""
import lzma, json, pickle, numpy as np, trimesh, sys
W = "."; OUT = "./model_okoli"
trees = json.load(open(f"{W}/trees_v3.json"))
P = pickle.load(lzma.open(f"{W}/house_v3.pkl.xz"))

_lis = np.array(json.load(open(f"{W}/geodata/odhad_okoli.json"))["listnate"])          # brown or yellow crown in the autumn capture = not a conifer
def species(t, rnd):
    d = (t.get("druh") or "").lower()
    if "lípa" in d: return "lipa"
    if "třeše" in d: return "tresen"
    if "šácholan" in d or "magnolie" in d: return "magnolie"
    if "cypřiš" in d: return "jehlican"
    if d.startswith("ořech"): return "orech"
    if t["h"] / (2 * t["r"]) > 1.6 and rnd.random() < 0.5 and np.hypot(t["x"] - 4.3, t["z"] - 4) > 25: return "listnac" if np.hypot(*(_lis - [t["x"], t["z"]]).T).min() < .6 else "jehlican"
    return "listnac"

items = []
for t in trees:
    items.append(dict(x=t["x"], y=t["y"], z=t["z"], h=t["h"], r=t["r"], druh=t["druh"], zdroj=t["zdroj"]))
# garden trees of the user's model (draped positions)
for path, V, F in P:
    n = path[-1].upper()
    if not (len(path) > 2 and path[2] == "NAUO638" and n.startswith("STROM")): continue
    V = V.astype(float) / 1000; mn, mx = V.min(0), V.max(0); c = (mn + mx) / 2
    fc = V[F].mean(1); rr = np.hypot(fc[:, 0] - c[0], fc[:, 2] - c[2])
    cbot = fc[rr > 0.6, 1].min() - mn[1]
    items.append(dict(x=round(c[0], 2), y=round(mn[1], 2), z=round(c[2], 2), h=round(mx[1] - mn[1], 2), r=round((mx - mn)[[0, 2]].mean() / 2, 2),
                      cb=round(cbot, 2), druh="ořech (tvůj model)" if "O" in n[6:] and len(n) > 7 else "strom z tvého modelu", zdroj="tvůj model"))

# the owner's garden model was moved 0.30 m towards the street together with the house
for t in items:
    if t["zdroj"] == "tvůj model": t["z"] = round(t["z"] - 0.30, 2)
# owner's notes from the viewer (bug reports #18-#27): species, sizes, missing / extra trees
def _near(x, z, d=1.2):
    c = sorted(((np.hypot(t["x"] - x, t["z"] - z), k) for k, t in enumerate(items)))
    return items[c[0][1]] if c and c[0][0] < d else None
for (x, z) in ((13.07, 15.58), (-12.74, 16.89), (21.53, 46.48)):            # conifers
    t = _near(x, z); t["druh"] = "jehličnan (podle tebe)"; t["r"] = round(min(t["r"], 0.3 * t["h"]), 2); t["sp_fix"] = "jehlican"
t = _near(7.12, 47.56); t.update(r=6.0, h=11.5, cb=2.6, druh="ořech (tvůj, velká koruna)")
items.remove(_near(8.83, 44.1))                                               # no tree there
t = _near(7.58, 19.42); t.update(h=3.4, r=.85, cb=.55, druh="bříza himálajská, vícekmenná (čerstvě zasazená)", sp_fix="briza", km=.034)      # to be planted: size from the nursery (#139)
for t in [u for u in items if u["zdroj"] == "tvůj model" and np.hypot(u["x"] - 1.45, u["z"] - 12.52) < 1.6]:
    t.update(h=5.6, r=2.0, cb=2.0, druh="habr, tvarovaný na kmínku (plán, větší koruna podle tebe)", sp_fix="habr")
t = _near(7.03, 28.8); t.update(h=3.0, r=.7, cb=1.15, druh="třešeň (čerstvě zasazená)", sp_fix="tresen", km=.034)
t = _near(1.12, 35.67); t.update(h=5.0, r=2.3, cb=1.4, druh="švestka (plán)", sp_fix="svestka")
items.append(dict(x=12.5, y=1.42, z=20.89, h=7.0, r=3.2, cb=1.8, druh="třešeň (podle tebe)", zdroj="hlášení", sp_fix="tresen"))
t = _near(1.51, 12.12, .3); t.update(x=1.61, y=1.39, z=12.22)                            # moved by the owner in the viewer (#125)
t = _near(.46, 22.72, .3); t.update(x=.18, y=1.70, z=22.07)                             # (#126)
t = _near(9.35, -4.15); t.update(x=8.82, y=1.355, z=-4.1, h=5.6, r=1.9); t = _near(-4.3, -2.3); t.update(x=-3.0, z=-2.1, h=7.1, r=.85)                               # #75: tree of 113 stands right by the 115 boundary
items.append(dict(x=15.1, y=1.65, z=26.77, h=4.2, r=1.6, cb=0.3, druh="tis červený (podle tebe)", zdroj="hlášení", sp_fix="jehlican"))   # #84
for (bx, by, bz) in ((0.72, 1.50, 16.05), (0.72, 1.59, 19.09)):                      # #92, #93: two birches by the north fence
    items.append(dict(x=bx, y=by, z=bz, h=7.0, r=2.0, cb=1.3, druh="bříza (podle tebe, u severního plotu)", zdroj="hlášení", sp_fix="briza"))
items.append(dict(x=4.937, y=1.319, z=11.068, h=2.2, r=.6, cb=.35, druh="muchovník Lamarckův, vícekmenný (k výsadbě)", zdroj="hlášení", sp_fix="listnac", km=.02))      # #157, místo #181
# trees the owner is going to buy: size when planted and the likely growth over the years (#153, #155-#157). Estimates for a town garden, no measurements;
# the viewer scales the nearest of the three shapes (planted, 8 and 20 years) to the height and spread of the chosen year.
ROKY = (0, 5, 10, 20)
RUST = [((7.58, 19.42), "bříza himálajská, vícekmenná", .034, (3.4, 5.0, 6.6, 9.0), (.85, 1.5, 2.1, 2.9), (.55, .8, 1.0, 1.3)),
        ((.72, 16.05), "bříza bělokorá", .024, (5.0, 7.0, 9.0, 12.5), (.75, 1.4, 2.0, 2.9), (1.9, 2.1, 2.3, 2.6)),              # bought tall: slim stem, girth about 14 cm, small crown
        ((.72, 19.09), "bříza bělokorá", .023, (4.8, 6.7, 8.7, 12.0), (.7, 1.35, 1.95, 2.8), (1.8, 2.0, 2.2, 2.5)),
        ((7.03, 28.8), "třešeň", .034, (3.0, 4.2, 5.4, 6.8), (.7, 1.5, 2.2, 3.1), (1.15, 1.3, 1.5, 1.7)),
        ((1.12, 35.25), "švestka", .028, (2.6, 3.6, 4.5, 5.4), (.6, 1.3, 1.9, 2.5), (1.0, 1.1, 1.3, 1.5)),
        ((4.937, 11.068), "muchovník Lamarckův, vícekmenný", .02, (2.2, 3.1, 4.0, 5.0), (.6, .95, 1.2, 1.4), (.35, .5, .7, 1.0))]     # kept narrow by pruning: 1.9 m to the wall, 0.8 m to the balcony
for (x, z), druh, km, H, R, CB in RUST:
    t = _near(x, z); k = next(i for i, u in enumerate(items) if u is t); at = lambda A, y: round(float(np.interp(y, ROKY, A)), 2)
    t.update(h=H[0], r=R[0], cb=CB[0], km=km, druh=druh + " (k výsadbě)", rust=dict(r=ROKY, h=H, w=R, cb=CB, d=druh))
    for y in (8, 20): items.append({**{a: b for a, b in t.items() if a not in ("km", "rust")}, "h": at(H, y), "r": at(R, y), "cb": at(CB, y), "faze": (k, y), "druh": druh})
# grown trees of the garden only keep growing slowly
for (x, z), H, R in (((7.12, 47.56), (11.5, 12.1, 12.6, 13.5), (6.0, 6.3, 6.6, 7.0)), ((.18, 22.07), (9.33, 10.2, 11.0, 12.2), (2.59, 2.8, 3.0, 3.3))):
    t = _near(x, z); t["rust"] = dict(r=ROKY, h=H, w=R, cb=[t["cb"]] * 4, d=t["druh"])
# #201, #202: the crowns of both hornbeams and of the maple sit one metre lower than in the plan (nobody walks upright under the hornbeams)
NIZ = [_near(.42, 11.64, .3), _near(1.61, 12.22, .3), _near(.18, 22.07, .3)]
def dolu(t, d=1.0):
    t["h"] = round(t["h"] - d, 2); t["cb"] = round(t["cb"] - d, 2)
    for c in t["cl"]: c[1] = round(c[1] - d, 2)
    for b in t["br"]:
        if b[1] > .05: b[1] = round(b[1] - d, 2)                                       # the foot of the trunk stays
        b[5] = round(b[5] - d, 2)
    if "rust" in t: t["rust"] = {**t["rust"], "h": [round(v - d, 2) for v in t["rust"]["h"]], "cb": [round(v - d, 2) for v in t["rust"]["cb"]]}
    return t
out = []; meshes = []
for i, t in enumerate(items):
    rnd = np.random.default_rng(1000 + (t["faze"][0] if "faze" in t else i))
    sp = t.get("sp_fix") or ("orech" if t["druh"].startswith("ořech") else species(t, rnd))
    h, r = float(t["h"]), float(t["r"])
    if "cb" in t: cb = t["cb"]
    else: cb = {"lipa": 0.33, "tresen": 0.28, "magnolie": 0.12, "jehlican": 0.12, "listnac": 0.28, "orech": 0.25, "briza": 0.2, "habr": 0.45, "svestka": 0.28}[sp] * h
    cb = float(np.clip(cb, 0.4, 5.5)); ch = h - cb
    rt = float(np.clip(0.05 + 0.016 * h, 0.08, 0.38)) * (0.7 if sp in ("magnolie", "briza") else 1)
    clumps, br = [], []
    lean = rnd.normal(0, 0.04 * r, 2)
    if sp == "jehlican":
        br.append([0, 0, 0, rt, lean[0], h * 0.97, lean[1], 0.03])
    else:
        cy = cb + ch * (0.52 if sp == "lipa" else 0.5)
        ry = ch / 2; ctr = np.array([lean[0], cy, lean[1]])
        nC = int(np.clip(round(4 + r * 1.6 + rnd.integers(0, 3)), 5, 14))
        # top clump + clumps around the envelope
        for k in range(nC):
            if k == 0: d = np.array([0, 1, 0.0])
            else:
                phi = rnd.uniform(0, 2 * np.pi); cth = rnd.uniform(-0.55, 0.85)
                d = np.array([np.sqrt(1 - cth ** 2) * np.cos(phi), cth, np.sqrt(1 - cth ** 2) * np.sin(phi)])
            R = rnd.uniform(0.42, 0.58) * min(r, ry) * (1.0 if k else 0.85)
            pos = ctr + d * np.array([r - R, ry - R, r - R]) * rnd.uniform(0.85, 1.0)
            clumps.append([*pos, R])
        clumps.append([*ctr, 0.55 * min(r, ry)])        # core
        # trunk and main branches
        top = cb + 0.35 * ch
        stems = 3 if sp == "magnolie" else (4 if sp == "briza" else 1)
        bases = []
        for s in range(stems):
            off = np.array([0, 0, 0.0]) if stems == 1 else np.array([np.cos(2 * np.pi * s / stems + 0.4), 0, np.sin(2 * np.pi * s / stems + 0.4)]) * 0.15
            tip = ctr * [1, 0, 1] + np.array([0, top, 0]) + (off * 6 if stems > 1 else 0)
            br.append([*off, rt, *tip, rt * 0.55]); bases.append((off, tip))
        for c in clumps[:-1]:
            off, tip = bases[rnd.integers(0, len(bases))]
            s = rnd.uniform(0.15, 1.0); a = off + (tip - off) * s
            if a[1] < cb * 0.9: a[1] = cb * 0.9 + rnd.uniform(0, 0.2 * ch)
            b = np.array(c[:3]) * 0.9 + a * 0.1
            r0 = rt * rnd.uniform(0.35, 0.5)
            br.append([*a, r0, *b, r0 * 0.3])
            for _ in range(2):
                e = np.array(c[:3]) + rnd.normal(0, 0.45, 3) * c[3]
                br.append([*b, r0 * 0.3, *e, 0.02])
    out.append(dict(x=t["x"], y=t["y"], z=t["z"], h=h, r=r, cb=round(cb, 2), sp=sp, druh=t["druh"], zdroj=t["zdroj"], seed=1000 + i, **{a: t[a] for a in ("km", "rust") if a in t},
                    cl=[[round(float(v), 2) for v in c] for c in clumps], br=[[round(float(v), 2) for v in b] for b in br]))
    if any(t is u for u in NIZ): h, cb = dolu(out[-1])["h"], out[-1]["cb"]; clumps = [np.array(c) for c in out[-1]["cl"]]; br = [list(b) for b in out[-1]["br"]]
    if "faze" in t: q = out.pop(); k, y = t["faze"]; out[k].setdefault("faze", []).append(dict(rok=y, **{a: q[a] for a in ("h", "r", "cb", "cl", "br")})); continue
    # SolidWorks massing (metres -> later mm)
    parts = []
    for b in br:
        p0, p1 = np.array(b[:3]), np.array(b[4:7])
        if np.linalg.norm(p1 - p0) < 0.05: continue
        cyl = trimesh.creation.cylinder(radius=1, segment=[p0, p1], sections=6)
        # taper: scale vertices radially by interpolating radius
        ax = (p1 - p0) / np.linalg.norm(p1 - p0); tt = np.clip((cyl.vertices - p0) @ ax / np.linalg.norm(p1 - p0), 0, 1)
        foot = p0 + np.outer(tt * np.linalg.norm(p1 - p0), ax); rad = b[3] + (b[7] - b[3]) * tt
        cyl.vertices = foot + (cyl.vertices - foot) * rad[:, None]
        parts.append(cyl)
    if sp == "jehlican":
        for k in range(4):
            y0 = cb + k * ch * 0.22; hh = ch - k * ch * 0.22; rr0 = r * (1 - k * 0.22)
            cone = trimesh.creation.cone(radius=rr0, height=hh, sections=10)
            cone.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])); cone.apply_translation([lean[0], y0, lean[1]])
            parts.append(cone)
    else:
        for c in clumps:
            s = trimesh.creation.icosphere(subdivisions=1, radius=c[3])
            s.vertices *= rnd.uniform(0.86, 1.12, (len(s.vertices), 1))
            s.apply_translation(c[:3]); parts.append(s)
    m = trimesh.util.concatenate(parts); m.apply_translation([t["x"], t["y"], t["z"]]); meshes.append((t["zdroj"], m))

json.dump(out, open(f"{W}/viz/trees_real.json", "w"), ensure_ascii=False, separators=(",", ":"))
ctx = trimesh.util.concatenate([m for z, m in meshes if z != "tvůj model"]); ctx.apply_scale(1000); ctx.export(f"{OUT}/stromy.stl")
gar = trimesh.util.concatenate([m for z, m in meshes if z == "tvůj model"]); gar.apply_scale(1000); gar.export(f"{OUT}/stromy_zahrada_realisticke.stl")
with open(f"{OUT}/stromy_umisteni.csv", "w", encoding="utf-8-sig") as f:
    f.write("c;druh;typ_koruny;zdroj;x_mm;y_mm;z_mm;vyska_m;koruna_prumer_m;nasazeni_koruny_m\n")
    for i, q in enumerate(out, 1):
        f.write(f"{i};{q['druh']};{q['sp']};{q['zdroj']};{round(q['x']*1000)};{round(q['y']*1000)};{round(q['z']*1000)};{q['h']};{2*q['r']:.1f};{q['cb']}\n")
import collections; print(len(out), collections.Counter(q["sp"] for q in out), len(ctx.faces), len(gar.faces))
