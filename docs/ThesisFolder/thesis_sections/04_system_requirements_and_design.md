# A saját rendszer követelményei és tervezése

> Készültség: Kidolgozás alatt; a kóddal összevetett tervezési változat, 2026. október 21.

> Forrásállapot: 2026. október 22-én nyelvileg egységesített kézirat; a javítások a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

A dolgozat saját rendszere a NucleoBench, amelynek feladata eltérő sejtmag-szegmentációs eljárások közös kísérleti környezetben történő tanítása, futtatása, értékelése és összehasonlítása. A rendszer tervezésének alapelve, hogy az összehasonlíthatóság érdekében közös szerződést biztosítson az adatkezeléshez, a futások nyilvántartásához és a méréshez, ugyanakkor ne kényszerítse a különböző modelleket szakmailag indokolatlanul azonos belső reprezentációra. A modellhez tartozó tanítási célérték, veszteségfüggvény, nyers kimenet, dekódoló és szükséges utófeldolgozás ezért egy összetartozó modellintegráció része.

## Funkcionális követelmények

A rendszernek több, eltérő könyvtár- és annotációs struktúrájú patológiai adathalmazt kell betöltenie és egységes belső formára alakítania. Az adat-előkészítésnek támogatnia kell a determinisztikus adatfelosztást, a képek képkivágásokra bontását, az annotációk transzformációját, valamint az előfeldolgozott gyorsítótár és az azt leíró állomány ellenőrzését. Az egyedi objektumokra és azok osztályára vonatkozó információt akkor is meg kell őrizni, ha egy adott modell tanítása csak bináris szemantikus maszkot használ.

A modellrétegnek lehetővé kell tennie több modellcsalád regisztrálását, létrehozását és konfigurálását. Egy modell definíciójához nemcsak a hálózat konstruktora tartozik, hanem a bemeneti követelmény, a tanítási célértékek előállítása, a veszteségfüggvény, a nyers kimenet értelmezése és a dekódoló azonosítása is. A tanításnak mentett modellállapotot és visszakövethető futási eredményállományokat kell előállítania, a validációs folyamatnak pedig támogatnia kell a küszöbök és más kiválasztási paraméterek validációs adaton történő beállítását. A tesztfutás kizárólag rögzített konfigurációval történhet.

Az előrejelzés eredményeként a rendszernek szemantikus maszkot, példánymaszkot, opcionális osztálytérképet és a feldolgozást leíró metaadatot kell kezelnie. A kiértékelésnek szemantikus és példányszintű mérőszámokat, valamint erőforrás-használati mutatókat kell számítania, a futások összehasonlításának pedig a konfigurációs különbségeket is láthatóvá kell tennie. A véglegesített futásokból olyan előrejelzési kiadási csomagok készíthetők, amelyek egy konkrét feladatprofilhoz kötik a mentett modellállapotot, a teljes feldolgozási konfigurációt, a támogató összehasonlító mérési eredményeket és az ismert korlátokat.

A rendszer használatában három eltérő döntési helyzet különül el. A kísérletet összeállító felhasználó adathalmazt, modellváltozatot és feldolgozási beállításokat választ, majd tanítást és validációt indít. Az eredményeket értékelő felhasználó már meglévő futásokat vet össze, és egy kiválasztott konfigurációhoz külön tesztmérést kér. Az elkészült modellt alkalmazó felhasználó új képeket dolgoz fel a mentett beállításokkal, referenciaannotáció nélkül. E szerepek egy helyi kutatási alkalmazásban ugyanahhoz a személyhez is tartozhatnak, de a folyamatok és az adathasználat szabályai ettől még különböznek.

A tanítás és validáció szokásos futása nem végezhet automatikus végső tesztet. A tesztet egy már kiválasztott futáshoz kell kapcsolni, és a hiányzó validációs küszöböt hibaként kell kezelni. Az annotáció nélküli előrejelzés ezzel szemben nem számíthat pontossági metrikát pusztán a modell saját kimenetéből. A kiadási folyamatnak a kiválasztott futást kell csomagolnia; a célként meghatározott feladatprofilhoz kötés további metaadat-szerződést igényel, amelynek teljes megvalósítása még lezárandó feladat.

A követelmények ellenőrizhetőségét a bemenet és az elvárt kimenet összekapcsolása biztosítja. Egy adathalmaz-import elfogadási feltétele például a kép és az annotáció térbeli egyezése, valamint az objektumazonosítók megőrzése. Egy modellintegrációé a végrehajtható előrecsatolás–tanítási célérték–veszteségfüggvény út és a hozzá illeszkedő rekonstrukció. Egy tesztfutásé a mentett modellállapot és küszöb használata, valamint a külön teszteredmény-állomány. Egy kiadási csomagé pedig az, hogy a fejlesztői munkakönyvtártól elkülönítve is azonosítható legyen a modell és az alkalmazott feldolgozás.

