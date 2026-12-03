# Bevezetés és kutatási célkitűzések

> Készültség: Első kidolgozott változat

> Forrásállapot: 2026. október 22-én nyelvileg egységesített kézirat; a javítások a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

## A digitális patológiai képelemzés jelentősége

A patológiai diagnosztika egyik alapvető eszköze a szövetminták mikroszkópos vizsgálata, amelynek során a patológus a sejtek és a szöveti struktúrák morfológiai sajátosságai alapján azonosítja a kóros elváltozásokat. A hagyományos munkafolyamatban az üveglemezre helyezett, megfestett szövettani metszetek értékelése fénymikroszkóppal történik. A nagy felbontású tárgylemezszkennerek elterjedésével azonban lehetővé vált a teljes szövettani metszetek digitális képként történő rögzítése. Az így létrehozott teljes tárgylemezes kép, röviden WSI, olyan nagy méretű és részletességű képi reprezentáció, amely számítógépes módszerekkel tárolható, megosztható és elemezhető.

A digitalizálás önmagában nem változtatja meg a diagnosztikai feladat lényegét, ugyanakkor megteremti az automatizált és kvantitatív képelemzés feltételeit. A digitális patológiai rendszerek segítségével mérhetővé válhatnak olyan jellemzők, mint a sejtek száma, elhelyezkedése, alakja, mérete, festődési intenzitása vagy a különböző sejttípusok térbeli kapcsolata. Ezek az információk hagyományos mikroszkópos vizsgálattal is értékelhetők, azonban nagy mennyiségű minta esetén a manuális elemzés jelentős időráfordítást igényel, továbbá az értékelés eredményét befolyásolhatja a megfigyelők közötti és az ugyanazon megfigyelőn belüli variabilitás. A mesterséges intelligencián és különösen a mélytanuláson alapuló képelemzési módszerek ezért nem kizárólag a folyamat gyorsítását szolgálhatják, hanem reprodukálhatóbb és részletesebb kvantitatív eredmények előállítását is támogathatják [1–3].

A mesterséges intelligencia digitális patológiában történő alkalmazása többféle feladatot foglal magában. Ilyen lehet egy teljes metszet vagy annak részleteinek osztályozása, egy adott szöveti régió lokalizálása, a sejtek detektálása, az egyes képi objektumok szegmentálása, valamint morfológiai és térbeli jellemzők kinyerése. Ezek közül a szegmentáció kiemelt jelentőségű, mivel számos magasabb szintű képelemzési feladat számára biztosít strukturált bemenetet. Ha egy rendszer megbízhatóan képes elkülöníteni az egyes sejtmagokat a környezetüktől, akkor az eredmény felhasználható többek között sejtszámlálásra, morfometriai jellemzésre, sejttípusok osztályozására vagy a szöveti mikrokörnyezet vizsgálatára.

Az automatizált képelemzés ugyanakkor nem tekinthető a patológusi döntéshozatal egyszerű helyettesítőjének. A klinikai alkalmazhatóság feltétele nemcsak a megfelelő pontosság, hanem az általánosíthatóság, a reprodukálhatóság, a számítási hatékonyság és az eredmények értelmezhetősége is. Emiatt egy képfeldolgozó rendszer értékelésekor nem elegendő kizárólag egyetlen pontossági mutatót vizsgálni. A teljes feldolgozási folyamatot, annak korlátait és a gyakorlati alkalmazás feltételeit mérnöki szempontból is elemezni kell.

## A sejtmag-szegmentáció problémája

A hematoxilin-eozin, röviden H&E-festés a szövettani gyakorlat egyik legelterjedtebb festési eljárása. A hematoxilin elsősorban a sejtmagok nukleinsavban gazdag struktúráit jeleníti meg kékes-lilás árnyalatban, míg az eozin a citoplazma és az extracelluláris állomány különböző részeit rózsaszínes, vöröses színekkel emeli ki. A kialakuló kontraszt lehetővé teszi a sejtek és a szöveti struktúrák vizuális elkülönítését, ugyanakkor a digitális képek megjelenése jelentősen változhat a minta előkészítésétől, a festési protokolltól, a metszet vastagságától és a szkenner tulajdonságaitól függően.

