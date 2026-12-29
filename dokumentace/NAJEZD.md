# Nájezd do garáže

Posouzení tvaru nájezdu podle hlášení #320. Počítá ho `zdroje/scripts/najezd.py`: Superb s rozvorem 2,84 m a spodkem podle modelu auta (15,7 cm nad zemí) projede celým nájezdem popředu i pozadu. Chodník klesá 2 % k silnici.

![Podélný profil nájezdu](obrazky/najezd.png)

Nejmenší mezera mezi autem a dlažbou. Záporné číslo znamená, že auto drhne.

| tvar | největší sklon | přední nárazník | prostředek podvozku | zadní nárazník |
|---|---|---|---|---|
| dnešní | 36 % | 2,4 cm | **−2,1 cm** | 6,7 cm |
| lepší křivka, stejná délka | 27 % | 2,5 cm | 2,8 cm | 6,9 cm |
| sklon až k vratům | 24 % | 4,5 cm | 4,6 cm | 8,6 cm |

- **Dnešní tvar není nejlepší.** Nahoře se láme moc brzy a prudce, prostředek auta by drhnul o hranu. Dole je naopak zbytečně dlouhá rovina.
- **Lepší křivka:** nahoře oblouk dlouhý 1,9 m, pak rovný sklon, dole oblouk 0,6 m. Chodník, žlábek i vrata zůstanou na svém místě.
- **Sklon až k vratům** přidá další 2 cm, žlábek by se ale musel přesunout těsně k vratům.
- Naložené auto sedí asi o 4,5 cm níž. Lepší křivka by pak nestačila (−2,0 cm), sklon až k vratům vychází na hraně (0 cm).

| vzdálenost od hrany chodníku (m) | 0 | 0,5 | 1 | 1,5 | 2 | 2,5 | 3 | 3,5 | 4 | 4,5 |
|---|---|---|---|---|---|---|---|---|---|---|
| dnešní, výška nad garáží (cm) | 82 | 80 | 71 | 58 | 40 | 24 | 12 | 4 | 1 | 0 |
| lepší křivka (cm) | 82 | 80 | 75 | 66 | 53 | 40 | 26 | 13 | 2 | 0 |
| sklon až k vratům (cm) | 82 | 81 | 76 | 69 | 59 | 46 | 34 | 22 | 10 | 1 |

Spodek auta je odečtený z 3D modelu, ne z podkladů výrobce, a výšky jsou z modelu domu. Před stavbou je potřeba obojí přeměřit.
