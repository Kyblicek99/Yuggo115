// Studie stěhování: seznam předmětů do nabídky a stránky oken. Výsledky cest jsou v modely/stehovani.json.
export const PREDMETY=[
 ['Do 3. NP',[['tv75','Televize 75″ v krabici','Televize 75″'],['tv85','Televize 85″ v krabici','Televize 85″'],['lednice','Lednice vysoká 203 cm','Lednice'],['pohovkadil','Díl pohovky','Díl pohovky'],['stul','Deska jídelního stolu','Deska stolu'],['ostruvek','Deska ostrůvku','Deska ostrůvku'],['celo','Čelo postele','Čelo postele'],['vana','Vana','Vana'],['pracka','Pračka','Pračka']]],
 ['Do 4. NP',[['pax','Skříň PAX v balíku','PAX v balíku'],['matrace90','Matrace 90 × 200','Matrace 90']]]];
const p=h=>`<p>${h}</p>`,blok=(n,h)=>`<div><h3>${n}</h3>${h}</div>`,tab=R=>`<div class="stT">${R.map(([a,b])=>`<div><span>${a}</span><b>${b}</b></div>`).join('')}</div>`;
export const OKNA={
 stehAno:['Co projde',[
  p('<b>Většina nábytku projde hlavním schodištěm.</b> Velké kusy ale musí být rozložené. U každé položky je místo, které v nejužším bodě cesty zbývá na každé straně.')+blok('Do 3. NP',tab([['Televize 75″ v krabici','5 cm a víc'],['Lednice 60 × 65 × 203 cm','5 cm a víc'],['Deska stolu 200 × 100 cm','5 cm a víc'],['Čelo postele 185 × 130 cm','3 až 5 cm'],['Vana 170 × 75 cm','3 až 5 cm']])),
  blok('Do 3. NP, těsně',tab([['Pračka 60 × 65 × 87 cm','3 až 5 cm'],['Televize 85″ v krabici','1 až 3 cm'],['Díl pohovky 160 × 95 cm','1 až 3 cm'],['Deska ostrůvku 245 × 107 cm','1 až 3 cm']]))+blok('Do 4. NP',tab([['Skříň PAX 246 cm v balíku','5 cm a víc'],['Matrace 90 × 200 cm','5 cm a víc']]))]],
 stehNe:['Co neprojde v celku',[
  p('Pro tyhle kusy výpočet cestu nenašel:')+tab([['Pohovka 220 × 95 × 85 cm','už do 1. NP'],['Pohovka 200 × 90 × 75 cm','už do 1. NP'],['Složená skříň PAX','vcelku'],['Tuhá matrace 180 × 200 cm','vcelku'],["Deska ostrůvku 260 × 105 cm","do bytu"]])+p('Není to důkaz, že to nejde. Zkušení stěhováci někdy kus protočí i tam, kde výpočet skončil.'),
  blok('Jak to vyřešit',p('<b>Pohovka:</b> vybrat rozkládací na díly nejvýš 160 cm dlouhé.')+p('<b>Skříň PAX:</b> nosit v balících a složit až v pokoji.')+p('<b>Matrace:</b> dvě po 90 cm, nebo srolovaná z výroby.')+p('<b>Deska ostrůvku:</b> nejvýš asi 245 cm, tolik má v modelu. Delší ze dvou kusů. Kámen silný 5 cm by vážil kolem 350 kg, po schodech tedy jen dřevo nebo tenká deska.')),
  blok('Přes balkon',p('Co se nevejde na schody, může jít stěhovacím výtahem z ulice. Dveře na balkon ve 4. NP mají křídlo 81 × 220 cm. Nejlevnější je to udělat ještě při stavbě, dokud stojí lešení a jeřáb.'))]],
 stehJak:['Jak předměty nést',[
  p('Nejužší místa jsou zatáčky schodiště a vchod do bytu.')+tab([['Ramena schodiště','90 až 100 cm'],['Vchod do bytu','80 × 200 cm'],['Dveře v bytě','71 × 200 cm'],['Dveře na WC','61 × 200 cm']]),
  blok('Televize',p('Nese se nastojato, v zatáčce se krabice postaví víc na výšku. Nikdy se nepokládá displejem dolů.'))+blok('Skříň PAX',p('Balík dlouhý 246 cm jde zatáčkami téměř svisle. Na schodech v bytě ho jeden drží dole a druhý ho nahoře navádí.')),
  blok('Lednice',p('Nese se svisle na popruzích. Když se nakloní, nechá se před zapnutím stát tak dlouho, jak udává návod.'))+blok('Pračka',p('Předem zajistit buben přepravními šrouby.'))+blok('Dveře',p('Křídla vchodu do bytu a pokojů je lepší vysadit, zbude pár centimetrů navíc.'))]],
 stehOver:['Co ověřit',[
  p('<b>Výpočet počítá s prázdným bytem</b> a s tuhou krabicí. Hledá cestu, na které se nikde nedotkne stěn, stropu, zábradlí ani zárubní.')+p('Nepočítá s rukama, popruhy a člověkem, který jde vedle. Kde zbývá jen 1 až 3 cm, je potřeba počítat s tím, že se to nepovede.'),
  blok('Před nákupem',p('Změřit hotové schodiště: omítka, obklad a zábradlí ho můžou o pár centimetrů zúžit.')+p('Vzít rozměr balení, ne výrobku. Krabice televize je asi o 15 cm delší než obrazovka.')+p('Velké kusy jako vana a deska ostrůvku je nejlepší vynést před montáží zábradlí a dveří.')),
  blok('Odkud jsou rozměry',p('Balík PAX je podle IKEA, krabice televizí podle údajů prodejců. Ostatní rozměry jsou běžné velikosti, u vybraného kusu se můžou lišit.'))]]};
