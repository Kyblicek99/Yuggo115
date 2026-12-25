"""Low-poly generic parked cars (same implicit body as the Superb, coarser, scaled per car) for the street."""
import numpy as np, trimesh, pickle, os
import car_v4 as C

CACHE = "./parked_car.pkl"


def template():
    if os.path.exists(CACHE): return pickle.load(open(CACHE, "rb"))
    vol = C.Vol(C.body_field, [-0.98, 0.10, -1.20], [0.98, 1.52, 3.84], 0.03, blur=0.7)
    m = vol.mesh(target=5000)
    V, F = np.asarray(m.vertices), np.asarray(m.faces)
    c = V[F].mean(1); n = m.face_normals
    glass = (c[:, 1] > np.asarray(C.ybelt(c[:, 2])) + 0.02) & (np.abs(n[:, 1]) < 0.93)
    glass |= (c[:, 1] > 1.0) & (n[:, 1] > 0.3) & (np.abs(c[:, 0]) < 0.62) & (((c[:, 2] > 1.72) & (c[:, 2] < 2.5)) | ((c[:, 2] < 0.3) & (c[:, 2] > -0.8)))
    dark = c[:, 1] < 0.30
    for za in (0.0, C.WB): dark |= np.hypot(c[:, 2] - za, c[:, 1] - C.R_T) < C.R_ARCH
    mat = np.where(glass, "sklo", np.where(dark, "plast", "lak"))
    parts = {k: (V, F[mat == k]) for k in ("lak", "sklo", "plast")}
    wl = []
    for za in (0.0, C.WB):
        for s in (1, -1):
            t = trimesh.creation.cylinder(radius=C.R_T, height=0.22, sections=18)
            t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])); t.apply_translation([s * 0.78, C.R_T, za]); wl.append(t)
    w = trimesh.util.concatenate(wl); parts["kolo"] = (w.vertices, w.faces)
    pickle.dump(parts, open(CACHE, "wb"))
    return parts


def place(parts, x, y, z, heading, scale):
    """car centred lengthwise at (x, z), ground y, heading = +1 (front towards +x) or -1"""
    out = {}
    zc = (C.ZF + C.ZR) / 2
    for k, (V, F) in parts.items():
        P = (V - [0, 0, zc]) * scale
        Q = np.c_[P[:, 2] * heading, P[:, 1], -P[:, 0] * heading] + [x, y, z]
        out[k] = (Q, F)
    return out
