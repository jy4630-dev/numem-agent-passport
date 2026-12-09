"""Numem integrated evidence demo v1. Existing main notebook continuation.
Reads O3 output, never calls a model or mutates original records.
"""
import json, hashlib, html, io, zipfile
from pathlib import Path
from datetime import datetime, timezone
import ipywidgets as w
from IPython.display import display, HTML, clear_output

def load_project(directory):
    p=Path(directory)
    names=['source_records_75.json','source_records_7.json','scores_v2_75.json','findings_7.json','tasks_original.json','O3_working_status.json']
    hashes=json.loads((p/'O3_file_hashes.json').read_text(encoding='utf-8'))
    for n in names:
        if n not in hashes or hashlib.sha256((p/n).read_bytes()).hexdigest()!=hashes[n]:
            raise ValueError('File mismatch: '+n+'; use the original O3 output directory. ')
    data={n:json.loads((p/n).read_text(encoding='utf-8')) for n in names}
    records=data[names[0]];faults=data[names[1]];scores=data[names[2]]
    assert len(records)==75 and len(faults)==7 and len(scores)==75
    assert len({r['run_id'] for r in records+faults})==82
    assert {r['run_id'] for r in scores}=={r['run_id'] for r in records}
    return p,data

def esc(v):return html.escape(str(v))
def pre(v):
    if not isinstance(v,str):v=json.dumps(v,ensure_ascii=False,indent=2)
    return '<pre style="white-space:pre-wrap;overflow-wrap:anywhere;max-height:480px;overflow:auto;border:1px solid #ddd;padding:12px">'+esc(v)+'</pre>'
