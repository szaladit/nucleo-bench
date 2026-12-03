# Kísérleti terv és tesztelési módszertan

> Készültség: Első kidolgozott változat; az eredménytáblák a végleges futásokra várnak

> Forrásállapot: 2026. október 21-én felülvizsgált Markdown-kézirat; külön felhasználói kérés alapján a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

A kísérleti terv célja, hogy az eltérő sejtmag-szegmentációs eljárások összehasonlítása ne különböző publikációkból átvett számértékek, hanem közös adatokon, közös metrikaimplementációval és dokumentált futtatási feltételek mellett történjen. A vizsgálat három szintet különít el: a referenciaillesztett modellek fő összehasonlítását, az egyes komponensek kontrollált ablation vizsgálatát és a benchmarkeredményekből levezetett feladatspecifikus pipeline- és release-profilok kiválasztását.

## A felhasznált adathalmazok

A tervezett benchmarkkészlet a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, NuInsSeg és Lizard adathalmazokból áll. Ezek eltérő szövettípusokat, képméreteket, annotációs formátumokat és részben eltérő sejtmag-osztályozási taxonómiákat képviselnek. Az összehasonlítás előtt minden adathalmazhoz inventory készül, amely rögzíti a képek számát, a szövettípusokat, az annotáció jellegét, a natív splitet, a pixelméretet vagy MPP-t, a képdimenziókat, az elérési és licencfeltételeket, valamint az instance- és osztályinformáció formátumát.

Nem minden kísérletnek kell minden adathalmazt használnia. A fő táblákban pontosan meg kell adni, hogy egy modell mely dataseten, mely annotációs nézetben és mely splitstratégiával futott. Az osztálytudatos értékelés csak kompatibilis annotációval rendelkező adathalmazokra terjedhet ki.

## Tanító-, validációs és teszthalmazok kialakítása

Az official splitstratégia megőrzi az adathalmaz eredeti teszt- vagy foldszerepeit, ahol ezek értelmezhetők. A PanNuke fold1, fold2 és fold3 részei rendre train, eval és test szerepet kapnak. A CoNSeP és CPM17 natív tesztmappája test marad, a natív tanítóanyag pedig determinisztikusan train és eval részre oszlik. Natív szerepek hiányában csoportszintű generált felosztás alkalmazandó.

A generated stratégia a rendelkezésre álló mintákat újraegyesíti, majd rögzített, 42-es splitseed mellett névlegesen 70/15/15 arányú train, eval és test halmazt készít. A csoportazonosítók nem fedhetnek át a szerepek között. A szeparáció betegszintű függetlenséget csak akkor biztosíthat, ha a parser ilyen azonosítót kap; egy forráskép-azonosító ennél gyengébb feltétel. A csoportok egyben tartása miatt a tényleges mintaarány eltérhet a névleges aránytól. Az eval adatok a konfiguráció kiválasztását szolgálják, a test pedig a rögzített konfiguráció végső mérését.

A 42-es splitseed nem a tanítás teljes véletlenszerűségét rögzíti. A tanítási ismétlésekhez külön kell dokumentálni az inicializálást, a mintasorrendet és a backend beállításait. A jelenlegi trainer a beállított epochsorozat végén ment; validációs legjobb-checkpoint kiválasztásához további megvalósítás szükséges. A végső kísérletsorozat előtt a checkpointszabályt, az előtanítást és a tanítási költségkeretet is rögzíteni kell.

## Baseline eljárások

A célkészlet hat eltérő modellcsaládot tartalmaz. A U-Net egyszerű szemantikus CNN-baseline. A Distance-map U-Net szemantikus maszkot és tanult geometriai információt kapcsol össze watershed rekonstrukcióval. A StarDist csillagkonvex polygonreprezentációt, a HoVer-Net horizontális és vertikális térképeket, a Cellpose tanult vektormezőt, a CellViT pedig transzformer-alapú instance- és típuskimenetet használ.

