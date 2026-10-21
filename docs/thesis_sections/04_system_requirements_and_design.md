# A saját rendszer követelményei és tervezése

> Készültség: Kidolgozás alatt; a kóddal összevetett tervezési változat, 2026. október 21.

> Forrásállapot: a korábbi címszerkezet megtartásával, a jelenlegi alkalmazási esetek, regiszterek és adattípusok alapján bővítve. A követelmény és a megvalósítás állapota külön szerepel; a DOCX-et ez a szerkesztés nem módosítja.

A dolgozat saját rendszere a NucleoBench, amelynek feladata eltérő sejtmag-szegmentációs eljárások közös kísérleti környezetben történő tanítása, futtatása, értékelése és összehasonlítása. A rendszer tervezésének alapelve, hogy az összehasonlíthatóság érdekében közös szerződést biztosítson az adatkezeléshez, a futások nyilvántartásához és a méréshez, ugyanakkor ne kényszerítse a különböző modelleket szakmailag indokolatlanul azonos belső reprezentációra. A modellhez tartozó target, veszteségfüggvény, nyers kimenet, decoder és szükséges utófeldolgozás ezért egy összetartozó modellintegráció része.

## Funkcionális követelmények

A rendszernek több, eltérő könyvtár- és annotációs struktúrájú patológiai adathalmazt kell betöltenie és egységes belső formára alakítania. Az adat-előkészítésnek támogatnia kell a determinisztikus splitképzést, a képek patch-ekre bontását, az annotációk transzformációját, valamint a preprocesselt cache és az azt leíró manifest ellenőrzését. Az instance- és osztályinformációt akkor is meg kell őrizni, ha egy adott modell tanítása csak bináris szemantikus maszkot használ.

A modellrétegnek lehetővé kell tennie több modellcsalád regisztrálását, létrehozását és konfigurálását. Egy modell definíciójához nemcsak a hálózat konstruktora tartozik, hanem a bemeneti követelmény, a targetképzés, a loss, a nyers kimenet értelmezése és a decoder azonosítása is. A tanításnak checkpointot és visszakövethető futási artifactokat kell előállítania, az eval folyamatnak pedig támogatnia kell a küszöbök és más kiválasztási paraméterek validációs adaton történő beállítását. A test futás kizárólag rögzített konfigurációval történhet.

Az inferencia eredményeként a rendszernek szemantikus maszkot, instance-maszkot, opcionális osztálytérképet és a feldolgozást leíró metaadatot kell kezelnie. A kiértékelésnek szemantikus, instance- és erőforrás-metrikákat kell számítania, a futások összehasonlításának pedig a konfigurációs különbségeket is láthatóvá kell tennie. A véglegesített futásokból olyan inference release-ek készíthetők, amelyek egy konkrét feladatprofilhoz kötik a checkpointot, a teljes pipeline-konfigurációt, a támogató benchmarkeredményeket és az ismert korlátokat.

A rendszer használatában három eltérő döntési helyzet különül el. A kísérletet összeállító felhasználó adathalmazt, modellváltozatot és feldolgozási beállításokat választ, majd tanítást és validációt indít. Az eredményeket értékelő felhasználó már meglévő futásokat vet össze, és egy kiválasztott konfigurációhoz külön tesztmérést kér. Az elkészült modellt alkalmazó felhasználó új képeket dolgoz fel a mentett beállításokkal, referenciaannotáció nélkül. E szerepek egy helyi kutatási alkalmazásban ugyanahhoz a személyhez is tartozhatnak, de a folyamatok és az adathasználat szabályai ettől még különböznek.

A tanítás és validáció szokásos futása nem végezhet automatikus végső tesztet. A tesztet egy már kiválasztott futáshoz kell kapcsolni, és a hiányzó validációs küszöböt hibaként kell kezelni. Az annotáció nélküli predikció ezzel szemben nem számíthat pontossági metrikát pusztán a modell saját kimenetéből. A release-folyamatnak a kiválasztott futást kell csomagolnia; a célként meghatározott feladatprofilhoz kötés további metaadat-szerződést igényel, amelynek teljes megvalósítása még lezárandó feladat.

