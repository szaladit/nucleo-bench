from pathlib import Path
import ast,json,re,zipfile,hashlib,collections

ROOT=Path(r'C:\Repos\MscThesis'); OUT=ROOT/'generated_files/word_handoff_20261201'

# Small readability repairs affect only the authored background, never source snapshots.
p=OUT/'02_Szakmai_hatter.txt'
s=p.read_text(encoding='utf-8-sig')
replacements={
 'NVIDIA GeForce RTX5060LaptopGPU':'NVIDIA GeForce RTX 5060 Laptop GPU',
 'Ran12tests in43.279s, OK':'Ran 12 tests in 43.279s, OK',
 'seed42':'seed 42', 'learning rate3e-4':'learning rate 3e-4',
 'fast256':'fast 256', 'original270':'original 270',
 'input270':'input 270', 'output80':'output 80', 'stride80':'stride 80',
 'batch4':'batch 4', 'batch8':'batch 8', 'batch1':'batch 1',
 'loss-súlyok1':'loss-súlyok 1', 'marker0':'marker 0',
 'minsize10':'minsize 10', 'minsize15':'minsize 15',
 'target-minsize30':'target-minsize 30', 'maxsizefraction0':'maxsizefraction 0',
 'flowthreshold0':'flowthreshold 0', 'dynamics200':'dynamics 200',
 'mean_diameter30':'mean_diameter 30', 'inputpatch16':'inputpatch 16',
 'embedding384':'embedding 384', 'depth12':'depth 12',
 'encoderfreeze25':'encoderfreeze 25', 'weightdecay1e-4':'weightdecay 1e-4',
 'lr1e-4':'lr 1e-4', 'lr1e-3':'lr 1e-3', 'lr3e-4':'lr 3e-4',
 'tile256':'tile 256', 'stride224':'stride 224', 'stride192':'stride 192',
 'output256':'output 256', 'upstream commit67':'upstream commit 67',
 'upstream commit050':'upstream commit 050', 'Upstream commit67':'Upstream commit 67',
 'Upstream commit050':'Upstream commit 050', 'paraméterezéssel alkalmazza':'paraméterezéssel alkalmazza',
}
for a,b in replacements.items():s=s.replace(a,b)
s=re.sub(r'(?<=\d)(?=(?:epoch|batch|lépés|tizedes|jelölt|sugár|osztály|háttér|sejtmag|mirigy|modell|család|rekord|oldal|szövet|pozitív|cél|tanítás|RGB|ellenőrzés|test_|summary|támogatott|kötelező|betöltő|adat|pont|pixel|GPU|kiadás|ref|típus|attentionhead))',' ',s)
s=re.sub(r'(?<=\d)(?=(?:sejtmag|háttér|szövettípus))',' ',s)
p.write_text(s,encoding='utf-8-sig')

manuscript=[]
cut_markers=['## Szerkesztési jegyzetek és aktualizálási terv','## Kapcsolódó belső források','## Véglegesítési ellenőrzőlista']
for p in sorted((ROOT/'docs/thesis_sections').glob('[0-9]*.md')):
    text=p.read_text(encoding='utf-8-sig')
    lines=text.splitlines()
    lines=[line for line in lines if not line.startswith('> Készültség:') and not line.startswith('> Forrásállapot:')]
    text='\n'.join(lines)
    for marker in cut_markers:text=text.split(marker)[0]
    manuscript.append(f'\nFORRÁS: {p.relative_to(ROOT).as_posix()}\nAz alábbi a meglévő kézirat, 2026-10-22-i szövegállapot; az aktuális kódból gyűjtött háttér elsőbbséget élvez az elavult megvalósítási állításokkal szemben.\n\n{text.strip()}\n')
(OUT/'08_Kezirat_torzsszoveg.txt').write_text('\n'.join(manuscript),encoding='utf-8-sig')

