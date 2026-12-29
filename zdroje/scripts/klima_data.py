"""Z výsledků klima_proud.py udělá modely/klima.json: teploty 1,1 m nad podlahou, průměry místností a dráhy proudění pro každou variantu.
Spuštění ze složky zdroje: python3 scripts/klima_data.py <složka s výsledky> ../modely/klima.json"""
import sys, os, json, base64, numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__)); from klima_proud import *
sl, ven = sys.argv[1:3]; T0, DT = 18., .1
def teplo(t): return np.clip(np.round((t - T0) / DT), 0, 249).astype("u1")
def zpracuj(var):
    g = np.load(f"{sl}/{var}_g.npz"); B, Z, lo, K = g["B"], g["Z"], g["lo"], list(g["K"]); nx, ny, nz = B.shape
    b = np.fromfile(f"{sl}/{var}.out", "f4"); F = b[:4 * B.size].reshape(4, nz, ny, nx).transpose(0, 3, 2, 1); W = b[4 * B.size:].tolist(); T, U = F[0], F[1:]; o = dict(W=[int(round(w, -1)) for w in W], m={}, p={})
    for j, k in enumerate(K):                                     # pobytová zóna do 1,8 m
        y0 = int(round((Y[k[0]] - lo[1]) / H)); s = np.zeros(B.shape, bool); s[:, y0 + 1:y0 + 18] = True; m = (Z == j) & B & s
        if m.any(): w = np.sqrt((U[:, m] ** 2).sum(0)); o["m"][k] = [round(float(T[m].mean()), 1), round(float(np.percentile(T[m], 5)), 1), round(float(np.percentile(T[m], 95)), 1), round(float(w.mean()), 2), round(float(np.percentile(w, 98)), 2)]
    for p in sorted({k[0] for k in K}):
        j = int((Y[p] + 1.1 - lo[1]) / H); a = B[:, j]; t = teplo(ndimage.uniform_filter(np.where(a, T[:, j], 0), 3) / np.maximum(ndimage.uniform_filter(a.astype(float), 3), .01)); t[~a] = 255; o["p"][p] = base64.b64encode(t.T.tobytes()).decode()
    # dráhy vzduchu: od výústí po proudu, ve dveřích po i proti proudu
    def u(P):
        q = ((np.array(P) - lo) / H - .5)[:, None]; return np.array([ndimage.map_coordinates(U[a], q, order=1, mode="nearest")[0] for a in range(3)])
    def volno(P): i = ((np.array(P) - lo) / H).astype(int); return (i >= 0).all() and (i < B.shape).all() and B[tuple(i)]
    def draha(P, smer, delka, vmin):
        L, P, s, c = [], np.array(P, float), 0., 0.
        while s < delka and volno(P):
            v = u(P) * smer; r = np.linalg.norm(v)
            if r < vmin: break
            v2 = u(P + v / r * .03) * smer; r2 = max(1e-6, np.linalg.norm(v2)); L.append((*P, float(ndimage.map_coordinates(T, ((P - lo) / H - .5)[:, None], order=1, mode="nearest")[0]), c)); d = v2 / r2 * .06; c += .06 / max(r, .05); P = P + d; s += .06
        return L
    S = []
    for un in VAR[var]["j"]:
        if un["t"] == "s":
            (x, y, z), (a, s) = un["p"], un["s"]; S += [((x + s * .32, y + .06, z + q * un["sir"] / 2), 9.) for q in np.linspace(-.85, .85, 9)]
        else:                                                     # kanálová: nahoře ve skříních
            for a, s, rov, stred, sir, pod, y in un["kam"]:
                for q in np.linspace(-.8, .8, 6):
                    P = [0, y + .05, 0]; P[a] = rov + s * .15; P[2 - a] = stred + q * sir / 2
                    while not volno(P) and abs(P[a] - rov) < 1: P[a] += s * .05
                    S.append((tuple(P), 7.))
    DR = []
    for P, d in S: DR.append(draha(P, 1, d, .035))
    for k, x0, z0, x1, z1 in (D3 if var[0] == "3" else D2):
        for h in (.35, 1.75):
            P = ((x0 + x1) / 2, Y[k[0]] + h, (z0 + z1) / 2)
            if volno(P): A, C = draha(P, -1, 1.5, .02), draha(P, 1, 2.2, .02); c0 = A[-1][4] if A else 0; DR.append([(*q[:4], c0 - q[4]) for q in A[::-1]] + [(*q[:4], c0 + q[4]) for q in C[1:]])
    L = []
    for d in DR:
        if len(d) < 6: continue
        d = np.array(d); n = max(5, int(len(d) * .06 / .16)); i = np.round(np.linspace(0, len(d) - 1, n)).astype(int); d = d[i]; q = np.c_[np.round(d[:, :3] * 100), np.round(d[:, 3] * 10), np.round(d[:, 4] * 10)].astype(int); L.append(q.ravel().tolist())
    o["l"] = L; return o, dict(o=[float(lo[0]), float(lo[2])], n=[nx, nz], h=H)