A követelmények ellenőrizhetőségét a bemenet és az elvárt kimenet összekapcsolása biztosítja. Egy adathalmaz-import elfogadási feltétele például a kép és az annotáció térbeli egyezése, valamint az objektumazonosítók megőrzése. Egy modellintegrációé a végrehajtható forward–target–loss út és a hozzá illeszkedő rekonstrukció. Egy tesztfutásé a mentett checkpoint és küszöb használata, valamint a külön tesztartifact. Egy release-é pedig az, hogy a fejlesztői munkakönyvtártól elkülönítve is azonosítható legyen a modell és az alkalmazott feldolgozás.

## Nem funkcionális követelmények

A legfontosabb nem funkcionális követelmény a reprodukálhatóság. Egy eredményhez vissza kell keresni a felhasznált adathalmazt és splitet, a konfigurációt, a random seedet, a modellváltozatot, a checkpointot, a szoftverkörnyezetet és az upstream forrást. Az összehasonlíthatóság érdekében a közös metrikáknak és matching szabályoknak minden modellnél azonos implementációból kell származniuk.

A rendszernek modulárisan bővíthetőnek kell lennie, de a bővíthetőség nem jelent tetszőleges komponenscserét. Egy új modell akkor tekinthető integráltnak, ha a teljes, modellfüggő útvonal — target, loss, output adapter, decoder és postprocessing — konzisztensen működik. A konfigurációhibákat lehetőség szerint futtatás előtti ellenőrzéseknek kell jelezniük. További követelmény a számítási erőforrások követhetősége, a harmadik féltől származó kódok és adatok provenance- és licencinformációinak megőrzése, valamint a lokális, egyfelhasználós kutatási működés stabil támogatása.

A megbízhatóság szempontjából különösen fontos a hosszú számítás előtt elvégezhető ellenőrzés. A konfiguráció típusa és tartománya, a modell bemeneti geometriája, a rendelkezésre álló annotáció és az utófeldolgozó szükséges kimenete ellenőrizhető a kísérlet megkezdése előtt vagy annak korai szakaszában. A CUDA-előellenőrzés ideiglenes modellen teljes optimalizálási lépést próbál ki, így a nyilvánvaló memóriaprobléma még a tényleges tanítás előtt jelezhető. Ez nem garantálja minden későbbi futási hiba kizárását, de csökkenti a költségesen félbeszakadó kísérletek számát.

A kezelhetőség követelménye szerint a grafikus és parancssori felület ugyanazt a futtatási jelentést közvetítse. A beállítások megjelenítése központi sémákból és konstansokból származzon, hogy az engedélyezett modellparaméterek és rendszerkorlátok ne térjenek el a háttérfolyamat által elfogadott értékektől. A kísérleti konfiguráció mentése után a futás ne függjön a szerkesztőfelület későbbi állapotától. A folyamatnapló és az artifactok maradjanak elérhetők akkor is, ha a felhasználó időközben másik nézetre vált.

## A rendszer moduláris architektúrája

A NucleoBench feldolgozási lánca felelősségi körök szerint szétválasztott rétegekből áll:

```text
dataset parser és splitkezelés
  -> preprocessing, tiling és augmentáció
  -> modellfüggő targetképzés és tanítás
  -> nyers modellkimenet
  -> modellfüggő dekódolás
  -> postprocessing
  -> közös eredményartifact
  -> értékelés és összehasonlítás
  -> feladatprofil és release export
```

A felhasználói felület és a parancssori belépési pontok alkalmazási eseteket indítanak. A train/eval, test és prediction folyamatok külön use case-ként jelennek meg, és az újrafelhasználható pipeline-modulokat hívják. Ez a határ megakadályozza, hogy a grafikus felülethez kötött állapotkezelés bekerüljön a mérési vagy modellkódba, miközben ugyanaz a futtatási logika CLI-ből és GUI-ból is elérhető marad.

Az architektúra felső rétege a QML-alapú megjelenítés és az azt kiszolgáló Python-vezérlők együttese. A vezérlő feladata a felhasználói kérés összeállítása, a folyamat elindítása és az állapot visszajelzése. A számítási lépések az alkalmazási esetekhez, majd az újrafelhasználható feldolgozó szolgáltatásokhoz tartoznak. A grafikus felületről indított kísérletek külön folyamatban futnak, így a hosszú tanítás és annak konzolkimenete elkülönül a felület eseménykezelésétől. A felület nézetei ezért felhasználói munkafolyamatokat követnek, a belső csomagok pedig felelősségi köröket.

