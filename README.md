# Jugoslávská 115 – 3D model okolí

Interaktivní 3D prohlížeč nástavby domu Jugoslávská 671/115 (Brno-Černá Pole) v okolní zástavbě.

Stránka: https://kyblicek99.github.io/Yuggo115/ (v adrese záleží na velkém Y)

## Spuštění na GitHub Pages
1. Nahraj obsah této složky do repozitáře na GitHubu.
2. V repozitáři otevři **Settings → Pages**.
3. V části **Build and deployment** zvol **Source: Deploy from a branch**, větev `main`, složku `/ (root)` a ulož.
4. Za 1–2 minuty bude stránka na adrese `https://<uživatel>.github.io/<repozitář>/`.

## Spuštění lokálně
Prohlížeč neumí načíst modely ze souboru otevřeného dvojklikem. Ve složce spusť:

    python3 -m http.server 8000

a otevři http://localhost:8000.

## Obsah
| Soubor | Co obsahuje |
|---|---|
| `index.html` | celý prohlížeč (three.js 0.170 z CDN jsDelivr) |
| `modely/zaklad.glb` | celé okolí a dům v hrubé verzi s malými texturami – načte se jako první |
| `modely/dum_detail.glb` | dům s nástavbou v plném detailu |
| `modely/dlazdice/*.glb` | detail okolí po dlaždicích 50 × 50 m (terén, ulice, budovy, ploty, keře) |
| `modely/textury/*.webp` | textury v plném rozlišení |
| `modely/povrchy.webp` | fotografický reliéf a kresba pro materiály bez vlastní textury |
| `modely/textury_pred/*.webp` | povrchy dnešního předprostoru a staré fasády, načtou se až se srovnáním nebo postupem stavby |
| `modely/lod.json` | seznam dlaždic s jejich rozsahem a seznam textur k materiálům |
| `modely/auta_min.glb`, `modely/auta_lo.glb`, `modely/auta.glb` | auta pro dálku, střední vzdálenost a zblízka |
| `modely/stromy.json` | stromy podle pasportu zeleně Brna (stromy se generují v prohlížeči) |
| `modely/oslun_zahrady.json` | předpočítané oslunění zahrady |
| `modely/zelen_dal.json`, `modely/auta_dal.json` | vzdálené stromy a keře, auta v okolních ulicích |
| `modely/objekty.json` | předměty, které jde v prohlížeči posunout |
| `modely/zahony.json` | rozmístění rostlin v trvalkových záhonech |
| `modely/truhliky.json` | rostliny v okenních truhlících a slunce na nich |
| `modely/interier.glb` | interiér a sklep |
| `modely/osvetleni.json` | spočítaná osvětlenost a svítidla v místnostech |
| `modely/pruhledy.json` | okna a dveře viditelné z jednotlivých místností, podle nich se uvnitř kreslí okolí |
| `modely/svetlo.bin`, `modely/stiny.bin` | spočítané světlo uvnitř domu a jemné stíny ve 3. a 4. NP |
| `modely/listi.webp`, `modely/kura.webp`, `modely/kvety.webp` | listí, kůra a jarní květy stromů podle druhů |
| `modely/clovek.glb`, `kluk.glb`, `holka.glb` | muž 175 cm, chlapec a holčička s animacemi (z dat MakeHuman, licence CC0; pohyb mocap.cs.cmu.edu) |
| `modely/chuze.json`, `modely/trava_ulice.bin` | kudy postavy chodí; plochy 3D trávy v ulici |
| `modely/zavlaha.json` | návrh závlahy |
| `menu.js` | podmenu ikon, okna a stránkování |
| `zavlaha.js` | zobrazení návrhu závlahy |
| `nastavba.js` | společné rozměry nosné konstrukce a zdiva nástavby |
| `konstrukce.js` | představa nosné konstrukce nástavby |
| `postup.js`, `stavba.js` | postup stavby nástavby krok za krokem: etapy a jejich kreslení |
| `statika.js` | okna nabídky Statická studie: nosníky a panely, sloupy a základy, zdivo, skladby všech konstrukcí, postup stavby, co ověřit |
| `pohled.js` | srovnání dnešního domu s nástavbou, přehrání dne, průlet i do videa, odkaz na přesný pohled |
| `starafasada.js` | dnešní průčelí se starou fasádou pro srovnání a pro začátek stavby |
| `predek.js` | dnešní předprostor, štěrk během stavby a rozměry nových opěrných zídek |
| `sw.js`, `aplikace.webmanifest`, `ikony/` | instalace na plochu, rychlejší druhé otevření a provoz bez připojení |
| `destovka.js`, `modely/destovka.json` | návrh nádrže na dešťovku a ceny závlahy, popis v [DESTOVKA.md](dokumentace/DESTOVKA.md) |
| `pruhledy.js` | uvnitř domu kreslí okolí jen skrz okna a z domu jen potřebná patra |
| `osvetleni.js`, `stromecek.js` | přehled návrhu osvětlení (svítidla, osvětlenost, scény), vánoční stromeček místo lampy v obýváku |
| `vypinace.js`, `rez.js`, `fasada.js` | rozsvěcení a scény po místnostech, kliknutí na lampu, řez po patrech, barvy a materiál fasády |
| `parkovani.js` | vlastní auto přeparkuje ze stání před garáž nebo do garáže |
| `kuchyn.js` | barvy a materiály kuchyně po plochách (pravé tlačítko na kuchyni) |
| `schodiste.js` | povrchy společného schodiště a barva obložení stěn (pravé tlačítko na schodech nebo na obložení) |
| `topeni.js`, `modely/topeni.json` | návrh vytápění celého domu a okna nabídky Topení, popis v [TOPENI.md](dokumentace/TOPENI.md) |
| `klima.js`, `modely/klima.json` | studie klimatizace bytů: teploty, proudění vzduchu a okna nabídky Klimatizace, popis v [KLIMATIZACE.md](dokumentace/KLIMATIZACE.md) |
| `stehovani.js`, `stehovani.texty.js`, `modely/stehovani.json` | studie stěhování: které předměty projdou od vchodu do bytu č. 3 a po jaké cestě |
| `grafika.js` | obloha s mraky, měkké stíny, odrazy, prosvítání listů, povrchy, expozice, záře, rozmazání pohybu a filmové barvy |
| `mraky.js` | objemové mraky, které plují po větru |
| `interier.js` | interiér: světlo uvnitř, pohledy |
| `dvere.js` | otevírání dveří, vrat, skříní, šuplíků a spotřebičů, žehlicího prkna a sušáku |
| `pocasi.js` | déšť a bouřka: kapky, dopady, blesky |
| `zvuky.js` | zvuky okolí skládané v prohlížeči: vítr, déšť, hrom, ptáci, cvrčci, oheň |
| `vykon.js`, `modely/postavy_lod.bin`, `modely/dum_lod.bin` | úspory při kreslení a jednodušší úrovně postav, koček, zábradlí a vybavení |
| `sezona.js` | roční období: sníh, podzimní barvy, spadané a poletující listí |
| `sezeni.js` | sezení a ležení na nábytku a lavičkách při chůzi |
| `panacek.js` | panáček tažený za krk z tlačítka Chůze |
| `telo.js` | vlastní tělo při chůzi, běhu, přikrčení, sezení a ležení |
| `tv.js` | televize v obývacím pokoji |
| `kamera.js` | pohled z kamery před domem s datem a časem |
| `kulna.js` | posuvná vrata kůlničky pod pergolou |
| `kamen.js` | vodní kámen v záhonu u ohniště |
| `voda.js` | tekoucí voda, napouštění a vypouštění umyvadel, dřezu a vany |
| `travnik.js` | 3D trávník |
| `postavy.js` | postavy v zahradě: chůze, hra, vyhýbání a stíny |
| `kocky.js`, `modely/kocka.bin` | dvě britské kočky: srst, pohyb a chování |
| `provoz.js`, `modely/provoz.json`, `modely/lide/`, `modely/pes.bin` | život na ulici: chodci, pán se psem na vodítku a projíždějící auta (vrstva Lidé a auta) |
| `vitr.js` | vítr pro květiny, trávu a listí |
| `efekty.js` | sluneční paprsky, pyl, padající listí a motýli |
| `noc.js` | večerní světla, rozsvícená okna, oheň, hvězdy a měsíc |
| `zahony.js`, `rostliny3d.js` | vykreslení záhonů a modely jednotlivých druhů |
| `hlaseni.json` | dosavadní hlášení chyb |
| `dokumentace/` | [dokumentace](dokumentace/DOKUMENTACE.md), [seznam změn](dokumentace/ZMENY.md), [preference](dokumentace/PREFERENCE.md), [plán dalších funkcí](dokumentace/ROADMAPA.md) |
| `zdroje/` | [vstupní data a skripty](zdroje/README.md), ze kterých se model sestavuje |
| `nastroje/` | skripty, kterými se z původních modelů vyrábí dlaždice a úrovně detailu |

