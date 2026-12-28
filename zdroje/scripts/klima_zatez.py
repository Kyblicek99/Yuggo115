"""Tepelná zátěž bytů č. 1, 2 a 3 v létě a teploty místností hodinu po hodině (dva uzly na místnost: vzduch a zdivo, výměna vzduchu dveřmi podle rozdílu teplot).
Opakuje stejný horký den, dokud se neustálí, tedy konec delší vlny veder. Orientační výpočet, ne projekt.
Spuštění ze složky zdroje: python3 scripts/klima_zatez.py"""
import math, numpy as np
LAT = 49.2075; RC = 1200.; HC = 3.5
Y = dict(A=2.42, B=5.48, C=8.98, D=11.84); V = dict(A=2.63, B=2.64, C=2.5, D=2.5)
def venku(h): return 26.5 + 6.5 * math.cos((h - 16) / 24 * 2 * math.pi)                # 20 až 33 °C, nejtepleji v 16 h letního času
def slunce(h, az_f):
    """jasný den 21. července: přímé a rozptýlené záření na svislou stěnu s daným azimutem, W/m2; výška slunce"""
    t = h - 1 - 6 / 60 + (16.618 - 15) / 15 - 1 + 1; de = math.radians(20.5); la = math.radians(LAT); om = math.radians(15 * (t - 12))
    s = math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(om)
    if s <= .02: return 0., 0., 0.
    al = math.asin(s); az = math.atan2(-math.sin(om), math.tan(de) * math.cos(la) - math.sin(la) * math.cos(om)); ib = 1085 * math.exp(-.207 / s)
    c = math.cos(al) * math.cos(az - math.radians(az_f)); return ib * max(0, c), ib * .136 * .5 + .2 * .5 * ib * (s + .136), math.degrees(al)
ULICE, ZAHR = 95., 275.
# místnost: plocha m2, okna do ulice a do zahrady m2, délka venkovní zdi, název
Z3 = dict(C1=(38.2, 5.2, 0, 6.0, "Obývací pokoj s kuchyní"), C2=(13.6, 0, 3.9, 4.3, "Ložnice"), C3=(5.3, 0, 1.3, 1.7, "Šatna"), C4=(7.2, 0, 2.4, 2.0, "Koupelna"), C5=(4.3, 0, 0, 0, "Vstupní hala"),
          D1=(11.3, 5.0, 0, 3.7, "Pracovna"), D2=(18.8, 0, 3.9, 4.0, "Pokoj u schodiště"), D3=(19.6, 0, 3.9, 4.0, "Pokoj na jih"), D4=(4.5, 1.7, 0, 2.1, "Koupelna nahoře"), D5=(7.8, 0, 0, 0, "Chodba"))
