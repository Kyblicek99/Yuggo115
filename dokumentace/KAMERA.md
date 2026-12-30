# Kamera před domem

Návrh místa pro otočnou kameru Tapo podle hlášení #326. Počítá ho `zdroje/scripts/kamera.py`: z každého bodu fasády zjistí, jakou část předprostoru nezakrývá stříška, truhlík ani zábradlí.

| místo | před vchodem: zem / postava | zbytek předprostoru | nájezd | chodník |
|---|---|---|---|---|
| **vpravo od stříšky, u zásuvek** | **93 / 100 %** | 89 / 100 % | 90 / 98 % | 67 / 100 % |
| modrá čára nahoře, vedle truhlíku | 34 / 64 % | 62 / 84 % | 67 / 93 % | 91 / 100 % |
| modrá čára uprostřed | 0 / 45 % | 52 / 74 % | 49 / 72 % | 88 / 100 % |
| modrá čára dole | 0 / 27 % | 38 / 70 % | 36 / 59 % | 88 / 100 % |

Tabulka platí pro kameru, která se otáčí. Sleduje jen překážky, ne šířku záběru.

## Co vidí Tapo C530WS bez otáčení
Záběr je podle výrobce 88° na šířku a 46° na výšku. Počítá ho `zdroje/scripts/kamera_zaber.py`. Sloupce jsou zem / postava.

| natočení (0° = kolmo do ulice, kladně ke garáži, sklon dolů) | před vchodem | zbytek předprostoru | nájezd |
|---|---|---|---|
| jedna pevná poloha na vchod (−30°, 55°) | 81 / 90 % | 64 / 32 % | 0 / 0 % |
| jedna pevná poloha na předprostor (5°, 40°) | 17 / 44 % | 58 / 73 % | 33 / 14 % |
| jedna pevná poloha na nájezd (40° až 45°, 30° až 35°) | 0 / 4 % | 33 / 48 % | 92 / 98 % |
| dvě uložené polohy: vchod a nájezd | 81 / 90 % | 75 / 72 % | 92 / 97 % |
| tři uložené polohy: navíc −50°, 25° | 81 / 96 % | 75 / 97 % | 92 / 97 % |

- Jeden pevný záběr vchod i nájezd nepokryje, kamera se musí otáčet. Naráz ale vidí vždy jen jednu polohu.
- Klidovou polohu dát na vchod, druhou na nájezd. Když má být pořád vidět obojí, chce to druhou pevnou kameru.
- Údaje výrobce se podle země trochu liší: ohnisko 4,0 nebo 3,2 mm, úhlopříčka 102° až 106°, šířka 87° až 88,4°, výška 45,5° až 46°. Na výsledku to změní nejvýš jednotky procent.
- V aplikaci je pohled z kamery v nabídce Pohledy → Kamera. Obraz má skutečný záběr, zakřivení širokého objektivu a datum s časem podle času ve scéně. Noční černobílý obraz je jen přibližný.

## Doporučené místo
- **Venku:** pilíř mezi vchodem a garáží, 15 cm od jeho hrany ke garáži, 2,7 m nad dlažbou, hned vedle stříšky. V modelu je tam bílá kamera.
- **Uvnitř:** prostup hned nad zásuvkami, asi 12 cm od pravé stěny. Vyjde těsně nad stříškou a kabel vede venku pod obkladem, nejlíp v zateplení, asi 40 cm doprava.
- Zeď má i se zateplením 48 cm. Vrtat mírně dolů směrem ven, ať do domu neteče voda, a prostup utěsnit.

## Když musí být u modré čáry
Co nejvýš, asi 20 cm nad spodní hranou okna a 24 cm vlevo od něj. Stříška tam ale zakryje většinu místa přímo před dveřmi. Držák vyložený 25 cm od omítky zlepší pohled na zem před vchodem z 34 na 51 %.

## Na co myslet
- Venku patří model s krytím IP66, Tapo C530WS ho má. Délku kabelu ke zdroji je potřeba ověřit u konkrétního kusu.
- Kamera vidí i veřejný chodník. Část obrazu s chodníkem je dobré v nastavení zakrýt, aby se nenahrávala.
- Před vrtáním ověřit, kudy ve zdi vede kabel k zásuvkám.
