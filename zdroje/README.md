# Zdroje modelu

Vstupní data a skripty, ze kterých se sestavují soubory ve složce `modely/`. Prohlížeč tuto složku nepotřebuje.

**Interiér je hotový v `modely/interier.glb`**, skripty k němu jsou v `interier/`. Zdroj domu tady obsahuje jen plášť, předprostor a zahradu. Původní STEP a projektová dokumentace do veřejného repozitáře nepatří.

## Co je uvnitř
| Soubor | Obsah |
|---|---|
| `house_v3.pkl.xz` | dům a zahrada ze SolidWorks převedené na trojúhelníky (mm), bez interiéru |
| `i3s/` | budovy z 3D modelu města Brna |
| `dmt.tif`, `dmp/` | terén 2019, povrch 2025 a z něj odvozené komíny a vikýře |
| `orto_near_clean.jpg`, `orto_far_clean.jpg` | ortofoto ČÚZK, jen pro odhad druhu povrchu, v modelu se nezobrazuje |
| `geodata/` | zmenšená otevřená data Brna a ČÚZK: plochy, stromy, mobiliář, výškové modely 0,25 m |
| `trees_v3.json` | stromy: pasport zeleně Brna, model povrchu, vlastní zadání |
| `ruian/`, `dl_kn/`, `parcely/`, `streetdata/` | adresy, obrysy budov, hranice parcel, chodníky |
| `garden_*.npy` | výšky a rozdělení ploch zahrady |
| `textures/` | textury (generují je `make_textures*.py`, kačírek na střeše `textura_kacirek.py`) |
| `parked_car.pkl` | jednoduché zaparkované auto |
| `model_okoli/` | dnešní dům z modelu Brna; sem se ukládají i výstupy pro SolidWorks |

