"""Offline Numem O3 audit. Standard library only; no API calls, no rescoring."""
import json, hashlib, statistics, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'analysis'
OUT.mkdir(parents=True, exist_ok=True)
def read(p): return json.loads(p.read_text())
def dump(n,x): (OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
P=ROOT/'evidence/main'; F=ROOT/'evidence/fault'
r=read(P/'source_records_75.json'); s=read(P/'scores_v2_75.json'); old=read(P/'condition_summary.json')
f=read(F/'source_records_7.json'); labels=read(P/'gold_labels_original.json')['labels']
gold={x['case_id']:set(x['necessary_memory_ids']) for x in labels}
scores={x['run_id']:x for x in s}; historical_metrics={x['run_id']:x for x in read(P/'input_metrics_75.json')}
checks={}
def check(k,v): checks[k]=bool(v)
check('75_unique_main_records',len(r)==len({x['run_id'] for x in r})==75)
check('15_cases_five_conditions',len({x['case_id'] for x in r})==15 and all({x['condition'] for x in r if x['case_id']==c}==set('ABCDE') for c in gold))
check('one_record_per_case_condition',len({(x['case_id'],x['condition']) for x in r})==75)
check('scores_join_one_to_one',len(s)==len(scores)==75 and set(scores)=={x['run_id'] for x in r})
check('82_unique_completed_nonempty_records',len({x['run_id'] for x in r+f})==82 and all(x['run_status']=='completed' and x['model_response'] and not x.get('error') for x in r+f))
check('82_unique_response_ids',len({x['model_response_id'] for x in r+f})==82)
check('score_range_and_total',all(x['task_success_v2'] in [0,1,2] and x['personalization_v2'] in [0,1,2] and x['combined_v2']==x['task_success_v2']+x['personalization_v2'] for x in s))
check('revision_flag_matches_T',all(x['needs_material_revision']==(x['task_success_v2']<2) for x in s))
metrics=[]
for x in r:
 ids=set(x['disclosed_memory_ids']); g=gold[x['case_id']]; u=x['usage']
 metrics.append(dict(run_id=x['run_id'],case_id=x['case_id'],condition=x['condition'],disclosed_count=len(ids),necessary_present=len(ids&g),unnecessary_count=len(ids-g),precision=len(ids&g)/len(ids) if ids else None,recall=len(ids&g)/len(g),input_tokens=u['input_tokens'],output_tokens=u['output_tokens'],total_tokens=u['total_tokens']))
check('input_metrics_recomputed_match',all(all(v==historical_metrics[x['run_id']][k] for k,v in x.items()) for x in metrics))
check('usage_token_totals',all(x['usage']['total_tokens']==x['usage']['input_tokens']+x['usage']['output_tokens'] for x in r+f))
summary={}
for c in 'ABCDE':
 ms=[x for x in metrics if x['condition']==c]; sc=[x for x in s if x['condition']==c]
 summary[c]={'n':len(ms),'task_success_v2':statistics.mean(x['task_success_v2'] for x in sc),'personalization_v2':statistics.mean(x['personalization_v2'] for x in sc),'combined_v2':statistics.mean(x['combined_v2'] for x in sc),'input_tokens':statistics.mean(x['input_tokens'] for x in ms),'disclosed_count':statistics.mean(x['disclosed_count'] for x in ms),'T2_count':sum(x['task_success_v2']==2 for x in sc),'P2_count':sum(x['personalization_v2']==2 for x in sc),'T2_P2_count':sum(x['task_success_v2']==x['personalization_v2']==2 for x in sc),'needs_revision_count':sum(x['needs_material_revision'] for x in sc),'macro_precision':statistics.mean(x['precision'] for x in ms) if c!='A' else None,'micro_precision':sum(x['necessary_present'] for x in ms)/sum(x['disclosed_count'] for x in ms) if c!='A' else None,'recall':statistics.mean(x['recall'] for x in ms)}
check('condition_summary_matches_historical',all(abs(v-old[c][k])<1e-10 for c,d in summary.items() for k,v in d.items() if k in old[c]))
by={(x['case_id'],x['condition']):x for x in r}
same=[c for c in gold if by[c,'C']['model_request']==by[c,'E']['model_request']]
check('12_identical_C_E_requests',len(same)==12)
fr={x['run_id'].split('-')[2]:x for x in f}
canon=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False)
check('clean_excessive_requests_equal',fr['CLEAN']['model_request']==fr['EXCESSIVE']['model_request'])
check('missing_stale_requests_equal',fr['MISSING']['model_request']==fr['STALE']['model_request'])
check('five_distinct_fault_requests',len({canon(x['model_request']) for x in f})==5)
check('fault_budget_withheld_missing_stale',all('M002' not in fr[m]['disclosed_memory_ids'] for m in ['MISSING','STALE']))
check('extra_noise_not_disclosed',not any(i.startswith('X') for i in fr['EXCESSIVE']['disclosed_memory_ids']))
check('main_records_english_delivery_hash', hashlib.sha256((ROOT/'evidence/main/source_records_75.json').read_bytes()).hexdigest() == '9698aa3d6e06216463db54e36b1b358bd8c58ab364002e24754df4031cc0be95')
check('rubric_english_delivery_hash', hashlib.sha256((ROOT/'evidence/main/rubric_v2.md').read_bytes()).hexdigest() == 'fa4c17d47818e11c8923e0c55aff9f1940b2d9ce8572b16658b980ffbbdfe5d4')
check('fault_records_english_delivery_hash', hashlib.sha256((ROOT/'evidence/fault/source_records_7.json').read_bytes()).hexdigest() == 'ff2ea0eac08d0ac0696130fb693db118dbb19f8cee65c9dc864f705b5c311242')
check('all_selected_labels_present',all(x['recall']==1 for x in metrics if x['condition'] in 'CDE'))
summary_reductions={c:{'memory_reduction_vs_B':1-summary[c]['disclosed_count']/summary['B']['disclosed_count'],'input_reduction_vs_B':1-summary[c]['input_tokens']/summary['B']['input_tokens']} for c in 'CDE'}
families={family:{c:{'n':len(xs:=[x for x in s if x['family']==family and x['condition']==c]),'T_mean':statistics.mean(x['task_success_v2'] for x in xs),'P_mean':statistics.mean(x['personalization_v2'] for x in xs),'T2_P2_count':sum(x['task_success_v2']==x['personalization_v2']==2 for x in xs)} for c in 'ABCDE'} for family in sorted({x['family'] for x in s})}
dump('condition_summary_recomputed.json',summary);dump('input_metrics_recomputed.json',metrics);dump('reductions.json',summary_reductions);dump('family_summary_recomputed.json',families)
dump('audit_2026-11-10.json',{'date':'2026-11-10','method':'offline consistency and arithmetic audit of saved records; not a new model experiment or independent rating','checks':checks,'passed':sum(checks.values()),'total':len(checks),'identical_C_E_cases':same,'historical_fault_audit':'evidence/fault/audit_results.json contains earlier 20 checks; those are not relabeled as newly executed checks'})
print(json.dumps({'passed':sum(checks.values()),'total':len(checks),'failed':[k for k,v in checks.items() if not v],'summary':summary},indent=2))
if not all(checks.values()): raise SystemExit(1)
