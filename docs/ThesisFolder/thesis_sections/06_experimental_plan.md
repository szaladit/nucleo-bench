# Kísérleti terv és tesztelési módszertan

> Készültség: Első kidolgozott változat; az eredménytáblák a végleges futásokra várnak

> Forrásállapot: 2026. október 22-én nyelvileg egységesített kézirat; a javítások a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

A kísérleti terv célja, hogy az eltérő sejtmag-szegmentációs eljárások összehasonlítása ne különböző publikációkból átvett számértékek, hanem közös adatokon, közös metrikaimplementációval és dokumentált futtatási feltételek mellett történjen. A vizsgálat három szintet különít el: a referenciaillesztett modellek fő összehasonlítását, az egyes komponensek ellenőrzött komponensvizsgálatát és az összehasonlító mérési eredményekből levezetett feladatspecifikus feldolgozási és kiadási profilok kiválasztását.

## A felhasznált adathalmazok

A tervezett összehasonlításba bevont adathalmazok köre a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, NuInsSeg és Lizard adathalmazokból áll. Ezek eltérő szövettípusokat, képméreteket, annotációs formátumokat és részben eltérő sejtmag-osztályozási taxonómiákat képviselnek. Az összehasonlítás előtt minden adathalmazhoz leltár készül, amely rögzíti a képek számát, a szövettípusokat, az annotáció jellegét, az eredeti adatfelosztást, a pixelméretet vagy MPP-t, a képdimenziókat, az elérési és licencfeltételeket, valamint a példányszintű és osztályinformáció formátumát.

Nem minden kísérletnek kell minden adathalmazt használnia. A fő táblákban pontosan meg kell adni, hogy egy modell mely adathalmazon, mely annotációs formában és mely adatfelosztási stratégiával futott. Az osztályinformációt is figyelembe vevő értékelés csak kompatibilis annotációval rendelkező adathalmazokra terjedhet ki.

## Tanító-, validációs és teszthalmazok kialakítása

A hivatalos adatfelosztási stratégia megőrzi az adathalmaz eredeti tesztszerepét vagy adatrészeinek szerepét, ahol ezek értelmezhetők. A PanNuke fold1, fold2 és fold3 részei rendre tanítási, validációs és tesztszerepet kapnak. A CoNSeP és CPM17 eredeti tesztmappája továbbra is teszthalmaz marad, az eredeti tanítóanyag pedig determinisztikusan tanítási és validációs részre oszlik. Eredeti adatrészek szerepei hiányában csoportszintű generált felosztás alkalmazandó.

A generált felosztási stratégia a rendelkezésre álló mintákat újraegyesíti, majd rögzített, 42-es adatfelosztási kezdőértékkel névlegesen 70/15/15 arányú tanítási, validációs és teszthalmazt készít. A csoportazonosítók nem fedhetnek át a szerepek között. A szeparáció betegszintű függetlenséget csak akkor biztosíthat, ha az adatértelmező ilyen azonosítót kap; egy forráskép-azonosító ennél gyengébb feltétel. A csoportok egyben tartása miatt a tényleges mintaarány eltérhet a névleges aránytól. A validációs adatok a konfiguráció kiválasztását szolgálják, a teszt pedig a rögzített konfiguráció végső mérését.

A 42-es adatfelosztási kezdőérték nem a tanítás teljes véletlenszerűségét rögzíti. A tanítási ismétlésekhez külön kell dokumentálni az inicializálást, a mintasorrendet és a háttérrendszer beállításait. A jelenlegi tanítókomponens a beállított tanítási ciklussorozat végén ment; validációs legjobb modellállapot kiválasztásához további megvalósítás szükséges. A végső kísérletsorozat előtt a modellállapot-mentési szabályt, az előtanítást és a tanítási költségkeretet is rögzíteni kell.

## Alapeljárások

A célkészlet hat eltérő modellcsaládot tartalmaz. A U-Net egyszerű szemantikus konvolúciós viszonyítási modell. A Distance-map U-Net szemantikus maszkot és tanult geometriai információt kapcsol össze vízválasztó eljárással végzett rekonstrukcióval. A StarDist csillagkonvex sokszög-reprezentációt, a HoVer-Net horizontális és vertikális térképeket, a Cellpose tanult vektormezőt, a CellViT pedig transzformer-alapú példányszintű és típuskimenetet használ.