A közös PyTorch-útvonalon mind a hat kiválasztott modellcsalád elérhető. A StarDist, a HoVer-Net, a Cellpose és a CellViT első változata referenciaillesztett; a fő benchmark előtt ellenőrzött target-, loss-, geometriai és inferenciateszteket, valamint lehetőség szerint hivatalos checkpointtal vagy illesztett tréninggel végzett referencia-ellenőrzést igényelnek. A CellViT több adathalmazra alkalmazható közös benchmarkprofilja bináris sejtmag- és HV-targeteket használ. Külön PanNuke-kísérletben a preprocessing által megőrzött sejtmag-típusmaszkokkal a type head is tanítható; a tissue headhez még mintaszintű szövettípus-címkék átvezetése szükséges. Minden futás fidelity címkét kap: a projekten belüli baseline `internal_baseline`, az upstream módszerhez igazított port `reference_aligned`, teljes natív reprodukció pedig csak külön, erre irányuló validáció után állítható.

## A fő összehasonlító kísérletek

A végleges mérési egységet külön kell kijelölni. A jelenlegi értékelő a betöltött minták metrikáit átlagolja; kivágásadathalmaz esetén ez kivágásszintű mérés, nem összeillesztett teljesképes eredmény. A TP/FP/FN átlagai sem összegzett objektumszámok. Teljesképes mérés csak külön igazolt rekonstrukciós és referenciához illesztési útvonallal közölhető.

Az első kísérleti szint az egyes modellek in-domain szemantikus és instance-teljesítményét méri azonos dataset- és splitpolicy mellett. A szemantikus összevetés Dice és IoU metrikákat, az instance-összevetés AJI, PQ, SQ, DQ, TP, FP és FN értékeket tartalmaz. Instance-modell esetén külön eredményként kell kezelni a natív szemantikus ágat és a végső instance-maszkból származtatott bináris maszkot.

A pontossági méréshez forward-, dekódolási/postprocessing- és end-to-end idő, maximális GPU-memóriaigény, paraméterszám és modellméret társul. A cél nem egyetlen összesített rangsor, hanem annak meghatározása, hogy mely modellek alkotnak Pareto-határt a pontosság, a robusztusság és az erőforrásigény különböző kombinációiban.

## Ablation vizsgálatok

Ablation vizsgálat csak előre megfogalmazott kérdéshez kapcsolódhat, és egyszerre egy tényezőt változtathat. Lehetséges vizsgálat a nyers RGB és a stain normalization összevetése, az augmentáció alkalmazása vagy elhagyása, a threshold- és postprocessing-beállítások hatása, a patchméret vagy overlap módosítása, valamint a kompatibilis lossvariánsok összehasonlítása. Külön vizsgálható az is, hogy egy modell saját szemantikus ága és az instance-rekonstrukcióból képzett szemantikus maszk között milyen eltérés jelenik meg.

Az ablation eredménye nem általánosítható automatikusan más modellcsaládra. Ha például egy normalizációs eljárás javítja az egyik U-Net-változat eredményét, abból nem következik, hogy ugyanaz a StarDist vagy CellViT esetében is előnyös. Emiatt az eredményt mindig az adott modell, dataset és futási konfiguráció mellett kell közölni.

## Robusztussági vizsgálatok

A robusztusság elsődleges vizsgálata a cross-dataset értékelés: egy adathalmazon tanított vagy kiválasztott konfigurációt változatlanul kell másik adathalmazon futtatni. Ez a festési, szövettípusbeli és annotációs különbségekkel szembeni érzékenységet mutatja. Amennyiben az adatok lehetővé teszik, a hibák sejtsűrűség, objektumméret, szövettípus vagy képminőség szerint is rétegezhetők.

Több random seed használata a tanítási variancia becslésére szolgál, de a végleges seedek száma a rendelkezésre álló számítási kerettől függ. Ha csak egy seed futtatható, ezt korlátként kell rögzíteni, és a mintaszintű eloszlások nem helyettesíthetik a független újratanítások közötti varianciát.

## Futási idő és erőforrásigény mérése

