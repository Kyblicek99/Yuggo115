"""detect chimneys / dormers on LOD2 roofs from DMP 2025 (0.25 m): DSM - LOD2 > thr blobs"""
import sys, json, numpy as np
from scipy import ndimage
from PIL import Image
S = sys.argv[1]
D = np.array(Image.open(S + '/dmp/dmp2025.tif')).astype(float)
H = np.load(S + '/dmp/lod2_H.npy'); IB = np.load(S + '/dmp/lod2_IB.npy')
EX0, NY1, PS = -596985.0, -1158780.0, 0.25
NE = np.array([-596894.48, -1158860.55]); SE = np.array([-596895.22, -1158868.81])
u = (SE - NE) / np.linalg.norm(SE - NE); v = np.array([u[1], -u[0]]); M = (NE + SE) / 2; X0, Z0, Y0 = 4.300, -0.300, 239.83
Dm = ndimage.median_filter(D, 3) - Y0
roof = ~np.isnan(H)
inner = ndimage.binary_erosion(roof, iterations=3)          # 0.75 m from the outline: ignore eave misfit
diff = np.where(inner, Dm - np.nan_to_num(H), 0)
# local roughness: trees are rough, chimneys/dormers have flat tops
rough = ndimage.generic_filter(D, np.std, size=3)
out = []
for thr, kind in ((0.6, "any"),):
    lab, n = ndimage.label(diff > thr)
    for k in range(1, n + 1):
        rr, cc = np.where(lab == k); A = len(rr) * PS * PS
        if A < 0.25: continue
        E = EX0 + (cc + 0.5) * PS; N = NY1 - (rr + 0.5) * PS
        d = np.stack([E - M[0], N - M[1]], -1); x = X0 + d @ u; z = Z0 + d @ v
        h = diff[rr, cc]; top = Dm[rr, cc]
        # oriented extent along x / z
        out.append(dict(x=float(x.mean()), z=float(z.mean()), A=round(A, 2), dx=float(np.ptp(x) + PS), dz=float(np.ptp(z) + PS),
                        hmax=float(np.percentile(h, 90)), top=float(np.percentile(top, 90)), top_raw=float(np.percentile(D[rr, cc] - Y0, 85)), rough=float(np.median(rough[rr, cc])),
                        ib=int(np.bincount(IB[rr, cc]).argmax())))
json.dump(out, open(S + '/dmp/feat.json', 'w'), indent=0)
near = [o for o in out if -80 < o['x'] < 100 and -45 < o['z'] < 25]
near.sort(key=lambda o: (o['z'] > -10, o['x']))
for o in near: print("ib%d x=%6.1f z=%6.1f A=%5.2f %4.1fx%4.1f h=%4.1f top=%5.1f r=%.2f" % (o['ib'], o['x'], o['z'], o['A'], o['dx'], o['dz'], o['hmax'], o['top'], o['rough']))
print(len(out), len(near))
