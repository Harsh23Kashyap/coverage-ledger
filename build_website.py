import hashlib,json
from pathlib import Path
out=Path('website');cohort=json.loads(Path('cohort.json').read_text());results=json.loads(Path('results/first/evaluated.json').read_text());metadata=[]
for source,result in zip(cohort,results):
 body=(json.dumps({'source':source,'result':result},separators=(',',':'))+'\n').encode();name='bundles/'+source['id']+'.json';(out/name).write_bytes(body);metadata.append({'id':source['id'],'corpus':source['corpus'],'mask':source['mask'],'file':name,'sha256':hashlib.sha256(body).hexdigest(),'certificate':result['certificate']})
(out/'data.json').write_text(json.dumps({'schema':1,'freeze_commit':'8c02993','summary':json.loads(Path('results/first/summary.json').read_text()),'posthoc':json.loads(Path('results/posthoc-decomposition.json').read_text()),'bundles':metadata},separators=(',',':'))+'\n')
