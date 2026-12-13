"""Independent recursive-distance and rational-denominator audit."""
import hashlib,json,sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

def projection(tokens,norm):
 if tokens is None:return None
 pairs=[(i,t['text'].lower()) for i,t in enumerate(tokens) if norm=='literal' or t['kind'] not in ('filler','fragment')]
 if norm=='collapse_repeats':pairs=[pair for j,pair in enumerate(pairs) if j==0 or pair[1]!=pairs[j-1][1]]
 return {'tokens':[t for i,t in pairs],'source_indices':[i for i,t in pairs]}

def edit(a,b):
 @lru_cache(None)
 def f(i,j):
  if i==len(a):return len(b)-j
  if j==len(b):return len(a)-i
  return min(1+f(i+1,j),1+f(i,j+1),(a[i]!=b[j])+f(i+1,j+1))
 return f(0,0)

def pair(v):return [v.numerator,v.denominator] if v is not None else None

def main(folder):
 for n,h in json.loads(Path('FREEZE.json').read_text()).items():assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h,n
 cohort=json.loads(Path('cohort.json').read_text());results=json.loads((Path(folder)/'evaluated.json').read_text());assert len(cohort)==len(results)==96;condition_count=0;distance_count=0
 for b,r in zip(cohort,results):
  assert b['id']==r['id'] and b['mask']==r['mask'];assert len(b['segments'])==8
  projected={}
  for record in r['projections']:
   norm=record['normalization'];expected=[]
   for s in b['segments']:expected.append({'id':s['id'],'group':s['group'],'reference':projection(s['reference'],norm),'hypotheses':{k:projection(v,norm) for k,v in s['hypotheses'].items()}})
   assert record['segments']==expected;projected[norm]=expected
  assert len(projected)==3 and len(r['conditions'])==54
  seen=set();orders=[]
  for c in r['conditions']:
   norm,policy,group,agg=[c[k] for k in ['normalization','policy','group','aggregation']];identity=(norm,policy,group,agg);assert identity not in seen;seen.add(identity)
   ss=[s for s in projected[norm] if group=='all' or s['group']==group];rates={}
   for service in ['A','B']:
    support=[s for s in ss if s['reference']['tokens'] and (policy!='available' or s['hypotheses'][service] is not None) and (policy!='paired' or all(v is not None for v in s['hypotheses'].values()))]
    edits=[];lengths=[]
    for s in support:
     hyp=s['hypotheses'][service];a=s['reference']['tokens'];bb=[] if hyp is None else hyp['tokens'];edits.append(edit(tuple(a),tuple(bb)));lengths.append(len(a));distance_count+=1
    pooled=Fraction(sum(edits),sum(lengths)) if lengths else None;macro=sum((Fraction(e,l) for e,l in zip(edits,lengths)),Fraction())/len(lengths) if lengths else None
    expected={'eligible_ids':[s['id'] for s in support],'eligible_segments':len(support),'edits':sum(edits),'reference_words':sum(lengths),'empty_reference_segments':sum(not s['reference']['tokens'] for s in ss),'missing_hypotheses':sum(s['hypotheses'][service] is None for s in ss),'explicit_empty_outputs':sum(s['hypotheses'][service] is not None and not s['hypotheses'][service]['tokens'] for s in ss),'pooled':pair(pooled),'macro':pair(macro)}
    assert expected==c['services'][service],(b['id'],identity,service);rates[service]=pooled if agg=='pooled' else macro
   a,bb=rates['A'],rates['B'];order='undefined' if a is None or bb is None else ('A' if a<bb else 'B' if bb<a else 'tie');assert order==c['ordering'];orders.append(order);condition_count+=1
  expected_ids={(n,p,g,a) for n in ['literal','remove_fillers_fragments','collapse_repeats'] for p in ['available','paired','fail_empty'] for g in ['all','G1','G2'] for a in ['pooled','macro']};assert seen==expected_ids
  default=next(c['ordering'] for c in r['conditions'] if (c['normalization'],c['policy'],c['group'],c['aggregation'])==('collapse_repeats','fail_empty','all','pooled'));unique=sorted(set(orders));certificate={'orderings':unique,'invariant':len(unique)==1 and unique[0]!='undefined','default_ordering':default,'conditions_disagreeing_with_default':sum(x!=default for x in orders),'undefined_conditions':orders.count('undefined')};assert certificate==r['certificate']
 summary={'bundles':96,'conditions':condition_count,'invariant':sum(r['certificate']['invariant'] for r in results),'ambiguous':sum(not r['certificate']['invariant'] for r in results),'undefined_conditions':sum(r['certificate']['undefined_conditions'] for r in results),'mask_groups':[],'strong_complete_enumerator_gain_claimed':False}
 for mask in range(4):
  rs=[r for r in results if r['mask']==mask];summary['mask_groups'].append({'mask':mask,'bundles':len(rs),'invariant':sum(r['certificate']['invariant'] for r in rs),'ambiguous':sum(not r['certificate']['invariant'] for r in rs)})
 assert summary==json.loads((Path(folder)/'summary.json').read_text());print(json.dumps({'bundles':96,'independent_condition_rows':condition_count,'recursive_distances':distance_count,'all_provenance_supports_rates_certificates_checked':True,'gain_over_complete_enumerator':0}))
if __name__=='__main__':main(sys.argv[1])
