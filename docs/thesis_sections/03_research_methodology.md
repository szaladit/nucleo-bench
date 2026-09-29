# Kutatási módszertan és összehasonlítási keretrendszer

> Készültség: Első kidolgozott változat

> Forrásállapot: a DOCX 2026. szeptember 29-i tartalma átemelve; az eredeti DOCX változatlan.

A szakirodalmi áttekintés alapján a sejtmag-szegmentációs módszerek közvetlen összehasonlítása több okból sem tekinthető triviális feladatnak. A publikált eredményeket nemcsak az alkalmazott modellarchitektúra, hanem az adathalmaz, az adatfelosztás, az előfeldolgozás, az augmentáció, a képkivágások kialakítása, az utófeldolgozás és az értékelési protokoll is jelentősen befolyásolhatja. Emiatt két módszer közötti teljesítménykülönbség nem feltétlenül vezethető vissza kizárólag a neurális hálózat felépítésére.

A dolgozat módszertani célja ezért egy olyan egységes összehasonlítási keretrendszer kialakítása, amelyben a különböző sejtmag-szegmentációs pipeline-ok közös szabályok szerint vizsgálhatók. A keretrendszerben külön kezelendő az adat-előkészítés, a preprocessing, a modell, a postprocessing, az értékelés és a futtatási környezet. Ez lehetővé teszi annak elkülönítését, hogy egy adott teljesítménykülönbség mely komponenshez vagy tervezési döntéshez kapcsolható.

A vizsgálat nem kizárólag a szegmentációs pontosság meghatározására törekszik. A pixel- és instance-szintű metrikák mellett figyelembe kell venni a számítási költséget, a memóriaigényt, a reprodukálhatóságot és az eltérő adatforrásokon mutatott stabilitást is. A módszertan célja ennek megfelelően nem egyetlen abszolút értelemben vett „legjobb” modell kijelölése, hanem az egyes megoldások által képviselt pontosság–robusztusság–számítási költség kompromisszum feltárása.

A fejezet először meghatározza az összehasonlítás tárgyát és a pipeline-ok kiválasztásának szempontjait, majd elkülöníti azokat a komponenseket, amelyeket a korrekt benchmark érdekében rögzíteni szükséges azoktól, amelyek a vizsgálat során tudatosan változtathatók. A további alfejezetek részletesen tárgyalják az adathalmazok felosztását, az értékelési metrikákat, a számítási költség mérését és a reprodukálhatósági követelményeket.

## Az összehasonlítás célja és tárgya

A vizsgálat központi tárgya nem önmagában a neurális hálózati modell, hanem a teljes sejtmag-szegmentációs pipeline. A pipeline ebben a dolgozatban az adatok betöltésétől és előkészítésétől kezdődően a modell inferenciáján és az utófeldolgozáson keresztül egészen a végső szegmentációs eredmény kiértékeléséig tartó feldolgozási láncot jelenti.

Ez a megközelítés azért szükséges, mert ugyanaz a modell eltérő környezetben és eltérő pipeline-komponensekkel lényegesen különböző eredményt adhat. A színnormalizálás, az adatbővítés, a patch-generálási stratégia, a kimeneti küszöbérték vagy az instance-képzéshez alkalmazott postprocessing egyaránt hatással lehet a végső szegmentációra. A szakirodalomban közölt eredmények ezért csak korlátozottan hasonlíthatók össze akkor, ha az egyes publikációk eltérő adatforrásokat és mérési protokollokat alkalmaznak.

A dolgozat összehasonlítási keretrendszere két, egymást kiegészítő vizsgálati szintre épül.

Az első szint a teljes pipeline-ok összehasonlítása. Ebben az esetben az egyes módszerek a saját működésükhöz szükséges modell- és postprocessing-stratégiával kerülnek alkalmazásra, ugyanakkor az értékelés közös adathalmazokon és azonos metrikák alapján történik. Ennek célja annak meghatározása, hogy az eltérő szegmentációs paradigmák milyen gyakorlati teljesítményt nyújtanak közös kísérleti környezetben.