Az eltérő laboratóriumi körülmények következtében ugyanazon szövettípus képei között is számottevő szín- és intenzitáskülönbségek alakulhatnak ki. További nehézséget jelentenek a mintakészítésből eredő artefaktumok, az elmosódott területek, a szöveti gyűrődések, a festéklerakódások, valamint a sejtek rendkívül változatos morfológiája. A színnormalizálás, az adatbővítés és más előfeldolgozási műveletek csökkenthetik e változékonyság hatását, de alkalmazásuk önmagában is befolyásolhatja a szegmentáció eredményét [4].

A sejtmag-szegmentáció célja annak meghatározása, hogy a vizsgált kép mely képpontjai tartoznak sejtmaghoz. A legegyszerűbb megfogalmazásban ez bináris szemantikus szegmentációs feladat, amelynek eredménye egy olyan maszk, amely elkülöníti a sejtmaghoz és a háttérhez tartozó képpontokat. A bináris maszk azonban nem feltétlenül tartalmaz információt arról, hogy két szomszédos sejtmag különálló objektumot alkot-e. Ha az egymással érintkező magok egyetlen összefüggő régióként jelennek meg, akkor a sejtek száma, mérete és alakja nem határozható meg megbízhatóan.

A példányszintű szegmentáció (instance segmentation) ezzel szemben minden egyes sejtmaghoz külön objektumazonosítót rendel. Ez összetettebb feladat, de lehetővé teszi az egyedi magok számlálását és morfológiai vizsgálatát. A példányszintű szegmentációra fejlesztett módszerek különböző reprezentációkat használhatnak. A HoVer-Net például horizontális és vertikális távolságtérképek segítségével támogatja az egymással érintkező sejtmagok szétválasztását [5], a StarDist csillagkonvex sokszögekkel közelíti az objektumok alakját [6], míg a Cellpose olyan vektormezőt tanul, amely a képpontokat a hozzájuk tartozó sejt középpontja felé irányítja [7]. Ezek az eljárások eltérő feltételezésekkel, modellstruktúrákkal és utófeldolgozási lépésekkel dolgoznak, ezért teljesítményük nemcsak a neurális hálózat architektúrájától függ.

A szegmentációs feldolgozási lánc fogalma ebben a dolgozatban a teljes képfeldolgozási folyamatot jelenti. Ide tartozik az adatok betöltése és képkivágásokra bontása, az előfeldolgozás, a színnormalizálás, az alkalmazott szegmentációs modell, az előrejelzés, az utófeldolgozás és az eredmények kiértékelése. Egy modell tehát csak egy komponense a teljes feldolgozási láncnak. Két publikáció eredményei akkor sem feltétlenül hasonlíthatók össze közvetlenül, ha mindkettő hasonló hálózati architektúrát használ, mivel eltérhet az adathalmaz, az annotációs protokoll, az adatok felosztása, a képkivágások mérete, az adatbővítés, a tanítási stratégia, az utófeldolgozás és az értékelési metrika.

A sejtmag-szegmentáció kutatásában ezért az egyik alapvető probléma az összehasonlíthatóság. A publikált módszerek gyakran különböző adathalmazokon és eltérő kísérleti protokollok mellett közölnek eredményeket. A reprodukálhatóságot tovább nehezítheti a hiányos implementációs dokumentáció, a nem elérhető tanított modell, illetve az, ha az elő- és utófeldolgozási lépések nincsenek kellő részletességgel ismertetve. Korábbi vizsgálatok rámutattak arra, hogy a digitális patológiai algoritmusok eredményeit az adatok és a futtatási környezet különbségei is jelentősen befolyásolhatják [8]. Emiatt a módszerek közötti megalapozott összehasonlításhoz közös, ellenőrzött kísérleti keretrendszer szükséges.

## A diplomamunka célja és hatóköre

A diplomamunka célja H&E-festett digitális patológiai képeken alkalmazható sejtmag-szegmentációs eljárások vizsgálata, egységes kísérleti környezetben történő összehasonlítása, valamint az összehasonlítás tapasztalatai alapján egy moduláris képfeldolgozó rendszer megtervezése és megvalósítása. A dolgozat feladatkiírása előírja a sejtmag-szegmentációra alkalmas módszerek és korlátaik feltárását, egy önállóan megtervezett rendszer létrehozását, annak objektív mérőszámokkal történő értékelését, valamint más eljárásokkal való összehasonlítását. A feladat hangsúlyozza azt is, hogy a cél nem pusztán egy működő prototípus elkészítése, hanem annak mérnöki szempontú vizsgálata és a tapasztalatokból levonható következtetések bemutatása.

