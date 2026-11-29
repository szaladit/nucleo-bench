# NucleoBench – A PathoVR-projektet támogató megrendelői követelmények – CRS

## A VR-projekt célja és a NucleoBench feladata

A kapcsolódó projekt neve PathoVR. A PathoVR egy VR-szemüveggel használható menürendszert készít, amelyben teljes tárgylemezképek (WSI-k) és szövettani metszetek tekinthetők meg 3D-s környezetben. A megtekintett metszetek sejtmagjainak szegmentációja magszám és objektumonkénti morfológiai jellemzők számítását alapozza meg. A dokumentumban a VR-projekt és a VR-alkalmazás megnevezés a PathoVR-re utal.

A modellek tanítása és számszerű értékelése hivatalos, bejáratott, annotált adathalmazokon történik. A laborból kapott VR-célképek jelenleg nem annotáltak. Ezeken az eredmények megtekinthetők és szakértővel felülvizsgálhatók, de referenciaannotáció nélkül a pontosság és annak javulása nem igazolható számszerűen. A célképekhez illő megoldás kialakítása tervezési feladat; a célképeken történő elfogadás bizonyítékait külön egyeztetni kell.

A NucleoBench ehhez a feladathoz készülő szoftver: modelljelölteket tanít vagy értékel, összehasonlítja őket a kijelölt képeken, és támogatja a felhasználási feltételeknek megfelelő modell kiválasztását. Az átadandó eredmény ellenőrzött, betanított ONNX-modell, a VR-fejlesztők számára szükséges felhasználási anyagokkal. A közvetlen felhasználhatóságot a fogadó célkörnyezetben kell igazolni; az ONNX-fájl önmagában nem feltétlenül tartalmaz minden elő- és utófeldolgozást.

A VR-menürendszert, a képek megjelenítését és a modell futtatásának fogadó oldali bekötését a VR-projekt valósítja meg. A magszám- és morfológiai számítások, valamint az elő- és utófeldolgozás pontos felelősségi határát az integrációhoz kell rögzíteni. A NucleoBench feladata nem egy külön szegmentációs szolgáltatás üzemeltetése. A 3D-s megtekintés nem jelent automatikusan térfogati szegmentációt.

A fogadó projekt szereplőivel tisztázandó háttérkérdések:

A kérdések alatti válaszok egyeztetési jegyzetek; a követelményszövegekbe még nincsenek átvezetve.

- Kik használják majd a VR-alkalmazást: patológusok, más orvosok, ápolók, kutatók, hallgatók vagy más felhasználók?

  - Egészségügyi dolgozók.

- Mi a használat célja: oktatás, kutatás, bemutató vagy diagnosztikai munka támogatása? Klinikai megfelelőséget a jelen követelmények nem vállalnak automatikusan.

  - Diagnosztikai munka támogatása. A klinikai megfeleltethetőség nem tisztázott.

- A felhasználók a VR-alkalmazásban milyen magszámot, morfológiai jellemzőket vagy más eredményt szeretnének látni?

  - Szerintem nekünk ezt nem dolgunk kitalálni. Az átadott modell kimenete egy maszk és az objektumok száma, ha a modell tud példányszintű szegmentációt (instance segmentation), és ennyi.

A követelmények állapota tervezet. Az egyes leírások kérdéslistái az elvárás pontosításához szükséges, még lezárandó döntéseket tartalmazzák; nem kész válaszokat vagy igazolt teljesítést.

## Tartalomjegyzék

