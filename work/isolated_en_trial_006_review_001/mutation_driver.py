"""Mutation checks for trial 006 (scratch copies only). Usage: mutation_driver.py SRC_TRIAL_DIR WORK_DIR REVIEW_TEST"""
import sys,os,shutil,subprocess,json
from concurrent.futures import ThreadPoolExecutor
SRC,WORK,REVIEW=sys.argv[1:4]
CAND='test_binding,test_diagnostics,test_en_chain,test_entry_probe,test_launch_budget,test_owned_integration,test_owner_orchestration,test_probe,test_provenance,test_zero_progress,test_chain_zero_progress,test_txd_phase,test_frame_trace'
M={
 'drain_successor_wrong':('probe.py',"DRAIN_CALL:(b'\\xe8\\x1e\\x70\\xeb\\xff',-4,KEEP,DRAIN)","DRAIN_CALL:(b'\\xe8\\x1e\\x70\\xeb\\xff',-4,KEEP,DRAIN+4)"),
 'frame_call_esp_delta_0':('probe.py',"FRAME_CALL:(b'\\xe8\\x8d\\x06\\x00\\x00',-4,","FRAME_CALL:(b'\\xe8\\x8d\\x06\\x00\\x00',0,"),
 'no_pushed_return_check':('probe.py',"need(self.word(after['esp'],0,'pushed_return')==pc+size,'STEP_RETURN_ADDRESS')","pass"),
 'pushed_return_wrong_value':('probe.py',"'pushed_return')==pc+size,","'pushed_return')==pc,"),
 'teardown_reinsert_always':('probe.py',"self.rearm(r,stop_packet,reinsert=keep)","self.rearm(r,stop_packet,reinsert=True)"),
 'teardown_never_truncates':('probe.py',"return self.teardown_hits<MAX_TEARDOWN_HITS","return True"),
 'transport_missing_z1_teardown':('windows_owned_transport.py',"b'Z1,1f28d5,1',b'z1,1f28d5,1'}","b'Z1,1f28d5,1'}"),
 'transport_missing_Z1_frame_ret':('windows_owned_transport.py',"b'Z1,1a1643,1',b'z1,1a1643,1',","b'z1,1a1643,1',"),
 'transport_frame_cap_25':('windows_owned_transport.py',"probe.frame_calls>24","probe.frame_calls>25"),
 'transport_memory_16384':('windows_owned_transport.py',"or probe.memory_bytes>32768):","or probe.memory_bytes>16384):"),
 'owner_no_frame_trace':('owner_controller.py',"launch_deadline,frame_trace=True)","launch_deadline)"),
 'owner_downgrade_only_dictionary':('owner_controller.py',"if record.get('result',{}).get('status') in OBSERVED_STATUS.values() and","if record.get('result',{}).get('status')=='EN_ACQUISITION_DICTIONARY_OBSERVED' and"),
 'owner_missing_partial_mapping':('owner_controller.py',",\n    'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED':'EN_DICTIONARY_OBSERVED_FRAME_UNRESOLVED'}","}"),
 'phase_c_error_as_unresolved':('probe.py',"if self.frame_trace and dictionary_done:","if False:"),
 'skip_final_trap_removal':('probe.py',"if self.traps[pc]=='installed': self.trap(pc,False)","pass"),
 'skip_final_code_check':('probe.py',"=='phase_c_final_code')==STEP_SITES[pc][0],".replace("=='","'"),"'phase_c_final_code') is not None,"),
 'frame_return_no_esp_check':('probe.py',"r['esi']==f['object'] and r['esp']==f['esp']","r['esi']==f['object']"),
 'frames_done_any_frame':('probe.py',"if f['index1'] is not None: self.frames_done+=1","self.frames_done+=1"),
 'no_unowned_stop_check_phase_c':('probe.py',"need(r['eip'] in PHASE_C_SITES and self.traps[r['eip']]=='installed','UNOWNED_STOP')","pass"),
 'no_nested_check':('probe.py',"need(self.frame is None,'NESTED_FRAME_CALL')","pass"),
 'no_frame_object_eax_check':('probe.py',"need(obj!=0 and r['eax']==obj,'FRAME_OBJECT')","need(obj!=0,'FRAME_OBJECT')"),
 'no_initial_phase_c_code_check':('probe.py',"'phase_c_initial_code')==STEP_SITES[pc][0],","'phase_c_initial_code') is not None,"),
 'drain_index_unchecked':('probe.py',"need(index in (0,1,2),'DRAIN_INDEX')","pass"),
 'return_without_call_terminal':('probe.py',"event['without_observed_call']=True; return","need(False,'RET_WITHOUT_CALL')"),
 'activate_scope_missing_new_item':('activate.py',"'post_dictionary_frame_trace_0x1A163E_0x1A1643_0x1833FD_0x1F28D5_3_frames_max24_frames_72_drains_32_teardowns_metadata_only',",""),
 'max_events_phase_c_halved':('probe.py',"PHASE_C_EVENTS=2*(2*MAX_FRAME_CALLS","PHASE_C_EVENTS=(2*MAX_FRAME_CALLS"),
 'max_wire_262144':('probe.py',"MAX_WIRE=524288","MAX_WIRE=262144"),
 'd1_regression':('probe.py',"        dictionary_done=False  # bound before any failure can reach the except clause\n",""),
 'teardown_budget_31':('probe.py',"MAX_TEARDOWN_HITS=32","MAX_TEARDOWN_HITS=31"),
}
def apply(name):
    f,old,new=M[name]; d=os.path.join(WORK,'mut_'+name)
    shutil.rmtree(d,ignore_errors=True); shutil.copytree(SRC,d)
    for root,_,files in os.walk(d):
        for x in files: os.chmod(os.path.join(root,x),0o644)
    shutil.copy(REVIEW,d)
    p=os.path.join(d,f); b=open(p,'rb').read(); crlf=b'\r\n' in b
    o=old.replace('\n','\r\n') if crlf else old; n=new.replace('\n','\r\n') if crlf else new
    assert b.count(o.encode())==1,(name,b.count(o.encode()))
    open(p,'wb').write(b.replace(o.encode(),n.encode()))
    return d
