"""Zelené pásy v ulici pro 3D trávu (#169): trojúhelníky trávy z okolí, které nejsou ničím zakryté.
Spouští se z adresáře zdroje/ po build_v4.py, píše ../modely/trava_ulice.bin (Int16, 9 čísel na trojúhelník, jednotka 2 mm)."""
import numpy as np, trimesh, trimesh.ray.ray_pyembree as rp
s = trimesh.load("viz/context_v4.glb"); R = 45
T = []
for n in ("ulice_trava", "teren_near_pas_zelene", "teren_near_trava"):
    g = s.geometry[n]; t = g.vertices[g.faces]; c = t.mean(1); T.append(t[(np.abs(c[:, 0]) < R) & (c[:, 2] < 0) & (c[:, 2] > -26) & (np.abs(g.face_normals[:, 1]) > .6)])
T = np.concatenate(T)
big = np.ptp(T, axis=1).max(1) > .8
while big.any():                                                      # split long triangles so that the test of cover works
    t = T[big]; L = np.linalg.norm(t - np.roll(t, -1, 1), axis=2); i = L.argmax(1); k = np.arange(len(t)); a, b, c = t[k, i], t[k, (i + 1) % 3], t[k, (i + 2) % 3]; m = (a + b) / 2
    T = np.concatenate([T[~big], np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); big = np.ptp(T, axis=1).max(1) > .8
A = trimesh.util.concatenate([trimesh.Trimesh(g.vertices, g.faces, process=False) for n, g in s.geometry.items() if not n.startswith(("teren_far", "teren_lo", "lo_"))])
c = T.mean(1); loc, ray, _ = rp.RayMeshIntersector(A).intersects_location(c + [0, .012, 0], np.tile([0, 1., 0], (len(c), 1)), multiple_hits=False)
hid = np.zeros(len(c), bool); hid[ray] = loc[:, 1] - c[ray, 1] < .35; T = T[~hid]
ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; T = T[ar > 1e-4]
print("trojúhelníků", len(T), "zakryto", int(hid.sum()), "plocha", round(ar.sum()), "m2"); np.round(T.reshape(-1, 9) / .002).astype("<i2").tofile("../modely/trava_ulice.bin")
