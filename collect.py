"""Score the prospectively frozen authored bundles; no external inputs."""
import hashlib,json,sys
from fractions import Fraction
from pathlib import Path
NORMS=['literal','remove_fillers_fragments','collapse_repeats'];POLICIES=['available','paired','fail_empty']
def normalize(tokens,variant):
 if tokens is None:return None
 out=[];indices=[]
 for i,t in enumerate(tokens):
  if variant!='literal' and t['kind'] in ['filler','fragment']:continue
  word=t['text'].lower()
  if variant=='collapse_repeats' and out and out[-1]==word:continue
  out.append(word);indices.append(i)
 return {'tokens':out,'source_indices':indices}
def distance(a,b):
 prior=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  current=[i]
  for j,y in enumerate(b,1):current.append(min(current[-1]+1,prior[j]+1,prior[j-1]+(x!=y)))
  prior=current
 return prior[-1]
def rational(v):return None if v is None else [v.numerator,v.denominator]
def score(bundle):
 projections=[];conditions=[]
 for norm in NORMS:
  projected=[]
  for s in bundle['segments']:
   projected.append({'id':s['id'],'group':s['group'],'reference':normalize(s['reference'],norm),'hypotheses':{k:normalize(v,norm) for k,v in s['hypotheses'].items()}})
  projections.append({'normalization':norm,'segments':projected})
  for policy in POLICIES:
   for group in ['all','G1','G2']:
    subset=[s for s in projected if group=='all' or s['group']==group];stats={}
    for service in ['A','B']:
     eligible=[];empty_reference=0;missing=0;failed_empty=0
     for s in subset:
      ref=s['reference']['tokens'];hyp=s['hypotheses'][service]
      empty_reference+=not bool(ref);missing+=hyp is None;failed_empty+=hyp is not None and not hyp['tokens']
      if not ref:continue
      if policy=='paired' and any(v is None for v in s['hypotheses'].values()):continue
      if policy=='available' and hyp is None:continue
      words=[] if hyp is None else hyp['tokens'];eligible.append((s['id'],distance(ref,words),len(ref)))
     edits=sum(r[1] for r in eligible);words=sum(r[2] for r in eligible)
     stats[service]={'eligible_ids':[r[0] for r in eligible],'eligible_segments':len(eligible),'edits':edits,'reference_words':words,'empty_reference_segments':empty_reference,'missing_hypotheses':missing,'explicit_empty_outputs':failed_empty,'pooled':rational(Fraction(edits,words) if words else None),'macro':rational(sum((Fraction(e,n) for _,e,n in eligible),Fraction())/len(eligible) if eligible else None)}
    for aggregation in ['pooled','macro']:
     aa=stats['A'][aggregation];bb=stats['B'][aggregation];a=Fraction(*aa) if aa else None;b=Fraction(*bb) if bb else None
     order='undefined' if a is None or b is None else 'A' if a<b else 'B' if b<a else 'tie'
     conditions.append({'normalization':norm,'policy':policy,'group':group,'aggregation':aggregation,'services':stats,'ordering':order})
 orders=sorted(set(c['ordering'] for c in conditions));default=next(c['ordering'] for c in conditions if c['normalization']=='collapse_repeats' and c['policy']=='fail_empty' and c['group']=='all' and c['aggregation']=='pooled')
 return {'id':bundle['id'],'mask':bundle['mask'],'projections':projections,'conditions':conditions,'certificate':{'orderings':orders,'invariant':len(orders)==1 and orders[0]!='undefined','default_ordering':default,'conditions_disagreeing_with_default':sum(c['ordering']!=default for c in conditions),'undefined_conditions':sum(c['ordering']=='undefined' for c in conditions)}}
def main(folder):
 out=Path(folder);out.mkdir(parents=True,exist_ok=True);assert not any(out.iterdir())
 for name,sha in json.loads(Path('FREEZE.json').read_text()).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
 results=[score(b) for b in json.loads(Path('cohort.json').read_text())]
 summary={'bundles':len(results),'conditions':sum(len(r['conditions']) for r in results),'invariant':sum(r['certificate']['invariant'] for r in results),'ambiguous':sum(not r['certificate']['invariant'] for r in results),'undefined_conditions':sum(r['certificate']['undefined_conditions'] for r in results),'mask_groups':[],'strong_complete_enumerator_gain_claimed':False}
 for mask in range(4):
  rs=[r for r in results if r['mask']==mask];summary['mask_groups'].append({'mask':mask,'bundles':len(rs),'invariant':sum(r['certificate']['invariant'] for r in rs),'ambiguous':sum(not r['certificate']['invariant'] for r in rs)})
 for name,obj in [('evaluated',results),('summary',summary)]: (out/(name+'.json')).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
 print('Saved',len(results),'bundles; inspect only after independent check')
if __name__=='__main__':main(sys.argv[1])
