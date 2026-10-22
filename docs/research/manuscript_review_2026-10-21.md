# A teljes kézirat felülvizsgálata

A 2026. október 21-i felülvizsgálat az absztraktokra, az 1–8. fejezetekre, az irodalomjegyzékre és a melléklettervre terjed ki. A szöveg ellenőrzésének alapja a Markdown-kézirat, a meglévő DOCX, a projekt aktuális implementációja és a korábbi dokumentációs felülvizsgálat. A feltárt szakirodalmi hibák javításához kiadói, szerzői és bibliográfiai elsődleges rekordokat használtunk. Ez nem a teljes bibliográfia minden állításra kiterjedő végső auditja.

## Fejezetenkénti eredmény

| Rész | Ellenőrzés és javítás | Fennmaradó feltétel |
| --- | --- | --- |
| Magyar és angol absztrakt | Egymással egyező cél-, rendszer- és modellleírás került a DOCX-be; a régi DOCX igazolatlan eredmény- és diagnosztikai állításai kikerültek | A végső számszerű eredmények és következtetés hiányoznak |
| 1. Bevezetés | A H3/H4 hipotézisek korlátozott, ellenőrizhető megfogalmazást kaptak; a fejezetismertetés mind a hat modellcsaládot követi; a futásnév és a konfiguráció szerepe elkülönül | A hipotéziseket a végső eredményekhez kell visszakötni |
| 2. Irodalomkutatás | A hibás Cellpose-helyettesítő szöveg pótlása; sérült Dice/IoU/PQ/precizitás/visszahívás/F1 képletek javítása; MoNuSAC-hivatkozás javítása; CPM17-forrás pótlása; adathalmaz-alcímek helyes hierarchiája; NuCLS szerepének tisztázása; túl általános diagnosztikai és függetlenségi állítások pontosítása | Az ábrák eredeti forrása, felhasználási feltétele és végleges képaláírása ellenőrizendő; a teljes szakirodalmi audit még szükséges |
| 3. Módszertan | A korábban bővített fejezet átvezetése; mintaszintű aggregálás, metrikaváltozat, képfelosztási geometria, validációs/teszt határ és mérési időhatár ellenőrzése | Végső mérési egység, kezdőérték- és modellállapot-mentési szabályzat lezárása |
| 4. Követelmények és tervezés | A korábban bővített fejezet átvezetése; a megvalósult eredményállományok, a tervezett végső eredményszerződés és a kiadási profil elkülönítése | A tervezett szerződésbővítések elfogadási bizonyítékai |
| 5. Megvalósítás | Offline geometriai adatbővítés pontosítása; a tényleges Dice-küszöbkeresés, végső modellállapot és kivágásszintű értékelés leírása | Verziózott futtatókörnyezet és lezárt integrációs tesztbizonyítékok |
| 6. Kísérleti terv | Adatfelosztási kezdőérték és tanítási kezdőérték elkülönítése; csoportazonosító függő függetlenségi szint; modellállapot-mentési terv, mérési egység és statisztikai mintavétel pontosítása; időmérési követelmények és jelenlegi monitorhatár szétválasztása | Az eredménytáblák mérési adatokra várnak |
| 7. Konklúzió | A munkahipotézisek értékelése alátámasztottságra és érvényességi körre kérdez rá; nincs kitalált empirikus következtetés | A kutatási kérdések végső megválaszolása még mérésfüggő |
| 8. Alkalmazhatóság | A technikai előrejelzésre szolgáló csomag exportja elkülönül a még teljesítendő feladatprofil-szerződéstől; a korlátok megmaradnak | A kiválasztott profilokhoz konkrét bizonyíték szükséges |
| Irodalomjegyzék | A [13] rekord évszáma, folyóiratadata és DOI-ja javítva; [28]/[29] DOI pontosítva; [32] CPM17-hez kapcsolódó módszertani forrás hozzáadva | Teljes rekord-, idézési és képi eredetadatok-ellenőrzés, a nem idézett tételek sorsának rendezése |
| Mellékletek | A terv ellenőrizve; a DOCX-ben a végső bizonyítékok helye jelölve | Valódi konfigurációk, futásjegyzék és eredménybizonyítékok feltöltése |

## A forrásjavítások ellenőrzési pontjai

- Cellpose eredeti módszertani forrás: [Stringer és munkatársai, Nature Methods](https://www.nature.com/articles/s41592-020-01018-x). A konkrét NucleoBench-integráció v3-változatát a belső konfiguráció és integrációs jegyzet azonosítja.
- A [13] helyes rekordja: [Aeffner és munkatársai, PubMed](https://pubmed.ncbi.nlm.nih.gov/30984469/), 2019, Journal of Pathology Informatics, 10:9, DOI: `10.4103/jpi.jpi_82_18`.
- MoNuSAC: [a kihívás publikációjának rekordja](https://pubmed.ncbi.nlm.nih.gov/34086562/); a meglévő [31] tételhez kapcsolódik, nem az új [32]-höz.
- CPM17-kapcsolat: [Vu és munkatársai, a MICCAI 2017 kihívást tárgyaló publikáció](https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2019.00053/full).
- [28]: [a cikk bibliográfiai rekordja](https://pubmed.ncbi.nlm.nih.gov/39053633/); [29]: [a szerzői intézményi rekord](https://www.nds.ox.ac.uk/publications/publication_modal/2031091).

## DOCX és ellenőrzés

A felhasználó kérésére a kézirat dolgozati törzsszövege átkerült a `docs/Diplomamunka_piszkozat.docx` munkaváltozatába. A Markdown készültségi jelölései, belső fájlhivatkozásai és szerkesztési tervei nem kerültek a dolgozat szövegébe. Az eredményfüggő kitöltési helyek megmaradtak. A címlap, feladatkiírás, nyilatkozatok és meglévő ábrák megmaradtak; az eredeti fájlról a figyelmen kívül hagyott `generated_files/thesis_review_20261021/` munkakönyvtárban biztonsági másolat készült.

A Word frissítette a tartalomjegyzéket és a számozást. Az ellenőrzési PDF-ből Windows PDF-rendereléssel oldalképek készültek. A tartalomvesztést külön XML-alapú ellenőrzés vizsgálja: az átvitt szövegrészletek jelenléte és az eredeti hat képi csomagelem változatlan SHA-256 lenyomata ellenőrzött. A tördelési szemlén a táblázatok, a javított képletek és a 3–4. fejezet fejezetkezdései külön ellenőrzést kaptak. A mérési eredményfüggő munkajelölések miatt ez továbbra is piszkozat.
