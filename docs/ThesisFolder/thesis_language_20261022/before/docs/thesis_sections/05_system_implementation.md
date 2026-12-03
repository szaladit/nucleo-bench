# A rendszer megvalósítása

> Készültség: Első kidolgozott változat

> Forrásállapot: 2026. október 21-én felülvizsgált Markdown-kézirat; külön felhasználói kérés alapján a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

A NucleoBench Python és PyTorch alapú, lokálisan futtatható alkalmazás. A megvalósítás különválasztja az adathalmazok kezelését, a preprocessinget, a modell- és tanítási logikát, a dekódolást, az utófeldolgozást, az értékelést és az exportot. A parancssori és a Qt/QML-alapú grafikus felület ugyanazokra az alkalmazási esetekre és pipeline-komponensekre épül, így a felület megváltoztatása nem módosítja a benchmark alapvető számítási útvonalát.

## Fejlesztési és futtatási környezet

A projekt elsődleges futtatási környezete Windows operációs rendszer, elkülönített Python virtuális környezettel. A neurális hálózatok implementációját és tanítását a PyTorch biztosítja, a GPU-gyorsítás CUDA-kompatibilis eszközön használható. A grafikus felület QML-nézetekből és Python backend controllerekből áll. A végleges dolgozatban a reprodukálhatóság érdekében rögzíteni kell a Python-, PyTorch- és CUDA-verziót, a használt GPU-t, valamint a fő függőségek verzióját.

A közös környezet használatának oka, hogy ugyanaz az adatbetöltés, mérési implementáció és artifactkezelés legyen alkalmazható minden összehasonlított modellre. A hivatalos modellek upstream környezete és repository-ja továbbra is referenciaforrás; a teljes natív pipeline-ok izolált reprodukciója nem része a jelenlegi kötelező implementációs szintnek.

## Adatbetöltés és adatelőkészítés

A `datasets` csomag adathalmaz-specifikus parser modulokat tartalmaz a CoNSeP, CPM17, PanNuke, MoNuSAC, MoNuSeg, NuInsSeg és Lizard adatokhoz. A parser réteg feladata, hogy az eltérő fájlstruktúrákból egységes mintareprezentációt állítson elő. A betöltési folyamat megőrzi a bináris maszk mellett az instance-azonosítókat és — ahol rendelkezésre állnak — az osztályinformációkat is.

A splitképzést külön komponens végzi. Az official stratégia a rendelkezésre álló natív teszt- vagy foldszerepeket használja, a generated stratégia pedig csoportszintű, determinisztikus 70/15/15 felosztást készít. A preprocesselt adatokhoz manifest tartozik, amely alapján ellenőrizhető, hogy a forrásfájlok, a split, a tiling és a preprocessing konfigurációja megfelel-e a kért futásnak. Ez teszi lehetővé a cache biztonságos újrafelhasználását.

## Előfeldolgozási modulok

A preprocessing pipeline a képeket és annotációikat egymáshoz illesztett geometriai transzformációval képkivágásokra bontja. A konfiguráció a bemeneti méret mellett a kimeneti geometriát, az eltolást és a képszéli kiegészítést is rögzíti. A jelenlegi offline augmentáció a train szerephez előre mentett, konfigurált tükrözéseket és forgatásokat adhat. Ez nem azonos tanítás közbeni véletlen színaugmentációval, és nem igazolja az irodalmi fejezetben tárgyalt összes előfeldolgozási eljárás implementáltságát.

A modellfüggő bemeneti normalizációt és alakítást input adapter kezeli. Ez azért szükséges, mert az eltérő modellek nem feltétlenül ugyanazt a csatornasorrendet, skálázást vagy térbeli méretet várják. A fizikai skála egységes kezelése jelenleg dokumentálandó korlát: az azonos pixelméretű patch különböző adathalmazokon eltérő szöveti területet fedhet le.

