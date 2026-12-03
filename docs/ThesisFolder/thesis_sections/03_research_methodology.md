# Kutatási módszertan és összehasonlítási keretrendszer

> Készültség: Kidolgozás alatt; a kóddal összevetett módszertani változat, 2026. október 21.

> Forrásállapot: 2026. október 22-én nyelvileg egységesített kézirat; a javítások a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

A szakirodalmi áttekintés alapján a sejtmag-szegmentációs módszerek közvetlen összehasonlítása több okból sem tekinthető triviális feladatnak. A publikált eredményeket nemcsak az alkalmazott modellarchitektúra, hanem az adathalmaz, az adatfelosztás, az előfeldolgozás, az adatbővítés, a képkivágások kialakítása, az utófeldolgozás és az értékelési protokoll is jelentősen befolyásolhatja. Emiatt két módszer közötti teljesítménykülönbség nem feltétlenül vezethető vissza kizárólag a neurális hálózat felépítésére.

A dolgozat módszertani célja ezért egy olyan egységes összehasonlítási keretrendszer kialakítása, amelyben a különböző sejtmag-szegmentációs feldolgozási láncok közös szabályok szerint vizsgálhatók. A keretrendszerben külön kezelendő az adat-előkészítés, az előfeldolgozás, a modell, az utófeldolgozás, az értékelés és a futtatási környezet. Ez lehetővé teszi annak elkülönítését, hogy egy adott teljesítménykülönbség mely komponenshez vagy tervezési döntéshez kapcsolható.

A vizsgálat nem kizárólag a szegmentációs pontosság meghatározására törekszik. A pixel- és példányszintű metrikák mellett figyelembe kell venni a számítási költséget, a memóriaigényt, a reprodukálhatóságot és az eltérő adatforrásokon mutatott stabilitást is. A módszertan célja ennek megfelelően nem egyetlen abszolút értelemben vett „legjobb” modell kijelölése, hanem az egyes megoldások által képviselt pontosság–robusztusság–számítási költség kompromisszum feltárása.

A fejezet először meghatározza az összehasonlítás tárgyát és a feldolgozási láncok kiválasztásának szempontjait, majd elkülöníti azokat a komponenseket, amelyeket a korrekt összehasonlító vizsgálat érdekében rögzíteni szükséges azoktól, amelyek a vizsgálat során tudatosan változtathatók. A további alfejezetek részletesen tárgyalják az adathalmazok felosztását, az értékelési metrikákat, a számítási költség mérését és a reprodukálhatósági követelményeket.

## Az összehasonlítás célja és tárgya

A vizsgálat központi tárgya nem önmagában a neurális hálózati modell, hanem a teljes sejtmag-szegmentációs feldolgozási lánc. A feldolgozási lánc ebben a dolgozatban az adatok betöltésétől és előkészítésétől kezdődően a modell előrejelzésén és az utófeldolgozáson keresztül egészen a végső szegmentációs eredmény kiértékeléséig tartó folyamatot jelenti.

Ez a megközelítés azért szükséges, mert ugyanaz a modell eltérő környezetben és eltérő feldolgozási komponensekkel lényegesen különböző eredményt adhat. A színnormalizálás, az adatbővítés, a képkivágás-készítési stratégia, a kimeneti küszöbérték vagy az objektumképzéshez alkalmazott utófeldolgozás egyaránt hatással lehet a végső szegmentációra. A szakirodalomban közölt eredmények ezért csak korlátozottan hasonlíthatók össze akkor, ha az egyes publikációk eltérő adatforrásokat és mérési protokollokat alkalmaznak.

A dolgozat összehasonlítási keretrendszere három, egymást kiegészítő vizsgálati szintre épül.

Az első szint a teljes feldolgozási láncok összehasonlítása. Ebben az esetben az egyes módszerek a saját működésükhöz szükséges modell- és utófeldolgozási stratégiával kerülnek alkalmazásra, ugyanakkor az értékelés közös adathalmazokon és azonos metrikák alapján történik. Ennek célja annak meghatározása, hogy az eltérő szegmentációs paradigmák milyen gyakorlati teljesítményt nyújtanak közös kísérleti környezetben.

