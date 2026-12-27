# Závlaha: tabulky k plánu

Generuje `zdroje/scripts/zavlaha.py`, ručně neupravovat. Plán na tisk: [zavlaha-plan.pdf](zavlaha-plan.pdf).
Je to návrh. Před nákupem ho nech zkontrolovat a změř tlak při průtoku asi 10 l/min.

Souřadnice jsou v metrech jako v půdorysu: počátek vlevo dole, x doprava k domu, y nahoru k severnímu plotu. Přesnost je asi 0,2 m, záporné x leží za pergolou.

## Okruhy

| Okruh | Co zalévá | Průtok l/min | Tlak na kohoutu | Zbyde na konci, trubka 25 mm | Zbyde, PPR 20 | Potřeba |
|---|---|---|---|---|---|---|
| T1 | trávník 1 | 8,9 | 4,0 bar | 3,6 bar | 3,3 bar | 2,8 bar |
| T2 | trávník 2 | 10,4 | 3,5 bar | 3,1 bar | 2,7 bar | 2,8 bar |
| T3 | trávník 3 | 7,8 | 4,3 bar | 3,8 bar | 3,4 bar | 2,8 bar |
| K1 | hadice 1 a 2 | 8,2 | 4,1 bar | 3,7 bar | 3,6 bar | 1,5 bar |
| K2 | hadice 3 | 5,3 | 4,8 bar | 4,4 bar | 4,3 bar | 1,5 bar |
| K3 | hadice 4 a 5 | 9,7 | 3,7 bar | 3,3 bar | 3,1 bar | 1,5 bar |

## Postřikovače

Tělo Hunter PRS40 (regulace 2,8 bar). Směr je střed výseče: 0° doprava k domu, 90° nahoru.

| Označení | x | y | Tryska | Dostřik m | Výseč | Směr | Průtok l/min |
|---|---|---|---|---|---|---|---|
| A1 | 27,9 | 2,5 | MP1000-90 | 3,5 | 190° | 95° | 1,2 |
| A2 | 27,7 | 6,1 | MP1000-90 | 4,5 | 180° | 230° | 1,9 |
| A3 | 25,2 | 2,3 | MP1000-90 | 4,5 | 170° | 90° | 1,8 |
| A4 | 23,5 | 7,1 | MP1000-90 | 4,5 | 175° | 272° | 1,9 |
| A5 | 21,7 | 3,6 | MP1000-90 | 3,5 | 195° | 62° | 1,3 |
| A6 | 20,7 | 6,4 | MP1000-90 | 3,0 | 185° | 298° | 0,9 |
| B1 | 18,3 | 3,7 | MP1000-90 | 2,5 | 180° | 240° | 0,6 |
| B2 | 16,2 | 0,7 | MP1000-90 | 4,5 | 180° | 105° | 1,9 |
| B3 | 15,6 | 4,9 | MP1000-90 | 4,5 | 185° | 252° | 2,0 |
| B4 | 12,0 | 0,9 | MP1000-90 | 4,5 | 200° | 75° | 2,1 |
| B5 | 11,0 | 5,4 | MP1000-90 | 4,5 | 195° | 278° | 2,1 |
| B6 | 7,7 | 4,0 | MP1000-90 | 4,5 | 165° | 352° | 1,8 |
| C1 | -4,8 | 3,8 | MP1000-90 | 4,5 | 180° | 180° | 1,9 |
| C2 | -4,8 | 5,3 | MP1000-90 | 4,5 | 135° | 202° | 1,4 |
| C3 | -4,9 | 8,3 | MP1000-90 | 4,5 | 90° | 225° | 1,0 |
| C4 | -6,7 | 0,1 | MP1000-90 | 3,0 | 200° | 90° | 0,9 |
| C5 | -7,4 | 8,3 | MP1000-90 | 3,0 | 180° | 270° | 0,8 |
| C6 | -8,2 | 0,1 | MP1000-90 | 4,0 | 130° | 55° | 1,1 |
| C7 | -8,5 | 4,1 | MP1000-90 | 2,5 | 170° | 0° | 0,6 |

## Kapkové hadice

Hadice 16 mm s vyrovnáním tlaku, kapkovač 1,6 l/h po 33 cm, řady po 50 cm, 20 cm od okraje. Za ventil patří filtr a regulátor tlaku, na konec proplachovací zátka.

| Hadice | Okruh | Délka m | Začátek x; y | Konec x; y |
|---|---|---|---|---|
| 1 | K1 | 51 | 30,2; 3,0 | 32,2; 8,2 |
| 2 | K1 | 51 | 18,9; 5,5 | 19,4; 5,9 |
| 3 | K2 | 65 | 16,2; 6,6 | 4,7; 6,4 |
| 4 | K3 | 35 | 19,9; 2,6 | 31,0; 0,2 |
| 5 | K3 | 85 | 19,7; 2,5 | 0,1; 5,1 |

## Materiál

Čisté délky podle plánu, k nim připočti asi 10 %.

- 19 těl PRS40 a trysky 19× MP1000-90
- 287 m kapkové hadice a 5 koncovek
- 160 m trubky 25 mm k okruhům, 39 m hlavního výkopu
- 6 ventilů, z toho 3 s filtrem a regulátorem tlaku
- chránička DN 63 pod chodníkem v místě dřevěného přechodu
- ochrana pitné vody proti zpětnému průtoku, typ určí instalatér nebo vodárna

## Z čeho se počítalo

- Přívod: 5,2 bar bez odběru, asi 0,85 bar při 16,7 l/min (měření majitele). Tlak mezi tím je odhad.
- Trysky při 2,8 bar: MP1000 180° 1,59 l/min, 210° 1,86 l/min, dostřik 4,1 m (tabulky Hunter).
- Úbytek vody k okraji dostřiku, ztráta ventilu 0,3 bar a 15 % na tvarovky jsou předpoklady.
