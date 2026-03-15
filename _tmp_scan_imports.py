import ast
from pathlib import Path

root = Path('.').resolve()
py_files = [
    p for p in root.rglob('*.py')
    if '.venv' not in p.parts and '.venv-1' not in p.parts and '__pycache__' not in p.parts
]

mods = set()
for p in py_files:
    try:
        tree = ast.parse(p.read_text(encoding='utf-8', errors='ignore'))
    except Exception:
        continue
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                mods.add(a.name.split('.')[0])
        elif isinstance(n, ast.ImportFrom) and n.module:
            mods.add(n.module.split('.')[0])

local = {'routes', 'services', 'data', 'utils', 'templates'}
for m in sorted(m for m in mods if m and m not in local):
    print(m)
