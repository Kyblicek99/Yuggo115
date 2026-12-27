"""Slunce v zahradě s mladými stromy a jejich růstem (hlášení #153, #155-#157) -> ../modely/oslun_zahrady.json verze 6.
Spouští se ze zdroje/ po build_house_v6.py, build_v4.py a trees_real.py (potřebuje balíček embreex). Čte verzi 5 nebo 6, dá se spustit opakovaně.
Hodiny bez stromů (domy, ploty, tkanina, terén) zůstávají z původního podrobného výpočtu. Nově se počítá podíl, který projde korunami:
po 20 minutách paprsek ke slunci, koruna v listí propustí pětinu, v dubnu bez listí 65 %, jehličnan vždy pětinu.
Pořadí v souboru: výška, plocha, 6 měsíců v roce výsadby, dnešní dům, 6 měsíců bez stromů, zisk bez švestky / bez ořechu / bez obou / nic, 6 měsíců za 5, 10 a 20 let."""
import json, base64, struct, numpy as np, trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
LAT = np.radians(49.2075); UX, UY, VX, VY = -.0892, -.9960, -.9960, .0892; F = "../modely/oslun_zahrady.json"
J = json.load(open(F)); b = base64.b64decode(J["b"]); nx, nz = struct.unpack("<HH", b[:4]); N = nx * nz; assert J["v"] in (5, 6)
R = np.stack([np.frombuffer(b[4 + (3 + k) * N:4 + (4 + k) * N], np.uint8) for k in range(17)]).astype(float); NT = R[7:13]; AD = np.stack([np.frombuffer(b[len(b) - (6 - k) * N:][:N], np.uint8) for k in range(6)]).astype(float); ROZ = R[6] - AD.mean(0)      # ROZ = o kolik víc slunce bylo s dnešním domem
Y = np.frombuffer(b[4:4 + 2 * N], "<u2") / 100. - 5; C = np.frombuffer(b[4 + 2 * N:4 + 3 * N], np.uint8)
def slunce(n, h):
    d = np.radians(-23.44) * np.cos(2 * np.pi * (n + 10) / 365); H = np.radians(15 * (h - 12)); e = np.arcsin(np.sin(LAT) * np.sin(d) + np.cos(LAT) * np.cos(d) * np.cos(H))
    a = np.arctan2(np.sin(H), np.cos(H) * np.sin(LAT) - np.tan(d) * np.cos(LAT)); E, M = -np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e); return e, np.array([E * UX + M * UY, np.sin(e), E * VX + M * VY])
def koruna(t, rok):                                                                 # shluky koruny v daném roce, stejně jako v prohlížeči
    cl = np.array(t["cl"] or [[0, t["cb"] + q * (t["h"] - t["cb"]), 0, max(.25, t["r"] * (1 - q) ** .9)] for q in np.linspace(.03, .97, 12)], float)      # jehličnan = kužel z koulí
    if "rust" in t:
        u = t["rust"]; h, w = np.interp(rok, u["r"], u["h"]), np.interp(rok, u["r"], u["w"]); f = min([t | dict(rok=0)] + t.get("faze", []), key=lambda q: abs(q["rok"] - rok)); cl = np.array(f["cl"], float); kw, kh = w / f["r"], h / f["h"]
        cl = np.column_stack([cl[:, 0] * kw, cl[:, 1] * kh, cl[:, 2] * kw, cl[:, 3] * (kw * kw * kh) ** (1 / 3)])
    return cl + [t["x"], t["y"], t["z"], 0]
ob = []
for f in ("viz/house_v6.glb", "viz/context_v4.glb"):
    for g in trimesh.load(f).dump():
        if g.metadata.get("name", "").startswith("lod2_dnesni"): continue
        T = np.asarray(g.triangles); c = T.mean(1); ob.append(T[(np.hypot(c[:, 0] - 4, c[:, 2] - 25) < 90) & (T[:, :, 1].max(1) > 1)])
