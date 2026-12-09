"""Offline integration checks. Injected clients are test doubles, never model evidence.
Usage: python validate_workflow.py --notebook PATH --out PATH
"""
import argparse,ast,base64,contextlib,copy,hashlib,io,json,os,runpy,socket,tempfile,zipfile
from pathlib import Path
from datetime import date
from types import SimpleNamespace

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--notebook',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
 notebook=Path(a.notebook).resolve();out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
 nb=json.loads(notebook.read_text());checks=[]
 def check(name,ok,detail=''):
  checks.append({'check':name,'passed':bool(ok),'detail':detail});assert ok,name
 def rejects(name,fn,typ=(ValueError,RuntimeError)):
  try:fn()
  except typ as e:check(name,True,type(e).__name__);return
  check(name,False,'not rejected')
 def blocked(*args,**kwargs):raise RuntimeError('Network disabled for offline validation')
 old_connect=socket.socket.connect;socket.socket.connect=blocked
 cwd=Path.cwd()
 try:
  with tempfile.TemporaryDirectory(prefix='numem-verify-') as temp,contextlib.redirect_stdout(io.StringIO()) as log:
   os.chdir(temp);g={'__name__':'numem_offline_validation'}
   for i in [2,4,6,8,10]:
    exec(compile(''.join(nb['cells'][i]['source']),f'notebook-cell-{i}','exec'),g)
    check(f'notebook_top_cell_{i}_executes',True)
   root=g['NUMEM_ROOT'];source_hash={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'data').glob('*.json')}
   # UI widget callbacks execute in the local kernel; browser rendering is not claimed.
   demo=g['numem_demo'];demo['case'].value='C205';demo['left'].value='D';demo['right'].value='E'
   check('replay_selection_callback',all(r['case_id']=='C205' for r in demo['selected']()))
   demo['export'].click();check('replay_export',len(list((root/'data').glob('Numem_Demo_*.zip')))==1)
   nt=g['numem_new_task'];nt['generate'].click();pv=copy.deepcopy(nt['state']['preview'])
   check('preview_saved_without_api',pv is not None and pv['new_api_calls']==0 and Path(nt['state']['path']).exists())
   nt['prompt'].value+=' Please keep the explanation concise.';check('changed_input_invalidates_preview',nt['state']['preview'] is None)
   nt['generate'].click();pv=copy.deepcopy(nt['state']['preview']);check('changed_input_regenerates_preview',pv is not None)
   newmod=runpy.run_path(str(root/'modules/Numem_NewTask_Main.py'));exe=g['execution_module'];core=newmod['CORE']
   corpus,taskbook,records=newmod['load_sources'](root/'data');ps,ts=core['lookup_tables'](corpus,taskbook)
   fields=['agent_input','disclosure_log','selected_memory_ids','disclosed_memory_ids','instructions']
   check('all_75_historical_payloads_exact',all(all(core['build_passport'](ps[r['persona_id']],ts[r['case_id']],r['condition'],r['settings'],r['repetition'],date.fromisoformat(r['as_of']))[f]==r[f] for f in fields) for r in records))
   for r in records:
    if r['condition'] in 'CDE':check('preview_'+r['run_id'],newmod['build_preview'](ps[r['persona_id']],ts[r['case_id']]['family'],ts[r['case_id']]['prompt'],ts[r['case_id']]['fixed_facts'],r['condition'],r['as_of'])['agent_input']==r['agent_input'])
   bad=copy.deepcopy(pv);bad['model_request']['input']+=' ';rejects('request_hash_tamper_rejected',lambda:exe['LIVE']['check'](bad))
   for field,value in [('model','invalid'),('store',True),('max_output_tokens',100)]:
    bad=copy.deepcopy(pv);bad['model_request'][field]=value;bad['request_sha256']=exe['LIVE']['digest'](bad['model_request']);rejects('settings_'+field+'_rejected',lambda:exe['LIVE']['check'](bad))
   calls=[]
   class Response:
    output_text='TEST DOUBLE ONLY. No generated model answer.';id='mock-not-real';model='test-double';status='completed';usage=None
    def model_dump(self):return {'test_double':True,'status':self.status,'output_text':self.output_text}
   class API:
    def create(self,**kw):calls.append(kw);return Response()
   factory=lambda:SimpleNamespace(responses=API())
   first=exe['execute_and_audit'](pv,root/'test_only',factory)
   check('injected_success_logged',first['row']['run_status']=='completed' and len(calls)==1)
   second=exe['execute_and_audit'](pv,root/'test_only',factory)
   check('exact_request_reused_no_second_call',second['new_api_attempts']==0 and len(calls)==1)
   check('audit_archive_has_linked_records',{'preview.json','attempt.json','response.json','constraint_audit.json','execution_summary.json'}<=set(zipfile.ZipFile(first['archive']).namelist()))
   class FailAPI:
    def create(self,**kw):raise RuntimeError('test secret must not appear in saved error')
   failed=exe['execute_and_audit'](pv,root/'test_fail',lambda:SimpleNamespace(responses=FailAPI()))
   check('injected_api_error_safely_logged',failed['row']['run_status']=='api_error' and 'test secret' not in json.dumps(failed['row']['error']))
   class IncompleteAPI:
    def create(self,**kw):r=Response();r.status='incomplete';return r
   incomplete=exe['execute_and_audit'](pv,root/'test_incomplete',lambda:SimpleNamespace(responses=IncompleteAPI()))
   check('incomplete_not_scored_as_success',incomplete['row']['run_status']=='model_incomplete' and incomplete['row']['quality_score'] is None)
   locked=root/'test_locked'/pv['request_sha256'];locked.mkdir(parents=True);(locked/'attempt.json').write_text('{}')
   rejects('unresolved_attempt_no_auto_retry',lambda:exe['execute_and_audit'](pv,locked.parent,factory))
   def fail_factory():raise RuntimeError('missing dependency test')
   rejects('factory_failure_propagates_before_attempt',lambda:exe['execute_and_audit'](pv,root/'test_factory',fail_factory))
   check('factory_failure_has_no_attempt_log',not list((root/'test_factory').rglob('attempt.json')))
   persona=copy.deepcopy(ps['P001']);task=ts['C001'];settings=records[0]['settings'];persona['memories'][0]['policy']='deny'
   denied=core['build_passport'](persona,task,'C',settings);check('selected_denied_memory_not_disclosed','M001' in denied['selected_memory_ids'] and 'M001' not in denied['disclosed_memory_ids'])
   check('B_control_bypasses_deny','M001' in core['build_passport'](persona,task,'B',settings)['disclosed_memory_ids'])
   persona['memories'][0]['policy']='allow';persona['memories'][0]['valid_until']='2026-10-21';check('expired_memory_excluded','M001' not in core['build_passport'](persona,task,'C',settings,as_of=date(2026,10,22))['disclosed_memory_ids'])
   persona['memories'][0]['valid_until']='2026-10-22';check('valid_until_inclusive','M001' in core['build_passport'](persona,task,'C',settings,as_of=date(2026,10,22))['disclosed_memory_ids'])
   persona['memories'][0]['valid_from']='2026-10-23';check('future_memory_excluded','M001' not in core['build_passport'](persona,task,'C',settings,as_of=date(2026,10,22))['disclosed_memory_ids'])
   persona=copy.deepcopy(ps['P001']);persona['memories'][0]['status']='inactive';check('inactive_memory_excluded','M001' not in core['build_passport'](persona,task,'C',settings)['disclosed_memory_ids'])
   g['export_snapshot'](None);snap=next(Path(temp).glob('Numem_Main_Snapshot_*.zip'));dest=Path(temp)/'roundtrip';g['restore_bytes'](snap.read_bytes(),dest)
   check('snapshot_roundtrip_byte_match',all((dest/p.relative_to(root)).read_bytes()==p.read_bytes() for p in root.rglob('*') if p.is_file()))
   check('original_data_unchanged',all(hashlib.sha256((root/n).read_bytes()).hexdigest()==h for n,h in source_hash.items()))
   check('historical_cells_remain_disabled',all(not any(line.strip() and not line.lstrip().startswith('#') for line in ''.join(c['source']).splitlines()) for c in nb['cells'][12:] if c['cell_type']=='code'))
   # Archive is intentionally not retained: it contains injected mock responses.
 finally:os.chdir(cwd);socket.socket.connect=old_connect
 result={'verification':'LOCAL_KERNEL_EXECUTION_WITH_NETWORK_BLOCKED','real_api_calls':0,'test_double_attempts':3,'successful_test_double_calls':len(calls),'checks':checks,'passed':sum(x['passed'] for x in checks),'total':len(checks),'limits':['No browser/Colab rendering verification','No fresh Groq authentication or live response','Injected responses are software fixtures, excluded from research results']}
 (out/'workflow_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