A második szint a komponensszintű, kontrollált vizsgálat. Ennek során egy kiválasztott feldolgozási lánc egyetlen komponense módosul, miközben a többi feltétel változatlan marad. Ilyen kísérlet lehet például a színnormalizálás alkalmazása vagy elhagyása, eltérő utófeldolgozási módszer használata, a bináris és távolságtérkép-kimenet összehasonlítása, illetve különböző képfelosztási vagy küszöbérték-beállítások vizsgálata. Ez a komponensenkénti megközelítés lehetővé teszi annak elemzését, hogy egy teljesítményváltozás konkrétan mely feldolgozási komponenshez kapcsolható.

A gyakorlati összehasonlító vizsgálat kiindulási pontját egy bináris U-Net és egy távolságtérkép-becsléssel kiegészített U-Net-változat alkotja. A bináris U-Net szemantikus sejtmagmaszkot állít elő, amelyből az összefüggő komponensek egyszerű elkülönítésével képezhetők egyedi objektumok. A DistanceMapUNet ezzel szemben a szemantikus előrejelzés mellett egy geometriai távolságtérképet is becsül, amely a vízválasztó eljárásra épülő utófeldolgozással használható az egymással érintkező sejtmagok elkülönítésére.

A közös PyTorch-környezetben a StarDist, HoVer-Net, Cellpose és CellViT modellcsalád integrációja is rendelkezésre áll. Ez lehetővé teszi a szemantikus, távolságtérkép-alapú, sokszög-alapú, vektormező-alapú és transzformer-alapú megközelítések vizsgálatát. A szoftveres integráció megléte azonban különbözik a referenciaeredmények reprodukciójától: a végső összehasonlításba csak dokumentált konfigurációval és ellenőrzött mérési feltételekkel rendelkező futás vonható be.

A harmadik szint a feladatspecifikus kiválasztás. Az összehasonlítás és az ellenőrzött komponensvizsgálatok eredményeit egy konkrét feladat kimeneti és erőforrás-követelményeihez kell viszonyítani. A kiválasztás eredménye egy teljes, rögzített feldolgozási profil lehet, például bináris maszkkészítéshez vagy egyedi sejtmagok számlálásához. Ez a szint kapcsolja össze az összehasonlító vizsgálatot a saját rendszer tervezési döntéseivel.

Az összehasonlítás során a „jobb” fogalma nem rendelhető egyetlen mérőszámhoz. A szemantikus pontosság mellett az egyedi objektumok megfelelő detektálását és szétválasztását, a futási időt, az erőforrásigényt és a különböző adatforrásokon mutatott stabilitást is figyelembe kell venni. Ez összhangban áll a dolgozat korábban megfogalmazott kutatási kérdéseivel, amelyek a pontosságon túl a robusztusságot, a memóriaigényt és a reprodukálhatóságot is vizsgálják.

## A vizsgált feldolgozási láncok kiválasztási szempontjai

A sejtmag-szegmentáció szakirodalmában nagyszámú modell és modellváltozat található, ezért a dolgozat keretei között ezek teljes körű összehasonlító mérése nem reális cél. A kiválasztás elsődleges szempontja ezért nem a lehető legtöbb modell integrálása, hanem olyan reprezentatív megoldások bevonása, amelyek eltérő szegmentációs paradigmákat képviselnek.

A kiválasztás során több feltételt kell figyelembe venni. Az egyik legfontosabb szempont a módszertani eltérés. Két, csak kisebb architekturális részletekben különböző modell összehasonlítása kevesebb információt szolgáltathat, mint két eltérő objektumreprezentációra épülő módszer vizsgálata. Emiatt előnyt élveznek azok a feldolgozási láncok, amelyek eltérő módon közelítik meg a példányszintű szegmentáció problémáját.

