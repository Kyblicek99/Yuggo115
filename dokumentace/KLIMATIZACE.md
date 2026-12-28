# Klimatizace bytů č. 1, 2 a 3

Studie, ne projekt. V aplikaci je v nabídce Klimatizace. Výkony, hluk a umístění musí potvrdit projektant nebo dodavatel.

## Doporučení
| Byt | Vnitřní jednotky | Venkovní jednotka |
| --- | --- | --- |
| č. 3 (3. a 4. NP) | nástěnná v obývacím pokoji asi 3,5 kW (už je v modelu) a kanálová asi 5 kW ve sníženém stropu chodby ve 4. NP s výústí do pracovny, obou pokojů a s větví dolů do ložnice ve 3. NP | plochá střecha u šachty, asi 7 kW |
| č. 2 | kanálová asi 3,5 kW nad chodbou, nebo levnější nástěnná v obývacím pokoji | balkon ve 2. NP u č. 113 |
| č. 1 | stejně jako č. 2 | kačírek v zahradě |

- Jedna další jednotka ve 4. NP stačí, ale na stěně v jednom pokoji vychladí jen ten pokoj.
- Bez větve do ložnice stačí kanálová jednotka 3,5 kW, ložnice ale zůstane na 27 °C a se zavřenými dveřmi přes 30 °C.
- Venkovní žaluzie sníží zátěž asi o třetinu.

## Zátěž teplem
| | se závěsy | s venkovními žaluziemi |
| --- | --- | --- |
| Byt č. 3 | 4,4 kW | 2,9 kW |
| Byt č. 2 | 2,2 kW | 1,6 kW |
| Byt č. 1 | 2,2 kW | 1,6 kW |

- Horký den 21. července, venku 20 až 33 °C, uvnitř 24 °C, stejný den se opakuje, dokud se teploty neustálí. Nejvíc tepla je kolem 18. hodiny.
- Je to teplo bez vysoušení vzduchu, na to se přidá asi čtvrtina.
- Bez chlazení vyjde při silném nočním větrání 35 až 36 °C v bytě č. 3, se zavřenými okny přes 40 °C.

## Byt č. 3: průměrné teploty v 18 hodin
Do výšky 1,8 m, ve °C, dveře otevřené, není-li napsáno jinak. V obývacím pokoji běží vždy nástěnná jednotka.

| Jednotka | obývací pokoj | ložnice | pracovna | pokoj u schodiště | pokoj na jih |
| --- | --- | --- | --- | --- | --- |
| žádná další | 25,8 | 27,5 | 35,7 | 36,1 | 35,7 |
| nástěnná v pracovně | 25,4 | 27,1 | 24,3 | 29,4 | 29,5 |
| nástěnná v pokoji u schodiště | 25,5 | 27,1 | 28,9 | 25,2 | 29,4 |
| nástěnná na chodbě | 25,4 | 27,0 | 26,9 | 27,5 | 27,4 |
| kanálová bez ložnice | 25,3 | 26,9 | 23,3 | 23,8 | 23,7 |
| kanálová, zavřené dveře | 25,5 | 32,8 | 23,5 | 24,5 | 24,5 |
| kanálová s větví do ložnice (doporučená) | 25,0 | 23,7 | 23,4 | 23,8 | 23,6 |

## Byt č. 2 (č. 1 má stejný půdorys)
| Jednotka | obývací pokoj | pokoj do zahrady | ložnice do ulice |
| --- | --- | --- | --- |
| nástěnná na stěně u chodby | 24,5 | 27,5 | 27,4 |
| nástěnná na stěně u č. 113 | 24,7 | 27,9 | 27,5 |
| kanálová nad chodbou | 24,8 | 23,8 | 22,8 |

Se zavřenými dveřmi a nástěnnou jednotkou vyjde v ložnicích asi 32 °C, s kanálovou zůstanou na nastavené teplotě.

## Jak se to počítá
1. `klima_zatez.py`: místnosti jako dva uzly (vzduch a zdivo), slunce okny, lidé a spotřebiče, vedení stěnami, výměna vzduchu dveřmi a schodištěm podle rozdílu teplot. Krok jedna minuta.
2. `klima_proud.py` a `proudeni.c`: proudění vzduchu v krychlích 10 cm s nábytkem z modelu, se vztlakem a turbulencí. Teploty stěn a zisky bere z prvního výpočtu v 18 h. Počítá 5,5 minuty, ukládá průměr posledních dvou minut.
3. `klima_data.py`: `modely/klima.json` s teplotami 1,1 m nad podlahou, průměry místností a dráhami vzduchu.

Místnosti za zavřenými dveřmi bez výústě se za tu dobu neustálí, proto mají teplotu z prvního výpočtu.

## Čím si výpočet jistý není
- Výkony a průtoky jednotek jsou předpoklad (nástěnná 560 až 660 m³/h, kanálová 560 až 750 m³/h).
- Skladby zdí a oken jsou odhad podle modelu. Rozdíl jednoho až dvou stupňů proti skutečnosti je běžný.
- Vlhkost, lidé v místnosti ani přesný tvar výústek v proudění nejsou.
- Hluk venkovních jednotek počítaný není. V noci smí být u oken sousedů nejvýš 40 dB.

## Co ověřit
Hlukový posudek, souhlas spoluvlastníků a stavebního úřadu, místo nad podhledem chodby ve 4. NP (světlík, nosníky, přístup k jednotce), prostupy příčkami a stropem, odvod vody z jednotek a jištění.
