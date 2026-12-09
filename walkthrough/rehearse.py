"""Run the exact notebook code cells in order using Python's standard library."""
from pathlib import Path
import json
from walkthrough import dinner, save
root = Path(__file__).resolve().parent
cells = json.loads((root/'Walkthrough.ipynb').read_text())['cells']
scope = {}
for cell in cells:
    if cell['cell_type']=='code':
        source = ''.join(cell['source'])
        exec(compile(source,cell['id'],'exec'),scope)
        if "dessert_policy = 'allow'" in source:
            exec(compile(source.replace("dessert_policy = 'allow'","dessert_policy = 'deny'"),cell['id'],'exec'),scope)
            assert scope['preview']['disclosed_memory_ids']==['M004','M005']
            assert scope['preview']['saved_response'] is None
print('Rehearsal complete, including the on-stage policy edit.')
