# Kamera před domem

Kamera Tapo C530WS má v jednom pevném záběru vidět celý prostor před domem. Kabel musí vyjít k zásuvkám na společném schodišti u vchodu a do bytu ve 2. NP se nezasahuje. Stříška nad vchodem trochu stínit může (zadání majitele, #326 a #354). Pokrytí počítá `zdroje/scripts/kamera_cely.py` se skutečným záběrem podle výrobce: 88° na šířku a 46° na výšku.

## Vybrané místo
- **Venku:** cihlový pruh mezi oknem schodiště a sousedem, na čáře majitele, 4,3 m nad dlažbou, aby se tam dalo dostat ze žebříku. V modelu x 0,28 m, y 5,17 m.
- **Výška jde měnit:** v pohledu z kamery je posuvník od 3,1 do 5,2 m. Posune i kameru na fasádě, sám ji natočí a ukáže, kolik je vidět. Nastavení si pamatuje prohlížeč.
- **Uvnitř:** prostup vyjde do rohu společného schodiště, asi 10 cm od boční stěny a 1,4 m nad schodem.
- **Natočení:** 36° ke garáži, 46° dolů.

| výška na čáře nad dlažbou | opravdu vidět | před vchodem | nájezd |
|---|---|---|---|
| 3,1 m | 40 / 67 % | 0 / 36 % | 41 / 65 % |
| 3,7 m | 60 / 86 % | 16 / 52 % | 66 / 98 % |
| **4,3 m** | **66 / 81 %** | **28 / 59 %** | **73 / 84 %** |
| 4,9 m | 74 / 87 % | 37 / 60 % | 88 / 96 % |
| 5,2 m | 75 / 89 % | 41 / 62 % | 88 / 97 % |

Čísla jsou země / hruď a hlava postavy, vždy pro jeden pevný záběr. „Opravdu vidět“ odečítá, co zakryje stříška, truhlík s květinami, záhon a hrany domu. Zaparkovaná auta se nepočítají. Čím níž, tím víc zakrývá stříška a květiny v truhlíku pod oknem schodiště.

## Kabel
- Trasa uvnitř: z prostupu rohem dolů a po stěně pod oknem k zásuvkám. I se zdí je to asi 4 m.
- Kabel zdroje má podle výrobce 3 m, k zásuvkám sám nedosáhne. Nejlepší je přivést k rohu schodiště 230 V (lišta a zásuvka od elektrikáře) a nechat původní kabel. Prodloužení slaboproudého kabelu výrobce nezaručuje.
- Zeď má i se zateplením 48 cm. Vrtat mírně dolů směrem ven a prostup utěsnit.

## Co je dobré vědět
- Zem hned za dveřmi zakrývá stříška. Kdo přijde, projde záběrem ještě před ní.
- Uložené polohy Vchod (22°, 66° dolů) a Nájezd (50°, 36° dolů) dávají tyto části doprostřed obrazu.
- V záběru je i část veřejného chodníku a předzahrádky souseda. V nastavení kamery je zakryj maskou soukromí.
- Údaje výrobce se podle země trochu liší: šířka 87° až 88,4°, výška 45,5° až 46°.

## Zamítnuté místo
Omítka mezi okny 2. NP vidí nejvíc (91 / 96 %), ale prostup by vyšel do bytu, kde zásuvka není.

V aplikaci je pohled z kamery v nabídce Pohledy → Kamera, otevře se rovnou s celým prostorem. Noční černobílý obraz je jen přibližný.
`zdroje/scripts/kamera.py` počítá, co je z daného místa vidět po otočení kamery, bez ohledu na šířku záběru.
