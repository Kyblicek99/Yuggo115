"""Nádrž na dešťovku pro závlahu: denní bilance střecha – nádrž – zahrada a poloha svodu, nádrže a přepadu. Spouští se ze složky zdroje: python3 scripts/destovka.py -> ../modely/destovka.json
Srážky: roční úhrn Brna 513 mm (1991–2020, kancelář architekta města). Rozdělení do měsíců a dnů je náhodně generované podle obvyklého průběhu, ne měření."""
import json
import numpy as np
R = np.random.default_rng(115); Z = json.load(open("../modely/zavlaha.json"))
MM = np.array([25, 23, 29, 31, 57, 70, 71, 61, 50, 36, 32, 28.]); MM *= 513 / MM.sum(); DNI = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; MOKRE = [.23, .22, .24, .22, .28, .30, .28, .25, .25, .22, .25, .25]
STRECHA = 75.; ODTOK = {"zelena": round((60 * .45 + 15 * .85) / 75, 2), "bezna": .8}; FILTR = .95
POTR = np.array([0, 0, 0, .35, .7, 1, 1, .9, .45, 0, 0, 0])           # podíl letní dávky podle měsíce
TRAVA, ZAHON = sum(t["plocha"] for t in Z["travniky"]), sum(t["plocha"] for t in Z["zahony"]); TYDEN = TRAVA * 20 + ZAHON * 15      # litry za letní týden bez deště
def rok():
    d = []
    for m in range(12):
        w = R.random(DNI[m]) < MOKRE[m]; d.append(w * R.gamma(.75, MM[m] / (DNI[m] * MOKRE[m]) / .75, DNI[m]))
    return np.concatenate(d)
ROKY = [rok() for _ in range(40)]; MES = np.repeat(np.arange(12), DNI)
def bilance(V, odt):
    nap = pot = zach = pre = 0.; S = V / 2
    for D in ROKY:
        zas = 0.                                                       # voda v půdě proti dávce (mm), déšť ji doplní nejvýš na 15 mm
        for i, r in enumerate(D):
            q = max(0, r - .5) * STRECHA * odt * FILTR; S += q; pre += max(0, S - V); S = min(S, V); zach += q
            den = TYDEN / 7 * POTR[MES[i]]; plo = TRAVA + ZAHON; zas = min(15., zas + r * .8) - den / plo
            if zas < 0: n = -zas * plo; pot += n; u = min(S, n); S -= u; nap += u; zas = 0.
    n = len(ROKY); return dict(V=V, potreba=round(pot / n / 1000, 1), z_nadrze=round(nap / n / 1000, 1), ze_strechy=round(zach / n / 1000, 1), prepad=round(pre / n / 1000, 1), kryti=round(100 * nap / pot))
T = {k: [bilance(v * 1000, o) for v in (1, 2, 3, 4, 5, 6, 8, 10)] for k, o in ODTOK.items()}
# velikost určuje střecha: podíl let, kdy je nádrž v polovině dubna (začátek zálivky) plná; 200 náhodných let
R = np.random.default_rng(115); LETA = [rok() for _ in range(200)]
def jaro(V, odt):
    S, ok = V / 2, 0
    for D in LETA:
        zas = 0.
        for i, r in enumerate(D):
            S = min(V, S + max(0, r - .5) * STRECHA * odt * FILTR); ok += i == 104 and S > .98 * V
            den = TYDEN / 7 * POTR[MES[i]]; plo = TRAVA + ZAHON; zas = min(15., zas + r * .8) - den / plo
            if zas < 0: S = max(0., S + zas * plo); zas = 0.
    return round(100 * ok / len(LETA))
JARO = {k: {str(v): jaro(v * 1000, o) for v in (3, 4, 5, 6, 8, 10)} for k, o in ODTOK.items()}
# nádrž v jednom kuse 5 m³, 245 × 210 × 134 cm (rozměry ploché nádrže z e-shopu); aspoň metr od zdi rampy (x 5,97) i kmene habru (1,61; 12,22)
A = dict(x0=2.3, x1=4.745, z0=13.1, z1=15.2, kryti=.7, vyska=1.34); yt = 1.40; hl = yt - A["kryti"]; dno = hl - A["vyska"]; PREP = hl - .13; OBJ = 5.0
# svod z ploché střechy: po omítce převislé části, pod ní před sloup (průměr 35 cm, líc z = 9,75) a do země; potrubí v zemi obejde kmeny habrů aspoň o 1 m
SVOD = [[.18, 14.35, 9.97], [.18, 8.45, 9.97], [.18, 8.1, 9.84], [.18, .8, 9.84], [.3, .74, 10.1], [.5, .735, 10.58], [2.8, .70, 10.9], [2.8, .68, 12.22]]
# filtr a čerpadlo mají vlastní šachty v záhonu 3 mezi habry a trávníkem, v trávníku nic není; šachta čerpadla je s nádrží spojená u dna
FIL, SAC = [2.8, 12.22], [3.58, 11.88]
KAN = [5.60, 10.225]      # kanalizační šachta v mulči u zdi rampy, místo ukázal majitel (#254); hloubka je odhad
_b = next(b for b in json.load(open("../modely/zahony.json"))["zahony"] if b["id"] == 3)["rostliny"]; ZEM = lambda p: round(float(np.mean([r[2] for r in sorted(_b, key=lambda r: (r[1] - p[0]) ** 2 + (r[3] - p[1]) ** 2)[:6]])), 3)
O = dict(svod=SVOD, natok=[[2.8, .68, 12.22], [2.8, .60, 13.2]], filtr=FIL, sloup=[.18, 9.575, .175], nadrz=dict(**A, y0=round(dno, 2), y1=round(hl, 2), objem=OBJ), sachta=SAC, spoj=[[3.58, round(dno + .12, 2), 11.88], [3.58, round(dno + .12, 2), 13.2]],
         poklopy=[dict(d="filtr", x=FIL[0], y=ZEM(FIL), z=FIL[1]), dict(d="sachta", x=SAC[0], y=ZEM(SAC), z=SAC[1]), dict(d="kanal", x=KAN[0], y=1.31, z=KAN[1])],
         prepad=[[4.45, round(PREP, 2), 13.2], [4.45, .565, 12.75], [5.60, .55, 12.1], [5.60, .52, 10.225]], kanal=KAN, cerp=[[3.58, .1, 11.88], [3.65, .80, 11.75], [4.15, .82, 10.5], [4.95, .85, 10.30]], tabulka=T,
         cisla=dict(strecha=STRECHA, srazky=513, tyden=round(TYDEN / 1000, 1), trava=round(TRAVA), zahon=round(ZAHON), jaro=JARO, vybrano={k: bilance(OBJ * 1000, o) for k, o in ODTOK.items()}))
json.dump(O, open("../modely/destovka.json", "w"), ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    for k, L in T.items():
        print(k); [print(r) for r in L]
    print(O["nadrz"], O["cisla"], "dní zásoby v létě", round(OBJ / (TYDEN / 7000), 1))