def zb(p): return {p + "05": (21.5, 0, 4.0, 4.0, "Obývací pokoj s kuchyní"), p + "04": (14.5, 0, 3.08, 4.05, "Pokoj do zahrady"), p + "06": (9.6, 3.08, 0, 4.0, "Ložnice do ulice"), p + "03": (2.6, 0, 0, 0, "Koupelna"), p + "02": (5.9, .9, 0, .7, "Chodba")}
# průchody: šířka, výška, dveře (d) / otevřený průchod (o) / schodiště (s)
P3 = [("C1", "C5", 1.2, 2.1, "o"), ("C1", "C2", .70, 2.0, "d"), ("C2", "C3", .60, 2.0, "d"), ("C1", "C4", .70, 2.0, "d"), ("C5", "D5", 1.0, 2.0, "s"), ("D5", "D1", .70, 2.0, "d"), ("D5", "D2", .70, 2.0, "d"), ("D5", "D3", .70, 2.0, "d"), ("D5", "D4", .60, 2.0, "d")]
def pb(p): return [(p + "05", p + "02", .75, 2.1, "o"), (p + "04", p + "02", .85, 2.0, "d"), (p + "06", p + "02", .72, 2.0, "d"), (p + "03", p + "02", .60, 2.0, "d")]
S3 = [("C1", "C2", 11), ("C2", "C3", 8), ("C2", "C4", 8), ("D1", "D5", 9), ("D2", "D3", 11), ("D2", "D5", 8), ("D3", "D5", 4), ("D3", "D1", 6), ("C1", "D1", 11), ("C1", "D3", 6), ("C2", "D3", 9), ("C4", "D2", 7)]            # stěny a stropy mezi místnostmi, m2
def sb(p): return [(p + "05", p + "04", 9), (p + "05", p + "06", 10), (p + "04", p + "02", 4), (p + "05", p + "02", 4), (p + "06", p + "02", 4)]
def vnitrni(k, h):
    """vnitřní zisky W: lidé, spotřebiče, vaření"""
    v = 0
    if k in ("C1", "A05", "B05"): v = 100 + (150 if 7 <= h < 17 else 0) + (450 if 17 <= h < 22.5 else 0) + (700 if 18 <= h < 19 else 0)
    elif k == "C2" or k[1:] == "06" or k[1:] == "04": v = 140 if h >= 22.5 or h < 7 else 10
    elif k == "D1": v = 260 if 8 <= h < 17 else 10
    elif k in ("D2", "D3"): v = (75 if h >= 21.5 or h < 7 else 0) + (130 if 15 <= h < 21 else 10)
    return v
def model(ZN, PR, ST, jedn, stineni=.65, dvere=1, vetrani=.5, nove=True, dni=9, dt=60, tset=24., noc=0):
    """jedn: {místnost: max. chladicí výkon W (citelný)}, záporný klíč '*': rozdělení kanálové jednotky {místnost: podíl}; stineni: kolik slunce projde za okno se zataženým stíněním"""
    K = list(ZN); n = len(K); ix = {k: i for i, k in enumerate(K)}; S = np.array([ZN[k][0] for k in K]); Vz = np.array([V[k[0]] for k in K]) * S; Am = np.array([S[i] * 2 + 4 * math.sqrt(S[i]) * V[K[i][0]] for i in range(n)])
    Ca = RC * Vz * 3; Cm = Am * 9e4; Ta = np.full(n, 27.); Tm = np.full(n, 27.); H = int(86400 / dt); out = np.zeros((H, n, 5)); g, u_ok = (.50, .85) if nove else (.55, 1.1)
    Q0 = np.zeros((H, n, 2)); Tv = np.array([venku(i * dt / 3600) for i in range(H)])
    for i in range(H):
        h = i * dt / 3600; e, w = slunce(h, ULICE), slunce(h, ZAHR)
        for j, k in enumerate(K):
            s, ou, oz, l, _ = ZN[k]; hz = {"A": (20, 12), "B": (12, 8)}.get(k[0], (4, 4)); q = 0
            for o, r, z in ((ou, e, hz[0]), (oz, w, hz[1])): q += o * .72 * g * stineni * ((r[0] if r[2] > z else 0) + r[1] * (.8 if k[0] in "AB" else 1))
            i_ = vnitrni(k, h); Q0[i, j] = (.45 * q + .6 * i_, .55 * q + .4 * i_)
    G_ok = np.array([(ZN[k][1] + ZN[k][2]) * u_ok for k in K]); G_v0 = Vz / 3600 * RC
    G_z = np.array([ZN[k][3] * (V[k[0]] + .3) * .2 + (ZN[k][0] * .18 if k[0] == "D" else 0) for k in K]); P = np.zeros(n)
    for d in range(dni):
        for i in range(H):
            hh = i * dt / 3600; G_v = G_v0 * (noc if noc and (hh >= 22 or hh < 7) else vetrani); q = Q0[i, :, 0] + (G_ok + G_v) * (Tv[i] - Ta) + HC * Am * (Tm - Ta); qm = Q0[i, :, 1] + HC * Am * (Ta - Tm) + G_z * (28.5 + (2.5 if True else 0) - Tm)
            for a, b, sir, vys, t in PR:
                a, b = ix[a], ix[b]; r = Ta[b] - Ta[a]
                if t == "s": m = (.055 * math.sqrt(9.81 * max(0, -r) / 300) * 1.9 ** 2.5 * 3600 if r < 0 else 0) + 25                     # b je nahoře: vyměňuje se, jen když je nahoře chladněji
                elif t == "d" and not dvere: m = 12
                else: m = .2 * sir * vys ** 1.5 * math.sqrt(9.81 * abs(r) / 300) * 3600 + 15
                f = m / 3600 * RC * r; f = max(-Ca[a] * abs(r) / dt * .2, min(Ca[a] * abs(r) / dt * .2, f)); q[a] += f; q[b] -= f
            for a, b, s in ST: a, b = ix[a], ix[b]; f = 1.2 * s * (Tm[b] - Tm[a]); qm[a] += f; qm[b] -= f
            P[:] = 0
            for k, c in jedn.items():
                if isinstance(c, dict):                      # kanálová jednotka: nasává z místnosti k, fouká do více místností
                    j = ix[k]; w_ = sum(c["kam"].values()); teplo = sum(p * max(0, Ta[ix[z]] - tset + .4) for z, p in c["kam"].items()) / w_; pw = min(c["W"], c["W"] * teplo / .8); tn = Ta[j] - pw / (c["Q"] / 3600 * RC)
                    for z, p in c["kam"].items(): z = ix[z]; mm = c["Q"] / 3600 * RC * p / w_; f = mm * (Ta[z] - tn); q[z] -= f; P[z] += f; zp = mm * (Ta[z] - Ta[j]); q[j] += zp; P[j] -= zp
                else: j = ix[k]; p = min(c, max(0, c * (Ta[j] - tset + .4) / .8), max(0, Ca[j] * (Ta[j] - tset + .4) / dt * .4 + max(0, q[j]) * .9)); q[j] -= p; P[j] += p
            Ta = Ta + q / Ca * dt; Tm = Tm + qm / Cm * dt
            if d == dni - 1: out[i, :, 0] = Ta; out[i, :, 1] = Tm; out[i, :, 2] = P; out[i, :, 4] = Q0[i, :, 0] + (G_ok + G_v) * (Tv[i] - Ta); out[i, :, 3] = Q0[i].sum(1) + (G_ok + G_v) * (Tv[i] - 24)
    return K, out
