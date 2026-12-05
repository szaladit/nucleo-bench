# Tools

Ezek a segedscriptek a kiserletek utolagos elemzesere, ujraertekelesere es riportolasara vannak. A parancsokat a repo gyokerebol erdemes futtatni.

## `run_queue.py`

Cel: az `usr_config.py` aktualis allapotabol teljes konfiguraciopillanatkepeket ment, majd ezek kozul legfeljebb ot pipeline-futast hajt vegre egymas utan. A queue nem modosit epoch-, batch size-, learning rate- vagy mas training budget beallitast.

Allitsd be az elso futast az `usr_config.py` fajlban, majd mentsd el:

```powershell
py tools\run_queue.py --create-template config1
```

Ez az aktualis teljes `CONFIG` szotarat a `generated_files/queues/config/config1.json` fajlba menti. Ezutan allitsd at az `usr_config.py` fajlt, es ments tovabbi pillanatkepeket:

```powershell
py tools\run_queue.py --create-template config2
py tools\run_queue.py --create-template config3
```

A kivalasztott konfiguraciok egyetlen paranccsal, a megadott sorrendben futtathatok:

```powershell
py tools\run_queue.py config1 config2 config3
```

A runok szekvencialisan futnak, es mindegyik pontosan ugyanolyan onallo mappat kap a `generated_files/runs` alatt, mintha manualisan inditottuk volna el. A `generated_files/queues/<queue_id>` mappa csak a konnyu queue-metaadatokat tartalmazza: a kivalasztott teljes konfiguraciokat tartalmazo, befagyasztott `queue.json` futasi tervet es a GUI altal visszatoltheto `status.json` allapotot. Modell, checkpoint vagy metrika nem duplikalodik benne. Alapertelmezetten az elso hiba megallitja a sort, a meg hatralevo runok `skipped` allapotot kapnak.

## `system_check.py`

Cel: egyetlen diagnosztikai futasban elinditja a kornyezet-ellenorzest, majd kilistazza a gep fontos specifikacioit: eszkoznev, gyarto es modell, operacios rendszer, rendszerarchitektura, processzor, logikai processzorok, telepitett RAM, tarhely, valamint a GPU tipusa es VRAM-merete.

Pelda:

```powershell
py tools\system_check.py
```

A Settings oldal System diagnostics funkcioja ugyanezt a toolt hasznalja.

## `setup/setup_environment.py`

Cel: elso futas elott ellenorzi a Python kornyezetet, a fontos fuggosegeket, a PyTorch/CUDA allapotot, a hardverkapacitast es a projekt alapmappait.

Mikor hasznos:
- ha uj gepen huzod le a repot;
- ha gyorsan latni akarod, milyen Python csomagok hianyoznak;
- ha nem akarsz kezzel dependency hibakat vadaszni az elso `main.py` futas kozben.

Pelda:

```powershell
py tools\setup\setup_environment.py
py tools\setup\setup_environment.py --install
```

Megjegyzes: a `--install` csak a `tools/setup/requirements.txt` nem-Torch csomagjait telepiti, es elotte megerositest ker. A PyTorch telepites szandekosan manualis marad, mert CPU/CUDA buildet gep szerint kell valasztani.

## `export_onnx.py`

Mentett futásból ONNX-modellt készít. A GUI **Saved runs** oldalán pontosan egy futást
kijelölve a felső **Export ONNX** gomb indítja az exportablakot. A párbeszédablak a futás
mentett `tile_size` értékét jeleníti meg, például **256 × 256 px**. A méret nem módosítható;
az export mindig ezt örökli. Hiányzó mentett méretnél az export hibát jelez, nem használja
helyette az aktuális felhasználói alapértéket. Az export külön háttérfolyamatban fut,
leállítható, a napló és a kész export mappája elérhető az ablakból.

Függőségek (a megfelelő PyTorch-környezet telepítése után):

```powershell
.\.venv\Scripts\python.exe -m pip install -r tools\setup\requirements-onnx.txt
```

Parancssorból futásazonosító vagy tetszőleges mentett futáskönyvtár használható:

