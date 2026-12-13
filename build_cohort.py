"""Generate authored inputs and provenance tags; does not score them."""
import json,random
from pathlib import Path
nouns=['parcel','garden','window','notebook','station','basket','ticket','lantern','shelf','folder','bridge','bottle']
verbs=['carry','inspect','move','label','open','close','pack','find']
def token(text,kind='word'):return {'text':text,'kind':kind}
rows=[]
for corpus in range(24):
 rng=random.Random(734000+corpus);segments=[]
 for i in range(8):
  first=['we','they','you','i'][i%4];noun=rng.choice(nouns);verb=rng.choice(verbs)
  ref=[token('um','filler'),token(first),token(first),token(verb),token('the'),token(noun),token('lo-','fragment')]
  if corpus%6==0 and i==7:ref=[token('um','filler'),token('lo-','fragment')]
  hyps={}
  for service,offset in [('A',0),('B',1)]:
   hyp=[dict(t) for t in ref];kind=(corpus+i+offset)%4;pos=rng.randrange(len(hyp))
   if kind==1:hyp.pop(pos)
   elif kind==2:hyp[pos]=token(rng.choice(nouns))
   elif kind==3:hyp.insert(pos,token(rng.choice(nouns)))
   if i==6 and service=='A':hyp=[]
   hyps[service]=hyp
  segments.append({'id':f'S{i+1}','group':'G1' if i<4 else 'G2','reference':ref,'hypotheses':hyps})
 for mask in range(4):
  copied=json.loads(json.dumps(segments))
  missing={0:[],1:[('A',0)],2:[('B',1),('B',2)],3:[('A',0),('A',1),('B',2),('B',3)]}[mask]
  for service,i in missing:copied[i]['hypotheses'][service]=None
  rows.append({'id':f'C{corpus+1:02d}-M{mask}','corpus':corpus,'mask':mask,'segments':copied})
Path('cohort.json').write_text(json.dumps(rows,indent=2)+'\n')