A vizsgálat több, eltérő módszertani megközelítést képviselő viszonyítási alap feldolgozási lánc összehasonlítására épül. A kiindulási rendszerben egy klasszikus U-Net-alapú szemantikus szegmentációs modell mellett egy távolságtérkép-becsléssel kiegészített U-Net-változat is szerepel. Ez utóbbi a bináris sejtmagmaszk mellett olyan geometriai információt állít elő, amely a vízválasztó eljárásra épülő utófeldolgozással támogatja az egymással érintkező sejtmagok példányszintű elkülönítését. A további összehasonlítás célja olyan reprezentatív megközelítések bevonása, mint a StarDist, a HoVer-Net, a Cellpose és a CellViT. A kiválasztás célja nem a szakirodalomban megtalálható valamennyi modell kimerítő vizsgálata, hanem eltérő tervezési paradigmák közös mérési környezetben történő összehasonlítása.

A U-Net és annak változatai az orvosi képszegmentáció meghatározó alapmodelljeivé váltak [9], ezért megfelelő referenciát biztosítanak a komplexebb példányszintű szegmentációs rendszerek számára. A StarDist [6], a HoVer-Net [5] és a Cellpose [7] eltérő módon reprezentálják az egyedi objektumok geometriáját, míg a CellViT [21] transzformer-alapú megközelítést képvisel.

A dolgozat nem teljes diagnosztikai rendszer létrehozását célozza. A vizsgálat középpontjában a sejtmagok lokalizálása és szegmentálása áll, nem pedig betegségek automatikus diagnosztizálása vagy daganatok klinikai osztályozása. A szegmentáció eredménye ugyanakkor alapot biztosíthat későbbi morfológiai, klasszifikációs vagy térbeli elemzési feladatok számára.

A feldolgozási láncok összehasonlítása során egységes adatkezelési és értékelési protokoll alkalmazása szükséges. A teljesítmény értékelése pixel- és objektumszintű mérőszámok segítségével történik. A Dice-együttható és az Intersection over Union a becsült és referencia-maszkok területi átfedését jellemzi, ugyanakkor önmagukban nem írják le megfelelően az egyedi sejtmagok detektálását és szétválasztását. Példányszintű szegmentáció esetén ezért olyan objektumérzékeny mérőszámok alkalmazása is szükséges, mint az Aggregated Jaccard Index és a Panoptic Quality.

A pontosság mellett a futási idő, a memóriahasználat, a modell komplexitása és a reprodukálhatóság vizsgálata is fontos. Ezzel elkerülhető, hogy a „jobb” feldolgozási lánc fogalma kizárólag egyetlen pontossági mutatóhoz kapcsolódjon. Egy valamivel kisebb pontosságú, de lényegesen gyorsabb vagy kisebb memóriaigényű megoldás bizonyos alkalmazási környezetekben kedvezőbb kompromisszumot jelenthet.

## Kutatási kérdések és hipotézisek

A diplomamunka az alábbi kutatási kérdésekre keresi a választ.

K1. Milyen komponenseket és kísérleti feltételeket kell egységesíteni ahhoz, hogy eltérő sejtmag-szegmentációs feldolgozási láncok teljesítménye megalapozottan összehasonlítható legyen?

K2. Milyen előnyökkel és korlátokkal rendelkezik a bináris szemantikus szegmentáció a példányszintű szegmentációhoz képest H&E-festett patológiai képeken?

K3. Milyen mértékben befolyásolják a szegmentáció eredményét a teljes feldolgozási lánc modellarchitektúrán kívüli elemei, különösen a színnormalizálás, az adatbővítés és az utófeldolgozás?

K4. Hogyan változik a vizsgált módszerek sorrendje, ha a pontosság mellett a futási időt, a memóriaigényt, a robusztusságot és a reprodukálhatóságot is figyelembe vesszük?

