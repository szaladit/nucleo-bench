# NucleoBench – A PathoVR-projekthez illő szegmentációs modell kiválasztása

Dátum: 2026. november 29.  
Állapot: Konzultációs összefoglaló és egyeztetési javaslat; nem jóváhagyott követelményalap vagy teljesítési jelentés.

## A projekt célja

A kapcsolódó VR-projekt neve **PathoVR**; az összefoglalóban a VR-projekt és a VR-alkalmazás megnevezés erre utal.

Pontosított feladathatár: a fejlesztő átadandó eredménye a VR-projekthez megfelelő, betanított és ellenőrzött ONNX-modell, a közvetlen felhasználásához szükséges leírással. A VR-menürendszer és a 3D-s megjelenítés a fogadó projekt része. A végfelhasználók és a használat célja (például kutatás vagy oktatás) még tisztázandók. A kész maszkok külön szolgáltatásként való előállítása nem automatikus vállalás; az elő- és utófeldolgozás felelősségi határa továbbra is egyeztetendő. Az alábbi kérdéseket ennek megfelelően kell értelmezni.

A cél a VR-projekt számára igazolhatóan megfelelő sejtmag-szegmentáló megoldás átadása, amelyből magszám és objektumonkénti morfológiai jellemzők számolhatók. A NucleoBench ennek érdekében támogatja a modellek összehasonlítását, szükség szerinti tanítását, kiválasztását és az átadás ellenőrzését.

A négy CRS-fejezet közös célja ennek a feladatnak a kiszolgálása: a sejtmagok szegmentálása, a feladathoz megfelelő modell kiválasztása, a VR-integráció és a megoldás ellenőrizhető minősége.

A VR-alkalmazás és a NucleoBench felelősségi határa még pontosítandó: külön döntés, hogy a NucleoBench csak modellt és feldolgozási leírást ad át, vagy kész példánymaszkot is szolgáltat. A morfológiai jellemzők számítása nem válik automatikusan NucleoBench-feladattá attól, hogy a szegmentáció ezeket lehetővé teszi.

## A Hugging Face és a NucleoBench szerepe

