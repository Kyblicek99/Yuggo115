"""Download Brno LOD2 buildings (I3S SceneServer) around a point, in S-JTSK, write OBJ + JSON attributes.
usage: fetch_i3s.py OUTDIR CX CY RADIUS
"""
import sys, json, gzip, os, math, urllib.request, concurrent.futures as cf
import numpy as np, DracoPy

BASE = "https://gis.brno.cz/ags1/rest/services/OMI/OMI_3D_budovy_lod2_obarveny_sjtsk/SceneServer/layers/0"
out, cx, cy, R = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
os.makedirs(out, exist_ok=True)
cache = os.path.join(out, "cache"); os.makedirs(cache, exist_ok=True)

def get(path):
    fn = os.path.join(cache, path.replace("/", "_"))
    if os.path.exists(fn):
        return open(fn, "rb").read()
    for i in range(4):
        try:
            b = urllib.request.urlopen(BASE + "/" + path, timeout=60).read()
            break
        except Exception as e:
            if i == 3: raise
    if b[:2] == b"\x1f\x8b":
        b = gzip.decompress(b)
    open(fn, "wb").write(b)
    return b

layer = json.loads(get("?f=json"))
npp = layer["nodePages"]["nodesPerPage"]
pages = {}
def node(i):
    p = i // npp
    if p not in pages:
        pages[p] = json.loads(get(f"nodepages/{p}"))["nodes"]
    return pages[p][i % npp]

def hits(n):
    c = n["obb"]["center"]; h = n["obb"]["halfSize"]
    r = math.sqrt(h[0]**2 + h[1]**2 + h[2]**2)
    return abs(c[0]-cx) <= R + r and abs(c[1]-cy) <= R + r

# walk to leaves (highest LOD)
leaves, stack = [], [0]
while stack:
    n = node(stack.pop())
    if not hits(n): continue
    ch = n.get("children") or []
    if ch: stack.extend(ch)
    elif "mesh" in n: leaves.append(n)
print("leaf nodes:", len(leaves), file=sys.stderr)

fields = [a["key"] for a in layer["attributeStorageInfo"]]
names = {a["key"]: a["name"] for a in layer["attributeStorageInfo"]}

def load_attr(res, key, info):
    b = get(f"nodes/{res}/attributes/{key}/0")
    cnt = int(np.frombuffer(b[:4], np.uint32)[0])
    vt = info["attributeValues"]["valueType"]
    if vt in ("Int32", "Oid32"): return np.frombuffer(b[4:4+4*cnt], np.int32).tolist()
    if vt == "Float64":
        off = 8  # header padded to 8 for doubles
        return np.frombuffer(b[off:off+8*cnt], np.float64).tolist()
    if vt == "Int16": return np.frombuffer(b[4:4+2*cnt], np.int16).tolist()
    if vt == "Float32": return np.frombuffer(b[4:4+4*cnt], np.float32).tolist()
    return None

def fetch(n):
    res = n["mesh"]["geometry"]["resource"]
    d = DracoPy.decode(get(f"nodes/{res}/geometries/1"))
    pts = np.asarray(d.points, dtype=np.float64)
    faces = np.asarray(d.faces, dtype=np.int64).reshape(-1, 3)
    fid = None
    for a in d.attributes if hasattr(d, "attributes") else []:
        pass
    # feature-index generic attribute (per vertex) + metadata feature ids
    meta = d.metadata if hasattr(d, "metadata") else None
    attrs = {}
    for a in layer["attributeStorageInfo"]:
        try: attrs[a["name"]] = load_attr(res, a["key"], a)
        except Exception: pass
    return res, pts, faces, d, attrs

results = []
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(fetch, leaves):
        results.append(r)

json.dump({"center": [cx, cy], "radius": R, "nodes": [
    {"res": r[0], "nverts": len(r[1]), "nfaces": len(r[2]), "attrs": r[4]} for r in results]},
    open(os.path.join(out, "nodes.json"), "w"))
import pickle
pickle.dump([(r[0], r[1], r[2], r[3].get_attribute_by_unique_id if False else None) for r in results], open(os.path.join(out, "raw.pkl"), "wb"))
print("done", sum(len(r[2]) for r in results), "faces", file=sys.stderr)
