import sys
import zipfile
import re

if len(sys.argv) < 2:
    print('Usage: extract_docx_text.py <path_to_docx> [output.txt]')
    sys.exit(2)

path = sys.argv[1]
out_path = sys.argv[2] if len(sys.argv) > 2 else None

with zipfile.ZipFile(path) as z:
    name = 'word/document.xml'
    if name not in z.namelist():
        print(f'{name} not found in {path}', file=sys.stderr)
        sys.exit(1)
    data = z.read(name).decode('utf-8')

# Very simple XML text extraction: remove tags, keep spaces
text = re.sub(r'<w:t[^>]*>(.*?)</w:t>', lambda m: m.group(1), data, flags=re.DOTALL)
# Replace any remaining tags with spaces
text = re.sub(r'<[^>]+>', ' ', text)
# Normalize whitespace
text = re.sub(r'\s+', ' ', text).strip()

if out_path:
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(text)
else:
    # write to stdout as bytes to avoid encoding issues on Windows consoles
    import sys
    sys.stdout.buffer.write(text.encode('utf-8'))
