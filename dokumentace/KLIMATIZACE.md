# Klimatizace bytů č. 1, 2 a 3

Studie, ne projekt. V aplikaci je v nabídce Klimatizace. Výkony, hluk a umístění musí potvrdit projektant nebo dodavatel.

## Doporučení
| Byt | Vnitřní jednotky | Venkovní jednotka |
| --- | --- | --- |
| č. 3 (3. a 4. NP) | nástěnná v obývacím pokoji asi 3,5 kW (už je v modelu), malé nástěnné asi 1,5 až 2 kW v pracovně, v obou pokojích ve 4. NP a v ložnici ve 3. NP | plochá střecha u šachty, asi 8 až 9 kW s pěti výstupy, nebo dvě menší |
| č. 2 | nástěnná asi 3,5 kW v obývacím pokoji, později případně dvě malé v ložnicích | balkon ve 2. NP u č. 113 |
| č. 1 | stejně jako č. 2 | kačírek v zahradě |

- Malé nástěnné jednotky do bytu č. 3 vybral majitel (29. 12. 2026). Druhá možnost byla kanálová jednotka ve skříních.
- Stropy zůstávají 2,50 m. Kanálovou jednotku ve sníženém stropu chodby majitel zamítl (28. 12. 2026).
- Vyhláška č. 146/2024 Sb. v § 38 chce nejmenší světlou výšku 2,5 m u obytných místností, pro chodbu v bytě číslo neuvádí. Snížená chodba by tedy sama o sobě kolaudaci nebránila, zvolené řešení ale žádnou výjimku ani výklad nepotřebuje.
- Jedna nástěnná jednotka navíc vychladí jen místnost, ve které visí.
- Jednotka ve skříních: přihrádka je vysoká asi 37 cm a hluboká asi 58 cm. Nízké kanálové jednotky mají výšku 19 až 20 cm, hloubka musí být nejvýš asi 46 až 50 cm, vyrábějí se.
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
| ve skříních a v pracovně | 24,8 | 24,6 | 23,9 | 23,9 | 23,8 |
| malé nástěnné v každém pokoji (zvolené) | 25,0 | 24,9 | 23,9 | 24,8 | 24,6 |
| malé nástěnné v každém pokoji, zavřené dveře | 25,2 | 25,3 | 23,8 | 24,8 | 24,5 |

## Byt č. 2 (č. 1 má stejný půdorys)
| Jednotka | obývací pokoj | pokoj do zahrady | ložnice do ulice |
| --- | --- | --- | --- |
| nástěnná na stěně u chodby | 24,5 | 27,5 | 27,4 |
| nástěnná na stěně u č. 113 | 24,7 | 27,9 | 27,5 |
| nástěnná v každé místnosti | 24,5 | 23,9 | 23,6 |

Se zavřenými dveřmi a jednou jednotkou v obývacím pokoji vyjde v ložnicích asi 32 °C, s vlastními jednotkami zůstanou na nastavené teplotě.

## Jak se to počítá
1. `klima_zatez.py`: místnosti jako dva uzly (vzduch a zdivo), slunce okny, lidé a spotřebiče, vedení stěnami, výměna vzduchu dveřmi a schodištěm podle rozdílu teplot. Krok jedna minuta.
2. `klima_proud.py` a `proudeni.c`: proudění vzduchu v krychlích 10 cm s nábytkem z modelu, se vztlakem a turbulencí. Teploty stěn a zisky bere z prvního výpočtu v 18 h. Počítá 5,5 minuty, ukládá průměr posledních dvou minut.
3. `klima_data.py`: `modely/klima.json` s teplotami 1,1 m nad podlahou, průměry místností a dráhami vzduchu.

Místnosti za zavřenými dveřmi bez výústě se za tu dobu neustálí, proto mají teplotu z prvního výpočtu.

## Čím si výpočet jistý není
- Varianta se zavřenými dveřmi počítá s volným otvorem dole ve dveřích (kvůli mřížce výpočtu asi 15 cm vysokým). Každá místnost má vlastní jednotku, na výsledek v ní to má malý vliv. Jednotka ve skříních by naopak potřebovala mřížky ve dveřích, u ložnice asi 400 cm² volné plochy, u pokojů asi 200 cm².
- Výkony a průtoky jednotek jsou předpoklad (nástěnná 560 až 660 m³/h, ve skříních 700 m³/h, malé 400 až 450 m³/h).
- Skladby zdí a oken jsou odhad podle modelu. Rozdíl jednoho až dvou stupňů proti skutečnosti je běžný.
- Vlhkost, lidé v místnosti ani přesný tvar výústek v proudění nejsou.
- Hluk venkovních jednotek počítaný není. V noci smí být u oken sousedů nejvýš 40 dB.

## Co ověřit
Hlukový posudek, souhlas spoluvlastníků a stavebního úřadu, místa jednotek proti postelím, prostupy střechou a drážky, odvod vody z jednotek a jištění.