```powershell
.\.venv\Scripts\python.exe tools\export_onnx.py <run_id_vagy_run_mappa>
.\.venv\Scripts\python.exe tools\export_onnx.py <run> --output-dir generated_files\releases\my_onnx
.\.venv\Scripts\python.exe tools\export_onnx.py <run> --verification-image path\to\sample.png
```

Csak `config.json`-t és kompatibilis `checkpoint.pth`-t tartalmazó futás exportálható.
Ez tanítási, teszt- vagy más mentett futás is lehet, ha mindkét állomány rendelkezésre áll.
A mentett súlyok és konfiguráció változatlanok maradnak; nem történik újratanítás.

Alapértelmezett kimenet: `generated_files/exported_runs/<timestamp>_ONNX/`
(például `20261130_213000_ONNX`). Azonos másodpercben készülő új exportnál a
timestamp mikroszekundumos résszel bővül; meglévő exportot nem ír felül.
A gyökérkönyvtárat a `config/sys_config.py` `EXPORTED_RUNS_ROOT` értéke határozza meg.
A `--output-dir` továbbra is egyedi célkönyvtárat ad meg.

A GUI **Exported runs** menüpontja az alapértelmezett könyvtár kész exportjait
listázza, a legújabbakat elöl. Megjeleníti a modellt, a forrásfutást, a bemeneti
alakot és a nyers kimenetek ellenőrzési eredményét. Az export mappája megnyitható,
a beágyazott metaadatok a **Details** ablakban olvashatók. Sikeres export után a lista automatikusan frissül.
A régi, futáskönyvtárak alatti exportok helye változatlan marad.

Az új exportmappában kizárólag **`model.onnx`** található. A súlyok a fájlban vannak,
nem készül külső súlyfájl, JSON vagy README.

A `metadata_props["org.nucleobench.export"]` mező JSON-szövegként tartalmazza a
bemeneti és kimeneti alakokat, adattípusokat, modell-, dekóder- és utófeldolgozási
azonosítókat, a küszöböt, az effektív konfigurációt, a checkpoint-hasht és a numerikus
ellenőrzés eredményét. A használati leírás az ONNX `doc_string` mezőjében található.
Az ONNX Runtime-ban az adatok a `session.get_modelmeta().custom_metadata_map`
térképből olvashatók ki. A `graph_sha256` a szerializált ONNX `GraphProto` hash-e;
a teljes fájl saját hash-e nem kerül önmagába beágyazásra.

A végső fájl beágyazás után ismét szerkezeti és nyerskimeneti ellenőrzésen megy át,
és csak sikeres eredménynél válik kész exporttá. A korábbi többfájlos exportok
továbbra is megjeleníthetők a listában.

A modell batchmérete 1, a csatornaszám és a négyzetes képméret rögzített. Az alapértelmezett
opset 18; `--opset` argumentummal megadható másik, legalább 18-as verzió. Az adott verzió
exportálhatóságát és a fogadó környezet támogatását ellenőrizni kell. A HoVer-Net eredeti és
gyors módja a saját bemeneti geometriáját igényli; a többi modell méretének az előírt
oszthatósági feltételeket kell teljesítenie.

Az ONNX checker és az ONNX Runtime CPU-futtatás minden nyers kimenetet összehasonlít
a PyTorch-kimenettel két determinisztikus szintetikus bemeneten. Alapértelmezett tolerancia:
`rtol=1e-3`, `atol=1e-3`; a `--rtol` és `--atol` argumentumokkal módosítható, az értékek
bekerülnek a jelentésbe. A `--verification-image` egy további, RGB-re alakított és az
exportméretre átméretezett valódi képet ad a numerikus ellenőrzéshez. Ez nem pontosságmérés.
Hiba esetén nem jelenik meg sikeresként a kész export, és meglévő célmappa nem írható felül.

