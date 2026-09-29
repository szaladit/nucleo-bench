# A saját rendszer követelményei és tervezése

> Készültség: Első kidolgozott változat

> Forrásállapot: a DOCX 2026. szeptember 29-i címszerkezete alapján, a NucleoBench aktuális architektúra- és döntési dokumentumaival kiegészítve; az eredeti DOCX változatlan.

A dolgozat saját rendszere a NucleoBench, amelynek feladata eltérő sejtmag-szegmentációs eljárások közös kísérleti környezetben történő tanítása, futtatása, értékelése és összehasonlítása. A rendszer tervezésének alapelve, hogy az összehasonlíthatóság érdekében közös szerződést biztosítson az adatkezeléshez, a futások nyilvántartásához és a méréshez, ugyanakkor ne kényszerítse a különböző modelleket szakmailag indokolatlanul azonos belső reprezentációra. A modellhez tartozó target, veszteségfüggvény, nyers kimenet, decoder és szükséges utófeldolgozás ezért egy összetartozó modellintegráció része.

## Funkcionális követelmények

A rendszernek több, eltérő könyvtár- és annotációs struktúrájú patológiai adathalmazt kell betöltenie és egységes belső formára alakítania. Az adat-előkészítésnek támogatnia kell a determinisztikus splitképzést, a képek patch-ekre bontását, az annotációk transzformációját, valamint a preprocesselt cache és az azt leíró manifest ellenőrzését. Az instance- és osztályinformációt akkor is meg kell őrizni, ha egy adott modell tanítása csak bináris szemantikus maszkot használ.

A modellrétegnek lehetővé kell tennie több modellcsalád regisztrálását, létrehozását és konfigurálását. Egy modell definíciójához nemcsak a hálózat konstruktora tartozik, hanem a bemeneti követelmény, a targetképzés, a loss, a nyers kimenet értelmezése és a decoder azonosítása is. A tanításnak checkpointot és visszakövethető futási artifactokat kell előállítania, az eval folyamatnak pedig támogatnia kell a küszöbök és más kiválasztási paraméterek validációs adaton történő beállítását. A test futás kizárólag rögzített konfigurációval történhet.

Az inferencia eredményeként a rendszernek szemantikus maszkot, instance-maszkot, opcionális osztálytérképet és a feldolgozást leíró metaadatot kell kezelnie. A kiértékelésnek szemantikus, instance- és erőforrás-metrikákat kell számítania, a futások összehasonlításának pedig a konfigurációs különbségeket is láthatóvá kell tennie. A véglegesített futásokból olyan inference release-ek készíthetők, amelyek egy konkrét feladatprofilhoz kötik a checkpointot, a teljes pipeline-konfigurációt, a támogató benchmarkeredményeket és az ismert korlátokat.

## Nem funkcionális követelmények

A legfontosabb nem funkcionális követelmény a reprodukálhatóság. Egy eredményhez vissza kell keresni a felhasznált adathalmazt és splitet, a konfigurációt, a random seedet, a modellváltozatot, a checkpointot, a szoftverkörnyezetet és az upstream forrást. Az összehasonlíthatóság érdekében a közös metrikáknak és matching szabályoknak minden modellnél azonos implementációból kell származniuk.

A rendszernek modulárisan bővíthetőnek kell lennie, de a bővíthetőség nem jelent tetszőleges komponenscserét. Egy új modell akkor tekinthető integráltnak, ha a teljes, modellfüggő útvonal — target, loss, output adapter, decoder és postprocessing — konzisztensen működik. A konfigurációhibákat lehetőség szerint futtatás előtti ellenőrzéseknek kell jelezniük. További követelmény a számítási erőforrások követhetősége, a harmadik féltől származó kódok és adatok provenance- és licencinformációinak megőrzése, valamint a lokális, egyfelhasználós kutatási működés stabil támogatása.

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

## A pipeline-komponensek egységes interfészei

Az egységes interfész célja nem az összes modell azonos alakúvá kényszerítése, hanem az adatátadás egyértelművé tétele. A modellregiszterhez capability metaadat, input adapter, target builder, loss adapter, output adapter és decoder tartozhat. A nyers predikcióból először modellfüggő dekódolás készít értelmezhető köztes eredményt, ezt követi az instance-rekonstrukció és az általános export vagy értékelés.