További fontos szempont a H&E-festett patológiai mintákon való relevancia. A kiválasztott módszernek közvetlenül histopatológiai képekre kell készülnie, vagy olyan általános sejtszegmentációs rendszernek kell lennie, amely megfelelően alkalmazható H&E-festett mintákon.

A reprodukálhatóság és hozzáférhetőség szintén meghatározó kiválasztási feltétel. Előnyt jelentenek azok a módszerek, amelyekhez nyilvános implementáció, megfelelő dokumentáció, esetleg előtanított súlyok is rendelkezésre állnak. Egy kizárólag publikációban leírt, de reprodukálható implementációval nem rendelkező rendszer bevonása jelentősen növelheti annak kockázatát, hogy az összehasonlítás valójában az újraimplementálás minőségét, nem pedig az eredeti módszert értékeli.

A módszernek technikailag integrálhatónak kell lennie a közös összehasonlító mérési környezetbe. Ez azt jelenti, hogy az előrejelzéseit olyan formára kell tudni alakítani, amelyből közös szemantikus vagy példánymaszk állítható elő, és amelyen ugyanazok az értékelési metrikák alkalmazhatók.

Szintén fontos szempont a számítási megvalósíthatóság. A dolgozatban alkalmazott módszereknek a rendelkezésre álló hardveren ésszerű időn belül taníthatónak vagy futtathatónak kell lenniük. Ez nem jelenti azt, hogy kizárólag kis modellek vizsgálhatók, de az extrém erőforrásigényű rendszerek bevonása csak akkor indokolt, ha módszertanilag lényeges új kategóriát képviselnek.

E szempontok alapján az összehasonlító vizsgálat hat modellcsalád köré szerveződik:

| Modellcsalád | A vizsgált reprezentáció szerepe | Összehasonlítási határ |
| --- | --- | --- |
| Bináris U-Net | Szemantikus előtérbecslés, összefüggő komponensekből képzett objektumok | Belső szemantikus viszonyítási alap |
| DistanceMapUNet | Szemantikus és tanult távolságtérkép, vízválasztó-alapú rekonstrukció | Belső, az egyedi objektumokra vonatkozó információt használó viszonyítási alap |
| StarDist | Objektumvalószínűség és sugárirányú távolságok | Referenciaillesztett PyTorch-változat |
| HoVer-Net | Sejtmag-előtér és horizontális/vertikális térképek | Szegmentációra korlátozott referenciaillesztett változat |
| Cellpose v3 | Sejtvalószínűség és kétdimenziós áramlási mező | A dokumentált v3-integráció, nem tetszőleges Cellpose-kiadás |
| CellViT-256 HV | Transzformer-jellemzők, bináris és HV-kimenet | Elsődlegesen bináris/HV-profil; a típusfelügyelet külön feltétel |

A bináris U-Net egyszerű és jól értelmezhető szemantikus viszonyítási alap. A DistanceMapUNet azt vizsgálja, hogy a tanult geometriai információ mennyiben javítja az objektumképzést. A StarDist explicit objektumgeometriát használ [6], a HoVer-Net tanult horizontális és vertikális távolságinformációval választja szét az érintkező sejtmagokat [5], a Cellpose vektormező-alapú példányszintű reprezentációt alkalmaz [7], míg a CellViT transzformer-alapú irányt képvisel [21].

A kiválasztott készlet így nem pusztán hat különböző modellt jelent, hanem hat eltérő vagy részben eltérő tervezési stratégiát. Ez a dolgozat kutatási céljai szempontjából informatívabb összehasonlítást tesz lehetővé, mint nagyszámú, egymáshoz nagyon hasonló modellvariáns bevonása.

A vizsgált eljárások köre a megvalósítás előrehaladtával technikai okból módosulhat, ha valamely módszer nem integrálható megbízhatóan vagy reprodukálhatóan. Ilyen esetben a helyettesítő megoldás kiválasztásánál ugyanazokat a módszertani és reprodukálhatósági szempontokat kell alkalmazni.

## A rögzített és változó feldolgozási komponensek

