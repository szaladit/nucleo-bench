from pathlib import Path
import json,re,difflib,hashlib
from pypdf import PdfReader
ROOT=Path(r'C:\Repos\MscThesis');OUT=ROOT/'generated_files/thesis_audit_20261201'
rows=json.loads((OUT/'docx_paragraphs.json').read_text(encoding='utf-8'))
pdf=PdfReader(ROOT/'docs/finalthesis/Diplomamunka_piszkozat.pdf')
pages=[p.extract_text() for p in pdf.pages]
(OUT/'pdf_text.txt').write_text('\n'.join(f'\nPAGE {i+1}\n{s}' for i,s in enumerate(pages)),encoding='utf-8')
print('PDF_PAGES',len(pages),'PDF_WORDS',sum(len(p.split()) for p in pages))
print('PDF_META',pdf.metadata)
print('PAGE_SUMMARIES')
for i,s in enumerate(pages):
    lines=[x.strip() for x in s.splitlines() if x.strip()]
    print(i+1,repr(' | '.join(lines[:3]))[:220])
print('DOCX_HEADINGS')
for r in rows:
    if r['style'] in ['Heading1','Heading2','Heading3','Cmsor1','Cmsor2','Cmsor3'] or re.match(r'^Heading',r['style']):print(f"P{r['p']:04} {r['style']}: {r['text']}")
print('DOCX_STYLE_COUNTS')
from collections import Counter
print(Counter(r['style'] for r in rows))
norm=lambda s:re.sub(r'[^\w]+','',s).lower()
dx=norm(' '.join(r['text'] for r in rows))
print('MD_DOCX_PARAGRAPH_COVERAGE')
for path in sorted((ROOT/'docs/thesis_sections').glob('[0-9]*.md')):
    s=path.read_text(encoding='utf-8-sig').split('## Szerkesztési jegyzetek')[0].split('## Kapcsolódó belső források')[0].split('## Véglegesítési ellenőrzőlista')[0]
    chunks=[re.sub(r'!\[[^]]*\]\([^)]*\)','',p) for p in re.split(r'\n\s*\n',s)]
    chunks=[p for p in chunks if len(p.split())>25 and not p.startswith('>') and not p.startswith('```') and not p.startswith('|') and not p.startswith('[')]
    ok=[p for p in chunks if norm(p) in dx]
    missing=[p for p in chunks if norm(p) not in dx]
    print(path.name,'matched',len(ok),'of',len(chunks))
    for p in missing:print('DIFFERENCE',repr(p)[:230])
print('DOCX_PLACEHOLDERS')
for r in rows:
    if re.search(r'KITÖLT|TO BE COMPLETED|TODO|hiányzik|kitöltendő',r['text'],re.I):print(r['p'],r['text'][:250])
print('PDF_FIRST_7_PAGES')
print('\n'.join(f'PAGE {i+1}\n{pages[i]}' for i in range(min(7,len(pages)))))
