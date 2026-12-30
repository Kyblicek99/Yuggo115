# Nájezd do garáže

Tvar nájezdu podle hlášení #320, #342, #355 a majitele: rovný sklon s mírným zaoblením nahoře i dole. Sklon začíná přímo u hrany chodníku. Do verze 1.0.78 začínal až 26 cm za ní, na vodorovném kousku dlažby, a byl proto prudší. Hrana chodníku i předprostoru zůstala na místě, 4,5 m od žlábku před vraty.

![Podélný profil nájezdu](obrazky/najezd.png)

Průjezd počítá `zdroje/scripts/najezd.py`: Superb s rozvorem 2,84 m a spodkem podle modelu auta (15,7 cm nad zemí) projede celým nájezdem popředu i pozadu. Chodník klesá 2 % k silnici. V tabulce je nejmenší mezera mezi prázdným autem a dlažbou, záporné číslo znamená, že auto drhne.

| tvar | největší sklon | přední nárazník | prostředek podvozku | zadní nárazník |
|---|---|---|---|---|
| před verzí 1.0.75, esovitá křivka | 36 % | 2,4 cm | −2,1 cm | 6,7 cm |
| verze 1.0.76, nahoře oblouk 1 m | 23 % | 4,7 cm | 1,5 cm | 8,8 cm |
| **v modelu, od hrany chodníku** | **20 %** | **6,4 cm** | **2,2 cm** | **10,4 cm** |
| dlouhý oblouk, stejná délka | 26 % | 3,7 cm | 3,9 cm | 8,0 cm |
| sklon až k vratům | 23 % | 5,3 cm | 5,6 cm | 9,4 cm |

- **Tvar v modelu** má nejmenší sklon a proti verzi 1.0.76 víc místa pod celým autem. Nahoře je oblouk dlouhý 0,7 m, dole 0,3 m.
- **Mírněji to na této délce skoro nejde.** Převýšení 82 cm na 4,5 m je 18 % i úplně bez zaoblení a pod prostředkem auta by pak bylo místa míň.
- **Slabé místo** je horní hrana pod prostředkem auta. Naložené auto sedí asi o 4,5 cm níž a v modelu by tam o 2,3 cm drhlo. Majitel nájezd používá bez potíží, skutečná vůle auta je tedy nejspíš větší než odhad z 3D modelu.
- Ostatní dva tvary jsou jen pro srovnání. Dlouhý oblouk majitel odmítl jako moc drastický.

| vzdálenost od hrany chodníku (m) | 0 | 0,5 | 1 | 1,5 | 2 | 2,5 | 3 | 3,5 | 4 | 4,5 |
|---|---|---|---|---|---|---|---|---|---|---|
| výška nad garáží (cm) | 82 | 78 | 69 | 59 | 48 | 38 | 28 | 18 | 8 | 0 |

Spodek auta je odečtený z 3D modelu, ne z podkladů výrobce, a výšky jsou z modelu domu. Zaoblení je odhad, změřené rozměry skutečného nájezdu zatím nemáme.