A különböző sejtmag-szegmentációs feldolgozási láncok korrekt összehasonlításához egyértelműen el kell különíteni azokat a komponenseket, amelyeket a kísérletek során rögzíteni kell, azoktól, amelyek a módszer saját működésének részeként vagy kontrollált kísérleti változóként eltérhetnek.

Nem célszerű minden feldolgozási láncra teljesen azonos elő- és utófeldolgozást kényszeríteni. Egyes modellek működési elvéhez szervesen hozzátartozik egy speciális kimeneti reprezentáció vagy utófeldolgozás. A HoVer-Net például saját horizontális és vertikális térképeket állít elő [5], a StarDist sokszög alakú objektumjelölteket állít elő, majd az átfedő jelöltek közül kiválasztja a legvalószínűbbeket [6]. A Cellpose ezzel szemben tanult vektormező alapján különíti el az egyes sejtmagokat [7]. E módszerspecifikus lépések elhagyása vagy egységes utófeldolgozással való helyettesítése már az eredeti eljárások működési elvét módosítaná.

Az összehasonlító vizsgálatban ezért a rögzítés elsődlegesen az értékelési körülményekre vonatkozik.

Rögzítendő komponens a felhasznált tanítási, validációs és tesztadatok konkrét összetétele. Ugyanazon összehasonlító futások esetén az egyes feldolgozási láncoknak azonos mintákon kell tanulniuk és azonos mintákon kell értékelésre kerülniük, amennyiben ezt a modell működése lehetővé teszi. A felosztásnak determinisztikusnak és visszakövethetőnek kell lennie.

Rögzítendő az értékelési metrikák implementációja is. A Dice, IoU, AJI, PQ, SQ, DQ, TP, FP és FN értékeket ugyanazon kódnak és ugyanazon objektumpárosítási szabályoknak kell kiszámítania minden feldolgozási lánc esetében. Ez különösen fontos, mivel azonos nevű példányszintű metrikák implementációi között is lehetnek kisebb eltérések.

Az általános kiindulási képkivágás 256 × 256 pixel, de ez nem kényszeríthető minden modellre változatlan bemeneti és kimeneti méretként. A HoVer-Net fast geometriája 256 × 256-os bemenethez 164 × 164-es érvényes kimenetet, original geometriája 270 × 270-es bemenethez 80 × 80-as kimenetet rendel. Itt a középső érvényes régiók összeillesztése szükséges. Az azonos bemeneti és kimeneti méretű modellek átfedő kivágásainak kimenete átlagolható. A kivágás méretét, az eltolást, a kimeneti látómezőt és a képszéli kiegészítést ezért együtt kell dokumentálni. Az eltérő geometriából származó mérési tartomány nem kezelhető hallgatólagosan azonos feltételként.

Rögzíteni kell továbbá a futtatási hardverkörnyezetet, különösen akkor, amikor a modellek előrejelzési idejét és memóriaigényét hasonlítjuk össze. A sebességmérések csak akkor értelmezhetők közvetlenül, ha azonos hardveren, lehetőség szerint azonos kötegmérettel és egységes időmérési protokoll szerint történnek.

A reprodukálhatóság érdekében a pszeudovéletlen folyamatokhoz használt véletlenszám-generátor kezdőértékét is rögzíteni kell. Ez érintheti az adatok keverését, egyes adatbővítéseket, a súlyok inicializálását és az adatszeparációt. A végleges kísérletekben több kezdőérték alkalmazása is indokolt lehet annak meghatározására, hogy a megfigyelt teljesítménykülönbségek mennyire stabilak.

A közös értékelési körülmények mellett vannak olyan komponensek, amelyek az adott eljárástól függően változhatnak. Ide tartozik maga a modellarchitektúra, annak saját kimeneti reprezentációja, az architektúrához szorosan kapcsolódó veszteségfüggvény, valamint a módszer működéséhez szükséges speciális utófeldolgozás.

