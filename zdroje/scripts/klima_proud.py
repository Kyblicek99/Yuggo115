"""Proudění vzduchu v bytech č. 3 (3. a 4. NP) a č. 2 (stejné jako č. 1) pro různá místa klimatizačních jednotek.
Geometrie: trojúhelníky interiéru (npz s poli T, N z nekomprimovaného modelu), stěny a zisky z klima_zatez.py v 18 h, proudění počítá proudeni.c.
Spuštění ze složky zdroje: python3 scripts/klima_proud.py <složka s v3.npy, v2.npy, proudeni> <varianta> [sekundy]"""
import sys, os, struct, subprocess, json, numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__)); from klima_zatez import *
H = .1; HOD = 18
R3 = dict(C1=[(2.32, -.36, 8.23, 5.99), (2.30, 5.8, 3.35, 6.86)], C2=[(2.32, 6.26, 6.59, 9.44)], C3=[(6.67, 6.26, 8.23, 9.44)], C4=[(.25, 5.8, 2.15, 9.44)], C5=[(.25, 3.05, 2.17, 4.29)],
          D1=[(4.65, .65, 8.23, 2.8), (6.05, 2.8, 8.23, 4.3)], D2=[(.25, 4.75, 4.18, 9.44)], D3=[(4.32, 4.55, 8.23, 9.44)], D4=[(2.42, .65, 4.52, 2.8)], D5=[(.25, 2.94, 2.4, 4.29), (2.4, 2.94, 5.95, 4.29)])
def rb(p): return {p + "05": [(4.33, 2.92, 8.30, 8.30)], p + "04": [(.18, 4.72, 4.2, 8.30)], p + "06": [(4.33, .15, 8.30, 2.66)], p + "03": [(.18, 2.95, 2.17, 4.28)], p + "02": [(2.33, 1.1, 4.23, 4.42), (3.57, 0, 4.2, 1.2)]}
# dveře (průchozí kvádry): místnost, x0, z0, x1, z1
D3 = [("C2", 2.5, 6.7, 3.2, 7.05), ("C3", 6.5, 8.75, 6.72, 9.35), ("C4", 2.05, 5.9, 2.4, 6.6), ("D1", 5.9, 3.27, 6.25, 3.97), ("D2", 2.72, 4.2, 3.42, 4.85), ("D3", 5.07, 4.2, 5.77, 4.85), ("D4", 3.32, 2.7, 3.92, 3.0)]
D2 = [("B04", 2.8, 4.3, 3.7, 4.8), ("B06", 4.1, 1.12, 4.4, 1.84), ("B03", 2.1, 3.06, 2.4, 3.64)]; O2 = [("B02", 4.1, 3.65, 4.4, 4.42)]
def stena(x, y, z, smer, W, Q, sir=.8, fuk=3.2):
    """nástěnná jednotka: střed na stěně (x, z), spodek y; smer: osa a znaménko výfuku"""
    return dict(t="s", p=(x, y, z), s=smer, W=W, Q=Q, sir=sir, v=fuk)
