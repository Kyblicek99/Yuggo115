# Preference a rozhodnutí

Co platí pro každou další úpravu. Nové rozhodnutí se dopíše sem, zrušené se odstraní a poznamená do seznamu změn.

## Vývoj
- Hlavní a jediná dál rozvíjená verze je ta na GitHub Pages.
- Ovládání se zkouší na stránce bez 3D modelů, s modely jen krátká závěrečná kontrola.
- Aplikace má verze od 1.0.1 (1.0.2, 1.0.3 …), poslední číslo se zvedne s každým nahráním.
- Každá změna se zapíše do `ZMENY.md`, nová preference sem.
- Aplikace je samostatná: žádné prvky Claude, bubliny chatu ani sdílení.
- Mapy Google, Street View a letecké snímky Googlu se nepoužívají jako textury.
- Repozitář je veřejný. Nepatří do něj osobní údaje ani projektová dokumentace. Interiér domu od verze 1.0.18 veřejný je.
- Zdrojové modely a skripty se ukládají do složky `zdroje/`.

## Vzhled a ovládání
- Ikony a okna ve stylu iOS.
- Na počítači je nabídka ikon stále vidět, na telefonu se vysouvá tlačítkem. Okna jsou na začátku zavřená a ve scéně nejsou zbytečné popisky.
- Hlavní nabídka jsou samostatné ikony s malými okny, stejně jako u panáčka. Žádný velký boční panel.
- Najetím na ikonu hlavní nabídky se vysunou další ikony jako podmenu, všude, kde to dává smysl. Na telefonu klepnutím.
- Interiér a sklep jsou součástí veřejného modelu a načtou se každému.
- V nabídkách se neposouvá. Okna se vejdou celá, dlouhé seznamy mají stránky.
- Vrstvy jsou ve skupinách a zapnutý stav ukazuje jen malý přepínač. Celé modré seznamy jsou nepřehledné.
- Vysvětlení barev jsou bubliny ve stejném stylu jako nabídka.
- Úvodní obrazovka: krémové pozadí, skica domu, nápis „Jugoslávská 115“ a ukazatel načítání. Skládání modelu není vidět.
- Úvodní načítání smí trvat déle, po vstupu do modelu se už nesmí nic sekat.
- Hlášení chyb patří pod ikonu broučka, ne do hlavní nabídky ani na pravé tlačítko myši.
- Brouček je vlevo dole, při nečinnosti v neutrální barvě.
- Hlášení se posílají přímo z prohlížeče, bez předávání souborů. Obsahují všechna data, která pomůžou chybu najít.
- Doplnění údajů k rostlině je hlášení. Zapracuje se pořádně: ověřený druh, navazující údaje i úprava modelu, ne jen text na kartě.
- Brouček má tři karty: kreslení tužkou, napsat, testování. Vše k řešení hlášení je na kartě testování.
- Boční menu na počítači: ikony pod sebou s názvy, stejně i jejich položky.
- Vše k chůzi patří k ikoně panáčka, ne do hlavního menu. Patří tam i místnosti uvnitř domu.
- Dole jsou vedle sebe dvě možnosti: Pohledy shora, nebo Chůze.
- Chůze zapne rovnou myš jako ve hře.
- Pravítko má vlastní tlačítko, měřit se dá kdykoliv, při chůzi i shora.
- Prohlížeč načítá jen to, co je v záběru, a používá úrovně detailu.
- Úvodní obrázek musí působit jako kresba, ne jako filtr přes render.

## Chůze
- Výchozí výška postavy 175 cm. Výchozí objektiv je 24 mm venku a 21 mm v domě, přepne se sám. Interiér ani okolí nesmí působit malé.
- Obraz při chůzi se nesmí ohýbat ani jinak deformovat, majiteli je z toho špatně. Pocit velikosti řešit jinak.
- Chodí se skutečnou rychlostí 1,5 m/s, rychleji s klávesou Shift.
- Nabídka chůze je na počítači vysunutá pořád.
- Všechny dveře, vchod i garážová vrata se otevírají levým tlačítkem. Nabídka se ukáže, když chodec přijde blíž.
- Při chůzi jde skákat.
- Klik na panáčka postaví chodce kolmo pod kameru, ne tam, kam se kamera dívá.
- Přechod do chůze a zpět je plynulý pohyb kamery dolů a nahoru.
- Pohledy v chůzi jsou rozdělené na Exteriér a Interiér. Pohled Naproti přes ulici neměnit.
- Na nábytek a lavičky se dá sednout nebo lehnout, aby byl vidět výhled.