A jelenlegi eval-monitor az inferencia mellett a küszöbkeresést, pontozást és opcionális vizualizációt is körülveszi. Az ott tárolt szakaszidő nem tiszta forward-idő. A következő mérési előírások a végleges erőforrás-benchmark követelményei, nem valamennyi már meglévő napló garantált tulajdonságai.

Az időméréseket azonos hardveren, azonos device policy mellett és dokumentált warm-up után kell végrehajtani. Külön mérendő a modell forward ideje, a decoder és postprocessing ideje, valamint a teljes feldolgozási út. A throughput patch/sec vagy image/sec formában, a teljes feldolgozási idő pedig datasetenként közölhető. Egyértelműen jelezni kell, hogy az adott mérés tartalmazza-e a fájl-I/O-t, a preprocessinget és az exportot.

A memóriaeredményeknél legalább a maximális GPU VRAM mérendő; lehetőség szerint a rendszer RAM-használata is rögzítendő. A batchméretet, az inputméretet, a numerikus pontosságot és a mérés közben futó más folyamatokat dokumentálni kell, mert ezek közvetlenül befolyásolják a sebességet és a memóriaigényt.

## Statisztikai kiértékelés

A fő metrikákat nemcsak összesített átlagként, hanem eloszlással és indokolt esetben konfidenciaintervallummal kell bemutatni. Azonos mintákon futtatott modellek páros összehasonlítása indokolt, de az átfedő kivágások nem független megfigyelések. A mintavétel és az esetleges bootstrap egysége az eredeti kép vagy a rendelkezésre álló magasabb csoportszint legyen. Az objektumok és kivágások száma nem helyettesíti a független betegek számát. A statisztikai próba feltételeit és több összehasonlítás esetén a hibavalószínűség kezelését előre kell rögzíteni.

A p-érték mellett a hatásméretet és a gyakorlati jelentőséget is értelmezni kell. Egy kis, statisztikailag kimutatható pontosságkülönbség nem feltétlenül indokol nagyobb memória- vagy időigényt, míg egy mérsékelten gyengébb modell megfelelő választás lehet szigorú késleltetési korlát mellett.

## A kísérletek reprodukálhatósága

Minden publikált eredményhez meg kell őrizni a benchmark presetet, a tényleges futási konfigurációt, a dataset manifestet, a checkpointot, az összesített eredményt és a futásazonosítót. A provenance része a projekt Git commitja, az upstream repository és commit vagy release, a random seed, a hardver, valamint a fő függőségek verziója. A teszteredmény csak akkor tekinthető érvényesnek, ha a hozzá tartozó kiválasztási és threshold-paraméterek az eval fázisból származnak.

## Feladatspecifikus release-kiválasztás

A végső profilok kiválasztása követelményszerződéssel kezdődik. Ebben szerepel a célfeladat, a szükséges szemantikus, instance- vagy osztálykimenet, a céladatok köre, a késleltetési és memóriafeltétel, valamint a kizárási kritérium. A feltételeknek megfelelő jelölteket a releváns benchmarkdimenziók mentén, Pareto-szemléletben kell összevetni.

A kiválasztott profilhoz hozzá kell rendelni a checkpointot, a preprocessinget, a decodert, a postprocessinget, a thresholdokat, a tilingbeállítást, a támogató runokat és az ismert korlátokat. Nem szükséges minden tervezett profilcsaládot megtartani: release csak akkor készül, ha a profil különálló felhasználási igényt képvisel és elegendő validációs evidencia áll rendelkezésre.

## Eredménytáblák helyei

- [KITÖLTENDŐ] Datasetenkénti szemantikus eredmények.
- [KITÖLTENDŐ] Datasetenkénti instance-eredmények.
- [KITÖLTENDŐ] Erőforrás- és futásidőeredmények.
- [KITÖLTENDŐ] Cross-dataset eredmények.
- [KITÖLTENDŐ] Ablation eredmények.
- [KITÖLTENDŐ] Feladatprofilonkénti döntési táblák.

## Kapcsolódó belső források

- [Benchmark contract](../research/benchmark_contract.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