def souhrn(K, o, od=0, do=24):
    m = o.shape[0] // 24; r = o[od * m:do * m]; return {k: (round(r[:, j, 0].max(), 1), round(r[:, j, 0].mean(), 1)) for j, k in enumerate(K)}
if __name__ == "__main__":
    for h in (6, 8, 10, 12, 14, 16, 18, 20): print(h, "ulice", [round(x) for x in slunce(h, ULICE)], "zahrada", [round(x) for x in slunce(h, ZAHR)], round(venku(h), 1))
    vse = lambda Z: {k: 9e3 for k in Z}
    for nm, Z, P, S in (("byt 3", Z3, P3, S3), ("byt 2", zb("B"), pb("B"), sb("B")), ("byt 1", zb("A"), pb("A"), sb("A"))):
        for st, t in ((.65, "závěsy"), (.2, "venkovní žaluzie")):
            K, o = model(Z, P, S, vse(Z), stineni=st, dt=60, tset=24); c = o[:, :, 2]; i = c.sum(1).argmax(); print(nm, t, "souběh", round(c.sum(1).max()), "W v", round(i / 60, 1), "h;", {k: (round(c[:, j].max()), round(c[:, j].argmax() / 60)) for j, k in enumerate(K)})
        
        for nn in (0, 3): K, o = model(Z, P, S, {}, stineni=.65, noc=nn); print("  bez chlazení, v noci výměn za h:", nn or .5, {k: float(v[0]) for k, v in souhrn(K, o).items()})