Az előfeldolgozás szintén kétféleképpen kezelhető. A referenciaillesztett feldolgozási láncok összehasonlításában egy modell megtarthatja a működéséhez indokolt saját előfeldolgozási stratégiáját. Kontrollált komponensvizsgálatban ugyanakkor ugyanazon modell különböző előfeldolgozási beállításokkal is futtatható. Ilyen vizsgálati változó lehet például a színnormalizálás alkalmazása vagy elhagyása; egy kísérleti változó megnevezése azonban még nem jelenti annak implementáltságát.

Hasonló elv vonatkozik a küszöbérték kiválasztására. A valószínűségi szemantikus kimenetet előállító modelleknél a rögzített 0,5 küszöb nem feltétlenül biztosít korrekt összehasonlítást, mert a különböző modellek kimenetei eltérően kalibráltak lehetnek. A rendszer ezért egységes küszöbkeresési szabályt alkalmazhat, amely a validációs adatokon meghatározott célmetrika alapján választja ki a küszöböt. A teszt- vagy végső értékelési halmaz közvetlen használata küszöboptimalizálásra kerülendő, mert az adat-szivárgást és optimista teljesítménybecslést eredményezne.

A módszertan tehát nem azt jelenti, hogy minden feldolgozási lánc minden komponensét azonosra kell állítani. A cél inkább az, hogy az összehasonlítás szempontjából releváns körülmények legyenek közösek, miközben az egyes módszerek működéséhez tartozó saját komponensek megmaradhatnak.

Ez két külön kísérleti logikát eredményez:

Referenciaillesztett modell- és feldolgozás összehasonlítása: a módszerek a saját, szakmailag indokolt elő- és utófeldolgozási lépéseikkel futnak a közös keretrendszerben, közös adatokon és közös értékeléssel. Ez nem a teljes eredeti szoftverkörnyezet eredeti környezetben végzett reprodukciója.

Kontrollált komponensvizsgálat: ugyanazon feldolgozási lánc egyetlen paramétere vagy komponense változik, miközben a többi feltétel rögzített.

A két megközelítés együttes alkalmazása lehetővé teszi annak elkülönítését, hogy melyik teljes feldolgozási lánc teljesít jobban a gyakorlatban, illetve hogy az eredménykülönbség mely konkrét komponensekből származik.

## Adathalmazok és adatszeparáció

Az összehasonlító vizsgálat a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, NuInsSeg és Lizard adathalmazokat kezeli. Az adatszeparáció két stratégiát különböztet meg. Az `official` stratégia megőrzi a publikált vagy a projektben leképezett eredeti adatrészek szerepeiet: a PanNuke három adatrésze rendre tanítási, validációs és tesztszerepet kap, míg a CoNSeP és a CPM17 eredeti teszthalmaza megmarad, a natív tanítóhalmaz pedig tanítási és validációs részre oszlik. Ha egy adathalmaz nem rendelkezik használható eredeti adatrészek szerepeikel, determinisztikus generált felosztás készül.

A `generated` stratégia az adott forrásadathalmaz mintáit újraegyesíti, majd csoportszinten 70/15/15 arányú tanítási, validációs és teszthalmazt hoz létre, rögzített, 42-es kezdőérték mellett. A csoportszintű szeparáció célja, hogy ugyanahhoz a beteghez, tárgylemezhez vagy eredeti képhez tartozó kivágások ne kerülhessenek különböző szerepekbe. A validációs halmaz szolgál a küszöbök és más kiválasztási paraméterek beállítására; a teszthalmaz csak a már rögzített konfiguráció végső mérésére használható. A konkrét mintalistát és az előfeldolgozás paramétereit adathalmaz-leíró állomány rögzíti, így a felosztás és a gyorsítótár érvényessége utólag is ellenőrizhető.

Az adathalmazok közötti összevetésben azonos pixelméretű kivágás nem feltétlenül fed le azonos fizikai szövetterületet. A forrás felbontását vagy mikrométer/pixel értékét ezért az adathalmazleltár részeként kell kezelni. Ha fizikai skálára történő újramintavételezés készül, annak célskálája és a maszkcímkéket megőrző transzformációja a feldolgozási lánc része. Ismeretlen skála esetén a következtetés az adott képi felbontásra korlátozódik; a rendszer nem feltételezhet dokumentálatlan skálaegyezést.