V_, M_ = {}, {}
POUZITE = ['3_steny', '3_steny_z', '3_skrin', '3_chodba', '3_pracovna', '3_pokoj', '3_bez', '2_steny', '2_obyvak', '2_nad']   # varianty se sníženým stropem chodby (3_kanal*, 2_kanal) majitel zamítl
for var in POUZITE:
    if os.path.exists(f"{sl}/{var}.out") and os.path.getmtime(f"{sl}/{var}.out") > os.path.getmtime(f"{sl}/{var}.in"): V_[var], M_[var[0]] = zpracuj(var); print(var, V_[var]["W"], {k: v[0] for k, v in V_[var]["m"].items()}, len(V_[var]["l"]), "drah")
# místnosti za zavřenými dveřmi bez výústě se v proudění za pár minut neustálí, platí pro ně výpočet po hodinách
for var, o in V_.items():
    g = np.load(f"{sl}/{var}_g.npz"); K = list(map(str, g["K"])); N_ = g["net"][:, 0]; o["m"] = {str(k): v for k, v in o["m"].items()}; o["z"] = []
    if VAR[var]["d"]: continue
    for j, k in enumerate(K):
        if k in o["m"] and abs(o["m"][k][0] - N_[j]) < 2.5: continue
        d = N_[j] - o["m"][k][0] if k in o["m"] else 0; o["z"].append(k); o["m"][k] = [round(float(N_[j]), 1), None, None, 0, 0]
        x0, z0, x1, z1 = max((R3 if var[0] == "3" else rb("B"))[k], key=lambda q: (q[2] - q[0]) * (q[3] - q[1])); nx, nz = M_[var[0]]["n"]; a = np.frombuffer(base64.b64decode(o["p"][k[0]]), "u1").reshape(nz, nx).copy(); lo = g["lo"]
        i = lambda q, e: int(round((q - lo[e]) / H)); a[i(z0, 2):i(z1, 2), i(x0, 0):i(x1, 0)] = teplo(np.array(N_[j])); o["p"][k[0]] = base64.b64encode(a.tobytes()).decode()
# zátěž, teploty bez chlazení a chlad za velmi horký den
C = {}
for b, Z, P, Q, j in (("3", Z3, P3, S3, {"C1": 3000, "D1": 2000, "D3": dict(W=3500, Q=700, kam=dict(D2=.33, D3=.33, C2=.34))}), ("2", zb("B"), pb("B"), sb("B"), {"B05": 3000}), ("1", zb("A"), pb("A"), sb("A"), {"A05": 3000})):
    c = C[b] = {}
    for n, st in (("zav", .65), ("zal", .2)): K, o = model(Z, P, Q, {k: 9e3 for k in Z}, stineni=st); c[n] = int(round(o[:, :, 2].sum(1).max(), -2)); K, o = model(Z, P, Q, j, stineni=st); c["den_" + n] = round(float(o[:, :, 2].sum()) / 60000)
    for n, noc in (("bez", 0), ("noc", 3)): K, o = model(Z, P, Q, {}, noc=noc); m = [v[0] for k, v in souhrn(K, o).items() if Z[k][0] > 9]; c[n] = [round(float(min(m))), round(float(max(m)))]
    print(b, c)
