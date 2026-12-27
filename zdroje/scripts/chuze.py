"""Kudy chodí postavy v zahradě: výšky povrchu po půl metru a osa cesty. Spouští se z adresáře zdroje/ po build_house_v6.py, píše ../modely/chuze.json."""
import json, numpy as np, trimesh, trimesh.ray.ray_pyembree as rp
s = trimesh.load("viz/house_v6.glb"); G = {n: s.geometry[n] for n in ("trava", "dlazba", "drevo_mustek")}
def y(names, x, z):
    m = trimesh.util.concatenate([trimesh.Trimesh(G[n].vertices, G[n].faces, process=False) for n in names]); o = np.c_[x, np.full(len(x), 3.2), z]
    l, r, _ = rp.RayMeshIntersector(m).intersects_location(o, np.tile([0, -1., 0], (len(o), 1)), multiple_hits=False); h = np.full(len(x), np.nan); h[r] = l[:, 1]; return h
X = np.arange(0, 9.01, .5); Z = np.arange(9, 43.01, .5); gx, gz = np.meshgrid(X, Z); H = y(list(G), gx.ravel(), gz.ravel()).reshape(gx.shape)
for i in range(len(Z)):                                              # místa bez povrchu (záhony) doplněná ze stejné řady
    k = np.isfinite(H[i]); H[i] = np.interp(X, X[k], H[i][k]) if k.any() else (H[i - 1] if i else 0)
osa = []; xx = np.arange(.3, 8.5, .03)
for z in np.arange(12, 40.6, .5):
    h = y(["dlazba", "drevo_mustek"], xx, np.full(len(xx), z)); k = np.isfinite(h); osa.append([float(np.median(xx[k])), float(z)])
osa = np.array(osa); k = np.array([.25, .5, .25]); x = osa[:, 0].copy()
for _ in range(6): x[1:-1] = np.convolve(x, k, "valid")
json.dump(dict(x0=0, z0=9, krok=.5, nx=len(X), nz=len(Z), y=[round(float(v), 3) for v in H.ravel()], osa=[[round(float(a), 2), round(float(b), 2)] for a, b in zip(x, osa[:, 1])]), open("../modely/chuze.json", "w"), separators=(",", ":"))
print("osa", [tuple(np.round(p, 1)) for p in np.c_[x, osa[:, 1]][::6]], "výšky", np.round(H[::8, 8], 2))