## Jak se model načítá
1. Úvodní obrazovka zmizí, až je načtený dům, okolí do 110 m v detailu (na telefonu jen to, co je v záběru), textury
   a detailní auta, a až je scéna připravená na grafické kartě. Na detaily čeká nejvýš 60 s, zbytek se dočte potom.
2. Potom prohlížeč čtyřikrát za vteřinu zjistí, které dlaždice jsou v záběru do 120 m nebo blíž než 110 m (telefon 30 m),
   a dočte jejich detail. Textury v plném rozlišení se dočítají jen pro materiály, které jsou v záběru do 70 m.
3. Co se 2 minuty nepoužije (na telefonu 20 s), prohlížeč z paměti uvolní a vrátí hrubou verzi.
4. Stromy mají tři úrovně (detail do 75 m, na telefonu do 30 m a jen u domu a v zahradě, zjednodušená koruna, z dálky jen listí), zaparkovaná auta
   se kreslí v detailu jen do 14 m od kamery, Superb před domem do 45 m. Telefon má auta jen zjednodušená.
5. Studie oslunění a výpočet světla si před spuštěním dočtou celou scénu v detailu.
6. Kamera při otáčení nesjede pod terén ani do budov (kontrola paprskem nahoru a dolů, se zrychlujícím indexem BVH).