A második szint a komponensszintű, kontrollált vizsgálat. Ennek során egy kiválasztott pipeline egyetlen komponense módosul, miközben a többi feltétel változatlan marad. Ilyen kísérlet lehet például a színnormalizálás alkalmazása vagy elhagyása, eltérő utófeldolgozási módszer használata, a bináris és distance-map kimenet összehasonlítása, illetve különböző tiling vagy threshold beállítások vizsgálata. Ez az ablation jellegű megközelítés lehetővé teszi annak elemzését, hogy egy teljesítményváltozás konkrétan mely pipeline-komponenshez kapcsolható.

A gyakorlati benchmark kiindulási pontját egy bináris U-Net és egy distance-map predikcióval kiegészített U-Net-változat alkotja. A bináris U-Net szemantikus sejtmagmaszkot állít elő, amelyből egyszerű connected components eljárással képezhetők instance-ok. A DistanceMapUNet ezzel szemben a szemantikus predikció mellett egy geometriai távolságtérképet is becsül, amely watershed-alapú utófeldolgozással használható az egymással érintkező sejtmagok elkülönítésére.

A benchmark további célja eltérő szegmentációs elveket képviselő módszerek, például a StarDist, HoVer-Net, Cellpose és egy transzformer-alapú sejtmag-szegmentációs pipeline bevonása. Ezek használata lehetővé teszi annak vizsgálatát, hogy a bináris szemantikus, távolságtérkép-alapú, geometriai, vektormező-alapú és transzformer-alapú megközelítések hogyan viselkednek azonos értékelési környezetben.

Az összehasonlítás során a „jobb” fogalma nem rendelhető egyetlen mérőszámhoz. A szemantikus pontosság mellett az instance-ok megfelelő detektálását és szétválasztását, a futási időt, az erőforrásigényt és a különböző adatforrásokon mutatott stabilitást is figyelembe kell venni. Ez összhangban áll a dolgozat korábban megfogalmazott kutatási kérdéseivel, amelyek a pontosságon túl a robusztusságot, a memóriaigényt és a reprodukálhatóságot is vizsgálják.

## A vizsgált pipeline-ok kiválasztási szempontjai

A sejtmag-szegmentáció szakirodalmában nagyszámú modell és modellváltozat található, ezért a dolgozat keretei között ezek teljes körű benchmarkolása nem reális cél. A kiválasztás elsődleges szempontja ezért nem a lehető legtöbb modell integrálása, hanem olyan reprezentatív megoldások bevonása, amelyek eltérő szegmentációs paradigmákat képviselnek.

A kiválasztás során több feltételt kell figyelembe venni. Az egyik legfontosabb szempont a módszertani eltérés. Két, csak kisebb architekturális részletekben különböző modell összehasonlítása kevesebb információt szolgáltathat, mint két eltérő objektumreprezentációra épülő módszer vizsgálata. Emiatt előnyt élveznek azok a pipeline-ok, amelyek eltérő módon közelítik meg az instance szegmentáció problémáját.

További fontos szempont a H&E-festett patológiai mintákon való relevancia. A kiválasztott módszernek közvetlenül histopatológiai képekre kell készülnie, vagy olyan általános sejtszegmentációs rendszernek kell lennie, amely megfelelően alkalmazható H&E-festett mintákon.

A reprodukálhatóság és hozzáférhetőség szintén meghatározó kiválasztási feltétel. Előnyt jelentenek azok a módszerek, amelyekhez nyilvános implementáció, megfelelő dokumentáció, esetleg előtanított súlyok is rendelkezésre állnak. Egy kizárólag publikációban leírt, de reprodukálható implementációval nem rendelkező rendszer bevonása jelentősen növelheti annak kockázatát, hogy az összehasonlítás valójában az újraimplementálás minőségét, nem pedig az eredeti módszert értékeli.

A módszernek technikailag integrálhatónak kell lennie a közös benchmark-környezetbe. Ez azt jelenti, hogy a predikcióit olyan formára kell tudni alakítani, amelyből közös semantic vagy instance maszk állítható elő, és amelyen ugyanazok az értékelési metrikák alkalmazhatók.