## Model
- Superb před domem: rok 2024, hnědá barva. Auta mají vypadat jako nová.
- Obrubníky podél cest a záhonů: cortenová ocel. Zídky a jejich vršky: cihla.
- V předprostoru u plotu je trvalkový záhon, ne keře. U ulice je širší, k domu se zužuje.
- Mezi garáží a sjezdem u domu 111 je všude snížený obrubník (nájezd). Kolem lípy a lampy před domem je tráva.
- Vyvýšené plochy v zahradě jsou trvalkové záhony, kolem ohniště je mlat.
- Trvalkové záhony: podle vybraných osazovacích plánů, umístěné podle slunce a stínu, s přesným počtem a uspořádáním rostlin. Modely květin odpovídají konkrétním odrůdám.
- Klik na květinu zvýrazní okraj celého záhonu. Záhony mají počítadlo.
- Ze zahrady má být z výšky očí vidět až na její konec a květiny tam musí držet objem. Ani vzdálené rostliny se nesmí změnit v řídké čáry.
- Trávník je 3D, směs VV-3/2 (okrasná do sucha, jen jemné kostřavy): jemný, hustý, tmavší.
- Postava v zahradě je realistický člověk vysoký 175 cm. Stojí přirozeně a uvolněně, ne v krkolomné póze, a má klidovou animaci.
- Prostředí má být živé: květiny se hýbou ve větru, světlo dělá paprsky a ve vzduchu jsou částice.
- Stromy vypadají podle skutečného druhu: tvar, velikost a barva listů i kůra.
- Osazovací plány jsou jen pro osobní potřebu majitele: samotné PDF, fotky ani texty z nich do repozitáře nepatří.
- Oddálení na celé okolí musí být plynulé. Každý nový typ objektu potřebuje úroveň detailu pro dálku.
- Povrchy okolí mají být 3D modely, ne ortofoto. Detail smí růst, dokud stačí paměť; na telefonu je nižší.
- Na telefonu smí být grafika horší, hlavně nesmí spadnout. Přednost v kvalitě má dům se zahradou, ubírá se nejdřív z okolí.
- 3D záznam okolí od majitele je odhad: přebírají se z něj barvy, okna a předměty, ne samotné obrázky. Modely mají ostré vlastní materiály.
- Okna domů mají být skutečné tvary na skutečných místech, ne nakreslená textura.
- Římsy mají na všech plochách stejný materiál. Hrana střechy a komínky jsou plechové.
- Pod balkonem je oblázkové kamení.
- Květiny, stromy a objekty typu lavička má jít posunout přímo v prohlížeči.
- Bříza himálajská je vícekmenná. Bříza a třešeň se teprve budou sázet: v modelu jsou malé a skoro nestíní, záhony kolem nich počítají se sluncem.
- Obrubník mezi trávníkem a záhony je stejně vysoký jako u chodníku.
- Přes chodník vede dřevěný přechod mezi trávníky. Okraje jsou kolmo k chodníku a navzájem rovnoběžné, prkna stejně dlouhá, aby se snadno vyrobil.
- Nástavbu a balkony na zahradě nesou tři kulaté betonové sloupy, prostřední v rohu balkonů (dřívější cihlový pilíř zrušen). Jsou vidět i v běžném modelu a zábradlí balkonů na ně navazuje.
- Rozměry domu určuje pasport: mezi sousedy 8,48 m, boční zdi 18 cm.
- Pod balkonem, nad garáží a nad vchodem jsou polokulová světla, v cihlové zdi u cesty ze sklepa zapuštěná.
- Zadní hranice pozemku je šikmá.
- Zábradlí balkonu ve 4. NP je beze změny z původního modelu, nezjednodušuje se.
- Oplechování má stojaté falce i na vodorovných okrajích střechy a falce jsou celé z plechu.
- Truhlíky na věži: rostliny podle spočítaného slunce, modelované podrobně jako trvalky.
- Růst stromů jde přehrát po letech. Stromy k výsadbě: tři břízy, třešeň, švestka a muchovník Lamarckův. Dvě břízy u severního plotu se koupí vyšší, s tenkým kmenem a malou korunou.
- Fotografie a vizualizace interiéru se nikam veřejně nedávají, do modelu jdou jen vlastní textury a tvary podle nich.
- Interiér 3. a 4. NP má odpovídat vizualizacím majitele, domovní schodiště a sklep fotkám skutečného stavu. Schodiště je polotočité, u okna má podestu a kosé stupně začínají až od ní.
- Interiér nesmí být přesvětlený. Světlo má vycházet z oken a svítidel, ne být všude stejné.
- Závlaha vychází ze změřeného tlaku a průtoku a z postřikovačů, které majitel vybral. Trávník nesmí mít suchá místa. Kapková hadice je kreslená jako jeden tah, podle kterého ji jde položit.
- Grafika má být co nejvíc filmová: normálové mapy a mapy drsnosti, zastínění v koutech, měkké stíny, odrazy, prosvítání listů, paprsky a barevné ladění jako ve filmu. Každý efekt jde vypnout ve Vrstvách.
- Zahrada a dům mají být vidět i večer: světla v oknech, na terase a podél cesty, oheň v ohništi. Světlušky ne.
- Konec mapy nemá být vidět, ztrácí se v lehkém oparu. Opar nesmí působit jako smog a dům, zahrada a ulice zůstávají čisté.
- Poletující částice jsou drobné.
- Za pergolou je mlat s podrobnou texturou, ne trávník.
- Na zahradě jsou dvě britské krátkosrsté kočky, dvoubarevné lilové, a hýbou se jako postavy.
- V zahradě se postavy pohybují: muž se pomalu prochází, dvě malé děti (kluk a holčička) si hrají na jednom trávníku a pak přeběhnou na druhý.
- Číslo domu 115 je na cihle vedle vchodu, stejným písmem jako na načítací obrazovce.
- Stříšky nad vchodem a garáží jsou oplechované shora i z boků až ke zdi. Pás mezi soklovými římsami má materiál říms.
- 3D tráva je i na veřejné zeleni před domem.
- Nástavba: cihlová kvůli akustice, bez zásahu do zrekonstruovaného sklepa. Na uliční fasádu přijde 20 cm zateplení, v modelu už je. Nosné sloupy se schovají do něj a před zateplený líc nic nevystoupí. Základy bez mikropilot. Nové opěrné zídky v zahradě se neruší, jejich základy jsou 40 cm široké a 80 cm hluboké. Na zahradě ji mohou nést sloupy na okraji vyložení a balkony se jim smí přizpůsobit.
- Představa nosné konstrukce smí být veřejná, statický výpočet ne.
- Nástavba zůstane cihlová. Využít únosnost stávajících zdí, nosníky co nejmenší, betonové sloupy jsou možné, do sklepa se nezasahuje. Strop nad 2. NP zůstává, byt pod ním je opravený (zásah jen v krajním případě).
- Podlahy a stropy nástavby mají v modelu odpovídat skutečným skladbám. Světlá výška 3. a 4. NP je 2,50 m, bez dotazu ji neměnit.
- Domovní schodiště ústí do bytu ve 3. NP na původním místě, stupně navíc se řeší točením.
- Statika má vlastní nabídku s podrobnostmi.
- Za domem není souvislý betonový pás, sloupy mají samostatné patky. Základy opěrných zídek jsou všechny ve stejné rovině, 40 cm široké a 80 cm hluboké.
- Společné schodiště: leštěný prvorepublikový beton (teraco) bez hranových lišt, se sokly, designově sladěné. Zábradlí kovářská černá. U okna zábradlí nebude.
- Garážová vrata jsou až uvnitř za zdí, aby se vešla konstrukce. Výklenek před nimi má omítku říms.
- Dveře jdou v chůzi otevřít i s uvolněnou myší. Sklo oken a dveří se chová stejně, otevřené i zavřené.
- Závěsy v oknech visí rovně, okna nesmí působit zaobleně.
- V zimě má být sníh. Na podzim napadané listí na zemi a listí poletující ve vzduchu.