K5. Mely validált feldolgozási lánc felel meg legjobban az eltérő feladatspecifikus követelményeknek, például a gyors szemantikus, a kiegyensúlyozott példányszintű, a pontosságorientált példányszintű vagy a típust is szolgáltató sejtmag-szegmentációnak?

A kutatási kérdésekhez az alábbi munkahipotézisek kapcsolódnak.

H1. Az egységes adathalmazon és azonos mérési protokoll szerint elvégzett összehasonlítás eltérő következtetéshez vezethet, mint a publikációkban külön-külön közölt eredmények egyszerű rangsorolása.

H2. Az előfeldolgozási és utófeldolgozási lépések hatása nem független az alkalmazott modelltől, ezért ugyanaz a komponens különböző architektúrák mellett eltérő mértékű javulást eredményezhet.

H3. Az az egyedi objektumok elkülönítésére épülő reprezentációk a vizsgált sűrű, érintkező sejtmagokat tartalmazó mintákon kedvezőbb objektumszintű eredményt adhatnak, mint a bináris U-Net és összefüggőkomponens-képzés kiindulási párosa. A feltételezés a konkrét adatokra és konfigurációkra vonatkozik, nem minden példányszintű modell általános felsőbbrendűségére.

H4. A vizsgált feldolgozási láncok között várhatóan pontossági és erőforrás-kompromisszumok jelennek meg. Eltérő feladatkövetelmények esetén ezért több, összehasonlító mérési eredményekkel indokolt profil lehet szükséges. Ha a mért tartományban mégis egyetlen konfiguráció teljesít minden vizsgált követelményt a legkedvezőbben, ezt az eredményt is el kell fogadni.

A hipotézisek vizsgálatához nem elegendő kizárólag a teljes feldolgozási láncok végső eredményeit összevetni. Szükség van olyan komponensvizsgálatokra is, amelyek során egy időben csak egy komponenst változtatunk meg. Így elkülöníthető például a színnormalizálás, az utófeldolgozás vagy egy módosított veszteségfüggvény önálló hatása.

## A dolgozat saját hozzájárulása

A diplomamunka saját hozzájárulása elsősorban nem egy teljesen új neurális hálózati architektúra létrehozása, hanem egy reprodukálható és moduláris sejtmag-szegmentációs összehasonlító mérési keretrendszer kialakítása. A rendszer célja, hogy eltérő szegmentációs feldolgozási láncok közös adatkezelési, futtatási és értékelési környezetbe kerüljenek. A modellfüggetlen komponensek újrafelhasználhatók, miközben a modellek működését meghatározó tanítási célértékek, veszteségfüggvények, kimeneti reprezentációk és dekódolók összetartozó egységet alkotnak.

A megvalósított keretrendszer elkülönített komponensekben kezeli az adatok előkészítését, a tanítást, a modellt, az utófeldolgozást, az értékelést és az előrejelzést. Ez a felépítés lehetővé teszi, hogy azonos körülmények között vizsgálható legyen több modell ugyanazon adatokon, vagy ugyanazon modell eltérő elő- és utófeldolgozási beállításokkal.

A rendszer több, eltérő felépítésű patológiai adathalmaz kezelését támogatja. Az adathalmazok eltérő mappastruktúráját és annotációs formátumát adathalmaz-specifikus adatértelmező modulok kezelik. Az előfeldolgozott adathalmazok állapotának visszakövethetőségét leíró állományokra épülő nyilvántartás támogatja, amely rögzíti többek között a felhasznált forrásfájlokat, a konfigurációt, az adatfelosztást és a képfelosztás beállításait. Ez lehetővé teszi annak eldöntését is, hogy egy korábban előfeldolgozott adathalmaz újragenerálása szükséges-e.

A kísérletek reprodukálhatóságát külön konfigurációkezelés, futásazonosítók, mentett konfigurációk és automatikus eredményrögzítés támogatja. A rövid komponenskódok segítik az azonosítást, de a teljes kísérleti feltételt a mentett konfiguráció és a kapcsolódó leíró állomány írja le; a könyvtárnév önmagában nem elegendő a reprodukcióhoz.

A munka további hozzájárulása a szemantikus és példányszintű szegmentációs eredmények egységes értékelése. A pixelalapú Dice és IoU mellett objektumszintű metrikák, például AJI, PQ, SQ és DQ is alkalmazhatók, valamint külön rögzíthetők a TP, FP és FN objektumszámok. Az eredmények összehasonlítására szolgáló eszköz a konfigurációs különbségeket és a fő metrikákat együttesen jeleníti meg.

