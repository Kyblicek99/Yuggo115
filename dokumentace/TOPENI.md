# Vytápění celého domu

Předběžný návrh, ne projekt. Počítá ho `zdroje/scripts/topeni.py`, v aplikaci je v nabídce Topení.

## Zadání majitele
- Jedna kotelna ve sklepě, zásobník teplé vody v rohu, kotel na zdi vedle. Kotel ve 2. NP se zruší.
- V 1. a 2. NP zůstanou radiátory, ve 3. a 4. NP bude podlahové topení.

## Řešení
| Část | Návrh |
| --- | --- |
| Kotel | závěsný kondenzační plynový asi 24 kW, vzduch si bere zvenku |
| Teplá voda | zásobník 300 l s cirkulací, výchozí předpoklad 8 lidí |
| Okruh 1 | radiátory sklep a 1. NP |
| Okruh 2 | radiátory 2. NP |
| Okruh 3 | podlahové topení 3. a 4. NP, směšování na 38/31 °C |
| Stoupačky | šachta v rohu u č. 117, dnes do 3. NP, prodloužená do 4. NP, asi 50 × 20 cm: 1. NP, 2. NP, podlahy, teplá voda s cirkulací |
| Odkouření | jeden průduch ve střední zdi, ostatní zůstanou volné |

Šachta stoupaček dnes vede od kotelny až do 3. NP, takže se nemusí bourat opravený strop 2. NP. Pro 4. NP se prodlouží o jedno patro.

## Výkon při −12 °C
| | dnes | po zateplení a nástavbě |
| --- | --- | --- |
| Sklep | 0,5 kW | 0,4 kW |
| 1. NP | 2,9 kW | 1,7 kW |
| 2. NP | 3,9 kW | 1,4 kW |
| 3. a 4. NP | – | 3,3 kW |
| Celkem | 7,4 kW | 6,9 kW |

S nástavbou, ale bez zateplení starých pater vychází 10,7 kW. Velikost kotle určuje ohřev teplé vody.

## Studie: tepelné čerpadlo
V nabídce Topení se dá přepnout zdroj tepla. V datech mají díly jen pro kotel `z:"k"`, jen pro čerpadlo `z:"t"`.

| Část | Návrh |
| --- | --- |
| Venkovní jednotka | vzduch-voda asi 8 kW, 130 × 72 × 43 cm, v kačírku mezi sloupem a zídkou rampy |
| V kotelně | vnitřní jednotka místo kotle, akumulační nádoba 50 l, zásobník 300 l s větším výměníkem |
| Spotřeba za rok | 5900 kWh elektřiny proti 20800 kWh plynu, topný faktor 3,3 (topení 3,6, voda 2,7, předpoklad) |
| Hluk na hranici s č. 113 | jednotka 55 dB(A): 39–42 dB, 50 dB(A): 34–37 dB; hrubý výpočet pro vzdálenost 3,5 m |

- Výkon stačí až po zateplení. Bez něj by chybějící teplo dodávala elektrická patrona.
- Balkon je 88 cm nad kačírkem, vejde se proto jen nízká jednotka a nad ní zbude asi 8 cm. Odstup musí schválit výrobce.
- Jednotka s propanem potřebuje kolem sebe pásmo bez šachet, oken a prohlubní. Blízko je kanalizační šachta a rampa ke garáži.
- Ověřit: hlukový posudek, odtok kondenzátu, jistič, sazbu a dotaci.

## Předpoklady výpočtu
- Prostup tepla W/(m²K): dnešní zeď 1,35, zateplená a nová 0,16, okna 1,3 / 0,9 / 0,8 (dnes / potom / nástavba), střecha 0,14, tepelné mosty +0,05.
- Větrání 0,5 výměny za hodinu. Sousední domy vytápěné. Schodiště 15 °C, garáž 10 °C.
- Radiátory musí stačit dnes při 70/55 °C a po zateplení při 55/45 °C.
- Podlahové smyčky 16 × 2 mm, rozteč 15 cm, v koupelnách 10 cm, nejvýš 90 m i s přívodem.
- Koupelny ve 3. a 4. NP potřebují navíc žebřík na ručníky.

## Co ověřit
Průduch pro odkouření (kominík s kamerou), volné místo v šachtě stoupaček, plynovou přípojku, dnešní radiátory a rozvody, skutečné zdi a okna, odtok kondenzátu, požární utěsnění prostupů. Konečný návrh musí udělat projektant vytápění.
