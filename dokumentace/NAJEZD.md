# Nájezd do garáže

Tvar nájezdu podle hlášení #320 a majitele: rovný sklon s mírným zaoblením nahoře i dole, jak je dnes skutečně postavený. Od verze 1.0.76 je horní hrana u chodníku zaoblená na délce 1 m místo 0,5 m (#342). Před verzí 1.0.75 byla v modelu esovitá křivka se sklonem až 36 %.

![Podélný profil nájezdu](obrazky/najezd.png)

Průjezd počítá `zdroje/scripts/najezd.py`: Superb s rozvorem 2,84 m a spodkem podle modelu auta (15,7 cm nad zemí) projede celým nájezdem popředu i pozadu. Chodník klesá 2 % k silnici. V tabulce je nejmenší mezera mezi prázdným autem a dlažbou, záporné číslo znamená, že auto drhne.

| tvar | největší sklon | přední nárazník | prostředek podvozku | zadní nárazník |
|---|---|---|---|---|
| dřívější model | 36 % | 2,4 cm | −2,1 cm | 6,7 cm |
| verze 1.0.75, nahoře oblouk 0,5 m | 22 % | 5,8 cm | 0,7 cm | 9,9 cm |
| **v modelu, nahoře oblouk 1 m** | **23 %** | **4,7 cm** | **1,5 cm** | **8,8 cm** |
| dlouhý oblouk, stejná délka | 27 % | 2,5 cm | 2,8 cm | 6,9 cm |
| sklon až k vratům | 24 % | 4,5 cm | 4,6 cm | 8,6 cm |

- **Tvar v modelu** má pořád skoro nejmenší sklon. Delší oblouk nahoře zdvojnásobil místo pod prostředkem auta, pod nárazníky ubyl asi centimetr. Dole je oblouk dlouhý 0,5 m.
- **Slabé místo** je horní hrana pod prostředkem auta. Naložené auto sedí asi o 4,5 cm níž a v modelu by tam o 3,1 cm drhlo. Majitel nájezd používá bez potíží, skutečná vůle auta je tedy nejspíš větší než odhad z 3D modelu.
- Ostatní dva tvary jsou jen pro srovnání. Dlouhý oblouk majitel odmítl jako moc drastický.

| vzdálenost od hrany chodníku (m) | 0 | 0,5 | 1 | 1,5 | 2 | 2,5 | 3 | 3,5 | 4 | 4,5 |
|---|---|---|---|---|---|---|---|---|---|---|
| výška nad garáží (cm) | 82 | 79 | 70 | 59 | 47 | 35 | 24 | 12 | 2 | 0 |

Spodek auta je odečtený z 3D modelu, ne z podkladů výrobce, a výšky jsou z modelu domu. Zaoblení je odhad, změřené rozměry skutečného nájezdu zatím nemáme.