Az adatkezelési réteg adathalmaz-specifikus parsereket használ. Ezek feladata az eredeti fájlformátum, a minták és az annotációk értelmezése; a felosztás, az előfeldolgozás és a tanítás már közös szolgáltatásra támaszkodik. A szétválasztás oka, hogy egy új annotációs formátum támogatása ne követeljen módosítást a metrikaszámításban vagy a felhasználói felületen. A csoportazonosító és a mintaszerep még a képkivágások elkészítése előtt szükséges, mert a kivágások utólagos véletlen elosztása adatszivárgást okozhatna.

Az előfeldolgozott adatok újrafelhasználható gyorsítótárat alkotnak. A gyorsítótár használatáról a manifestben rögzített adatforrás, felosztás, transzformáció és geometria alapján kell dönteni, nem pusztán a célkönyvtár létezéséből. A futás a felhasznált manifest pillanatfelvételét őrzi meg. Így a nagy képi állományokat nem szükséges minden kísérlethez lemásolni, miközben az eredményhez kapcsolódó adatkiválasztás visszakövethető marad. Ez a megoldás a tárhelyigény és az ellenőrizhetőség közötti tudatos tervezési kompromisszum.

Az eredménykezelési réteg alapegysége az azonosított futáskönyvtár. A konfiguráció, a checkpoint, az adathalmaz-manifestek, a mintánkénti metrikák, az összesítések és a vizualizációk együtt írják le a kísérletet. Az összehasonlító eszköz ezekből az artifactokból dolgozik, ezért a mérési eredmény értelmezése nem függhet kizárólag a tanítás közben memóriában tartott objektumoktól. A mentett futás egyúttal a teszt és a release export kiindulópontja.

## A pipeline-komponensek egységes interfészei

Az egységes interfész célja nem az összes modell azonos alakúvá kényszerítése, hanem az adatátadás egyértelművé tétele. A modellregiszterhez capability metaadat, input adapter, target builder, loss adapter, output adapter és decoder tartozhat. A nyers predikcióból először modellfüggő dekódolás készít értelmezhető köztes eredményt, ezt követi az instance-rekonstrukció és az általános export vagy értékelés.

A közös eredmény legalább egy bináris szemantikus maszkot, egy egész címkéket tartalmazó instance-maszkot és metaadatot kezel; az osztálytérkép opcionális. Instance-modell esetén a szemantikus nézet előállítható a végső instance-maszkból, de ezt meg kell különböztetni a modell saját szemantikus ágának kimenetétől. Új szemantikus head hozzáadása már új modellváltozatnak minősül, amely külön tanítást és benchmarkot igényel.

A jelenlegi kód ezt több, eltérő feldolgozottsági szintű adattípussal közelíti meg. A nyers predikciós artifact a modell saját kimeneti tömbjeit és metaadatait tartalmazza. A dekódolt artifact közös valószínűségi térképet, valamint opcionális távolság-, sugár-, HV-, áramlási vagy típustérképet hordoz. A végső szegmentációs artifact szemantikus maszkot, opcionális instance-maszkot és metaadatot ad át. Az értékelés kompatibilitási rekordja a dekódolt predikciót a referenciamaszkokkal kapcsolja össze. A megvalósításban ezek rendre a `RawPredictionArtifact`, `DecodedPredictionArtifact`, `SegmentationArtifact` és `PredictionRecord` típusok.

A rétegek közötti határ azért lényeges, mert egy logit még nem maszk, a dekódolt geometriai térkép pedig még nem feltétlenül különálló objektumok halmaza. A dekódernek kell ismernie például a szemantikus logit aktivációját vagy a többcsatornás kimenet jelentését; az utófeldolgozó ebből rekonstruálja az objektumokat. A metrikaszámításnak már az előre jelzett és referencia-szegmentációt kell összevetnie. Így a modellkimenet változása nem terjed ellenőrizetlenül a teljes rendszerre.

A közös adattípusok megléte nem jelenti a teljes tervezett eredményszerződés kész állapotát. A végső artifact jelenleg nem rendelkezik külön osztálytérképmezővel, és nem tárol két külön nevesített szemantikus nézetet. A típustérkép a köztes reprezentációban már megjelenhet, de ebből még nem következik egységes, osztálytudatos értékelés és release-kimenet. Ezeket a szerződésbővítéseket a meglévő fogyasztók kompatibilitásának megőrzésével kell lezárni.

