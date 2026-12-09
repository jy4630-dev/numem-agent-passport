"""Local walkthrough of the archived Numem experiment, with no network access."""
from pathlib import Path
from copy import deepcopy
from datetime import date
import json
import passport_core_snapshot as core

ROOT = Path(__file__).resolve().parent
def load(name):
    return json.loads((ROOT / 'data' / (name + '.json')).read_text(encoding='utf-8'))

def show(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))

def save(name, obj):
    path = ROOT / 'exports' / (name + '.json')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
    return path

personas, tasks = core.lookup_tables(load('personas_original'), load('tasks_original'))
archive = load('source_records_75')
reviews = {r['run_id']:r for r in load('full_response_review_75')}

def build(r, persona):
    return core.build_passport(persona, tasks[r['case_id']], r['condition'],
                               r['settings'], r['repetition'], date.fromisoformat(r['as_of']))

def envelope(passport, original):
    request = deepcopy(original)  # retain historical API settings
    request['instructions'] = passport['instructions']
    request['input'] = json.dumps(passport['agent_input'], ensure_ascii=False, sort_keys=True)
    return request

def dinner(condition, dessert_policy=None):
    r = next(r for r in archive if r['case_id']=='C002' and r['condition']==condition)
    persona = deepcopy(personas[r['persona_id']])
    if dessert_policy is not None:
        assert condition=='E' and dessert_policy in {'allow','deny'}
        next(m for m in persona['memories'] if m['memory_id']=='M014')['policy']=dessert_policy
    p = build(r, persona)
    request = envelope(p,r['model_request'])
    historical = dessert_policy is None
    if historical:
        assert request == r['model_request'] and p['disclosure_log'] == r['disclosure_log']
    return {'mode':'historical_reconstruction' if historical else 'local_policy_preview',
            'new_model_calls':0, 'source_run_id':r['run_id'], 'task':tasks[r['case_id']],
            'edit':None if historical else {'memory_id':'M014','policy':dessert_policy},
            'selected_memory_ids':p['selected_memory_ids'], 'disclosed_memory_ids':p['disclosed_memory_ids'],
            'disclosure_decisions':p['disclosure_log'],'exact_request':request,
            'saved_response':r['model_response'] if historical else None,
            'historical_review':reviews[r['run_id']] if historical else None}

def fault():
    finding = next(f for f in load('findings_7') if f['mode']=='low_confidence')
    record = next(r for r in load('source_records_7') if r['run_id']==finding['run_id'])
    return {'mode':'historical_fault_replay','new_model_calls':0,'finding':finding,'saved_record':record}

def audit():
    for r in archive:
        p = build(r,personas[r['persona_id']])
        assert p['disclosure_log']==r['disclosure_log'] and p['agent_input']==r['agent_input']
        assert envelope(p,r['model_request'])==r['model_request']
    print(f'{len(archive)} archived requests and disclosure logs matched. New model calls: 0.')