def table(headers,rows):
    return '<table style="border-collapse:collapse;width:100%"><thead><tr>'+''.join('<th style="border:1px solid #ddd;padding:8px;text-align:left">'+esc(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td style="border:1px solid #ddd;padding:8px;vertical-align:top">'+esc(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'

def launch(directory):
    project,data=load_project(directory)
    records=data['source_records_75.json'];faults=data['source_records_7.json'];scores={r['run_id']:r for r in data['scores_v2_75.json']}
    findings={r['run_id']:r for r in data['findings_7.json']};tasks={r['case_id']:r for r in data['tasks_original.json']['tasks']}
    cases=sorted(tasks);index={(r['case_id'],r['condition']):r for r in records}
    labels={'A':'A No personal context','B':'B Full eligible profile','C':'C Selected text','D':'D Selected with provenance','E':'E Selected text with rewriting'}
    case=w.Dropdown(options=cases,value='C002',description='Task')
    left=w.Dropdown(options=[(v,k) for k,v in labels.items()],value='B',description='First condition')
    right=w.Dropdown(options=[(v,k) for k,v in labels.items()],value='C',description='Second condition')
    task_out=w.Output();comparison=w.Output();answers=w.HBox(layout=w.Layout(width='100%'))
    details=w.Output();notes=w.Output()
    def selected():return [index[(case.value,c)] for c in (left.value,right.value)]
    def render(*args):
        rs=selected()
        with task_out:
            clear_output();t=tasks[case.value]
            display(HTML('<h3>'+esc(case.value)+' '+esc(t['family'])+'</h3><p>'+esc(t['prompt'])+'</p>'+pre(t['fixed_facts'])))
        rows=[]
        for r in rs:
            s=scores[r['run_id']];usage=r.get('usage') or {}
            rows.append([labels[r['condition']],len(r['disclosed_memory_ids']),usage.get('input_tokens','unrecorded'),s['task_success_v2'],s['personalization_v2'],s['combined_v2']])
        with comparison:
            clear_output();display(HTML(table(['Condition','Memories sent','Input tokens','Task completion /2','Personalization P /2','Total  /4'],rows)))
            if rs[0]['model_request']==rs[1]['model_request']:display(HTML('<p><b>The requests are identical: Output differences cannot be attributed to different inputs. </b></p>'))
        panels=[]
        for r in rs:
            s=scores[r['run_id']]
            body='<h3>'+esc(labels[r['condition']])+'</h3><h4>Personal context sent to the model</h4>'+pre(r['agent_input']['personal_context'])+'<h4>Saved model answer</h4>'+pre(r['model_response'])+'<h4>Historical v2 review rationale</h4>'+pre(s['rationale_en'])
            panels.append(w.HTML(body,layout=w.Layout(width='50%',padding='10px')))
        answers.children=panels
        with details:
            clear_output()
            for r in rs:
                display(HTML('<h3>'+esc(r['run_id'])+'</h3>'+table(['Memory ID','Action','Reason','Disclosed text'],[[x.get('memory_id'),x.get('action'),x.get('reason'),x.get('disclosed_text') or '—'] for x in r['disclosure_log']])+'<h4>Complete request</h4>'+pre(r['model_request'])))
        with notes:
            clear_output();display(HTML('<p>Historical experiment replay; Scores use the v2 AI working version, Independent human review is pending. Input reduction does not quantify privacy risk, Read task quality separately from the total score. </p>'))
    for item in (case,left,right):item.observe(render,names='value')
    # The user can replay saved fault observations without altering fixtures.
    fd=w.Dropdown(options=[(f['label'],f['run_id']) for f in data['findings_7.json']],description='Fault type',layout=w.Layout(width='500px'))
    fo=w.Output()
    def render_fault(*args):
        r=next(r for r in faults if r['run_id']==fd.value);f=findings[r['run_id']]
        same=[x['run_id'] for x in faults if x['run_id']!=r['run_id'] and x['model_request']==r['model_request']]
        with fo:
            clear_output();display(HTML('<h3>'+esc(f['label'])+'</h3><h4>Observation</h4>'+pre(f['finding'])+'<h4>Personal context sent to the model</h4>'+pre(r['agent_input']['personal_context'])+'<h4>Complete saved answer</h4>'+pre(r['model_response'])+'<h4>Complete request</h4>'+pre(r['model_request'])))
            if same:display(HTML('<p><b>Identical request in: </b>'+esc(', '.join(same))+'</p>'))
    fd.observe(render_fault,names='value')
    export=w.Button(description='Export selected evidence',button_style='success');export_out=w.Output()
    def export_selected(_):
        with export_out:
            clear_output();rs=selected();fr=next(r for r in faults if r['run_id']==fd.value)
            stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f');path=project/('Numem_Demo_'+stamp+'.zip')
            packet={'mode':'SAVED_REAL_EXPERIMENT_REPLAY','new_api_calls':0,'case_id':case.value,'main_records':rs,'scores':[scores[r['run_id']] for r in rs],'fault_record':fr,'fault_finding':findings[fd.value],'source_directory':project.name,'created_at_utc':datetime.now(timezone.utc).isoformat()}
            with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
                z.writestr('demo_evidence.json',json.dumps(packet,ensure_ascii=False,indent=2))
                z.writestr('README.txt','Historical experiment replay; No new API calls. Requests and answers come from the O3 records. AI scoring was not independently reviewed by a human. This archive contains the selected records; See the complete research archive in O3 ZIP. ')
            try:
                from google.colab import files
                files.download(str(path))
            except ImportError:
                from IPython.display import FileLink
                display(FileLink(str(path)))
            print('Evidence exported: ',path.name)
    export.on_click(export_selected)
    tabs=w.Tab(children=[w.VBox([w.HBox([case,left,right]),task_out,comparison,answers,notes]),w.VBox([fd,fo]),details])
    for i,t in enumerate(['Compare tasks and answers','Replay fault probes','Disclosure log']):tabs.set_title(i,t)
    render();render_fault()
    display(HTML('<h2>Numem Agent Passport</h2><p><b>82 saved experimental records · offline replay · 0 new API calls</b></p><p>Default: C002 dinner task, B full profile versus C selected text; Choose among 15 tasks and five conditions. This view replays saved answers. No rating is required. </p>'),tabs,export,export_out)
    demo_status={'module':'integrated_demo_v1','mode':'SAVED_REAL_EXPERIMENT_REPLAY','main_records':75,'fault_records':7,'new_api_calls':0,'research_data_modified':False,'independent_human_review':False,'formal_acceptance':'NOT_DECLARED','next_step':'Separate-version new-task input and controlled payload preview within the same notebook'}
    statuspath=project/('demo_session_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')+'.json');statuspath.write_text(json.dumps(demo_status,ensure_ascii=False,indent=2),encoding='utf-8')
    return {'project':project,'case':case,'left':left,'right':right,'fault':fd,'export':export,'status':demo_status,'selected':selected}

if __name__=='__main__':
    directory=globals().get('O3_OUTPUT_DIR')
    if not directory:raise ValueError('Provide  o3_result["output_dir"]; Earlier experiments do not need to be rerun. ')
    NUMEM_DEMO=launch(directory)
