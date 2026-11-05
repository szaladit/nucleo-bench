# NucleoBench – rendszerkövetelmények

**Dokumentumazonosító:** NB-SRS  
**Változat:** 0.1  
**Dátum:** 2026. október 22.  
**Állapot:** konzulensi véleményezésre előkészített tervezet  
**Alap:** a munkapéldány jelenlegi forráskódja és az elfogadott tervezési döntések; nem kizárólag egy korábbi Git-verzió.

## 1. Rendeltetés és hatókör

A rendszer feladata H&E-festett szövettani képek sejtmag-szegmentációs módszereinek tanítása, validálása, tesztelése, összehasonlítása és alkalmazása új képeken. A követelmények a rendszer külsőleg megfigyelhető viselkedését és a kutatási eredmények értelmezéséhez szükséges megkötéseket írják le.

A kötelező megvalósítási kör helyi Python/PyTorch alkalmazás, grafikus felülettel és parancssorból indítható folyamatokkal. A kiadási csomaghoz kompatibilis Python-környezet szükséges. Klinikai diagnosztikai alkalmasság, kórházi integráció, teljes tárgylemezkezelő rendszer, webes szolgáltatás és tetszőleges külső modell automatikus betöltése nem része ennek a követelményalapnak.

## 2. Fogalmak és jelölések

| Fogalom | Jelentés |
| --- | --- |
| Szemantikus maszk | A sejtmaghoz tartozó és a háttérpixeleket megkülönböztető bináris kép. |
| Példánymaszk | Egész címkéket tartalmazó kép; a háttér értéke nulla, az egyes objektumok azonosítója eltérő. |
| Annotáció | Az értékeléshez vagy tanításhoz rendelkezésre álló referenciajelölés. |
| Tanítási halmaz (`train`) | A modell súlyainak tanulásához használt adatok. |
| Validációs halmaz (`eval`) | A döntési küszöb és az előre meghatározott kiválasztási beállítások megválasztásához használt adatok. |
| Teszthalmaz (`test`) | A kiválasztás után, rögzített beállításokkal végzett végső mérés adatai. A „teszt” itt nem unit tesztet jelent. |
| Csoportazonosító | Az adatbetöltő által összetartozónak jelölt minták közös azonosítója; nem feltétlenül betegazonosító. |
| Futás | Saját azonosítóval és eredménykönyvtárral rendelkező kísérlet vagy mérés. |
| Feladatprofil | Egy alkalmazási célhoz rendelt kimeneti, pontossági és erőforrás-elvárások együttese. |

A **„kell”** kötelező elvárást jelöl. Az elfogadási feltétel az ellenőrzés elvárt eredményét írja le, nem egy már sikeresen elvégzett ellenőrzésről számol be.

Megvalósítási állapotok:

- **M – Megvalósítás azonosítva:** a kapcsolódó működés megtalálható a kódban; teljesítése ebben a munkában nem lett futtatással igazolva.
- **R – Részben megvalósított:** létező működésre épül, de a teljes elváráshoz további fejlesztés vagy dokumentált mérési bizonyíték szükséges.
- **T – Tervezett:** a jelenlegi kutatási célból levezetett elvárás; teljes megvalósítása nem állapítható meg a jelenlegi kódból.

Az M jelölés nem jelent sem tesztsikert, sem százalékos lefedettséget. Az alábbi forráshivatkozások megvalósítási támpontok; a követelmények végleges jóváhagyása külön konzulensi döntés.