Szintén fontos szempont a számítási megvalósíthatóság. A dolgozatban alkalmazott módszereknek a rendelkezésre álló hardveren ésszerű időn belül taníthatónak vagy futtathatónak kell lenniük. Ez nem jelenti azt, hogy kizárólag kis modellek vizsgálhatók, de az extrém erőforrásigényű rendszerek bevonása csak akkor indokolt, ha módszertanilag lényeges új kategóriát képviselnek.

E szempontok alapján a tervezett benchmark jelenleg hat fő pipeline köré szerveződik:

bináris U-Net;

DistanceMapUNet;

StarDist;

HoVer-Net;

Cellpose;

CellViT vagy azzal egyenértékű, véglegesen kiválasztott transzformer-alapú megközelítés.

A bináris U-Net egyszerű és jól értelmezhető szemantikus baseline. A DistanceMapUNet azt vizsgálja, hogy a tanult geometriai információ mennyiben javítja az instance-képzést. A StarDist explicit objektumgeometriát használ [6], a HoVer-Net tanult horizontális és vertikális távolságinformációval választja szét az érintkező sejtmagokat [5], a Cellpose vektormező-alapú instance reprezentációt alkalmaz [7], míg a CellViT transzformer-alapú irányt képvisel [21].

A kiválasztott készlet így nem pusztán hat különböző modellt jelent, hanem hat eltérő vagy részben eltérő tervezési stratégiát. Ez a dolgozat kutatási céljai szempontjából informatívabb összehasonlítást tesz lehetővé, mint nagyszámú, egymáshoz nagyon hasonló modellvariáns bevonása.

A pipeline-készlet a megvalósítás előrehaladtával technikai okból módosulhat, ha valamely módszer nem integrálható megbízhatóan vagy reprodukálhatóan. Ilyen esetben a helyettesítő megoldás kiválasztásánál ugyanazokat a módszertani és reprodukálhatósági szempontokat kell alkalmazni.

## A rögzített és változó pipeline-komponensek

A különböző sejtmag-szegmentációs pipeline-ok korrekt összehasonlításához egyértelműen el kell különíteni azokat a komponenseket, amelyeket a kísérletek során rögzíteni kell, azoktól, amelyek a módszer saját működésének részeként vagy kontrollált kísérleti változóként eltérhetnek.

Nem célszerű minden pipeline-ra teljesen azonos preprocessing és postprocessing folyamatot kényszeríteni. Egyes modellek működési elvéhez szervesen hozzátartozik egy speciális kimeneti reprezentáció vagy utófeldolgozás. A HoVer-Net például saját horizontális és vertikális térképeket állít elő [5], a StarDist polygon-javaslatokat és non-maximum suppressiont alkalmaz [6], a Cellpose pedig tanult vektormezőből rekonstruálja az instance-okat [7]. Ezek eltávolítása vagy egységes postprocessingre cserélése már magának a módszernek a megváltoztatását jelentené.

A benchmarkban ezért a rögzítés elsődlegesen az értékelési körülményekre vonatkozik.

Rögzítendő komponens a felhasznált train, eval és test adatok konkrét összetétele. Ugyanazon összehasonlító futások esetén az egyes pipeline-oknak azonos mintákon kell tanulniuk és azonos mintákon kell értékelésre kerülniük, amennyiben ezt a modell működése lehetővé teszi. A felosztásnak determinisztikusnak és visszakövethetőnek kell lennie.

Rögzítendő az értékelési metrikák implementációja is. A Dice, IoU, AJI, PQ, SQ, DQ, TP, FP és FN értékeket ugyanazon kódnak és ugyanazon instance-matching szabályoknak kell kiszámítania minden pipeline esetében. Ez különösen fontos, mivel azonos nevű instance metrikák implementációi között is lehetnek kisebb eltérések.

Szintén közös elem a képkivágások névleges mérete, amely a jelenlegi rendszerben 256 × 256 pixel. A tiling során alkalmazott stride külön kísérleti paraméterként kezelhető, de egy adott összehasonlító futássorozatban azonos értéket kell használni. A jelenlegi fejlesztési tapasztalatok alapján a 128 pixeles stride 50%-os átfedést, míg a 192 pixeles stride 25%-os átfedést eredményez.

