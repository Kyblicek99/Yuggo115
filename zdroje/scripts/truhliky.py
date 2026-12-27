"""Osázení okenních truhlíků na věži podle skutečného slunce (hlášení #150) -> ../modely/truhliky.json, modely rostlin jsou v rostliny3d.js.
Spouští se ze zdroje/ po build_house_v6.py a build_v4.py. Truhlíky jsou stejné jako v build_house_v6.py.
Osm bodů na podlaží (nad hranou truhlíku), krok 30 minut, stíní dům se zábradlím, okolní domy a koruny (propouštějí 15 % slunce)."""
import json, numpy as np, trimesh
from multiprocessing import Pool
LAT = np.radians(49.2075); UX, UY, VX, VY = -.0892, -.9960, -.9960, .0892          # natočení domu, stejné jako v index.html
def tris(f, r):
    o = []
    for g in trimesh.load(f).dump():
        if g.metadata.get("name", "").startswith("lod2_dnesni"): continue             # skrytý dnešní dům pro porovnání
        T = np.asarray(g.triangles); c = T.mean(1); o.append(T[(np.hypot(c[:, 0] - 1.2, c[:, 2]) < r) & (T[:, :, 1].max(1) > 4) & (T[:, :, 2].min(1) < -.5)])
    return np.concatenate(o).astype(np.float32)
def slunce(n, h):                                    # den v roce, pravý sluneční čas -> výška a směr ve scéně
    d = np.radians(-23.44) * np.cos(2 * np.pi * (n + 10) / 365); H = np.radians(15 * (h - 12)); e = np.arcsin(np.sin(LAT) * np.sin(d) + np.cos(LAT) * np.cos(d) * np.cos(H))
    a = np.arctan2(np.sin(H), np.cos(H) * np.sin(LAT) - np.tan(d) * np.cos(LAT)); E, N = -np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e); return e, np.array([E * UX + N * UY, np.sin(e), E * VX + N * VY], np.float32)
def podlazi(q):
    nm, y = q; r = []; A, U, V = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    for mes, n in zip((4, 5, 6, 7, 8, 9), (105, 135, 162, 198, 228, 258)):
        s = 0; do = []
        for h in np.arange(4.25, 20, .5):
            e, d = slunce(n, h)
            if e < np.radians(2) or d[2] > 0: continue                                # pod obzorem nebo za fasádou
            P = np.cross(d, V); det = (U * P).sum(1); i = 1 / np.where(abs(det) < 1e-9, np.inf, det); f = 0
            for x in (.66, .79, .92, 1.05, 1.32, 1.45, 1.58, 1.71):
                w = np.array([x, y, -.76], np.float32) - A; u = (w * P).sum(1) * i; k = np.nonzero((u >= 0) & (u <= 1))[0]; Q = np.cross(w[k], U[k]); v = (Q @ d) * i[k]; t = (V[k] * Q).sum(1) * i[k]
                if ((v >= 0) & (u[k] + v <= 1) & (t > .01)).any(): continue
                w = S[:, :3] - [x, y, -.76]; b = w @ d; f += (.15 if ((w ** 2).sum(1) - b ** 2 < S[:, 3] ** 2)[b > 0].any() else 1) / 8
            s += .5 * f
            if f > .2: do.append(h)
        r.append((mes, round(s, 1), f"{min(do)-.25:.4g}–{max(do)+.25:.4g}" if do else "–"))
    return nm, r
if __name__ == "__main__":
    T = np.concatenate([tris("viz/house_v6.glb", 30), tris("viz/context_v4.glb", 120)]); S = np.array([[t["x"] + c[0], t["y"] + c[1], t["z"] + c[2], c[3]] for t in json.load(open("../modely/stromy.json")) for c in t["cl"] if t["z"] < 0]); print(len(T), "trojúhelníků")
    with Pool(3) as p:
        out = []
        for (nm, r), y, xs, patro in zip(p.imap(podlazi, (("2NP", 4.70), ("3NP", 7.72), ("4NP", 11.04))), (4.47, 7.49, 10.81), ((.597, 1.247), (.597, 1.247), (.576, 1.226)), (1, 2, 3)):
            h = round(sum(q[1] for q in r) / 6, 1); print(nm, "průměr", h, "h", r, flush=True)
            for k, x in enumerate(xs):              # pět rostlin na 53 cm: vyšší begónie vzadu, převislé vpředu, druhý truhlík zrcadlově
                R = [["t_" + s, round(x + (d if k == 0 else .53 - d), 3), round(y + .14, 3), z] for s, d, z in (("popenec", .06, -.765), ("begonie", .155, -.715), ("fuchsie", .265, -.755), ("begonie", .375, -.715), ("lobelka", .47, -.765))]
                a, b, c, d = x, x + .53, -.82, -.65; out.append(dict(id=len(out) + 1, plan="Truhlík do polostínu", kus=k + 1, misto=f"okno věže, {patro}. patro", patro=patro, slunce=h, mesice=[q[1] for q in r], plocha=.09, dil=1, okraj=[[[a, y + .175, c], [b, y + .175, c], [b, y + .175, d], [a, y + .175, d], [a, y + .175, c]]], rostliny=R))
        json.dump(dict(zahony=out), open("../modely/truhliky.json", "w"), ensure_ascii=False, separators=(",", ":"))
