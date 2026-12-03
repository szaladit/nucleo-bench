# Alkalmazhatóság, korlátok és továbbfejlesztési lehetőségek

> Készültség: Első kidolgozott változat; a végleges eredmények után pontosítandó

> Forrásállapot: 2026. október 21-én felülvizsgált Markdown-kézirat; külön felhasználói kérés alapján a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

## Alkalmazhatóság

A NucleoBench elsődlegesen lokális kutatási és mérnöki eszköz. Alkalmas sejtmag-szegmentációs modellek kontrollált összehasonlítására, dataset- és modellintegrációk ellenőrzésére, szemantikus és instance-kimenetek vizsgálatára, valamint a pontosság, futási idő és memóriaigény közötti kompromisszumok elemzésére. A mentett konfigurációk, manifestek, checkpointok és összesítések segítségével ugyanazon pipeline eredményei visszakövethetők és más beállításokkal összevethetők.

A rendszer annotáció nélküli képeken inferenciára is használható, és mentett futásokból technikai inferenciacsomag exportálható. A teljes feladatspecifikus release-hez a tervezett profilmetaadatok és a kiválasztást alátámasztó mérési bizonyítékok is szükségesek. Lehetséges futtatási környezet egy GPU-munkaállomás, intézményi szerver, központi inference szolgáltatás vagy későbbi felhős backend. Ezek műszaki telepítési lehetőségek, és önmagukban nem jelentenek klinikai alkalmazhatóságot.

## Feladatspecifikus pipeline- és release-profilok

A benchmark várhatóan nem egyetlen, minden szempontból domináns megoldást eredményez. A gyors szemantikus profil olyan feladathoz használható, ahol elegendő a sejtmag-előtér bináris meghatározása, és a késleltetés fontosabb az egyes objektumok szétválasztásánál. A kiegyensúlyozott vagy pontosságorientált instance-profil sejtszámláláshoz, morfológiai elemzéshez és sűrű, érintkező sejtmagok feldolgozásához lehet indokolt. Típust is szolgáltató profil csak kompatibilis osztályannotációk és class-aware validáció mellett hozható létre. A cross-dataset generalista profil célja az in-domain csúcsteljesítmény helyett a forrásváltással szembeni stabilitás lehet.

Csak olyan profil kerülhet a végleges dolgozatba és release-be, amelynek világos követelménye, reprodukálható teljes konfigurációja és elegendő mérési evidenciája van. A release-nek tartalmaznia kell a célfeladatot, a kimeneti szerződést, a modellt és checkpointot, a preprocessing- és postprocessing-lépéseket, a küszöböket, a tilingbeállítást, a támogató benchmarkeredményeket, a provenance-t és az ismert korlátokat.

## Korlátok

A közös PyTorch-környezetben készült modellintegrációk eltérhetnek az upstream projektek teljes pipeline-jától, ezért a `reference_aligned` eredmény nem azonos a hivatalos release reprodukciójával. Az adathalmazok annotációs szabályai és sejtmag-taxonómiái sem teljesen kompatibilisek, így a class-aware összehasonlítás csak korlátozott részhalmazon végezhető el.

A patch-alapú benchmark nem azonos egy teljes WSI end-to-end feldolgozásával. Az átfedő kivágások külön értékelése túlbecsülheti a független minták számát, a teljes képi rekonstrukció pedig új határkezelési és duplikációs problémákat vezet be. A fizikai pixelméret eltérése miatt az azonos 256 × 256 pixeles bemenet datasetenként más szöveti területet fedhet le.

A rendelkezésre álló számítási keret korlátozhatja a random seedek, a hiperparaméter-próbák és a komplex modellek számát. Emiatt a megfigyelt különbségek stabilitása nem minden esetben becsülhető teljes körűen. A publikált eredményekkel való összevetést tovább nehezítheti a metrikaimplementáció, az instance-matching szabály, a preprocessing és az adatszeparáció különbsége.

A NucleoBench release-ei kutatási célúak. A rendszerhez nem tartozik prospektív klinikai vizsgálat, patológusi munkafolyamatban végzett validáció, adatvédelmi és jogosultsági audit, orvostechnikai minősítés vagy szabályozási megfelelőség. Ezért az eredményekből nem vezethető le diagnosztikai teljesítmény vagy betegellátási előny.

## Kötelező dolgozati eredmények

A dolgozat lezárásához szükséges a kijelölt modellcsaládokból a megvalósítható, teljes modellfüggő útvonallal rendelkező baseline-ok benchmarkja, a szemantikus és instance eredményszerződés következetes alkalmazása, a szükséges tesztek és futási artifactok elkészítése, valamint a mérési eredményekkel alátámasztott feladatspecifikus profilok kiválasztása. A profilokból reprodukálható release-eket kell készíteni, amelyek nemcsak a súlyokat, hanem a teljes futtatási szerződést is megőrzik.

Ha egy célmodell technikai vagy erőforrás-okból nem integrálható megbízhatóan, ezt dokumentált korlátként kell kezelni. Nem indokolt hiányos implementációból összehasonlító következtetést levonni csak azért, hogy minden előzetesen felsorolt modell szerepeljen az eredménytáblában.

## Továbbfejlesztési lehetőségek

A jelenlegi modellközpontú benchmark után külön kutatási irány lehet a hivatalos upstream pipeline-ok izolált, natív környezetben történő reprodukciója. Ennek célja annak elkülönítése lenne, hogy a közös PyTorch-integráció és a teljes upstream környezet közötti eltérések mennyiben befolyásolják a pontosságot, a sebességet és a memóriaigényt.

További fejlesztés lehet külső framework- és pluginadapterek készítése, konténerizált futtatás, automatikus Pareto- és követelményalapú profilválasztás, nagyobb multi-seed vizsgálat, valamint külső intézményi adatokon végzett validáció. A patch-alapú működés WSI-szintű stitchinggel, átfedéskezeléssel és teljes késleltetésméréssel bővíthető. Vizsgálható ensemble vagy kompatibilis hibrid inferencia is, de csak konkrét feladatkövetelmény és önálló benchmark mellett.

Gyakorlati telepítéshez szolgáltatásalapú API, WSI-viewer integráció, felhasználó- és jogosultságkezelés, monitorozás és verziózott modelléletciklus szükséges. Klinikai irányú továbbfejlesztés esetén ezen túl adatvédelmi, biztonsági, használhatósági, patológusi és szabályozási validációt is el kell végezni.

## Kapcsolódó belső források

- [Scope-határok és jövőbeli tervek](../future_plans.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
- [Inference és release architektúra](../arch/inference.md)
