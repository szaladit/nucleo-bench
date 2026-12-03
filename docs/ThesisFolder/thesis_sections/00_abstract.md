# Absztrakt

> Készültség: Első kidolgozott változat; a végleges eredményekre vár

> Forrásállapot: 2026. október 22-én nyelvileg egységesített kézirat; a javítások a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

## Magyar absztrakt

A diplomamunka célja H&E-festett digitalizált patológiai képeken alkalmazható sejtmag-szegmentációs módszerek kontrollált vizsgálata, valamint egy moduláris képfeldolgozó és összehasonlító mérőrendszer megtervezése és megvalósítása. A létrehozott NucleoBench közös PyTorch-alapú környezetben kezeli az adatelőkészítést, a modellek tanítását, az előrejelzést, az utófeldolgozást, az értékelést és a kísérletek megismétlését támogató eredményállományokat. A rendszer célja nem egyetlen univerzálisan legjobb modell kijelölése, hanem az eltérő szegmentációs paradigmák pontossági, robusztussági és számítási kompromisszumainak feltárása.

A vizsgálat U-Net, Distance-map U-Net, StarDist, HoVer-Net, Cellpose és CellViT modellcsaládokra terjed ki. A modellek egységes adat- és mérési protokoll mellett futnak, miközben megmaradnak a módszert meghatározó tanítási célértékek, veszteségfüggvények, kimeneti reprezentációk és objektumrekonstrukciós eljárások. A kiértékelés szemantikus és példányszintű mérőszámokat, valamint erőforrás-használati mutatókat használ. Az összehasonlító vizsgálat eredményei alapján több, konkrét feladathoz és erőforrás-követelményhez kötött feldolgozási és kiadási profil választható ki.

[KITÖLTENDŐ A VÉGSŐ MÉRÉSEK UTÁN: a legfontosabb számszerű eredmények, a kiválasztott profilok és a fő mérnöki következtetés.]

## Angol absztrakt

This thesis investigates nuclei-segmentation methods for digitized H&E-stained pathology images under a controlled experimental protocol and presents the design and implementation of a modular image-processing and benchmarking system. NucleoBench provides a shared PyTorch-based environment for data preparation, model training, inference, postprocessing, evaluation, and reproducible experiment artifacts. Its purpose is not to identify one universally best model, but to expose the accuracy, robustness, and computational trade-offs of different segmentation paradigms.

The study covers the U-Net, distance-map U-Net, StarDist, HoVer-Net, Cellpose, and CellViT model families. They are evaluated with shared data and measurement rules while retaining model-defining targets, losses, output representations, and instance-reconstruction methods. The evaluation includes semantic, instance-level, and resource metrics. Based on the benchmark evidence, multiple pipeline and release profiles can be selected for explicit task and resource requirements.

[TO BE COMPLETED AFTER THE FINAL EXPERIMENTS: key numerical results, selected profiles, and the main engineering conclusion.]

## Véglegesítési ellenőrzőlista

- Terjedelem és forma megfelel az egyetemi sablonnak.
- Tartalmaz konkrét módszert, adatokat, eredményeket és következtetést.
- Nem állít hivatalos reprodukciót a `reference_aligned` integrációkról.
- A magyar és angol változat tartalmilag megegyezik.
- Nem tartalmaz hivatkozást vagy még feloldatlan munkajelölést.
