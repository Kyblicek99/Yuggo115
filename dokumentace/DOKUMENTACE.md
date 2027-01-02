# Dokumentace

Jak prohlížeč ovládat, spustit a nahrát, je v [README](../README.md). Tady je, jak je model postavený a jak ho upravit.
Související: [seznam změn](ZMENY.md) · [preference a rozhodnutí](PREFERENCE.md) · [plán dalších funkcí](ROADMAPA.md)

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
| Povrchy okolí | hranice: katastr ČÚZK, chodníky a pasport zeleně Brna; druh povrchu uvnitř zahrad a dvorů je odhad z barvy ortofota a výšek. Snímek se v modelu nepoužívá |
| Keře, kůlny, auta v okolí, stromy nad 150 m | rozdíl výškových modelů (DMP 2025 − DMT 2019), tvary jsou obecné |
| Lavičky, koše, kontejnery, hřiště, koleje | otevřená data Brna, tvary jsou obecné |
| Stromy | pasport zeleně města Brna, výšky z modelu povrchu ČÚZK, vlastní zadání |
| Přiřazení fasád k adresám | RÚIAN |
| Barvy střech a fasád, okna okolních domů, střešní okna, předměty na dvorech, listnatý/jehličnatý strom | odhad ze 3D záznamu okolí od majitele (`zdroje/geodata/odhad_okoli.json`); záznam sám v repozitáři není. Ruční údaje ulice Jugoslávská mají přednost |
| Komíny, vikýře a požární zídky dál od domu | výškový model DMP 2025 nad střechami LOD2 |
| Ulice Jugoslávská | dopočtená z terénu, upravená podle fotek a hlášení |

Barvy, okna, vstupy a vikýře sousedních domů jsou odhadnuté z fotek, nejsou zaměřené. Uliční průčelí č. 111, 113 a 117 (`zdroje/scripts/sousede.py`) jsou z pohledů z ulice odměřená s přesností asi 10 cm, strany do zahrad a výšky dvorků jsou odhad.

- Uliční průčelí č. 103 až 109a a naproti 132 až 148 (`zdroje/scripts/rada.py`) jsou odměřená ze stejných pohledů z ulice a srovnaná na hranice domů z LOD2. Přesnost oken a dveří je asi 10 až 25 cm, u č. 103, 105, 132 a 148 horší. Hloubka arkýřů, předzahrádky za ploty a části zakryté stromy a auty jsou odhad. Snímky jsou z let 2019 a 2020.
- Detaily těchto domů jdou do `DET_PRIMO`, protože stěny budov se neposouvají se srovnáním ulice (`_wd`), kdežto ploty a dvory ano. Stěny č. 109a jsou odsunuté pod přesah střechy (`uprav_109a`), LOD2 je má na hraně okapu.

## Prohlížeč (`index.html`)
Jeden soubor bez sestavování. Knihovny three.js 0.170 a three-mesh-bvh 0.8.3 se načítají z CDN jsDelivr.

| Co | Kde v kódu |
|---|---|
| načítání dlaždic a textur podle záběru | `LODM`, `lodTick` |
| kreslení v dávkách, stíny, rozlišení | `BT` a `bt*`, `shadowTick`, `aoTick`, `QL` a `ql*` |
| úvodní načítání | blok `// ---- start ----`; `LODM.start` = běží úvodní obrazovka, `LODM.wait` = kolik detailů zbývá |
| hlavní nabídka, podmenu a okna | `menu.js` (`vytvorMenu`, ikony `IK`), v `index.html` obsah podmenu `SUB`, `#cards`; skupiny dělá `sk(nadpis, položky)`, popis polí položky je v `menu.js` nad `vytvorMenu`; tečky u zapnutých studií řídí `AKT`; samotné přepínače jsou ve skrytém `#ovl` a ikony je jen ovládají |
| stránky místo posouvání | `strankuj` v `menu.js`, prvky s třídou `pg` |
| bubliny s vysvětlením barev | `#legB` |
| připravené pohledy | pole `views` (poslední položka `1` = pohled chodce) |
| nabídky chůze Exteriér a Interiér | `SUB.venku`, `SUB.uvnitr`; směr pohledu v `views` je bod, nebo `[otočení, sklon]` jako v hlášení |
| chůze, skok, kolize | `walk`, `walkStep`, `wJump` |
| přelet kamery mezi pohledem a chůzí | `fly`, `flyStep`, `walkTo`, `viewTo` |
| volné místo na zemi pod kamerou | `walkDown`, `groundUnder`, `freeGround` |
| volba dole: Z výšky, nebo Chůze | `#rezim`, `#phBtn`, `#svBtn`; pořadí řídí třída `walking` na `body`, výměnu místa animuje `prohodit()`, přepíná `rezimNastav()` hned na začátku přeletu |
| zvuky okolí | `#zvuBtn`, `zvuUI` |
| kam člověk míří | `mir()`: střed obrazu, s volnou myší kurzor (`KUR`) |
| nabídka chůze | `#wkMenu`, `wkOpen(zap, mod)`, najetí myší u `svBtn`, místnosti `#wkIn` (podmenu `SUB.uvnitr`) |
| ikonky myši a výšky | `#wkGrp` je společná bublina s `#wkIk` (`#wkGear`, `#walkLock`) a `#svBtn`, vysouvá je třída `wkon` na `body` |
| bublinky nad volbou dole | `#wkMenu` s `data-mod`: `vysky` ukáže `.pv` (`#phPo` = `SUB.pohled`, `#phRe` = `SUB.rez`), `chuze` ukáže `.pc` (`#wkEx`, `#wkIn`); `vytvorMenu` je dostane v poli `dole` a podmenu k nim staví vlevo (`usad()`) |
| skupiny v podmenu | jedna bublina `.bub`, skupiny `.sk` s podnadpisem `b` |
| konfigurátor | `SUB.konfig` v `index.html`, karty `fasC`, `scC`, `obC`, `kuC`; volitelné věci patří jen sem, ne do nabídky chůze; výchozí výběr drží `vychozi.js`: moduly zapisují stav přes `VYCH.pis(klíč, hodnota)`, do localStorage ho uloží až `VYCH.uloz()`, návrat řeší `konfVrat()` |
| herní myš | `zamkni()` se volá přímo z kliknutí, prohlížeč to jinak nedovolí |
| pravítko | `#merBtn` |
| Vrstvy ve skupinách | `sk(název, položky)` v `SUB.vrstvy`, vzhled `#sub.skup` |
| opar v dálce | `vytvorMlhu` v `efekty.js`, počítá se z hloubky při skládání obrazu; dosah určují `60.` (odkud začíná) a `175.,285.` (kde mizí mapa) |
| okno s broučkem a jeho karty | `#bugPanel`, `bugShow`, `bugTab` |
| kreslení, barvy a tloušťky | `rdStart`, `rdPaint`, `PENC`, `PENW` |
| karta rostliny | `plantCard`, `plRender` |
| doplnění rostliny jako hlášení | `plSave`, `plReport`, `plUndo`, `plSync` |
| kamera nesjede pod terén | `camGuard` |

### Co se ukládá v prohlížeči (localStorage)
| Klíč | Obsah |
|---|---|
| `jug115_hlaseni` | hlášení chyb |
| `jug115_klic` | klíč pro odesílání hlášení na GitHub |
| `jug115_rostliny` | doplnění rostlin, která čekají na zapracování |
| `jug115_posuny` | přesuny květin, stromů a předmětů, které čekají na zapracování |
| `jug115_chodec` | výška chodce, objektiv venku (`mm`) a v domě (`mmIn`) |
| `jug115_tuzka` | poslední barva a tloušťka tužky |
| `jug115_stolek` | vybraný konferenční stolek v obýváku |
| `jug115_stul` | jídelní stůl rozložený pro šest (1) |
| `jug115_gauc`, `jug115_stromek` | gauč na spaní (1), stromeček místo lampy (1) |
| `jug115_fasada`, `jug115_schody`, `jug115_oblozeni`, `jug115_kuchyn` | vybrané barvy a povrchy |

Posledních osm klíčů je výchozí výběr Konfigurátoru, zapíší se jen tlačítkem „Uložit výběr jako výchozí“ (`vychozi.js`).

Hlášení a doplnění rostlin se odesílají do Issues, ostatní zůstává jen v daném prohlížeči.

### Verze
Číslo verze je v `index.html` v `<meta name="version">`. Ukazuje se v nabídce v okně O modelu a ukládá se ke každému hlášení (`s.verze`).
Před nahráním ho zvedne `node nastroje/verze.mjs`, který zároveň založí oddíl v `ZMENY.md`. Přepočítá také `otisky.js` a mapu modulů v `index.html`: ke každému souboru v `modely/` a ke každému modulu přidá do adresy otisk jeho obsahu (`?v=…`). Prohlížeč tak změněný soubor vždy stáhne znovu a nezměněný si nechá uložený. Nový kód, který načítá soubor z `modely/` jinak než přes `fetch` nebo načítače three.js, musí adresu obalit `window.ot(…)`.

### Odesílání hlášení
Každé hlášení je jedno issue: text a blok JSON (místo `p`, kamera `c` a `g`, zasažená plocha `h`, stav scény `s`).
Snímek je v komentářích po částech nejvýš 60 000 znaků. Pole `gh`, `ghi` a `ghok` drží číslo issue, počet odeslaných částí a dokončení, takže přerušené odeslání naváže.
Do `hlaseni.json` je doplní `node nastroje/nacti_hlaseni.mjs` (za proxy s `NODE_USE_ENV_PROXY=1`); bere jen issue založená vlastníkem repozitáře.
Údaje obsahují typ prohlížeče a grafiky, klíč nikdy.

### Slučování hlášení
Při otevření stránky se načte `hlaseni.json`. Neznámá hlášení se přidají, u známých se převezme stav a odpověď ze souboru.
Když stav změníš tlačítkem na kartě Testování, má tvoje změna přednost, dokud soubor neobsahuje novější.