A bináris U-Net mellett egy távolságtérkép-kimenettel kiegészített U-Net-változat is kialakításra került. Ennek célja annak vizsgálata, hogy a szemantikus sejtmagmaszk mellett tanult geometriai információ milyen mértékben javítja az egymással érintkező sejtmagok példányszintű elkülönítését. A bináris U-Net esetében az egyedi objektumok az összefüggő komponensek egyszerű elemzésére épülő feldolgozással képezhetők, míg a távolságtérkép-alapú megoldás vízválasztó algoritmust alkalmaz.

A keretrendszer nemcsak tanításra és összehasonlító mérésre, hanem annotáció nélküli új képek előrejelzésére is alkalmas. Az előrejelzési folyamat szemantikus és példánymaszkokat, valószínűségi térképeket, távolságtérképeket, valamint a forrásképre rávetített szemléltető ábrákat képes előállítani. A rendszer kiadási csomag formában is exportálható, külön indítóprogrammal és konfigurációs fájllal.

A cél nem egy minden szempontból legjobb megoldás kijelölése, hanem annak feltárása, hogy az egyes feldolgozási láncok milyen kompromisszumokat képviselnek a pontosság, a példányszintű szétválasztási képesség, a számítási igény, a robusztusság és az integrálhatóság között. Az összehasonlító vizsgálat eredményeiből ezért több, explicit követelményhez kötött feldolgozási és kiadási profil választható ki, például gyors szemantikus vagy pontosságorientált példányszintű szegmentációs feladatra.

## A dolgozat felépítése

A dolgozat második fejezete egységes irodalmi áttekintésben mutatja be a digitális patológia, a H&E-festés és a sejtmag-szegmentáció szakmai hátterét. Ismerteti a patológiai képek változékonyságának fő forrásait, a szemantikus és példányszintű szegmentáció közötti különbségeket, valamint a sejtmag-szegmentáció legfontosabb mérnöki kihívásait. Ezt követően áttekinti a klasszikus és mélytanuláson alapuló szegmentációs módszereket, az objektumreprezentációkat, a transzformer- és alapmodellekre épülő megközelítéseket, az elő- és utófeldolgozási eljárásokat, a nyilvánosan hozzáférhető adathalmazokat és az alkalmazható értékelési metrikákat. A fejezet végén bemutatásra kerül a módszerek közvetlen összehasonlíthatóságának problémája és a szakirodalomból azonosítható kutatási rés.

A harmadik fejezet határozza meg a kutatási módszertant és az összehasonlítási keretrendszert. Bemutatja a vizsgált feldolgozási láncok kiválasztási szempontjait, a rögzített és változó komponenseket, az adathalmazok kezelését és felosztását, a mérési protokollt, valamint a reprodukálhatósági követelményeket.

A negyedik fejezet ismerteti a saját rendszer követelményeit és tervezését. Külön tárgyalja a moduláris feldolgozási architektúrát, a konfigurációkezelést, az adathalmaz- és futásleíró állományokat, valamint az előfeldolgozási, tanítási, utófeldolgozási és értékelési komponensek kapcsolatát.

Az ötödik fejezet a rendszer konkrét megvalósítását dokumentálja. Bemutatja az adathalmaz-értelmezőket, mind a hat modellcsalád integrációját, a modellfüggő tanítást és dekódolást, a küszöbérték-keresést, az objektumrekonstrukciót, a metrikaszámítást, a kísérletek összehasonlítását, valamint az előrejelzés és a kiadási csomag készítésének folyamatát.

A hatodik fejezet a kísérleti tervet és az eredményeket ismerteti. Ebben kapnak helyet az alapeljárások összehasonlításai, a komponensvizsgálatok, a szemantikus és példányszintű metrikák, a számítási igény vizsgálata, valamint a reprodukálhatósági és általánosíthatósági elemzések.

A hetedik fejezet összegzi a munka fő következtetéseit, míg a nyolcadik fejezet a rendszer alkalmazhatóságát, korlátait és továbbfejlesztési lehetőségeit tárgyalja.
