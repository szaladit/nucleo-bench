from pathlib import Path
import ast, json, re, subprocess, zipfile, hashlib, collections
from datetime import datetime
import xml.etree.ElementTree as ET
from pypdf import PdfReader

ROOT=Path(r'C:\Repos\MscThesis')
OUT=ROOT/'generated_files/word_handoff_20261201'
S='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def command(*args):
    p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    return p.stdout.strip() if p.returncode==0 else f'NEM ELÉRHETŐ: {p.stderr.strip()[:180]}'

req=[]
with zipfile.ZipFile(ROOT/'docs/requirements/NucleoBench_kovetelmenyek.xlsx') as z:
    strings=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        strings=[''.join(t.text or '' for t in si.iter(S+'t')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(S+'si')]
    for i,name in enumerate(['CRS','SysRS','SWRS'],1):
        cells={}
        tree=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        for c in tree.iter(S+'c'):
            v=c.find(S+'v')
            text=v.text if v is not None else ''.join(t.text or '' for t in c.iter(S+'t'))
            if c.get('t')=='s':text=strings[int(text)]
            if text:cells[c.get('r')]=text
        starts=sorted(int(re.search(r'\d+',a).group()) for a,v in cells.items() if a.startswith('A') and re.match(r'^(CRS|SysRS|SWRS)-',v))
        for row in starts:
            record={'lap':name,'cella':f'A{row}','azonosito':cells[f'A{row}'],'csoport':cells.get(f'B{row}',''),'cim':cells.get(f'C{row}',''),'kovetelmeny':cells.get(f'D{row}',''),'elfogadas':cells.get(f'E{row}',''),'allapot':cells.get(f'F{row}',''),'szulok':[cells[f'G{j}'] for j in range(row,row+8) if f'G{j}' in cells],'gyermekek':[cells[f'H{j}'] for j in range(row,row+8) if f'H{j}' in cells],'megjegyzes':cells.get(f'I{row}','')}
            req.append(record)
ids={r['azonosito'] for r in req}
broken=[(r['azonosito'],v) for r in req for v in r['szulok']+r['gyermekek'] if v not in ids]
parts=['TELJES KÖVETELMÉNYKIVONAT\nForrás: docs/requirements/NucleoBench_kovetelmenyek.xlsx, 2026-12-01-i pillanatkép.\nA mezők tartalma változatlan; minden rekord jóváhagyási állapota külön mező. Ez nem megvalósítási vagy tesztteljesítési jelentés.\n']
for r in req:
    parts.append('\n'+r['azonosito']+' — '+r['cim']+'\n'+f"Forráshely: {r['lap']}!{r['cella']}\nCsoport: {r['csoport']}\nKövetelmény: {r['kovetelmeny']}\nElfogadási feltétel: {r['elfogadas']}\nJóváhagyási állapot: {r['allapot']}\nMagasabb szintű kapcsolatok: {', '.join(r['szulok']) or 'nincs'}\nAlacsonyabb szintű kapcsolatok: {', '.join(r['gyermekek']) or 'nincs'}\nPontosítás/megjegyzés: {r['megjegyzes'] or 'nincs'}\n")
(OUT/'03_Teljes_kovetelmenyek.txt').write_text('\n'.join(parts),encoding='utf-8-sig')
(OUT/'kovetelmenyek.json').write_text(json.dumps(req,ensure_ascii=False,indent=2),encoding='utf-8')

meta={'ellenorzes_datum':'2026-12-01','git_head':command('git','rev-parse','HEAD'),'git_status':command('git','status','--short'),'git_log':command('git','log','-20','--date=short','--format=%h %ad %s'),'kovetelmenyszam':dict(collections.Counter(r['lap'] for r in req)),'hibas_kapcsolati_celok':broken}
meta['upstream_checkouts']={name:command('git','-C',str(ROOT/'external/model_repositories'/name),'rev-parse','HEAD') for name in ['stardist','hover_net','cellpose','cellvit']}
meta['presets']=[json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'config/benchmark_presets').glob('*.json'))]
meta['user_config']=next(ast.literal_eval(n.value) for n in ast.parse((ROOT/'config/usr_config.py').read_text(encoding='utf-8')).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CONFIG' for t in n.targets))
meta['tesztleltar']={}
for p in sorted((ROOT/'tests').glob('test_*.py')):
    tree=ast.parse(p.read_text(encoding='utf-8-sig'))
    meta['tesztleltar'][str(p.relative_to(ROOT))]=[{'nev':n.name,'sor':n.lineno} for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test_')]
meta['run_leltar']=[]
for p in sorted((ROOT/'generated_files/runs').glob('*/summary.json')):
    s=json.loads(p.read_text(encoding='utf-8-sig'))
    cfg=p.parent/'config.json'
    c=json.loads(cfg.read_text(encoding='utf-8-sig')) if cfg.exists() else {}
    meta['run_leltar'].append({'run':p.parent.name,'model':s.get('model',c.get('model')),'epochs':c.get('epochs'),'training_seed':c.get('training_seed'),'train_steps_per_epoch':c.get('train_steps_per_epoch'),'has_test_metrics':(p.parent/'test_metrics.csv').exists(),'has_training_environment':(p.parent/'training_environment.json').exists()})
with zipfile.ZipFile(ROOT/'docs/finalthesis/Diplomamunka_piszkozat.docx') as z:
    doc=ET.fromstring(z.read('word/document.xml'))
    text='\n'.join(''.join(n.text or '' for n in p.iter(W+'t')) for p in doc.iter(W+'p'))
    (OUT/'Word_jelenlegi_szoveg.txt').write_text(text,encoding='utf-8-sig')
    meta['docx_sha256']=hashlib.sha256((ROOT/'docs/finalthesis/Diplomamunka_piszkozat.docx').read_bytes()).hexdigest()
guide=Path(r'C:\OE_NIK\Diplomamunka\FormalitasokTajekoztatok\NIK_SZD_DM_TAJ_20252601_2025.pdf')
r=PdfReader(guide)
(OUT/'NIK_tajekoztato_teljes_szoveg.txt').write_text('\n'.join(f'\nPDF-OLDAL {i+1}\n{p.extract_text()}' for i,p in enumerate(r.pages)),encoding='utf-8-sig')
(OUT/'04_Audit_pillanatkep.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'requirements':meta['kovetelmenyszam'],'broken_links':broken,'run_models':dict(collections.Counter(r['model'] for r in meta['run_leltar'])),'tests_defined':sum(len(v) for v in meta['tesztleltar'].values()),'upstream':meta['upstream_checkouts']},ensure_ascii=False,indent=2))
