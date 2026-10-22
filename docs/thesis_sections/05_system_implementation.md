# A rendszer megvalósítása

> Készültség: Első kidolgozott változat

> Forrásállapot: 2026. október 22-én nyelvileg egységesített kézirat; a javítások a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

A NucleoBench Python és PyTorch alapú, lokálisan futtatható alkalmazás. A megvalósítás különválasztja az adathalmazok kezelését, az előfeldolgozást, a modell- és tanítási logikát, a dekódolást, az utófeldolgozást, az értékelést és az exportot. A parancssori és a Qt/QML-alapú grafikus felület ugyanazokra az alkalmazási esetekre és feldolgozási komponensekre épül, így a felület megváltoztatása nem módosítja az összehasonlító vizsgálat alapvető számítási útvonalát.

## Fejlesztési és futtatási környezet

A projekt elsődleges futtatási környezete Windows operációs rendszer, elkülönített Python virtuális környezettel. A neurális hálózatok implementációját és tanítását a PyTorch biztosítja, a GPU-gyorsítás CUDA-kompatibilis eszközön használható. A grafikus felület QML-nézetekből és a háttérrendszer Python-vezérlőiből áll. A végleges dolgozatban a reprodukálhatóság érdekében rögzíteni kell a Python-, PyTorch- és CUDA-verziót, a használt GPU-t, valamint a fő függőségek verzióját.

A közös környezet használatának oka, hogy ugyanaz az adatbetöltés, mérési implementáció és eredményállományok kezelése legyen alkalmazható minden összehasonlított modellre. A hivatalos modellek eredeti futtatókörnyezete és forráskódtára továbbra is referenciaforrás; az eredeti feldolgozási láncok teljes izolált reprodukciója nem része a jelenlegi kötelező implementációs szintnek.

## Adatbetöltés és adatelőkészítés

A `datasets` csomag adathalmaz-specifikus adatértelmező modulokat tartalmaz a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, NuInsSeg és Lizard adatokhoz. Az adatértelmező réteg feladata, hogy az eltérő fájlstruktúrákból egységes mintareprezentációt állítson elő. A betöltési folyamat megőrzi a bináris maszk mellett az objektumazonosítókat és — ahol rendelkezésre állnak — az osztályinformációkat is.

Az adatfelosztást külön komponens végzi. A hivatalos stratégia a rendelkezésre álló natív tesztszerepét vagy adatrészeinek szerepét használja, a generált felosztási stratégia pedig csoportszintű, determinisztikus 70/15/15 felosztást készít. Az előfeldolgozott adatokhoz leíró állomány tartozik, amely alapján ellenőrizhető, hogy a forrásfájlok, az adatfelosztás, a képfelosztás és az előfeldolgozás konfigurációja megfelel-e a kért futásnak. Ez teszi lehetővé a gyorsítótár biztonságos újrafelhasználását.

## Előfeldolgozási modulok

Az előfeldolgozási folyamat a képeket és annotációikat egymáshoz illesztett geometriai transzformációval képkivágásokra bontja. A konfiguráció a bemeneti méret mellett a kimeneti geometriát, az eltolást és a képszéli kiegészítést is rögzíti. A jelenlegi előre elkészített adatbővítés a tanítási szerephez előre mentett, konfigurált tükrözéseket és forgatásokat adhat. Ez nem azonos tanítás közbeni véletlen színbeli adatbővítéssel, és nem igazolja az irodalmi fejezetben tárgyalt összes előfeldolgozási eljárás implementáltságát.

A modellfüggő bemeneti normalizációt és alakítást bemeneti illesztő kezeli. Ez azért szükséges, mert az eltérő modellek nem feltétlenül ugyanazt a csatornasorrendet, skálázást vagy térbeli méretet várják. A fizikai skála egységes kezelése jelenleg dokumentálandó korlát: az azonos pixelméretű képkivágás különböző adathalmazokon eltérő szöveti területet fedhet le.

## A modellek integrációja

