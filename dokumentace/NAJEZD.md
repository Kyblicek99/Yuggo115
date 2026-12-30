# Nájezd do garáže

Tvar nájezdu podle hlášení #320, #342, #355 a majitele: rovný sklon s mírným zaoblením nahoře i dole. Sklon začíná přímo u hrany chodníku. Do verze 1.0.78 začínal až 26 cm za ní, na vodorovném kousku dlažby, a byl proto prudší. Hrana chodníku i předprostoru zůstala na místě, 4,5 m od žlábku před vraty.

## Spárořez
- Nájezd má 11 stejných řad přes celou šířku, každá je hluboká 41,6 cm. Dlaždice jsou 60 cm dlouhé a sousední řady jsou posunuté o půl dlaždice.
- **Každá řada je rovná, sklon se mění jen ve spárách.** Žádná dlaždice není zlomená. U chodníku ani u žlábku není uříznutá řada.
- Sklon řad od chodníku: 7 %, 14 %, osmkrát 20 % a poslední u žlábku 15 %.
- Chodník má u hrany příčný spád necelé 4 cm. Vyrovnává se plynule po celé délce nájezdu, ve skutečnosti to pojme lože pod dlažbou.

![Podélný profil nájezdu](obrazky/najezd.png)

Průjezd počítá `zdroje/scripts/najezd.py`: Superb s rozvorem 2,84 m a spodkem podle modelu auta (15,7 cm nad zemí) projede celým nájezdem popředu i pozadu. Chodník klesá 2 % k silnici. V tabulce je nejmenší mezera mezi prázdným autem a dlažbou, záporné číslo znamená, že auto drhne.

| tvar | největší sklon | přední nárazník | prostředek podvozku | zadní nárazník |
|---|---|---|---|---|
| před verzí 1.0.75, esovitá křivka | 36 % | 2,4 cm | −2,1 cm | 6,7 cm |
| verze 1.0.76, nahoře oblouk 1 m | 23 % | 4,7 cm | 1,5 cm | 8,8 cm |
| verze 1.0.79, od hrany chodníku | 20 % | 6,4 cm | 2,2 cm | 10,4 cm |
| **v modelu, rovné řady dlažby** | **20 %** | **6,6 cm** | **3,4 cm** | **10,6 cm** |
| dlouhý oblouk, stejná délka | 26 % | 3,7 cm | 3,9 cm | 8,0 cm |
| sklon až k vratům | 23 % | 5,3 cm | 5,6 cm | 9,4 cm |

- **Tvar v modelu** má nejmenší sklon a proti verzi 1.0.76 víc místa pod celým autem. Zaoblení nahoře tvoří první dvě řady dlažby, dole poslední řada.
- **Mírněji to na této délce skoro nejde.** Převýšení 82 cm na 4,5 m je 18 % i úplně bez zaoblení a pod prostředkem auta by pak bylo místa míň.
- **Slabé místo** je horní hrana pod prostředkem auta. Naložené auto sedí asi o 4,5 cm níž a v modelu by tam o 1,1 cm drhlo. Majitel nájezd používá bez potíží, skutečná vůle auta je tedy nejspíš větší než odhad z 3D modelu.
- Ostatní dva tvary jsou jen pro srovnání. Dlouhý oblouk majitel odmítl jako moc drastický.

| vzdálenost od hrany chodníku (m) | 0 | 0,5 | 1 | 1,5 | 2 | 2,5 | 3 | 3,5 | 4 | 4,5 |
|---|---|---|---|---|---|---|---|---|---|---|
| výška nad garáží (cm) | 82 | 78 | 70 | 59 | 49 | 39 | 29 | 19 | 9 | 1 |

Spodek auta je odečtený z 3D modelu, ne z podkladů výrobce, a výšky jsou z modelu domu. Zaoblení je odhad, změřené rozměry skutečného nájezdu zatím nemáme.