## Rostliny
Kliknutím na strom se ukáže druh, výška, koruna a zdroj údaje (pasport zeleně Brna, tvoje zadání, nebo jen digitální model povrchu – pak druh není určený).
Kliknutím na záhon, truhlík nebo živý plot se ukáže, co tam je; konkrétní druhy trvalek zatím zadané nejsou.
Na kartě je tlačítko **Upravit / doplnit** (název, latinský název, výška, šířka, poznámka). **Odeslat** z toho udělá hlášení,
stejné jako z broučka: přijde do Issues i se snímkem a současnými údaji rostliny. Podle něj se pak upraví data i samotný model.
Do té doby je doplnění vidět na kartě v tvém prohlížeči se stavem „čeká na zapracování“. Hlášení je v seznamu na kartě Testování.

## Nabídka
Dole vpravo se volí Z výšky, nebo Chůze. Co zrovna platí, stojí úplně vpravo, druhá bublinka vlevo vedle. Nad nimi jsou vpravo bublinky nabídek: Z výšky má Pohledy a Řez a průlet, Chůze má Exteriér a Interiér. Podmenu z nich vyjede doleva jako jedna bublina s podnadpisy. Dole vlevo je brouček pro hlášení, pravítko a reproduktor, který zapne zvuky okolí.
Na počítači je hlavní nabídka vpravo nahoře stále vidět, na telefonu ji vysune tlačítko. Je v ní: denní doba, roční období, počasí, osvětlení, konfigurátor, studie oslunění, zahrada, fotovoltaika, statická studie, topení, klimatizace, vrstvy a o modelu.
V Osvětlení se volí scéna pro dům, patro nebo místnost, pod Návrhem svítidel je přehled. V chůzi přepíná místnost klávesa L.
V Konfigurátoru je všechno, co jde v domě přebarvit nebo vyměnit: fasáda, povrch a obložení společného schodiště, kuchyň, konferenční stolek, jídelní stůl, gauč na spaní a lampa nebo vánoční stromeček u televize. Tlačítkem „Uložit výběr jako výchozí“ si prohlížeč výběr zapamatuje pro příště. Zpátky vede „Vrátit uložený výchozí výběr“ a „Vrátit původní podobu domu“. Počítač a telefon si výběr pamatují každý zvlášť.
Nastavení výšky a výhledu a myš jako ve hře jsou ikonky ve stejné bublině jako Chůze. Exteriér a Interiér zůstávají nad ní vždy vpravo. Kde stojí auto, se volí v Konfigurátoru.
Studie a návrhy mají jeden hlavní vypínač. Když je studie zapnutá, objeví se u něj dvě ikonky: posuvníky otevřou úpravy (díly, varianty, okolí), „i“ podrobnosti.
Když na položku najedeš myší (na telefonu klepneš), vysunou se z ní další. Vrstvy jsou ve čtyřech skupinách s přepínači. Kliknutím zůstanou otevřené. Okna mají jen věci, které ikonou nejdou, a vejdou se celá na obrazovku; delší obsah se listuje po stránkách.
Vysvětlení barev jsou bubliny vlevo nahoře, podrobnosti se ukážou najetím nebo klepnutím. Tečka u položky znamená, že je její výsledek zobrazený ve scéně.