A modelleket a `models/model_factory.py` regisztere azonosítja. A `ModelDefinition` nemcsak a modell konstruktorát, hanem a dekódolót, a tanítási célértékeket előállító komponenst, a veszteségfüggvény megnevezését és a konfigurálható paramétereket is összeköti. A közös futtatási útvonalon mind a hat kiválasztott modellcsalád — a bináris U-Net, a Distance-map U-Net, a StarDist, a HoVer-Net, a Cellpose és a CellViT — PyTorch-implementációja elérhető. A HoVer-Net integráció megőrzi a hivatalos NP/HV ágakat, az eredeti kimeneti geometriát, a tanítási célértékek és a veszteségfüggvény felépítését, valamint a Sobel- és a vízválasztó eljárásra épülő objektumrekonstrukciót. A Cellpose v3-integráció a klasszikus CPnet architektúrát, a sejtvalószínűségi és Y/X iránymező kimeneteket, a diffúziós tanítási célértékeket, a modellhez tartozó veszteséget és az iránymezőt követő objektumrekonstrukciót kapcsolja a közös rendszerhez. A CellViT-integráció ViT-256 kódolót, négy transzformer áthidalási szintet, közös dekódolót, bináris-, HV-, sejtmag-típus- és szövettípust becslő kimeneti ágat tartalmaz. Az előfeldolgozás megőrzi a PanNuke sejtmag-típusmaszkjait, ezért a sejtmag-típusokhoz tartozó veszteségfüggvény ezen az adathalmazon bekapcsolható; a több adathalmazra kiterjedő közös profil bináris+HV marad, a szövettípusokhoz tartozó veszteségfüggvény pedig még mintaszintű szövettípus-címkét igényel.

A U-Net egycsatornás szemantikus logitértéket ad, amelyből küszöbölés után bináris maszk, az összefüggő komponensek elkülönítésével pedig egyszerű példánymaszk képezhető. A Distance-map U-Net a szemantikus ág mellett távolságtérképet tanul; a két kimenetet vízválasztó-alapú rekonstrukció használja az érintkező objektumok szétválasztásához. A StarDist objektumvalószínűséget és sugárirányú távolságokat becsül, majd sokszögrekonstrukcióval és átfedő objektumjelöltek szűrésével állít elő egyedi objektumokat.

## Tanítási és előrejelzési folyamat

A tanítási feldolgozási lánc adatbetöltőből kapja a képeket, a szemantikus maszkokat és szükség esetén az objektumonkénti annotációkat. A tanítási célértékek előállítása és a veszteségfüggvény a modelldefinícióhoz igazodik: a szemantikus viszonyítási alap és az egyedi objektumok elkülönítésére épülő, többkimenetű modellek ezért nem ugyanazt a veszteségfüggvényt használják. A tanítókomponens végrehajtja az előrecsatolási és hibavisszaterjesztési lépést, az optimalizálást és a modellállapot mentését. A futás előtt az előzetes CUDA-memóriaellenőrzés a várható memóriaigényhez kapcsolódó hibák korai felismerését támogatja.

A validációs folyamat dekódolja a modell kimenetét, majd a validációs halmazon véges, adaptív kereséssel választ valószínűségi küszöböt az átlagos Dice alapján. A normál futási út nem végez automatikus NMS-, jelölőrégió- vagy PQ-optimalizálást. A tesztelési alkalmazási eset rögzített küszöböt követel meg, és nem végez új hangolást. Az előrejelzési alkalmazási eset annotáció nélküli képeket dolgoz fel a kiválasztott futás mentett dekódolási és utófeldolgozási beállításaival.

A tanítás jelenleg a konfigurált tanítási ciklussorozat végén modellállapotot ment. Validáció alapján kiválasztott legjobb tanítási ciklust ez a működés nem biztosít. Az annotáció nélküli előrejelzés képes a képkivágások kimenetét a forráskép méretére összeilleszteni; az adathalmaz-alapú értékelés ettől külön útvonal, amely a betöltött mintákat pontozza. Előfeldolgozott kivágásadathalmaz esetén ezért a jelenlegi eredmény kivágásszintű.

## Utófeldolgozás

Az utófeldolgozás modellfüggő stratégiát használ. A bináris U-Net eredményéből az összefüggő komponensek elemzése hozhat létre objektumazonosítókat. A Distance-map U-Net esetében a szemantikus előtér és a tanult távolságtérkép a vízválasztó eljárás jelölőrégióinak képzésehez használható. A StarDist dekódoló a sugárkimenetekből sokszög alakú jelölteket épít, majd az átfedésük alapján végzett szűrés eltávolítja az átfedő jelölteket. A HoVer-Net a nukleáris előtér mellett tanult horizontális és vertikális térképek Sobel-válaszából képez elválasztó határt és vízválasztó jelölőrégiókat.