## Sestavení
Všechno se spouští z této složky. Potřeba je Python 3 a Node.js.

    pip install -r requirements.txt
    npm install

    python3 scripts/build_house_v6.py
    python3 scripts/povrchy.py
    python3 scripts/okoli_zelen.py
    python3 scripts/build_v4.py . ./model_okoli ./viz
    python3 scripts/trees_real.py

    npx gltf-transform optimize viz/house_v6.glb viz/dum.glb --compress meshopt --texture-compress webp --texture-size 2048 --simplify false --palette false
    cp ../nastroje/*.mjs .
    node corten.mjs viz/dum.glb viz/dum_corten.glb
    node dedup.mjs viz/context_v4.glb viz/okoli.glb
    node lodbuild.mjs viz/okoli.glb viz/dum_corten.glb viz/vystup
    node compress.mjs viz/vystup/zaklad.glb
    node compress.mjs viz/vystup/dum_detail.glb
    node compress.mjs viz/vystup/dlazdice/*.glb

Obsah `viz/vystup` zkopíruj do `../modely/` a `viz/trees_real.json` jako `../modely/stromy.json`.

## Které skripty co dělají
| Skript | Účel |
|---|---|
| `build_v4.py` | okolí: budovy, fasády, ulice, ploty, terén. Většina oprav z hlášení je tady |
| `sousede.py` | uliční průčelí domů č. 111, 113 a 117 podle pohledů z ulice: okna, dveře, arkýř, garáž, schody, okapy. Volá ho `build_v4.py` |
| `rada.py` | zbytek řady: č. 103, 105, 107, 109, 109a a naproti 132 až 148. Tabulka `DUM` drží odměřená okna, dveře, garáže, stříšky, arkýře a barvy, `dvory()` staví předzahrádky, ploty a sjezdy. Volá ho `build_v4.py` |
| `build_house_v6.py` | dům a zahrada: materiály, trvalky, okna |
| `vysky.py` | výšky podlah 3. a 4. NP, podle nich se zvedá dům i interiér |
| `povrchy.py`, `teren.py` | rozdělení okolí na plochy a síť terénu s obrubníky |
| `okoli_zelen.py` | stromy nad 150 m, keře a kůlny z výškového modelu |
| `odhad_okoli.py`, `okna_domu.py` | barvy, okna, komíny a zídky okolních domů ze 3D záznamu majitele (FBX není v repozitáři). Napřed `DOMY=/tmp/domy.pkl python3 scripts/build_v4.py . ./model_okoli ./viz`, pak `python3 scripts/odhad_okoli.py zaznam.fbx /tmp/domy.pkl`. Spouští se jen při novém záznamu |
| `dvory.py` | použití odhadu: střechy, komíny, zídky a ručně zapsané předměty na dvorech (bazény, kůlny, auta) |
| `veci.py` | okna a římsy okolních domů, haly, mobiliář, koleje, auta |
| `geodata.py` | zmenší stažená otevřená data do `geodata/` |
| `zahony.py` | rozmístění trvalkových záhonů (potřebuje plány majitele, v repozitáři nejsou) |
| `zahony_prekazky.py` | rozestoupí rostliny kolem kládové lavičky, vodního kamene a poklopů šachet, spouští se po `zahony.py` |
| `trees_real.py` | stromy do 150 m, růst stromů po letech |
| `oslun_rust.py` | slunce na trávníku a záhonech podle roku od výsadby |
| `fotovoltaika.py` | rozmístění panelů na střeše, stín a výroba |
| `foto.py`, `foto_textury.py`, `foto_povrchy.py`, `foto_kura.py`, `foto_predek.py` | fotografické povrchy z Poly Haven (CC0), postup je v `dokumentace/DOKUMENTACE.md` |
| `stromy_textury.py` | listí a kůra stromů: `python3 scripts/stromy_textury.py ../modely` |
| `kvety_stromu.py` | jarní květy stromů do `modely/kvety.webp` |
| `lod_postavy.mjs` | jednodušší úrovně postav, zábradlí a vybavení do `modely/postavy_lod.bin` a `modely/dum_lod.bin`. Spouští se jako poslední po každé změně domu, interiéru nebo postav |
| `auta_lo.mjs` | lak vzdálenějších aut v `modely/auta_lo.glb` z podrobných aut v `modely/auta.glb`, hladký i při zjednodušení. Spouští se po změně aut |
| `../interier/gauc.py` | rozkládací gauč v pracovně 4. NP |
| `../interier/kuchyn.py` | kuchyň 3. NP: skříňky s dutinou, spotřebiče, šuplíky a jejich obsah, mixér a robot |
| `../interier/kovani.py` | kování všech dveří: kliky, rozety, zámky, štíty, kukátka, závěsy a mušle posuvných dveří |
| `../interier/skrinky.py` | skříňky s dutinou a obsahem: noční stolky, chodba, televize, koupelna a WC ve 4. NP |
| `../interier/doplnky3.py` | pračka se sušičkou, sušák, věšáková stěna, varianty konferenčního stolku |
| `../interier/koupelna.py` | koupelna 3. NP: obezdívka vany, oblouky u okna, skříňky s obsahem |
| `../interier/knihovna.py` | poklopy a přihrádky v knihovně, Nintendo Switch 2 |
| `kamera.py` | jakou část předprostoru vidí kamera z různých míst fasády; čte `viz/house_v6.glb` |
| `kamera_cely.py` | místo pro kameru Tapo C530WS, odkud je v jednom pevném záběru vidět celý prostor před domem |
| `pergola.py` | vybavení pergoly: stěny, kuchyň, stůl, dřevo, křeslo, pisoár, kůlnička, kompost, výřez pro strom; volá ho `build_house_v6.py` |
| `lavicky.py` | čtyři kopie přední kládové lavičky u ohniště a místa k sezení pro `sezeni.js`; volá ho `build_house_v6.py` a `build_v4.py` |
| `najezd.py` | světlá výška pod autem na nájezdu do garáže pro tvar v modelu a další varianty; parametr je cesta ke grafu |
| `akustika.py` | akustika obýváku: úhly reproduktorů, dozvuk a basy podle místa subwooferu; parametr je cesta ke grafu |
| `stehovani/` | studie stěhování: překážky z modelu, hledání cesty předmětu domem a složení `modely/stehovani.json`; postup je v `dokumentace/DOKUMENTACE.md` |
| `../interier/jidelna.py` | rozkládací jídelní stůl, šest židlí, prostírání a zaoblený konec ostrůvku ve 3. NP |
| `../interier/stolek.py` | toaletní stolek do L se zrcadlem, regálem, zásuvkou na fén a pufem v ložnici ve 3. NP |
| `../interier/oblozeni.py` | obložení stěn společného schodiště s rámečky, 1 m nad stupni |
| `../interier/rozvadece.py` | hlavní rozvaděč u vchodu, zrcadlo s rozvaděčem bytu a podlahovky, iPad mini ve zdi |
| `../interier/lampy.py` | stropní svítidla do místností, které je v modelu nemají |
| `../interier/lampy.py` | návrh svítidel: typy, místa, světelný tok a skupina; skládá se do interiéru a čte ho `svetlo.py`, které zapíše i `modely/osvetleni.json` |
| `../interier/pruhledy.py` | které otvory jsou vidět ze které místnosti (`mistnosti.json`) do `modely/pruhledy.json`; spustit po změně oken, příček a dveří |
| `../interier/rez.mjs`, `../interier/rez.py` | plocha stěn v řezu každým patrem do `modely/rez.png` |
| `destovka.py` | velikost nádrže na dešťovku podle srážek a potřeby závlahy, trasa svodu a potrubí do `modely/destovka.json` |
| `topeni.py` | ztráty tepla, radiátory, podlahové smyčky a trasy do `modely/topeni.json` |
| `klima_zatez.py`, `klima_proud.py`, `proudeni.c`, `klima_data.py` | tepelná zátěž bytů, proudění vzduchu a výsledky do `modely/klima.json`; `proudeni.c` se přeloží příkazem `gcc -Ofast -march=native -fopenmp proudeni.c -o proudeni -lm` |
| `provoz.py` | trasy chodců a aut do `modely/provoz.json`, volitelný parametr je název kontrolní mapy |
| `pes.py` | pes do `modely/pes.bin` |
| `clovek.py` | postavy v zahradě (`muz`, `kluk`, `holka`) a kolemjdoucí (`pan1`–`pan3`, `pani1`–`pani3`) z dat MakeHuman (CC0; data nejsou v repozitáři, stáhnou se z projektu a z npm balíčku `makehuman-data`; pohyb ze souborů `139_02`, `113_21`, `07_04`, `08_04`, `09_01`, `16_35`, `49_02` a `79_69` z github.com/una-dinosauria/cmu-mocap), pak `clovek_min.mjs` |
| `chuze.py` | výšky povrchu a osa cesty pro postavy, spouští se po domu |
| `trava_ulice.py` | plochy 3D trávy v ulici, spouští se po `build_v4.py` |
| `zakryt.py` | výšky domů v síti 0,5 m do `modely/zakryt.bin`, podle nich prohlížeč pozná, co je schované za domy. Spouští se po každém `build_v4.py` |
| `../cislo115.json` | obrysy číslic 115 z písma Gelasio SemiBold (licence SIL OFL 1.1), vysazuje je `build_house_v6.py` |
| `car_v4.py`, `parked_cars.py` | auta |
| `fetch_i3s.py`, `build_buildings.py` | stažení budov z 3D modelu Brna |
| `dsm_feat.py`, `dsm_rast.py` | komíny a vikýře z modelu povrchu |
| `step_tess.py` | převod STEP na trojúhelníky. Výstup je celý původní model, do repozitáře nepatří. |

## Co tu chybí
- Originály detailních aut (stažené modely třetích stran), hotová jsou v `modely/auta.glb`.
- Výpočet oslunění zahrady, hotový výsledek je v `modely/oslun_zahrady.json`.