## Úprava modelu
Vstupní data, skripty a celý postup sestavení jsou ve složce [`zdroje/`](../zdroje/README.md).
Dlaždice a úrovně detailu z hotového modelu vyrábějí skripty v `nastroje/`; zjednodušená auta `carlo.mjs`, nejvzdálenější úroveň aut `automin.mjs`.

### Úrovně detailu a kreslení
- Každá síť z `modely/` zůstává ve scéně ve vrstvě `SRC`: nekreslí se, ale používá ji klikání, kolize, posouvání a studie stínů. Kreslí se jen dávky (`THREE.BatchedMesh`), jedna na materiál. Barevné materiály bez textury sdílejí jednu dávku a barvu mají ve vrcholech.
- Viditelnost se řídí na zdrojových sítích (`showMesh`, `tileShow`), `btSync` ji každý snímek přenese do dávek. Po změně tvaru sítě zavolat `btMove`, novou síť přidat přes `btAdd`.
- Materiál bez textury se po spuštění už nesmí měnit přímo, barva je v dávce zkopírovaná.
- Vzdálenosti: `LOD_SHOW`/`LOD_HIDE` (okolí), `PARK_NEAR`/`PARK_LO` (auta), `lod.addLevel` (stromy), `farTick` (keře a vzdálené stromy).
- Stíny se samy nepřekreslují (`sh.autoUpdate = false`). O překreslení si říká `shadowTick`, případně `sh.needsUpdate = true`.
- Při měření a pořizování obrázků vypnout automatické rozlišení: `__v.QL.lock = true`.

### Výkon (`vykon.js`)
- Podklad pro stíny v koutech kreslí `podkladAO`: vlastní kamera s dohledem 95 m, bez malých, průhledných a vzdálených věcí. Co do něj nepatří, dostane `userData.bezAO`.
- Postavy, kočky, pes, zábradlí a velké vybavení mají jednodušší úrovně (`vytvorLod`). Jsou to jen kratší seznamy trojúhelníků nad stejnými vrcholy v `modely/postavy_lod.bin` a `modely/dum_lod.bin`, k síti se přiřadí podle otisku. **Po každé změně domu, interiéru nebo postav spusť `zdroje/scripts/lod_postavy.mjs`,** jinak se síť kreslí pořád celá.
- Hladký plech (`plech`) se zjednodušuje i podle normál, jinak by velké trojúhelníky převzaly stín sousedních hran a střecha by z dálky vypadala pomačkaně. Stejně vzniká lak vzdálenějších aut v `auta_lo.glb` (`zdroje/scripts/auta_lo.mjs`), ten je navíc o něco matnější.
- Hlídač nových programů překládá každý druh dílu jen jednou, ostatní kusy se ukážou hned po prvním.
- Římsy, stěny a podlahy úrovně nemají, zjednodušení na nich bylo vidět.
- Od 9 m se zvenku nekreslí ani vnitřní dveře, vybavení má jednodušší tvar (`intStav`).
- Matice se počítají jednou za snímek (`jednouZaSnimek`), skryté části vůbec (`spiSkryte`).
- Uvnitř domu kreslí `pruhledy.js` okolí jen skrz okna. `modely/pruhledy.json` říká, které otvory jsou z které místnosti vidět, zvlášť pro zavřené a otevřené dveře. Věc venku se kreslí, jen když zasahuje do jehlanu z oka některým z těch otvorů. Když žádný otvor v záběru není, okolí se vynechá celé. Ve dveřích, na schodišti a v příčkách platí všechny otvory. Data počítá `zdroje/interier/pruhledy.py` z interiéru, **po změně oken, příček nebo dveří ho spusť znovu.**
- Velké sítě domu a interiéru mají uvnitř dočasně jen trojúhelníky z patra, kde člověk je, ze schodiště a z viditelných stran domu (`PRU.patra`). Kdo čte tvar sítě, musí si vzít celou přes `cela(o)`, ne `o.geometry`.
- Srážky pro chůzi se skládají po kouskách mezi snímky (`walkSloz`), předchozí stav platí do dokončení. Test, který chce hotové srážky, čeká na `!WS.busy && !WS.znovu`.
- Zrcadlo se překresluje, jen když je z místa kamery vidět (`zrcVidet`).
- Stíny v koutech se v chůzi vypnou jako první, když počítač nestíhá (`aoTick`).
- **Co není vidět, se nekreslí:** `vytvorZakryt` (`plynule.js`) počítá z `modely/zakryt.bin` obzor kolem oka a části okolí schované za domy vynechá (`zakDavky`). Uvnitř domu, při otevřených dveřích a ve studiích je to vypnuté (`zakZap`). Vzdálené stromy a keře mimo záběr nebo za domy vynechá `farTick`. Síť výšek dělá `zdroje/scripts/zakryt.py`, **spusť ho po každé změně okolí.**
- Domy v okolí mají tři stupně: detail zblízka, od 62 m bez drobností u oken (`DROBNE`), dál hrubý tvar ze `zaklad.glb`.
- Stíny jsou rozdělené (`vytvorStiny`): nehybná část se uloží a překreslí jen při změně slunce nebo místa, pohyblivé věci se kreslí přes ni. Květiny vrhají stín zjednodušeným tvarem.
- Nový materiál nebo obrázek se ukáže, až když je připravený (`vytvorHlidace`), do té doby je síť skrytá. Obrázky se rozbalují mimo hlavní vlákno (`nactiObraz`) a do grafické karty jde jeden za snímek.
- Ke každému hlášení chyby se ukládá i plynulost (`plynulost`): doba snímku a nejdelší seknutí, grafická karta a rozlišení.
- Kontrola chyb v programech grafiky běží jen s `?ladeni` v adrese, jinak by brzdila.
- `opravSloucene` obchází chybu three.js r170, kvůli které se u dávek stále znovu skládal klíč programu.

## Okolí
- `modely/zelen_dal.json`: `stromy` [x, y, z, výška, poloměr, typ, druh] a `kere` [x, y, z, výška, poloměr]. Kreslí je `addFar` v `index.html` z tvarů blízkých stromů.
- `modely/auta_dal.json`: auta mimo Jugoslávskou [model, x, y, z, 1, barva, natočení]. Na telefonu se kreslí jen do 45 m.
- Povrchy, okna a mobiliář jsou v dlaždicích. Hrubý terén pro pohled zdálky má vlastní síť (`teren_lo_*`), 3D okna jsou jen v detailu.

## Trvalkové záhony
- `modely/zahony.json`: seznam `zahony`; každý má `plan`, `misto`, `slunce` (hodiny denně), `plocha`, `okraj` (body x, y, z) a `rostliny` (klíč druhu, x, y, z).
- `rostliny3d.js`: `DRUHY` (název, latinsky, výška, šířka, měsíce květu) a tvar každého druhu ve třech úrovních detailu (zblízka, od 5 m, od 20 m; telefon 3,5 a 14 m). Nižší úroveň má méně květů a listů, ale větších, takže plocha i objem rostliny zůstávají stejné; `vypln` přidává listí v šířce výsadby, aby neprosvítala hlína.
- `zahony.js`: vykreslení, výběr podle vzdálenosti kamery, kliknutí a zvýraznění okraje.
- Rozmístění vyrábí `zdroje/scripts/zahony.py` z plánů majitele. Plány v repozitáři nejsou, bez nich jde měnit jen hotový `zahony.json`.
- Nový druh: přidat do `DRUHY` a do tvarů v `rostliny3d.js`, pak použít klíč v `zahony.json`.
- Slunce se bere z `oslun_zahrady.json`. Po změně stromů je potřeba umístění záhonů znovu ověřit.

## Stromy
- Tvar vzniká v prohlížeči (`buildTrees`): kmen, větve a větévky s listy. Vzdálené stromy skládá `addFar` z blízkých.
- Listí je v `modely/listi.webp`: 4 × 4 pole, jedno pole je větévka široká asi metr, takže listy mají skutečnou velikost. Kůra je v `modely/kura.webp`: osm pruhů. Pořadí polí a pruhů je v `LISTI` a `KURA` v `index.html` a musí sedět se skriptem `zdroje/scripts/stromy_textury.py`.
- Funkce `vzhled` přiřadí stromu podle druhu listí, kůru a odstín. Nový druh: přidat pole nebo použít podobné a doplnit podmínku.
- Strom bez určeného druhu dostane podle svého čísla jeden z běžných tvarů (javor, jasan, lípa, třešeň, habr; štíhlý jehličnan může být zerav). Je to jen vzhled, na kartě zůstává „druh není určený“.
- Živé ploty a tvarované keře v předzahrádkách mají listí promítnuté funkcí `listovka`.
- Textury jsou kreslené skriptem podle botanických popisů, nejsou z fotek.

## Trávník
- `travnik.js` kreslí stébla kolem kamery na plochách s materiálem `trava` v zahradě: hustě do 4,4 m, řidčeji do 15 m (telefon 7 m), dál přechází do textury. Druhá instance kreslí trávu v ulici z `modely/trava_ulice.bin` (skript `trava_ulice.py`, spouští se po `build_v4.py`).
- Tráva v ulici má volbu `divoka`: trsy různé výšky (zhruba 5–15 cm), širší ohnutá stébla, občas suché stéblo s latou, viditelná je asi do 26 m. Plochy pro ni vybírá `trava_ulice.py` včetně předzahrádek v řadě.
- Směs VV-3/2 tvoří jen jemné kostřavy: stébla jsou úzká, 26–43 mm vysoká, tmavě zelená.

