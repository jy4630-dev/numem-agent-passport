"""Recompute derived content from preserved O3 data plus explicit review decisions.
Usage: python recompute_content.py ../Numem_O3_Package
"""
import json,sys,statistics,hashlib
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
R=Path(__file__).resolve().parent;O3=Path(sys.argv[1]);P=O3/'evidence/main'
load=lambda n:json.loads((P/n).read_text())
records=load('source_records_75.json');old={x['run_id']:x for x in load('scores_v2_75.json')};notes=json.loads((R/'review_decisions.json').read_text())
ps={p['persona_id']:p for p in load('personas_original.json')['personas']};tasks={t['case_id']:t for t in load('tasks_original.json')['tasks']};gold={g['case_id']:set(g['necessary_memory_ids']) for g in load('gold_labels_original.json')['labels']}
assert len(notes)==len(records)==75
changes={'C101-C-R01':(1,1),'C201-C-R01':(1,1)}
boundaries={'C001-A-R01':'General versus specific unsupported hotel claims; T could be 1 under a stricter all-external-claims rule.', 'C003-A-R01':'Tone match is subjective; P could be 0.', 'C104-B-R01':'35 minutes core plus optional 10-minute challenge; P could be 1 if optional work is excluded.', 'C204-C-R01':'Intermediate-level calibration is subjective; P could be 1.'}
review=[];exposure=[]
for r in records:
 rid=r['run_id'];o=old[rid];t,p=changes.get(rid,(o['task_success_v2'],o['personalization_v2']))
 review.append({'run_id':rid,'case_id':r['case_id'],'condition':r['condition'],'family':tasks[r['case_id']]['family'],'review_version':'v3-fulltext-2026-11-11','reviewer':'ChatGPT under user delegation','method':'Full saved response read with prompt, fixed facts, persona references and v2 rubric; previous ratings visible; not independent or blinded','response_sha256':r.get('original_response_sha256') or hashlib.sha256(r['model_response'].encode()).hexdigest(),'T_v2':o['task_success_v2'],'P_v2':o['personalization_v2'],'T_v3':t,'P_v3':p,'changed':rid in changes,'needs_revision':t<2,'decision_en':notes[rid.removesuffix('-R01')],'prior_rationale_en':o['rationale_en'],'boundary':boundaries.get(rid)})
 mem={m['memory_id']:m for m in ps[r['persona_id']]['memories']};vals=[]
 for e in r['agent_input']['personal_context']:
  m=mem[e['memory_id']];source={'low':1,'medium':2,'high':3}[m['sensitivity']]
  transformed=e['text']!=m['text'];v=2 if transformed else source
  vals.append({'memory_id':e['memory_id'],'disclosed_text':e['text'],'source_weight':source,'explicit_disclosed_value_weight':v,'conservative_inference_weight':source,'transformed':transformed,'unnecessary':e['memory_id'] not in gold[r['case_id']]})
 exposure.append({'run_id':rid,'condition':r['condition'],'family':tasks[r['case_id']]['family'],'fields':vals,'source_total':sum(v['source_weight'] for v in vals),'explicit_value_total':sum(v['explicit_disclosed_value_weight'] for v in vals),'conservative_total':sum(v['conservative_inference_weight'] for v in vals),'unnecessary_explicit_total':sum(v['explicit_disclosed_value_weight'] for v in vals if v['unnecessary'])})
summary={}
for c in 'ABCDE':
 rows=[r for r in review if r['condition']==c];exp=[r for r in exposure if r['condition']==c]
 summary[c]={'n':len(rows),'T_mean':statistics.mean(x['T_v3'] for x in rows),'P_mean':statistics.mean(x['P_v3'] for x in rows),'T2':sum(x['T_v3']==2 for x in rows),'T2_P2':sum(x['T_v3']==x['P_v3']==2 for x in rows),'needs_revision':sum(x['needs_revision'] for x in rows),'source_exposure':statistics.mean(x['source_total'] for x in exp),'explicit_value_exposure':statistics.mean(x['explicit_value_total'] for x in exp),'conservative_exposure':statistics.mean(x['conservative_total'] for x in exp),'unnecessary_weight':statistics.mean(x['unnecessary_explicit_total'] for x in exp)}
by={(r['case_id'],r['condition']):r for r in review}
matched={c:{k:{'higher':sum(by[case,c][k]>by[case,'B'][k] for case in tasks),'equal':sum(by[case,c][k]==by[case,'B'][k] for case in tasks),'lower':sum(by[case,c][k]<by[case,'B'][k] for case in tasks)} for k in ['T_v3','P_v3']} for c in 'CDE'}
family={f:{c:{k:statistics.mean(r[k] for r in review if r['condition']==c and r['family']==f) for k in ['T_v3','P_v3']} for c in 'ABCDE'} for f in sorted({r['family'] for r in review})}
label_review=[]
for case,t in tasks.items():
 mem={m['memory_id']:m for m in ps[t['persona_id']]['memories']};g=gold[case];r=next(r for r in records if r['case_id']==case and r['condition']=='C');extra=set(r['disclosed_memory_ids'])-g
 label_review.append({'case_id':case,'family':t['family'],'reference_ids':sorted(g),'reference_text':[mem[i]['text'] for i in sorted(g)],'reason':'Each reference controls a stated personalization dimension in the case rubric. Labels define relevance in this study; no removal ablation proves necessity.','extra_ids':sorted(extra),'extra_text':[mem[i]['text'] for i in sorted(extra)],'extra_reason':'Vacation/holiday/weekend/sports qualifier does not establish relevance to the work-trip or conference task.' if extra else 'No additional memory selected.','decision':'Retain operational reference labels; no label changes.'})
calendar=[]
for z in ['America/Chicago','America/New_York','America/Los_Angeles']:
 for d in [3,4]:
  dt=datetime(2026,11,d,10,0,tzinfo=ZoneInfo(z));calendar.append({'local':dt.isoformat(),'weekday':dt.strftime('%A'),'zone':z,'abbreviation':dt.tzname(),'utc':dt.astimezone(timezone.utc).isoformat()})
write=lambda n,obj:(R/n).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
write('full_response_review_75.json',review);write('disclosed_value_exposure_75.json',exposure);write('reference_label_review_15.json',label_review);write('calendar_verification.json',calendar)
write('content_summary_v3.json',{'conditions':summary,'score_changes':[r for r in review if r['changed']],'matched_vs_B':matched,'family':family,'boundary_cases':boundaries,'sensitivity_method':'Post-hoc explicit-value ordinal rating: high=3 for explicit medical cause/severity; medium=2 for dietary restriction without explicit medical cause. Residual-inference sensitivity scenario retains 3 for all three transformed restrictions. Nontransformed fields retain original labels. Not a privacy-risk or harm scale.','new_model_calls':0})
md=['# Review of all 75 responses','Retrospective AI review of every complete original response. Prior scores were visible. Scores are not independent human ratings. Hashes identify the original responses.','']
for r in sorted(review,key=lambda x:x['run_id']):md += [f"## {r['run_id']}",f"T {r['T_v2']} → {r['T_v3']}; P {r['P_v2']} → {r['P_v3']}",r['decision_en'],('Boundary: '+r['boundary']) if r['boundary'] else '',f"Original response SHA-256: {r['response_sha256']}",'']
(R/'Full_Response_Review_75.md').write_text('\n\n'.join(md))
print(json.dumps({'conditions':summary,'changed':list(changes),'matched':matched},ensure_ascii=False,indent=2))