A küszöbök és rekonstrukciós paraméterek a futás konfigurációjához tartoznak. Ugyanazokat az értékeket kell alkalmazni a validáció után a teszthalmazon, az annotáció nélküli előrejelzésben és a kiadási csomagban. A Cellpose ezért saját, módszerspecifikus utófeldolgozót használ: a becsült vektormező mentén mozgatja az előtérpixeleket, a konvergenciapontokból egyedi objektumokat képez, majd méret- és iránymező-konzisztencia alapján szűr.

## Konfiguráció- és kísérletkezelés

A konfigurációs réteg elkülöníti a felhasználó által módosítható beállításokat, a rendszer által meghatározott kód- és kompatibilitási adatokat, valamint a verziózott összehasonlító vizsgálatokhoz előre összeállított konfigurációkat. Az előre összeállított konfiguráció egy ellenőrzött kiindulási konfigurációt ad egy modellintegrációhoz, de a tényleges futás mentett konfigurációja marad az eredmény elsődleges leírása.

A grafikus felület a modellregiszterből és a konfigurációs sémából származó értékeket jeleníti meg. A tanítási és validációs feladatok sorba állíthatók, a futások pedig egyedi azonosítót kapnak. A központi konfiguráció mellett a támogatott parancssori felülírások megmaradnak, így az automatizált és interaktív használat ugyanarra a háttérrendszeri szerződésre épülhet.

## Naplózás és eredménymentés

Egy futás eredményállományai között szerepelhet a mentett konfiguráció, a mentett modellállapot, az adathalmaz-leíró állomány pillanatképe, a tanítási és értékelési metrika-CSV, az összesített `summary.json`, valamint a vizuális minták és diagramok. Az értékelési összegzés a rendelkezésre álló szemantikus és példányszintű metrikákat egyaránt kezeli. Az összehasonlító nézet a metrikák mellett a futások lényeges konfigurációs eltéréseit is megjeleníti.

Az előrejelzési eredmények exportja maszkokat, köztes eredményeket, rávetített szemléltető képeket és metaadatot állíthat elő. A jelenlegi kiadási folyamatot a feladatspecifikus profilokhoz úgy kell továbbfejleszteni, hogy a modellfájl mellett a célfeladat, a kimeneti szerződés, a szükséges elő- és utófeldolgozás, a támogató összehasonlító mérési eredmények, az eredetadatok és a korlátok is a csomag részei legyenek.

## Megvalósítás közben felmerült problémák

A különböző modellcsaládok integrációja megmutatta, hogy a neurális hálózat önmagában nem elegendő absztrakciós egység. A szemantikus maszkkal tanítható U-Nethez képest a StarDist objektumonkénti annotációból előállított sugárirányú tanítási célértéket, összetett veszteséget, több nyers kimenetet és saját sokszög-dekódolást igényel. Emiatt a modellregisztert és a feldolgozási lépések határait ki kellett terjeszteni a teljes modellfüggő útvonal leírására.

További probléma a validáció, a teszt és az előrejelzés korábbi összemosódásának kockázata. A kialakított alkalmazási esetek határai szerint a validáció választ konfigurációt, a teszt csak rögzített beállítást mér, az előrejelzés pedig a kiválasztott futás beállításait örökli. A példányszintű metrikák bevezetése szintén szükségessé tette az egységes párosítási és eredményadat-szerződést. A hat modellcsalád referenciaillesztett útvonala elkészült; a fennmaradó fő feladat a hivatalos mentett modellállapothoz vagy illesztett tanításhez viszonyított reprodukciós validáció, a CellViT mintaszintű szövettípus-címke adatszerződésének bővítése, a fizikai skála következetes kezelése, valamint az eredeti képszintű vagy WSI-szintű rekonstrukció megerősítése.

## Kapcsolódó belső források

- [Feldolgozási architektúra](../arch/pipeline_architecture.md)
- [Tanítás](../arch/training.md)
- [Értékelési](../arch/evaluation.md)
- [Előrejelzés és csomagkiadás](../arch/inference.md)
- [Utófeldolgozás](../arch/postprocessing.md)
