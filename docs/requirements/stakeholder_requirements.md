# NucleoBench – érintetti követelmények (CSR)

**Dokumentumazonosító:** NB-CSR  
**Változat:** 0.1  
**Dátum:** 2026. november 4.  
**Állapot:** egyeztetési tervezet; nem jóváhagyott követelményalap

## 1. Cél, érintettek és források

A dokumentum a diplomamunka, a kapcsolódó VR-projekt és a NucleoBench kutató felhasználója által elvárt eredményeket rögzíti. A fogalmakat és a követelménykezelés szabályait a [README](README.md) definiálja.

| Forrásazonosító | Forrás | Érintett és szerep |
| --- | --- | --- |
| SRC-TH-01 | A [dolgozati munkapéldány](../Diplomamunka_piszkozat.docx) feladatlapjának „A feladat” és „A diplomamunkának tartalmaznia kell” részei | Feladatkiíró és konzulensek: dolgozati célok és értékelés |
| SRC-VR-01 | A fejlesztő 2026. november 4-i igényleírása: WSI-ket VR-ben megnyitó és 3D-ben megjelenítő iskolai projekthez kapcsolható AI-szegmentáció | VR-felhasználó és VR-fejlesztő: integrációs igények; a részletes interfész még nem egyeztetett |
| SRC-RES-01 | A fejlesztő 2026. november 4-i igényleírása és az azt követő irányegyeztetés: GUI, kísérleti keretrendszer, saját és hivatalos előtanított modellek vizsgálata | Fejlesztő mint kutató és felhasználó |
| SRC-QA-01 | A fejlesztő által közvetített konzulensi visszajelzés: áttekinthető követelmények és unit teszt lefedettség bemutatása | Konzulens mint értékelő; számszerű célérték még nincs rögzítve |

A források értelmezéséből levezetett részletek is tervezetek. A VR-kapcsolat javasolt első terjedelme kijelölt régiók 2D-s sejtmag-szegmentációja. Teljes tárgylemez interaktív feldolgozása, 3D-rekonstrukció, klinikai megfelelőség és sejttípus-osztályozás külön vállalás nélkül nem része az alapváltozatnak.

## 2. A feladatlapból származó követelmények

### CSR-TH-001 — Szakmai háttér bemutatása

**Követelmény:** A dolgozatnak be kell mutatnia az AI-alapú képanalízis alkalmazhatóságát H&E-festett digitális patológiai mintákon.

**Forrás:** SRC-TH-01; alkalmazhatóság és az orvosi képfeldolgozás szerepe.  
**Indoklás:** A fejlesztési feladat szakmai környezetének és céljának megértése.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Dokumentumvizsgálat.  
**Elfogadási feltétel:** A dolgozat ismerteti a bemenetet, a sejtmag-szegmentáció feladatát, felhasználási lehetőségeit és alkalmazási korlátait.  
**Állapot:** Tervezet.

### CSR-TH-002 — Korszerű módszerek és korlátaik áttekintése

**Követelmény:** A dolgozatnak át kell tekintenie a sejtmag-szegmentációra elérhető releváns módszereket és korlátaikat, különös tekintettel a mélytanulásra.

**Forrás:** SRC-TH-01; módszerek vizsgálata és irodalmi háttér.  
**Indoklás:** Az alkalmazott megoldások kiválasztását szakmai bizonyíték alapozza meg.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Dokumentumvizsgálat.  
**Elfogadási feltétel:** Dátummal lezárt szakirodalmi áttekintés mutatja be a releváns megközelítéseket, köztük előtanított modern modelleket; a kiválasztás és kizárás indokai és a források visszakereshetők. Ez nem jelent általános state of the art teljesítményvállalást.  
**Állapot:** Tervezet.

### CSR-TH-003 — Önállóan tervezett szegmentáló rendszer

**Követelmény:** A hallgatónak önállóan megtervezett és megvalósított képfeldolgozó rendszert kell létrehoznia H&E-festett patológiai képek sejtmag-szegmentációjára.

