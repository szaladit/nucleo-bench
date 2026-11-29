# NucleoBench – Követelménykezelési útmutató

Változat: 0.4  
Dátum: 2026. november 26.  
Állapot: Egyeztetési tervezet.

## Cél és rendszerhatár

A kapcsolódó VR-projekt neve **PathoVR**. A követelménydokumentumokban a VR-projekt, a VR-alkalmazás és a fogadó projekt megnevezés erre a projektre utal.

A 2026. november 29-én pontosított átadási cél a VR-projekt képeihez megfelelő, ellenőrzött és betanított ONNX-modell biztosítása. A fogadó projekt VR-szemüveggel használható menürendszert és WSI-k, illetve metszetek 3D-s környezetben történő megtekintését valósítja meg. A végfelhasználók köre még egyeztetendő. A modell futtatásának, az elő- és utófeldolgozásnak, valamint a morfológiai számításoknak a felelősségi határait az integrációhoz rögzíteni kell. A közvetlen felhasználás elvárása nem jelenti automatikusan, hogy az ONNX-fájl önmagában kész példánymaszkot ad.

A követelménycsomag a NucleoBench H&E-festett patológiai képeken végzett sejtmag-szegmentációs és kísérleti munkafolyamatait írja le. A CRS-ek a termék felhasználóinak, az integráló alkalmazások fejlesztőinek és a minőséget felülvizsgáló érintetteknek az igényeit rögzítik. A dolgozat tartalmára és a hallgató feladataira vonatkozó kötelezettségek nem termékkövetelmények.

A VR-megjelenítő külső rendszer. A kezdeti kapcsolat kijelölt képrégiók szegmentálására és az eredmények térben helyes átadására irányul. A 3D-megjelenítés nem jelent automatikusan térfogati szegmentációt vagy sorozatmetszet-regisztrációt.

## Dokumentumok

A projekt célját, a Hugging Face-hez viszonyított szerepét, a magszám- és morfológiai felhasználás következményeit, valamint a konzulenssel tisztázandó kérdéseket a [VR-modellválasztási konzultációs összefoglaló](../Konzultáció/vr_model_selection_summary.md) foglalja össze. Ez egyeztetési segédlet; a benne szereplő javaslatok nem jelentenek automatikus követelménymódosítást.

| Dokumentum | Szerep | Állapot |
| --- | --- | --- |
| [Érintetti követelmények](stakeholder_requirements.md) | CRS: termékképességek és minőségi elvárások. | Magyar nyelvű tervezet, négy felhasználási és minőségi csoporttal. |
| [Rendszerkövetelmények](system_requirements.md) | SysRS: a rendszer ellenőrizhető viselkedése. | Magyar nyelvű, hatoszlopos táblázatokba rendezett `SysRS-*` lista; a CRS-kapcsolatok mindkét irányban kitöltve; az ONNX-, VR-, előtanítottmodell- és minőségi igényekhez tervezett rekordokkal bővítve. |
| [Szoftverkövetelmények](software_requirements.md) | SWRS: a szoftverre levezetett elvárások. | Még nincsenek követelményrekordok. |
| `constraints.md` | Megoldási megkötések. | Tervezett dokumentum. |
| `traceability.md` | Levezetési kapcsolatok és ellenőrzési bizonyítékok összesítése. | Tervezett dokumentum. |

A Markdown-dokumentumokhoz nem készült frissített PDF.

## Követelményszintek

- **CRS:** az érintettek céljai és a terméktől elvárt eredmények. Saját felhasználói igény és minőségi elvárás is lehet CRS; nem kizárólag külső ügyféltől származhat.
- **SysRS:** a teljes rendszer ellenőrizhető működésére levezetett követelmények.
- **SWRS:** a szoftver ellenőrizhető működésére levezetett követelmények, a részletes kódtervtől elkülönítve.
- **Megkötés:** a lehetséges megoldásokat korlátozó előírás; nem külön követelményszint.

