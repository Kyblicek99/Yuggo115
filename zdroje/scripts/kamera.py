"""Místo pro otočnou kameru na uliční straně (#326): jakou část předprostoru vidí z různých bodů fasády. Čte zdroje/viz/house_v6.glb, souřadnice scény v metrech."""
import trimesh, numpy as np
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
s = trimesh.load('zdroje/viz/house_v6.glb', process=False); T = []
for u in s.graph.nodes_geometry:
    M, g = s.graph[u]
    if g.startswith(('auto', 'kamera')): continue
    m = s.geometry[g]; v = trimesh.transform_points(m.vertices, M)[m.faces]; T.append(v[v[..., 2].min(1) < .6])
sc = rs.EmbreeScene(); TriangleMesh(sc, np.concatenate(T).astype('f4'))
def zem(x, z):
    """výška dlažby: nájezd do garáže změřený přímo v modelu, jinde rovina předprostoru"""
    o = np.stack([x, np.full(len(x), 1.6), z], 1).astype('f4'); r = sc.run(o, np.repeat([[0, -1, 0]], len(x), 0).astype('f4'), query='DISTANCE'); return np.where((x > 5.1) & (x < 8.4), np.clip(1.6 - r, -.1, .9), .87)
def mriz(x0, x1, z0, z1): X, Z = np.meshgrid(np.arange(x0 + .1, x1, .15), np.arange(z0 + .1, z1, .15)); return X.ravel(), Z.ravel()
C = {'před vchodem': (.3, 2.5, -2.6, -.9), 'zbytek předprostoru': (.1, 4.8, -4.9, -.9), 'nájezd': (5.3, 8.0, -4.9, -.9), 'chodník': (-3, 11, -7.4, -5.1)}; V = {'zem': .05, 'hruď a hlava': 1.45}
def vidi(k):
    o = []
    for n, b in C.items():
        x, z = mriz(*b)
        for vn, dv in V.items():
            p = np.stack([x, zem(x, z) + dv, z], 1); d = p - k; l = np.linalg.norm(d, axis=1); r = sc.run(np.repeat([k], len(p), 0).astype('f4'), (d / l[:, None]).astype('f4'), query='DISTANCE'); o.append(int(round(100 * float((r > l - .03).mean()))))
    return o
if __name__ == '__main__':
    print('x, y, vysazení od omítky (m) |', ' | '.join(f'{n}: zem, postava' for n in C), '(% viditelné plochy)')
    for x in (.10, .20, .30, .38):
        for y in (3.75, 4.0, 4.2, 4.4, 4.6, 4.8):
            for v in (.12, .25): print(f'{x:.2f} {y:.2f} {v:.2f} |', *vidi(np.array([x, y, -.782 - v])))
    for x, y in ((2.05, 4.0), (2.05, 4.4), (2.3, 4.4), (2.3, 3.4), (2.45, 3.0)): print('vpravo od okna', x, y, *vidi(np.array([x, y, -.782 - .12])))
    print('pod hranou stříšky', *vidi(np.array([.35, 3.40, -1.15])), '| uprostřed', *vidi(np.array([1.2, 3.40, -1.18])))
