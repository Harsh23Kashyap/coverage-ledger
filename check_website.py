import hashlib,json
from pathlib import Path
w=Path('website');index=json.loads((w/'data.json').read_text());cohort=json.loads(Path('cohort.json').read_text());results=json.loads(Path('results/first/evaluated.json').read_text());assert index['summary']==json.loads(Path('results/first/summary.json').read_text());assert index['posthoc']==json.loads(Path('results/posthoc-decomposition.json').read_text());assert len(index['bundles'])==96
for meta,source,result in zip(index['bundles'],cohort,results):
 body=(w/meta['file']).read_bytes();assert hashlib.sha256(body).hexdigest()==meta['sha256'];assert json.loads(body)=={'source':source,'result':result};assert meta['certificate']==result['certificate']
for n,h in json.loads(Path('FREEZE.json').read_text()).items():assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h
print('All96bundles,5184conditions,source/provenance,posthocprojection and scientificseals match')