A térbeli illesztés ugyancsak interfészszerződés. Az átfedő teljes kimenetek átlagolása és a nagyobb bemenet kisebb érvényes középrégiójának összeillesztése külön stratégia. A közös tiling-regiszter lehetővé teszi, hogy e műveleteket több kompatibilis modell használja modellnév szerinti elágazások nélkül. A konfiguráció együtt rögzíti a bemeneti kivágást, a kimeneti méretet, az eltolást és a paddinget; az érvényes kimenetek között nem maradhat lefedetlen rés. A modellfüggő geometriai ellenőrzés és az általános összeillesztési stratégia ezzel külön felelősséget kap.

## A feladatspecifikus pipeline- és release-profilok terve

A rendszer saját eredménye nem egy mesterségesen összeállított, minden feladatra univerzális hibrid modell. A különböző modellek kimeneti reprezentációja és instance-rekonstrukciója szorosan kötődik a tanítási célhoz, ezért belső elemeik szabad kombinálása módszertanilag nem lenne megalapozott. A NucleoBench ehelyett közös bizonyítékot állít elő annak eldöntéséhez, hogy egy adott feladatra melyik teljes pipeline alkalmas.

A kezdeti profiljelöltek a gyors szemantikus szegmentáció, a kiegyensúlyozott instance-szegmentáció, a pontosságorientált instance-szegmentáció, a típust is szolgáltató sejtmag-szegmentáció, valamint megfelelő evidencia esetén a cross-dataset generalista profil. Minden profilhoz rögzíteni kell a feladatot, a szükséges kimenetet, a céladatokra vonatkozó feltételezéseket, az erőforráskorlátokat, a teljes preprocessing–modell–postprocessing konfigurációt, a kiválasztást alátámasztó futásokat és az ismert korlátokat. Több profil csak akkor indokolt, ha valóban eltérő követelményt képviselnek.

| Profiljelölt | Szükséges kimenet | A kiválasztáshoz szükséges bizonyíték |
| --- | --- | --- |
| Gyors szemantikus | Bináris sejtmagmaszk | Elégséges Dice/IoU mellett mért teljes feldolgozási idő és memóriaigény |
| Kiegyensúlyozott instance | Egyedi objektumazonosítók | PQ/AJI, detektálási hibák és erőforráskorlátok együttes értékelése |
| Pontosságorientált instance | Megbízható objektumszétválasztás | A céladaton igazolt objektumszintű előny, a többletköltség feltüntetésével |
| Típust szolgáltató | Objektum és hozzá rendelhető osztály | Kompatibilis annotáció, tanított típuság és külön ellenőrzött típusmetrika |
| Generalista | Több tartományban értelmezhető szegmentáció | Tanításban és kiválasztásban nem használt tartományon végzett mérés |

E táblázat tervezési követelményeket tartalmaz, nem már kiválasztott nyertes modelleket. A kiválasztás először kizárja a kimeneti vagy erőforrás-feltételeket nem teljesítő konfigurációkat, majd a fennmaradók kompromisszumait értékeli. A minimálisan elvárt pontosságot és a megengedett feldolgozási költséget a célfeladathoz kell előre meghatározni. Ha nincs elegendő mérési bizonyíték egy profilhoz, annak státusza jelölt marad.

A kiadási csomag és a profil külön fogalom. A csomag a modell technikai futtathatóságát biztosítja; a profil az alkalmazási feltételeket és a kiválasztás indokát rögzíti. A jelenlegi exporter mentett futásból Python-alapú inferenciacsomagot készít konfigurációval és checkpointtal. A teljes feladatprofil-manifest hozzáadása tervezett bővítés. Az export tehát önmagában nem bizonyítja sem a profil követelményeinek teljesülését, sem az eltérő környezetekben való korlátlan hordozhatóságot.

## Technológiai és implementációs döntések

A modellek közös PyTorch-alapú környezetben futnak. Ez egységes adatkezelést, mérési kódot és artifactformátumot tesz lehetővé, miközben az upstream repository-k a modellarchitektúra és a módszerspecifikus viselkedés referenciái maradnak. Az ilyen integráció `reference_aligned` szintű lehet, de nem tekinthető automatikusan az upstream release teljes reprodukciójának. A natív környezetben végzett, bit- vagy metrikaszintű reprodukció külön vizsgálat tárgya.

