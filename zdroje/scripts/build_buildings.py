"""Cut Brno LOD2 buildings within radius of the house; per building mesh in S-JTSK absolute coords.
usage: build_buildings.py I3SDIR CX CY R OUT.pkl
"""
import sys, os, json, pickle, numpy as np, DracoPy
d, cx, cy, R, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
cache = os.path.join(d, "cache")
pages = {}
def node_by_res(res):
    for fn in os.listdir(cache):
        if fn.startswith("nodepages_"):
            p = int(fn.split("_")[1])
            if p not in pages: pages[p] = json.load(open(os.path.join(cache, fn)))["nodes"]
    for p, ns in pages.items():
        for n in ns:
            if n.get("mesh", {}).get("geometry", {}).get("resource") == res: return n
meta = json.load(open(os.path.join(d, "nodes.json")))
buildings = {}   # ID_SEG -> dict(attrs, verts list, faces list)
for nd in meta["nodes"]:
    res = nd["res"]; n = node_by_res(res)
    c = np.array(n["obb"]["center"])
    m = DracoPy.decode(open(os.path.join(cache, f"nodes_{res}_geometries_1"), "rb").read())
    P = np.asarray(m.points, np.float64) + c
    F = np.asarray(m.faces, np.int64).reshape(-1, 3)
    fidx = [a for a in m.attributes if a["unique_id"] == 3 or a["attribute_type"] == 4][-1]["data"].reshape(-1).astype(int)
    A = nd["attrs"]
    ffeat = fidx[F[:, 0]]
    for k in np.unique(ffeat):
        sel = F[ffeat == k]
        vids = np.unique(sel)
        pts = P[vids]
        ctr = pts[:, :2].mean(0)
        if np.hypot(ctr[0] - cx, ctr[1] - cy) > R: continue
        remap = -np.ones(len(P), int); remap[vids] = np.arange(len(vids))
        sid = A["ID_SEG"][k]
        b = buildings.setdefault(sid, {"attrs": {kk: (vv[k] if vv else None) for kk, vv in A.items()}, "parts": []})
        b["parts"].append((pts, remap[sel]))
for sid, b in buildings.items():
    V, Fs, off = [], [], 0
    for pts, f in b["parts"]:
        V.append(pts); Fs.append(f + off); off += len(pts)
    b["V"] = np.vstack(V); b["F"] = np.vstack(Fs); del b["parts"]
pickle.dump(buildings, open(out, "wb"))
print(len(buildings), "building segments", sum(len(b["F"]) for b in buildings.values()), "faces")
