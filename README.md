# NucleoBench

A konzulensi egyeztetéshez készült [követelménydokumentáció](docs/requirements/README.md) a rendszer célját, hatókörét és a jelenlegi megvalósításból visszafejtett, azonosított követelményeket tartalmazza.

A feladat:

Napjainkban a szovettani kepek manualis elemzese - kulonosen a daganatos elvaltozasok eszlelese - rendkivul idoigenyes es szakertelmet igenylo folyamat. A digitalis patologia es a mesterseges intelligencia otvozese lehetoseget teremt ezen feladatok reszleges automatizalasara, amely reven gyorsabb, pontosabb es objektivebb diagnosztikai dontesek hozhatok.

A hallgato feladata, hogy megismerje es bemutassa a mesterseges intelligencian alapulo kepfeldolgozas alkalmazhatosagat digitalizalt H&E-festett patologiai mintakon. Vizsgalja meg a jelenleg elerheto, sejtmag-szegmentaciora alkalmas modszereket es azok korlatait, kulonos tekintettel a melytanulasra epulo megkozelitesekre. Az irodalmi attekintes alapjan tervezzen es valositson meg egy kepfeldolgozo rendszert, amely kepes a sejtmagszegmentacio vegrehajtasara. A letrehozott rendszer teljesitmenyet objektiv meroszamok segitsegevel ertekelje, es hasonlitsa ossze mas eljarasok eredmenyeivel. A dolgozat celja nem csupan egy mukodo prototipus letrehozasa, hanem annak mernoki szempontu vizsgalata es a kovetkeztetesek levonasa is.

A diplomamunkanak tartalmaznia kell:

- az orvosi kepfeldolgozas es a digitalis patologia szerepenek bemutatasat,
- az irodalmi hatter es a sejtmag-szegmentacios megkozelitesek attekinteset,
- a kulonbozo kepfeldolgozo modellek mukodesenek osszehasonlito elemzeset,
- egy onalloan megtervezett es kivitelezett kepfeldolgozo rendszer dokumentaciojat,
- a megvalositott rendszer teszteleset, a meresek es eredmenyek bemutatasat,
- a kiserleti tapasztalatok es kovetkeztetesek osszegzeset, valamint javaslatokat a tovabbfejlesztes lehetosegeire.

## Runok osszehasonlitasa

Ket futas osszehasonlitasa run ID vagy run konyvtar alapjan:

```bash
python tools/compare_runs.py 20260620_100011 20260623_093713
```

Alapertelmezetten a riport a `generated_files/compared_runs` mappaba kerul, `YYYYMMDD_HHMMSS_<BASELINE_CODE>_<CANDIDATE_CODE>.md` fajlnevvel. A training runok neve a `YYYYMMDD_HHMMSS_<PIPELINE_CODE>` formatumot hasznalja, peldaul `20260826_221231_PNCPTUC`. Ebben a kodban a datasetek ketbetusek, a tobbi pipeline elem egybetus.

Egyedi riport utvonal megadasa:

```bash
python tools/compare_runs.py 20260620_100011 20260623_093713 --output generated_files/compared_runs/my_comparison.md
```

Az elso argumentum a baseline, a masodik a candidate. A riport osszeveti a `summary.json`, `config.json`, `train_metrics.csv`, `eval_metrics.csv`, valamint az eroforras CSV-k tartalmat. A riport vegen automatikus szoveges osszegzes is keszul a harom fo metrika (`dice_mean`, `iou_mean`, `loss_mean`) alapjan.

Az eval automatikusan valaszt predikcios thresholdot a teljes `0.00-1.00` tartomanyban, adaptiv intervallum-szukito keresessel. A test mar ezt a rogzitett thresholdot hasznalja, igy a teszthalmaz nem vesz reszt a parameterhangolasban. A keresesi pontok a `threshold_search.csv`, az eval mintankenti eredmenyei az `eval_metrics.csv`, a test eredmenyei pedig a `test_metrics.csv` fajlba kerulnek.

A postprocessing onallo pipeline-komponens a `config/usr_config.py` fajlban. A `postprocessing` erteke `connected_components` vagy `watershed` lehet; ugyanaz a mentett valasztas fut az eval, test es prediction soran, es a pipeline-kod utolso karaktereben is megjelenik.

A vegso test nem resze az `all` modnak. Egy kivalasztott, evalt mar tartalmazo runon kulon indithato:

```bash
python -m usecases.test 20260623_093713
```

## Run ujraertekelese

Egy korabbi run checkpointjanak ujraertekelese:

```bash
python tools/reevaluate_run.py 20260623_093713
```

Mas eval dataset hasznalata ugyanazzal a checkpointtal:

```bash
python tools/reevaluate_run.py 20260623_093713 --eval-dataset cpm17
```

Az eredeti run nem modosul. Az ujraertekeles csak az eval halmazon valaszt uj thresholdot es szamol eval metrikakat; vegso testet nem futtat. Az eredmeny uj timestampelt run mappaba kerul a `generated_files/runs` alatt.

## Temporary working files

- Keep `docs/ThesisFolder/leadas/` limited to the four submission files: `IYWOJD_Szaladi_Kozlovszky_BESZ.docx`, `IYWOJD_Szaladi_Kozlovszky_FELADATLAP.docx`, `IYWOJD_Szaladi_Kozlovszky_KONZ.pdf`, and `IYWOJD_Szaladi_Kozlovszky_PREZ.ppt`. Store presentation PPTX/PDF working copies, backups and previews under root `tmp/`, not in this submission folder.
- Put all agent-created temporary files under the repository-root `tmp/` directory, grouped by task. This includes one-off scripts, document text extractions, PDF/Word/slide renders, contact sheets, intermediate documents, backups, logs, test reports and temporary test data.
- Create `tmp/` when needed. It is ignored by Git; do not force-add its contents.
- Keep `docs/` for maintained documentation and requested deliverables, `tools/` for maintained project tools, and `tests/` for maintained test source. Keep application outputs (runs, checkpoints, predictions, exports, comparisons and preprocessed datasets) in their configured `generated_files/` locations.
- For background Python commands and tests, set process-local `TMP`, `TEMP` and `TMPDIR` to an absolute directory under `tmp/`. Set `PYTHONPYCACHEPREFIX` to an absolute directory under `tmp/` as well, or use Python's `-B` flag. Create these directories first. Do not change global or user environment settings.
- Route tool-specific caches and reports under `tmp/` too. For pytest, use `-o cache_dir=tmp/pytest-cache --basetemp=tmp/pytest`. For Matplotlib, set process-local `MPLCONFIGDIR` under `tmp/`. Pass explicit output paths to document/rendering tools.
- During cleanup, preserve source files, datasets, model weights, saved runs, requested final documents and active document lock files. Move uncertain working artifacts into a task folder under `tmp/` rather than deleting them. Keep a relocation manifest for bulk cleanup.
