# Akustika obývacího pokoje bytu č. 3

Výpočet pro soupravu Samsung HW-Q930D: soundbar pod televizí, satelity za pohovkou (#309). Subwoofer stál původně za pohovkou, podle výpočtu se přesunul. Je to odhad na zjednodušeném modelu, ne měření. Skript je `zdroje/scripts/akustika.py`.

## Závěr
- Soundbar a satelity stojí dobře. Satelity jsou tak nízko, jak to jde: ozvučnice stojí těsně nad opěradlem pohovky, střed mají 0,90 m a horní hranu 1,0 m nad podlahou (#397). Níž by je opěradlo stínilo.
- Místnost není ozvěnová, s kobercem, závěsy, pohovkou a knihovnou je příjemně tlumená.
- **Subwoofer je v rohu za jídelním stolem u okna do ulice.** Je to stejná stěna jako u knihovny, asi o 2,5 m dál od pohovky. Na původním místě hned za pohovkou by na jejím středu kolem 44 Hz skoro nehrál a kolem 76 Hz by duněl. Druhá možnost je vedle televizní skříňky na opačné straně, než je knihovna.

## Rozmístění
Místnost má 6,0 × 6,35 × 2,5 m. Posluchač sedí uprostřed pohovky, uši má 1,06 m nad podlahou.

| Reproduktor | Vzdálenost | Úhel od osy televize | Výška | Hodnocení |
| --- | --- | --- | --- | --- |
| soundbar | 2,4 m | 0° | 0,53 m | na středu televize i pohovky |
| satelit dál od knihovny | 1,0 m | 128° | 0,90 m | o něco víc vzadu, než se doporučuje, kvůli průchodu kolem ostrůvku (#380); je blíž než druhý |
| satelit u knihovny | 1,5 m | 114° | 0,90 m | úhel dobrý |

- Pro zadní reproduktory se běžně doporučuje úhel 100 až 120°.
- Opěrák pohovky je asi 0,8 m vysoký. Spojnice horního měniče a uší vede nad ním.
- Rozdíl vzdáleností 50 cm vyrovná nastavení hlasitosti zadních reproduktorů v soundbaru.
- Strop je rovný a ve výšce 2,5 m, takže se od něj reproduktory mířené nahoru mají jak odrazit.

## Dozvuk
Vychází z ploch v modelu a běžných tabulkových hodnot pohltivosti.

| Pásmo (Hz) | 125 | 250 | 500 | 1000 | 2000 | 4000 |
| --- | --- | --- | --- | --- | --- | --- |
| dnešní zařízení (s) | 0,99 | 0,83 | 0,63 | 0,59 | 0,55 | 0,50 |
| větší koberec 3 × 4 m a dva panely 1,2 × 0,6 m (s) | 0,92 | 0,71 | 0,53 | 0,48 | 0,44 | 0,41 |

Pro film v obývacím pokoji je příjemné zhruba 0,4 až 0,6 s. Panely proto nejsou nutné. Víc než ony pomůže větší koberec mezi pohovkou a televizí.

## Hluboké tóny
![Basy podle místa subwooferu](obrazky/akustika-basy.png)

| Místo subwooferu | Rozdíl nejhlasitějšího a nejtiššího tónu 35 až 110 Hz | Nejhlubší díra |
| --- | --- | --- |
| původně: za pohovkou u knihovny | 24 dB | 44 Hz |
| **teď: roh za jídelním stolem u okna do ulice** | 13 dB | 92 Hz |
| vedle televizní skříňky, dál od knihovny | 16 dB | 43 Hz |
| za středem pohovky | 24 dB | 36 Hz |

- Místnost je skoro čtvercová. Podélné a příčné kmity (27 a 28,5 Hz, 54 a 57 Hz) se proto sčítají.
- Pořadí rohu a původního místa se nezměnilo ani při 40 výpočtech s náhodně posunutými rozměry, posluchačem a dozvukem.
- Roh vyjde celkově asi o 2 dB hlasitější, subwoofer jde ztlumit.
- Subwoofer je bezdrátový, v rohu potřebuje jen zásuvku. V modelu se vejde mezi židli a stěnu, závěs zůstává za ním. Skutečné rozměry je dobré přeměřit.

## Jak to ověřit doma
1. Subwoofer dočasně položit na pohovku a pustit hudbu s výrazným basem.
2. Obejít místnost a poslouchat u podlahy. Kde zní bas nejvyrovnaněji, tam patří subwoofer.
3. Potom v soundbaru spustit automatické přizpůsobení místnosti.

## Co výpočet nezahrnuje
- Skutečnou frekvenční charakteristiku soupravy, výrobce ji nezveřejňuje v podkladech, které byly k dispozici.
- Tvar místnosti s linkou, poddajnost stěn a stropu a otevřené dveře. Skutečné díry a špičky budou mělčí a mohou být o několik Hz jinde.
- Přenos zvuku k sousedům. Subwoofer není dobré stavět přímo na dělicí zeď, pomůže pružná podložka.
