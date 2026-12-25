import sys, numpy as np
from scipy import ndimage
exec(open(sys.argv[1] + '/scripts/dsm_cmp.py').read().split('import collections')[0])
# z-buffer of LOD2 (near parts) in world grid
H = np.full(D.shape, np.nan); IB = np.zeros(D.shape, np.int64)
for m, ib in zip(near_parts, ibo_ids):
    T = m.triangles
    E, N = world(T[..., 0], T[..., 2]); Yv = T[..., 1]
    c = (E - EX0) / PS - 0.5; r = (NY1 - N) / PS - 0.5
    for k in range(len(T)):
        c0, c1 = int(np.floor(c[k].min())), int(np.ceil(c[k].max())); r0, r1 = int(np.floor(r[k].min())), int(np.ceil(r[k].max()))
        c0 = max(c0, 0); r0 = max(r0, 0); c1 = min(c1, D.shape[1] - 1); r1 = min(r1, D.shape[0] - 1)
        if c1 < c0 or r1 < r0: continue
        cc, rr = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
        x0, y0 = c[k, 0], r[k, 0]; x1, y1 = c[k, 1], r[k, 1]; x2, y2 = c[k, 2], r[k, 2]
        det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(det) < 1e-9: continue
        l0 = ((y1 - y2) * (cc - x2) + (x2 - x1) * (rr - y2)) / det
        l1 = ((y2 - y0) * (cc - x2) + (x0 - x2) * (rr - y2)) / det
        l2 = 1 - l0 - l1
        ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not ins.any(): continue
        z = l0 * Yv[k, 0] + l1 * Yv[k, 1] + l2 * Yv[k, 2]
        R_, C_ = rr[ins], cc[ins]; zz = z[ins]
        cur = H[R_, C_]; upd = np.isnan(cur) | (zz > cur)
        H[R_[upd], C_[upd]] = zz[upd]; IB[R_[upd], C_[upd]] = ib
np.save(sys.argv[1] + '/dmp/lod2_H.npy', H); np.save(sys.argv[1] + '/dmp/lod2_IB.npy', IB)
dsmY = Dm - Y0
diff = dsmY - H
from PIL import Image
v = np.clip(diff, -3, 3); rgb = np.zeros(D.shape + (3,), np.uint8)
rgb[..., 0] = np.where(np.isnan(v), 40, 128 + np.nan_to_num(v) * 42); rgb[..., 2] = np.where(np.isnan(v), 40, 128 - np.nan_to_num(v) * 42); rgb[..., 1] = np.where(np.isnan(v), 40, 128 - np.abs(np.nan_to_num(v)) * 42)
Image.fromarray(rgb).resize((1360, 1360), 0).save(sys.argv[1] + '/dmp/diff.png')
ok = ~np.isnan(diff); print("pixels", ok.sum(), "median abs", np.median(np.abs(diff[ok])), "p90", np.percentile(np.abs(diff[ok]), 90))