## A modellek integrációja

A modelleket a `models/model_factory.py` regisztere azonosítja. A `ModelDefinition` nemcsak a modell konstruktorát, hanem a decodert, a target buildert, a loss megnevezését és a konfigurálható paramétereket is összeköti. A közös futtatási útvonalon mind a hat kiválasztott modellcsalád — a bináris U-Net, a Distance-map U-Net, a StarDist, a HoVer-Net, a Cellpose és a CellViT — PyTorch-implementációja elérhető. A HoVer-Net integráció megőrzi az official NP/HV ágakat, a natív kimeneti geometriát, a target- és lossfelépítést, valamint a Sobel- és watershed-alapú instance-rekonstrukciót. A Cellpose v3-integráció a klasszikus CPnet architektúrát, a cell probability és Y/X flow kimeneteket, a diffúziós targeteket, a modellnatív veszteséget és a dynamics-alapú instance-rekonstrukciót kapcsolja a közös rendszerhez. A CellViT-integráció ViT-256 encodert, négy transzformer skip-szintet, közös dekódert, bináris-, HV-, sejtmag-típus- és szövettípus-fejet tartalmaz. A preprocessing megőrzi a PanNuke sejtmag-típusmaszkjait, ezért a type loss ezen az adathalmazon bekapcsolható; a több adathalmazra kiterjedő közös profil bináris+HV marad, a tissue loss pedig még mintaszintű szövettípus-címkét igényel.

A U-Net egycsatornás szemantikus logitot ad, amelyből küszöbölés után bináris maszk, connected components eljárással pedig egyszerű instance-maszk képezhető. A Distance-map U-Net a szemantikus ág mellett távolságtérképet tanul; a két kimenetet watershed-alapú rekonstrukció használja az érintkező objektumok szétválasztásához. A StarDist objektumvalószínűséget és sugárirányú távolságokat becsül, majd polygonrekonstrukcióval és non-maximum suppressionnel állít elő instance-okat.

## Tanítási és inferenciafolyamat

A tanítási pipeline dataloaderből kapja a képeket, a szemantikus maszkokat és szükség esetén az instance-annotációkat. A targetképzés és a loss a modelldefinícióhoz igazodik: a szemantikus baseline és a többkimenetű instance-orientált modellek ezért nem ugyanazt a veszteségfüggvényt használják. A trainer végrehajtja a forward és backward lépést, az optimalizálást és a checkpoint mentését. A futás előtt a CUDA preflight a várható memóriaigényhez kapcsolódó hibák korai felismerését támogatja.

Az eval folyamat dekódolja a modell kimenetét, majd a validációs halmazon véges, adaptív kereséssel választ valószínűségi küszöböt az átlagos Dice alapján. A normál futási út nem végez automatikus NMS-, marker- vagy PQ-optimalizálást. A test use case rögzített küszöböt követel meg, és nem végez új hangolást. A prediction use case annotáció nélküli képeket dolgoz fel a kiválasztott futás mentett dekódolási és utófeldolgozási beállításaival.

A tanítás jelenleg a konfigurált epochsorozat végén ment checkpointot. Validáció alapján kiválasztott legjobb epochot ez a működés nem biztosít. Az annotáció nélküli inferencia képes a képkivágások kimenetét a forráskép méretére összeilleszteni; az adathalmaz-alapú értékelés ettől külön útvonal, amely a betöltött mintákat pontozza. Előfeldolgozott kivágásadathalmaz esetén ezért a jelenlegi eredmény kivágásszintű.

## Utófeldolgozás

Az utófeldolgozás modellfüggő stratégiát használ. A bináris U-Net eredményéből connected components készíthet instance-azonosítókat. A Distance-map U-Net esetében a szemantikus előtér és a tanult távolságtérkép watershed markerképzéshez használható. A StarDist decoder a sugárkimenetekből polygonjelölteket épít, majd polygonalapú NMS szűri az átfedő jelölteket. A HoVer-Net a nukleáris előtér mellett tanult horizontális és vertikális térképek Sobel-válaszából képez elválasztó határt és watershed-markereket.