targets={
 'models/input_adapter.py':['ModelInputAdapter'],
 'models/unet.py':['UNet'],
 'models/distancemap_unet.py':['DistanceMapUNet'],
 'datasets/dataset_loader.py':['_load_official_dataset','load_raw_dataset'],
 'datasets/dataset_parsers/pannuke_parser.py':['PanNukeParser'],
 'pipeline/preprocessing/preprocess_dataset.py':['remove_empty_annotation_samples','preprocess_dataset'],
 'pipeline/tiling.py':['CenterValidTilingStrategy','OverlapAverageTilingStrategy','_build_plan'],
 'pipeline/training/reproducibility.py':['seed_training','training_environment'],
 'pipeline/training/main.py':['TrainingService'],
 'pipeline/training/trainer.py':['compute_loss','EpochBatchSampler','save_checkpoint','load_checkpoint'],
 'pipeline/evaluation/main.py':['EvaluationService'],
 'pipeline/evaluation/scoring.py':['summarize_metric_scores'],
 'pipeline/evaluation/aji.py':['aggregated_jaccard_index'],
 'pipeline/evaluation/pq.py':['panoptic_quality'],
 'pipeline/evaluation/instance_matching.py':['greedy_match_by_iou'],
 'pipeline/tuning/parameter_search.py':['select_best_threshold'],
 'pipeline/inference/resource_monitor.py':['_get_gpu_memory_mb','ResourceMonitor'],
 'pipeline/export/main.py':['count_instances','save_prediction_outputs'],
 'pipeline/export/onnx_model.py':['resolve_input_shape','load_export_config','verify_outputs','export_onnx_run'],
 'external/pathovr_files/segmentation.py':['StarDistSegmenter.segment'],
}
evidence=['KÓDBÓL GYŰJTÖTT ELLENŐRZÉSI HELYEK\nA dolgozat írását segítő forráskivonatok, nem dolgozati törzsszöveg. A fájlok teljes pillanatképe a ZIP-ben.\n']
missing=[]
for rel,names in targets.items():
    p=ROOT/rel;s=p.read_text(encoding='utf-8-sig');lines=s.splitlines();tree=ast.parse(s)
    for name in names:
        found=[]
        for node in tree.body:
            if isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and node.name==name:found=[node]
            if isinstance(node,ast.ClassDef) and '.' in name and node.name==name.split('.')[0]:
                found=[n for n in node.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name.split('.')[1]]
        if not found:missing.append((rel,name));continue
        n=found[0]
        evidence.append(f'\n{rel}:{n.lineno} — {name}\n'+'\n'.join(f'{i+1:04d} {lines[i]}' for i in range(n.lineno-1,n.end_lineno))+'\n')
(OUT/'09_Kodbol_gyujtott_bizonyitekok.txt').write_text('\n'.join(evidence),encoding='utf-8-sig')
assert not missing,missing

core=['01_Word_utasitas.txt','02_Szakmai_hatter.txt','03_Teljes_kovetelmenyek.txt','06_Szakmai_forrasjegyzek.txt','07_Dec11_megfeleltetes_es_nyitott_dontesek.txt']
full='NUCLEOBENCH — TELJES WORD-ÁTADÁS, 2026-12-01\n\nEz a fájl a korábbi utasításokat a legutóbbi felhasználói céllal egységesíti. A teljes jelenleg megalapozható diplomamunkát kell kidolgozni; a20–30oldal nem tartalmi felső korlát. A csomag technikai segédanyag, nem kész diplomamunka.\n\n'
for name in core:full+='\n'+'='*72+'\n'+name+'\n'+'='*72+'\n\n'+(OUT/name).read_text(encoding='utf-8-sig')+'\n'
(OUT/'Word_atadas_teljes.txt').write_text(full,encoding='utf-8-sig')

# Paragraph-aligned, numbered parts for a chat surface that cannot open local files.
chunks=[];current=''
for paragraph in re.split(r'\n\s*\n',full):
    if current and len(current)+len(paragraph)>18000:chunks.append(current.strip());current=''
    current+=paragraph+'\n\n'
if current:chunks.append(current.strip())
pieces=OUT/'Masolhato_reszek';pieces.mkdir(exist_ok=True)
for i,chunk in enumerate(chunks,1):
    prefix=f'NUCLEOBENCH HÁTTÉRÁTADÁS — {i}/{len(chunks)} RÉSZ\n'
    if i==1:prefix+='Többrészes szerkesztési utasítást és szakmai forrásanyagot adok át. A részeket olvasd el és röviden nyugtázd; a teljes dolgozat átdolgozását az utolsó rész után kezdd. Nem kell külön engedélyt kérned az ott megadott szerkesztéshez.\n'
    suffix='\n\nEZ AZ UTOLSÓ RÉSZ. Az összes kapott háttéranyagot együttesen használd. Kezdd a megnyitott diplomamunka felmérésével és a megadott fejezetenkénti szerkesztéssel.\n' if i==len(chunks) else '\n\nA háttérátadás a következő résszel folytatódik.\n'
    (pieces/f'{i:02d}_resz.txt').write_text(prefix+'\n'+chunk+suffix,encoding='utf-8-sig')

