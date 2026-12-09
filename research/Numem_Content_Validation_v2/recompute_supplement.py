"""Offline supplement: python recompute_supplement.py PATH_TO_O3_PACKAGE [OUTPUT_DIR]."""
import sys,json,statistics,importlib.util
from pathlib import Path
from datetime import date
from copy import deepcopy
root=Path(__file__).resolve().parent
p=Path(sys.argv[1])/'evidence/main';out=Path(sys.argv[2]) if len(sys.argv)>2 else root
out.mkdir(parents=True,exist_ok=True)
load=lambda n:json.loads((p/n).read_text())
spec=importlib.util.spec_from_file_location('passport_core',root/'passport_core_snapshot.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
corpus=load('personas_original.json');taskbook=load('tasks_original.json');gold=load('gold_labels_original.json');records=load('source_records_75.json');scores=load('scores_v2_75.json')
ps,ts=m.lookup_tables(corpus,taskbook)
validation=m.validate_research_inputs(corpus,taskbook,gold)
comparisons=[];rows=[]
for r in records:
 rebuilt=m.build_passport(ps[r['persona_id']],ts[r['case_id']],r['condition'],r['settings'],r['repetition'],date.fromisoformat(r['as_of']))
 fields=['agent_input','disclosure_log','selected_memory_ids','disclosed_memory_ids','instructions']
 comparisons.append({'run_id':r['run_id'],'match':all(rebuilt[k]==r[k] for k in fields)})
 rows.append(m.case_metrics(r,taskbook,gold,corpus))
invalid=deepcopy(corpus);del invalid['personas'][0]['memories'][0]['confidence']
try:m.validate_research_inputs(invalid,taskbook,gold);invalid_result='NOT_REJECTED'
except ValueError as e:invalid_result=str(e)
summary={c:{key:statistics.mean(x[key] for x in rows if x['condition']==c) for key in ['unnecessary_count','unnecessary_sensitive_weight','total_sensitive_weight']} for c in 'ABCDE'}
by={(s['case_id'],s['condition']):s for s in scores}
matched={c:{k:{'higher':sum(by[case,c][k]>by[case,'B'][k] for case in ts),'equal':sum(by[case,c][k]==by[case,'B'][k] for case in ts),'lower':sum(by[case,c][k]<by[case,'B'][k] for case in ts)} for k in ['task_success_v2','personalization_v2']} for c in 'CDE'}
result={'source':'O3 main records and the core embedded in Numem_Main_Consolidated.ipynb','weights':m.SENSITIVITY_WEIGHT,'definition':'Sum original memory sensitivity weights over disclosed IDs; unnecessary weights exclude reference IDs. E retains original weight for transformed IDs. This proxy is not a value-level risk measure.','validation':validation,'rebuilt_passports':comparisons,'all_75_match':all(x['match'] for x in comparisons),'invalid_case_rejection':invalid_result,'condition_exposure_means':summary,'matched_quality_counts_vs_B':matched,'per_run_exposure':rows}
(out/'technical_supplement.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
assert result['all_75_match'] and invalid_result!='NOT_REJECTED'
print(json.dumps({k:v for k,v in result.items() if k not in ['per_run_exposure','rebuilt_passports']},indent=2))
