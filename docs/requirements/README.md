# NucleoBench – követelmények

**Változat:** 0.2  
**Dátum:** 2026. november 4.  
**Állapot:** egyeztetési tervezet

## Cél és rendszerhatár

A követelménycsomag a NucleoBench H&E-festett patológiai képeken végzett sejtmag-szegmentációs és kísérleti munkafolyamatait írja le. Elsődleges hatóköri forrása a diplomamunka feladatlapja. További forrás a kapcsolódó VR-projekt és a fejlesztő kutatói, felhasználói igényei.

A rendszerhatár a NucleoBench. A VR-megjelenítő külső rendszer; annak menüje, renderelése és teljes WSI-kezelése nem válik automatikusan a diplomamunka feladatává. A javasolt kapcsolat kijelölt képrégiók szegmentálása és az eredmények térben helyes visszaadása. A 3D-s megjelenítés nem jelent vállalást térfogati szegmentációra vagy sorozatmetszetek regisztrációjára.

## Olvasási sorrend és dokumentumok

| Dokumentum | Szerep | Jelenlegi állapot |
| --- | --- | --- |
| [Érintetti követelmények](stakeholder_requirements.md) | CSR: célok és igények három forráscsoportból | Új egyeztetési tervezet |
| [Rendszerkövetelmények](system_requirements.md) | SysRS: a teljes rendszer ellenőrizhető viselkedése | Korábbi, vegyes szintű NB-SRS; átdolgozandó |
| `software_requirements.md` | SWRS: szoftverre lebontott elvárások | Tervezett, még nincs létrehozva |
| `constraints.md` | Megkötések forrással és érintett szinttel | Tervezett, még nincs létrehozva |
| `traceability.md` | Követelménykapcsolatok és ellenőrzési bizonyítékok | Tervezett, még nincs létrehozva |

A fájlokat a tartalmuk kidolgozásakor hozzuk létre. A meglévő rendszerkövetelmény-PDF a korábbi 0.1-es változathoz tartozik; az új dokumentumokhoz nem készült PDF. A dolgozati forrás: [Diplomamunka_piszkozat.docx](../Diplomamunka_piszkozat.docx).

## Fogalmak és szintek

- **CSR (Customer/Stakeholder Requirements):** a megrendelő és más érintettek céljai, elvárt eredményei. A CSR rövidítést ebben az értelemben használjuk.
- **SysRS (System Requirements Specification):** a teljes NucleoBench rendszerre levezetett követelmények.
- **SWRS (Software Requirements Specification):** a szoftver ellenőrizhető működésére levezetett követelmények; nem azonos a részletes kódtervvel.
- **Constraint:** a megoldási lehetőségeket korlátozó megkötés saját forrással, indoklással és érintett szinttel. Nem negyedik követelményszint.

A három CSR-csoport forrás szerinti bontás, nem hierarchia. A levezetés több-több kapcsolat: egy SysRS több CSR-t szolgálhat, egy CSR több SysRS-re bontható. A dolgozati kötelezettségek közvetlen dokumentumvizsgálattal is igazolhatók; nem kell mindegyikből szoftverfunkciót képezni.

## Követelménykezelési szabályok

1. Minden követelmény stabil, újra nem kiosztható azonosítót kap. A CSR-csoportok: `CSR-TH`, `CSR-VR`, `CSR-RES`.
2. Egy követelmény egyetlen érdemi kötelező állítást tartalmazzon, forrással, indoklással és ellenőrizhető elfogadási feltétellel.
3. A **kötelező** prioritás a javasolt alapváltozat része; a **kiegészítő** külön vállalható bővítés. A prioritás nem jelent jóváhagyást: minden új CSR tervezet.
4. Az elfogadási feltétel jövőbeli ellenőrzést határoz meg, nem elvégzett tesztről számol be. A megvalósítottság és az igazolt teljesítés külön adat.
5. A feltételezést és a nyitott kérdést nem kezeljük jóváhagyott megkötésként. A hiányzó határértékekhez egyeztető szerep és lezárási pont tartozik.
6. A követelménylefedettséget, a sor- és áglefedettséget, az integrációs ellenőrzést és a modellpontosságot külön értékeljük.
7. A korábbi `NB-*` azonosítókat a migráció során megőrizzük vagy megfeleltetjük; megszüntetésüket dokumentáljuk. A jelenlegi lista nem automatikusan jóváhagyott SysRS.

A korszerűséget a módszerválasztás indoklásával és dokumentált értékeléssel vizsgáljuk. A technológianév, a modell kora vagy a Hugging Face-en való elérhetőség önmagában nem elfogadási feltétel.

## Következő kidolgozási lépések

Először a CSR-ek hatókörét és prioritását pontosítjuk. Ezután vezetjük le a SysRS-eket, rögzítjük a tényleges megkötéseket, majd elkészítjük az SWRS-t és a visszakövetési táblát.