## Roční období
Vybírá se v nabídce Roční období tlačítky Jaro, Léto, Podzim a Zima, vlastní datum je v Denní době. Od prosince do února leží všude sníh a sněží, stromy jsou holé, jen jehličnany zůstávají zelené. Od poloviny září listí postupně žloutne a červená, v říjnu a listopadu padá, leží na zemi a poletuje ve vzduchu. Na jaře kvetou cibuloviny i stromy a mladé listí je světlejší. Sníh a listí jde vypnout ve Vrstvách.

Déšť a bouřka mají vlastní nabídku Počasí. Dlažba a cesty ztmavnou, dělají se kaluže a po dešti pomalu oschnou. Zvuky okolí pustí reproduktor vlevo dole.

## Uvnitř domu
Interiér a sklep se načtou samy chvíli po hlavním modelu. Položka Interiér v nabídce chůze přenese do jednotlivých místností a na schodiště, po schodech se dá projít celým domem.
Dveře, vchod i garážová vrata se při chůzi otevírají: přijdi blíž a klikni levým tlačítkem (na telefonu klepni, na klávesnici E). Dveře, které se otevřou, mají po obvodu jemnou bílou záři. Přes zavřené dveře se nedá na nic klikat. Všechny najednou jde otevřít nebo zavřít v nabídce, i při pohledu zvenku.
Na gauč, křesla, židle a lavičky v domě i na zahradě se dá sednout a na postele lehnout: zamiř přímo na sedák nebo lůžko a klikni. Krokem, mezerníkem nebo dalším kliknutím zase vstaneš.
Gauč v pracovně ve 4. NP se dá rozložit na spaní: při chůzi klikni dole na jeho čelo, nebo použij tlačítko v nabídce interiéru. Na rozložený se dá lehnout.

Jídelní stůl ve 3. NP se dá rozložit pro šest lidí: při chůzi klikni na stůl, nebo použij položku Jídelní stůl rozložený pro šest v nabídce interiéru. Prohlížeč si volbu pamatuje.
Světlo v místnostech je spočítané z oken a svítidel. Ve sklepě a v místnostech bez oken se svítí pořád, jinde večer.

## Trávník a závlaha
Kliknutím na trávník se ukáže jeho plocha, druh směsi, kolik má slunce a návrh závlahy. Celý návrh zapne položka Návrh závlahy v nabídce Zahrada: postřikovače s výsečemi, kapkové hadice jako souvislé tahy se směrem, potrubí a množství vody barvou. Čísla a délky jsou v [ZAVLAHA.md](dokumentace/ZAVLAHA.md), plán k vytištění v [PDF](dokumentace/zavlaha-plan.pdf).