A tanítási adatbővítés kizárólag a tanítási szerep mintáira alkalmazható. A jelenlegi alapkonfiguráció kikapcsolt állapotú, előre mentett geometriai változatokat kínál; ez különbözik a tanítás közbeni véletlen színbeli adatbővítéstől. A végső protokollnak meg kell neveznie az alkalmazott változatokat, mert az adatbővítés a mintaszámot és a tanítási ciklusonkénti költséget is módosítja. Külön adathalmazon végzett mérés csak akkor tekinthető külső általánosíthatósági vizsgálatnak, ha az ottani címkék sem a tanításban, sem a konfiguráció kiválasztásában nem vettek részt.

## Értékelési szempontok és metrikák

A szemantikus szegmentáció minőségét a Dice-együttható és az Intersection over Union mutatja. A példányszintű értékeléshez az Aggregated Jaccard Index, a Panoptic Quality, valamint annak Detection Quality és Segmentation Quality komponensei használhatók. A párosítás eredményéből a valódi pozitív, hamis pozitív és hamis negatív objektumszám, továbbá szükség esetén precizitás, visszahívás és F1 érték is képezhető.

A példányszintű modellek szemantikus értékelésénél külön kell választani a modell saját szemantikus ágából küszöbölt `native_semantic_mask` eredményt és a végső példánymaszkból, az `instance_mask > 0` szabállyal származtatott `instance_derived_semantic_mask` eredményt. A két nézet nem cserélhető fel hallgatólagosan, mert az objektumrekonstrukció jelölteket törölhet, objektumokat választhat szét és módosíthatja a határvonalakat. Osztálytudatos metrika csak olyan adathalmazokon alkalmazható, amelyek annotációi és taxonómiája ehhez összeegyeztethető.

A szemantikus metrikák értelmezéséhez legyen P az előre jelzett, G pedig a referencia-előtér képponthalmaza. Ekkor a Dice értéke 2|P ∩ G| / (|P| + |G|), az IoU értéke pedig |P ∩ G| / |P ∪ G|. A megvalósítás kis numerikus stabilizáló tagot alkalmaz, és két üres maszkra 1 értéket ad. A magas szemantikus átfedés önmagában nem igazolja a helyes objektumszétválasztást: két érintkező sejtmag összeolvadása kevés képpontot változtathat meg, miközben a sejtszámot már elrontja.

Az objektumszintű mérés a referencia- és becsült címkék közötti átfedési táblából indul. A jelenlegi PQ-implementáció a 0,5-nél szigorúan nagyobb IoU-jú párokat csökkenő IoU szerint, egy-egy megfeleltetéssel választja ki. A párosított objektumok száma TP, a pár nélkül maradt előre jelzett objektumoké FP, a pár nélkül maradt referenciaobjektumoké FN. A DQ = TP / (TP + 0,5FP + 0,5FN), az SQ a párosított objektumok átlagos IoU-ja, a PQ pedig ezek szorzata. Két objektummentes kép esetén a megvalósítás mindhárom minőségi mutatóra 1-et ad; nem üres, de helyes pár nélküli esetben SQ és PQ értéke 0.

Az AJI-ként tárolt mutató a párosított objektumok összes metszetét osztja az összes párosított unió és a párosítatlan objektumterületek összegével. A jelenlegi kód pozitív IoU-jú párokat választ mohó, egy-egy párosítással. Ezt az implementációs változatot a mérés részeként rögzíteni kell, mert az AJI elnevezés önmagában nem bizonyítja a szakirodalmi vagy eredeti kódokkal való azonosságot. A közös implementáció belső összehasonlíthatóságot biztosít, de a publikált számokkal való közvetlen összevetéshez külön metrikaegyeztetés szükséges.