Az ONNX-fájl **nem kész példánymaszkot vagy objektumszámot ad**. A modellfüggő dekódolás,
utófeldolgozás, a nagy képek csempézése és a maszkmentés a fogadó alkalmazás feladata.
Az alap RGB-előfeldolgozás: `float32 / 255`, NCHW elrendezés. A geometria és a szükséges
beállítások a metaadatokban és a konfigurációban szerepelnek. A bemeneti méretet a
mentett futás határozza meg; parancssorból sem írható felül. A numerikus ellenőrzés
nem igazolja a szegmentációs pontosságot, a végső
maszkok azonosságát vagy a klinikai megfelelőséget.

## `export_release.py`

Cel: egy mentett training runbol hordozhato inference release mappat keszit.

Mikor hasznos:
- ha egy betanitott modellt a teljes fejlesztoi repo nelkul akarsz hasznalni;
- ha masik gepre vagy masik szoftver melle akarsz atadhato predikcios csomagot kesziteni;
- ha a checkpoint, a run config es az inference kod egy helyen kell legyen.

Pelda:

```powershell
py tools\export_release.py <run_id_vagy_run_mappa>
py tools\export_release.py <run_id_vagy_run_mappa> --name NucleoBenchV1_20260827_193000
py tools\export_release.py <run_id_vagy_run_mappa> --output-dir generated_files\releases\my_release
```

Kimenet: alapertelmezetten `generated_files/releases/NucleoBenchV1_<timestamp>` alatt:

- `NucleoBench.py`
- `config.json`
- `generated_files/predictions/`
- `nucleo_core/model/checkpoint.pth`
- `nucleo_core/model/config.json`
- `nucleo_core/model/summary.json`, ha elerheto;
- `nucleo_core/model/dataset_manifests.json`, ha elerheto;
- `nucleo_core/usecases/predict.py`
- `nucleo_core/` alatt az inference-hez szukseges kodmappak;
- `requirements.txt`
- `README.md`
- `release_metadata.json`

A release mappabol futtathato pelda:

```powershell
py NucleoBench.py --input path\to\image_or_folder
py NucleoBench.py
```

A masodik parancs a release gyokereben levo `config.json` ertekeit hasznalja.
Ha nincs explicit `--output-dir` vagy `config.json` `output_dir`, akkor a kimenet a release-en beluli `generated_files/predictions/Prediction_<timestamp>` mappaba kerul.

## `reevaluate_run.py`

Cel: egy mar letezo training run checkpointjat ujraertekeli, es uj run mappat hoz letre az aktualis evaluation logikaval.

Mikor hasznos:
- ha uj metrikat vagy uj eval vizualizaciot adtunk a kodhoz;
- ha ugyanazt a modellt mas eval dataseten akarjuk megmerni;
- ha regi runokat akarunk osszehasonlithato formatumra hozni.

Pelda:

```powershell
py tools\reevaluate_run.py <run_id_vagy_run_mappa>
py tools\reevaluate_run.py <run_id_vagy_run_mappa> --eval-dataset consep
```

Kimenet: uj mappa a `generated_files/runs` alatt, benne friss `eval_metrics.csv`, `threshold_search.csv`, `summary.json`, eval visualok, valamint atmasolt checkpoint es training artifactok, ha elerhetok. Ez a tool nem futtat vegso testet.

Megjegyzes: az ujraertekeles mindig az aktualis evaluation es postprocessing kodot hasznalja. Ezert regi checkpointokat is ezzel lehet friss, osszehasonlithato metrika-formatumra hozni.

## Test use case

Cel: egy explicit modon kivalasztott, evalt mar tartalmazo run egyszeri vegso merese az erintetlen test halmazon.

```powershell
py -m usecases.test <run_id_vagy_run_mappa>
```

A tool a forras run checkpointjat, konfiguraciojat es eval soran kivalasztott thresholdjat hasznalja. Szükség esetén előállítja a test preprocessing cache-t, majd új run mappába írja a `test_metrics.csv`, `test_resource_usage.csv`, `test_visuals/` és friss `summary.json` artefaktumokat. A forras run nem modosul.

## `compare_runs.py`

Cel: ket run osszehasonlitasa metrikak, config kulonbsegek, resource hasznalat es mintankenti eval eredmenyek alapjan.

Mikor hasznos:
- baseline vs uj pipeline osszevetesnel;
- peldaul `unet` vs `distancemap_unet`;
- amikor gyorsan latni akarjuk, melyik run javult es hol romlott.