**Forrás:** SRC-TH-01; a rendszer tervezése, kivitelezése és dokumentálása.  
**Indoklás:** A diplomamunka önálló mérnöki hozzájárulásának biztosítása.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Dokumentumvizsgálat és rendszerbemutató.  
**Elfogadási feltétel:** Dokumentált mintabemeneten végrehajtható a szegmentáció; az eredmény megtekinthető, és a dokumentáció elkülöníti a saját tervezést, fejlesztést és a felhasznált külső komponenseket. Új neurális architektúra nem előfeltétel.  
**Állapot:** Tervezet.

### CSR-TH-004 — Objektív teljesítményértékelés

**Követelmény:** A létrehozott rendszer szegmentációs teljesítményét objektív mérőszámokkal kell értékelni.

**Forrás:** SRC-TH-01; teljesítményértékelés és mérések bemutatása.  
**Indoklás:** A működő bemutató mellett számszerű bizonyíték is szükséges.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Mérési jegyzőkönyv vizsgálata.  
**Elfogadási feltétel:** A közölt eredményekhez azonosítható referenciaadat, adatfelosztás, metrikadefiníció és értékelési egység tartozik; a példányszintű állításokat objektumszintű értékelés támasztja alá. A modellválasztásra használt adatok szerepe elkülönül a végső tesztétől.  
**Állapot:** Tervezet.

### CSR-TH-005 — Más eljárásokkal való összehasonlítás

**Követelmény:** A dolgozatnak össze kell hasonlítania a kiválasztott szegmentációs eljárások működését és eredményeit.

**Forrás:** SRC-TH-01; modellek összehasonlító elemzése és más eljárások eredményeivel való összevetés.  
**Indoklás:** Az előnyök és hátrányok viszonyítási alap mellett értelmezhetők.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Elemzés és dokumentumvizsgálat.  
**Elfogadási feltétel:** Legalább két különböző eljárás összevetése szerepel közös értékelési feltételekkel; az eltérő tanítási előzmények és az előtanítási adatok ismert vagy ismeretlen átfedése fel van tüntetve. Eltérő protokollú publikált eredmények külön jelölést kapnak. A végleges modellkör nyitott kérdés.  
**Állapot:** Tervezet.

### CSR-TH-006 — Mérnöki következtetések

**Követelmény:** A dolgozatnak a kísérleti eredményekből mérnöki következtetéseket és továbbfejlesztési javaslatokat kell levezetnie.

**Forrás:** SRC-TH-01; mérnöki vizsgálat, tapasztalatok és következtetések.  
**Indoklás:** A fejlesztés eredményeinek és alkalmazhatóságának értelmezése.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Dokumentumvizsgálat.  
**Elfogadási feltétel:** A következtetések mérési vagy ellenőrzési bizonyítékokra hivatkoznak, tárgyalják a korlátokat és a pontosság–erőforrás kompromisszumokat, és elkülönítik az igazolt eredményt a további hipotézistől.  
**Állapot:** Tervezet.

## 3. A VR-projektből származó követelmények

Az alábbi követelmények a javasolt integrációs cél részletezései. Az érintett VR-fejlesztővel történő egyeztetésük szükséges; nem állítják, hogy az interfész már létezik.

### CSR-VR-001 — Kijelölt képrégió szegmentálása

**Követelmény:** A VR-alkalmazás felhasználójának képesnek kell lennie egy megnyitott WSI kijelölt képrégiójához sejtmag-szegmentációt igénybe venni.

**Forrás:** SRC-VR-01; a régióra szűkítés javasolt első integrációs terjedelem.  
**Indoklás:** Használható AI-funkció biztosítása kezelhető fejlesztési és számítási terjedelemmel.  
**Prioritás:** Kötelező a javasolt VR-demonstrációhoz.  
**Ellenőrzés:** Integrációs bemutató.  
**Elfogadási feltétel:** Egy előzetesen egyeztetett WSI-régióból a NucleoBench szegmentációs eredményt állít elő, amely visszaadható a VR-alkalmazásnak. A bemeneti formátum és átadás módja OQ-01 szerint lezárandó.  
**Állapot:** Tervezet.

### CSR-VR-002 — Térben helyes megjelenítés

**Követelmény:** A VR-alkalmazásnak képesnek kell lennie a szegmentációs eredményt a hozzá tartozó forrásrégióra térben helyesen illeszteni.

