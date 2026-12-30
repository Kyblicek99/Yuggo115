# Nájezd do garáže

Tvar nájezdu podle hlášení #320 a majitele: rovný sklon s mírným zaoblením nahoře i dole, jak je dnes skutečně postavený. V modelu je od verze 1.0.75, předtím tam byla esovitá křivka se sklonem až 36 %.

![Podélný profil nájezdu](obrazky/najezd.png)

Průjezd počítá `zdroje/scripts/najezd.py`: Superb s rozvorem 2,84 m a spodkem podle modelu auta (15,7 cm nad zemí) projede celým nájezdem popředu i pozadu. Chodník klesá 2 % k silnici. V tabulce je nejmenší mezera mezi prázdným autem a dlažbou, záporné číslo znamená, že auto drhne.

| tvar | největší sklon | přední nárazník | prostředek podvozku | zadní nárazník |
|---|---|---|---|---|
| dřívější model | 36 % | 2,4 cm | −2,1 cm | 6,7 cm |
| **rovina s mírným zaoblením** | **22 %** | **5,8 cm** | **0,7 cm** | **9,9 cm** |
| dlouhý oblouk, stejná délka | 27 % | 2,5 cm | 2,8 cm | 6,9 cm |
| sklon až k vratům | 24 % | 4,5 cm | 4,6 cm | 8,6 cm |

- **Rovina s mírným zaoblením** má nejmenší sklon a nejvíc místa pod oběma nárazníky. Nahoře i dole je oblouk dlouhý asi 0,5 m.
- **Slabé místo** je horní hrana pod prostředkem auta. Naložené auto sedí asi o 4,5 cm níž a v modelu by tam o 3,8 cm drhlo. Majitel nájezd používá bez potíží, skutečná vůle auta je tedy nejspíš větší než odhad z 3D modelu.
- Ostatní dva tvary jsou jen pro srovnání. Dlouhý oblouk majitel odmítl jako moc drastický.

| vzdálenost od hrany chodníku (m) | 0 | 0,5 | 1 | 1,5 | 2 | 2,5 | 3 | 3,5 | 4 | 4,5 |
|---|---|---|---|---|---|---|---|---|---|---|
| rovina s mírným zaoblením, výška nad garáží (cm) | 82 | 77 | 66 | 55 | 44 | 33 | 22 | 11 | 2 | 0 |

Spodek auta je odečtený z 3D modelu, ne z podkladů výrobce, a výšky jsou z modelu domu. Zaoblení je odhad, změřené rozměry skutečného nájezdu zatím nemáme.
