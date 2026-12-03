# Alkalmazhatóság, korlátok és továbbfejlesztési lehetőségek

> Készültség: Első kidolgozott változat; a végleges eredmények után pontosítandó

> Forrásállapot: 2026. október 22-én nyelvileg egységesített kézirat; a javítások a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

## Alkalmazhatóság

A NucleoBench elsődlegesen lokális kutatási és mérnöki eszköz. Alkalmas sejtmag-szegmentációs modellek ellenőrzött összehasonlítására, adathalmaz- és modellintegrációk ellenőrzésére, szemantikus és objektumszintű kimenetek vizsgálatára, valamint a pontosság, futási idő és memóriaigény közötti kompromisszumok elemzésére. A mentett konfigurációk, leíró állományok, mentett modellállapotok és összesítések segítségével ugyanazon feldolgozási lánc eredményei visszakövethetők és más beállításokkal összevethetők.

A rendszer annotáció nélküli képeken előrejelzésre is használható, és mentett futásokból az előrejelzés futtatásához szükséges csomag állítható elő. A teljes feladatspecifikus kiadási csomaghoz a tervezett profilmetaadatok és a kiválasztást alátámasztó mérési bizonyítékok is szükségesek. Lehetséges futtatási környezet egy GPU-munkaállomás, intézményi szerver, központi előrejelzési szolgáltatás vagy későbbi felhős háttérrendszer. Ezek műszaki telepítési lehetőségek, és önmagukban nem jelentenek klinikai alkalmazhatóságot.

## Feladatspecifikus feldolgozási és kiadási profilok

Az összehasonlító vizsgálat várhatóan nem egyetlen, minden szempontból domináns megoldást eredményez. A gyors szemantikus profil olyan feladathoz használható, ahol elegendő a sejtmag-előtér bináris meghatározása, és a késleltetés fontosabb az egyes objektumok szétválasztásánál. A kiegyensúlyozott vagy pontosságorientált példányszintű profil sejtszámláláshoz, morfológiai elemzéshez és sűrű, érintkező sejtmagok feldolgozásához lehet indokolt. Típust is szolgáltató profil csak kompatibilis osztályannotációk és osztályinformációt is figyelembe vevő validáció mellett hozható létre. A különböző adathalmazokon alkalmazható profil célja a tanítási adattartományban elért csúcsteljesítmény helyett a forrásváltással szembeni stabilitás lehet.

Csak olyan profil kerülhet a végleges dolgozatba és kiadási csomagba, amelynek világos követelménye, reprodukálható teljes konfigurációja és elegendő mérési bizonyítéka van. A kiadási csomagnak tartalmaznia kell a célfeladatot, a kimeneti szerződést, a modellt és mentett modellállapotot, az elő- és utófeldolgozási lépéseket, a küszöböket, a képfelosztási beállítást, a támogató összehasonlító mérési eredményeket, az eredetadatokat és az ismert korlátokat.

## Korlátok

A közös PyTorch-környezetben készült modellintegrációk eltérhetnek az eredeti projektek teljes feldolgozási láncától, ezért a `reference_aligned` eredmény nem azonos a hivatalos kiadási csomag reprodukciójával. Az adathalmazok annotációs szabályai és sejtmag-taxonómiái sem teljesen kompatibilisek, így az osztályinformációt is figyelembe vevő összehasonlítás csak korlátozott részhalmazon végezhető el.

A képkivágás-alapú összehasonlító vizsgálat nem azonos egy teljes WSI teljes feldolgozásával. Az átfedő kivágások külön értékelése túlbecsülheti a független minták számát, a teljes képi rekonstrukció pedig új határkezelési és duplikációs problémákat vezet be. A fizikai pixelméret eltérése miatt az azonos 256 × 256 pixeles bemenet adathalmazonként más szöveti területet fedhet le.

A rendelkezésre álló számítási keret korlátozhatja a véletlenszám-generátor kezdőértékek, a hiperparaméter-próbák és a komplex modellek számát. Emiatt a megfigyelt különbségek stabilitása nem minden esetben becsülhető teljes körűen. A publikált eredményekkel való összevetést tovább nehezítheti a metrikaimplementáció, az objektumpárosítási szabály, az előfeldolgozás és az adatszeparáció különbsége.

A NucleoBench kiadási csomagjai kutatási célúak. A rendszerhez nem tartozik prospektív klinikai vizsgálat, patológusi munkafolyamatban végzett validáció, adatvédelmi és jogosultsági audit, orvostechnikai minősítés vagy szabályozási megfelelőség. Ezért az eredményekből nem vezethető le diagnosztikai teljesítmény vagy betegellátási előny.

## Kötelező dolgozati eredmények

A dolgozat lezárásához szükséges a kijelölt modellcsaládokból a megvalósítható, teljes modellfüggő útvonallal rendelkező viszonyítási alapok összehasonlító vizsgálata, a szemantikus és objektumszintű eredményszerződés következetes alkalmazása, a szükséges tesztek és futási eredményállományok elkészítése, valamint a mérési eredményekkel alátámasztott feladatspecifikus profilok kiválasztása. A profilokból reprodukálható kiadási csomagokat kell készíteni, amelyek nemcsak a súlyokat, hanem a teljes futtatási szerződést is megőrzik.

Ha egy célmodell technikai vagy erőforrás-okból nem integrálható megbízhatóan, ezt dokumentált korlátként kell kezelni. Nem indokolt hiányos implementációból összehasonlító következtetést levonni csak azért, hogy minden előzetesen felsorolt modell szerepeljen az eredménytáblában.

## Továbbfejlesztési lehetőségek

A jelenlegi modellközpontú összehasonlító vizsgálat után külön kutatási irány lehet a hivatalos eredeti feldolgozási láncok izolált, eredeti futtatókörnyezetben történő reprodukciója. Ennek célja annak elkülönítése lenne, hogy a közös PyTorch-integráció és a teljes eredeti futtatókörnyezet közötti eltérések mennyiben befolyásolják a pontosságot, a sebességet és a memóriaigényt.

További fejlesztés lehet külső keretrendszer- és bővítményillesztők készítése, konténerizált futtatás, automatikus Pareto- és követelményalapú profilválasztás, nagyobb, több kezdőértékkel végzett vizsgálat, valamint külső intézményi adatokon végzett validáció. A képkivágás-alapú működés WSI-szintű összeillesztéssel, átfedéskezeléssel és teljes késleltetésméréssel bővíthető. Vizsgálható többmodelles vagy kompatibilis hibrid előrejelzés is, de csak konkrét feladatkövetelmény és önálló összehasonlító vizsgálat mellett.

Gyakorlati telepítéshez szolgáltatásalapú API, a teljes tárgylemezes képeket megjelenítő alkalmazásokkal való összekapcsolás, felhasználó- és jogosultságkezelés, monitorozás és verziózott modelléletciklus szükséges. Klinikai irányú továbbfejlesztés esetén ezen túl adatvédelmi, biztonsági, használhatósági, patológusi és szabályozási validációt is el kell végezni.

## Kapcsolódó belső források

- [A vizsgálati kör határai és jövőbeli tervek](../future_plans.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
- [Az előrejelzés és a csomagkiadás felépítése](../arch/inference.md)
