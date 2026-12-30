# Kamera před domem

Kamera Tapo C530WS má v jednom pevném záběru vidět celý prostor před domem. Stříška nad vchodem trochu stínit může (zadání majitele). Místo počítá `zdroje/scripts/kamera_cely.py` se skutečným záběrem podle výrobce: 88° na šířku a 46° na výšku. Prošlo se 243 míst na fasádě mimo okna a římsy.

## Vybrané místo
- **Kde:** sloupek mezi okny 2. NP, u jejich spodní hrany, 5,7 m nad dlažbou. V ose x modelu 4,80 m, y 6,60 m.
- **Natočení:** skoro kolmo do ulice (6° k vchodu), 67° dolů.
- **Výsledek:** v záběru je celá plocha od domu k chodníku a od zdi ke zdi. Kamera se pro ni nemusí otáčet.

| místo a výška nad dlažbou | v záběru | opravdu vidět | před vchodem | nájezd |
|---|---|---|---|---|
| **sloupek mezi okny 2. NP, 5,7 m** | **100 / 99 %** | **91 / 96 %** | **92 / 88 %** | **96 / 100 %** |
| tentýž sloupek níž, 4,9 m | 97 / 95 % | 90 / 94 % | 92 / 81 % | 96 / 100 % |
| tentýž sloupek níž, 4,6 m | 94 / 89 % | 88 / 88 % | 92 / 62 % | 92 / 96 % |
| roh u garáže, 3,7 m | 86 / 93 % | 78 / 91 % | 92 / 99 % | 66 / 85 % |
| původní místo vedle stříšky, 2,7 m | 68 / 72 % | 64 / 72 % | 0 / 11 % | 94 / 97 % |

Čísla jsou země / hruď a hlava postavy, vždy pro jeden pevný záběr. U každého místa je natočení, které zabere nejvíc plochy. „Opravdu vidět“ odečítá, co zakryje stříška, záhon a hrany domu. Zaparkovaná auta se nepočítají.

## Co je dobré vědět
- Pohled je hodně shora. Kdo kde je a co dělá, je vidět dobře, obličej hůř. U dveří ho líp zachytí videozvonek nebo druhá kamera nízko u vchodu.
- Kamera se dál může otáčet. Uložené polohy Vchod (58° k vchodu, 47° dolů) a Nájezd (35° ke garáži, 60° dolů) dávají tyto části doprostřed obrazu, ale nepřibližují je.
- V záběru je i velká část veřejného chodníku. V nastavení kamery ji zakryj maskou soukromí.
- Kabel nejlíp vést v zateplení. Prostup zdí rovnou za kamerou by vyšel do bytu ve 2. NP, asi 1,1 m nad podlahou. Druhá možnost je vést ho v zateplení dolů k zásuvkám u vchodu, to je asi 5,5 m. Délku kabelu ověř u konkrétního kusu.
- Kamera je kousek od okna, dá se k ní dostat z bytu ve 2. NP.
- Prostup vrtat mírně dolů směrem ven a utěsnit.
- Údaje výrobce se podle země trochu liší: šířka 87° až 88,4°, výška 45,5° až 46°. Na výsledku to změní nejvýš jednotky procent.

V aplikaci je pohled z kamery v nabídce Pohledy → Kamera, otevře se rovnou s celým prostorem. Noční černobílý obraz je jen přibližný.
`zdroje/scripts/kamera.py` počítá, co je z daného místa vidět po otočení kamery, bez ohledu na šířku záběru.
