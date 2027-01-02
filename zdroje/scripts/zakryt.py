"""Mřížka plných budov pro vynechání toho, co je za domy schované (plynule.js).
Každá buňka 0,5 × 0,5 m má výšku, do které je v ní určitě dům: střecha z modelu města, zmenšená o přesahy (1,5 m) a snížená o 30 cm.
Spustit po každém build_v4.py:  python3 scripts/zakryt.py   ->  modely/zakryt.bin (gzip, 640 × 640 bajtů, 0 = nic, jinak výška = b/4 − 12 m)"""
import gzip, os, numpy as np, trimesh
from scipy import ndimage as nd
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); N, K, O = 640, .5, -160.
s = trimesh.load(os.path.join(Z, 'viz', 'context_v4.glb'), process=False); H = np.full((N, N), -99., np.float32)      # [z, x]
sit = [n for n in s.graph.nodes_geometry if n.startswith('budovy_') and not any(q in n for q in ('_det_', '_okna_'))]
for n in sit:
    M, g = s.graph[n]; m = s.geometry[g]; V = trimesh.transform_points(m.vertices, M); T = V[m.faces]
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(nn, axis=1); T = T[(a > 1e-6) & (np.abs(nn[:, 1]) > .25 * a)]      # jen střechy
    lo, hi = T.min(1), T.max(1); T = T[(hi[:, 0] > O) & (lo[:, 0] < -O) & (hi[:, 2] > O) & (lo[:, 2] < -O)]
    for t in T:
        i0, j0 = np.clip(np.floor((t.min(0)[[0, 2]] - O) / K).astype(int), 0, N - 1); i1, j1 = np.clip(np.ceil((t.max(0)[[0, 2]] - O) / K).astype(int), 0, N - 1)
        X, Y = np.meshgrid(O + (np.arange(i0, i1 + 1) + .5) * K, O + (np.arange(j0, j1 + 1) + .5) * K); A, B, C = t[:, [0, 2]]
        d = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])
        if abs(d) < 1e-9: continue
        u = ((X - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (Y - A[1])) / d; v = ((B[0] - A[0]) * (Y - A[1]) - (X - A[0]) * (B[1] - A[1])) / d; q = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        h = t[0, 1] + u * (t[1, 1] - t[0, 1]) + v * (t[2, 1] - t[0, 1]); S = H[j0:j1 + 1, i0:i1 + 1]; S[q] = np.maximum(S[q], h[q])
je = H > -50; je = nd.binary_opening(je, iterations=2); H = np.where(je, H, 99); mn = nd.minimum_filter(H, 3)
plne = nd.binary_erosion(je, nd.generate_binary_structure(2, 2), iterations=3)
def obdelnik(x0, x1, z0, z1, h): i0, i1, j0, j1 = [int(round((v - O) / K)) for v in (x0, x1, z0, z1)]; plne[j0:j1, i0:i1] = True; mn[j0:j1, i0:i1] = h + .3
h_ = min(mn[324:333, i].min() for i in (int((-2.75 - O) / K), int((11.25 - O) / K))) - .3; print('sousedé', h_)
obdelnik(-2.5, 11., 1.5, 6.5, h_); obdelnik(0, 8.5, 1., 7.5, 10.9)      # č. 115 podle modelu domu po strop 3. NP; řadové domy na sebe navazují, mezera po zmenšení se zaplní
B = np.where(plne & (mn > -11), np.clip(np.floor((mn - .3 + 12) * 4), 1, 255), 0).astype(np.uint8)
open(os.path.join(Z, '..', 'modely', 'zakryt.bin'), 'wb').write(gzip.compress(B.tobytes(), 9, mtime=0))
print(len(sit), 'sítí, plných buněk', int((B > 0).sum()), 'max', B.max() / 4 - 12, os.path.getsize(os.path.join(Z, '..', 'modely', 'zakryt.bin')), 'B')
if __name__ == '__main__' and os.environ.get('OBR'):
    from PIL import Image; Image.fromarray(B[200:480, 120:520]).resize((1200, 840), 0).save(os.environ['OBR'])
