# NucleoBench – Követelmények

Változat: 0.8

Dátum: 2026-11-30

Állapot: Egyeztetési tervezet.

A követelmények egyetlen nyilvántartása a **[három munkalapos Excel-munkafüzet](NucleoBench_kovetelmenyek.xlsx)**. A követelményeket közvetlenül ebben a fájlban kell áttekinteni és szerkeszteni. A kapcsolatok az egyes követelményblokkokból közvetlenül megnyithatók.

| Munkalap | Tartalom | Rekord |
| --- | --- | ---: |
| CRS | Vevői követelmények: PathoVR, minőségi, belső; külön GUI-azonosítóval minden menüpont. | 17 |
| SysRS | A teljes rendszer ellenőrizhető működése. | 27 |
| SWRS | Levezetett szoftverviselkedés és adatszerződések, új javaslatként. | 30 |

## Rendszerhatár és nyitott döntések

A VR-projekt neve PathoVR; jelenleg beépített StarDist modellt használ. A jelenlegi bekötés bővíthetősége és más modell fogadásának lehetősége még nem ismert.

A VR-átadás tervezett határa: 256 × 256 pixeles TIFF/PNG patch, azonos formátumú és méretű példánymaszk, objektumindexek és darabszám, valamint ONNX-modell. A JPEG elhagyását a felhasználó egyezteti a VR-projekttel.

A VR-projekt WSI-felosztása, 3D-megjelenítése, morfológiai számításai és globális objektumegyesítése nem részei ennek az átadási követelménynek.

Nyitott az indexek és darabszám kísérőadatának pontos átadási formája, a TIFF/PNG adattípusa, a patch-széli részleges objektumok szabálya, az ONNX-gráfon kívüli feldolgozás felelőse és a fogadó integráció bővíthetősége. Az exportellenőrzés toleranciáit és a modellválasztás számszerű határait még rögzíteni kell. Az annotálatlan VR-képeken referenciaalapú pontosság nem igazolható.

A konzultációs összefoglalók korábbi egyeztetések anyagai; az aktív követelményeket az Excel-munkafüzet tartalmazza. A szakdolgozat szerkezeti és irodalmi kötelezettségei nem termékkövetelmények.

## Olvasás és szerkesztés

Egy nyolcsoros blokk egy követelmény. A két kapcsolati oszlop irányonként nyolc külön cellát tartalmaz; a többi mező a blokk nyolc során függőlegesen összevont cella. A csoportok a CRS-en belül vevői igényeket jelölnek, nem külön követelményszinteket. A `CRS-GUI-001`–`008` azonosítók a belső csoport részei, a jelenlegi nyolc menüponthoz tartoznak. Az azonosítók csoportonként 001-től folytonosak; a blokkok csoport, azon belül azonosító szerint rendezettek. A VR-csoport rekordjai minden szinten VR-azonosítót kaptak.

A rekordmezők: Azonosító, Csoport, Cím, Követelmény, Elfogadási feltétel, Állapot, Teljesíti ↑, Teljesítik ↓, Pontosítás / megjegyzés. A zöld ↑ magasabb szintű, a piros ↓ alacsonyabb szintű követelményre mutat. A CRS-nek nincs magasabb szintű szülője, a SWRS-nek ebben a nyilvántartásban nincs alacsonyabb követelményszintje. A köztes kapcsolatok mindkét irányban kitöltöttek.

Minden kitöltött kapcsolati cella egyetlen azonosítót tartalmaz, és közvetlenül a hivatkozott követelmény blokkkezdő cellájához ugrik. A kihasználatlan kapcsolati helyek üresek. Jelenleg legfeljebb hat hely foglalt egy irányban, így a nyolc hely tartalékot is biztosít. A linkek az azonosítót keresik meg a célmunkalapon.

Az Excelben a fejlécek és az azonosítóoszlop rögzítettek. Az összevont mezők miatt a három követelménylap nem strukturált Excel-táblázat, és nincs rajtuk hagyományos táblázatszűrés. Egy követelmény nyolc sorát együtt kell mozgatni; a soronkénti rendezés nem használható. Az állapot oszlop a követelmény jóváhagyási állapota, nem a megvalósítás vagy a tesztelés eredménye. Minden rekord tervezet. A nyitott döntések külön oszlopban láthatók.

A minőségi vevői követelmények külön rögzítik a modulok egységtesztelését és a saját funkcionális kód 100%-os függvény-, sor- és elágazáslefedettségét (CRS-QA-001), a PathoVR-integráció eredményegyezését (CRS-QA-002), valamint a követelménykövetést és ellenőrzési bizonyítékokat (CRS-QA-003). Ezek tervezett elfogadási feltételek, nem a jelenlegi kód igazolt eredményei. A közös modell-összehasonlítás egymás után futtatott modellekkel is elvégezhető.

A 0.6-os tervezetben az azonosítók a kért rendezés részeként újraszámozást kaptak; a korábbi változatok azonosítói önmagukban nem azonosítják megbízhatóan az új rekordokat. A 0.8-as revízióban a követelménykövetés tartalma a felhasználó által létrehozott CRS-QA-003 rekordba került; a CRS-QA-002 a PathoVR-integráció ellenőrzése. További szerkesztéskor a mostani azonosítókat kell megtartani. A levezetési kapcsolat nem bizonyít sikeres megvalósítást vagy tesztet; az ellenőrzések és bizonyítékaik külön minőségi csomagban kezelendők. A kapcsolat módosításakor a szülő és gyermek mezőjét is frissíteni kell.