## Nem funkcionális követelmények

A legfontosabb nem funkcionális követelmény a reprodukálhatóság. Egy eredményhez vissza kell keresni a felhasznált adathalmazt és adatfelosztást, a konfigurációt, a véletlenszám-generátor kezdőértékét, a modellváltozatot, a mentett modellállapotot, a szoftverkörnyezetet és az eredeti forrást. Az összehasonlíthatóság érdekében a közös metrikáknak és párosítási szabályoknak minden modellnél azonos implementációból kell származniuk.

A rendszernek modulárisan bővíthetőnek kell lennie, de a bővíthetőség nem jelent tetszőleges komponenscserét. Egy új modell akkor tekinthető integráltnak, ha a teljes, modellfüggő útvonal — tanítási célérték, veszteségfüggvény, kimeneti illesztő, dekódoló és utófeldolgozás — konzisztensen működik. A konfigurációhibákat lehetőség szerint futtatás előtti ellenőrzéseknek kell jelezniük. További követelmény a számítási erőforrások követhetősége, a harmadik féltől származó kódok és adatok eredet- és licencinformációinak megőrzése, valamint a lokális, egyfelhasználós kutatási működés stabil támogatása.

A megbízhatóság szempontjából különösen fontos a hosszú számítás előtt elvégezhető ellenőrzés. A konfiguráció típusa és tartománya, a modell bemeneti geometriája, a rendelkezésre álló annotáció és az utófeldolgozó szükséges kimenete ellenőrizhető a kísérlet megkezdése előtt vagy annak korai szakaszában. Az előzetes CUDA-memóriaellenőrzés ideiglenes modellen teljes optimalizálási lépést próbál ki, így a nyilvánvaló memóriaprobléma még a tényleges tanítás előtt jelezhető. Ez nem garantálja minden későbbi futási hiba kizárását, de csökkenti a költségesen félbeszakadó kísérletek számát.

A kezelhetőség követelménye szerint a grafikus és parancssori felület ugyanazt a futtatási jelentést közvetítse. A beállítások megjelenítése központi sémákból és konstansokból származzon, hogy az engedélyezett modellparaméterek és rendszerkorlátok ne térjenek el a háttérfolyamat által elfogadott értékektől. A kísérleti konfiguráció mentése után a futás ne függjön a szerkesztőfelület későbbi állapotától. A folyamatnapló és az eredményállományok maradjanak elérhetők akkor is, ha a felhasználó időközben másik nézetre vált.

## A rendszer moduláris architektúrája

A NucleoBench feldolgozási lánca felelősségi körök szerint szétválasztott rétegekből áll:

```text
adathalmaz-értelmezés és adatfelosztás
  -> előfeldolgozás, képkivágások készítése és adatbővítés
  -> modellfüggő tanítási célértékek előállítása és tanítás
  -> nyers modellkimenet
  -> modellfüggő dekódolás
  -> utófeldolgozás
  -> közös eredményadatok
  -> értékelés és összehasonlítás
  -> feladatprofil és kiadási csomag készítése
```

A felhasználói felület és a parancssori belépési pontok alkalmazási eseteket indítanak. A tanítási és validációs, tesztelési és előrejelzési folyamatok külön alkalmazási esetként jelennek meg, és az újrafelhasználható feldolgozómodulokat hívják. Ez a határ megakadályozza, hogy a grafikus felülethez kötött állapotkezelés bekerüljön a mérési vagy modellkódba, miközben ugyanaz a futtatási logika CLI-ből és GUI-ból is elérhető marad.

Az architektúra felső rétege a QML-alapú megjelenítés és az azt kiszolgáló Python-vezérlők együttese. A vezérlő feladata a felhasználói kérés összeállítása, a folyamat elindítása és az állapot visszajelzése. A számítási lépések az alkalmazási esetekhez, majd az újrafelhasználható feldolgozó szolgáltatásokhoz tartoznak. A grafikus felületről indított kísérletek külön folyamatban futnak, így a hosszú tanítás és annak konzolkimenete elkülönül a felület eseménykezelésétől. A felület nézetei ezért felhasználói munkafolyamatokat követnek, a belső csomagok pedig felelősségi köröket.