A közös PyTorch-útvonalon mind a hat kiválasztott modellcsalád elérhető. A StarDist, a HoVer-Net, a Cellpose és a CellViT első változata referenciaillesztett; a fő összehasonlító vizsgálat előtt ellenőrzött a tanítási célértékekre, a veszteségfüggvényre, a geometriára és az előrejelzésre kiterjedő teszteket, valamint lehetőség szerint hivatalos mentett modellállapottal vagy illesztett tanítással végzett referencia-ellenőrzést igényelnek. A CellViT több adathalmazra alkalmazható közös összehasonlító vizsgálati profilja bináris sejtmag- és HV-tanítási célértékeket használ. Külön PanNuke-kísérletben az előfeldolgozás által megőrzött sejtmag-típusmaszkokkal a sejtmag-típust becslő kimeneti ág is tanítható; a szövettípust becslő kimeneti ághoz még mintaszintű szövettípus-címkék átvezetése szükséges. Minden futás referenciahűségi besorolást kap: a projekten belüli viszonyítási alap `internal_baseline`, az eredeti módszerhez igazított port `reference_aligned`, az eredeti környezetben végzett teljes reprodukció pedig csak külön, erre irányuló validáció után állítható.

## A fő összehasonlító kísérletek

A végleges mérési egységet külön kell kijelölni. A jelenlegi értékelő a betöltött minták metrikáit átlagolja; kivágásadathalmaz esetén ez kivágásszintű mérés, nem összeillesztett teljesképes eredmény. A TP/FP/FN átlagai sem összegzett objektumszámok. Teljesképes mérés csak külön igazolt rekonstrukciós és referenciához illesztési útvonallal közölhető.

Az első kísérleti szint az egyes modellek szemantikus és példányszintű teljesítményét méri a tanításival azonos adattartományban, azonos adathalmazokkal és adatfelosztási szabályokkal. A szemantikus összevetés Dice és IoU metrikákat, a példányszintű összevetés AJI, PQ, SQ, DQ, TP, FP és FN értékeket tartalmaz. Példányszintű modell esetén külön eredményként kell kezelni a modell saját szemantikus ágát és a végső példánymaszkból származtatott bináris maszkot.

A pontossági méréshez a hálózat előrecsatolásának, a dekódolásnak, az utófeldolgozásnak és a teljes feldolgozásnak az ideje, maximális GPU-memóriaigény, paraméterszám és modellméret társul. A cél nem egyetlen összesített rangsor, hanem annak meghatározása, hogy mely modellek alkotnak Pareto-határt a pontosság, a robusztusság és az erőforrásigény különböző kombinációiban.

## Komponensvizsgálatok

Komponensvizsgálat csak előre megfogalmazott kérdéshez kapcsolódhat, és egyszerre egy tényezőt változtathat. Lehetséges vizsgálat a nyers RGB és a festési színnormalizálás összevetése, az adatbővítés alkalmazása vagy elhagyása, a küszöbérték- és utófeldolgozási beállítások hatása, a képkivágások méretének vagy átfedésének módosítása, valamint a kompatibilis veszteségfüggvény-változatok összehasonlítása. Külön vizsgálható az is, hogy egy modell saját szemantikus ága és az objektumrekonstrukcióból képzett szemantikus maszk között milyen eltérés jelenik meg.

A komponensvizsgálat eredménye nem általánosítható automatikusan más modellcsaládra. Ha például egy normalizációs eljárás javítja az egyik U-Net-változat eredményét, abból nem következik, hogy ugyanaz a StarDist vagy CellViT esetében is előnyös. Emiatt az eredményt mindig az adott modell, adathalmaz és futási konfiguráció mellett kell közölni.

## Robusztussági vizsgálatok

A robusztusság elsődleges vizsgálata az adathalmazok közötti értékelés: egy adathalmazon tanított vagy kiválasztott konfigurációt változatlanul kell másik adathalmazon futtatni. Ez a festési, szövettípusbeli és annotációs különbségekkel szembeni érzékenységet mutatja. Amennyiben az adatok lehetővé teszik, a hibák sejtsűrűség, objektumméret, szövettípus vagy képminőség szerint is rétegezhetők.

Több véletlen kezdőértékkel végzett tanítás a tanítási variancia becslésére szolgál, de a végleges kezdőértékek száma a rendelkezésre álló számítási kerettől függ. Ha csak egy kezdőértékkel végezhető tanítás, ezt korlátként kell rögzíteni, és a mintaszintű eloszlások nem helyettesíthetik a független újratanítások közötti varianciát.

## Futási idő és erőforrásigény mérése