**Forrás:** SRC-VR-01; az eredmény felhasználhatóságából levezetett igény.  
**Indoklás:** Eltérő helyre vagy léptékben vetített maszk nem értelmezhető helyesen.  
**Prioritás:** Kötelező a javasolt VR-demonstrációhoz.  
**Ellenőrzés:** Integrációs ellenőrzés ismert geometriájú mintával.  
**Elfogadási feltétel:** Ismert helyzetű referenciaalakzatokkal igazolható a forrás és az eredmény illeszkedése; a koordinátarendszer és az engedett eltérés a teszt előtt OQ-01 szerint rögzített. A NucleoBench felelőssége az illesztéshez szükséges eredmény és térbeli leírás szolgáltatása.  
**Állapot:** Tervezet.

### CSR-VR-003 — Feldolgozási visszajelzés

**Követelmény:** A VR-oldali felhasználónak meg kell tudnia különböztetni a folyamatban lévő, sikeres és sikertelen szegmentációt.

**Forrás:** SRC-VR-01; az integráció használhatóságából levezetett igény.  
**Indoklás:** A hiányzó vagy hibás eredmény ne legyen összetéveszthető a sejtmagot nem tartalmazó eredménnyel.  
**Prioritás:** Kötelező a javasolt VR-demonstrációhoz.  
**Ellenőrzés:** Integrációs ellenőrzés sikeres és hibás kéréssel.  
**Elfogadási feltétel:** A NucleoBench olyan visszajelzést szolgáltat, amelyből a fogadó fél azonosíthatja a kérés állapotát és hiba esetén annak okát; a VR-megjelenítés a külső rendszer feladata.  
**Állapot:** Tervezet.

## 4. Saját kutatási és használati követelmények

### CSR-RES-001 — Grafikus munkavégzés

**Követelmény:** A kutatónak grafikus felületen kell tudnia használni a NucleoBench alapvető kutatási munkafolyamatait.

**Forrás:** SRC-RES-01; GUI iránti kifejezett igény.  
**Indoklás:** A rendszer használata ne igényeljen forráskód-módosítást.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Felhasználói bemutató.  
**Elfogadási feltétel:** Grafikus felületről beállítható és indítható egy tanítási kísérlet, egy értékelés és egy új képen végzett szegmentáció; az állapot és az eredmény elérhető.  
**Állapot:** Tervezet.

### CSR-RES-002 — Kontrollált kísérletezés

**Követelmény:** A kutatónak képesnek kell lennie kompatibilis feldolgozási megoldások hatását elkülönítetten vizsgálni.

**Forrás:** SRC-RES-01; kísérleti keretrendszer iránti igény.  
**Indoklás:** A változás hatása legyen megkülönböztethető más beállítások hatásától.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Kísérleti bemutató és eredményvizsgálat.  
**Elfogadási feltétel:** Bemutatható két futás, amelyekben egy kijelölt kompatibilis komponens vagy paraméter változik, a többi kísérleti feltétel pedig rögzített és összevethető. Ez nem követeli minden modell belső elemeinek szabad cserélhetőségét.  
**Állapot:** Tervezet.

### CSR-RES-003 — Kísérletek visszakövethetősége

**Követelmény:** A kutatónak egy mentett eredményből vissza kell tudnia keresni az azt előállító kísérlet feltételeit.

**Forrás:** SRC-RES-01; reprodukálható kísérletezés.  
**Indoklás:** Az eredmények értelmezése és megismétlése ne személyes emlékezeten alapuljon.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Mentett futás vizsgálata.  
**Elfogadási feltétel:** Azonosíthatók a modell és a súlyok, az adatok és felosztásuk, az effektív beállítások, a szoftververziók és az értékelési eljárás. Az ismételhetőség ismert korlátai dokumentáltak; bitazonos GPU-eredményt ez önmagában nem vállal.  
**Állapot:** Tervezet.

### CSR-RES-004 — Hivatalos előtanított megoldások vizsgálata

**Követelmény:** A kutatónak a saját modellimplementációk mellett hivatalos előtanított szegmentációs megoldást is tudnia kell értékelni a NucleoBenchben.