A követelmény szintjét a tartalma határozza meg, nem a megfogalmazó személye. Egy CRS több rendszerkövetelményre bontható, és egy rendszerkövetelmény több CRS-t is szolgálhat.

<a id="record-schema"></a>

## Egységes rekordszerkezet

A követelménydokumentumokban a táblázatok HTML-elemekkel szerepelnek a Markdown-fájlon belül, hogy minden rekord azonos oszlopszélességet és bal oldali igazítást kapjon. Az azonosítók és a kapcsolati linkek nem törnek több sorba; a cím, a leírás és az állapot tördelhető. A kapcsolati cellák HTML-linkfelsorolást tartalmaznak. Keskeny előnézetben a táblázat vízszintesen görgethető. Az alábbi Markdown-sablon a mezőszerkezetet szemlélteti; új rekord megjelenítéséhez a megfelelő dokumentum egyik meglévő HTML-táblázatát kell másolni.

A rekord kulcsa a címben szereplő stabil azonosító. A hivatkozási célpont az azonosító kisbetűs alakjából képzett explicit horgony.

| Sorrend | Magyar mezőnév | Angol megfelelő | Tartalom |
| --- | --- | --- | --- |
| 1 | Leírás | Description | Kötelező állítás és minden szöveges részlet, beleértve az elfogadási feltételeket és korlátokat. |
| 2 | Állapot | Status | A követelmény rögzített állapota. |
| 3 | Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span> | Satisfies | A rekord által teljesített magasabb szintű követelmények linkjei. CRS-nél kimarad. |
| 4 | Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span> | Satisfied by | A rekord teljesítését részletező alacsonyabb szintű követelmények linkjei. |

A CRS-ek különálló, ötoszlopos táblázatok: Azonosító, Cím, Leírás, Állapot, Teljesítik. Minden táblázatnak két látható sora van: egy fejléc és egy adatsor. Az azonosító a rekord kulcsa; a három tartalmi mező sorrendje változatlan. A rendszerkövetelmények hat oszlopa: Azonosító, Cím, Leírás, Állapot, Teljesíti, Teljesítik. A szoftverkövetelményeknél is a Teljesíti mezővel bővített szerkezetet kell használni. Külön forrásmező és forrásazonosítók felsorolása nem szükséges.

A CRS-ek állapota **Tervezet**: ez nem jelent jóváhagyást vagy igazolt megvalósítást. A rendszerlista a korábbi megvalósítási jelöléseket magyarul őrzi meg: **Megvalósítás azonosítva**, **Részben megvalósított**, **Tervezett**. Az első érték kódban azonosított működést jelent, nem igazolt teljesítést; a második további fejlesztést vagy bizonyítékot igénylő működést; a harmadik olyan elvárást, amelynek teljes megvalósítása nincs megállapítva. Ezek korábbi felmérésből megőrzött jelölések, nem új ellenőrzés eredményei. A dokumentum egésze továbbra is tervezet.

Másolható CRS-sablon; a példaazonosítót ki kell cserélni:

```markdown
<a id="crs-csoport-000"></a>

| Azonosító | Cím | Leírás | Állapot | Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span> |
| --- | --- | --- | --- | --- |
| **CRS-CSOPORT-000** | Rövid cím | A rendszernek lehetővé kell tennie ...<br><br>Az elfogadás és az alkalmazási korlátok szövege is ide kerül. | Tervezet | <!-- links --> |

---
```

SysRS- és SWRS-rekordban az Állapot után a `**Teljesíti:** <!-- links -->` mező is szerepel. A mintaazonosító nem valódi követelmény.

## Hivatkozások és minőségi bizonyítékok

A kapcsolati mezők relatív Markdown-linkeket tartalmaznak, például:

```markdown
[CRS-VR-001](stakeholder_requirements.md#crs-vr-001)
```