# byt 3: jednotka v obýváku je v modelu nad průchodem do haly
OB = stena(2.32, 11.10, 3.66, (0, 1), 3000, 660)
def kan(k, W, Q, kam): return dict(t="k", sani=k, W=W, Q=Q, kam=kam)
# výústě kanálové jednotky: osa a směr, rovina, střed příčně, šířka, podíl, spodní hrana
KD = [(0, 1, 6.1, 3.62, .6, .34, 14.0), (2, 1, 4.55, 3.07, .6, .33, 14.0), (2, 1, 4.55, 5.42, .6, .33, 14.0)]
# jednotka schovaná nahoře ve skříních mezi pokoji ve 4. NP: výústě a sání v čele skříní na obě strany, větev svisle skříní do ložnice pod nimi
SK = dict(t="r", W=3500, Q=700, box=(4.36, 6.55, 4.86, 7.45, 14.0), kam=[(0, 1, 4.95, 5.6, .8, .33, 14.1), (0, -1, 3.55, 5.6, .8, .33, 14.1), (0, -1, 4.0, 8.85, .8, .34, 11.3)], san=[(0, 1, 4.95, 8.3, .8, .5, 14.1), (0, -1, 3.55, 8.3, .8, .5, 14.1)])
PR = stena(8.23, 14.0, 3.5, (0, -1), 2000, 450); P2 = [stena(4.33, 7.75, 4.03, (0, 1), 2500, 600), stena(.18, 7.75, 6.5, (0, 1), 1500, 400), stena(8.30, 7.75, 1.4, (0, -1), 1500, 400)]
KC = [(o, d, r, m, w, .24, y) for o, d, r, m, w, _, y in KD] + [(2, 1, 6.35, 4.25, .6, .28, 11.2)]            # navíc svislá větev do ložnice ve 3. NP u příčky mezi pokoji
VAR = {"3_skrin": dict(j=[OB, SK, PR], d=1), "3_skrin_z": dict(j=[OB, SK, PR], d=0, mez=1), "2_steny": dict(j=P2, d=1),
       "3_steny": dict(j=[OB, PR, stena(.25, 14.0, 7.3, (0, 1), 1500, 400), stena(8.23, 14.0, 5.6, (0, -1), 1500, 400), stena(2.32, 11.15, 8.3, (0, 1), 1500, 400)], d=1), "3_steny_z": dict(j=[OB, PR, stena(.25, 14.0, 7.3, (0, 1), 1500, 400), stena(8.23, 14.0, 5.6, (0, -1), 1500, 400), stena(2.32, 11.15, 8.3, (0, 1), 1500, 400)], d=0, mez=1), "3_kanal_c2": dict(j=[OB, kan((2.7, 3.15, 3.5, 4.05, 14.05), 3500, 750, KC)], d=1, snizit=(2.45, 2.94, 5.95, 4.29, 14.05)), "3_bez": dict(j=[OB], d=1), "3_chodba": dict(j=[OB, stena(.25, 14.0, 3.62, (0, 1), 2500, 560)], d=1), "3_pracovna": dict(j=[OB, stena(8.23, 14.0, 3.5, (0, -1), 2500, 560)], d=1), "3_pokoj": dict(j=[OB, stena(.25, 14.0, 7.3, (0, 1), 2500, 560)], d=1),
       "3_kanal": dict(j=[OB, kan((2.7, 3.15, 3.5, 4.05, 14.05), 2500, 560, KD)], d=1, snizit=(2.45, 2.94, 5.95, 4.29, 14.05)), "3_kanal_z": dict(j=[OB, kan((2.7, 3.15, 3.5, 4.05, 14.05), 2500, 560, KD)], d=0, snizit=(2.45, 2.94, 5.95, 4.29, 14.05)),
       "2_obyvak": dict(j=[stena(8.30, 7.75, 4.03, (0, -1), 3000, 600)], d=1), "2_nad": dict(j=[stena(4.33, 7.75, 4.03, (0, 1), 3000, 600)], d=1),
       "2_kanal": dict(j=[kan((2.6, 2.6, 3.4, 3.3, 7.83), 3000, 600, [(0, 1, 4.28, 4.0, .6, .5, 7.8), (2, 1, 4.57, 3.25, .6, .25, 7.8), (0, 1, 4.28, 1.5, .6, .25, 7.8)])], d=1, snizit=(2.33, 1.1, 4.23, 4.42, 7.83))}