## 3. Adatkezelés

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-DAT-001 | A rendszernek támogatnia kell a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, Lizard és NuInsSeg adathalmazok betöltését. | Mindegyik felsorolt adathalmazhoz rendelkezésre áll az eredeti képek és annotációk közös belső formára alakítása. | M |
| NB-DAT-002 | A betöltött mintának RGB képet és bináris sejtmagmaszkot kell szolgáltatnia. | Az összetartozó kép és maszk térbeli mérete egyezik; a maszk csak háttér- és előtérértéket tartalmaz. | M |
| NB-DAT-003 | A rendszernek meg kell őriznie az elérhető példányszintű annotáció objektumazonosítóit. | Különálló referenciaobjektumok nem olvadnak össze pusztán a bináris maszk előállítása miatt; a példánymaszk külön elérhető. | M |
| NB-DAT-004 | A rendszernek támogatnia kell a hivatalos adatfelosztást. | PanNuke esetén a három hivatalos részhalmaz tanítási, validációs és tesztszerepet kap; CoNSeP és CPM17 esetén az eredeti teszthalmaz megmarad, a tanítási rész pedig tanításra és validációra oszlik. | M |
| NB-DAT-005 | A rendszernek támogatnia kell a determinisztikus, csoportalapú generált adatfelosztást. | Azonos bemenet, csoportadatok, arányok és kezdőérték azonos felosztást eredményez; azonos csoport nem szerepelhet több szerepben. Az alaparány 70/15/15, a felosztási kezdőérték 42; a csoportok miatt a tényleges arány közelítő. | M |
| NB-DAT-006 | A hivatalos részhalmazokkal nem rendelkező adathalmazokat a generált felosztási szabály szerint kell szétválasztani. | A tanítási, validációs és tesztszerep ezeknél is létrejön; a felosztás a képkivágások előállítása előtt történik. | M |
| NB-DAT-007 | Az előfeldolgozott adatbetöltőnek fel kell ismernie a kép- és maszkállományok név szerinti eltérését. | Hiányzó vagy pár nélküli kép/maszk esetén az adatbetöltés hibával leáll, és nem indul csendben hiányos mintakészlettel. | M |

Források: [adatbetöltők architektúrája](../arch/datasets.md), [felosztó](../../datasets/dataset_splitter.py), [adatbetöltő csomag](../../datasets/).

## 4. Előfeldolgozás

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-PRE-001 | A rendszernek konfigurálható méretű és lépésközű képkivágásokat kell előállítania. | A kép, a szemantikus maszk és az elérhető példánymaszk ugyanazon térbeli kivágásból származik. | M |
| NB-PRE-002 | Az offline geometriai adatbővítést kizárólag a tanítási adatokon szabad alkalmazni. | Az engedélyezett tükrözés vagy forgatás a képre és minden hozzá tartozó maszkra azonos módon hat; a validációs és teszthalmaz nem bővül ezekkel a változatokkal. | M |
| NB-PRE-003 | A rendszernek az előfeldolgozott gyorsítótár újrafelhasználása előtt ellenőriznie kell annak leíró adatait. | A mentett és kért adatforrás, felosztás, geometria, adatbővítés vagy nyilvántartott forrásmetaadat eltérése esetén az érintett gyorsítótár nem tekinthető változatlanul felhasználhatónak. | M |
| NB-PRE-004 | A rendszernek a feldolgozott adatok felosztását és előállítási beállításait leíró állományban kell tárolnia. | Az adatkönyvtárhoz tartozó leíró állományból azonosítható az adathalmaz, a szerep, a mintaszám és az előfeldolgozási beállítás. | M |

Források: [előfeldolgozás](../../pipeline/preprocessing/), [adatleíró állományok kezelése](../../utils/dataset_manifest.py).

## 5. Modellkezelés és tanítás

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-MOD-001 | A rendszernek választható modellként kell kezelnie az U-Net, DistanceMap U-Net, StarDist, HoVer-Net, Cellpose és CellViT családokat. | Mind a hat családnak van regisztrált, közös futtatási folyamatból létrehozható modellje. Ez önmagában nem igazol publikált eredményreprodukciót. | M |
| NB-MOD-002 | A modellhez a saját tanítási célértékét, veszteségfüggvényét és dekódolóját kell hozzárendelni. | Például a StarDist sugárirányú célértéket, a HV-modellek vízszintes/függőleges térképet, a Cellpose áramlási reprezentációt használhat; ezeket nem helyettesíti minden modellnél egyetlen bináris tanítási feladat. | M |
| NB-MOD-003 | A nyers és dekódolt modellkimenetet megkülönböztethető köztes adatobjektumokkal kell továbbadni. | A modellfüggő kimenetek megőrizhetők, a dekódolt eredmény pedig közös valószínűségi térképet és a szükséges opcionális térképeket tartalmazza. | M |
| NB-MOD-004 | A kiválasztott utófeldolgozási eljárást a futási konfigurációban rögzíteni kell. | Új futás mentett konfigurációjából megállapítható az objektumrekonstrukció módja; az értékelés és előrejelzés ezt a beállítást használja. | M |
| NB-TRN-001 | A tanításnak konfigurálható modellt, adathalmazt, korszakkeretet, kötegméretet és tanulási rátát kell használnia. | A futás a mentett effektív konfigurációnak megfelelő beállításokkal indul, és a tanítási veszteség naplózható. | M |
| NB-TRN-002 | A tanításnak visszatölthető modellállapotot kell mentenie. | A mentés tartalmazza a modell súlyait, az optimalizáló állapotát és a korszakot. A jelenlegi mentési szabály a beállított utolsó korszak; nem feltételez automatikus „legjobb modell” kiválasztást. | M |
| NB-TRN-003 | Az általános tanítási–validációs folyamatnak ki kell zárnia az automatikus végső tesztmérést. | Az `all` mód előfeldolgozást, tanítást és validációt végez; a tesztmérés külön felhasználói indítást igényel. | M |