A horgony nem függ a sorszámtól vagy a cím megfogalmazásától. Egy kapcsolat rögzítésekor a gyermek Teljesíti és a szülő Teljesítik mezőjét egyaránt frissíteni kell. A `<!-- links -->` megjegyzés az üres linkhely jelölése; előnézetben nem látszik. A levezetési link önmagában nem bizonyítja a megvalósítást vagy a sikeres tesztet.

A táblázat Teljesítik cellája linkfelsorolásként tölthető ki. Markdown-táblázatban a linkeket `<br>` sortöréssel lehet külön sorokba rendezni, például `• [AZONOSÍTÓ](fajl.md#horgony)<br>• [MÁSIK-AZONOSÍTÓ](fajl.md#masik-horgony)`. Ezek csak szintaktikai példák, nem tényleges követelménykapcsolatok. Kitöltésig a cella üres helyőrzőt tartalmaz.

A követelményekhez rendelt ellenőrzések és eredményeik a minőségi bizonyítékok részei. A követelménylefedettség, a sor- és áglefedettség, az integrációs ellenőrzés és a szegmentációs pontosság külön értékelendő. A hiányzó kapcsolatokat és bizonyítékokat láthatóvá kell tenni; százalékos célértékeket ez az útmutató nem vezet be.

## Azonosítók és a CRS-lista átrendezése

Az azonosítók nem oszthatók ki újra. A megtartott követelmények azonosítója megmaradt akkor is, ha másik csoportba kerültek: az ONNX-export (`CRS-VR-001`) a külső integrációhoz, a minőségi bizonyítékok (`CRS-QA-003`) a minőségi csoporthoz tartoznak.

| Korábbi azonosító | Kezelés |
| --- | --- |
| CRS-TH-001 | A dolgozati háttérbemutatás kikerült. A felhasználói alkalmazhatóság és korlátok szempontját a CRS-SEG-001 tartalmazza; a korábbi horgony oda vezet. |
| CRS-TH-002 | A szakirodalmi áttekintés dolgozati kötelezettségként kikerült a termék CRS-listájából. Azonosítója megszüntetett, nem osztható ki újra. |
| CRS-TH-003 | A rendszer szegmentációs képességére átírva: CRS-SEG-001. Az önálló hallgatói munka előírása kikerült; a korábbi horgony megmaradt. |
| CRS-TH-004 | Termékkövetelményként átírva: CRS-RES-006. A korábbi horgony megmaradt. |
| CRS-TH-005 | Termékkövetelményként átírva: CRS-RES-007. A korábbi horgony megmaradt. |
| CRS-TH-006 | A dolgozati következtetések kötelezettsége kikerült. Az alkalmazási korlátok és kompromisszumok a CRS-RES-008 részei; a korábbi azonosító nem osztható ki újra. |

Új minőségi rekordok: CRS-QA-001 (automatizált tesztelés), CRS-QA-002 (kétirányú követhetőség). A CRS-QA-003 megtartja a felülvizsgálható minőségi bizonyítékok elvárását. A csoportok felhasználási célokat jelölnek, nem követelményszinteket.

## Következő kidolgozási lépések

A CRS–SysRS levezetési kapcsolatok mindkét irányban szerepelnek. Következő lépés a kapcsolatok szakmai felülvizsgálata, a szoftverkövetelmények levezetése és a SysRS–SWRS kapcsolatok kitöltése. A modellkör, a mérési környezet és a hiányzó elfogadási határértékek véglegesítése szükséges a részletes ellenőrzési tervhez. Ez a dokumentációs átdolgozás nem állítja, hogy a minőségi követelmények már teljesülnek.

## Kapcsolati irányok és a levezetés kiegészítése

A piros felfelé mutató nyíl a Teljesíti oszlopban a magasabb szintű követelményhez vezet. A zöld lefelé mutató nyíl a Teljesítik oszlopban az alacsonyabb szintű követelményhez vezet. A szöveg és a nyíl iránya együtt jelzi a kapcsolatot; a szín nem teljesítési állapotot jelöl. A cellákban minden link külön felsoroláselemként jelenik meg.