def priprav(slozka, var):
    c = VAR[var]; b3 = var[0] == "3"; lo = np.array([0, 8.9, -1.2] if b3 else [0, 5.4, -1.0]); M = np.load(f"{slozka}/v{'3' if b3 else '2'}.npy"); fn = np.array(M.shape); RR = R3 if b3 else rb("B"); DV = D3 if b3 else D2
    A = np.zeros(M.shape, bool); ZO = np.full(M.shape, -1, np.int8); K = list(Z3 if b3 else zb("B")); ix = lambda a, b, o: slice(max(0, int(round((a - lo[o]) / .05))), int(round((b - lo[o]) / .05)))
    def kv(x0, y0, z0, x1, y1, z1): return ix(x0, x1, 0), ix(y0, y1, 1), ix(z0, z1, 2)
    if b3: s = kv(.25, 9., -.45, 2.2, 14.34, 3.1); A[s] = True; ZO[s] = K.index("D5")
    for k, r in RR.items():
        y = Y[k[0]]
        for x0, z0, x1, z1 in r: s = kv(x0, y, z0, x1, y + V[k[0]], z1); A[s] = True; ZO[s] = K.index(k)
    A &= ~M; Zav = []
    for x0, z0, x1, z1 in ([(2.05, 3.08, 2.45, 4.27)] if b3 else [q[1:] for q in O2]): y = Y["C" if b3 else "B"]; s = kv(x0, y + .05, z0, x1, y + 2.15, z1); A[s] = True; ZO[s] = np.where(ZO[s] < 0, K.index("C5" if b3 else "B02"), ZO[s])
    for k, x0, z0, x1, z1 in DV:
        y = Y[k[0]]; s = kv(x0, y + .05, z0, x1, y + 2.0, z1); A[s] = True; ZO[s] = np.where(ZO[s] < 0, K.index(k), ZO[s])
        if not c["d"] and k in ("D1", "D2", "D3", "C2", "D4"):              # zavřené křídlo, dole mřížka nebo štěrbina
            w = (x0 + x1) / 2, (z0 + z1) / 2; sx = x1 - x0 < z1 - z0; A[kv(w[0] - .05 if sx else x0 - .1, y + (.2 if k[0] == "D" or c.get("mez") else .0), z0 - .1 if sx else w[1] - .05, w[0] + .05 if sx else x1 + .1, y + 2.1, z1 + .1 if sx else w[1] + .05)] = False
    if "snizit" in c: x0, z0, x1, z1, y = c["snizit"]; A[kv(x0, y, z0, x1, y + 1, z1)] = False
    n2 = fn // 2; A = A[:n2[0] * 2, :n2[1] * 2, :n2[2] * 2]; ZO = ZO[:n2[0] * 2, :n2[1] * 2, :n2[2] * 2]; cs = lambda a, f: f(f(f(a.reshape(n2[0], 2, n2[1], 2, n2[2], 2), 5), 3), 1)
    B = cs(A.astype(int), np.sum) >= 5; Z = cs(ZO, np.max); B[:3] = B[-3:] = B[:, :3 if not b3 else 1] = B[:, -2:] = B[:, :, :3] = B[:, :, -3:] = False
    st = np.array((5.0, 10.6, 2.5) if b3 else (6, 7, 6)); L, _ = ndimage.label(B); B = L == L[tuple(((st - lo) / H).astype(int))]
    # jednotky
    tv, J = [], []; c1 = lambda v, o: int(round((v - lo[o]) / H)); N1 = lambda i, j, k: int(k * n2[0] * n2[1] + j * n2[0] + i)
    for ji, u in enumerate(c["j"]):
        q = u["Q"] / 3600; J.append((q, u["W"], TSET, 0))
        if u["t"] == "s":
            (x, y, z), (o, s) = u["p"], u["s"]; i0 = c1(x, 0); hl = 2; ii = range(i0, i0 + hl) if s > 0 else range(i0 - hl, i0); z0 = c1(z - u["sir"] / 2, 2); nz_ = int(round(u["sir"] / H)); y0 = c1(y, 1)
            for i in [*ii, ii[-1] + 1 if s > 0 else ii[0] - 1]: B[i, y0:y0 + 3, z0:z0 + nz_] = True
            for i in ii: B[i, y0:y0 + 3, z0:z0 + nz_] = False
            f = ii[-1] + 1 if s > 0 else ii[0]; v = q / (nz_ * H * H); B[f if s > 0 else f - 1, y0:y0 + 1, z0:z0 + nz_] = True
            for k in range(z0, z0 + nz_): tv.append((N1(f, y0, k), 0, 0, ji, s * v, q * max(0, u["v"] - v) / nz_ / H ** 3))
            top = y0 + 2; B[ii[0]:ii[-1] + 1, top, z0:z0 + nz_] = True; cel = [(i, k) for i in ii for k in range(z0, z0 + nz_)]
            for i, k in cel: B[i, y0:top, k] = False; tv.append((N1(i, top, k), 1, 1, ji, -q / len(cel) / H / H, 0))
        elif u["t"] == "r":
            for L_, ty in ((u["kam"], 0), (u["san"], 1)):
                for o, s, rov, stred, sir, pod, y in L_:
                    a0 = c1(stred - sir / 2, 2 if o == 0 else 0); na = int(round(sir / H)); jy = c1(y, 1); f = c1(rov, o) - (s < 0); bun = lambda f, a: (f, jy, a) if o == 0 else (a, jy, f)
                    while not all(B[bun(f, a)] for a in range(a0, a0 + na)): f += s
                    print("  výúsť" if not ty else "  sání", o, s, rov, "->", round(lo[o] + (f + (s < 0)) * H, 2)); v = q * pod / (na * H * H)
                    for a in range(a0, a0 + na): B[bun(f - s, a)] = False; tv.append((N1(*bun(f + (s < 0), a)), o, ty, ji, (-s if ty else s) * v, 0 if ty else q * pod * max(0, 2.2 - v) / na / H ** 3))
        else:
            x0, z0, x1, z1, y = u["sani"]; j = c1(y, 1)
            while not B[c1(x0, 0) + 1, j - 1, c1(z0, 2) + 1]: j -= 1
            cel = [(i, k) for i in range(c1(x0, 0), c1(x1, 0)) for k in range(c1(z0, 2), c1(z1, 2)) if B[i, j - 1, k]]
            for i, k in cel: tv.append((N1(i, j, k), 1, 1, ji, q / len(cel) / H / H, 0))
            for o, s, rov, stred, sir, pod, y in u["kam"]:
                a0 = c1(stred - sir / 2, 2 if o == 0 else 0); na = int(round(sir / H)); jy = c1(y, 1); f = c1(rov, o); bun = lambda f, a: (f, jy, a) if o == 0 else (a, jy, f)
                while not all(B[bun(f, a)] for a in range(a0, a0 + na)): f += 1
                v = q * pod / (na * H * H)
                for a in range(a0, a0 + na):
                    B[bun(f - 1, a)] = False; tv.append((N1(*bun(f, a)), o, 0, ji, s * v, q * pod * max(0, 2.2 - v) / na / H ** 3))
    # teploty stěn a zisky v 18 h ze zónového modelu téže varianty
    jd = {"3_bez": {"C1": 3000}, "3_chodba": {"C1": 3000, "D5": 2500}, "3_pracovna": {"C1": 3000, "D1": 2500}, "3_pokoj": {"C1": 3000, "D2": 2500}, "3_kanal": {"C1": 3000, "D5": dict(W=2500, Q=560, kam=dict(D1=.34, D2=.33, D3=.33))}, "2_obyvak": {"B05": 3000}, "2_nad": {"B05": 3000}, "2_kanal": {"B02": dict(W=3000, Q=600, kam=dict(B05=.5, B04=.25, B06=.25))}}
    jd["3_kanal_z"] = jd["3_kanal"]; jd["3_skrin"] = jd["3_skrin_z"] = {"C1": 3000, "D1": 2000, "D3": dict(W=3500, Q=700, kam=dict(D2=.33, D3=.33, C2=.34))}
    jd["3_steny"] = {"C1": 3000, "D1": 2000, "D2": 1500, "D3": 1500, "C2": 1500}; jd["3_steny_z"] = jd["3_steny"]; jd["2_steny"] = {"B05": 2500, "B04": 1500, "B06": 1500}; jd["3_kanal_c2"] = {"C1": 3000, "D5": dict(W=3500, Q=750, kam=dict(D1=.24, D2=.24, D3=.24, C2=.28))}; K_, o = model(Z3 if b3 else zb("B"), P3 if b3 else pb("B"), S3 if b3 else sb("B"), jd[var], dvere=c["d"], tset=TSET); r = o[HOD * 60 - 30:HOD * 60 + 30].mean(0)
    Z = np.where(B, Z, -1); Z = np.where(B & (Z < 0), K.index("D5" if b3 else "B02"), Z); Ta = np.full(B.shape, 25., "f4"); Tw = Ta.copy(); qq = np.zeros(B.shape, "f4")
    for j, k in enumerate(K):
        m = Z == j; Ta[m] = r[j, 0]; Tw[m] = r[j, 1]; y0 = c1(Y[k[0]], 1); d = m.copy(); d[:, y0 + 13:] = False; d[:, :y0] = False; qq[d] = r[j, 4] / max(1, d.sum()) / H ** 3 / 1200
    f = lambda a, t: a.transpose(2, 1, 0).astype(t).tobytes()
    with open(f"{slozka}/{var}.in", "wb") as h: h.write(struct.pack("6if", *map(int, n2), len(tv), len(J), 0, H) + f(~B, "u1") + f(Ta, "f4") + f(Tw, "f4") + f(qq, "f4") + b"".join(struct.pack("4i2f", *t) for t in tv) + b"".join(struct.pack("3fi", *t) for t in J))
    np.savez_compressed(f"{slozka}/{var}_g.npz", B=B, Z=Z, lo=lo, K=K, net=r); return B, Z, K, lo, r