Források: [modellregiszter](../../models/model_factory.py), [adatobjektumok](../../pipeline/contracts.py), [tanítás](../../pipeline/training/trainer.py), [tanítási–validációs folyamat](../../usecases/train_eval.py), [utófeldolgozás](../../pipeline/postprocessing/postprocessor.py).

## 6. Validáció és végső tesztmérés

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-EVL-001 | Az automatikus valószínűségi küszöbválasztást a validációs adatokon kell elvégezni. | Az adaptív keresés a mintánkénti Dice-pontszám átlagát használja; a választott küszöb és a keresési pontok mentésre kerülnek. | M |
| NB-EVL-002 | A végső tesztmérésnek a forrásfutás mentett modelljét és validációs küszöbét kell használnia. | Hiányzó konfiguráció, modellállapot, összegzés vagy validációs küszöb esetén a teszt nem indul el; a tesztadatokon nem választ új küszöböt. | M |
| NB-EVL-003 | A végső teszt eredményeit a forrásfutástól elkülönített új futásban kell tárolni. | A tesztfutás hivatkozik a forrásfutásra, saját teszteredményeket ment, és nem írja felül a forrásfutást. | M |
| NB-EVL-004 | A rendszernek Dice- és IoU-mérőszámot kell számítania a szemantikus eredményre. | A mintánkénti eredmények és az összesítések elérhetők; az üres referencia és üres előrejelzés kezelését az alkalmazott metrikadefiníció egyértelművé teszi. | M |
| NB-EVL-005 | Elérhető referencia- és előrejelzett példánymaszk esetén a rendszernek AJI, PQ, SQ, DQ, TP, FP és FN értékeket kell szolgáltatnia. | Az objektumpárosítás egy-egy értelmű. A jelenlegi PQ szigorúan 0,5 feletti IoU-t és mohó párosítást használ; az AJI-változat pozitív IoU alapján, szintén mohón párosít. | M |
| NB-EVL-006 | A mintánkénti és összesített eredményeket megkülönböztethetően kell tárolni. | A mintánkénti CSV és az összegzés külön elérhető; az összegzés átlagai nem szerepelnek teljes adathalmazra összegzett objektumszámként. | M |
| NB-EVL-007 | A végső összehasonlításban rögzíteni kell az értékelt mintaegységet és a mérőszám változatát. | Minden közölt mérésből kiderül, hogy képkivágásra vagy teljes képre vonatkozik, milyen geometriával és összesítéssel készült. A jelenlegi kiértékelés betöltött mintákon működik; a teljes jelentési szerződés még kiegészítendő. | R |

Források: [értékelési komponensek](../../pipeline/evaluation/), [küszöbkeresés](../../pipeline/tuning/), [tesztelési alkalmazási eset](../../usecases/test.py), [mérési szerződés](../research/benchmark_contract.md).