Pelda:

```powershell
py tools\compare_runs.py <baseline_run_id> <candidate_run_id>
py tools\compare_runs.py <baseline_run_id> <candidate_run_id> --print
```

Kimenet: Markdown riport a `generated_files/compared_runs` alatt, hacsak nem adsz meg explicit `--output` utvonalat.

A riport az uj runoknal a vegso `test_metrics.csv` eredmenyeket hasonlitja ossze. Regi runoknal visszamenoleges kompatibilitaskent az `eval_metrics.csv` fajlt hasznalja, ha `test_metrics.csv` meg nem letezik.

## `plot_metrics.py`

Cel: PNG grafikonokat keszit egy run CSV fajljaibol.

Mikor hasznos:
- loss gorbe gyors megnezesere;
- semantic eval metrikak mintankenti attekintesere;
- instance quality metrikak attekintesere, ha vannak;
- TP/FP/FN detekcios darabszamok attekintesere, ha vannak;
- CPU/RAM/GPU hasznalat vizualizalasara.

Pelda:

```powershell
py tools\plot_metrics.py
py tools\plot_metrics.py --run generated_files\runs\<run_id>
py tools\plot_metrics.py --run generated_files\runs\<run_id> --output-dir generated_files\plots\<run_id>
```

Kimenet: alapertelmezetten a run mappan beluli `plots` almappa.

A fo pipeline es a `reevaluate_run.py` ezt automatikusan meghivja a `summary.json`
mentese utan. A fenti parancsok korabbi runok ujraplotolasara vagy egyedi kimeneti
mappa hasznalatara maradnak hasznosak.

Tipikus kimeneti fajlok:

- `training_loss_*.png`
- `training_loss_epoch_curves.png`, amely minden kivalasztott epoch batch lossait Savitzky-Golay algoritmussal simitott gorbekent mutatja
- `evaluation_semantic_metrics.png`
- `evaluation_instance_quality_metrics.png`
- `evaluation_instance_detection_counts.png`
- resource usage plotok train es eval fazisra

## `analyze_image_quality.py`

Cel: kepminosegi es egyszeru szovetarany-statisztikakat szamol egy kepmappan.

Meri:
- kepmeret;
- atlagos fenyesseg;
- kontraszt;
- szaturacio;
- becsult tissue ratio;
- tissue pixelekre szamolt fenyesseg, kontraszt es szaturacio.

Mikor hasznos:
- datasetek gyors osszehasonlitasara;
- stain/brightness kulonbsegek felderitesere;
- preprocessing vagy normalizalas indoklasahoz.

Pelda:

```powershell
py tools\analyze_image_quality.py --input-dir datasets\raw_datasets\MoNuSeg
py tools\analyze_image_quality.py --input-dir datasets\raw_datasets\MoNuSAC --output generated_files\monusac_quality.csv
```

Kimenet: CSV, alapertelmezetten `generated_files/image_quality.csv`.

## `__init__.py`

Cel: Python package jelolo fajl. Kozvetlenul nem kell futtatni.

## Developer/Internal Tools

A dokumentumfeldolgozas es az egyszeri hibakereses segedszkriptjei, koztes fajljai, renderelt oldalai es naploi a gyokerbeli, Git altal ignoralt `tmp/` mappaba kerulnek, feladatonkenti almappakba. A `tools/` a karbantartott projekteszkozok helye; a `tests/` a tesztek forraskodjae. Az alkalmazas tartos kimenetei tovabbra is a konfiguralt `generated_files/` mappakba kerulnek.

### `tmp/document_tools/extract_docx_text.py` (helyi segedszkript)

Cel: `.docx` fajlbol nyers szoveget nyer ki, hogy a szakdolgozat aktualis tartalma gyorsan osszevetheto legyen a kodbazissal es a research jegyzetekkel.

Pelda:

```powershell
.\.venv\Scripts\python.exe -B tmp\document_tools\extract_docx_text.py docs\ThesisFolder\finalthesis\Diplomamunka_piszkozat.docx tmp\diplomamunka_text.txt
```