Az adatkezelési réteg adathalmaz-specifikus adatértelmezőket használ. Ezek feladata az eredeti fájlformátum, a minták és az annotációk értelmezése; a felosztás, az előfeldolgozás és a tanítás már közös szolgáltatásra támaszkodik. A szétválasztás oka, hogy egy új annotációs formátum támogatása ne követeljen módosítást a metrikaszámításban vagy a felhasználói felületen. A csoportazonosító és a mintaszerep még a képkivágások elkészítése előtt szükséges, mert a kivágások utólagos véletlen elosztása adatszivárgást okozhatna.

Az előfeldolgozott adatok újrafelhasználható gyorsítótárat alkotnak. A gyorsítótár használatáról a leíró állományban rögzített adatforrás, felosztás, transzformáció és geometria alapján kell dönteni, nem pusztán a célkönyvtár létezéséből. A futás a felhasznált leíró állomány pillanatfelvételét őrzi meg. Így a nagy képi állományokat nem szükséges minden kísérlethez lemásolni, miközben az eredményhez kapcsolódó adatkiválasztás visszakövethető marad. Ez a megoldás a tárhelyigény és az ellenőrizhetőség közötti tudatos tervezési kompromisszum.

Az eredménykezelési réteg alapegysége az azonosított futáskönyvtár. A konfiguráció, a mentett modellállapot, az adathalmaz-leíró állományok, a mintánkénti metrikák, az összesítések és a vizualizációk együtt írják le a kísérletet. Az összehasonlító eszköz ezekből az eredményállományokból dolgozik, ezért a mérési eredmény értelmezése nem függhet kizárólag a tanítás közben memóriában tartott objektumoktól. A mentett futás egyúttal a teszt és a kiadási csomag előállításának kiindulópontja.

## A feldolgozási komponensek egységes interfészei

Az egységes interfész célja nem az összes modell azonos alakúvá kényszerítése, hanem az adatátadás egyértelművé tétele. A modellregiszterhez képességleíró metaadat, bemeneti illesztő, tanítási célértékeket előállító komponens, veszteségfüggvény-illesztő, kimeneti illesztő és dekódoló tartozhat. A nyers előrejelzésből először modellfüggő dekódolás készít értelmezhető köztes eredményt, ezt követi az objektumrekonstrukció és az általános export vagy értékelés.

A közös eredmény legalább egy bináris szemantikus maszkot, egy egész címkéket tartalmazó példánymaszkot és metaadatot kezel; az osztálytérkép opcionális. Példányszintű modell esetén a szemantikus nézet előállítható a végső példánymaszkból, de ezt meg kell különböztetni a modell saját szemantikus ágának kimenetétől. Új szemantikus kimeneti ág hozzáadása már új modellváltozatnak minősül, amely külön tanítást és összehasonlító vizsgálatot igényel.

A jelenlegi kód ezt több, eltérő feldolgozottsági szintű adattípussal közelíti meg. A nyers előrejelzési adatobjektum a modell saját kimeneti tömbjeit és metaadatait tartalmazza. A dekódolt adatobjektum közös valószínűségi térképet, valamint opcionális távolság-, sugár-, HV-, áramlási vagy típustérképet hordoz. A végső szegmentációs adatobjektum szemantikus maszkot, opcionális példánymaszkot és metaadatot ad át. Az értékelés kompatibilitási rekordja a dekódolt előrejelzést a referenciamaszkokkal kapcsolja össze. A megvalósításban ezek rendre a `RawPredictionArtifact`, `DecodedPredictionArtifact`, `SegmentationArtifact` és `PredictionRecord` típusok.

A rétegek közötti határ azért lényeges, mert egy logitérték még nem maszk, a dekódolt geometriai térkép pedig még nem feltétlenül különálló objektumok halmaza. A dekódolónak kell ismernie például a szemantikus logitérték aktivációját vagy a többcsatornás kimenet jelentését; az utófeldolgozó ebből rekonstruálja az objektumokat. A metrikaszámításnak már az előre jelzett és referencia-szegmentációt kell összevetnie. Így a modellkimenet változása nem terjed ellenőrizetlenül a teljes rendszerre.

A közös adattípusok megléte nem jelenti a teljes tervezett eredményszerződés kész állapotát. A végső adatobjektum jelenleg nem rendelkezik külön osztálytérképmezővel, és nem tárol két külön nevesített szemantikus nézetet. A típustérkép a köztes reprezentációban már megjelenhet, de ebből még nem következik egységes, osztályinformációt is figyelembe vevő értékelés és kiadási csomagban tárolt kimenet. Ezeket a szerződésbővítéseket a meglévő fogyasztók kompatibilitásának megőrzésével kell lezárni.

