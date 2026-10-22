# Dokumentáció és kézirat: kóddal összevetett felülvizsgálat

A felülvizsgálat a 2026. október 21-én elérhető munkapéldányra, a döntési és architektúradokumentumokra, a Markdown-kéziratra, a DOCX szöveges szerkezetére és az elérhető korábbi beszélgetési feljegyzésekre épül. Nem helyettesít teljes beszélgetésarchívumot, szakirodalmi auditot vagy végleges összehasonlító vizsgálatot. A DOCX-ben és a programkódban már meglévő helyi módosítások megmaradtak. A szerkesztés elsődleges célpontja a kézirat 3–4. fejezete.

## A kéziratban érvényesített döntések

A saját rendszer a NucleoBench. A vizsgálat közös PyTorch-környezetben hasonlít modellcsaládokat a modellhez tartozó tanítási célérték–veszteségfüggvény–kimenet–dekódolás kapcsolat megtartásával. A végső eredmény több, bizonyítékkal kiválasztott feladatprofil lehet. Egy új hálózati architektúra vagy mesterséges hibrid összeállítása nem önálló követelmény. Ezek a már elfogadott 0001–0003 döntések pontosításai, nem új vizsgálati kör-döntések.

## Ellenőrzött állítások és kódbeli alapjuk

| Téma | A munkapéldányból megállapítható állapot | Elsődleges belső bizonyíték |
| --- | --- | --- |
| Modellkészlet | Mind a hat modellcsalád szerepel a regiszterben; a regisztráció nem reprodukciós bizonyíték | `models/model_factory.py`, `config/benchmark_presets/` |
| Térbeli geometria | HoVer-Net fast 256→164, original 270→80; közös center-valid stratégia | `models/model_factory.py`, `pipeline/tiling.py` |
| Feldolgozottsági szintek | Nyers, dekódolt és végső szegmentációs adatobjektumok léteznek | `pipeline/contracts.py` |
| Végső eredményszerződés | Példánymaszk opcionális; nincs külön végső class-map és két külön szemantikusnézet-mező | `pipeline/contracts.py` |
| Küszöbválasztás | Normál validációs: adaptív, véges keresés átlagos Dice szerint; testhez rögzített küszöb szükséges | `pipeline/tuning/parameter_search.py`, `pipeline/evaluation/main.py` |
| Metrikaegység | Betöltött mintánkénti pontozás és számtani átlag; kivágásadathalmaz esetén kivágásszintű mérés | `pipeline/evaluation/scoring.py`, `pipeline/inference/runner.py` |
| PQ és AJI | PQ: szigorúan 0,5 feletti IoU; AJI: pozitív IoU; mindkettő mohó egy-egy párosítás | `pipeline/evaluation/pq.py`, `aji.py`, `instance_matching.py` |
| Szemantikus nézet | CC/vízválasztó eljárás: küszöbölt; StarDist/HV/iránymező: példányszintű ból származtatott | `pipeline/postprocessing/postprocessor.py` |
| Rekonstrukció költsége | A natív példányszintű eljárások objektumszintű kimenet nélkül is rekonstruálnak | `pipeline/postprocessing/postprocessor.py` |
| Mentett modellállapot | A konfigurált tanítási ciklussorozat végén mentés, nem validációs legjobb modellállapot | `pipeline/training/main.py` |
| Validáció időhatár | Előrejelzés, keresés, pontozás és opcionális ábrakészítés együtt | `pipeline/evaluation/main.py` |
| Kiadási csomag | Mentett futás technikai csomagolása létezik; teljes feladatprofil-szerződés tervezett | `tools/export_release.py`, `docs/arch/inference.md` |

## A végleges összehasonlító vizsgálat előtt lezárandó kérdések

1. Adathalmazleltár, annotációs kompatibilitás, fizikai skála és a rendelkezésre álló csoportazonosítók függetlenségi szintje.
2. Kivágás- vagy teljesképes végső mérés, kimeneti látómező és a minták aggregálása. Korábbi kivágáseredmény nem nevezhető át teljesképes eredménnyé.
3. Tanítási kezdőértékek, előtanítás, költségkeret és modellállapot kiválasztása egységes szabálya.
4. Automatikus küszöbkeresésen túli paramétervizsgálatok kizárólag validációs adatokra támaszkodó protokollja és keresési kerete.
5. A végső szemantikus nézetek, osztálykimenetek és feladatprofil-metaadatok kódbeli szerződése.
6. Izolált előrecsatolási, rekonstrukciós és teljes előrejelzési idő, valamint tényleges csúcsmemória mérési módja.
7. A modellintegrációk teszt- és mérési bizonyítékai, eltérései és referenciahűségi szintje. Új összehasonlító vizsgálat és teljes tesztfuttatás ebben a dokumentációs szerkesztésben nem készült.

## Kéziratállapot

A 3. fejezet kidolgozott módszertani szöveget tartalmaz a három vizsgálati szintről, a modellkészletről, a térbeli geometriáról, a metrikaváltozatokról, az aggregálásról és a kiválasztási határokról. A 4. fejezet részletes követelmény-, architektúra-, interfész- és profiltervet ad, és megnevezi a jelenlegi megvalósítás korlátait. Mindkettő kidolgozás alatt marad a hivatkozások és a végleges kísérleti protokoll lezárásáig.

A többi fejezet további tartalmi felülvizsgálatot igényel: különösen az 1. és 5. fejezet modellfelsorolását, a 6. fejezet mérési és modellállapot-mentési tervét, a 7. fejezet eredményfüggő következtetéseit és a teljes bibliográfiát kell a lezárt implementációhoz és mérési bizonyítékhoz igazítani. A jelen szerkesztés nem minősíti ezeket véglegesnek, és nem másol ellenőrizetlen mérési számokat a dolgozatba.