A konfiguráció elkülöníti a felhasználó által választott értékeket, a rendszerkorlátokat és a verziózott benchmark preseteket. A modelldefiníció köti össze a felhasználói konfigurációt a modellkonstruktorral és a modellfüggő pipeline-elemekkel. A release nem pusztán egy súlyfájl, hanem a checkpoint, a konfiguráció, a feladat- és kimeneti szerződés, a provenance, a benchmarkbizonyíték és a korlátok együttese.

A felhasználói alapkonfiguráció a mindennapi kísérletezés kiindulópontja, míg a preset egy konkrét modellváltozat verziózott kísérleti ajánlása. A presethez tartozó eredet- és eltérésinformáció teszi értelmezhetővé, hogy egy futás belső baseline-t vagy referenciaillesztett változatot vizsgál. A végrehajtás tényleges konfigurációját külön kell menteni, mert az alapértékek vagy a preset későbbi módosítása nem írhatja át visszamenőleg a korábbi kísérlet jelentését. Predikciónál ezért a mentett futás az elsődleges forrás, a felülbírálás pedig dokumentálandó eltérés.

A tanítás modellfüggő felügyeletet használ. A bináris előtérmaszk elegendő lehet a szemantikus baseline-hoz, de a távolság-, sugár-, HV- vagy áramlási targetekhez meg kell őrizni az egyedi objektumazonosítókat. A közös keretrendszer feladata e célreprezentációk előállításának és veszteségeinek következetes meghívása, nem azok egységes bináris lossra cserélése. A target builder és a loss azonosítója a modelldefiníció része; a konkrét tanítási végrehajtás modellfüggő illesztéseket is tartalmaz, ezért a jelenlegi regiszter nem tekinthető tetszőleges külső modell automatikus pluginrendszerének.

## Korlátok és tervezési kockázatok

A közös környezet csökkenti a mérési különbségeket, de a referenciaillesztett portok nem feltétlenül adják vissza az upstream pipeline minden részletét. Az adathalmazok annotációs taxonómiája, fizikai skálája és eredeti felosztása eltérő, ezért nem minden mérés vagy osztálykimenet vethető össze közvetlenül. A számítási keret korlátozhatja a seedek, hiperparaméter-próbák és komplex modellek számát.

Külön kockázat a szemantikus és instance eredmények összekeverése. Egy instance-modellből származtatott bináris maszk alkalmas közös szemantikus mérésre, de nem azonos egy natív szemantikus predikcióval. A gyors szemantikus profil sem lesz automatikusan gyorsabb attól, hogy kihagyja az instance-utófeldolgozást: a modell forward költsége csak külön optimalizált hálózat vagy export esetén csökken. A rendszer kutatási eszköz, ezért a technikai benchmark nem értelmezhető klinikai, diagnosztikai vagy szabályozási validációként.

A jelenlegi modellnatív instance-utófeldolgozók a szemantikus maszkot is a rekonstruált objektumokból állítják elő, ezért az instance-kimenet elhagyása nem feltétlenül kapcsolja ki a rekonstrukció számítását. Önálló gyors szemantikus útvonal csak kifejezetten megvalósított és külön mért viselkedésként állítható. Ugyanígy az inferencia teljesképes összeillesztése nem változtatja meg a kivágásonként működő benchmark mérési egységét.

A követelmények lezárásakor külön ellenőrzendő a végső eredmény osztály- és szemantikusnézet-szerződése, a feladatprofil-metaadat, a tanítás seedkezelése és a checkpointkiválasztás szabálya, továbbá az erőforrásmérések összehasonlítható időhatára. Ezek a meglévő rendszerre épülő, konkrétan azonosítható feladatok. A fejezet tervezési állításai akkor tekinthetők teljesítettnek, ha az implementáció mellett az elfogadási feltételek és a hozzájuk tartozó ellenőrzések is rendelkezésre állnak.

## Kapcsolódó belső források

- [Magas szintű architektúra](../arch/highlevel_architecture.md)
- [Pipeline-architektúra](../arch/pipeline_architecture.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