## Interiér
- Stěny a stropy v bytech: sádrová omítka a Primalex Plus, hladké a bez fleků.
- Kovy v koupelně jsou broušený bronz s odlesky.
- Vnitřní parapety z masivu, venkovní z materiálu římsy.
- Zrcadla mají zrcadlit.
- Skříně jsou IKEA PAX, jdou otevřít a uvnitř je oblečení.
- Kuchyň má troubu, baterii nad dřezem a varnou desku v ostrůvku.
- Voda jde pustit a umyvadlo, dřez i vana napustit. Žehlicí prkno je vyjížděcí.
- Sklep a společné schodiště: stěny jemný štuk a Primalex Plus.
- Garáž a sklep: dlažba v tmavě hnědém dekoru dubu, obklad středně šedý beton 2 : 1.
- Nástavba: podlaha světlý dub kladený do rybiny. Parapety a dveře světlý dub, stoly teplejší dřevo s výraznou kresbou.
- Koupelny: lesklý ručně glazovaný obklad kladený svisle na sebe, krémový a zelený.
- Vzory materiálů od majitele slouží jen jako předloha, do veřejné aplikace nepatří.
- U vany není zástěna, sprcha ani parapet, jen vanová baterie s ruční sprškou. Všechno kolem vany je obložené.