A Hugging Face eszközeivel is lehet modelleket értékelni, összehasonlítani és értékelési folyamatokat összeállítani. A modell-összehasonlítás általános lehetősége ezért nem állítható a NucleoBench egyedi képességeként. A modellkártyák tanítási adatokat, felhasználási korlátokat és közölt eredményeket is tartalmazhatnak. [Hugging Face Evaluate](https://huggingface.co/docs/evaluate/a_quick_tour), [modellkártyák](https://huggingface.co/docs/hub/main/model-cards).

A NucleoBench feladatspecifikus értéke a következő cél teljesítése:

> A NucleoBench a VR-projekt képein és felhasználási feltételei mellett választja ki és ellenőrzi azt a szegmentáló megoldást, amelyből megfelelő pontossággal számolhatók az egyes sejtmagok és azok alakjellemzői. A jelöltek között nyilvánosan elérhető előtanított modell is szerepelhet.

Nem előzetes vállalás, hogy a saját betanított modell minden külső modellnél jobb lesz. A kiválasztási eljárásnak kell megbízhatónak lennie. Ha a közös vizsgálatban egy kész modell teljesíti jobban a VR-projekt feltételeit, annak kiválasztása szakmailag indokolt eredmény.

Az, hogy ez a mérnöki és kísérleti hozzájárulás elegendő-e a diplomamunkához, illetve szükséges-e saját algoritmikus módosítás, a konzulenssel külön egyeztetendő. Ez nem termékfunkció és nem dönthető el pusztán a rendelkezésre álló eszközök összehasonlításából.

## Fontos követelménypontosítás: különálló sejtmagok

A 2026. november 29-i áttekintéskor a [CRS-SEG-001](../requirements/stakeholder_requirements.md#crs-seg-001) olyan maszkot ír le, amely elkülöníti a sejtmagpixeleket a háttértől. A magszámhoz és az egyedi morfológiához az egyes sejtmagokat egymástól is el kell különíteni.

Két összeérő sejtmag bináris maszkon egyetlen összefüggő foltnak látszhat. Példánymaszkban a két objektum külön azonosítót kap. Az összevonás hibás magszámot és hibás alakmérést eredményezhet.

A morfológiai jellemzők, például a terület, a kerület és a tengelyhosszak címkézett objektumokon számolhatók. Fizikai mértékegységekhez a képi felbontás is szükséges. [scikit-image: objektumjellemzők](https://scikit-image.org/docs/stable/api/skimage.measure.html).

Javasolt pontosítás a fő követelményhez:

> A programnak a VR-projekt képein az egyes sejtmagokat elkülönítő, egyedi objektumazonosítókat tartalmazó szegmentációs eredményt kell előállítania, amely a forrásképhez illesztve alkalmas magszám és objektumonkénti morfológiai jellemzők számítására.

Ez javaslat: az összefoglaló mentése önmagában nem módosítja a CRS- vagy SysRS-követelményeket. A pontosítást és a kapcsolódó levezetéseket külön kell átvezetni.

## A konzulenssel tisztázandó kérdések

| Kérdés | A döntés jelentősége |
| --- | --- |
| Pontosan milyen képeken kell működnie: festés, szövettípus, felbontás és régióméret? | Meghatározza a tanítási és ellenőrzési adatokat. |
| Mely morfológiai jellemzők kellenek: terület, kerület, alak vagy tengelyhosszak? | Meghatározza, milyen szegmentációs hibák elfogadhatók. |
| Csak modellt és feldolgozási leírást kell átadni, vagy kész példánymaszkot is? Ki számolja a jellemzőket? | Rögzíti a NucleoBench és a VR-projekt felelősségi határát. |
| Előre történik a feldolgozás, vagy VR-használat közben? Milyen hardveren? | Meghatározza az idő- és memóriakorlátokat. |
| Van a VR-projekt képeiből egyedi sejtmagokat jelölő referenciaannotáció? | Enélkül a célképeken elért megfelelőség nem igazolható közvetlenül. |
| Mekkora magszám-, objektumfelismerési és alakmérési hiba fogadható el? | Ebből lesznek a modellátadás elfogadási feltételei. |
| Elfogadható-e a legjobban teljesítő kész modell kiválasztása, vagy saját algoritmikus módosítás is elvárás? | Lezárja a diplomamunka szakmai hozzájárulásának elvárt körét. |
| Mely saját modulokra, milyen sor- és áglefedettséget, illetve milyen integrációs teszteket vár? | Ellenőrizhetővé teszi a megfelelő tesztlefedettség elvárását. |

## Javasolt modellértékelés

A pixelpontosság mellett a tényleges VR-felhasználáshoz kapcsolódó mérésekre van szükség. Az alábbiak javasolt mérési szempontok; a konkrét metrikákat és határértékeket még rögzíteni kell.

| Szempont | Javasolt mérés | Mire kell figyelni? |
| --- | --- | --- |
| Objektumok felismerése és elkülönítése | Objektumszintű precision, recall és F1, PQ, összevonási és szétdarabolási hibák. | A jól lefedett sejtmagpixelek nem bizonyítják az egyes magok helyes elkülönítését. |
| Magszám | Régiónkénti abszolút számlálási hiba. | Önmagában kevés: a kihagyott és tévesen felismert magok száma kiegyenlítheti egymást. |
| Morfológia | A kiválasztott alakjellemzők hibája a párosított referenciaobjektumokon. | A fel nem ismert objektumok arányát is közölni kell; csak a sikeresen párosított magok vizsgálata elfedhet hibákat. |
| Integrálhatóság | Feldolgozási idő, memóriaigény, térbeli illeszkedés és az exportált modell eredményének egyezése. | A tényleges célhardvert, képméretet és feldolgozási szakaszt rögzíteni kell. |

A modellválasztás validációs adatokon történjen. A végső tesztet ettől elkülönítve, rögzített beállításokkal kell elvégezni. Az azonos tárgylemezből származó kivágások nem kerülhetnek észrevétlenül a tanítási és a független tesztoldalra. A külső checkpointok ismert vagy ismeretlen előtanítási átfedését is jelezni kell.

A modell kiválasztása előtt rögzítendő a referenciaadat, az értékelési egység, az objektumpárosítás és a képszélen részben látható sejtmagok kezelése. Ezek hatással vannak a magszám és a morfológia értelmezésére.

## A szoftverminőség és a modellpontosság külön bizonyítékai

| Kérdés | Bizonyíték |
| --- | --- |
| Megfelel a termék az elvárásoknak? | Követelményhez rendelt ellenőrzési eredmény. |
| Mely kódrészeket járják be a tesztek? | Sor- és áglefedettségi jelentés. |
| Megfelelőek a felismert sejtmagok és a belőlük számolt jellemzők? | Referenciaannotációkon végzett modellértékelés. |

A lefedettség a tesztfuttatás során végrehajtott kódot méri; nem helyettesíti a szegmentáció pontosságának vizsgálatát. [Coverage.py: mérés](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html).

Az összefoglalóhoz nem készült új tesztfuttatás, lefedettségmérés vagy modellértékelés. Nem állít aktuális lefedettségi százalékot, modellrangsort vagy igazolt VR-megfelelőséget.

## Rövid konzultációs nyitó összefoglaló

> A cél egy, a VR-projekt képein ellenőrzött szegmentáló megoldás átadása, amely elkülöníti az egyes sejtmagokat, és megfelelő alapot ad a magszám és morfológia számításához. A NucleoBenchben kész és szükség szerint betanított modelleket hasonlítok össze ehhez. A modellválasztást feladatspecifikus mérések, a szoftver minőségét követelményhez rendelt tesztek és lefedettségi jelentés támasztja alá. Azt szeretném egyeztetni, hogy mely képekre, milyen hibahatárokkal és milyen átadási formában kell ezt teljesítenem.

A konzultáció eredményeként a célképek, a szükséges kimenet, a felelősségi határ, az elfogadási feltételek, a szakmai hozzájárulás elvárt köre és a tesztelési elvárások legyenek rögzítve. Ez alapján pontosíthatók a magas szintű követelmények anélkül, hogy a konzulensnek a teljes kódot vagy dolgozatot át kellene olvasnia.
