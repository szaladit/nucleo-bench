import fs from 'node:fs/promises';
import path from 'node:path';
const root='C:/Repos/MscThesis';
const work=path.join(root,'generated_files/thesis_language_20261022');
await fs.mkdir(work,{recursive:true});
const phrases=[
 ['polygon-javaslatokat és non-maximum suppressiont alkalmaz [6], a Cellpose pedig tanult vektormezőből rekonstruálja az instance-okat [7]. Ezek eltávolítása vagy egységes postprocessingre cserélése már magának a módszernek a megváltoztatását jelentené.','sokszög alakú objektumjelölteket állít elő, majd az átfedő jelöltek közül kiválasztja a legvalószínűbbeket [6]. A Cellpose ezzel szemben tanult vektormező alapján különíti el az egyes sejtmagokat [7]. E módszerspecifikus lépések elhagyása vagy egységes utófeldolgozással való helyettesítése már az eredeti eljárások működési elvét módosítaná.'],
 ['instance szegmentáció','példányszintű szegmentáció'],['instance-szegmentáció','példányszintű szegmentáció'],
 ['instance szintű','példányszintű'],['instance-szintű','példányszintű'],
 ['instance-matching','objektumpárosítási'],['instance matching','objektumpárosítás'],
 ['instance-orientált','az egyedi objektumok elkülönítésére épülő'],
 ['instance-aware','az egyedi objektumokat is figyelembe vevő'],
 ['instance-információ','az egyedi objektumokra vonatkozó információ'],
 ['instance-rekonstrukció','objektumrekonstrukció'],['instance-reprezentáció','objektumreprezentáció'],
 ['instance maszk','példánymaszk'],['instance-maszk','példánymaszk'],
 ['instance eredmény','objektumszintű eredmény'],['instance eredményszerződés','objektumszintű eredményszerződés'],
 ['instance metrika','objektumszintű mérőszám'],['instance-metrika','objektumszintű mérőszám'],
 ['instance-képzés','objektumképzés'],['instance-kimenet','objektumszintű kimenet'],
 ['instance-target','objektumonkénti tanítási célérték'],['instance-annotáció','objektumonkénti annotáció'],
 ['instance-modell','példányszintű modell'],['instance-profil','példányszintű profil'],
 ['pipeline- és release-profil','feldolgozási és kiadási profil'],
 ['pipeline- és release-folyamat','feldolgozási és csomagkiadási folyamat'],
 ['pipeline-komponens','feldolgozási komponens'],['pipeline-prof','feldolgozási prof'],
 ['pipeline-konfiguráció','feldolgozási konfiguráció'],['pipeline-architektúra','feldolgozási architektúra'],
 ['pipeline-készlet','vizsgált eljárások köre'],['pipeline-változat','feldolgozási változat'],
 ['pipeline-specifikusan','az adott eljárástól függően'],['pipeline-elemek','feldolgozási elemek'],
 ['pipeline-szintű','a teljes feldolgozásra kiterjedő'],['pipeline-független','feldolgozási eljárástól független'],
 ['full-image','teljes képre vonatkozó'],['cross-dataset','adathalmazok közötti'],
 ['in-domain','a tanításival azonos adattartományon mért'],['end-to-end','teljes feldolgozási'],
 ['mean Dice','átlagos Dice'],['mean SQ','átlagos SQ'],['mean DQ','átlagos DQ'],
 ['threshold-search','küszöbkeresési'],['threshold search','küszöbkeresési'],
 ['threshold-optimalizálás','küszöboptimalizálás'],['threshold-paraméter','küszöbparaméter'],
 ['splitstratégia','adatfelosztási stratégia'],['splitpolicy','adatfelosztási szabály'],
 ['split policy','adatfelosztási szabály'],['splitseed','adatfelosztási kezdőérték'],
 ['splitképzés','adatfelosztás'],['splitkezelés','adatfelosztás kezelése'],
 ['random seed','véletlenszám-generátor kezdőérték'],['multi-seed','több kezdőértékkel végzett'],
 ['best-checkpoint','legjobb modellállapot'],['final-checkpoint','végső modellállapot'],
 ['checkpointkiválasztás','modellállapot kiválasztása'],['checkpointszabály','modellállapot-mentési szabály'],
 ['checkpointmentés','modellállapot mentése'],['checkpointterv','modellállapot-mentési terv'],
 ['batchméret','kötegméret'],['batch size','kötegméret'],
 ['dataset manifest','adathalmaz-leíró állomány'],['dataset-manifest','adathalmaz-leíró állomány'],
 ['dataset inventory','adathalmazleltár'],['dataset- és','adathalmaz- és'],
 ['dataset-specifikus','adathalmaz-specifikus'],['datasetforrás','adathalmazforrás'],
 ['benchmark preset','összehasonlító vizsgálathoz előre összeállított konfiguráció'],
 ['benchmarkprofil','összehasonlító vizsgálati profil'],['benchmarkkészlet','összehasonlításba bevont adathalmazok köre'],
 ['benchmarkeredmény','összehasonlító mérési eredmény'],['benchmarkbizonyíték','összehasonlító mérési bizonyíték'],
 ['benchmarkdimenzió','összehasonlítási szempont'],['benchmarkadat','összehasonlító vizsgálati adat'],
 ['benchmark-adathalmaz','összehasonlító vizsgálati adathalmaz'],['benchmarkmódszertan','összehasonlító vizsgálati módszertan'],
 ['benchmark-keretrendszer','összehasonlító mérési keretrendszer'],['benchmarkrendszer','összehasonlító mérőrendszer'],
 ['benchmark-környezet','összehasonlító mérési környezet'],['benchmark-szerződés','összehasonlítási szabályzat'],
 ['benchmarkolás','összehasonlító mérés'],['benchmarktábla','összehasonlító eredménytábla'],
 ['benchmark-szabály','összehasonlítási szabály'],['benchmark-folyamat','összehasonlító mérési folyamat'],
 ['instance detektálási','objektumdetektálási'],['instance- és','példányszintű és'],['semantic + instance','szemantikus és példányszintű'],
 ['target builder','tanítási célértékeket előállító komponens'],['target buildert','tanítási célértékeket előállító komponenst'],
 ['targetképzés','tanítási célértékek előállítása'],['targetgenerálás','tanítási célértékek előállítása'],
 ['loss adapter','veszteségfüggvény-illesztő'],['lossvariáns','veszteségfüggvény-változat'],['lossfüggvény','veszteségfüggvény'],
 ['input adapter','bemeneti illesztő'],['output adapter','kimeneti illesztő'],
 ['inputméret','bemeneti méret'],['input-reprezentáció','bemeneti reprezentáció'],['output-reprezentáció','kimeneti reprezentáció'],
 ['type head','sejtmag-típust becslő kimeneti ág'],['tissue head','szövettípust becslő kimeneti ág'],
 ['type loss','sejtmag-típusokhoz tartozó veszteségfüggvény'],['tissue loss','szövettípusokhoz tartozó veszteségfüggvény'],
 ['type CE/Dice','sejtmag-típusokhoz tartozó CE/Dice'],['tissue-label','szövettípus-címke'],
 ['native semantic','a modell saját szemantikus'],['native instance','a módszer saját objektumszintű'],
 ['natív szemantikus','a modell saját szemantikus'],['modellnatív','a modell működéséhez tartozó'],
 ['release-manifest','kiadási leíró állomány'],['release-metaadat','kiadási metaadat'],['release export','kiadási csomag előállítása'],
 ['release-kimenet','kiadási csomag kimenet'],['release-profil','kiadási profil'],['release-folyamat','kiadási folyamat'],
 ['release-kiválasztás','kiadási változat kiválasztása'],['Inference és release','Előrejelzés és csomagkiadás'],
 ['nyers predikciós artifact','nyers előrejelzési adatobjektum'],['dekódolt artifact','dekódolt adatobjektum'],
 ['szegmentációs artifact','szegmentációs adatobjektum'],['végső artifact','végső adatobjektum'],
 ['artifactformátum','eredményállomány-formátum'],['artifact-szerződés','eredményadat-szerződés'],
 ['eredményartifact','eredményadat'],['run artifact','futási eredményállomány'],['run-konfiguráció','futási konfiguráció'],
 ['benchmark contract','összehasonlítási szabályzat'],['model-centred scope','modellközpontú vizsgálati kör'],
 ['stain normalization','festési színnormalizálás'],['stain variability','festési változatosság'],
 ['color deconvolution','festékkomponensek szétválasztása'],['domain shiftet','eloszláseltolódást'],['domain shift','eloszláseltolódás'],
 ['feature pyramid','több léptékű jellemzőhierarchia'],['skip connection','áthidaló kapcsolat'],['skip-szint','áthidalási szint'],
 ['encoder–decoder','kódoló–dekódoló'],['encoder–','kódoló–'],['non-maximum suppression','átfedő objektumjelöltek szűrése'],
 ['polygonalapú NMS','sokszögek átfedésén alapuló jelöltszűrés'],['polygon-NMS','sokszögalapú jelöltszűrés'],
 ['polygonrekonstrukció','sokszögrekonstrukció'],['polygondekódolás','sokszögek dekódolása'],['polygonjelölt','sokszög alakú jelölt'],
 ['polygonreprezentáció','sokszög-reprezentáció'],['polygon-alapú','sokszög-alapú'],['polygonális','sokszög alakú'],
 ['distance-map-alapú','távolságtérkép-alapú'],['distance-map predikció','távolságtérkép-becslés'],
 ['distance-map kimenet','távolságtérkép-kimenet'],['distance-map kiegészítés','távolságtérképpel való kiegészítés'],
 ['distance mapből','távolságtérképből'],['distance mapeket','távolságtérképeket'],['distance map','távolságtérkép'],
 ['probability mapeket','valószínűségi térképeket'],['probability map','valószínűségi térkép'],
 ['cell probability','sejtvalószínűségi'],['Y/X flow','Y/X iránymező'],['flow-konzisztencia','iránymező-konzisztencia'],
 ['flow/vector field','tanult iránymező'],['vector field','vektormező'],
 ['patch-generálási','képkivágás-készítési'],['patch-generálás','képkivágások készítése'],
 ['patch-alapú','képkivágás-alapú'],['patchméret','képkivágás mérete'],
 ['WSI-viewer','teljes tárgylemezes képek megjelenítésére szolgáló alkalmazás'],
 ['device policy','számítási eszközválasztási szabály'],['warm-up','bemelegítés'],
 ['empty-case','üres maszkok'],['edge-case','szélső esetek'],['matching policy','párosítási szabályok'],
 ['output contract','kimeneti szerződés'],['fidelity level','referenciahűségi szint'],['fidelity címke','referenciahűségi besorolás'],
 ['upstream repository','eredeti forráskódtár'],['upstream projektek','eredeti projektek'],
 ['upstream pipeline','eredeti feldolgozási lánc'],['upstream környezet','eredeti futtatókörnyezet'],
 ['upstream release','eredeti kiadás'],['upstream implementáció','eredeti megvalósítás'],['upstream módszer','eredeti módszer'],
 ['pinned commit','rögzített verzióazonosító'],['Git commit','Git-verzióazonosító'],
 ['Python backend controllerek','Python háttérvezérlők'],['QML-nézetekből és Python backend','QML-nézetekből és Python háttérrendszeri'],
 ['adat- és mérési artifact','adat- és mérési eredményállomány'],['nuclei segmentation','sejtmag-szegmentációs'],
 ['whole-slide imaging','teljes tárgylemezes képalkotás'],['whole-slide image','teljes tárgylemezes kép'],
 ['foundation model-alapú','alapmodellekre épülő'],['foundation modellek','alapmodellek'],['foundation model','alapmodell'],
 ['vision transformer','képfeldolgozó transzformer'],['self-attention','önfigyelmi'],
 ['zero-shot','feladatspecifikus tanítás nélküli'],['offline augmentáció','előre elkészített adatbővítés'],
 ['geometriai augmentáció','geometriai adatbővítés'],['színaugmentáció','színbeli adatbővítés'],['adataugmentáció','adatbővítés'],
 ['adathalmaz-manifest','adathalmaz-leíró állomány'],['feladatprofil-manifest','feladatprofil-leíró állomány'],
 ['CUDA preflight','előzetes CUDA-memóriaellenőrzés'],['CUDA-előellenőrzés','előzetes CUDA-memóriaellenőrzés'],
 ['egységes threshold','egységes küszöbérték'],['semantic output','szemantikus kimenet'],
];
const words={
 'pipeline-ok':'feldolgozási láncok','pipeline-okat':'feldolgozási láncokat','pipeline-oknak':'feldolgozási láncoknak','pipeline-okra':'feldolgozási láncokra','pipeline-okban':'feldolgozási láncokban','pipeline-okhoz':'feldolgozási láncokhoz','pipeline-nak':'feldolgozási láncnak','pipeline-nál':'feldolgozási láncnál','pipeline-ban':'feldolgozási láncban','pipeline-ból':'feldolgozási láncból','pipeline-ra':'feldolgozási láncra','pipeline-t':'feldolgozási láncot','pipeline':'feldolgozási lánc',
 'instance-okat':'egyedi objektumokat','instance-ok':'egyedi objektumok','instance-okhoz':'egyedi objektumokhoz','instance-oknak':'egyedi objektumoknak','instance':'példányszintű',
 'preprocessinget':'előfeldolgozást','preprocessingre':'előfeldolgozásra','preprocessing':'előfeldolgozás',
 'postprocessinget':'utófeldolgozást','postprocessingre':'utófeldolgozásra','postprocessinggel':'utófeldolgozással','postprocessing':'utófeldolgozás',
 'preprocesselt':'előfeldolgozott','preprocesselés':'előfeldolgozás',
 'thresholdokat':'küszöbértékeket','thresholdok':'küszöbértékek','thresholdokkal':'küszöbértékekkel','threshold':'küszöbérték',
 'targeteket':'tanítási célértékeket','targetekhez':'tanítási célértékekhez','targetek':'tanítási célértékek','targetet':'tanítási célértéket','targetet,':'tanítási célértéket,','target':'tanítási célérték',
 'lossokat':'veszteségfüggvényeket','lossok':'veszteségfüggvények','lossra':'veszteségfüggvényre','losst':'veszteségfüggvényt','loss':'veszteségfüggvény',
 'decodereket':'dekódolókat','decoderek':'dekódolók','decodert':'dekódolót','decoderrel':'dekódolóval','decoder':'dekódoló','dekóder':'dekódoló','dekódernek':'dekódolónak',
 'encodert':'kódolót','encoder':'kódoló','headek':'kimeneti ágak','headhez':'kimeneti ághoz','head':'kimeneti ág',
 'baseline-ok':'viszonyítási alapok','baseline-hoz':'viszonyítási alaphoz','baseline-t':'viszonyítási alapot','baseline-ként':'viszonyítási alapként','baseline':'viszonyítási alap',
 'benchmarkot':'összehasonlító vizsgálatot','benchmarkban':'összehasonlító vizsgálatban','benchmarkba':'összehasonlító vizsgálatba','benchmarkhoz':'összehasonlító vizsgálathoz','benchmarkja':'összehasonlító vizsgálata','benchmark':'összehasonlító vizsgálat',
 'artifactokat':'eredményállományokat','artifactokból':'eredményállományokból','artifactok':'eredményállományok','artifacttal':'eredményállománnyal','artifactot':'eredményállományt','artifact':'eredményállomány',
 'manifestek':'leíró állományok','manifestet':'leíró állományt','manifestben':'leíró állományban','manifest':'leíró állomány',
 'presetek':'előre összeállított konfigurációk','preseteket':'előre összeállított konfigurációkat','presetet':'előre összeállított konfigurációt','presethez':'előre összeállított konfigurációhoz','presetekből':'előre összeállított konfigurációkból','preset':'előre összeállított konfiguráció',
 'release-ek':'kiadási csomagok','release-eket':'kiadási csomagokat','release-ei':'kiadási csomagjai','release-be':'kiadási csomagba','release-ben':'kiadási csomagban','release-nek':'kiadási csomagnak','release-hez':'kiadási csomaghoz','release':'kiadási csomag',
 'datasetenkénti':'adathalmazonkénti','datasetenként':'adathalmazonként','dataseten':'adathalmazon','datasethez':'adathalmazhoz','datasetet':'adathalmazt','datasetek':'adathalmazok','dataset':'adathalmaz',
 'patch-ekre':'képkivágásokra','patch-ek':'képkivágások','patch':'képkivágás','patchből':'képkivágásból','tilingbeállítás':'képfelosztási beállítás','tiling':'képfelosztás','stride-ot':'eltolást','stride':'eltolás','overlap':'átfedés',
 'seedek':'kezdőértékek','seedet':'kezdőértéket','seeddel':'kezdőértékkel','seed':'kezdőérték',
 'checkpointok':'mentett modellállapotok','checkpointot':'mentett modellállapotot','checkpointtal':'mentett modellállapottal','checkpointhoz':'mentett modellállapothoz','checkpoint':'mentett modellállapot',
 'splitet':'adatfelosztást','split':'adatfelosztás','splithez':'adatfelosztáshoz',
 'runokat':'futásokat','runok':'futások','run':'futás','scoring':'pontozás',
 'provenance-t':'eredetadatokat','provenance':'eredetadatok','scope':'vizsgálati kör',
 'ablation':'komponensvizsgálat','ablációs':'komponensenkénti','cache':'gyorsítótár','cache-t':'gyorsítótárat',
 'repository-k':'forráskódtárak','repository-ja':'forráskódtára','repository':'forráskódtár',
 'official':'hivatalos','native':'saját','upstream':'eredeti',
 'matching-':'párosítási','matching':'párosítás','outputot':'kimenetet','output':'kimenet','input':'bemenet',
 'paddinget':'képszéli kiegészítést','padding':'képszéli kiegészítés','capability':'képességleíró',
 'trainer':'tanítókomponens','parser':'adatértelmező','parserek':'adatértelmezők','parsereket':'adatértelmezőket','parsernek':'adatértelmezőnek',
 'exporter':'csomagkészítő','dataloaderből':'adatbetöltőből','dataloader':'adatbetöltő','framework':'keretrendszer',
 'flow':'iránymező','dynamics-alapú':'iránymezőt követő','NP/HV':'NP/HV',
 'semantic':'szemantikus','classification':'osztályozás',
 'overlayeket':'rávetített szemléltető képeket','overlayeket,':'rávetített szemléltető képeket,','overlayek':'rávetített szemléltető képek','overlay':'rávetített szemléltető kép',
 'forward':'előrecsatolás','forward-':'előrecsatolási','backward':'hibavisszaterjesztési','throughput':'feldolgozási sebesség',
 'inference':'előrejelzési','inferencia':'előrejelzés','inferenciáján':'előrejelzésén','inferenciára':'előrejelzésre','inferenciaidejét':'előrejelzési idejét','inferenciaideje':'előrejelzési ideje','inferenciaidő':'előrejelzési idő','inferenciacsomag':'előrejelzésre szolgáló csomag',
 'augmentáció':'adatbővítés','augmentációk':'adatbővítések','augmentációkat':'adatbővítéseket','augmentációt':'adatbővítést','augmentációval':'adatbővítéssel','augmentációja':'adatbővítése',
 'inventory':'leltár','backend':'háttérrendszer','frontend':'megjelenítési réteg',
 'prediction':'előrejelzés','validáció':'ellenőrzés','validation':'validációs','evaluation':'értékelési',
 'logitot':'logitértéket','logit':'logitérték','generalista':'többféle adaton alkalmazható',
 'evidencia':'bizonyíték','evidenciája':'mérési bizonyítéka','evidenciával':'bizonyítékkal','evidenciát':'bizonyítékot',
};
// Validation remains the distinct data-selection role; do not conflate it with general verification.
delete words.validáció;
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const bounded=(s,a,b)=>s.replace(new RegExp('(?<![\\p{L}\\p{N}_])'+esc(a)+'(?![\\p{L}\\p{N}_])','gu'),b);
function polish(s){
 const fixes=[
 ['távolságtérkép-becslésval','távolságtérkép-becsléssel'],['összehasonlító mérésa','összehasonlító mérése'],
 ['szemantikus kimenetot','szemantikus kimenetet'],['küszöbérték-search','küszöbkeresési'],
 ['előfeldolgozás stratégiá','előfeldolgozási stratégiá'],['előfeldolgozás beállítás','előfeldolgozási beállítás'],
 ['előfeldolgozás és utófeldolgozás folyamatot','elő- és utófeldolgozást'],
 ['előfeldolgozás és utófeldolgozás lépései','elő- és utófeldolgozási lépései'],
 ['utófeldolgozás-stratégiá','utófeldolgozási stratégiá'],['kezdőérték értékét','kezdőértékét'],

  ['train/eval','tanítási és validációs'],['train–validation–test','tanítási–validációs–teszt'],
  ['train, eval és test','tanítási, validációs és teszt'],['train és eval','tanítási és validációs'],
  ['eval után','validáció után'],['eval fázisból','validációs szakaszból'],
  ['eval-only','kizárólag validációs adatokra támaszkodó'],['eval-monitor','validációs erőforrás-figyelő'],
  ['tilinggeometria','képfelosztási geometria'],['tilingbeállítást','képfelosztási beállítást'],
  ['checkpointprotokoll','modellállapot-mentési szabályzat'],['futás-manifesteket','futásleíró állományokat'],
  ['benchmarkká','összehasonlítási alappá'],['benchmarktámogatást','összehasonlító vizsgálati támogatást'],
  ['benchmarkjához','összehasonlító vizsgálatához'],['benchmarktáblába','összehasonlító eredménytáblába'],
  ['Többseedű','Több kezdőértékkel végzett'],['seedkezelése','véletlen kezdőértékeinek kezelése'],
  ['tesztartifact','teszteredmény-állomány'],['artifactkezelés','eredményállományok kezelése'],
  ['artifactjai','eredményállományai'],['lossfelépítést','veszteségfüggvény felépítését'],
  ['sugártargetet','sugárirányú tanítási célértéket'],['postprocesszort','utófeldolgozót'],
  ['use case-határok','alkalmazási esetek határai'],['use case-ként','alkalmazási esetként'],['use case','alkalmazási eset'],
  ['splitstratégiával','adatfelosztási stratégiával'],['fidelity címkét','referenciahűségi besorolást'],
  ['szövettípus-fejet','szövettípust becslő kimeneti ágat'],['szemantikus head','szemantikus kimeneti ág'],
  ['közös dekódert','közös dekódolót'],['saját dekóder','saját dekódoló'],
  ['Komponensvizsgálat vizsgálat','Komponensvizsgálat'],
  ['komponensvizsgálatok vizsgálatok','komponensvizsgálatok'],
  ['adatfelosztási kezdőérték mellett','adatfelosztási kezdőértékkel'],
  ['a tanításival azonos adattartományon mért csúcsteljesítmény','a tanítási adattartományban elért csúcsteljesítmény'],
  ['megfelelő kezdőértékekkel','megfelelő kezdőértékekkel'],
  ['leíró leíró állomány','leíró állomány'],['mentett mentett modellállapot','mentett modellállapot'],
  ['állományek','állományok'],['állományet','állományt'],['konfigurációet','konfigurációt'],['konfigurációek','konfigurációk'],
  ['adatbővítésval','adatbővítéssel'],['adatbővítéstól','adatbővítéstől'],['adatbővítésk','adatbővítések'],
  ['adatbővítésja','adatbővítése'],['adatbővítést alkalmazása','adatbővítés alkalmazása'],
  ['kiadási csomag-é','kiadási csomagé'],['kiadási csomag kimenet','kiadási csomagban tárolt kimenet'],
  ['célértékek előállítását','célértékek előállítását'],['célértékek előállításaet','célértékek előállítását'],
  ['ághez','ághoz'],['eredetadatok- és licencinformációinak','eredet- és licencinformációinak'],
  ['nyers előrejelzési adatobjektumok','nyers előrejelzési adatobjektumok'],
  ['a jelenlegi a modell működéséhez tartozó','a modell működéséhez tartozó jelenlegi'],
  ['A jelenlegi a modell működéséhez tartozó','A modell működéséhez tartozó jelenlegi'],
  ['egy a modell saját szemantikus predikcióval','a modell saját szemantikus előrejelzésével'],
  ['példányszintű-azonosító','objektumazonosító'],['példányszintű-utófeldolgozó','objektumrekonstrukciót végző utófeldolgozó'],
  ['példányszintű-metrika','objektumszintű mérőszám'],['példányszintű-feladat','példányszintű feladat'],
  ['példányszintű- és','példányszintű és'],['példányszintű-','példányszintű '],
  ['párosítás szabályok','párosítási szabályok'],['előrecsatolás költsége','előrecsatolásának költsége'],
  ['előrecsatolás ideje','előrecsatolási ideje'],['előrecsatolás idejét','előrecsatolási idejét'],
  ['előrecsatolás-idő','előrecsatolási idő'],['előrecsatolás-költség','előrecsatolási költség'],
  ['előrecsatolás és hibavisszaterjesztési','előrecsatolási és hibavisszaterjesztési'],
  ['véletlenszám-generátor kezdőértéket','véletlenszám-generátor kezdőértékét'],
  ['sokszögek dekódolásat','sokszögek dekódolását'],['sokszögek dekódolása','sokszögek dekódolása'],
  ['a kiadási csomag előállítása kiindulópontja','a kiadási csomag előállításának kiindulópontja'],
  ['modellállapot kiválasztása szabálya','modellállapot kiválasztásának szabálya'],
  ['háttérrendszer szerződésre','háttérrendszeri szerződésre'],['adathalmazok közötti többféle adaton alkalmazható profil','különböző adathalmazokon alkalmazható profil'],
  ['előfeldolgozás feldolgozási lánc','előfeldolgozási folyamat'],['feldolgozási lánc-modul','feldolgozómodul'],
  ['feldolgozási lánc-architektúra','feldolgozási architektúra'],['feldolgozási lánc-határ','feldolgozási lépések határ'],
  ['komponensvizsgálat vizsgálat','komponensvizsgálat'],['komponensvizsgálat jellegű megközelítés','komponensenkénti megközelítés'],
  ['előfeldolgozás–modell–utófeldolgozás konfiguráció','előfeldolgozási, modell- és utófeldolgozási konfiguráció'],
  ['az azt leíró leíró állomány','az azt rögzítő leíró állomány'],
 ];
 for(const [a,b] of fixes)s=s.replaceAll(a,b);
 const finalWords={train:'tanítási',eval:'validációs',test:'teszt',training:'tanítási',Training:'Tanítás',predikció:'előrejelzés',predikciót:'előrejelzést',predikcióból:'előrejelzésből',predikcióval:'előrejelzéssel',predikciók:'előrejelzések',predikcióit:'előrejelzéseit',predikcióban:'előrejelzésben',predikcióhoz:'előrejelzéshez',predikált:'becsült',prediktált:'becsült',pluginrendszerének:'bővítményrendszerének',pluginadapterek:'bővítményillesztők',pluginadaptereknek:'bővítményillesztőknek',forward:'előrecsatolás'};
 for(const [a,b] of Object.entries(finalWords))s=bounded(s,a,b);
 // Adjust articles only before lowercase prose words; identifiers and acronyms remain untouched.
 s=s.replace(/(?<![\p{L}])([Aa])z? ([a-záéíóöőúüű][\p{L}-]*)/gu,(_,a,w)=>a+(/^[aeiouáéíóöőúüű]/.test(w)?'z':'')+' '+w);
 return s;
}
function translateProse(s){
 for(const [a,b] of [...phrases].sort((a,b)=>b[0].length-a[0].length)){
  // Long lexical stems intentionally cover Hungarian inflections; remaining sentences are reviewed below.
  s=s.replaceAll(a,b);
  if(/^[a-z]/.test(a))s=s.replaceAll(a[0].toUpperCase()+a.slice(1),b[0].toUpperCase()+b.slice(1));
 }
 for(const a of Object.keys(words).sort((a,b)=>b.length-a.length)){
  s=bounded(s,a,words[a]);
  if(/^[a-z]/.test(a))s=bounded(s,a[0].toUpperCase()+a.slice(1),words[a][0].toUpperCase()+words[a].slice(1));
 }
 return polish(s);
}
function protect(s,fn){
 const slots=[];
 const hold=m=>{const tag='\uE000'+slots.length+'\uE001';slots.push(m);return tag;};
 s=s.replace(/`[^`\n]+`/g,hold).replace(/!\[[^\]]*\]\([^)]+\)/g,hold).replace(/\]\([^)]+\)/g,hold).replace(/https?:\/\/\S+/g,hold);
 s=fn(s);return s.replace(/\uE000(\d+)\uE001/g,(_,n)=>slots[Number(n)]);
}
function rewrite(name,s){
 let isEnglishAbstract=false,inCode=false,isBib=name.endsWith('09_bibliography_notes.md'),inBib=isBib;
 return s.split(/\r?\n/).map(line=>{
  if(/^## Angol absztrakt/.test(line)){isEnglishAbstract=true;return line;}
  if(isEnglishAbstract&&/^## /.test(line))isEnglishAbstract=false;
  if(/^## Szerkesztési jegyzetek/.test(line))inBib=false;
  if(line.startsWith('```')){inCode=!inCode;return line;}
  if(isEnglishAbstract||inCode||inBib)return line;
  return protect(line,translateProse);
 }).join('\n');
}
const files=[];
async function walk(dir){for(const ent of await fs.readdir(dir,{withFileTypes:true})){if(['.git','.venv','external','generated_files','datasets'].includes(ent.name))continue;const p=path.join(dir,ent.name);if(ent.isDirectory())await walk(p);else if(ent.name.endsWith('.md'))files.push(p);}}
await walk(root);
const changes=[];
for(const file of files){
 const old=await fs.readFile(file,'utf8');if((old.match(/[áéíóöőúüű]/gi)||[]).length<80)continue;
 const value=rewrite(file,old);if(value.replace(/\r/g,'')===old.replace(/\r/g,''))continue;
 const relative=path.relative(root,file);const preview=path.join(work,'preview',relative);
 await fs.mkdir(path.dirname(preview),{recursive:true});await fs.writeFile(preview,value,'utf8');
 if(process.argv.includes('--write')){
  const backup=path.join(work,'before',relative);await fs.mkdir(path.dirname(backup),{recursive:true});
  try{await fs.access(backup);}catch{await fs.writeFile(backup,old,'utf8');}
  await fs.writeFile(file,value,'utf8');
 }
 changes.push(relative);
}
console.log(JSON.stringify(changes,null,2));