Rögzíteni kell továbbá a futtatási hardverkörnyezetet, különösen akkor, amikor a modellek inferenciaidejét és memóriaigényét hasonlítjuk össze. A sebességmérések csak akkor értelmezhetők közvetlenül, ha azonos hardveren, lehetőség szerint azonos batchmérettel és egységes időmérési protokoll szerint történnek.

A reprodukálhatóság érdekében a pszeudovéletlen folyamatokhoz használt random seed értékét is rögzíteni kell. Ez érintheti az adatok keverését, egyes augmentációkat, a súlyok inicializálását és az adatszeparációt. A végleges kísérletekben több seed alkalmazása is indokolt lehet annak meghatározására, hogy a megfigyelt teljesítménykülönbségek mennyire stabilak.

A közös értékelési körülmények mellett vannak olyan komponensek, amelyek pipeline-specifikusan változhatnak. Ide tartozik maga a modellarchitektúra, annak saját output-reprezentációja, az architektúrához szorosan kapcsolódó veszteségfüggvény, valamint a módszer működéséhez szükséges speciális utófeldolgozás.

A preprocessing szintén kétféleképpen kezelhető. A teljes pipeline-ok natív összehasonlításában egy modell megtarthatja a működéséhez indokolt saját preprocessing stratégiáját. Kontrollált ablation vizsgálatban ugyanakkor ugyanazon modell különböző preprocessing beállításokkal is futtatható. Ilyen vizsgálati változó lehet például a színnormalizálás alkalmazása vagy elhagyása.

Hasonló elv vonatkozik a threshold kiválasztására. A valószínűségi semantic outputot előállító modelleknél a rögzített 0,5 küszöb nem feltétlenül biztosít korrekt összehasonlítást, mert a különböző modellek kimenetei eltérően kalibráltak lehetnek. A rendszer ezért egységes threshold-search szabályt alkalmazhat, amely a validation adatokon meghatározott célmetrika alapján választja ki a küszöböt. A teszt- vagy végső evaluation halmaz közvetlen használata threshold-optimalizálásra kerülendő, mert az adat-szivárgást és optimista teljesítménybecslést eredményezne.

A módszertan tehát nem azt jelenti, hogy minden pipeline minden komponensét azonosra kell állítani. A cél inkább az, hogy az összehasonlítás szempontjából releváns körülmények legyenek közösek, miközben az egyes módszerek működéséhez tartozó saját komponensek megmaradhatnak.

Ez két külön kísérleti logikát eredményez:

Natív pipeline-összehasonlítás: a módszerek a saját, szakmailag indokolt preprocessing és postprocessing lépéseikkel futnak, de közös adatokon és közös értékeléssel.

Kontrollált komponensvizsgálat: ugyanazon pipeline egyetlen paramétere vagy komponense változik, miközben a többi feltétel rögzített.

A két megközelítés együttes alkalmazása lehetővé teszi annak elkülönítését, hogy melyik teljes pipeline teljesít jobban a gyakorlatban, illetve hogy az eredménykülönbség mely konkrét komponensekből származik.

## Adathalmazok és adatszeparáció

A benchmark a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, NuInsSeg és Lizard adathalmazokat kezeli. Az adatszeparáció két stratégiát különböztet meg. Az `official` stratégia megőrzi a publikált vagy a projektben leképezett natív szerepeket: a PanNuke három foldja rendre train, eval és test szerepet kap, míg a CoNSeP és a CPM17 natív teszthalmaza megmarad, a natív tanítóhalmaz pedig train és eval részre oszlik. Ha egy adathalmaz nem rendelkezik használható natív szerepekkel, determinisztikus generált felosztás készül.

A `generated` stratégia az adott forrásadathalmaz mintáit újraegyesíti, majd csoportszinten 70/15/15 arányú train, eval és test halmazt hoz létre, rögzített, 42-es seed mellett. A csoportszintű szeparáció célja, hogy ugyanahhoz a beteghez, tárgylemezhez vagy eredeti képhez tartozó kivágások ne kerülhessenek különböző szerepekbe. Az eval halmaz szolgál a küszöbök és más kiválasztási paraméterek beállítására; a test halmaz csak a már rögzített konfiguráció végső mérésére használható. A konkrét mintalistát és a preprocessing paramétereit dataset manifest rögzíti, így a felosztás és a cache érvényessége utólag is ellenőrizhető.