## Grafika
Vše je v `grafika.js`, vypíná se ve Vrstvách. Na telefonu nejsou měkké stíny, odrazy ani záře.
- **Obloha** (`vytvorOblohu`): základ barev počítá `skyTexture`, kreslí se po změně času do krychle 512. Druhá malá krychle 256 (telefon 128) obsahuje i mraky a svítí na scénu. Hotová HDRI fotka použitá není, protože by nesouhlasila s nastaveným sluncem.
- **Objemové mraky** (`mraky.js`): hustota je 3D šum 64³ (`sumMraku`), světlo se krokuje od oka i ke slunci. Kreslí se do mapy nebeské polokoule 1536 (telefon 768) po 36 (16) dílcích, jeden za snímek, takže zátěž nezávisí na pohledu. Hotové jsou vždy dvě mapy, obraz mezi nimi přechází a posouvá je o dráhu po větru. Krytí oblohy (`uPok`) řídí počasí. U slunce mraky mizí, aby stíny seděly se studií oslunění. Stojí při omezeném pohybu v systému, při přehrávání dne a bez grafické karty. Zkušební velikost mapy jde vnutit přes `window.__mraky`.
- **Měkké stíny** (`mekkeStiny`): upravují `shadowmap_pars_fragment`, a to před vznikem materiálů. Šířka polostínu roste se vzdáleností stínícího předmětu (`SLUNCE_T`). Stínová kamera má rozsah 100–700 m od slunce, `HLOUBKA` v `grafika.js` musí být jejich rozdíl. Zapíná je záporný `shadow.radius`.
- **Odrazy v oknech** (`vytvorOdrazy`): sklo domu se rozdělí na roviny a každý druhý snímek se překreslí odraz jen pro tu nejviditelnější, do 45 m. Co v odrazu není, vyjmenovává `vZrcadle`. Okna sousedů do 35 m (`pridej(o, střed)`) se zrcadlí stejně, po domech. Skla mimo vybranou rovinu odrážejí oblohu stejnou silou (`obloha`).
- **Odraz ulice na autech** (`vytvorSondu`): po změně slunce se z místa před domem sejme okolí, jedna stěna krychle za snímek.
- **Prosvítání** (`prosvit`): světlo prošlé listem, stéblem nebo plátkem. Stín platí i pro ně.
- **Povrchy** (`vytvorPovrch`): materiály bez textury dostanou normálu a drsnost podle názvu (`DRUHY`): dřevo, kov, beton, látka, omítka. Vidět jsou do 14 m. Předlohy jsou v `modely/povrchy.webp` (sloupec = druh, nahoře sklon a drsnost, dole kresba), kov, kartáčovaný kov, plast a pletenina se počítají. Telefon je zmenší na polovinu. Nový druh: řádek na konec `DRUHY`, jména materiálů do `PODLE`, fotografie do `foto_povrchy.py`.
- **Drsnost z kresby** (`zKresby`): materiály s texturou, ale bez mapy drsnosti ji dostanou z kresby a ze sklonu normálové mapy, kde chybí i ta, přidá se mělký reliéf. Terén, tráva, kůra a listí ji nemají.
- **Poslední průchod** (`vytvorFilm`), v tomto pořadí: rozmazání pohybu, barevná vada u okrajů, expozice (základ 1,1 ve dne, 1,5 v noci), záře, převod ACES (`renderer.toneMapping`), filmové barvy, ztmavené rohy a zrno.
  - Expozice (vrstva `expo`, Přizpůsobení očí): obraz se zmenší na 32 × 18 bodů s logaritmem jasu, z nich vznikne jeden bod s násobkem expozice. Vyrovnává se jen polovina rozdílu proti `FILM.ref` a jen v mezích `uMez`, aby noc zůstala nocí. Na světlo si oči zvyknou rychleji než na tmu. Všechno je v grafické kartě, nic se nečte zpátky. `FILM.skok()` nastaví expozici hned.
  - Záře (vrstva `zare`): místa nad prahem se pětkrát zmenší a zase složí. Jen na počítači.
  - Rozmazání (vrstva `rozmaz`): z hloubky se spočítá, kde byl bod v minulém snímku. Rozmazává se jen pohyb kamery v chůzi a při průletech, blízko kamery (vlastní tělo) a po skoku na jiné místo ne. Síla je přepočtená na 1/60 s, takže nezávisí na počtu snímků. Na telefonu a se systémovým nastavením méně pohybu je vypnuté.
- Při pomalém vykreslování se nejdřív vypnou odrazy (`QL.i`).

## Interiér
- `modely/interier.glb` (8,5 MB) a `modely/svetlo.bin` (1,7 MB) se načte po hlavním modelu (`intNacti`). Od verze 1.0.18 je veřejný, dřív to byl soukromý soubor v prohlížeči.
- Skripty jsou v `zdroje/interier/`: `vyber.py` vybere díly, `stav.py` je zjednoduší a přiřadí materiály, `z.mjs` zmenší. Potřebují původní model domu, který v repozitáři není (velikost a projektová data).
- `schody.py` počítá domovní schodiště: polotočité, mezi podlažími s podestou v rohu u okna a kosými stupni až od ní. Výšku stupně určuje rozdíl podlaží, šířka je na výstupní čáře stejná a u vnitřní hrany se plynule zužuje. Vedle toho kreslí dubové schodiště do podkroví. Do 3. NP vede 20 stupňů bez podesty u okna (`V3`), kosé stupně jdou celou půlotáčkou a dveře bytu zůstaly na původním místě.
- `detaily.py` určuje materiál podle místnosti, do které plocha kouká (`steny`), rozdělí složené díly na dub, bronz, keramiku a látku (`deleni`) a doplní vybavení (`doplnky`): svítidla, obrazy, knihy, koberce, dveře a regály ve sklepě.
- `textury.py` skládá textury bytu: skladba, spáry a barvy se počítají, kresba dřeva, kamene, stěrky, desek OSB a koberců je z fotografií povrchů Poly Haven (viz Fotografické povrchy). Žádná není výřez z fotek domu ani z vizualizací. Po úpravě textur stačí `python3 zdroje/interier/foto_vymena.py`, které vymění obrázky a normály přímo v `modely/interier.glb`; celý interiér se znovu stavět nemusí.
- Stěny jsou poskládané z kvádrů. Plochy, kterými na sebe doléhají, vynechává `uvnitr_zdi` ve `stav.py` a řezy ve stejných výškách `rezy` v `build_house_v6.py`. Jejich hrany jinak na stěně prosvítají jako tenká linka.
- Podklad pro stíny v koutech (`podkladAO` ve `vykon.js`) bere zvenku sklo oken jako plochu (`AOSK.sklo`). Bez toho se do oken otisknou obrysy protější fasády.
- Garážová vrata jsou čtyři tuhé díly po 46,5 cm. `dvere.js` posouvá panty po dráze (oblouk 50 cm, horní kladka má vlastní dráhu) a každý díl jen otočí.
- `svetlo.py` bere buňky v tloušťce štítových zdí jako plné, jinak do rohů u stěn prosakuje denní světlo z dutiny.
- `dvere.py` dělá z každých dveří samostatné křídlo se závěsem (uzly `dv0~materiál`, pevné části `dp0~materiál`) a popis zapíše do extras `dvere`. Dveře v seznamu `OPACNE` mají panty na druhé straně, než jak jsou nakreslené v modelu. Křídla dveří ven jsou prosklená, garážová vrata jsou za vnitřním lícem zdi (z 0,16–0,19), rozřezaná po 9 cm, aby se při vyjíždění ohnula pod strop. Vedení, hřídel a pohon jsou v pevné části. Výklenek před vraty kreslí model domu, `nika` v extras říká, kde se dům nezahazuje ani při pohledu zevnitř. Křídla, která nesedí do futer, srovná `do_futer` podle seznamu `FUTRA`.
- `svetlo.py` počítá světlo uvnitř: v mřížce po 20 cm vyšle paprsky do všech stran a sečte oblohu okny, svítidla a pět odrazů od stěn. Výsledek je `modely/svetlo.bin` (gzip, tři sady: den, hlavní světla, náladové lampy; v buňce je osvětlenost a směr). Světelný tok nových svítidel je v `lampy.py`, u původních je to odhad podle druhu. Nástěnná svítidla se počítají 26 cm od zdi, jinak by za nimi vyšla tmavá skvrna. Bodovky svítí kuželem, okna se počítají bez záclon a se zavřenými dveřmi ven. Běží asi minutu a potřebuje `embreex`; pustit znovu po každé změně interiéru.
- Měkké stíny ve 3. a 4. NP: druhá část `svetlo.py` spočítá množství světla po 10 cm a na podlahách po 2,5 cm (`modely/stiny.bin`, 1 MB). Směr světla dál určuje hrubá mřížka. Podlaha se pozná podle výšky (`PODL`, i pod koberci). Na telefonu se nenačítá. Jen přepočet stínů: `JEN_STINY=1 python3 svetlo.py`.
- `dekorace.py` staví dekorace podle vizualizací majitele: vázy, knihy, rostliny, deky, prošívané přikrývky, hračky. Tvary jsou vlastní, z vizualizací nic převzaté není.
- Z extras scény se bere `dvere`, `pohledy`, `sezeni`, `vnitrek` a `tv` (obdélník obrazovky [x0, y0, x1, y1, z]).
- Jestli je kamera uvnitř, určuje `INT.uvnitr` podle obvodových zdí. Balkony, stříšky a zahrada u domu jsou venku.
- `dvere.js` dveře otevírá: `pred` najde dveře na dosah, které protne paprsek ze středu obrazu (stejně jako `podKurzorem` u volné myši): zavřené podle otvoru, otevřené podle křídla, vyjetá vrata podle pásu nad otvorem, `prepni` je otevře nebo zavře, `naraz` zastaví chůzi o zavřené křídlo. Nabídku a kliknutí má na starosti `dvTick` a `dvKlik` v `index.html`. Kliknutí u dveří má přednost před popisem místa.
- V otvoru otevřených dveří ven se dům nekreslí (`uOtA`, `uOtB`, až 12 kvádrů) a do překážek se nepočítá. Při pohledu zvenku totéž platí pro vnitřní stěny místnosti za dveřmi (`PROSTOR`). Ze stejných kvádrů se zvenku kreslí i interiér, všude jinde se zahodí, aby jeho stěny neležely přes fasádu (`uMiA`, `uMiB`).
- Výřezy `PROSTOR` musí končit pod šikmou střechou, jinak zmizí její plech.
- `mezi` najde zavřené dveře mezi okem a cílem; sezení, voda, lampy i další dveře za nimi se pak nenabízejí (`dvVidiD`). Bílou záři na křídle kreslí `zareTick`, cílem je `dvKurz` (dveře pod uvolněnou myší), jinak `DVE.ted`.
- S uvolněnou myší hledá dveře `podKurzorem`: zavřené podle otvoru, otevřené podle křídla. Sklo v křídlech dveří ven má materiál `DVE.sklo` s hodnotami okenního skla.
- `intStav`: když jsou dveře ven zavřené a kamera je venku, vnitřek se nekreslí a nic nestojí.
- Když je kamera uvnitř, venkovní model domu se v kvádru `vnitrek` nekreslí a nahradí ho stejné stěny z interiéru (materiály `dup_*`). Pod 3. NP končí dům dřív, mez je v `dole` [výška, z]; za ní se kreslí zahrada.
- Světlo místnosti vzniká v `interier.js` ze `svetlo.bin`. Jas převádí na obraz křivka zisk·E/(E+oko). Oko se přizpůsobí světlu kolem kamery (`okoTick`, `INT.kolem`): 50 + 1,35 × osvětlenost, tmavší místnost tak zůstane o něco tmavší. Větší násobek znamená tmavší interiér. Při pohledu zvenku je oko přizpůsobené dennímu světlu.