def suite(d,mods):
    out=subprocess.run([sys.executable,'-B',os.path.join(os.path.dirname(os.path.abspath(__file__)),'run_suite.py'),mods],cwd=d,capture_output=True,text=True,timeout=900)
    return json.loads(out.stdout.strip().splitlines()[-1])
JL=os.environ.get('MUT_JSONL')
done={}
if JL and os.path.exists(JL):
    for line in open(JL):
        x=json.loads(line); done[x['name']]=x
if '_baseline' in done: B,BR=done['_baseline']['B'],done['_baseline']['BR']
else:
    base=os.path.join(WORK,'_baseline'); shutil.rmtree(base,ignore_errors=True); shutil.copytree(SRC,base); shutil.copy(REVIEW,base)
    B=suite(base,CAND); BR=suite(base,'test_review_006')
    if JL: open(JL,'a').write(json.dumps({'name':'_baseline','B':B,'BR':BR})+'\n')
def one(name):
    d=apply(name); c=suite(d,CAND); r=suite(d,'test_review_006')
    v={'candidate_killed':set(c['bad'])!=set(B['bad']),'candidate_new_failures':sorted(set(c['bad'])-set(B['bad']))[:4],
                 'review_killed':set(r['bad'])!=set(BR['bad']),'review_new_failures':sorted(set(r['bad'])-set(BR['bad']))[:4]}
    if JL: open(JL,'a').write(json.dumps({'name':name,'v':v})+'\n')
    shutil.rmtree(d,ignore_errors=True)
    return name,v
todo=[n for n in M if n not in done]
with ThreadPoolExecutor(int(os.environ.get('MUT_WORKERS','6'))) as ex: res=dict(ex.map(one,todo))
res.update({n:done[n]['v'] for n in M if n in done})
print(json.dumps({'baseline_candidate':B,'baseline_review':BR,'mutations':res},indent=1))