TSET = 24.
def vysledek(slozka, var):
    g = np.load(f"{slozka}/{var}_g.npz"); B, Z, lo, K = g["B"], g["Z"], g["lo"], list(g["K"]); nx, ny, nz = B.shape; b = np.fromfile(f"{slozka}/{var}.out", "f4"); F = b[:4 * B.size].reshape(4, nz, ny, nx).transpose(0, 3, 2, 1); print(var, "výkon W", b[4 * B.size:].round())
    for j, k in enumerate(K):
        y0 = int(round((Y[k[0]] - lo[1]) / H)); s = np.zeros(B.shape, bool); s[:, y0 + 1:y0 + 18] = True; m = (Z == j) & B & s
        if m.any(): t = F[0][m]; w = np.sqrt((F[1:, m] ** 2).sum(0)); print(f"  {k}: teplota {t.mean():.1f} ({np.percentile(t, 5):.1f}–{np.percentile(t, 95):.1f}), zóny {g['net'][j, 0]:.1f}, rychlost {w.mean():.2f} / {np.percentile(w, 98):.2f}, {m.sum() / 1000:.1f} m3")
if __name__ == "__main__":
    sl, var = sys.argv[1:3]; t = float(sys.argv[3]) if len(sys.argv) > 3 else 420
    if t: B, Z, K, lo, r = priprav(sl, var); print("vzduch", round(B.sum() * H ** 3), "m3"); subprocess.run([f"{sl}/proudeni", f"{sl}/{var}.in", f"{sl}/{var}.out", str(t), str(min(120, t / 3))], check=True)
    vysledek(sl, var)