## Értékelési szempontok és metrikák

A szemantikus szegmentáció minőségét a Dice-együttható és az Intersection over Union mutatja. Az instance-szintű értékeléshez az Aggregated Jaccard Index, a Panoptic Quality, valamint annak Detection Quality és Segmentation Quality komponensei használhatók. A párosítás eredményéből a valódi pozitív, hamis pozitív és hamis negatív objektumszám, továbbá szükség esetén precision, recall és F1 érték is képezhető.

Az instance-modellek szemantikus értékelésénél külön kell választani a modell saját szemantikus ágából küszöbölt `native_semantic_mask` eredményt és a végső instance-maszkból, az `instance_mask > 0` szabállyal származtatott `instance_derived_semantic_mask` eredményt. A két nézet nem cserélhető fel hallgatólagosan, mert az instance-rekonstrukció jelölteket törölhet, objektumokat választhat szét és módosíthatja a határvonalakat. Osztálytudatos metrika csak olyan adathalmazokon alkalmazható, amelyek annotációi és taxonómiája ehhez összeegyeztethető.

## Számítási költség és erőforrásigény mérése

A pontossági eredmények mellett külön mérendő a hálózat forward ideje, a dekódolás és utófeldolgozás ideje, valamint a teljes end-to-end inferenciaidő. A mérés kiegészíthető a patch- vagy képátbocsátással, a teljes adathalmaz feldolgozási idejével, a maximális GPU-memóriaigénnyel, a paraméterszámmal és a mentett modell méretével. Az összehasonlíthatóság érdekében a hardvert, a device policy-t, a batchméretet, a warm-up eljárást és azt is rögzíteni kell, hogy az időadat tartalmazza-e az I/O- és preprocessing-költséget.

## Reprodukálhatósági követelmények

Minden értékelhető futáshoz el kell menteni a tényleges konfigurációt, a modell-checkpointot, a dataset manifestet, az összesített metrikákat, a random seedet és a releváns szoftververziókat. A benchmark presetek verziózott kiindulási konfigurációt adnak, az upstream modell esetén pedig a repository és a commit vagy release azonosítója is a provenance része.

A reprodukciós állítások három szintet különböztetnek meg. Az `internal_baseline` a projekten belül definiált saját baseline, a `reference_aligned` integráció az eredeti módszer modellmeghatározó elemeit követő, közös PyTorch-környezetbe illesztett változat, míg a `native_reproduction` az upstream futtatási környezet és teljes pipeline külön validált reprodukcióját jelentené. A dolgozat modellközpontú összehasonlítása önmagában nem jogosítja fel a referenciaillesztett implementációkat a hivatalos reprodukció megnevezésére.

## Kutatási hipotézisek

A módszertan az első fejezet kutatási kérdéseihez kapcsolódó hipotéziseket közös adat- és mérési szerződés mellett vizsgálja. Feltételezhető, hogy az egységes benchmark eltérő következtetésekhez vezethet, mint a különböző publikációkból származó számértékek közvetlen rangsorolása; a preprocessing és postprocessing hatása modellfüggő; az instance-orientált reprezentációk a sűrű, érintkező sejtmagoknál javíthatják az objektumszintű teljesítményt; továbbá nem várható egyetlen pipeline minden pontossági és erőforrásmutatóban való dominanciája.

Az utolsó hipotézis értékelése nem mesterséges globális pontszámmal, hanem többdimenziós, Pareto-szemléletű összevetéssel történik. A validált futásokból explicit követelményszerződés alapján választható gyors szemantikus, kiegyensúlyozott vagy pontosságorientált instance-, típust is szolgáltató, illetve generalista profil. Egy profil csak akkor tekinthető eredménynek, ha a feladata, kimeneti szerződése, erőforráskorlátja, teljes pipeline-konfigurációja, mérési evidenciája és ismert korlátai egyaránt rögzítettek.

## Kapcsolódó belső források

- [Benchmark contract](../research/benchmark_contract.md)
- [Model-centred scope döntés](../decisions/0001-model-centred-benchmark-scope.md)
- [Benchmark preset döntés](../decisions/0002-model-definitions-and-benchmark-presets.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
