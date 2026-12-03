from pathlib import Path
import json, re, zipfile, xml.etree.ElementTree as ET, difflib

ROOT = Path(r'C:\Repos\MscThesis')
OUT = ROOT / 'generated_files/thesis_audit_20261201'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
S = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def txt(e, tag):
    return ''.join(t.text or '' for t in e.iter(tag))

with zipfile.ZipFile(ROOT / 'docs/finalthesis/Diplomamunka_piszkozat.docx') as z:
    doc = ET.fromstring(z.read('word/document.xml'))
    rows=[]
    for i,p in enumerate(doc.iter(W+'p'),1):
        text=txt(p,W+'t')
        if not text.strip(): continue
        st=p.find(W+'pPr/'+W+'pStyle')
        rows.append({'p':i,'style':st.get(W+'val') if st is not None else '', 'text':text})
    (OUT/'docx_paragraphs.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'docx_text.txt').write_text('\n'.join(f"P{r['p']:04} [{r['style']}] {r['text']}" for r in rows),encoding='utf-8')
    print('DOCX',len(rows),'nonempty paragraphs',sum(len(r['text'].split()) for r in rows),'words')
    for name in ['docProps/app.xml','docProps/core.xml']:
        print(name,z.read(name).decode()[:2500])
    print('tables',len(list(doc.iter(W+'tbl'))),'images',len([n for n in z.namelist() if n.startswith('word/media/')]),'comments','word/comments.xml' in z.namelist(),'insertions',len(list(doc.iter(W+'ins'))),'deletions',len(list(doc.iter(W+'del'))))

with zipfile.ZipFile(ROOT/'docs/requirements/NucleoBench_kovetelmenyek.xlsx') as z:
    strings=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        strings=[txt(si,S+'t') for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(S+'si')]
    result={}
    for i,name in enumerate(['CRS','SysRS','SWRS'],1):
        sheet=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        data=[]
        for row in sheet.iter(S+'row'):
            cells={}
            for c in row.findall(S+'c'):
                v=c.find(S+'v')
                value=v.text if v is not None else txt(c,S+'t')
                if c.get('t')=='s': value=strings[int(value)]
                if value: cells[c.get('r')]=value
            if cells:data.append(cells)
        result[name]=data
    (OUT/'requirements.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    for name,data in result.items():
        print('SHEET',name)
        for row in data:
            vals=list(row.values())
            if any(re.match(r'^(CRS|SYS|SWR|SysRS|SWRS)[-]',v) for v in vals): print(json.dumps(row,ensure_ascii=False))

for path in sorted((ROOT/'docs/thesis_sections').glob('*.md')):
    s=path.read_text(encoding='utf-8-sig')
    print('MD',path.name,'words',len(s.split()),'lines',len(s.splitlines()))
    for n,line in enumerate(s.splitlines(),1):
        if re.match(r'^#{1,4} ',line) or re.search(r'TODO|KITÖLTENDŐ',line):print(f'{n}: {line}')

p=Path(r'C:\Users\xtome\.codex\sessions\2026\10\21\rollout-2026-10-21T22-00-14-01a1600c-cd16-7771-a1c9-a93a289e584e.jsonl')
for line in p.open(encoding='utf-8'):
    item=json.loads(line)
    payload=item.get('payload',{})
    if item.get('type')=='response_item' and payload.get('role')=='user':
        content='\n'.join(x.get('text','') for x in payload.get('content',[]))
        if 'Nem kell hipotezis' in content:print('ORIGINAL_NOTE',item['timestamp'],content)