## Růst stromů
Položka Růst stromů v nabídce Zahrada otevře posuvník 0 až 20 let od výsadby. Porostou tři břízy, třešeň, švestka, muchovník a ořech, změní se i stíny a výpočet slunce pro rostliny. Výšky jsou odhad.

## Pravítko
Má vlastní tlačítko vlevo dole vedle broučka, funguje při chůzi i v pohledech shora. Zapne ho i klávesa M. Dvě kliknutí změří vzdálenost, vodorovnou vzdálenost, převýšení a sklon. Bod se přichytí k blízkému rohu.

## Nosná konstrukce
Nabídka Statická studie ukáže předběžnou představu, jak by nástavbu nesly dnešní zdi domu, ocelové nosníky pod 3. NP, betonové panely nad 3. NP a tři sloupy na zahradě, bez zásahu do sklepa. Díly schované v domě a pod zemí prosvítají, kliknutím se ukáže popis. V úpravách přepínač Skrýt dům a okolí nechá jen konstrukci se základy a náznakem terénu, jednotlivé díly jdou vypnout. Pod ikonkou „i“ jsou rozměry nosníků, panelů, sloupů a základů, zdivo a co ověřit. Přehrát postup stavby ukáže stavbu nástavby ve 23 etapách od přípravy po kolaudaci, s posuvníkem, popisem a technologickými přestávkami. Vedle jsou skladby podlah, střechy, terasy a stěn. Není to projekt.

## Fotovoltaika
Nabídka Fotovoltaika zapne a vypne panely na střeše. V úpravách se vybírá ze tří variant s počtem panelů, výkonem v kWp a výrobou po měsících. Výroba je odhad asi ±10 %. Druhá položka Zázemí: střídač, baterie, kabely otevře řez sklepem a ukáže, kam by se vešla technika: rozvaděč fotovoltaiky, střídač, baterie, kabel do hlavního rozvaděče za vchodem, uzemnění, hlásič kouře a tlačítko STOP. Kliknutím na díl se zobrazí popis, pod ikonou i je postup a požadavky.

## Chůze
Klikni na panáčka vpravo dole: kamera sjede kolmo dolů na zem pod sebou. Když je pod ní střecha, auto nebo zeď, vybere nejbližší volné místo.
Panáčka jde i vzít za krk a přetáhnout na konkrétní místo, dopadne na kroužek pod nohama. Na počítači se rovnou zapne myš jako ve hře, Esc ji uvolní a další klik na Chůzi ji zase zapne.
Nabídka chůze má místa venku (Exteriér), místnosti v domě (Interiér) a výšku a objektiv zvlášť pro venek a dům. Chůzi ukončí tlačítko Z výšky, kamera zase vyjede nahoru.
Klávesy: W A S D, Shift běh, Ctrl přikrčení po dobu držení, C přikrčení a zase narovnání, mezerník skok, E dveře, skříně a voda, B hlášení chyby, Esc konec.

## Hlášení chyb
Okno s broučkem (i při chůzi) má tři karty: **Kreslení** (12 barev, 3 tloušťky), **Napsat** a **Testování**
se seznamem hlášení, kde se dají označit jako opravená nebo vrátit.

Tlačítko **Odeslat** pošle hlášení i se snímkem a údaji o scéně do [Issues](https://github.com/Kyblicek99/Yuggo115/issues) tohoto repozitáře.
Na každém zařízení se to jednou zapne:
1. Pod broučkem klepni na **Vytvořit klíč na GitHubu**. Název a oprávnění jsou předvyplněné.
2. U *Repository access* zvol *Only select repositories* a vyber Yuggo115. Klíč vytvoř a zkopíruj.
3. Vlož ho do okna broučka a klepni na **Zapnout**.

Klíč zůstává jen v tom prohlížeči a smí pouze zapisovat Issues. Odesílání vypneš na kartě Testování, klíč zrušíš v nastavení GitHubu.
Odeslaná hlášení jsou veřejná, stejně jako celý repozitář.