A térbeli illesztés ugyancsak interfészszerződés. Az átfedő teljes kimenetek átlagolása és a nagyobb bemenet kisebb érvényes középrégiójának összeillesztése külön stratégia. A közös képfelosztási stratégiák regisztere lehetővé teszi, hogy e műveleteket több kompatibilis modell használja modellnév szerinti elágazások nélkül. A konfiguráció együtt rögzíti a bemeneti kivágást, a kimeneti méretet, az eltolást és a képszéli kiegészítést; az érvényes kimenetek között nem maradhat lefedetlen rés. A modellfüggő geometriai ellenőrzés és az általános összeillesztési stratégia ezzel külön felelősséget kap.

## A feladatspecifikus feldolgozási és kiadási profilok terve

A rendszer saját eredménye nem egy mesterségesen összeállított, minden feladatra univerzális hibrid modell. A különböző modellek kimeneti reprezentációja és objektumrekonstrukciója szorosan kötődik a tanítási célhoz, ezért belső elemeik szabad kombinálása módszertanilag nem lenne megalapozott. A NucleoBench ehelyett közös bizonyítékot állít elő annak eldöntéséhez, hogy egy adott feladatra melyik teljes feldolgozási lánc alkalmas.

A kezdeti profiljelöltek a gyors szemantikus szegmentáció, a kiegyensúlyozott példányszintű szegmentáció, a pontosságorientált példányszintű szegmentáció, a típust is szolgáltató sejtmag-szegmentáció, valamint megfelelő bizonyíték esetén a különböző adathalmazokon alkalmazható profil. Minden profilhoz rögzíteni kell a feladatot, a szükséges kimenetet, a céladatokra vonatkozó feltételezéseket, az erőforráskorlátokat, a teljes előfeldolgozási, modell- és utófeldolgozási konfigurációt, a kiválasztást alátámasztó futásokat és az ismert korlátokat. Több profil csak akkor indokolt, ha valóban eltérő követelményt képviselnek.

| Profiljelölt | Szükséges kimenet | A kiválasztáshoz szükséges bizonyíték |
| --- | --- | --- |
| Gyors szemantikus | Bináris sejtmagmaszk | Elégséges Dice/IoU mellett mért teljes feldolgozási idő és memóriaigény |
| Kiegyensúlyozott példányszintű | Egyedi objektumazonosítók | PQ/AJI, detektálási hibák és erőforráskorlátok együttes értékelése |
| Pontosságorientált példányszintű | Megbízható objektumszétválasztás | A céladaton igazolt objektumszintű előny, a többletköltség feltüntetésével |
| Típust szolgáltató | Objektum és hozzá rendelhető osztály | Kompatibilis annotáció, tanított típuság és külön ellenőrzött típusmetrika |
| Többféle adaton alkalmazható | Több tartományban értelmezhető szegmentáció | Tanításban és kiválasztásban nem használt tartományon végzett mérés |

E táblázat tervezési követelményeket tartalmaz, nem már kiválasztott nyertes modelleket. A kiválasztás először kizárja a kimeneti vagy erőforrás-feltételeket nem teljesítő konfigurációkat, majd a fennmaradók kompromisszumait értékeli. A minimálisan elvárt pontosságot és a megengedett feldolgozási költséget a célfeladathoz kell előre meghatározni. Ha nincs elegendő mérési bizonyíték egy profilhoz, annak státusza jelölt marad.

A kiadási csomag és a profil külön fogalom. A csomag a modell technikai futtathatóságát biztosítja; a profil az alkalmazási feltételeket és a kiválasztás indokát rögzíti. A jelenlegi csomagkészítő mentett futásból Python-alapú előrejelzési csomagot készít konfigurációval és mentett modellállapottal. A teljes feladatprofil-leíró állomány hozzáadása tervezett bővítés. Az export tehát önmagában nem bizonyítja sem a profil követelményeinek teljesülését, sem az eltérő környezetekben való korlátlan hordozhatóságot.

## Technológiai és implementációs döntések

A modellek közös PyTorch-alapú környezetben futnak. Ez egységes adatkezelést, mérési kódot és eredményállomány-formátumot tesz lehetővé, miközben az eredeti forráskódtárak a modellarchitektúra és a módszerspecifikus viselkedés referenciái maradnak. Az ilyen integráció `reference_aligned` szintű lehet, de nem tekinthető automatikusan az eredeti kiadás teljes reprodukciójának. Az eredeti futtatókörnyezetben végzett, bitszinten vagy mérőszámok szintjén igazolt reprodukció külön vizsgálat tárgya.