# venkovní jednotky a trasy potrubí (návrh umístění): l kreslí se vždycky, lv jen u zvolené varianty
PRAC, JIH = [[1.6, 15.05, 3.6], [1.6, 15.05, 3.85], [8.12, 15.05, 3.85], [8.12, 15.05, 3.5], [8.12, 14.28, 3.5]], [[8.12, 15.05, 3.85], [8.12, 15.05, 5.6], [8.12, 14.28, 5.6]]
SCH = [[1.4, 15.05, 4.2], [.36, 15.05, 4.2], [.36, 15.05, 7.3], [.36, 14.28, 7.3]]
LOZ = [[.43, 11.6, 4.2], [.43, 11.38, 4.2], [2.08, 11.38, 4.2], [2.08, 11.38, 8.3], [2.08, 11.2, 8.3], [2.36, 11.2, 8.3]]      # šachtou a pod stropem záchodu a koupelny, do ložnice skrz příčku
SKR = [[1.6, 15.05, 3.6], [1.6, 15.05, 4.3], [4.6, 15.05, 4.3], [4.6, 15.05, 6.4], [4.6, 14.2, 6.4], [4.6, 14.2, 6.55]]
VEN = [dict(b="3", kv=[.95, 15.03, 3.3, 1.85, 15.73, 3.62], n="z", l=[[[1.4, 15.05, 3.6], [1.4, 15.05, 4.2], [.43, 15.05, 4.2], [.43, 11.6, 4.2], [2.24, 11.3, 4.2], [2.24, 11.3, 3.75]]], lv={'3_steny': [PRAC, JIH, SCH, LOZ], '3_steny_z': [PRAC, JIH, SCH, LOZ], '3_skrin': [SKR, PRAC], '3_pracovna': [PRAC], '3_pokoj': [SCH], '3_chodba': [[[1.4, 15.05, 3.6], [.36, 15.05, 3.62], [.36, 14.28, 3.62]]]}),
       dict(b="2", kv=[7.55, 5.56, 9.06, 8.33, 6.11, 9.34], n="z", l=[[[8.2, 5.7, 9.1], [8.2, 5.7, 8.78], [8.2, 7.95, 8.78], [8.2, 7.95, 4.45]]]),
       dict(b="1", kv=[3.65, 1.42, 8.95, 4.43, 1.97, 9.23], n="z", l=[[[4.4, 1.7, 9.0], [4.45, 1.7, 8.78], [4.45, 4.88, 8.78], [4.45, 4.88, 8.2], [8.2, 4.88, 8.2], [8.2, 4.88, 4.45]]])]
J = {}
for v, c in VAR.items():
    if v in V_: J[v] = [dict(t="s", p=q["p"], s=q["s"], sir=q["sir"]) if q["t"] == "s" else dict(t="r", box=q["box"], kam=[list(k) for k in q["kam"]], san=[list(k) for k in q["san"]]) for q in c["j"]]
nz_ = lambda Zd: {k: dict(n=v[4], S=v[0]) for k, v in Zd.items()}
R = {**{k: v for k, v in R3.items()}, **rb("A"), **rb("B")}
json.dump(dict(T0=T0, dT=DT, Y=Y, sit=M_, mistnosti={k: dict(v, r=[max(R[k], key=lambda q: (q[2] - q[0]) * (q[3] - q[1]))]) for k, v in {**nz_(Z3), **nz_(zb("A")), **nz_(zb("B"))}.items()}, jednotky=J, venkovni=VEN, cisla=C, varianty=V_), open(ven, "w"), ensure_ascii=False, separators=(",", ":")); print(os.path.getsize(ven) // 1024, "kB")
