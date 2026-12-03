import fs from 'node:fs/promises';
import path from 'node:path';
const root='C:/Repos/MscThesis', dir=root+'/docs/thesis_sections';
const files=[...(await fs.readdir(dir)).filter(n=>n.endsWith('.md')).map(n=>path.join(dir,n)),root+'/docs/research/documentation_review_2026-10-21.md',root+'/docs/research/manuscript_review_2026-10-21.md'];
const fixes=[
 ['angolul teljes tárgylemezes képalkotás','angol nevén whole-slide imaging'],
 ['képkivágásokra, úgynevezett képkivágásokra','képkivágásokra'],
 ['színfelbontási vagy festékkomponensek szétválasztása eljárásokat','a festékkomponensek szétválasztását célzó eljárásokat'],
 ['úgynevezett doméneltolódást, angolul eloszláseltolódást','eloszláseltolódást (domain shift)'],
 ['angolul önfigyelmi','önfigyelmi'],['az önfigyelmi mechanizmus','az önfigyelmi mechanizmus'],
 ['connected components alapú','az összefüggő komponensek elemzésére épülő'],
 ['connected components eljárással','az összefüggő komponensek elemzésével'],
 ['connected components elemzéssel','az összefüggő komponensek elemzésével'],
 ['connected components készíthet','az összefüggő komponensek elemzése hozhat létre'],
 ['connected components','az összefüggő komponensek elemzése'],
 ['watershed-alapú','a vízválasztó eljárásra épülő'],['watershed rekonstrukció','vízválasztó eljárással végzett rekonstrukció'],
 ['watershed-rekonstrukció','vízválasztó-alapú rekonstrukció'],['watershed algoritmus','vízválasztó algoritmus'],
 ['watershed transzformáció','vízválasztó transzformáció'],['watershed markerképzés','a vízválasztó eljárás jelölőrégióinak képzése'],
 ['watershed markerküszöbe','vízválasztó eljárás jelölőrégióinak küszöbe'],
 ['watershed-markereket','vízválasztó jelölőrégiókat'],['watershed','vízválasztó eljárás'],
 ['a vízválasztó eljárásra épülő rekonstrukció','vízválasztó-alapú rekonstrukció'],
 ['marker threshold','jelölőrégió-küszöb'],['marker-','jelölőrégió-'],['markerküszöb','jelölőrégió-küszöb'],
 ['markerpontok','jelölőpontok'],['markerpontról','jelölőpontról'],['markerpontra','jelölőpontra'],['marker- vagy','jelölőrégió- vagy'],
 ['inferenciafolyamat','előrejelzési folyamat'],['inferenciájára','előrejelzésére'],['inferenciát','előrejelzést'],
 ['inferencián','előrejelzésen'],['inferenciában','előrejelzésben'],['inferenciateszteket','előrejelzési teszteket'],
 ['modell-inferenciaidőnek','modell-előrejelzési időnek'],['a teljes teljes feldolgozási előrejelzési idő','a teljes előrejelzési folyamat időigénye'],
 ['teljes teljes feldolgozási','teljes feldolgozási'],
 ['számítási eszközválasztási szabály-t','számítási eszközválasztási szabályt'],['bemelegítés eljárást','bemelegítési eljárást'],
 ['előfeldolgozás-költség','előfeldolgozási költség'],['modell-mentett modellállapotot','mentett modellállapotot'],
 ['modellállapot kiválasztásat','modellállapot kiválasztását'],['ment mentett modellállapotot','modellállapotot ment'],
 ['modellállapot mentését','modellállapot mentését'],['mentett modellállapot mentését','modellállapot mentését'],
 ['mérési mérési bizonyíték','mérési bizonyíték'],['példányszintű ,','példányszintű,'],
 ['példányszintű alapú szemantikus','objektumokból származtatott szemantikus'],
 ['az a modell működéséhez tartozó','a modellhez tartozó'],['a a modell működéséhez tartozó','a modellhez tartozó'],
 ['az az egyedi objektumok','az egyedi objektumok'],['a többkimenetű az egyedi objektumok','az egyedi objektumok'],
 ['a jelenlegi a modell működéséhez tartozó','a modellhez tartozó jelenlegi'],
 ['szűrésenel','szűrésével'],['saját sokszögek dekódolását','saját sokszög-dekódolást'],
 ['sokszögek átfedésén alapuló jelöltszűrés szűri','az átfedésük alapján végzett szűrés eltávolítja'],
 ['tanítási célérték- és veszteségfüggvény felépítését','tanítási célértékek és a veszteségfüggvény felépítését'],
 ['feldolgozási lépések határokat','feldolgozási lépések határait'],['feldolgozási lánc-architektúrát','feldolgozási architektúrát'],
 ['Python háttérrendszeri controllerekből','a háttérrendszer Python-vezérlőiből'],
 ['összehasonlító vizsgálathoz előre összeállított konfigurációket','összehasonlító vizsgálatokhoz előre összeállított konfigurációkat'],
 ['összehasonlító vizsgálathoz előre összeállított konfiguráció döntés','a kiindulási konfigurációkról szóló döntés'],
 ['összehasonlító mérésra','összehasonlító mérésre'],['előfeldolgozás és utófeldolgozás beállításokkal','elő- és utófeldolgozási beállításokkal'],
 ['vizuális rávetített szemléltető képeket','a forrásképre rávetített szemléltető ábrákat'],['felhasználói launcherrel','indítóprogrammal'],
 ['az előfeldolgozás, tanítási, utófeldolgozás és értékelési komponensek','az előfeldolgozási, tanítási, utófeldolgozási és értékelési komponensek'],
 ['adathalmaz-adatértelmezőket','adathalmaz-értelmezőket'],['viszonyítási alap összehasonlítások','alapeljárások összehasonlításai'],
 ['teszt halmaz','teszthalmaz'],['teszt futás','tesztfutás'],['teszt szerep','tesztszerep'],
 ['a validációs, teszt és előrejelzés','a validáció, a teszt és az előrejelzés'],
 ['a testen','a teszthalmazon'],['A teszt alkalmazási eset','A tesztelési alkalmazási eset'],
 ['Az előrejelzés alkalmazási eset','Az előrejelzési alkalmazási eset'],
 ['tanítási és validációs, teszt és előrejelzés folyamatok','tanítási és validációs, tesztelési és előrejelzési folyamatok'],
 ['modell- és utófeldolgozás-stratégiával kerülnek alkalmazásra','modelljükkel és utófeldolgozási eljárásukkal futnak'],
 ['képfelosztás vagy küszöbérték beállítások','képfelosztási vagy küszöbérték-beállítások'],
 ['előfeldolgozás és utófeldolgozás','elő- és utófeldolgozás'],
 ['saját előfeldolgozás stratégiáját','saját előfeldolgozási stratégiáját'],
 ['feldolgozási lánc-összehasonlítás','feldolgozás összehasonlítása'],
 ['foldszerepeket','adatrészek szerepeit'],['foldszerepeit','adatrészek szerepeit'],['három foldja','három adatrésze'],
 ['A generated stratégia','A generált felosztási stratégia'],['a generated stratégia','a generált felosztási stratégia'],
 ['a hivatalos stratégia','az eredeti felosztást követő stratégia'],
 ['kontrollált komponensvizsgálat','ellenőrzött komponensvizsgálat'],['kontrollált összehasonlítás','ellenőrzött összehasonlítás'],
 ['osztálytudatos','osztályinformációt is figyelembe vevő'],['class-aware','osztályinformációt is figyelembe vevő'],
 ['epochonkénti','tanítási ciklusonkénti'],['epochsorozat','tanítási ciklussorozat'],['epochszám','tanítási ciklusszám'],
 ['legjobb epochot','legjobb tanítási ciklust'],['legjobb epoch','legjobb tanítási ciklus'],
 ['generalizációs','általánosíthatósági'],['Effektív konfiguráció','Tényleges konfiguráció'],
 ['Runazonosító','Futásazonosító'],['summary elérhetősége','az összesítés elérhetősége'],
 ['Üres maszkok és szélső esetek kezelés.','Üres maszkok és szélső esetek kezelése.'],
 ['Qualitative best/worst minták.','A legjobb és legrosszabb eredmények szemléltető példái.'],
 ['Resource usage plotok.','Erőforrás-használati diagramok.'],['Test és kiadási csomag előállítása.','Tesztelés és kiadási csomag készítése.'],
 ['benchmark-szabályzat','összehasonlítási szabályzat'],['scope-határok','a vizsgálati kör határai'],
 ['Eval','Validáció'],['commit vagy kiadási csomag','verzióazonosító vagy kiadás'],
 ['bit- vagy metrikaszintű','bitszinten vagy mérőszámok szintjén igazolt'],
 ['online','futás közbeni'],['ensemble','többmodelles'],['stitchinggel','összeillesztéssel'],['border effect','képszéli hatások'],
 ['backend szerződés','háttérrendszeri szerződés'],['natív reprodukció','eredeti környezetben végzett reprodukció'],
 ['native','eredeti'],['scope-határ','a vizsgálati kör határa'],
];
function prose(s){
 for(const [a,b] of fixes)s=s.replaceAll(a,b);
 s=s.replace(/(?<![\p{L}])precision(?![\p{L}])/gu,'precizitás').replace(/(?<![\p{L}])recall(?![\p{L}])/gu,'visszahívás');
 s=s.replace(/(?<![\p{L}])([Aa])z? ([a-záéíóöőúüű][\p{L}-]*)/gu,(_,a,w)=>a+(/^[aeiouáéíóöőúüű]/.test(w)?'z':'')+' '+w);
 s=s.replaceAll('az az egyedi','az egyedi');
 return s;
}
function protectedProse(s){const slots=[];s=s.replace(/`[^`\n]+`|!\[[^\]]*\]\([^)]+\)|\]\([^)]+\)|https?:\/\/\S+/g,m=>{slots.push(m);return '\uE000'+(slots.length-1)+'\uE001';});return prose(s).replace(/\uE000(\d+)\uE001/g,(_,n)=>slots[Number(n)]);}
for(const file of files){
 let s=await fs.readFile(file,'utf8'),english=false,bib=file.endsWith('09_bibliography_notes.md'),code=false;
 s=s.split('\n').map(line=>{
  if(line.startsWith('## Angol absztrakt')){english=true;return line;}
  if(english&&line.startsWith('## '))english=false;
  if(line.startsWith('## Szerkesztési jegyzetek'))bib=false;
  if(line.startsWith('```')){code=!code;return line;}
  if(english||bib||code)return line;
  return protectedProse(line);
 }).join('\n');
 const n=path.basename(file);
 if(n==='04_system_requirements_and_design.md')s=s.replace(/```text[\s\S]*?```/,`\u0060\u0060\u0060text
adathalmaz-értelmezés és adatfelosztás
  -> előfeldolgozás, képkivágások készítése és adatbővítés
  -> modellfüggő tanítási célértékek előállítása és tanítás
  -> nyers modellkimenet
  -> modellfüggő dekódolás
  -> utófeldolgozás
  -> közös eredményadatok
  -> értékelés és összehasonlítás
  -> feladatprofil és kiadási csomag készítése
\u0060\u0060\u0060`);
 await fs.writeFile(file,s,'utf8');
}
console.log('Hungarian grammar and terminology pass complete.');