A küszöbök és rekonstrukciós paraméterek a futás konfigurációjához tartoznak. Ugyanazokat az értékeket kell alkalmazni az eval után a testen, az annotáció nélküli predikcióban és a release-ben. A Cellpose ezért saját, módszerspecifikus postprocesszort használ: a prediktált vektormező mentén mozgatja az előtérpixeleket, a konvergenciapontokból instance-okat képez, majd méret- és flow-konzisztencia alapján szűr.

## Konfiguráció- és kísérletkezelés

A konfigurációs réteg elkülöníti a felhasználó által módosítható beállításokat, a rendszer által meghatározott kód- és kompatibilitási adatokat, valamint a verziózott benchmark preseteket. A preset egy ellenőrzött kiindulási konfigurációt ad egy modellintegrációhoz, de a tényleges futás mentett konfigurációja marad az eredmény elsődleges leírása.

A grafikus felület a modellregiszterből és a konfigurációs sémából származó értékeket jeleníti meg. A train/eval feladatok sorba állíthatók, a futások pedig egyedi azonosítót kapnak. A központi konfiguráció mellett a támogatott parancssori felülírások megmaradnak, így az automatizált és interaktív használat ugyanarra a backend szerződésre épülhet.

## Naplózás és eredménymentés

Egy futás artifactjai között szerepelhet a mentett konfiguráció, a checkpoint, a dataset manifest pillanatképe, a tanítási és értékelési metrika-CSV, az összesített `summary.json`, valamint a vizuális minták és diagramok. Az értékelési összegzés a rendelkezésre álló szemantikus és instance-metrikákat egyaránt kezeli. Az összehasonlító nézet a metrikák mellett a futások lényeges konfigurációs eltéréseit is megjeleníti.

Az inference export maszkokat, köztes eredményeket, overlayeket és metaadatot állíthat elő. A jelenlegi release-folyamatot a feladatspecifikus profilokhoz úgy kell továbbfejleszteni, hogy a modellfájl mellett a célfeladat, a kimeneti szerződés, a szükséges preprocessing és postprocessing, a támogató benchmarkeredmények, a provenance és a korlátok is a csomag részei legyenek.

## Megvalósítás közben felmerült problémák

A különböző modellcsaládok integrációja megmutatta, hogy a neurális hálózat önmagában nem elegendő absztrakciós egység. A szemantikus maszkkal tanítható U-Nethez képest a StarDist instance-annotációból előállított sugártargetet, összetett veszteséget, több nyers kimenetet és saját polygondekódolást igényel. Emiatt a modellregisztert és a pipeline-határokat ki kellett terjeszteni a teljes modellfüggő útvonal leírására.

További probléma az eval, test és prediction korábbi összemosódásának kockázata. A kialakított use case-határok szerint a validáció választ konfigurációt, a test csak rögzített beállítást mér, a prediction pedig a kiválasztott futás beállításait örökli. Az instance-metrikák bevezetése szintén szükségessé tette az egységes matching- és artifact-szerződést. A hat modellcsalád referenciaillesztett útvonala elkészült; a fennmaradó fő feladat az official checkpointhoz vagy illesztett tréninghez viszonyított reprodukciós validáció, a CellViT mintaszintű tissue-label adatszerződésének bővítése, a fizikai skála következetes kezelése, valamint az eredeti képszintű vagy WSI-szintű rekonstrukció megerősítése.

## Kapcsolódó belső források

- [Pipeline-architektúra](../arch/pipeline_architecture.md)
- [Training](../arch/training.md)
- [Evaluation](../arch/evaluation.md)
- [Inference és release](../arch/inference.md)
- [Postprocessing](../arch/postprocessing.md)