A konfiguráció elkülöníti a felhasználó által választott értékeket, a rendszerkorlátokat és a verziózott összehasonlító vizsgálatokhoz előre összeállított konfigurációkat. A modelldefiníció köti össze a felhasználói konfigurációt a modellkonstruktorral és a modellfüggő feldolgozási elemekkel. A kiadási csomag nem pusztán egy súlyfájl, hanem a mentett modellállapot, a konfiguráció, a feladat- és kimeneti szerződés, az eredetadatok, az összehasonlító mérési bizonyíték és a korlátok együttese.

A felhasználói alapkonfiguráció a mindennapi kísérletezés kiindulópontja, míg az előre összeállított konfiguráció egy konkrét modellváltozat verziózott kísérleti ajánlása. Az előre összeállított konfigurációhoz tartozó eredet- és eltérésinformáció teszi értelmezhetővé, hogy egy futás belső viszonyítási alapot vagy referenciaillesztett változatot vizsgál. A végrehajtás tényleges konfigurációját külön kell menteni, mert az alapértékek vagy az előre összeállított konfiguráció későbbi módosítása nem írhatja át visszamenőleg a korábbi kísérlet jelentését. Előrejelzésnél ezért a mentett futás az elsődleges forrás, a felülbírálás pedig dokumentálandó eltérés.

A tanítás modellfüggő felügyeletet használ. A bináris előtérmaszk elegendő lehet a szemantikus viszonyítási alaphoz, de a távolság-, sugár-, HV- vagy áramlási tanítási célértékekhez meg kell őrizni az egyedi objektumazonosítókat. A közös keretrendszer feladata e célreprezentációk előállításának és veszteségeinek következetes meghívása, nem azok egységes bináris veszteségfüggvényre cserélése. A tanítási célértékeket előállító komponens és a veszteségfüggvény azonosítója a modelldefiníció része; a konkrét tanítási végrehajtás modellfüggő illesztéseket is tartalmaz, ezért a jelenlegi regiszter nem tekinthető tetszőleges külső modell automatikus bővítményrendszerének.

## Korlátok és tervezési kockázatok

A közös környezet csökkenti a mérési különbségeket, de a referenciaillesztett portok nem feltétlenül adják vissza az eredeti feldolgozási lánc minden részletét. Az adathalmazok annotációs taxonómiája, fizikai skálája és eredeti felosztása eltérő, ezért nem minden mérés vagy osztálykimenet vethető össze közvetlenül. A számítási keret korlátozhatja a kezdőértékek, hiperparaméter-próbák és komplex modellek számát.

Külön kockázat a szemantikus és objektumszintű eredmények összekeverése. Egy példányszintű modellből származtatott bináris maszk alkalmas közös szemantikus mérésre, de nem azonos a modell saját szemantikus előrejelzésével. A gyors szemantikus profil sem lesz automatikusan gyorsabb attól, hogy kihagyja a példányszintű utófeldolgozást: a modell előrecsatolásának költsége csak külön optimalizált hálózat vagy export esetén csökken. A rendszer kutatási eszköz, ezért a technikai összehasonlító vizsgálat nem értelmezhető klinikai, diagnosztikai vagy szabályozási validációként.

A modell működéséhez tartozó jelenlegi objektumrekonstrukciót végző utófeldolgozók a szemantikus maszkot is a rekonstruált objektumokból állítják elő, ezért az objektumszintű kimenet elhagyása nem feltétlenül kapcsolja ki a rekonstrukció számítását. Önálló gyors szemantikus útvonal csak kifejezetten megvalósított és külön mért viselkedésként állítható. Ugyanígy az előrejelzés teljesképes összeillesztése nem változtatja meg a kivágásonként működő összehasonlító vizsgálat mérési egységét.

A követelmények lezárásakor külön ellenőrzendő a végső eredmény osztály- és szemantikusnézet-szerződése, a feladatprofil-metaadat, a tanítás véletlen kezdőértékeinek kezelése és a modellállapot kiválasztásának szabálya, továbbá az erőforrásmérések összehasonlítható időhatára. Ezek a meglévő rendszerre épülő, konkrétan azonosítható feladatok. A fejezet tervezési állításai akkor tekinthetők teljesítettnek, ha az implementáció mellett az elfogadási feltételek és a hozzájuk tartozó ellenőrzések is rendelkezésre állnak.

## Kapcsolódó belső források

- [Magas szintű architektúra](../arch/highlevel_architecture.md)
- [Feldolgozási architektúra](../arch/pipeline_architecture.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