A meglévő 44 SysRS-rekord mellé tíz tervezett követelmény került: SysRS-MOD-005 (hivatalos előtanított modell), SysRS-REL-003–004 (ONNX-export és összehasonlító ellenőrzés), SysRS-VR-001–003 (VR-kapcsolat), SysRS-QA-001–004 (tesztek, követhetőség és jelentések). Ezek a már rögzített CRS-ek levezetései; a Tervezett állapot nem jelent megvalósítást vagy sikeres tesztet. A korábbi rekordok állapotjelölései változatlanok.

## Rendszerkövetelmények azonosítóinak egységesítése

A rendszerkövetelmények korábbi `NB-<csoport>-<sorszám>` azonosítói `SysRS-<csoport>-<sorszám>` alakra változtak. A csoport és a sorszám változatlan, például `NB-DAT-001` megfelelője `SysRS-DAT-001`. A horgonyok kisbetűsek: `sysrs-dat-001`. Az aktív követelménydokumentumok kapcsolatai az új azonosítókra mutatnak; a korábbi azonosítók nem oszthatók ki újra.

## A CRS-ek elkülönítése – 2026. november 29.

A VR-projekt célja, felhasználói és a NucleoBench feladathatára a CRS-dokumentum tartalomjegyzéke elé kerültek. A CRS-SEG-001 kizárólag az egyedi sejtmagokat elkülönítő kimenetet írja elő; a modell-előkészítés és az átadás külön rekordokban szerepelnek.

- CRS-RES-002: a korábban a modellválasztási és grafikus követelményekben is megjelenő betanítás önálló elvárása.
- CRS-VR-002: a modell felhasználásához szükséges átadási csomag; az ONNX-fájl előállítása a CRS-VR-001 része marad.
- CRS-QA-004: a korábban a CRS-QA-003-ban szereplő sor- és áglefedettségi jelentés. A CRS-QA-003 a követelményenkénti ellenőrzési eredmények jelentése marad.

A meglévő azonosítók megmaradtak. A SysRS-kapcsolatok a felbontáshoz igazodnak mindkét irányban. A SysRS-VR-001 szövege a fogadó célkörnyezetben végzett integrációs próbát írja elő, nem külön NucleoBench-szolgáltatást. Az új CRS-ekkel 18 érintetti rekord szerepel a dokumentumban; a részletes rendszerlevezetés és az elfogadási határok továbbra is felülvizsgálandók.

## Csempehatárok és részleges objektumok szintje

A CRS-SEG-001 az egyedi sejtmagok elkülönítését írja elő. A részben látható magok magszámba történő beszámítása felhasználói döntésként a CRS-ben marad. A belső csempehatárok és a külső régióhatár technikai kezelése külön tervezett rekordokba került: SysRS-INF-006 és SysRS-INF-007. A csempehatárhoz tartozó válaszjegyzet az előbbiben maradt meg; a csempeméret, az átfedés és az összeillesztési algoritmus nem vált kész CRS-előírássá. A rendszerlista ezzel 56 rekordot tartalmaz.

## Tanítási és értékelési kör pontosítása

A tanítás hivatalos annotált adathalmazokon történik. Az annotálatlan VR-célképeken a pontosságjavulás nem tekinthető számszerűen igazoltnak; az annotált tesztrégiók vagy a korlátozott szakértői felülvizsgálat lehetőségét még egyeztetni kell. A CRS-RES-003 önálló kísérleti módszerként kikerült az aktív listából; tartalma a CRS-RES-002 és CRS-RES-007 levezetéseiben marad meg. Azonosítója nem osztható ki újra, korábbi horgonya a CRS-RES-007-re vezet. A lista 17 aktív CRS-rekordot tartalmaz. A többi azonosító változatlan.