A jelenlegi validációs erőforrás-figyelő az előrejelzés mellett a küszöbkeresést, pontozást és opcionális vizualizációt is körülveszi. Az ott tárolt szakaszidő nem tiszta előrecsatolási idő. A következő mérési előírások a végleges erőforrás-összehasonlító vizsgálat követelményei, nem valamennyi már meglévő napló garantált tulajdonságai.

Az időméréseket azonos hardveren, azonos számítási eszközválasztási szabály mellett és dokumentált bemelegítés után kell végrehajtani. Külön mérendő a modell előrecsatolási ideje, a dekódoló és utófeldolgozás ideje, valamint a teljes feldolgozási út. A feldolgozási sebesség képkivágás/másodperc vagy kép/másodperc formában, a teljes feldolgozási idő pedig adathalmazonként közölhető. Egyértelműen jelezni kell, hogy az adott mérés tartalmazza-e a fájlok olvasását és írását, az előfeldolgozást és az exportot.

A memóriaeredményeknél legalább a maximális GPU VRAM mérendő; lehetőség szerint a rendszer RAM-használata is rögzítendő. A kötegméretet, a bemeneti méretet, a numerikus pontosságot és a mérés közben futó más folyamatokat dokumentálni kell, mert ezek közvetlenül befolyásolják a sebességet és a memóriaigényt.

## Statisztikai kiértékelés

A fő metrikákat nemcsak összesített átlagként, hanem eloszlással és indokolt esetben konfidenciaintervallummal kell bemutatni. Azonos mintákon futtatott modellek páros összehasonlítása indokolt, de az átfedő kivágások nem független megfigyelések. A mintavétel és az esetleges bootstrap egysége az eredeti kép vagy a rendelkezésre álló magasabb csoportszint legyen. Az objektumok és kivágások száma nem helyettesíti a független betegek számát. A statisztikai próba feltételeit és több összehasonlítás esetén a hibavalószínűség kezelését előre kell rögzíteni.

A p-érték mellett a hatásméretet és a gyakorlati jelentőséget is értelmezni kell. Egy kis, statisztikailag kimutatható pontosságkülönbség nem feltétlenül indokol nagyobb memória- vagy időigényt, míg egy mérsékelten gyengébb modell megfelelő választás lehet szigorú késleltetési korlát mellett.

## A kísérletek reprodukálhatósága

Minden publikált eredményhez meg kell őrizni az összehasonlító vizsgálathoz előre összeállított konfigurációt, a tényleges futási konfigurációt, az adathalmaz-leíró állományt, a mentett modellállapotot, az összesített eredményt és a futásazonosítót. Az eredetadatok része a projekt Git-verzióazonosítója, az eredeti forráskódtár, valamint annak verzióazonosítója vagy kiadása, a véletlenszám-generátor kezdőérték, a hardver, valamint a fő függőségek verziója. A teszteredmény csak akkor tekinthető érvényesnek, ha a hozzá tartozó kiválasztási és küszöbparaméterek a validációs szakaszból származnak.

## Feladatspecifikus kiadási változat kiválasztása

A végső profilok kiválasztása követelményszerződéssel kezdődik. Ebben szerepel a célfeladat, a szükséges szemantikus, példányszintű vagy osztálykimenet, a céladatok köre, a késleltetési és memóriafeltétel, valamint a kizárási kritérium. A feltételeknek megfelelő jelölteket a releváns összehasonlítási szempontok mentén, Pareto-szemléletben kell összevetni.

A kiválasztott profilhoz hozzá kell rendelni a mentett modellállapotot, az előfeldolgozást, a dekódolót, az utófeldolgozást, a küszöbértékeket, a képfelosztási beállítást, a támogató futásokat és az ismert korlátokat. Nem szükséges minden tervezett profilcsaládot megtartani: kiadási csomag csak akkor készül, ha a profil különálló felhasználási igényt képvisel és elegendő validációs bizonyíték áll rendelkezésre.

## Eredménytáblák helyei

- [KITÖLTENDŐ] Adathalmazonkénti szemantikus eredmények.
- [KITÖLTENDŐ] Adathalmazonkénti példányszintű eredmények.
- [KITÖLTENDŐ] Erőforrás- és futásidőeredmények.
- [KITÖLTENDŐ] Adathalmazok közötti eredmények.
- [KITÖLTENDŐ] Komponensvizsgálati eredmények.
- [KITÖLTENDŐ] Feladatprofilonkénti döntési táblák.

## Kapcsolódó belső források

- [Összehasonlítási szabályzat](../research/benchmark_contract.md)
- [Feladatspecifikus profilokról szóló döntés](../decisions/0003-task-specific-pipeline-profiles.md)
