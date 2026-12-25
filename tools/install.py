"""Install the editor and Python runtime once, using only Python's standard library."""
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

folder = Path(__file__).resolve().parents[1]/'site/vendor'
folder.mkdir(exist_ok=True)
def get(base, path):
    file = folder / path.split('/')[-1]
    if not file.exists():
        print('Downloading',path)
        with urlopen(base+quote(path),timeout=180) as response:
            data=response.read()
        if not data or data.lstrip().startswith(b'<'):
            raise ValueError(path)
        file.with_suffix('.part').write_bytes(data)
        file.with_suffix('.part').replace(file)

for path in ('lib/codemirror.js','mode/python/python.js','lib/codemirror.css','LICENSE'):
    get('https://cdn.jsdelivr.net/npm/codemirror@5.65.16/',path)

base='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'
for name in ['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json']:
    get(base,name)
packages=json.loads((folder/'pyodide-lock.json').read_text())['packages']
def extra(name):
    if name in packages:
        for dep in packages[name]['depends']:
            extra(dep)
        get(base,packages[name]['file_name'])
for name in ['sqlite3','hashlib','ssl','lzma','decimal','zoneinfo','bz2','pyexpat']:
    extra(name)
print('Installed local assets.')
