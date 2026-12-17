import json,collections
from pathlib import Path
p=Path(__file__).parent
data=json.loads((p/'bloques.json').read_text())
for change in (False,True):
 cases=[v for v in data.values() if v['head_changed']==change]
 blocks=[b for v in cases for b in v['blocks'].values()]
 print(change,len(cases),len(blocks)*16,sum(b['l2_exact'] for b in blocks),max(b['max_normalization_effect'] for b in blocks),max(v['max_observed'] for v in cases),min(v['max_observed'] for v in cases))
 print(collections.Counter(max(v['blocks'],key=lambda b:v['blocks'][b]['max_delta_score']) for v in cases))
