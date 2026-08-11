# Tools

Ezek a segedscriptek a kiserletek utolagos elemzesere, ujraertekelesere es riportolasara vannak. A parancsokat a repo gyokerebol erdemes futtatni.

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

Kimenet: uj mappa a `generated_files/runs` alatt, benne friss `eval_metrics.csv`, `summary.json`, eval visualok, valamint atmasolt checkpoint es training artifactok, ha elerhetok.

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

## `plot_metrics.py`

Cel: PNG grafikonokat keszit egy run CSV fajljaibol.

Mikor hasznos:
- loss gorbe gyors megnezesere;
- eval metrikak mintankenti attekintesere;
- CPU/RAM/GPU hasznalat vizualizalasara.

Pelda:

```powershell
py tools\plot_metrics.py
py tools\plot_metrics.py --run generated_files\runs\<run_id>
py tools\plot_metrics.py --run generated_files\runs\<run_id> --output-dir generated_files\plots\<run_id>
```

Kimenet: alapertelmezetten a run mappan beluli `plots` almappa.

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
py tools\analyze_image_quality.py --input-dir datasets\MoNuSeg
py tools\analyze_image_quality.py --input-dir datasets\MoNuSAC --output generated_files\monusac_quality.csv
```

Kimenet: CSV, alapertelmezetten `generated_files/image_quality.csv`.

## `__init__.py`

Cel: Python package jelolo fajl. Kozvetlenul nem kell futtatni.