Az értékelés egysége a jelenlegi adathalmaz-alapú útvonalon a betöltött minta. Ha az előfeldolgozás képkivágásokat mentett, akkor a metrika kivágásonként készül, és az összesítés a mintánkénti értékek számtani átlaga. A TP, FP és FN összesítő mezői is átlagot, minimumot és maximumot tartalmazhatnak; ezek nem teljes adathalmazra összegzett objektumszámok. Az átlagos SQ és átlagos DQ szorzata általában nem azonos az átlagos PQ-val. A kivágások külön értékelése átfedés esetén többször is számításba veheti ugyanazt a szövetrészletet, és a képszéli objektumtöredékek is befolyásolják a mérést.

A teljes képre összeillesztett előrejelzés ezért külön értékelési protokoll. Az előrejelzésben rendelkezésre álló összeillesztés nem jelenti automatikusan, hogy a korábbi összehasonlító mérési eredmények teljesképes mérések. Az eredménytáblákban szerepelnie kell a mérési egységnek, a mintaszámnak, a geometriának és az aggregálásnak. Átfedő kivágások nem tekinthetők egymástól független betegeknek vagy képeknek; megbízhatósági intervallum későbbi számításakor az eredeti kép vagy az elérhető magasabb szintű csoport legyen a mintavétel alapja.

Az automatikus validáció jelenleg az átlagos Dice szerint választ valószínűségi küszöböt adaptív intervallumkereséssel. Ez véges keresés, nem a globális optimum bizonyítása, és nem jelent PQ szerinti vagy többparaméteres automatikus optimalizálást. A keresés a példányszintű metrikák kiírását elhagyja, de az objektumokból származtatott szemantikus nézethez a modellhez tartozó rekonstrukció továbbra is szükséges lehet. A többi paraméter, például az NMS-küszöb vagy a vízválasztó eljárás jelölőrégióinak küszöbe, a mentett konfiguráció része; külön vizsgálatban csak a validációs adatok alapján változtatható. A végső tesztfutás már rögzített küszöböt követel meg.

## Számítási költség és erőforrásigény mérése

A pontossági eredmények mellett külön mérendő a hálózat előrecsatolási ideje, a dekódolás és utófeldolgozás ideje, valamint a teljes előrejelzési folyamat időigénye. A mérés kiegészíthető a képkivágás- vagy képátbocsátással, a teljes adathalmaz feldolgozási idejével, a maximális GPU-memóriaigénnyel, a paraméterszámmal és a mentett modell méretével. Az összehasonlíthatóság érdekében a hardvert, a számítási eszközválasztási szabályt, a kötegméretet, a bemelegítési eljárást és azt is rögzíteni kell, hogy az időadat tartalmazza-e a fájlműveletek és az előfeldolgozás költségét.

A jelenlegi validációs szolgáltatás erőforrás-monitorozása az előrejelzésen kívül a küszöbkeresést, a végső pontozást és a bekapcsolt vizualizációt is körülveszi. Az így mért szakaszidő nem nevezhető tiszta modell-előrejelzési időnek. A végleges sebesség-összehasonlításban azonos mérési határokat, bemelegítő lépéseket és GPU-szinkronizálást kell alkalmazni; a keresési költség és a diagnosztikai ábrakészítés külön közlendő. Az időszakosan mintavett memóriaadatból pedig csak akkor állítható tényleges csúcsmemória, ha a mérési módszer ezt biztosítja.

## Reprodukálhatósági követelmények

Minden értékelhető futáshoz el kell menteni a tényleges konfigurációt, a mentett modellállapotot, az adathalmaz-leíró állományt, az összesített metrikákat, a véletlenszám-generátor kezdőértékét és a releváns szoftververziókat. Az összehasonlító vizsgálatokhoz előre összeállított konfigurációk verziózott kiindulási konfigurációt adnak, az eredeti modell esetén pedig a forráskódtár címe és a felhasznált verzió vagy kiadás azonosítója is az eredetadatok része.