A közös eredmény legalább egy bináris szemantikus maszkot, egy egész címkéket tartalmazó instance-maszkot és metaadatot kezel; az osztálytérkép opcionális. Instance-modell esetén a szemantikus nézet előállítható a végső instance-maszkból, de ezt meg kell különböztetni a modell saját szemantikus ágának kimenetétől. Új szemantikus head hozzáadása már új modellváltozatnak minősül, amely külön tanítást és benchmarkot igényel.

## A feladatspecifikus pipeline- és release-profilok terve

A rendszer saját eredménye nem egy mesterségesen összeállított, minden feladatra univerzális hibrid modell. A különböző modellek kimeneti reprezentációja és instance-rekonstrukciója szorosan kötődik a tanítási célhoz, ezért belső elemeik szabad kombinálása módszertanilag nem lenne megalapozott. A NucleoBench ehelyett közös bizonyítékot állít elő annak eldöntéséhez, hogy egy adott feladatra melyik teljes pipeline alkalmas.

A kezdeti profiljelöltek a gyors szemantikus szegmentáció, a kiegyensúlyozott instance-szegmentáció, a pontosságorientált instance-szegmentáció, a típust is szolgáltató sejtmag-szegmentáció, valamint megfelelő evidencia esetén a cross-dataset generalista profil. Minden profilhoz rögzíteni kell a feladatot, a szükséges kimenetet, a céladatokra vonatkozó feltételezéseket, az erőforráskorlátokat, a teljes preprocessing–modell–postprocessing konfigurációt, a kiválasztást alátámasztó futásokat és az ismert korlátokat. Több profil csak akkor indokolt, ha valóban eltérő követelményt képviselnek.

## Technológiai és implementációs döntések

A modellek közös PyTorch-alapú környezetben futnak. Ez egységes adatkezelést, mérési kódot és artifactformátumot tesz lehetővé, miközben az upstream repository-k a modellarchitektúra és a módszerspecifikus viselkedés referenciái maradnak. Az ilyen integráció `reference_aligned` szintű lehet, de nem tekinthető automatikusan az upstream release teljes reprodukciójának. A natív környezetben végzett, bit- vagy metrikaszintű reprodukció külön vizsgálat tárgya.

A konfiguráció elkülöníti a felhasználó által választott értékeket, a rendszerkorlátokat és a verziózott benchmark preseteket. A modelldefiníció köti össze a felhasználói konfigurációt a modellkonstruktorral és a modellfüggő pipeline-elemekkel. A release nem pusztán egy súlyfájl, hanem a checkpoint, a konfiguráció, a feladat- és kimeneti szerződés, a provenance, a benchmarkbizonyíték és a korlátok együttese.

## Korlátok és tervezési kockázatok

A közös környezet csökkenti a mérési különbségeket, de a referenciaillesztett portok nem feltétlenül adják vissza az upstream pipeline minden részletét. Az adathalmazok annotációs taxonómiája, fizikai skálája és eredeti felosztása eltérő, ezért nem minden mérés vagy osztálykimenet vethető össze közvetlenül. A számítási keret korlátozhatja a seedek, hiperparaméter-próbák és komplex modellek számát.

Külön kockázat a szemantikus és instance eredmények összekeverése. Egy instance-modellből származtatott bináris maszk alkalmas közös szemantikus mérésre, de nem azonos egy natív szemantikus predikcióval. A gyors szemantikus profil sem lesz automatikusan gyorsabb attól, hogy kihagyja az instance-utófeldolgozást: a modell forward költsége csak külön optimalizált hálózat vagy export esetén csökken. A rendszer kutatási eszköz, ezért a technikai benchmark nem értelmezhető klinikai, diagnosztikai vagy szabályozási validációként.

## Kapcsolódó belső források

- [Magas szintű architektúra](../arch/highlevel_architecture.md)
- [Pipeline-architektúra](../arch/pipeline_architecture.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
