"""Execute actual Passport code, show historical answer with current review.
No model calls. python run_demo.py --case C002 --condition E
"""
import argparse,json,importlib.util
from pathlib import Path
from datetime import date
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--case',default='C002');p.add_argument('--condition',choices=list('ABCDE'),default='E');p.add_argument('--data',default=str(root.parent/'Numem_O3_Package/evidence/main'));p.add_argument('--output',default='demo_output');a=p.parse_args()
data=Path(a.data);load=lambda n:json.loads((data/n).read_text())
spec=importlib.util.spec_from_file_location('core',root/'passport_core_snapshot.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
ps,ts=core.lookup_tables(load('personas_original.json'),load('tasks_original.json'))
record=next(r for r in load('source_records_75.json') if r['case_id']==a.case and r['condition']==a.condition)
rebuilt=core.build_passport(ps[record['persona_id']],ts[a.case],a.condition,record['settings'],record['repetition'],date.fromisoformat(record['as_of']))
assert rebuilt['agent_input']==record['agent_input'] and rebuilt['disclosure_log']==record['disclosure_log']
review=next(r for r in json.loads((root/'full_response_review_75.json').read_text()) if r['run_id']==record['run_id'])
packet={'mode':'EXECUTED_PASSPORT_WITH_HISTORICAL_RESPONSE','new_api_calls':0,'rebuilt_passport':rebuilt,'historical_response':record['model_response'],'current_review':review}
if 'response_representation' in record:
    packet['response_representation'] = record['response_representation']
    packet['original_response_sha256'] = record['original_response_sha256']
out=Path(a.output);out.mkdir(parents=True,exist_ok=True);(out/'demo_evidence.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2))
print('LIVE LOCAL CODE: Passport reconstructed; exact historical payload match.')
print('Disclosed IDs:',', '.join(rebuilt['disclosed_memory_ids']) or '(none)')
print(json.dumps(rebuilt['agent_input']['personal_context'],ensure_ascii=False,indent=2))
print('\n' + record.get('response_representation', 'HISTORICAL MODEL RESPONSE (not newly generated):') + '\n' + record['model_response'])
print('\nCURRENT v3 REVIEW:',f"Task completion {review['T_v3']}/2 | Personalization {review['P_v3']}/2\n{review['decision_en']}")
print('Evidence saved:',out/'demo_evidence.json')