A reprodukciós állítások három szintet különböztetnek meg. Az `internal_baseline` a projekten belül definiált saját viszonyítási alap, a `reference_aligned` integráció az eredeti módszer modellmeghatározó elemeit követő, közös PyTorch-környezetbe illesztett változat, míg a `native_reproduction` az eredeti futtatási környezet és teljes feldolgozási lánc külön validált reprodukcióját jelentené. A dolgozat modellközpontú összehasonlítása önmagában nem jogosítja fel a referenciaillesztett implementációkat a hivatalos reprodukció megnevezésére.

A determinisztikus adatfelosztás és a tanítás megismételhetősége külön követelmény. A 42-es adatfelosztási kezdőérték a minták szerepkiosztását rögzíti, de önmagában nem rögzíti a hálózat inicializálását, a tanítás mintasorrendjét és a gyorsítókönyvtárak működését. Több kezdőértékkel végzett vizsgálat csak akkor közölhető, ha a tanítás tényleges véletlen kezdőértékeinek kezelése és az egyes ismétlések azonosíthatósága is dokumentált. A csoportszintű szeparáció ereje az elérhető metaadatoktól függ: az eredeti kép azonosítója önmagában nem bizonyít betegszintű függetlenséget.

A jelenlegi tanítás a beállított tanítási ciklussorozat végén modellállapotot ment; ebből nem következik validáció alapján kiválasztott legjobb tanítási ciklus. A végső mérési tervben ezért előre rögzített tanítási költségkeretet vagy külön megvalósított validációs modellállapot kiválasztását kell alkalmazni. Azonos tanítási ciklusszám eltérő adatmennyiség, adatbővítés és modellköltség mellett nem jelent azonos számítási ráfordítást. Az előtanított és véletlenül inicializált futások szintén külön kísérleti feltételt alkotnak.

Egy összehasonlító futássorozat elfogadásához a kiválasztási adatok, a végső tesztadatok, a modellállapot-mentési szabály, az előtanítás, a konfiguráció és a mérési egység együtt legyen rögzített. Ha a teszteredmény ismeretében újabb paraméterválasztás történik, az érintett teszt már fejlesztési visszajelzésként működik; az eredményt ennek megfelelően kell megnevezni. A hiányos vagy eltérő protokollú korábbi futások fejlesztési tapasztalatként használhatók, de nem keverhetők a lezárt összehasonlító eredménytáblába.

## Kutatási hipotézisek

A módszertan az első fejezet kutatási kérdéseihez kapcsolódó hipotéziseket közös adat- és mérési szerződés mellett vizsgálja. Feltételezhető, hogy az egységes összehasonlító vizsgálat eltérő következtetésekhez vezethet, mint a különböző publikációkból származó számértékek közvetlen rangsorolása; az elő- és utófeldolgozás hatása modellfüggő; az egyedi objektumok elkülönítésére épülő reprezentációk a sűrű, érintkező sejtmagoknál javíthatják az objektumszintű teljesítményt; továbbá nem várható egyetlen feldolgozási lánc minden pontossági és erőforrásmutatóban való dominanciája.

Az utolsó hipotézis értékelése nem mesterséges globális pontszámmal, hanem többdimenziós, Pareto-szemléletű összevetéssel történik. A validált futásokból explicit követelményszerződés alapján választható gyors szemantikus, kiegyensúlyozott vagy pontosságorientált példányszintű, típust is szolgáltató, illetve többféle adaton alkalmazható profil. Egy profil csak akkor tekinthető eredménynek, ha a feladata, kimeneti szerződése, erőforráskorlátja, teljes feldolgozási konfigurációja, mérési bizonyítéka és ismert korlátai egyaránt rögzítettek.

## Kapcsolódó belső források

- [Összehasonlítási szabályzat](../research/benchmark_contract.md)
- [Modellközpontú vizsgálati kör döntés](../decisions/0001-model-centred-benchmark-scope.md)
- [Összehasonlító vizsgálathoz előre összeállított konfiguráció döntés](../decisions/0002-model-definitions-and-benchmark-presets.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