- Odrazy uvnitř (`vnitrOdrazy` v `index.html`): zrcadla kreslí druhá instance `vytvorOdrazy` s volbou `zrcadlo`, vždy jen nejbližší zrcadlo na stejném patře. Lesklé materiály dostanou jako okolí sondu 128 px sejmutou z místa kamery, nově po metru chůze nebo po změně světla (`INT.sonda`). Na mobilu ani jedno.
- Hranice „kamera je uvnitř“ (`INT.uvnitr`) sahá od 3. NP až ke sklu (z 9,62), níž k 8,86.
- Pohled zvenku okny (`INT.okny`, `uSk*`): do 34 m od domu (na mobilu do 12 m) se v kvádrech místností z extras `skrz` nekreslí vnitřek veřejného modelu, ale interiér. Kvádry začínají těsně za sklem, protože hned za ním má model domu černou desku. Dál od domu zůstávají naznačené místnosti z `noc.js`.
- `vybaveni.py` staví skříně PAX s oblečením, troubu, mikrovlnku, varnou desku, baterii nad dřezem, skládací žehlicí prkno se sušákem a data pro vodu (`voda` v extras scény).
- Posuvný díl v `dvere.py` může mít `faze` (část pohybu, kdy se posouvá), `preklop` (osa x, y, úhel a část pohybu) a `cas` v sekundách. Díl se kreslí zavřený, pohyb počítá `poloha` v `dvere.js`.
- Pole v popisu dveří navíc: `par` (druhé křídlo se otevře zároveň), `skryt` (co je za křídlem, kreslí se jen při otevření), `sl` (slova v nabídce, třeba Vysunout a Zasunout), `maly` (nepočítá se do hromadného otevření).
- `voda.js`: `V` jsou výtoky, `N` nádoby. Klikání jde dokola: pustit, zavřít, vypustit. Hladina se skládá z obrysů nádoby po výšce, voda bere světlo místnosti přes `INT.osvit`.
- `telo.js`: vlastní tělo při chůzi, sezení a ležení. Vrstva 1 je tělo bez hlavy pro kameru chodce, vrstva 2 celá postava pro zrcadla a skla. Tělo jen následuje kameru, nikdy s ní nehýbe. Od 2 m/s přechází chůze do samostatného záznamu běhu (animace `beh`). Přikrčení (`prikrc`) se dopočítá přes právě hranou animaci: pánev klesne, trup se nakloní a kolena se ohnou tak, aby chodidla zůstala na zemi.
- `tv.js`: televize v obývacím pokoji. Zapne se, když si chodec sedne nebo lehne na pohovku, po vstání zhasne. Obraz je vlastní, počítaný, a svítí do místnosti (`uTvP`, `uTvB`).
- Ohniště: při přesunu v prohlížeči jdou polena, oheň i světlo s ním (`presunOhen` v `noc.js`). Trvalá poloha je v `build_house_v6.py` (`POSUN`), `build_v4.py` (`Ohniště`) a `noc.js`.
- `kamen.js`: vodní kámen v záhonu u ohniště (#237). Tvar, mokrý povrch i voda jsou počítané, v zimě voda neteče. Když se posune, změní se stejné místo i v `zdroje/scripts/zahony_prekazky.py`, aby se mu rostliny vyhnuly.
- Místa k sezení mají pět prvků, u ležení je pátý `[oči, boky, sklon trupu, výška pat]`. Počítá je `sezeni.doloz` z tvaru lůžka a polštářů, aby hlava ani tělo neprocházely polštářem. Místo, které protne paprsek ze středu obrazu, obkreslí `SEZ.znak`. Voda se nabídne, když paprsek projde do 20 cm od baterie, sprcha do 35 cm, lampa při zásahu jejího obrysu.
- `sezeni.js`: místa k sezení a ležení. Venkovní jsou v `VENKU`, vnitřní počítá `zdroje/interier/sezeni.py` do extras `sezeni`. Nabídne se jen místo, na jehož sedák, opěradlo nebo lůžko dopadne paprsek pohledu jako na první plochu (`prvniBod`), nejdál 2,2 m od očí. Pohled sjede do výšky očí nad sedákem (`sedTick`), krok, skok nebo kliknutí vrátí chodce na původní místo.
- Parapety dělá `detaily.parapety` podle oken v modelu: uvnitř deska z masivu, venku `int_rimsa`.

### Kuchyně, koupelna a chodba ve 3. NP
- Vybavení, které se otevírá, staví `zdroje/interier/kuchyn.py` (lednice, mrazák, myčka, spíž, šuplíky, koše, trouba, mikrovlnka, horní skříňky, mixér a robot) a `doplnky3.py` (pračka se sušičkou, sušák s křídly, věšáková stěna, varianty stolku). `lampy.py` doplňuje stropní svítidla do místností, které v modelu žádné neměly.
- `kuchyn.otvor()` vyřízne do plného bloku skříňky dutinu a přidá stěny, záda a dno. Čelo nad koši (dřez) a pod varnou deskou (deska s odsáváním) jsou pevná.
- Toaletní stolek v ložnici ve 3. NP (deska do L, zásuvky, zrcadlo, regál, puf) staví `zdroje/interier/stolek.py`, svítidla vedle zrcadla přidává `lampy.py`, místo k sezení `sezeni.py`.
- Díl, který se vozí v zásuvce, má `na` = pořadí zásuvky a `rameno` = [z, y, úhel, od, do] pro zvedání na rovnoběžných ramenech. Tak se pohybuje kráječ v ostrůvku (`vyklop` v `kuchyn.py`). Je i `za` svou zásuvkou, takže se před jejím zavřením sám složí.
- Koupelnu ve 3. NP doplňuje `zdroje/interier/koupelna.py`: obezdívku vany (`obezdivka`), její lomené čelo z celých obkladaček (`celo`), hrany na kamenický roh (`spara`), oblouky u okna, obsah skříněk a jejich dvířka (`skrin`). Vanu a okno na střed mezi stěny posouvá `sirka.py` (`VANA_X`, `VANA_M`), okno na fasádě o stejný kus `OKNO_V`. Po změně se musí přestavět i dům zvenku.
- Velké dlaždice jsou materiály `int_obklad_v` (100 × 50 cm) a `int_dlazba_v` (60 × 60 cm), začátek spár podle místnosti určuje `stav.py`.
- Poklopy a přihrádky v knihovně a Nintendo Switch 2 staví `zdroje/interier/knihovna.py`.
- Voda se nabízí jen u kohoutku, který je z místa chodce opravdu vidět. Sprcha je za sklem, proto stačí stát ve stejné místnosti (`vodaVidi` v `index.html`).
- Akustiku obýváku se soupravou Samsung HW-Q930D počítá `zdroje/scripts/akustika.py`, výsledek je v `AKUSTIKA.md`.
- Tvar nájezdu do garáže posuzuje `zdroje/scripts/najezd.py`, výsledek je v `NAJEZD.md`. Do modelu ho dává `najezd` v `zdroje/scripts/build_house_v6.py`: 11 rovných řad dlažby, spáry jsou v `NAJ_Z` a poměr sklonů řad v `NAJ_W`. Texturu na řady rozkládá `naj_uv`, dlaždice se tak nikdy neláme uprostřed. Při změně uprav stejně i `SPARY` a `SKLONY` v `najezd.py`.
- Místo pro kameru před domem hledá `zdroje/scripts/kamera_cely.py` se skutečným záběrem C530WS (88° × 46°), výsledek je v `KAMERA.md`. Kameru na fasádě i pohled z ní kreslí `kamera.js`, místo je ve `STRED`, výchozí výška ve `VYCH`. Tabulka `TAB` (natočení a viditelnost po výškách) je výstup `kamera_cely.py 1`, po změně místa ji přepočítej. V pohledu je posuvník výšky (uloží se do `localStorage` jako `kamV`), tři směry, datum a čas podle nastavené denní doby, v noci černobílý přibližný obraz s přísvitem. Tlačítka aplikace jsou při něm schovaná třídou `tapoV`.
- Barové židle jsou samostatné uzly `bz0~` až `bz2~`, při sednutí je `interier.js` odsune. Židle u stolů jsou `bz5~` až `bz8~` (`psaci()` v `dekorace.py`). Po vstání zůstanou odsunuté o `I.ODSK` a vrátí se, až je člověk dál než 4 m.
- Stěny pod 1. NP u schodiště srovnává `srovnej` v `zdroje/interier/stav.py`, aby lícovaly se stěnou nad nimi a se schodnicí.
- Kráječ ritter AES 62 SL potřebuje 116–161 mm mezi dnem šuplíku a horní hranou desky. V modelu je to 188 mm, proto stojí na 30mm podložce. Varianta SL-H je na 165–210 mm a chce šuplík široký aspoň 392 mm.
- Názvy sítí: `dv{i}~` se pohybuje, `dp{i}~` je pevná, `do{i}~` je obsah, který jede s dílem a kreslí se jen otevřený, `st{k}~` je varianta konferenčního stolku. Volby dveří: `za` = schované za jinými dvířky, `nebo` = nesmí být otevřené zároveň, `jen` = pevná část jen při otevření, šestý prvek `preklop` rovný `'x'` = otáčení kolem osy x.
- Vybraný stolek si prohlížeč pamatuje v `jug115_stolek`.
- Rozkládací jídelní stůl a konec ostrůvku staví `zdroje/interier/jidelna.py`. Rám, přídavná deska, židle a talíře jsou díly v `dvere.js` s příznakem `vzdy` (nezavírá je „Zavřít skříňky“): `pak` je druhý pohyb (zvednutí desky), `otoc` natočení židle. Polohy židlí pro obě polohy stolu jsou v extras `stul`, místa k sezení přepíná `SEZ.stul`.

### Přeparkování auta (`parkovani.js`)
- Trasa je jedna dráha středu zadní nápravy: vycouvání ze stání do ulice, popojetí za vjezd a zacouvání po rampě před vrata nebo do garáže. Ven jede předkem stejnou trasou opačně. Místa, kde se mění směr, jsou v `T.zlom`. V garáži se během couvání posune o 28 cm ke stěně: zrcátko je od ní 5 cm (`STENA`), předek je asi 25 cm od zavřených vrat (`GZ`), za autem zbývá kolem 60 cm k regálu. Poloměr otáčení 4,2 m odpovídá Superbu, výšky pod nápravami se berou z terénu, vyhladí se a kde terén chybí (škvíra před vraty), doplní se z okolí. Přední kola se natáčejí kolem vlastního středu.
- Vrata se otevřou, když se auto blíží, a zavřou za ním. Auto zastaví před chodcem, projíždějícím autem i návštěvníkem, ostatní auta a chodci s ním počítají (`PREK` v `provoz.js`). Než vjede do ulice, vyhlásí úsek, který bude potřebovat (`zona()`). Ostatní auta před ním zastaví (`uZony` v `provoz.js`) a vlastní auto čeká jen na ty, která už zastavit nestihnou.
- Při první jízdě se auto vyjme ze sloučených sítí a kola se oddělí jako samostatné díly nad stejnými vrcholy. Materiály auta mají `userData.vzdy`, takže je neořezávají otvory dveří ani prostor interiéru.

## Roční období
- `sezona.js`, funkce `obdobi(datum)` určí sníh, barvu listí, množství na zemi a podíl opadaných korun. Hodnoty jsou v `uSz` (x sníh, y listí na zemi, z barva, w opad) a mění se plynule.
- Materiály se upravují až při první zimě nebo podzimu (`S.oprav`), po několika za snímek. V létě tak nic nestojí. Nový materiál se najde sám do 1,2 s. Které materiály sníh nedostanou, říká `VYN`.
- Kam dopadne sníh a listí, určuje výšková mapa shora (`S.mapa`, 170 × 170 m kolem domu, 8 cm na bod, na telefonu 17 cm). Přepočítá se, když se načtou nebo zmizí dlaždice (`BT.ver`). Co do ní nepatří, je v poli `skryj` v `index.html`.
- Množství listí řídí mapa korun (`S.koruny`) z polohy a velikosti stromů.
- Barvy listí podle druhu jsou v `PAL` ve stejném pořadí jako pole v `modely/listi.webp`. Smrk, tis a zerav neopadávají.
- Vločky, letící a ležící listy se počítají na grafické kartě v krychli kolem kamery. Pod střechou a uvnitř domu se nekreslí.
- Záhony mimo květen až září sledují měsíc data (`sezonaZah`), ruční volba měsíce v záhonech má přednost.
- Při omezeném pohybu v systému se nic nehýbe, sníh a listí na zemi zůstanou. V zimě lidé v zahradě nejsou.

## Počasí a zvuky
- `pocasi.js` kreslí kapky, dopady a blesky na grafické kartě, mokré povrchy a kaluže dělá `sezona.js` přes uniformu `uDst`. Kam neprší, určuje stejná výšková mapa jako u sněhu.
- Volba je v nabídce Počasí (`pocNastav`). Při dešti nejsou lidé v zahradě. Při omezeném pohybu v systému jsou povrchy jen mokré.
- `zvuky.js` skládá zvuky přímo v prohlížeči, žádné nahrávky. Ptáci se řídí denní dobou a ročním obdobím, cvrčci letním večerem.
- Květy stromů na jaře vyrábí `zdroje/scripts/kvety_stromu.py` do `modely/kvety.webp`.

## Kamera při chůzi
- Obraz je obyčejná rovná perspektiva. Verze 1.0.25 ho převáděla na válcovou (Panini) projekci, z pohybu v ní bylo majiteli špatně, od 1.0.26 je pryč.
- Výchozí objektiv je 24 mm venku a 21 mm v domě (`WK_CFG.mm`, `mmIn`, snímek široký 36 mm). Uložené nastavení má `v:3`, starší objektivy se nepřevezmou.
- V hlášeních byl v domě nastavený objektiv 15 až 16 mm (úhel 100°), interiér proto působil malý. Kolečko teď při změně objektivu ukáže popisek.
- Bod na obrazovce se na paprsek převádí přes `zObrazu()`.
- Oči jsou 12 cm pod výškou postavy. Rychlost je `KROK` 1,5 m/s a `BEH` 4,2 m/s.

## Závlaha
- `zdroje/scripts/zavlaha.py` píše `modely/zavlaha.json`, `dokumentace/ZAVLAHA.md` a `dokumentace/zavlaha-plan.pdf`. Samotné hadice a trubky bez nového hledání trysek: `python3 scripts/zavlaha.py hadice`.
- Vstupy jsou změřené majitelem: tlak a průtok přívodu, zvolené postřikovače Hunter PRS40 s tryskami MP1000. Jsou na začátku skriptu.
- Vybavení pergoly (stěny, kuchyň, stůl, stojan na dřevo, křeslo, pisoár, kůlnička, kompost) staví `zdroje/scripts/pergola.py`, do modelu ho dává `build_house_v6.py`. Výřez střechy kolem ořechu je `VYREZ`. Posuvná vrata kůlničky kreslí `kulna.js` a otevírá je `dvere.js` (`pridej`). Lavice a křeslo k sezení jsou ve `VENKU` v `sezeni.js`.
- Plocha za pergolou je od verze 1.0.29 mlat, ne trávník. V `build_house_v6.py` ji určuje `GCODE` (z > 44), v `modely/oslun_zahrady.json` má kód 3. Závlaha má proto jen dva trávníky. Texturu počítá `zdroje/scripts/textura_mlat.py`. V obrázku `_r` je zelený kanál drsnost a modrý kov, modrý musí být nula.
- Program hledá místa a výseče trysek tak, aby na každém místě trávníku napršelo podobně milimetrů. Pokles srážky k okraji dostřiku je odhad (`SPAD`), výrobce ho neudává.
- Hadice jsou souvislé tahy ve smyčkách po 50 cm, výšky berou z `garden_H.npy`.
- `zavlaha.js` kreslí mapu vody (oranžová pod 55 % průměru), výseče, hadice se šipkami, číslem na začátku a koncovkou. Dávky jsou v `DAVKA`. Je to návrh, ne projekt.
- Po změně tvaru trávníku nebo záhonů spustit skript znovu.

## Okenní truhlíky
- `zdroje/scripts/truhliky.py` spočítá slunce na třech oknech věže (8 bodů, krok 30 minut, stíní dům, zábradlí, sousedé i koruny) a napíše `modely/truhliky.json`. Spustit po změně domu nebo okolí.
- Letničky jsou v `rostliny3d.js` (`L_`): místní osa +x míří ven přes hranu truhlíku. Kreslí je stejný kód jako záhony, od listopadu do dubna v truhlíku nejsou.

## Růst stromů
- Strom s polem `rust` v `modely/stromy.json` má odhad výšky, šířky a nasazení koruny pro roky 0, 5, 10 a 20. Pole `faze` drží tvar za 8 a 20 let. `rustNa(rok)` ukáže nejbližší tvar a natáhne ho na rozměry daného roku, přepíše údaje na kartě a slunce v zahradě. Rozměry se zadávají v `trees_real.py`.
- Slunce v zahradě pro jednotlivé roky počítá `zdroje/scripts/oslun_rust.py` do `modely/oslun_zahrady.json` (verze 6), prohlížeč mezi roky dopočítává.

## Fotografické povrchy
Od verze 1.0.92 mají povrchy kresbu, reliéf a drsnost z fotografií [Poly Haven](https://polyhaven.com) s licencí CC0 (volné použití bez uvedení autora). Fotky domu, vizualizace ani snímky Google v nich nejsou.
- `zdroje/scripts/foto.py`: stažení do `zdroje/foto` (mimo repozitář), skládání na dlaždici, `kresba` (poměr fotografie k jejímu průměru) a `obarvi` (srovná výsledek přesně na průměrnou barvu původní textury). Barvy vybrané dřív se proto nemění.
- `foto_textury.py`: dům, zahrada, ulice a okolní střechy. Recepty `R` jsou podle jména materiálu. Nové soubory zapíše do `modely/textury`, upraví `lod.json` a malé kopie v `zaklad.glb`, staré soubory smaže. Potom spustit `textury_tel.py`. Spouští se na modelu s původními texturami: opakované spuštění by znovu obarvovalo už hotovou texturu, u dlažby a prken by zesílila spáry.
- `foto_povrchy.py` → `modely/povrchy.webp`, `foto_kura.py` → `modely/kura.webp` (po `stromy_textury.py`), `foto_predek.py` → `modely/textury_pred`.
- Telefon reliéf podlah a velkých obkladů v bytě nedekóduje (`loader.register` v `index.html`), jinak by interiér zabral asi o 23 MB paměti víc.
- Beze změny zůstaly: dlažba před domem, plech střechy, glazované obkladačky, obrázky a potisk povlečení (vlastní kresba), kůra bříz, listí, květiny.

## Fotovoltaika
- `zdroje/scripts/fotovoltaika.py` rozmístí panely na střechu, spočítá stín a výrobu a napíše `modely/fotovoltaika.json`. Sluneční data jsou v `zdroje/slunce_brno.json` (NASA POWER, dlouhodobý průměr). Spustit po změně střechy nebo okolních výšek.
- Panely kreslí `fotovoltaika.js`, v modelu domu nejsou.
- Techniku v kotelně kreslí `fvtechnika.js` (texty dílů `DILY`, stránkované okno `OKNO`). Načte se až při zapnutí položky a kvůli poloze ve sklepě otevře řez `S`. Materiály mají světlo z interiéru, ale řez je neuřízne: v shaderu nemají podmínku `uRez` a geometrie má `aVnitrni` = 2. Rozměry střídače a baterie odpovídají běžným výrobkům (415 × 516 × 180 mm, 670 × 150 × 600 mm). Baterie, nad ní střídač a vedle něj rozvaděč jsou v pruhu pod schody (#381), kde je světlá výška od 1,67 m; po změně schodiště nebo kotelny (`kotelna.py`) polohy zkontrolovat.
- Kabel ze střídače vede přes rozvaděč fotovoltaiky do hlavního rozvaděče za vchodovými dveřmi. Baterie je připojená stejnosměrně přímo ke střídači. Ochranná přípojnice je pod rozvaděčem, uzemňovací vodič jde skrz uliční zeď. Na střeše ho kreslí `fotovoltaika.js` (`fv_zem`). Trasa je návrh, průřezy a ochrany určí projektant.

## Práce s pohledem
- Dnes a nástavba: `vytvorSrovnani()` v `pohled.js` kreslí snímek dvakrát a každou polovinu ořízne. Co patří nástavbě, vyřadí shader podle polohy (`PRED`, `uPred`), platí to i pro stíny domu (`STIN_PRED`). Střecha s vikýřem je zjednodušená podle modelu města. Obě poloviny mají vlastní mapu stínů, protože se liší. Po změně úrovní nebo sloupů uprav i `PRED`.
- Starou fasádu staví `starafasada.js` podle pasportu, barvu a zatekliny kreslí do plátna, zrno omítky a povrchy předprostoru jsou z `modely/textury_pred`. Ve stavu Dnes shader `PRED` vyřadí i nové průčelí před domem a na zahradě. Otvory `OTVORY` z téhož souboru používá i `stavba.js` pro desky zateplení.
- Předprostor staví `predek.js`: `dnes` je dnešní stav, `hrube` štěrk a zemina během stavby, `ZIDKY` rozměry nových zídek pro `stavba.js`. Uniform `uPred` má tři úrovně: 1 skryje celý nový stav, 0,4 jen nový předprostor, 0 nic. Co do předprostoru patří, určuje funkce `predek` v `PRED`. Rostliny před domem podle stejného uniformu skrývá `zahony.js`.
- Přehrání dne posouvá posuvník hodin a na konci vrátí původní čas. Průlet jede po bodech `TRASA`, video se nahrává přímo v prohlížeči.
- Odkaz: `#pohled=x,y,z,cíl x,y,z,chůze,objektiv,datum,hodina`. Po otevření se z adresy odstraní.

## Osvětlení, řez po patrech a barvy fasády
- Osvětlení: `vypinace.js`. Na zdech vypínače nejsou. Svítidla se najdou v modelu interiéru rozdělením materiálů `int_svetlo`, `int_stinidlo` a jejich hlavních variant `_h` na souvislé kusy (`L`). Každá místnost má dvě skupiny, hlavní světlo a náladové lampy, obě se dají stmívat (`m.s`, bez hodnoty se řídí denní dobou). Jsou to jen skupiny v chytré domácnosti, elektřina je zapojená běžně. Kliknutí na lampu přepne její skupinu, klávesa L nebo nabídka Osvětlení celou místnost, patro nebo dům. Scény jsou v `SCENY`, Večerní pohoda má jen lampy na 28 %.
- Světlo skupin je v `svetlo.bin` spočítané pro celý dům, místnosti ho zeslabují maskou `uVy` ve stejné mřížce. Schodiště bez vlastního svítidla (vstup, 3. NP) sdílí nastavení s patrem nad sebou, odkud na něj lampy svítí. Zhasnutá místnost dostane trochu světla dveřmi ze sousední.
- Návrh svítidel je v `zdroje/interier/lampy.py`: typ, místo, světelný tok a skupina. `svetlo.py` z něj spočítá osvětlenost místností do `modely/osvetleni.json`, texty a přehled skládá `osvetleni.js`. Osvětlenost je orientační, ne posudek podle normy.
- Vánoční stromeček: `stromecek.js` ho vyrobí až při prvním zapnutí. Stojí místo stojací lampy (uzel `lv0~`), svítí ve stejné skupině a volba se zapíše s výchozím výběrem.
- Řez: `rez.js` nastaví `uRez`, shadery domu (`PRED`) i interiéru nad touto výškou nic nekreslí, stíny zůstávají jako u celého domu. Řezané zdivo je maska `modely/rez.png`, po změně stěn ji přepočítej (`zdroje/interier/rez.mjs` a `rez.py`).
- Fasáda: `fasada.js` mění barvu omítky, říms a plechu v shaderu, cihla a plech na nástavbě se kreslí podle polohy. Volba se zapíše s výchozím výběrem. Porovnání používá stejnou čáru jako Dnes a nástavba.
- Společné schodiště: `schodiste.js`. Stupně, podesty a soklíky mají materiál `int_schod`, povrch se mění v shaderu. Textury bere z bytu přes `mapa()` v `kuchyn.js`, terrazzo a žulu kreslí `kamen()` do plátna, nic navíc se nestahuje. Kartu otevře Konfigurátor → Společné schodiště, volba se zapíše s výchozím výběrem. Nové odstíny terrazza se přidávají na konec `POVRCHY` a jejich kresba do `KAMEN`. Barva obložení (`OBLOZENI`, materiál `int_oblozeni`) se pamatuje v `jug115_oblozeni`.
- Obložení stěn na společném schodišti staví `zdroje/interier/oblozeni.py` podle stěn a ramen, která si `schody.py` uloží do `RAMENA`. Hlavní rozvaděč na vstupní podestě, zrcadlo v hale 3. NP s rozvaděčem bytu a podlahovky a iPad mini ve zdi staví `zdroje/interier/rozvadece.py`; výklenky do zdí vyřezává `vyrez()`. Klepnutí na iPad řeší `IPAD` v `index.html`. Hloubka výklenků 12 cm je předpoklad, musí ji potvrdit statik.
- Kuchyň: `kuchyn.js`. Každá plocha má v interiéru vlastní materiál `int_kuchyn_` a písmeno: `d` spodní skříňky, `h` horní a vysoké, `o` ostrůvek, `p` deska linky, `q` deska ostrůvku, `z` obklad, `s` dřez, `b` baterie, `k` sedáky a `n` nohy barových židlí. Rozděluje je `deleni` v `detaily.py`. Barva a vzor se mění v shaderu, vzory dřeva a kamene se berou z textur interiéru a kladou se podle polohy v metrech, mramor a žulu kreslí modul. Pravé tlačítko obsluhuje `kuPrav` v `index.html`: funguje v domě a v řezu po patrech, na telefonu podržením prstu na místě (550 ms). Volba se pamatuje v prohlížeči.

## Instalace a provoz bez připojení
- `sw.js` drží v paměti soubory s otiskem v adrese. Stránka a hlášení se berou vždy ze sítě, takže nová verze se projeví hned. Bez připojení funguje to, co už se jednou načetlo. Při místním zkoušení se zapne jen s `?sw=1`.

## Vytápění
- Návrh počítá `zdroje/scripts/topeni.py` do `modely/topeni.json`, zásady a čísla jsou v [TOPENI.md](TOPENI.md). `topeni.js` kreslí díly dvakrát (normálně a slabě přes zdi) a skládá okna nabídky Topení. Data se stáhnou až při prvním zapnutí nebo otevření okna.
- Jen topení: `topSam()` přepne kameru na vrstvu 6 stejně jako Jen konstrukce, navíc ukáže půdorysy místností. Oba pohledy se navzájem vypínají.
- Skutečný kotel, zásobník, rozdělovač a nádoby jsou v interiéru, staví je `zdroje/interier/kotelna.py`. Polohy musí souhlasit s `topeni.py`.

## Stěhování nábytku
- Cesty počítá `zdroje/scripts/stehovani/` z hotového modelu interiéru (`i0.glb`): stavba, zábradlí a zárubně zůstanou, křídla dveří v bytě jsou vysazená a nábytek je pryč. V oknech jsou zarážky, aby se předmět nevykláněl ven.
- Předmět je kvádr, zvětšený na každé straně o vůli. Cestu hledají dva stromy náhodných poloh, které rostou proti sobě (RRT), po etapách: vchod, 1. NP, 2. NP, byt, pokoj. Nalezená cesta se zkrátí a zkontroluje po centimetru.
- Postup: `python3 prekazky.py <složka interiéru>`, potom pro každý řádek z `predmety.txt` `python3 studie.py KLÍČ "(rozměry)" CÍL VŮLE SEKUND` s vůlí 0.01, 0.03 a 0.05, nakonec `python3 sloz.py ../../../modely/stehovani.json`. Po změně schodiště, dveří nebo zábradlí se musí spočítat znovu.
- Nenalezená cesta není důkaz, že předmět neprojde. U cest s malou vůlí rozhodne přeměření po stavbě.
- `stehovani.js` kreslí krabici a lištu s přehráváním, stáhne se až při zapnutí. Řez domem jede plynule s krabicí (`REZ.plynule`), nábytek bytu schová uniforma `uPraz` v materiálech interiéru (`INT.prazdny`), stavební povrchy jsou vyjmenované v `STAVBA`.

## Klimatizace
- Postup výpočtu, výsledky a nejistoty jsou v [KLIMATIZACE.md](KLIMATIZACE.md). `klima.js` z `modely/klima.json` kreslí teploty 1,1 m nad podlahou, dráhy vzduchu a jednotky, a skládá okna nabídky.
- Patro se ukazuje přes řez (`rezUkaz`). `kliStav()` se volá po každé změně řezu, vypne popisky řezu a dá místo nich teploty. Bez řezu je vidět „Zvenku“ (venkovní jednotky) nebo proudění při chůzi bytem.
- Byt č. 1 se kreslí z výpočtu bytu č. 2 o patro níž. Když se změní příčky, dveře nebo velký nábytek, výpočet proudění se musí pustit znovu, trvá asi hodinu a půl.

## Nádrž na dešťovku
- Počítá ji `zdroje/scripts/destovka.py` do `modely/destovka.json` (denní bilance 40 simulovaných let a trasy), zásady a ceny jsou v [DESTOVKA.md](DESTOVKA.md). `destovka.js` kreslí díly dvakrát (normálně a slabě přes zem) a skládá okno. Revizní poklopy (`vytvorPoklopy`) jsou v zahradě vidět pořád. Ceny jsou napsané přímo v `destovka.js`.
- Když se pohne zahradní sloup, uprav v `destovka.py` i `SVOD`.
- Šachty filtru (`FIL`) a čerpadla (`SAC`) jsou v záhonu 3. Když se posunou, změň stejná místa v `zahony_prekazky.py`, spusť ho a pak znovu `destovka.py`, aby poklopy ležely na zemi.

## Nosná konstrukce
- Rozměry nosné konstrukce, zdiva a otvorů jsou jen v `nastavba.js`. Berou si je `konstrukce.js`, `stavba.js` i půdorysy ve `statika.js`, mění se proto na jednom místě.
- `konstrukce.js` kreslí nosníky, betonové panely nad 3. NP (`panely`), zdi pod nimi, štíty, sloupy, prostupy balkony, nové základy, základy opěrných zídek a uliční čáru. Barvy a popisy jsou v `DILY`.
- Skrýt dům a okolí: `konSam()` přepne kameru na vrstvu 6, ve které je jen konstrukce, světla a náznak terénu. Vrstvy nabídky se tím nemění.
- Nabídka Statická studie má obsah v `statika.js`. Aplikace je veřejná, patří tam rozměry a popis, ne síly a posudky. Přepínače dílů používají `videt()` a `ukaz()` v `konstrukce.js`, tlačítko Podrobně u dílu bere okno z `KARTA`.
- Úrovně nástavby jsou v `zdroje/scripts/vysky.py`: podlaha 3. NP +6,580, strop +9,080, podlaha 4. NP +9,440, strop +11,940, střecha +12,530. Světlá výška obou podlaží je 2,50 m. V modelu se přičítá 2,40 m.
- Skladba 3. NP zdola: dnešní strop bez mazaniny a násypu, mezera asi 6,5 cm, nosníky 40 cm, deska na plechu 10 cm, vata, anhydrit a podlaha 10 cm. Skladba 4. NP: omítka 1 cm, rezerva 4 cm, betonové panely 20 cm od zahrady k ulici, stejná podlaha 10 cm. Předběžný návrh má 3. NP na +6,600 a strop na +9,100, tedy o 2 cm výš než model. Model se kvůli tomu nepředělával. Strop 4. NP a dřevěná střecha 59 cm: podhled 7, trámy 24, záklop 2,5, izolace se spádem 25 až 8, fólie 0,5; skladba je v `statika.js`, v modelu je střecha rovná.
- Terasa 4. NP zdola: panely, spádová vrstva 0,5 až 2,5 cm, parozábrana, vakuová izolace 4,6 cm, fólie, nízké terče a dlažba 2 cm. Dlažba je v modelu 2,3 cm nad podlahou 4. NP, zvedá ji funkce `terasa` v `build_house_v6.py`. Stejné vrstvy ukazuje etapa Plochá střecha ve `stavba.js`.
- `vysky.py` posouvá původní geometrii po úsecích. `dum()` používá `build_house_v6.py`, `uvnitr()` a `bod()` interiér, `schody.py` má výšky vlastní. Po změně úrovní se musí znovu spočítat interiér, `svetlo.py`, `truhliky.py`, `fotovoltaika.py` a zkontrolovat výšky v `interier.js` (`uvnitr`), `dvere.js` (`PROSTOR`), `fotovoltaika.js` (`ST`), `konstrukce.js` a hranice domu v `index.html`.
- Šířku podle pasportu dělá `zdroje/scripts/sirka.py`: dům mezi sousedy x 0 až 8,48 m (původní model měl 8,66 m). `venku()` používá `build_house_v6.py`, `uvnitr()` a `bod()` na konci `stav.py`. Boční zdi mají uvnitř líc 0,18 a 8,30, byt ve 3. a 4. NP 0,25 a 8,23, schodiště všude 0,18. Zateplení přesahuje na obě strany o 20 cm. Okna se neposouvají, od pasportu se liší o 2 až 11 cm (nejvíc okno schodiště). Sklep zůstává beze změny.
- Betonové sloupy na zahradě (průměr 35 cm) jsou přímo v modelu domu, polohy `SLOUPY` a `SLOUP_Z` v `build_house_v6.py`. Při posunu změnit i `ZAHRADA` a `PATKY` v `nastavba.js`, překážky v `zahony_prekazky.py` a hadici u č. 117 v `zavlaha.py`.
- V `modely/oslun_zahrady.json` jsou hodiny bez stromů přenásobené poměrem slunce před zvýšením domu a po něm. Trávník ztratil do 0,1 h denně.
- Každý díl je dvakrát: normálně a průsvitně s obrácenou hloubkou, proto je vidět i skrz dům a zem. Vzdálenější díly slábnou.
- Zapíná ji `konUkaz` ve Vrstvách. Při startu je vypnutá a vytvoří se až při prvním zapnutí. V modelu domu jsou z ní jen betonové sloupy na zahradě.
- Dům v modelu už má 20 cm zateplení. V ulici sloupy nejsou, nosníky leží na zdi (zeď z −0,30 a −0,59, líc zateplení −0,50 a −0,78). Průčelí 3. NP do ulice (z −0,60 až −0,35) je u obýváku celé předsazené před dnešní zdí, nese ho příčný nosník `N9` na koncích hlavních nosníků. Při posunu průčelí posunout i ten. Uliční čára je na zatepleném líci. Statický výpočet v repozitáři není a nepatří sem.

## Postup stavby
- `stavba.js` kreslí stavbu nástavby po etapách, `postup.js` má jejich pořadí, texty, odhady délky, přestávky a kamery. Modul se stáhne až při prvním otevření z nabídky Statická studie.
- Každý díl je kvádr, prut nebo sloup s časem vzniku a případně zániku. Polohu určuje jen čas na posuvníku, přehrávat jde proto tam i zpět. Díly stejného materiálu se kreslí jedním `InstancedMesh`.
- Dnešní dům se bere ze skutečného modelu (`uPred`), dnešní střechu si modul kreslí vlastní. Při zateplení se zespodu odkrývá hotový dům (`uRezS` pro stín, `uRez` pro dům), v etapě uvnitř se použije řez 4. NP.
- `cas(etapa, podíl)` převádí místo v etapě na čas. Když se změní délka etapy (`s`), díly se posunou samy.
- Pořadí je běžný technologický postup, délky jsou odhad. Lešení, plachty, jeřáb a pažení jsou jen znázorněné, nejsou to návrhy.
- Zkosení do ulice popisují v `nastavba.js` funkce `sikma` a `vikyr` a konstanta `LOM`. Zdi pod ním jsou v `KLINY4` a v animaci se skládají z úzkých sloupců. Nosník v lomu je `N8`. Nad krokvemi je dřevovláknitá deska 6 cm (druh `dvlak`).
- Pole `kryt` u etapy v `postup.js` jsou vteřiny na jejím konci, kdy dům leží pod plachtou. Lešení má tři přidávaná patra: na začátku zdiva 3. NP, zdiva 4. NP a střechy (jen u zahrady).
- Zapnutí vypne chůzi, řezy, srovnání a studie. Lišta je v `vytvorPrehravac`, styl `#stavba` v `index.html`.

## Pravítko
- `pravitko.js` kreslí do SVG nad scénou. Bod se do 11 px přichytí k vrcholu trojúhelníku, na který se kliklo. Výšky jsou v m n. m. (0,00 domu = 242,00).

## Postava
- `modely/clovek.glb`, 175 cm. Není to podoba konkrétního člověka. Tělo, kostra, oblečení, vlasy a kůže jsou z projektu MakeHuman (CC0), postoj a barvy upravuje `zdroje/scripts/clovek.py`, zmenšuje `nastroje/clovek_min.mjs`.
- Pohyb (smyčka asi 20 s, 15 snímků za sekundu) převádí `clovek.py` ze záznamů 139_02 a 113_21 databáze CMU, volně použitelné i komerčně. Chodidla stojí pevně, kolena se dopočítají. Požadované uvedení zdroje: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- `clovek.py` umí tři postavy (`muz`, `kluk` 1,20 m, `holka` 1,08 m). Chůze, běh, poskakování a radost jsou záznamy 07_04, 08_04, 16_35, 49_02 a 79_69. Animace běží na místě a jejich rychlost je v `rychlosti` v extras scény.
- `postavy.js` postavy řídí. Muž jde po ose cesty z `modely/chuze.json` tam a zpět a občas se zastaví. Děti střídají honičku a poskakování, po třech kolech přeběhnou přes přechod na druhý trávník. Navzájem i kameře se vyhýbají. Po setmění (slunce 4° pod obzorem) a v zimě děti v zahradě nejsou, jsou ve svých pokojích ve 4. NP a od 21 hodin spí pod dekou. Kočky jsou večer vždycky doma. Místa doma jsou přímo v `postavy.js` a `kocky.js`. Když se změní trávníky nebo cesta, spusť `zdroje/scripts/chuze.py` a uprav `TRAVNIKY` a `MUSTEK`.
- Kolemjdoucí (`modely/lide/`, šest postav) vyrábí také `clovek.py` (`pan1`–`pan3`, `pani1`–`pani3`), pes `zdroje/scripts/pes.py` (stejný formát jako kočky, kreslí se 1,9krát větší).
- Provoz na ulici (`provoz.js`): trasy počítá `zdroje/scripts/provoz.py` z os ulic a chodníků města a srovná je na skutečnou dlažbu a vozovku modelu (mapa povrchů po 10 cm, překážky do 1,5 m). Auta drží pravý pruh, zpomalují v zatáčkách, drží odstup, dávají přednost na přechodech a zastaví před návštěvníkem. Chodci se vyhýbají sobě i návštěvníkovi a u přechodu počkají. Na počítači 10 chodců a 6 aut, na telefonu 3 a 2, tam je vrstva ve výchozím stavu vypnutá. Mezi 22:00 a 5:30 chodí nejvýš dva lidé, v zimě jen postavy v bundě nebo obleku. Zkouška bez celého modelu: simulace 10 minut nesmí mít žádnou srážku auta s chodcem.
- Kočky: `zdroje/scripts/kocka.py` spočítá tvar z hladce spojených těles, kosti, váhy, délku srsti a dvě zbarvení do `modely/kocka.bin` (0,2 MB). Žádný cizí model ani fotka. `kocky.js` z toho staví srst (12 vrstev do 3 m, dál méně, na mobilu bez vrstev), dopočítává nohy, aby tlapky stály na zemi, a střídá sezení, mytí, ležení, protažení, chůzi a běh. Místa, kam chodí, jsou v `MISTA`. Před člověkem uhnou.
- Mapa stínů se nepřekresluje každý snímek. Postavy do ní proto nekreslí a mají vlastní stín promítnutý na zem, který tmaví jen osluněná místa.
- Nad 60 m od zahrady se postavy nehýbou, nad 120 m se nekreslí. Při omezeném pohybu v systému stojí.

### Vítr, paprsky a částice
- `vitr.js`: společné poryvy pro květiny, trávu a listí. Posouvá až výslednou polohu na obrazovce, stíny zůstávají v klidové poloze a neblikají. Květiny mají v matici instance značku `ZNACKA`, podle které je pozná průchod pro zastínění v koutech.
- `efekty.js`, `vytvorPaprsky`: v menším rozlišení projde paprsek od kamery do 38 m a sčítá, kde je vzduch podle mapy stínů osvětlený. Výsledek se přičte v posledním průchodu. Vypíná se nad 30–55 m, při studii oslunění, ve fotorealistickém výpočtu a na nejnižších stupních rozlišení.
- **Objemová mlha** (`PAPR.objem`, materiál `MH` v `vytvorPaprsky`): paprsek do 240 m, hustotu dává 3D šum mraků hnaný větrem a výška nad zemí. V každém kroku se zeslabí obraz za mlhou a přičte světlo oblohy a slunce se stíny domu a stromů. Počítá se v polovičním rozlišení a zpět se skládá podle hloubky, aby kolem hran nebyly obrysy. Do domu nejde (`vDome`). V mlze jsou sluneční paprsky její součástí a lampy v ní mají větší záři (`NOC.sila`). Hustota: Počasí → Mlha 0,030 na metr, déšť slabý závoj, ráno do 11 hodin při nízkém slunci tenká vrstva nad zemí.
- `efekty.js`, `vytvorCastice`: pyl kolem kamery, listí z listnatých stromů do 38 m a motýli, kteří létají jen mezi rostlinami, co ten měsíc kvetou.
- Všechno řídí `fxTick()` v `index.html`. Přepínače jsou ve Vrstvách (`vitr`, `paprsky`, `castice`), u nich `fx:1` znamená, že se kvůli nim nepřekládají materiály.

### Večer a noc
- `noc.js`, `vytvorNoc`: venkovní lampy nejsou světla three.js. V posledním průchodu se z hloubky spočítá místo a sklon povrchu, z jeho barvy v nočním šeru (`AMB`, měsíc) jeho odstín a přičte se světlo nejbližších lamp: 26 na počítači, 12 na telefonu. Ve dne se nic nepočítá a materiály se nepřekládají.
- Čas: posuvník do 23:45. Ikony Ráno, Západ, Večer a Noc hledají čas podle výšky slunce, takže platí pro každé datum. `skyTexture` tmavne plynule od 6° nad obzorem do 14° pod ním, po setmění svítí měsíc ve správné poloze a fázi (`mesicPos`, přesnost asi 1°).
- Okna: `priprav` dá každé tabuli střed a náhodné číslo (atribut `aO`), podle kterého svítí nebo je tma a jaká je místnost. Místnost za sklem je vymyšlená a počítá se v shaderu, skutečný interiér v repozitáři není. Podíl rozsvícených oken klesá s hodinou (`uPodil`).
- Okna okolních domů (`detail_okna_sklo`): jeden obdélník na okno, barva vrcholu nese polohu v okně, náhodné číslo a barvu rámu. `priprav` ji převede na `aO`, rám i rozsvícenou místnost kreslí shader. Do dálky jde stejná síť `budovy_lo_okna`.
- Zahrada: sloupky u cesty, žárovky pod pergolou, světlo pod balkonem a nad garáží, oheň v ohništi. Polohy jsou v `postav`. Je to návrh, ne projekt. Vypíná se ve Vrstvách (Večerní světla a oheň).
- Světlušky v aplikaci nejsou, majitel je nechtěl.
- Vlastní svit listí, květin a postavy se v noci tlumí společnou hodnotou `uDen`.

### Úvodní kresba
`node nastroje/uvodni_kresba.mjs kresba.png` nakreslí dům (souřadnice odečtené z vizualizace pohledu z ulice, interiér se nekreslí) a `python3 nastroje/vloz_kresbu.py kresba.png` ji vloží do `index.html`. Obrázek má bílý papír a s pozadím se násobí.

## Známá omezení
- Lampy nevrhají stíny, světlo projde i tenkou stěnou v dosahu. Fotorealistický výpočet lampy, oheň ani rozsvícená okna neukazuje.
- Zkoušeno jen v automatickém prohlížeči bez grafické karty; plynulost na konkrétním počítači a mobilu ověřená není.

## Paměť na telefonu
- Prohlížeč v telefonu stránku ukončí a načte znovu, když jí dojde paměť nebo když je jeden snímek příliš náročný. V emulaci telefonu si 1.0.33 brala 2,1 GB grafické paměti, teď asi 0,45 GB. Nový obsah má zůstat pod 0,5 GB, 120 programů grafiky a 2 miliony trojúhelníků na snímek.
- Textury: `python3 zdroje/scripts/textury_tel.py` vytvoří z `modely/textury` menší sadu `modely/textury_tel` (dům a zahrada: barva do 1024 px, normály a drsnost do 512 px). **Spustit po každé změně textur nebo `lod.json`**, jinak telefon novou texturu nenajde a nechá hrubou. Okolí má na telefonu jen hrubé textury.
- Stejný soubor použitý ve víc materiálech se do grafické paměti nahraje jednou (`texSdil`, `texPust`), i na počítači.
- `poCastech` (jen telefon): programy grafiky se překládají po čtyřech, jen pro to, co se kreslí, a do stejného cíle jako skutečný snímek. Scéna se potom rozsvěcí po částech. Dřív se překládalo všechno naráz a většinou dvakrát.
- Telefon dál: podrobné stromy jen u domu a v zahradě, zjednodušené auto před domem, bez stínů v koutech, oparu, paprsků a poletujících částic (jdou zapnout ve Vrstvách), stíny 2048 px, vyhlazení 2×, nejvýš 1,2 milionu bodů. Interiér se stahuje až při chůzi.
- Po postavení stromů se uvolní pracovní pole (`casti.uvolni`). Po něm už nejde volat `casti.list` ani `casti.kmen`.
- Záhony na telefonu kreslí jen rostliny v záběru (`Z.tick` s kamerou, přepočet po otočení o 9°). Ušetřený výkon jde do podrobnějších květů.
- Pojistka: `krok('…')` ukládá do paměti prohlížeče právě prováděný krok. Když stránku ukončí prohlížeč, krok tam zůstane, příští spuštění přejde na úspornější stupeň (`USP` 1, pak 2) a po načtení ukáže, kde to skončilo. Stupeň 1 má poloviční textury domu a méně bodů, stupeň 2 kreslí jen dům, zahradu, stromy a terén. Plnou kvalitu vrátí tlačítko.