ob = np.concatenate(ob).reshape(-1, 3); scena = RayMeshIntersector(trimesh.Trimesh(ob, np.arange(len(ob)).reshape(-1, 3), process=False)); print(len(ob) // 3, "trojúhelníků")
I, K = np.divmod(np.arange(N), nz); P = np.column_stack([.1 + I * .2, Y + .06, 8.75 + K * .2]); LET = (0, 5, 10, 20)
ST = [t for t in json.load(open("../modely/stromy.json")) if np.hypot(t["x"] - 4, t["z"] - 25) < 75]; ruz = [t for t in ST if "rust" in t]; stal = [t for t in ST if "rust" not in t]
sv = next(t for t in ruz if t["sp"] == "svestka"); orech = next(t for t in ruz if t["sp"] == "orech")
def pruchod(cl, d, p): m = np.zeros(len(P), bool); w = cl[None, :, :3] - P[p][:, None]; q = w @ d; m[p] = (((w ** 2).sum(2) - q ** 2 < cl[:, 3] ** 2) & (q > 0)).any(1); return m
suma = {k: np.zeros((6, N)) for k in ("nic", *LET, "bez_sv", "bez_or", "bez_obou")}
for m, n in enumerate((105, 135, 162, 198, 228, 258)):
    for h in np.arange(12 - 8 + 1 / 6, 20, 1 / 3):
        e, d = slunce(n, h)
        if e < np.radians(2): continue
        v = ~scena.intersects_any(P + d * .02, np.tile(d, (N, 1))); p = np.nonzero(v)[0]; suma["nic"][m] += v
        if not len(p): continue
        t_ = lambda t: .2 if t["sp"] == "jehlican" or m else .65
        zak = v.astype(float)
        for t in stal: zak = np.where(pruchod(koruna(t, 0), d, p), zak * t_(t), zak)
        for rok in LET:
            q = [np.where(pruchod(koruna(t, rok), d, p), t_(t), 1) for t in ruz]; suma[rok][m] += zak * np.prod(q, 0)
            if rok == 0:
                for k, vy in (("bez_sv", (sv,)), ("bez_or", (orech,)), ("bez_obou", (sv, orech))): suma[k][m] += zak * np.prod([a for a, t in zip(q, ruz) if not any(t is u for u in vy)], 0)
nic = np.maximum(suma["nic"], 1e-6); M = {k: np.minimum(NT * suma[k] / nic, NT) for k in suma}
z = lambda k: (M[k] - M[0]).mean(0).clip(0); OLD = (M[20].mean(0) + ROZ).clip(0, 255); out = [*M[0], OLD, *NT, z("bez_sv"), z("bez_or"), z("bez_obou"), 0 * OLD, *M[5], *M[10], *M[20]]
json.dump(dict(v=6, roky=LET, b=base64.b64encode(b[:4 + 3 * N] + b"".join(np.round(x).astype(np.uint8).tobytes() for x in out)).decode()), open(F, "w"))
print("bez stromů: můj součet / původní", round(float((suma["nic"].mean(0) / 3)[C == 0].mean()), 2), round(float(NT.mean(0)[C == 0].mean() / 10), 2))
for c, t in ((0, "trávník"), (2, "záhony")):
    k = C == c; lo = 40 if c == 0 else 30; a = lambda x: [round(float(((x[k] >= p) & (x[k] < q)).sum() * .04)) for p, q in ((60, 999), (lo, 60), (-1, lo))]
    print(t, *(f"{r} let: {M[r].mean(0)[k].mean() / 10:.1f} h {a(M[r].mean(0))} m2;" for r in LET), "bez stromů", round(NT.mean(0)[k].mean() / 10, 1), "zisk bez švestky/ořechu h*m2", [round(float(x[k].sum() / 10 * .04)) for x in (z("bez_sv"), z("bez_or"))])