- [1. Sejtmag-szegmentációs kimenet](#segmentation)
- [2. Modell-előkészítés, értékelés és kiválasztás](#research-and-use)
- [3. Modellátadás és VR-integráció](#vr-integration)
- [4. Ellenőrzés és minőségi bizonyítékok](#quality)

<a id="segmentation"></a>

<h2 style="border-bottom: 6px solid currentColor;">1. Sejtmag-szegmentációs kimenet</h2>

<a id="crs-th-001"></a>

<a id="crs-th-003"></a>

<a id="crs-seg-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-SEG-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Egyedi sejtmagok elkülönítése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A szegmentáló megoldásnak a bemeneti metszetképen az egyes sejtmagokat egymástól és a háttértől elkülönítő, objektumonként egyedi azonosítót tartalmazó eredményt kell előállítania.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Milyen festésű, szövettípusú és felbontású képek tartoznak a támogatott bemenetek közé?<ul style="list-style-type: circle;"><li><p>Festés: H&amp;E. Felbontás: 35 584 × 35 840 pixel. Fájltípus: TIFF.</p></li></ul></li><li>Az egymással érintkező, de különálló sejtmagokat külön objektumként kell-e visszaadni és megszámolni?<ul style="list-style-type: circle;"><li><p>Igen. A példányszintű szegmentáció biztos elvárás: a cél a valóságban különálló sejtmagok külön objektumként történő digitális leképezése.</p></li></ul></li><li>A vizsgált képrégió külső szélén csak részben látható sejtmagok beleszámítsanak-e a közölt magszámba?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-002">SysRS-DAT-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-pre-001">SysRS-PRE-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-003">SysRS-MOD-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-001">SysRS-INF-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-002">SysRS-INF-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-003">SysRS-INF-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-004">SysRS-INF-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-005">SysRS-INF-005</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-006">SysRS-INF-006</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-007">SysRS-INF-007</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-rel-001">SysRS-REL-001</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="research-and-use"></a>

<h2 style="border-bottom: 6px solid currentColor;">2. Modell-előkészítés, értékelés és kiválasztás</h2>

<a id="crs-res-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-RES-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Grafikus munkafolyamatok</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A NucleoBench-nek grafikus felületről kell elérhetővé tennie a tanítás, az értékelés, az összehasonlítás és a mintaképen végzett szegmentálás indítását, állapotát és eredményét.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Ki használja a NucleoBench felületét a modell előkészítése során?<ul style="list-style-type: circle;"><li><p>Egyelőre a fejlesztő. Megfontolandó a grafikus felület elérése a VR-menürendszer egyik menüpontjaként; ebben az esetben a VR-projekt fejlesztői is használhatják.</p></li></ul></li><li>Mely beállításokat és eredményeket kell a felületen megjeleníteni, és mely kiegészítő műveletek maradhatnak parancssoriak?<ul style="list-style-type: circle;"><li><p>Modellek tanításának és validációs értékelésének beállítása, indítása és követése.</p></li><li><p>Adathalmazok kiválasztása és a hozzájuk tartozó képek, annotációk és adatfelosztások áttekintése.</p></li><li><p>Mentett kísérletek beállításainak és eredményeinek visszakeresése.</p></li><li><p>Kísérletek beállításainak és mérési eredményeinek összehasonlítása.</p></li><li><p>Kiválasztott modell független tesztadatokon történő értékelése.</p></li><li><p>Új képek szegmentálása, a maszkok megtekintése és mentése.</p></li><li><p>A szoftver verziójának és használati információinak megtekintése.</p></li><li><p>A futtatási környezet és a munkakönyvtárak beállítása.</p></li></ul></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-ui-001">SysRS-UI-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-ui-002">SysRS-UI-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-arc-001">SysRS-ARC-001</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-res-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-RES-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Modellek tanítása hivatalos annotált adathalmazokon</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A NucleoBench-nek lehetővé kell tennie a kiválasztott modellek tanítását vagy támogatott finomhangolását hivatalos, bejáratott, annotált adathalmazokon, valamint a betanított súlyállomány mentését. A VR-projekt jelenleg annotálatlan képei nem szolgálnak felügyelt tanítási céladatként.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely annotált adathalmazok használhatók tanításhoz?<ul style="list-style-type: circle;"><li><p>Bármely hivatalos, bejáratott, annotált adathalmaz.</p></li></ul></li><li>Mely modelleket kell a kiválasztott hivatalos adathalmazokon tanítani vagy finomhangolni?</li><li>Mekkora hardver- és időkeret áll rendelkezésre a tanításhoz?<ul style="list-style-type: circle;"><li><p>A tanítás külön gépen történik. A VR-projekt szempontjából az exportált modell futásideje és szegmentációs teljesítménye számít, nem a tanítás gépigénye vagy időtartama.</p></li></ul></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-002">SysRS-MOD-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-trn-001">SysRS-TRN-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-trn-002">SysRS-TRN-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-ui-003">SysRS-UI-003</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-res-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-RES-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Kísérleti eredmények visszakereshetősége</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A NucleoBench-nek a mentett kísérleti eredményhez visszakereshetően hozzá kell rendelnie a modellt, a súlyállományt, az adatfelosztást, a tényleges beállításokat, a szoftververziót és az értékelési eljárást.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Milyen azonosítókkal és verziókkal kezeljük a képeket, annotációkat és súlyállományokat?</li><li>Mely mentett adatok szükségesek egy korábbi értékelés megismétléséhez?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-pre-003">SysRS-PRE-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-pre-004">SysRS-PRE-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-004">SysRS-MOD-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-trn-002">SysRS-TRN-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-003">SysRS-EVL-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-002">SysRS-INF-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-inf-005">SysRS-INF-005</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-res-001">SysRS-RES-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-res-002">SysRS-RES-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-stu-002">SysRS-STU-002</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-res-005"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-RES-005</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Hivatalos előtanított modell bevonása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A NucleoBench-nek legalább egy hivatalos implementációból származó, azonosítható előtanított szegmentáló modellt kell bevonnia a jelöltek közé, a modellhez szükséges elő- és utófeldolgozás megőrzésével.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely hivatalos modellt és checkpointot használjuk referenciaként?</li><li>Megfelel-e a modell licence és hardverigénye a projektnek?</li><li>Ismert-e a tanítási előzmény és az értékelési adatokkal való előtanítási átfedés?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-005">SysRS-MOD-005</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-th-004"></a>

<a id="crs-res-006"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-RES-006</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Pontosság mérése hivatalos annotált adatokon</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A NucleoBench-nek hivatalos, bejáratott, annotált adathalmazok elkülönített értékelési részén kell mérnie az egyes sejtmagok felismerésének és elkülönítésének pontosságát. A méréshez rögzíteni kell az adatfelosztást, a mérőszámot és az értékelési egységet. Az annotálatlan VR-célképeken nem közölhető referenciaalapú pontosság vagy igazolt pontosságjavulás.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely hivatalos annotált adathalmazok és felosztások szolgáljanak a modellválasztáshoz és a végső teszthez?</li><li>Mely objektumszintű mérőszámokat és magszámhibát használjuk az értékelésben?</li><li>Hogyan párosítjuk az objektumokat, és hogyan számítjuk be a kihagyott, téves, összevont vagy szétdarabolt sejtmagokat?</li><li>A célképeken elvárt minőség ellenőrzéséhez készülhet-e egy kisebb, szakértő által annotált tesztrégió-készlet? Ki biztosítaná?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-001">SysRS-DAT-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-002">SysRS-DAT-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-003">SysRS-DAT-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-004">SysRS-DAT-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-005">SysRS-DAT-005</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-006">SysRS-DAT-006</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-007">SysRS-DAT-007</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-pre-002">SysRS-PRE-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-002">SysRS-MOD-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-003">SysRS-MOD-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-trn-003">SysRS-TRN-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-001">SysRS-EVL-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-002">SysRS-EVL-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-003">SysRS-EVL-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-004">SysRS-EVL-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-005">SysRS-EVL-005</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-006">SysRS-EVL-006</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-007">SysRS-EVL-007</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-stu-004">SysRS-STU-004</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-th-005"></a>

<a id="crs-res-003"></a>

<a id="crs-res-007"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-RES-007</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Modelljelöltek és beállítások összehasonlítása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A NucleoBench-nek legalább két modelljelölt pontosságát azonos, hivatalos annotált értékelési adatokon, feldolgozási idejét és memóriaigényét pedig rögzített futtatási feltételekkel kell összehasonlítania. A tervezés során vizsgálható a tanítási beállítások és az elő- vagy utófeldolgozás hatása; ennek részletes kísérleti feltételei a rendszerkövetelményekben és az értékelési tervben rögzítendők. A tanítási előzmények eltéréseit és az előtanítási átfedést jelölni kell.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely modellek és tanított vagy előtanított változataik szerepeljenek az összehasonlításban?</li><li>Milyen hardveren, képmérettel és feldolgozási szakaszra mérjük az időt és a memóriát?</li><li>Milyen eredménytáblázat és hibapéldák szükségesek a modellválasztás indoklásához?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-001">SysRS-DAT-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-004">SysRS-DAT-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-005">SysRS-DAT-005</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-dat-006">SysRS-DAT-006</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-pre-001">SysRS-PRE-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-pre-002">SysRS-PRE-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-pre-003">SysRS-PRE-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-001">SysRS-MOD-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-002">SysRS-MOD-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-mod-004">SysRS-MOD-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-004">SysRS-EVL-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-005">SysRS-EVL-005</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-006">SysRS-EVL-006</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-evl-007">SysRS-EVL-007</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-res-003">SysRS-RES-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-ui-002">SysRS-UI-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-stu-001">SysRS-STU-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-stu-002">SysRS-STU-002</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-res-008"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-RES-008</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Modell kiválasztása a VR-feladathoz</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az átadandó modellt a hivatalos annotált adatokon mért pontosság, a VR-célképek jellemzői, a célhardveren mért futási igény és a fogadó integráció feltételei alapján kell kiválasztani. A tervezési döntések indokát és a rendelkezésre álló bizonyítékokat rögzíteni kell. A célképeken várható jobb eredmény tervezési cél; helyi referenciaannotáció nélkül nem tekinthető számszerűen igazoltnak. A hivatalos teszteredmény önmagában nem bizonyítja a VR-célképeken elért pontosságot.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Előre készülnek a szegmentációk, vagy használat közben, milyen célhardveren kell eredményt adni?</li><li>Milyen pontossági feltételeket várunk el a kijelölt hivatalos tesztadatokon?</li><li>Mekkora feldolgozási idő és memóriaigény engedhető meg a célkörnyezetben?</li><li>Annotált célképek hiányában milyen szakértői felülvizsgálat és integrációs próba fogadható el az átadáshoz, és milyen korlátozással?</li><li>A fogadó program StarDist-specifikus nyers kimenetet vár-e az ONNX-modelltől, vagy más modell kimenetének feldolgozása is megoldható?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-res-004">SysRS-RES-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-rel-002">SysRS-REL-002</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-stu-003">SysRS-STU-003</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="vr-integration"></a>

<h2 style="border-bottom: 6px solid currentColor;">3. Modellátadás és VR-integráció</h2>

<a id="crs-vr-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-VR-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Betanított modell exportálása ONNX-formátumban</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A NucleoBench-nek a VR-feladatra kiválasztott betanított modellt ONNX-formátumban kell exportálnia, újratanítás és további modellkonverzió nélkül betölthető állapotban.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Milyen ONNX Runtime-verziót és hardvert használ a fogadó projekt?</li><li>Milyen bemeneti képméreteket és adattípusokat kell az exportált modellnek fogadnia?</li><li>Csak a kiválasztott modell vagy további jelöltek exportálása is szükséges?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-rel-003">SysRS-REL-003</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-rel-004">SysRS-REL-004</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-vr-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-VR-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Modellátadási csomag</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az ONNX-modellhez át kell adni a bemenetek és kimenetek leírását, a szükséges elő- és utófeldolgozás specifikációját és az értékelési eredményeket, hogy a VR-fejlesztők a modellt a saját feldolgozási folyamatukba illeszthessék.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Ki valósítja meg a kép-előkészítést és a nyers kimenet példánymaszkká alakítását?</li><li>A dokumentáció mellett szükséges-e futtatható mintaprogram, tesztkép és elvárt kimenet?</li><li>Ki számolja a magszámot és a morfológiai jellemzőket: a VR-projekt vagy a NucleoBench?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-rel-003">SysRS-REL-003</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-vr-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-VR-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Modell futtatása a VR-projekt képrégióján</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az átadott modell használhatóságát a VR-projektben kijelölt WSI-képrégió feldolgozásával kell igazolni a fogadó célkörnyezetben.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely gépen vagy kiszolgálón fut a modell, és melyik csapat juttatja el hozzá a kijelölt képrégiót?</li><li>Milyen formátumú példánymaszkot vár a fogadó alkalmazás?</li><li>Milyen közös integrációs próba és elvárt eredmény alapján fogadja el a VR-csapat az átadást?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-vr-001">SysRS-VR-001</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-vr-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-VR-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Maszk illesztése a forrásrégióhoz</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A szegmentációs eredményhez rendelkezésre kell állniuk azoknak a helyzet- és felbontásadatoknak, amelyekkel a VR-alkalmazás a maszkot a forrásrégióra illesztheti és a kijelölt morfológiai jellemzőket megfelelő mértékegységben számíthatja.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Milyen koordinátarendszert és mértékegységeket használ a fogadó alkalmazás?</li><li>Ki biztosítja a régió helyzetét, pixelméretét és az esetleges átméretezés adatait?</li><li>Mekkora illesztési eltérés fogadható el, és milyen mintán ellenőrizzük?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-vr-002">SysRS-VR-002</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-vr-005"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-VR-005</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Feldolgozási állapotok és hibák megkülönböztetése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A VR-integrációban megkülönböztethetőnek kell lennie a folyamatban lévő feldolgozásnak, a sikeres eredménynek és a hibának. Az érvényes, sejtmagot nem tartalmazó eredmény nem jelezhető feldolgozási hibaként.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely állapotokat és hibaokokat kell a modellt futtató komponensnek átadnia?</li><li>Ki valósítja meg az állapotjelzést és az időtúllépés kezelését a VR-projektben?</li><li>Mennyi várakozás után tekinthető sikertelennek egy feldolgozás?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-vr-003">SysRS-VR-003</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="quality"></a>

<h2 style="border-bottom: 6px solid currentColor;">4. Ellenőrzés és minőségi bizonyítékok</h2>

<a id="crs-qa-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-QA-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Automatizált működési ellenőrzések</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A saját szoftver feldolgozási lépéseit egységtesztekkel, a fő munkafolyamatokat és a VR-integrációt integrációs tesztekkel kell ellenőrizni. Az ONNX-export ellenőrzésének az eredeti és exportált modell eredményeit is össze kell hasonlítania.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely modulok, teljes folyamatok és hibás bemenetek tesztelése kötelező?</li><li>Milyen numerikus és maszkszintű eltérés engedhető meg az ONNX-export ellenőrzésekor?</li><li>Mely tesztek futnak minden átadás előtt, és melyekhez szükséges a tényleges VR-célkörnyezet?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-rel-004">SysRS-REL-004</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-qa-001">SysRS-QA-001</a></li><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-qa-003">SysRS-QA-003</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-qa-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-QA-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Követelmények és ellenőrzések követhetősége</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A követelményeknek stabil, egyedi azonosítóval és kétirányú CRS–SysRS–SWRS hivatkozásokkal kell rendelkezniük. A követelményhez hozzá kell rendelni az ellenőrző tesztet vagy eljárást; a hiányzó levezetéseknek és ellenőrzéseknek azonosíthatóknak kell lenniük.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Milyen nézetben kell a kapcsolatokat a konzulensnek áttekintenie?</li><li>Mely hiányzó levezetések vagy ellenőrzések akadályozzák meg az átadás elfogadását?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-qa-002">SysRS-QA-002</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-qa-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-QA-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Ellenőrzési eredmények jelentése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az átadáshoz követelményenként visszakereshető ellenőrzési jelentést kell biztosítani, amely megadja a vizsgált szoftververziót, az ellenőrzés eredményét és annak bizonyítékát. A sikeres, sikertelen és el nem végzett ellenőrzéseket külön kell jelölni.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Milyen jelentést és bizonyítékokat kér a konzulens és az átvevő VR-csapat?</li><li>Milyen ismert hibával vagy el nem végzett ellenőrzéssel fogadható el az átadás?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-qa-003">SysRS-QA-003</a></li></ul></td>
</tr>
</tbody>
</table>
</div>

<a id="crs-qa-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 760px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 10%;">
<col style="width: 18%;">
<col style="width: 52.67%;">
<col style="width: 7.33%;">
<col style="width: 12%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>CRS-QA-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tesztlefedettségi jelentés</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A saját kód automatizált tesztjeihez sor- és áglefedettségi jelentést kell készíteni, a vizsgált szoftververzió, mérési kör, kizárások és elért értékek feltüntetésével.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Mely kódrészek tartoznak a mérésbe, és mely kizárások fogadhatók el?</li><li>Mekkora sor- és áglefedettség szükséges; kell-e külön célérték a kritikus modulokra?</li><li>Milyen formában és milyen gyakorisággal kell a jelentést előállítani?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezet</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="system_requirements.md#sysrs-qa-004">SysRS-QA-004</a></li></ul></td>
</tr>
</tbody>
</table>
</div>
