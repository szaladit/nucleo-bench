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
- `nucleo_core/tools/predict.py`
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

## `predict.py`

Cel: egy mentett run checkpointjaval uj, annotacio nelkuli kepekre futtat inference-t.

Mikor hasznos:
- ha egy betanitott modellt kulso kepeken akarsz kiprobalni;
- ha masik szoftverbe integralhato predikcios artifactokat akarsz kesziteni;
- ha semantic es instance maszkokat szeretnel menteni ground truth nelkul.

Pelda:

```powershell
py tools\predict.py <run_id_vagy_run_mappa> --input path\to\image.png
py tools\predict.py <run_id_vagy_run_mappa> --input path\to\images --recursive
py tools\predict.py <run_id_vagy_run_mappa> --input path\to\images --output-dir generated_files\predictions\my_prediction
```

Kimenet: alapertelmezetten `generated_files/predictions/Prediction_<timestamp>` alatt:

- `semantic_masks/`
- `instance_masks/`
- `overlays/`
- `instance_overlays/`
- `probability_maps/`
- `distance_maps/`, ha a modell distance agat ad;
- `instance_previews/`
- `metadata/`
- `prediction_summary.json`

Megjegyzes: a tool alapbol a run `summary.json` fajljaban mentett `prediction_threshold` erteket hasznalja. Ha nincs ilyen, `0.5` thresholdra esik vissza. A `prediction_summary.json` a kozos inference beallitasokat egyszer, `settings` alatt tarolja, a `results` lista pedig csak a kepenkent valtozo adatokat tartalmazza. A postprocessing a run konfiguraciojaban mentett onallo komponenst hasznalja ugyanazon a `pipeline/postprocessing/` registryn keresztul, mint az eval es a test.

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

## `test_run.py`

Cel: egy explicit modon kivalasztott, evalt mar tartalmazo run egyszeri vegso merese az erintetlen test halmazon.

```powershell
py tools\test_run.py <run_id_vagy_run_mappa>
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

A `tools/dev/` mappa olyan segedeszkozoket tartalmaz, amelyeket foleg fejlesztes, migracio, dokumentumfeldolgozas vagy hibakereses kozben hasznalunk. Ezek nem reszei a normal felhasznaloi workflow-nak.

### `dev/extract_docx_text.py`

Cel: `.docx` fajlbol nyers szoveget nyer ki, hogy a szakdolgozat aktualis tartalma gyorsan osszevetheto legyen a kodbazissal es a research jegyzetekkel.

Pelda:

```powershell
py tools\dev\extract_docx_text.py Diplomamunka_piszkozat.docx generated_files\diplomamunka_text.txt
```
