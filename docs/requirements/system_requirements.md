# NucleoBench – Rendszerkövetelmények - SysRS

## Tartalomjegyzék

- [1. Adatkezelés](#data-management)
- [2. Előfeldolgozás](#preprocessing)
- [3. Modellkezelés és tanítás](#model-management-and-training)
- [4. Validáció és végső tesztelés](#validation-and-final-testing)
- [5. Új képek feldolgozása](#prediction-on-new-images)
- [6. Eredménynyilvántartás és összehasonlítás](#result-tracking-and-comparison)
- [7. Felhasználói munkafolyamatok és felépítés](#user-workflows-and-architecture)
- [8. Kiadás és összehasonlítási feltételek](#releases-and-final-research-results)
- [9. VR-integráció](#vr-integration)
- [10. Minőségi követelmények](#quality)

<a id="data-management"></a>

<h2 style="border-bottom: 6px solid currentColor;">1. Adatkezelés</h2>

<a id="sysrs-dat-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-DAT-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Adathalmazok betöltése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek támogatnia kell a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, Lizard és NuInsSeg adathalmazok betöltését.<br><br>Mindegyik felsorolt adathalmaz eredeti képei és annotációi közös belső formára alakíthatók.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-dat-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-DAT-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Betöltött minták formátuma</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A betöltött mintának RGB képet és bináris sejtmagmaszkot kell szolgáltatnia.<br><br>Az összetartozó kép és maszk térbeli mérete megegyezik; a maszk csak háttér- és előtérértékeket tartalmaz.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-dat-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-DAT-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Példányannotációk megőrzése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek meg kell őriznie az elérhető példányszintű annotációk objektumazonosítóit.<br><br>Különálló referenciaobjektumok nem olvadnak össze pusztán a bináris maszk előállítása miatt; a példánymaszk külön elérhető.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-dat-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-DAT-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Hivatalos adatfelosztások kezelése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek támogatnia kell a hivatalos adatfelosztásokat.<br><br>PanNuke esetén a három hivatalos részhalmaz tanítási, validációs és tesztszerepet kap. CoNSeP és CPM17 esetén az eredeti teszthalmaz megmarad, a tanítási rész tanításra és validációra oszlik.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-dat-005"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-DAT-005</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Determinisztikus, csoportalapú adatfelosztás</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek támogatnia kell a determinisztikus, csoportalapú generált adatfelosztást.<br><br>Azonos bemenet, csoportadatok, arányok és kezdőérték azonos felosztást eredményez; egy csoport nem szerepelhet több szerepben. Az alaparány 70/15/15, a felosztási kezdőérték 42; a csoportok egyben tartása miatt a tényleges arány közelítő.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-dat-006"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-DAT-006</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Felosztás hivatalos részhalmazok hiányában</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A hivatalos részhalmazokkal nem rendelkező adathalmazokat a generált felosztási szabály szerint kell szétválasztani.<br><br>Tanítási, validációs és tesztszerep ezeknél is létrejön; a felosztás a képkivágások előállítása előtt történik.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-dat-007"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-DAT-007</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Kép- és maszkfájlok párosításának ellenőrzése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek az előfeldolgozott adatok betöltésekor fel kell ismernie a kép- és maszkfájlok név szerinti eltérését.<br><br>Hiányzó vagy pár nélküli kép vagy maszk esetén a betöltés hibával leáll; nem indul csendben hiányos mintakészlettel.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="preprocessing"></a>

<h2 style="border-bottom: 6px solid currentColor;">2. Előfeldolgozás</h2>

<a id="sysrs-pre-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-PRE-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Konfigurálható képkivágások</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek konfigurálható méretű és lépésközű képkivágásokat kell előállítania.<br><br>A kép, a szemantikus maszk és az elérhető példánymaszk ugyanazon térbeli kivágásból származik.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-pre-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-PRE-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Offline adatbővítés csak tanítási adatokon</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az offline geometriai adatbővítést kizárólag a tanítási adatokon szabad alkalmazni.<br><br>Az engedélyezett tükrözés vagy forgatás a képre és minden hozzá tartozó maszkra azonos módon hat. A validációs és teszthalmaz nem bővül ezekkel a változatokkal.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-pre-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-PRE-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Előfeldolgozási gyorsítótár ellenőrzése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek az előfeldolgozási gyorsítótár újrafelhasználása előtt ellenőriznie kell annak leíró adatait.<br><br>A mentett és kért adatforrás, felosztás, geometria, adatbővítés vagy nyilvántartott forrásmetaadat eltérése esetén az érintett gyorsítótár nem tekinthető változatlannak. Az ellenőrzés a nyilvántartott metaadatokra épül, nem jelent minden forrásfájlra kiterjedő kriptográfiai azonossági garanciát.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-pre-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-PRE-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Előfeldolgozott adatok leíró állománya</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek leíró állományban kell tárolnia a feldolgozott adatok felosztását és előállítási beállításait.<br><br>Az adatkönyvtárhoz tartozó leírásból azonosítható az adathalmaz, a szerep, a mintaszám és az előfeldolgozási beállítás.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="model-management-and-training"></a>

<h2 style="border-bottom: 6px solid currentColor;">3. Modellkezelés és tanítás</h2>

<a id="sysrs-mod-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-MOD-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Választható modellcsaládok</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek választható modellként kell kezelnie az U-Net, DistanceMap U-Net, StarDist, HoVer-Net, Cellpose és CellViT családokat.<br><br>Mind a hat családhoz tartozik a közös futtatási folyamatból létrehozható, regisztrált modell. Ez önmagában nem igazolja a publikált eredmények reprodukcióját.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-mod-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-MOD-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Modellspecifikus tanítás és dekódolás</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek minden modellhez a saját tanítási célértékeit, veszteségfüggvényét és dekódolóját kell hozzárendelnie.<br><br>A StarDist sugárirányú célértékeket, a HV-modellek vízszintes és függőleges térképeket, a Cellpose áramlási reprezentációt használhat. Ezeket nem helyettesíti minden modellnél egyetlen bináris tanítási feladat.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-002">CRS-RES-002</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-mod-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-MOD-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Nyers és dekódolt modellkimenetek</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek megkülönböztethető köztes adatobjektumokkal kell továbbadnia a nyers és dekódolt modellkimeneteket.<br><br>A modellfüggő kimenetek megőrizhetők; a dekódolt eredmény közös valószínűségi térképet és a szükséges opcionális térképeket tartalmazza.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-mod-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-MOD-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Utófeldolgozási eljárás rögzítése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek rögzítenie kell a kiválasztott utófeldolgozási eljárást a futási konfigurációban.<br><br>Új futás mentett konfigurációjából megállapítható az objektumrekonstrukció módja; az értékelés és az előrejelzés ezt a beállítást használja.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-mod-005"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-MOD-005</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Hivatalos előtanított modell értékelése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek legalább egy hivatalos implementációból származó előtanított szegmentáló modell eredményét a saját modellekkel közös értékelési eljárásban kell kezelnie.<br><br>A modell és a súlyállomány azonosítható; a szükséges saját elő- és utófeldolgozás megmarad. Az értékeléshez elérhetők a tanítási előzmények, a licencfeltételek és az előtanítási adatok ismert vagy ismeretlen átfedései.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-005">CRS-RES-005</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-trn-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-TRN-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Konfigurálható tanítás</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A tanításnak konfigurálható modellt, adathalmazt, korszakkeretet, kötegméretet és tanulási rátát kell használnia.<br><br>A futás a mentett effektív beállításokkal indul; a tanítási veszteség naplózható.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-002">CRS-RES-002</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-trn-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-TRN-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Visszatölthető tanítási állapot</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek visszatölthető modellállapotot kell mentenie a tanítás során.<br><br>A mentés tartalmazza a modell súlyait, az optimalizáló állapotát és a korszakot. A jelenlegi mentési szabály a beállított utolsó korszakot használja; nem feltételez automatikus legjobbmodell-kiválasztást.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-002">CRS-RES-002</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-trn-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-TRN-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Végső teszt külön indítása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az általános tanítási és validációs folyamatnak ki kell zárnia az automatikus végső tesztmérést.<br><br>Az <code>all</code> mód előfeldolgozást, tanítást és validációt végez; a tesztméréshez külön felhasználói indítás szükséges.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="validation-and-final-testing"></a>

<h2 style="border-bottom: 6px solid currentColor;">4. Validáció és végső tesztelés</h2>

<a id="sysrs-evl-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-EVL-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Validációs döntési küszöb kiválasztása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az automatikus valószínűségi küszöbválasztást a validációs adatokon kell elvégezni.<br><br>Az adaptív keresés a mintánkénti Dice-pontszám átlagát használja. A választott küszöb és a keresési pontok mentésre kerülnek.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-evl-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-EVL-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Rögzített modell és küszöb a végső teszthez</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A végső tesztmérésnek a forrásfutás mentett modelljét és validációs küszöbét kell használnia.<br><br>Hiányzó konfiguráció, modellállapot, összegzés vagy validációs küszöb esetén a teszt nem indul el. A tesztadatokon nem történik új küszöbválasztás.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-evl-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-EVL-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Elkülönített tesztfutás</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek a végső teszt eredményeit a forrásfutástól elkülönített új futásban kell tárolnia.<br><br>A tesztfutás hivatkozik a forrásfutásra, saját teszteredményeket ment, és nem írja felül a forrásfutást.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-evl-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-EVL-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Szemantikus mérőszámok</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek Dice- és IoU-mérőszámot kell számítania a szemantikus eredményre.<br><br>A mintánkénti eredmények és az összesítések elérhetők. A metrikadefiníció egyértelművé teszi az üres referencia és az üres előrejelzés kezelését.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-evl-005"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-EVL-005</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Példányszintű mérőszámok</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Elérhető referencia- és előrejelzett példánymaszk esetén a rendszernek AJI, PQ, SQ, DQ, TP, FP és FN értékeket kell szolgáltatnia.<br><br>Az objektumpárosítás egy-egy értelmű. A jelenlegi PQ szigorúan 0,5 feletti IoU-t és mohó párosítást használ; az AJI-változat pozitív IoU alapján, szintén mohón párosít.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-evl-006"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-EVL-006</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Mintánkénti és összesített eredmények</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek megkülönböztethetően kell tárolnia a mintánkénti és összesített eredményeket.<br><br>A mintánkénti CSV és az összegzés külön elérhető. Az összegzés átlagai nem szerepelnek a teljes adathalmazra összegzett objektumszámként.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-evl-007"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-EVL-007</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Értékelési egység és metrikaváltozat</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek a végső összehasonlításban azonosíthatóvá kell tennie az értékelt mintaegységet és a mérőszám változatát.<br><br>Minden közölt mérésből kiderül, hogy képkivágásra vagy teljes képre vonatkozik, milyen geometriával és összesítéssel készült. A jelenlegi értékelés betöltött mintákon működik; a teljes jelentési szerződés még kiegészítendő.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Részben megvalósított</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="prediction-on-new-images"></a>

<h2 style="border-bottom: 6px solid currentColor;">5. Új képek feldolgozása</h2>

<a id="sysrs-inf-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-INF-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Annotáció nélküli képek feldolgozása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek mentett futás alapján kell feldolgoznia annotáció nélküli képfájlt vagy képkönyvtárat.<br><br>A bemenethez nem szükséges referenciamaszk. Kiválasztható a futás, a bemenet és a kimenet helye.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-inf-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-INF-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Mentett előrejelzési beállítások használata</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az előrejelzésnek a mentett konfigurációt, modellállapotot és az alkalmazandó küszöböt kell használnia.<br><br>Mentett küszöb hiányában az előrejelzés 0,5-öt használhat; kifejezett felhasználói felülbírálás megengedett. Ez a könnyítés a végső tesztre nem vonatkozik.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-inf-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-INF-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Teljes képméretű eredmény összeállítása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Képkivágásos előrejelzéskor a rendszernek az eredeti kép méretére kell összeállítania a kimenetet.<br><br>A mentett stratégia szerinti átfedéses átlagolás vagy érvényes középrész-összeillesztés után a kimenet térbeli mérete megegyezik az eredeti képével.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-inf-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-INF-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Képfelosztási geometria ellenőrzése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek el kell utasítania az érvénytelen vagy hézagot okozó képfelosztási geometriát.<br><br>A méretek és a lépésköz pozitívak. <code>center_valid</code> esetén a bemeneti és kimeneti méret különbsége nemnegatív és páros, a lépésköz legfeljebb a kimeneti méret, és a képfelosztás nem kapcsolható ki.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-inf-005"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-INF-005</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Maszkok és eredményleírás mentése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az előrejelzésnek menthető maszkokat és az eredmény azonosításához szükséges metaadatokat kell előállítania.<br><br>Elérhető a szemantikus maszk, bekapcsolt példánykimenet esetén a példánymaszk, valamint a forrásképet, beállításokat és kimeneti útvonalakat azonosító leírás.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-inf-006"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-INF-006</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Objektumok megőrzése belső csempehatárokon</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A belső feldolgozási csempehatárok önmagukban nem okozhatják egy sejtmag elvesztését vagy többszöri megszámolását az összeállított eredményben. A több csempén felismert azonos maghoz egyetlen objektumazonosítót kell rendelni.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Milyen méretű képeket vagy képrégiókat kell feldolgozni?<ul style="list-style-type: circle;"><li><p>Festés: H&amp;E. Felbontás: 35 584 × 35 840 pixel. Fájltípus: TIFF.</p></li></ul></li><li>Milyen csempézési feltételekkel biztosítjuk a belső határokon átnyúló sejtmagok teljesebb megfigyelését?<ul style="list-style-type: circle;"><li><p>Ha a konfiguráció biztosítja, hogy a csempe szélén elvágott sejtmag egy másik csempén teljesen látható legyen, akkor azt meg kell tartani. A csempehatárok kezelése még egyeztetendő.</p></li></ul></li><li>Milyen ellenőrző képekkel és elfogadási feltételekkel vizsgáljuk a határokon elvesző, kettévágott vagy többször azonosított magokat?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>

<a id="sysrs-inf-007"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-INF-007</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Külső képszélen részleges objektumok kezelése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek a vizsgált képrégió külső határán részben látható sejtmagokat a belső csempehatároktól elkülönítve kell kezelnie. A maszkban való megőrzésük és a magszámba történő beszámításuk szabályának meg kell felelnie a CRS-SEG-001-ben lezárandó felhasználói döntésnek.<br><br><strong>Egyeztetendő kérdések:</strong><ul><li>Megőrizzük-e a részleges magokat a maszkban, és szükséges-e külön részleges jelölés?</li><li>A feldolgozás hozzáférhet-e a kijelölt régión kívüli képkörnyezethez, vagy csak a régió pixeleihez?</li><li>Hogyan ellenőrizzük a felhasználóval egyeztetett számlálási szabály megvalósulását?</li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>

<a id="result-tracking-and-comparison"></a>

<h2 style="border-bottom: 6px solid currentColor;">6. Eredménynyilvántartás és összehasonlítás</h2>

<a id="sysrs-res-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-RES-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Azonosítható futáskönyvtár</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek minden kísérlethez azonosítható futáskönyvtárat kell létrehoznia.<br><br>A konfiguráció, a modellállapot és az adott szakaszhoz tartozó mérési állományok egy futáshoz kapcsolhatók.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-res-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-RES-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Adatleíró állományok pillanatfelvétele</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A futásnak meg kell őriznie a felhasznált adatleíró állományok pillanatfelvételét.<br><br>A futásból visszakereshető az előfeldolgozott adatfelosztás leírása anélkül, hogy minden futáshoz a teljes adathalmazt le kellene másolni.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-res-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-RES-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Futásokat összehasonlító jelentés</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek két mentett futás konfigurációs és mérési eltéréseit összehasonlító jelentést kell készítenie.<br><br>A jelentés azonosítja a két futást, mutatja az elérhető közös eredményeket és a konfigurációs eltéréseket. Pusztán a modellnév alapján nem feltételez azonos körülményeket.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-res-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-RES-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Erőforrásmérések értelmezhetősége</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek az erőforrásmérések végső közlésekor azonosíthatóvá kell tennie a mérési szakasz határait és környezetét.<br><br>Az idő- és memóriaadatokhoz tartozik hardver, mért szakasz és mérési módszer. A teljes validáció ideje nem szerepelhet önmagában hálózati előrecsatolási időként. Az erőforrásnaplózás megléte még nem teljesíti a teljes mérési protokollt.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Részben megvalósított</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-008">CRS-RES-008</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="user-workflows-and-architecture"></a>

<h2 style="border-bottom: 6px solid currentColor;">7. Felhasználói munkafolyamatok és felépítés</h2>

<a id="sysrs-ui-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-UI-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Elkülönített grafikus munkafolyamatok</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A grafikus felületnek külön elérhető munkafolyamatként kell kezelnie a kísérletindítást, a tesztmérést, az előrejelzést és az összehasonlítást.<br><br>A felhasználó a megfelelő nézetből indíthatja a feladatot, és hozzáfér annak állapotához és eredményeihez.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-001">CRS-RES-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-ui-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-UI-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Menthető kísérletsor</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek menthető, sorrendben végrehajtott kísérletsort kell támogatnia.<br><br>A sor elemei saját konfigurációval rendelkeznek, a sor mérete a központi korlátnak megfelelő, és a végrehajtási állapot mentésre kerül.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-001">CRS-RES-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-ui-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-UI-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Központi parancssori alapbeállítások</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek központi konfigurációból kell beolvasnia a parancssori tanítás alapbeállításait.<br><br>A <code>main.py</code> a <code>config/usr_config.py</code> alapján indít. A külön teszt- és előrejelzési belépési pont saját dokumentált argumentumokat fogad.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-002">CRS-RES-002</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-arc-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-ARC-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Közös alkalmazási esetek</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A grafikus felület és a parancssor számítási folyamatait közös alkalmazási esetekre kell építeni.<br><br>A modell-, dekódolási és metrikaalgoritmusok a felülettől elkülönített modulokban találhatók. A felhasználói belépési pontok ezeket közös folyamatokon keresztül érik el.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-001">CRS-RES-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="releases-and-final-research-results"></a>

<h2 style="border-bottom: 6px solid currentColor;">8. Kiadás és összehasonlítási feltételek</h2>

<a id="sysrs-rel-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-REL-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Hordozható előrejelzési csomag</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek egy mentett futásból elkülönített előrejelzési csomagot kell exportálnia.<br><br>A csomag indítóprogramot, beállításokat, modellállapotot, szükséges modulokat és környezeti leírást tartalmaz. Az eredeti munkakönyvtártól elkülönítve használható kompatibilis Python-környezetben.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megvalósítás azonosítva</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-seg-001">CRS-SEG-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-rel-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-REL-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Feladatprofil kiadási leírása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A végleges feladatprofil kiadási csomagjához rögzíteni kell az alkalmazási célt, a kimeneti elvárást, az alátámasztó méréseket és a korlátokat.<br><br>A csomaghoz rendelt leírásból megállapítható a kiválasztás indoka és a felhasználási tartomány. A jelenlegi futásexport önmagában még nem teljesíti a feladatprofil teljes szerződését.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Részben megvalósított</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-008">CRS-RES-008</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-rel-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-REL-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">ONNX-modell és felhasználási leírás exportálása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek mentett, betanított modellből ONNX-modellt és a felhasználásához szükséges leírást kell előállítania az exportálásra támogatott modellkörben.<br><br>Az exporthoz azonosítható a forrásmodell és a súlyállomány. A leírás rögzíti a bemenet és a kimenetek nevét, adattípusát és méretfeltételeit, a normalizálást, a szükséges utófeldolgozást és a célkörnyezetet. A modellfüggő kimenetek megmaradnak; a nem támogatott modell vagy beállítás egyértelmű hibajelzést eredményez. A támogatott modellkört az ellenőrzés előtt rögzíteni kell.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-vr-001">CRS-VR-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-vr-002">CRS-VR-002</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-rel-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-REL-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">ONNX-export összehasonlító ellenőrzése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek ellenőrizhetővé kell tennie az eredeti modell és az ONNX Runtime-mal futtatott exportált modell eredményeinek egyezését.<br><br>Azonos előfeldolgozott ellenőrző bemeneteken össze kell hasonlítani a kimenetek alakját és számértékeit, majd azonos utófeldolgozással a szegmentációs eredményeket. Az előre rögzített elfogadási határok, a vizsgált modellek, bemenetek, környezet és az ellenőrzés eredménye visszakereshető. A fájl sikeres létrehozása önmagában nem jelent sikeres ellenőrzést.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-vr-001">CRS-VR-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-qa-001">CRS-QA-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-stu-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-STU-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Előre rögzített összehasonlítási terv</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszerben végzett végső összehasonlításhoz előre rögzíteni kell a részt vevő modell–adathalmaz párokat és a tanítási keretet.<br><br>A terv tartalmazza az adatfelosztást, a korszak- vagy számítási keretet, az előtanítást, a modellállapot-kiválasztást és a beállításkeresés keretét.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-stu-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-STU-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tanítás ismételhetőségének korlátai</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A végső összehasonlításnak meg kell különböztetnie a rögzített adatfelosztást a tanítás megismételhetőségétől.<br><br>Az inicializálás, az adatsorrend és a számítási környezet dokumentált. A 42-es felosztási kezdőérték önmagában nem szerepelhet teljesen determinisztikus tanítás bizonyítékaként.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Részben megvalósított</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-004">CRS-RES-004</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-007">CRS-RES-007</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-stu-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-STU-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Feladatprofilhoz kötött modellválasztás</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A végső modellválasztást meghatározott feladatprofilok követelményei alapján kell indokolni.<br><br>Minden megtartott profilhoz tartozik szükséges kimenet, céladat, vállalt erőforráskeret és mérési bizonyíték. Az eltérő szempontokat nem helyettesíti önkényes összpontszám.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-008">CRS-RES-008</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-stu-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-STU-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Szemantikus eredmények eredete</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A végső értékelésnek meg kell különböztetnie a modell saját szemantikus kimenetét a példánymaszkból származtatott szemantikus eredménytől.<br><br>A közölt maszk és mérőszám eredete egyértelmű; a végleges adatobjektumok és kiadási metaadatok ezt külön jelölik. Az osztályozást igénylő profilhoz külön annotációs és kimeneti szerződés szükséges.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Részben megvalósított</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-res-006">CRS-RES-006</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="vr-integration"></a>

<h2 style="border-bottom: 6px solid currentColor;">9. VR-integráció</h2>

<a id="sysrs-vr-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-VR-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Modell használata kijelölt VR-képrégión</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az átadott modell integrálhatóságát az egyeztetett VR-célkörnyezetben, kijelölt WSI-képrégióból előállított példánymaszkkal kell ellenőrizni.<br><br>A próba a fogadó projekt által megvalósított képátadást és modellfuttatást használja. A képrégió és az eredmény azonosítható; a bemenet, az elő- és utófeldolgozás, valamint az eredmény formátuma megfelel az átadási megállapodásnak. Ez nem ír elő a NucleoBench által üzemeltetett futtatási szolgáltatást.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-vr-003">CRS-VR-003</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-vr-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-VR-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Térbeli illesztéshez szükséges adatok átadása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek a VR-alkalmazásnak átadott szegmentációhoz biztosítania kell a forrásrégióhoz történő térbeli illesztéshez szükséges adatokat.<br><br>Az egyeztetett leírásból egyértelmű a forrásrégió helyzete, mérete, felbontása és a kimenet koordinátáinak kapcsolata a forrás koordinátáival. Ismert geometriájú mintán az illeszkedés az előre rögzített tűrésen belül ellenőrizhető; a megjelenítés a fogadó alkalmazás feladata.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-vr-004">CRS-VR-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-vr-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-VR-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Kérésállapot és hibaok átadása</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszernek a VR-oldali feldolgozási kéréshez azonosítható állapotot és hiba esetén értelmezhető hibaokot kell szolgáltatnia.<br><br>A folyamatban lévő, sikeres és sikertelen feldolgozás megkülönböztethető. Az állapot a kéréshez kapcsolható; az üres, de érvényes szegmentációs eredmény nem azonos a hibával vagy a hiányzó válasszal.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-vr-005">CRS-VR-005</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="quality"></a>

<h2 style="border-bottom: 6px solid currentColor;">10. Minőségi követelmények</h2>

<a id="sysrs-qa-001"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-QA-001</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Megismételhető automatizált tesztek</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A rendszer lényeges működését megismételhető egység- és integrációs tesztekkel kell ellenőrizni.<br><br>A tesztkészlet lefedi a fő munkafolyamatokat és a komponensek együttműködését sikeres és hibás bemenetekkel. A tesztfuttatás azonosítható szoftververzióhoz és környezethez kapcsolható, és megismételhető módon előállítja az eredményeket. A tesztkört a részletes ellenőrzési tervben kell rögzíteni.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-qa-001">CRS-QA-001</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-qa-002"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-QA-002</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Kétirányú követelménykapcsolatok ellenőrzése</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A követelményállománynak ellenőrizhető, kétirányú kapcsolatokat kell tartalmaznia a CRS-, SysRS- és SWRS-szintek között.<br><br>Az azonosítók egyediek és stabilak; a hivatkozások létező bejegyzésekre vezetnek, és a szülő Teljesítik mezője összhangban van a gyermek Teljesíti mezőjével. Az ellenőrzések a vizsgált követelményhez rendelhetők. A hiányzó levezetés, ellenőrzés és bizonyíték, valamint a hibás vagy egyoldalú kapcsolat azonosítható.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-qa-002">CRS-QA-002</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-qa-003"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-QA-003</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Verzióhoz és követelményhez rendelt tesztjelentés</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Az ellenőrzési eredményekről követelményhez és szoftververzióhoz kapcsolható jelentést kell biztosítani.<br><br>A jelentés megkülönbözteti a sikeres, sikertelen és el nem végzett ellenőrzéseket, valamint jelzi a hiányzó bizonyítékokat és ismert hiányosságokat. A kapcsolódó teszt vagy ellenőrzési eljárás és annak eredménye visszakereshető. A követelménykapcsolat önmagában nem minősül teljesítési bizonyítéknak.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-qa-001">CRS-QA-001</a></li><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-qa-003">CRS-QA-003</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>


<a id="sysrs-qa-004"></a>

<div style="width: 100%; overflow-x: auto; margin-left: 0;">
<table style="width: 100%; min-width: 960px; table-layout: fixed; border-collapse: collapse; margin-left: 0; margin-right: 0; border-bottom: 0;">
<colgroup>
<col style="width: 8.67%;">
<col style="width: 16%;">
<col style="width: 44.67%;">
<col style="width: 12%;">
<col style="width: 9.33%;">
<col style="width: 9.33%;">
</colgroup>
<thead>
<tr>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Azonosító</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Cím</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Leírás</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Állapot</th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesíti <span style="color: #d32f2f; font-weight: bold;">↑</span></th>
<th style="text-align: left; vertical-align: top; border-top: 3px solid currentColor; border-bottom: 3px solid currentColor;">Teljesítik <span style="color: #2e7d32; font-weight: bold;">↓</span></th>
</tr>
</thead>
<tbody style="border-bottom: 0;">
<tr style="border-bottom: 0;">
<td style="vertical-align: top; text-align: left; white-space: nowrap; border-bottom: 0;"><strong>SysRS-QA-004</strong></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Sor- és áglefedettségi jelentés</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">A saját szoftver egységtesztjeinek futtatásához sor- és áglefedettségi jelentést kell biztosítani.<br><br>A jelentés tartalmazza a vizsgált szoftververziót, a mérési kört, a kizárásokat és a mért lefedettséget. A célértékeket a részletes minőségi követelményekben kell rögzíteni; a lefedettség nem helyettesíti a működés és a követelmények teljesülésének ellenőrzését.</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;">Tervezett</td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><ul style="list-style: none; margin: 0; padding: 0;"><li style="white-space: nowrap;">• <a href="stakeholder_requirements.md#crs-qa-004">CRS-QA-004</a></li></ul></td>
<td style="vertical-align: top; text-align: left; white-space: normal; overflow-wrap: break-word; border-bottom: 0;"><!-- links --></td>
</tr>
</tbody>
</table>
</div>
