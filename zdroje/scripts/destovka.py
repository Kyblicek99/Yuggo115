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
# nádrž: boxy 1,2 × 0,6 × 0,42 m ve dvou vrstvách, projdou sklepem; 95 % objemu je voda, plní se jen po spodní hranu přepadu
A = dict(x0=2.5, x1=4.9, z0=13.9, z1=17.5, kryti=.7, vyska=.84); yt = 1.40; hl = yt - A["kryti"]; dno = hl - A["vyska"]; PREP = hl - .08
PUD = (A["x1"] - A["x0"]) * (A["z1"] - A["z0"]); BOXU = round(PUD / (1.2 * .6)) * 2; OBJ = round(PUD * (PREP - .055 - dno) * .95, 1)
# svod z ploché střechy: po omítce převislé části, pod ní před sloup (průměr 35 cm, líc z = 9,75) a do země; potrubí v zemi obejde kmeny habrů aspoň o 1 m
SVOD = [[.18, 14.35, 9.97], [.18, 8.45, 9.97], [.18, 8.1, 9.84], [.18, .8, 9.84], [.3, .74, 10.1], [.5, .735, 10.75], [2.75, .70, 11.0], [2.95, .67, 13.5]]
O = dict(svod=SVOD, natok=[[2.95, .67, 13.5], [2.95, .66, 13.95]], filtr=[2.95, 13.4], sloup=[.18, 9.575, .175], nadrz=dict(**A, y0=round(dno, 2), y1=round(hl, 2), boxu=BOXU, objem=OBJ), sachta=[4.6, 14.2],
         prepad=[[4.6, round(PREP, 2), 13.95], [4.6, .61, 13.6], [5.42, .58, 12.6], [5.42, .50, 9.45]], kanal=[5.6, 9.25], cerp=[[4.6, .1, 14.2], [4.75, .75, 13.8], [5.35, .8, 10.6], [5.45, .85, 10.35]], tabulka=T,
         cisla=dict(strecha=STRECHA, srazky=513, tyden=round(TYDEN / 1000, 1), trava=round(TRAVA), zahon=round(ZAHON), vybrano={k: bilance(OBJ * 1000, o) for k, o in ODTOK.items()}))
json.dump(O, open("../modely/destovka.json", "w"), ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    for k, L in T.items():
        print(k); [print(r) for r in L]
    print(O["nadrz"], O["cisla"], "dní zásoby v létě", round(OBJ / (TYDEN / 7000), 1))
