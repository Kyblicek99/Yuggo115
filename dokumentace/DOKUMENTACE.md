# Dokumentace

Jak prohlížeč ovládat, spustit a nahrát, je v [README](../README.md). Tady je, jak je model postavený a jak ho upravit.
Související: [seznam změn](ZMENY.md) · [preference a rozhodnutí](PREFERENCE.md)

## Souřadnice
- Jednotky jsou metry. **X** = podél ulice k jihu, **Y** = nahoru, **Z** = na západ, od ulice do zahrady.
- Ulice je na záporném Z, zahrada na kladném, končí asi na Z 49,7. Pergola s terasou je asi na Z 41–47.
- ±0,000 domu = 242,00 m n. m. (Bpv).

## Z čeho model vychází
| Část | Zdroj |
|---|---|
| Dům s nástavbou, zahrada | vlastní model ze SolidWorks (STEP) a vizualizace |
| Okolní budovy | 3D model města Brna |
| Terén | digitální model terénu 2019 |
| Střechy a zahrady okolí | ortofoto ČÚZK |
| Stromy | pasport zeleně města Brna, výšky z modelu povrchu ČÚZK, vlastní zadání |
| Přiřazení fasád k adresám | RÚIAN |
| Ulice | dopočtená z ortofota a terénu, upravená podle fotek a hlášení |

Barvy, okna, vstupy a vikýře sousedních domů jsou odhadnuté z fotek, nejsou zaměřené.

## Prohlížeč (`index.html`)
Jeden soubor bez sestavování. Knihovny three.js 0.170 a three-mesh-bvh 0.8.3 se načítají z CDN jsDelivr.

| Co | Kde v kódu |
|---|---|
| načítání dlaždic a textur podle záběru | `LODM`, `lodTick` |
| připravené pohledy | pole `views` (poslední položka `1` = pohled chodce) |
| ikony pohledů chodce | `WKI` |
| chůze, skok, kolize | `walk`, `walkStep`, `wJump` |
| nabídka panáčka | `#wkMenu`, `wkOpen` |
| okno s broučkem a jeho karty | `#bugPanel`, `bugShow`, `bugTab` |
| kreslení, barvy a tloušťky | `rdStart`, `rdPaint`, `PENC`, `PENW` |
| karta rostliny a její úpravy | `plantCard`, `plRender` |
| kamera nesjede pod terén | `camGuard` |

### Co se ukládá v prohlížeči (localStorage)
| Klíč | Obsah |
|---|---|
| `jug115_hlaseni` | hlášení chyb |
| `jug115_rostliny` | úpravy karet rostlin |
| `jug115_chodec` | výška a objektiv chodce |
| `jug115_tuzka` | poslední barva a tloušťka tužky |

Tato data zůstávají jen v daném prohlížeči. Do repozitáře se dostanou až nahráním `hlaseni.json` a `rostliny.json`.

### Slučování hlášení
Při otevření stránky se načte `hlaseni.json`. Neznámá hlášení se přidají, u známých se převezme stav a odpověď ze souboru.
Když stav změníš tlačítkem na kartě Testování, má tvoje změna přednost, dokud soubor neobsahuje novější.

## Úprava modelu
Dlaždice se vyrábějí ze dvou celých modelů (okolí a dům), které v repozitáři nejsou. Postup s Node.js a balíčky
`@gltf-transform/core`, `@gltf-transform/extensions`, `@gltf-transform/functions`, `meshoptimizer`, `sharp`:

    node nastroje/dedup.mjs okoli.glb okoli_ciste.glb        # odstraní zdvojené fasády
    node nastroje/corten.mjs dum.glb dum_corten.glb          # cortenové obrubníky zahrady
    node nastroje/lodbuild.mjs okoli_ciste.glb dum_corten.glb vystup
    node nastroje/compress.mjs vystup/zaklad.glb vystup/dum_detail.glb vystup/dlazdice/*.glb

Obsah složky `vystup` se zkopíruje do `modely/`. Zjednodušená auta vyrábí `carlo.mjs`.

## Známá omezení
- Zkoušeno jen v automatickém prohlížeči bez grafické karty; plynulost na konkrétním počítači a mobilu ověřená není.
- U části stromů je zdrojem jen model povrchu, druh pak není určený. Trvalky v záhonech nemají zadané konkrétní druhy.