## 7. Új képek feldolgozása

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-INF-001 | A rendszernek annotáció nélküli képfájlt vagy képkönyvtárat kell feldolgoznia mentett futás alapján. | A bemenethez nem szükséges referenciamaszk; kiválasztható a futás, a bemenet és a kimenet helye. | M |
| NB-INF-002 | Az előrejelzéshez a mentett konfigurációt, modellállapotot és az alkalmazandó küszöböt kell felhasználni. | Mentett küszöb hiányában az előrejelzés 0,5-öt használhat; kifejezett felhasználói felülbírálás megengedett. Ez a könnyítés a végső tesztre nem vonatkozik. | M |
| NB-INF-003 | Képkivágásos előrejelzéskor a rendszernek az eredeti kép méretére kell összeállítania a kimenetet. | A mentett stratégia szerinti átfedéses átlagolás vagy érvényes középrész-összeillesztés után a kimenet térbeli mérete az eredeti képével egyezik. | M |
| NB-INF-004 | A rendszernek el kell utasítania a hézagot okozó vagy érvénytelen képfelosztási geometriát. | A méretek és lépésköz pozitívak; `center_valid` esetén a bemeneti és kimeneti méret különbsége nemnegatív és páros, a lépésköz legfeljebb a kimeneti méret, és a képfelosztás nem kapcsolható ki. | M |
| NB-INF-005 | Az előrejelzésnek menthető maszkokat és az eredmény azonosításához szükséges metaadatokat kell előállítania. | Elérhető a szemantikus maszk, bekapcsolt példánykimenet esetén a példánymaszk, valamint a forrásképet, beállításokat és kimeneti útvonalakat azonosító leírás. | M |

Források: [előrejelzési alkalmazási eset](../../usecases/predict.py), [teljes képes előrejelzés](../../pipeline/inference/image.py), [képfelosztás](../../pipeline/tiling.py), [eredményexport](../../pipeline/export/).

## 8. Eredménynyilvántartás és összehasonlítás

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-RES-001 | A rendszernek minden kísérlethez azonosítható futáskönyvtárat kell létrehoznia. | A konfiguráció, modellállapot és az adott szakaszhoz tartozó mérési állományok egy futáshoz kapcsolhatók. | M |
| NB-RES-002 | A futásnak meg kell őriznie a felhasznált adatleíró állományok pillanatfelvételét. | A futásból visszakereshető az előfeldolgozott adatfelosztás leírása a teljes adathalmaz külön futásonkénti másolása nélkül. | M |
| NB-RES-003 | A rendszernek két mentett futás konfigurációs és mérési eltéréseit összehasonlító jelentést kell készítenie. | A jelentés azonosítja a két futást, mutatja az elérhető közös eredményeket és a konfigurációs eltéréseket; nem feltételez azonos körülményeket pusztán a modellnév alapján. | M |
| NB-RES-004 | Az erőforrásmérések végső közléséhez rögzíteni kell a mérési szakasz határait és környezetét. | A közölt időről és memóriaadatról kiderül a hardver, a mért szakasz és a mérési módszer. A teljes validáció ideje nem szerepelhet önmagában hálózati előrecsatolási időként. Az erőforrásnaplózás megléte még nem zárja le ezt a mérési protokollt. | R |

Források: [futáskezelés](../../utils/run_paths.py), [folyamatvezérlés](../../pipeline/runner.py), [futások összehasonlítása](../../tools/compare_runs.py), [erőforrásmérés](../../pipeline/inference/resource_monitor.py).

## 9. Felhasználói működés és szerkezeti elvárások

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-UI-001 | A grafikus felületnek külön elérhető munkafolyamatként kell kezelnie a kísérletindítást, a tesztmérést, az előrejelzést és az összehasonlítást. | A felhasználó a megfelelő nézetből indíthatja a feladatot, és hozzáfér a folyamat állapotához, illetve eredményeihez. | M |
| NB-UI-002 | A rendszernek menthető, sorrendben végrehajtott kísérletsort kell támogatnia. | A sor elemei saját konfigurációval rendelkeznek, a sor mérete a központi korlátnak megfelelő, és a végrehajtási állapot mentésre kerül. | M |
| NB-UI-003 | A parancssori tanítás alapbeállításait központi konfigurációból kell beolvasni. | A `main.py` a `config/usr_config.py` alapján indít; a külön teszt- és előrejelzési belépési pont saját dokumentált argumentumokat fogad. | M |
| NB-ARC-001 | A grafikus felület és a parancssor számítási folyamatait közös alkalmazási esetekre kell építeni. | A modell-, dekódolási és metrikaalgoritmusok a felülettől elkülönített modulokban találhatók; a felhasználói belépési pontok ezeket közös folyamatokon keresztül érik el. | M |