**Forrás:** SRC-RES-01; az irányegyeztetés során elfogadott bővítés.  
**Indoklás:** A saját kísérletek eredményei a korszerű, elérhető megoldásokhoz is viszonyíthatók legyenek.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Integrációs bemutató és mérési jegyzőkönyv vizsgálata.  
**Elfogadási feltétel:** Legalább egy hivatalos implementációból származó, azonosítható előtanított modell eredménye ugyanazzal az értékelési eljárással mérhető, mint a saját modelleké. A modell saját szükséges feldolgozása és az eltérő tanítási előzmény dokumentált. A konkrét jelölt kiválasztása OQ-02 szerint történik.  
**Állapot:** Tervezet.

### CSR-RES-005 — Alkalmazási célhoz kötött választás

**Követelmény:** A kutatónak mérési bizonyítékok alapján kell tudnia szegmentációs megoldást választani egy megnevezett alkalmazási célhoz.

**Forrás:** SRC-RES-01; pontosság, erőforrás és integrálhatóság együttes vizsgálata.  
**Indoklás:** A legmagasabb pontosság nem feltétlenül az egyetlen releváns választási szempont.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Döntési összefoglaló vizsgálata.  
**Elfogadási feltétel:** Legalább egy alkalmazási célhoz összevethetők a jelöltek pontossági, feldolgozási idő- és memóriaadatai a mérési környezettel együtt, és a választás ezekre hivatkozik. Az elfogadható működési határokat OQ-03 szerint a végső kiválasztás előtt rögzítjük.  
**Állapot:** Tervezet.

### CSR-RES-006 — Ellenőrizhető minőségi bizonyítékok

**Követelmény:** Az értékelőnek át kell tudnia tekinteni a vállalt követelmények igazolását és a saját szoftver unit teszt lefedettségét.

**Forrás:** SRC-QA-01; közvetített konzulensi visszajelzés.  
**Indoklás:** A minőség megítéléséhez a teljes forráskód elolvasása nélkül is értelmezhető bizonyíték szükséges.  
**Prioritás:** Kötelező.  
**Ellenőrzés:** Követelmény- és tesztjelentés vizsgálata.  
**Elfogadási feltétel:** Elérhető a követelményekhez kapcsolt ellenőrzések eredménye és a unit tesztekkel mért sor- és áglefedettség jelentése, a mérési körrel, kizárásokkal és forrásverzióval együtt. A hiányzó bizonyíték látható. Százalékos küszöböt e CSR nem állít; az OQ-04 szerint egyeztetendő.  
**Állapot:** Tervezet.

## 5. Nyitott kérdések és lezárási pontok

Az egyeztető szerepek javaslatok, nem más résztvevők által elfogadott feladatkiosztások.

| Azonosító | Eldöntendő kérdés | Javasolt egyeztető | Lezárási pont |
| --- | --- | --- | --- |
| OQ-01 | VR-demó terjedelme, WSI-formátum, régióátadás, koordináták, felbontás, kimenet és illesztési tolerancia | Fejlesztő és VR-projekt képviselője | A VR-hez kapcsolódó SysRS-ek rögzítése előtt |
| OQ-02 | Modell- és adathalmazkör, checkpointok, licencek, előtanítási átfedések, futtathatóság | Fejlesztő, szakmai körhöz konzulensi egyeztetéssel | A végleges kísérleti terv előtt |
| OQ-03 | Hardverkeret, feldolgozási célok és számszerű elfogadási határok | Fejlesztő és az alkalmazási cél érintettje | A végső modellkiválasztás és teszt előtt, pilotmérések után |
| OQ-04 | Lefedettség mérési köre, kizárások és elvárt küszöbök | Fejlesztő és konzulens | A minőségi SWRS-ek véglegesítése előtt |
| OQ-05 | A feladatlap munkapéldányának megfelelése a hivatalosan elfogadott feladatlapnak | Fejlesztő | A CSR-alap jóváhagyása előtt |

## 6. Levezetés és változáskezelés

A következő lépés a szoftveres teljesítést igénylő CSR-ek SysRS-ekre bontása és a korábbi `NB-*` követelmények megfeleltetése. A dolgozati követelményekhez dokumentációs bizonyíték is rendelhető. Ebben a változatban még nincs kitöltött levezetési mátrix, tesztjegyzőkönyv vagy teljesítési állítás.

| Változat | Dátum | Változás |
| --- | --- | --- |
| 0.1 | 2026. november 4. | Első CSR-tervezet: feladatlap, VR-integráció és saját kutatási igények; nyitott kérdések rögzítése. |