readme=f'''NUCLEOBENCH WORD-ÁTADÁS — HASZNÁLAT
Készült:2026-12-01, a forrásállapot a04_Audit_pillanatkep.json fájlban.

Elsődleges átadandó: Word_atadas_teljes.txt. Az egyesített utasítást, kóddal összevetett szakmai hátteret, mind74követelményt, a célzott elsődleges forrásjegyzéket, a december11-i ellenőrzési listát és nyitott döntéseket tartalmazza. A korábbi rövidítésközpontú utasítások helyett ezt használd.

Ha a Word ChatGPT-jében a fájl tartalma ténylegesen átadható, ezt add át. Pusztán a helyi útvonal megadása nem biztosít hozzáférést. A szöveg bemásolható; ha több üzenet kell, a Masolhato_reszek mappa {len(chunks)} számozott fájlját sorban másold be. Az első és utolsó rész elmondja a Wordnek az átadás menetét. A dolgozat maradjon a szerkesztendő megnyitott dokumentum; a háttéranyagot ne illeszd automatikusan a dolgozat törzsszövegébe.

Az08-as fájl megőrzi a korábbi kézirat fő szövegét, a09-es a működések kódforrását. Ezek ellenőrzési mellékletek, nem szükséges minden kódrészletet a Word-beszélgetésbe másolni. Az eredeti fejezetfájlok, a követelmény-Excel, a forráskód és az egyetemi útmutató változatlan pillanatképei a forrás-ZIP-ben szerepelnek. A kézirat októberi állapotú; a friss háttér jelzi a fontos eltéréseket.

A végső beszámoló meglévő szövege és a forráskód nem módosult. A Wordben el nem mentett szerkesztések nem részei a lemezen olvasott pillanatképnek. A ZIP nem tartalmaz nyers képadathalmazokat vagy súlyállományokat, és nem jelent telepíthető reprodukciós környezetet.

Ellenőrzés:17CRS+27SysRS+30SWRS; a dedikált szülő/gyermek oszlopok összes kitöltött célazonosítója feloldható. A szabad szöveges megjegyzésekben ettől még lehet elavult ID. Az audit107test_ függvény/metódus-definíciót talált, nem107most lefuttatott tesztet. A beszélgetésben korábban12célzott teszt sikeres eredménye áll rendelkezésre; teljes coverage és új teljes benchmark nem készült.

Az új kockázatjelzések: üres referenciaminták szűrése; Lizard/CoNSeP/PanNuke forrásátfedés; közös normalizáció és referenciahűség; perem/geometria; nyersONNX és végső példánymaszk külön ellenőrzése. A forráskód e kérdések kapcsán nem javult automatikusan.
'''
(OUT/'OLVASS_EL.txt').write_text(readme,encoding='utf-8-sig')

source_files=set()
for folder in ['models','pipeline','usecases','config','datasets','utils','tests','gui/backend','gui/qml','docs/arch','docs/research','docs/decisions','docs/thesis_sections','docs/Konzultáció','external/pathovr_files','tools/setup']:
    for p in (ROOT/folder).rglob('*'):
        if p.is_file() and p.suffix.lower() in {'.py','.qml','.md','.json','.txt','.png','.jpeg','.jpg'} and not any(x in p.parts for x in ['__pycache__','raw_datasets','processed','cache']):source_files.add(p)
for rel in ['README.md','THIRD_PARTY_NOTICES.md','main.py','docs/requirements/README.md','docs/requirements/NucleoBench_kovetelmenyek.xlsx','docs/future_plans.md','tools/export_release.py','tools/export_onnx.py','tools/compare_runs.py','tools/reevaluate_run.py','tools/plot_metrics.py','tools/run_queue.py']:
    source_files.add(ROOT/rel)
guide=Path(r'C:\OE_NIK\Diplomamunka\FormalitasokTajekoztatok\NIK_SZD_DM_TAJ_20252601_2025.pdf')
manifest=[]
for p in sorted(source_files):
    b=p.read_bytes();manifest.append({'path':p.relative_to(ROOT).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(OUT/'Forras_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
archive=OUT/'NucleoBench_Word_atadas_forrasokkal.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix in {'.txt','.json'}:z.write(p,'Atadas/'+p.name)
    for p in sorted(pieces.glob('*.txt')):z.write(p,'Atadas/Masolhato_reszek/'+p.name)
    for p in sorted(source_files):z.write(p,'Forrasok/projekt/'+p.relative_to(ROOT).as_posix())
    z.write(guide,'Forrasok/egyetemi_utmutato/'+guide.name)

# Verify delivered files, exact requirement counts/IDs, proposed references, archive integrity.
req=json.loads((OUT/'kovetelmenyek.json').read_text(encoding='utf-8'))
ids={r['azonosito'] for r in req}
assert len(req)==74 and len(ids)==74
assert collections.Counter(r['lap'] for r in req)=={'CRS':17,'SysRS':27,'SWRS':30}
assert all(r['allapot']=='Tervezet' for r in req)
for r in req:
    assert r['kovetelmeny'] in (OUT/'03_Teljes_kovetelmenyek.txt').read_text(encoding='utf-8-sig')
    assert r['elfogadas'] in (OUT/'03_Teljes_kovetelmenyek.txt').read_text(encoding='utf-8-sig')
    assert all(v in ids for v in r['szulok']+r['gyermekek'])
background=(OUT/'02_Szakmai_hatter.txt').read_text(encoding='utf-8-sig')
refs=set(re.findall(r'(?<![\w-])(?:CRS|SysRS|SWRS)-[A-Z]+-\d{3}',background))
assert refs<=ids,refs-ids
for p in OUT.glob('*.txt'):assert '\ufffd' not in p.read_text(encoding='utf-8-sig'),p
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
report={'status':'passed','requirements':74,'requirement_parent_child_targets':'all_resolve','proposed_requirement_references':len(refs),'code_extracts':sum(len(v) for v in targets.values()),'source_snapshot_files':len(source_files),'copy_parts':len(chunks),'combined_characters':len(full),'combined_words':len(full.split()),'archive_bytes':archive.stat().st_size,'original_thesis_modified':False,'original_source_code_modified':False}
(OUT/'ELLENORZES.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