Források: [grafikus felület](../../gui/qml/pages/), [alkalmazási esetek](../../usecases/), [kísérletsor](../../pipeline/queueing/experiment_queue.py), [parancssori indítás](../../main.py), [központi konfiguráció](../../config/usr_config.py).

## 10. Kiadás és a végső kutatási eredmény követelményei

| Azonosító | Követelmény | Elfogadási feltétel | Állapot |
| --- | --- | --- | --- |
| NB-REL-001 | A rendszernek egy mentett futásból elkülönített előrejelzési csomagot kell exportálnia. | A csomag tartalmaz indítóprogramot, beállításokat, modellállapotot, szükséges modulokat és környezeti leírást; az eredeti munkakönyvtártól elkülönítve alkalmazható kompatibilis Python-környezetben. | M |
| NB-REL-002 | A végleges feladatprofil kiadási csomagjához rögzíteni kell az alkalmazási célt, a kimeneti elvárást, az alátámasztó méréseket és a korlátokat. | A kiválasztás indoka és felhasználási tartománya a csomaghoz rendelt leírásból megállapítható. A jelenlegi futásexport önmagában még nem teljesíti a feladatprofil teljes szerződését. | R |
| NB-STU-001 | A végső összehasonlításhoz előre rögzíteni kell a részt vevő modell–adathalmaz párokat és a tanítási keretet. | Az összehasonlítási terv tartalmazza a felosztást, korszak- vagy számítási keretet, előtanítást, modellállapot-kiválasztást és a beállításkeresés keretét. | T |
| NB-STU-002 | A végső összehasonlításnak meg kell különböztetnie a rögzített adatfelosztást a tanítás megismételhetőségétől. | Az inicializálás, adatsorrend és számítási környezet dokumentált. A 42-es felosztási kezdőérték önmagában nem szerepel teljes determinisztikus tanítás bizonyítékaként. | R |
| NB-STU-003 | A végső modellválasztást meghatározott feladatprofilok követelményei alapján kell indokolni. | Minden megtartott profilhoz tartozik szükséges kimenet, céladat, vállalt erőforráskeret és mérési bizonyíték; az eltérő szempontokat nem egy önkényes összpontszám helyettesíti. | T |
| NB-STU-004 | A végső értékelésben meg kell különböztetni a modell saját szemantikus kimenetét a példánymaszkból származtatott szemantikus eredménytől. | A közölt maszk és mérőszám eredete egyértelmű. A végső adatobjektumok és kiadási metaadatok ezt külön jelölik; az osztályozást igénylő profilhoz külön annotációs és kimeneti szerződés szükséges. | R |

Források: [kiadásexport](../../tools/export_release.py), [elfogadott profilstratégia](../decisions/0003-task-specific-pipeline-profiles.md), [összehasonlítási szerződés](../research/benchmark_contract.md), [kimeneti adattípusok](../../pipeline/contracts.py).

## 11. Korlátok és jóváhagyásra váró döntések

A követelmények nem állítanak minimális Dice-, PQ-, futásidő- vagy memóriaeredményt. Ezekhez előbb rögzíteni kell a feladatprofilt, a mérési környezetet és a konzulenssel egyeztetett elvárást. A jelenlegi modellintegrációk megléte nem egyenértékű az eredeti publikációk teljes reprodukciójával.

A gyorsítótár ellenőrzése a nyilvántartott metaadatokra támaszkodik; nem jelent minden forrásfájl tartalmára kiterjedő kriptográfiai azonossági garanciát. A csoportalapú felosztás csak a rendelkezésre álló csoportazonosítók szerinti elkülönítést biztosíthatja; hiányzó beteg- vagy tárgylemezkapcsolatot nem tud helyreállítani.

A következő egyeztetésen jóváhagyandó a kötelező mérési mátrix, a számítási keret, a típust meghatározó kimenet szükségessége és a végleges feladatprofilok köre. A részletes tesztterv és a kódlefedettség mérése későbbi, külön munkalépés.

## 12. Változásnapló

| Változat | Dátum | Változás |
| --- | --- | --- |
| 0.1 | 2026-10-22 | A jelenlegi kódból visszafejtett első, magyar nyelvű követelménytervezet; megvalósítási állapotokkal, elfogadási feltételekkel és forráshivatkozásokkal. |
