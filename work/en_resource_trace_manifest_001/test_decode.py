from pathlib import Path
from copy import deepcopy
import json
from decode_capture import decode, Invalid, validate_pins
W=Path(__file__).resolve().parent
P=0x100000
r={'sequence':0,'event':'reader_return','registers':dict(EIP=0x1f5592,ESP=P,EAX=1,EBX=0x200000,EBP=0x3824c0,ESI=0x210000,EDI=0x220000),'vcpu_id':'1','guest_thread_id':None,'reads':[]}
d={'sequence':1,'event':'dictionary_return','registers':dict(EIP=0x1947e9,ESP=P+0x30,EAX=0x210000,EBX=0x200000,EBP=0x3824c0),'vcpu_id':'1','guest_thread_id':None,'reads':[]}
def rd(a,v): return {'address':a,'hex':v.to_bytes(4,'little').hex()}
base={'schema_version':1,'origin':'synthetic','mode':'register_only','events':[r,d]}
stack=deepcopy(base); stack['mode']='synthetic_sparse_stack'
stack['events'][0]['reads']=[rd(P+0x2c,0x1947e9),rd(P+0x68,0x17520a),rd(P+4,P+0x20),rd(P,0x220000),rd(P+8,100),rd(P+0x20,0x230000)]
stack['events'][1]['reads']=[rd(P+0x68,0x17520a)]
fixtures=[]
def good(name,obj,check=None):
    fixtures.append((name,obj,None,check))
def bad(name,obj,expected):
    fixtures.append((name,obj,expected,None))
def changed(base,path,value):
    x=deepcopy(base); c=x
    for p in path[:-1]: c=c[p]
    c[path[-1]]=value
    return x
good('register_pair_unknown',base,lambda o:o['phase_candidate_pair_observed'] and not o['qualified_EN'])
good('sparse_stack_pair_synthetic',stack,lambda o:o['guest_bytes_supplied']==28)
good('dictionary_failure',changed(stack,['events',1,'registers','EAX'],0),lambda o:not o['observations'][-1]['dictionary_success'])
x=deepcopy(stack); x['events']=x['events'][:1]; x['events'][0]['registers']['EAX']=0; x['events'][0]['reads'].pop(); good('reader_failure_no_output',x,lambda o:o['rejected_candidates']=={'READER_FAILURE':1})
x=deepcopy(stack); x['events']=x['events'][:1]; x['events'][0]['reads']=[rd(P+0x2c,0)]; good('reject_caller_aggregate',x,lambda o:o['rejected_candidates']=={'CALLER_GUARD_MISMATCH':1} and not o['observations'])
good('empty_unknown',dict(base,events=[]),lambda o:not o['phase_candidate_pair_observed'])
bad('wrong_pc',changed(base,['events',0,'registers','EIP'],0x1f5595),'SOURCE_PHASE_PC_MISMATCH')
bad('stale_wrapper_offsets',changed(stack,['events',0,'reads',0,'address'],P+0x30),'STACK_ADDRESS_OR_ORDER_MISMATCH')
bad('stale_postcleanup_offset',changed(stack,['events',0,'reads',0,'address'],P+0x20),'STACK_ADDRESS_OR_ORDER_MISMATCH')
bad('wrong_dictionary_delta',changed(base,['events',1,'registers','ESP'],P+0x2c),'DICTIONARY_STACK_PHASE_MISMATCH')
bad('wrong_dictionary_result',changed(base,['events',1,'registers','EAX'],0x240000),'DICTIONARY_RESULT_MISMATCH')
bad('wrong_descriptor',changed(base,['events',1,'registers','EBX'],123),'INVOCATION_REGISTER_MISMATCH')
bad('thread_not_cpu',changed(base,['events',0,'guest_thread_id'],'1'),'GUEST_THREAD_MAPPING_UNVERIFIED')
bad('arbitrary_pointer_read',changed(base,['events',0,'reads'],[rd(0xf0000000,0)]),'GUEST_MEMORY_READS_DISABLED')
bad('unverified_real_stack',changed(stack,['origin'],'unattested_capture'),'STACK_DOMAIN_UNVERIFIED')
bad('read_after_guard_rejection',changed(stack,['events',0,'reads',0,'hex'],'00000000'),'READ_AFTER_REJECT_OR_UNLISTED_READ')
bad('output_after_reader_failure',changed(stack,['events',0,'registers','EAX'],0),'READ_AFTER_REJECT_OR_UNLISTED_READ')
bad('stack_wrap',changed(base,['events',0,'registers','ESP'],0xfffffff0),'ADDRESS_WRAP')
bad('negative_register',changed(base,['events',0,'registers','EBP'],-1),'U32_REQUIRED')
bad('bool_register',changed(base,['events',0,'registers','EAX'],True),'U32_REQUIRED')
bad('sequence_gap',changed(base,['events',1,'sequence'],2),'SEQUENCE_GAP')
x=deepcopy(base); x['events']=[deepcopy(r),deepcopy(r)]; x['events'][1]['sequence']=1; bad('additional_reader_ambiguity',x,'AMBIGUOUS_ADDITIONAL_READER')
x=deepcopy(base); x['events']=[deepcopy(d)]; x['events'][0]['sequence']=0; bad('orphan_dictionary_return',x,'NO_OUTSTANDING_READER')
bad('too_many_events',dict(base,events=[r]*65),'EVENT_LIMIT')
bad('extra_private_field',dict(base,unrelated_string='do not retain'),'UNLISTED_OR_MISSING_FIELDS')
bad('frame_not_yet_qualified',changed(base,['events',0,'event'],'frame_call'),'EVENT_OUTSIDE_FIRST_CAPTURE')
results=[]
for name,obj,error,check in fixtures:
    try:
        out=decode(obj)
        assert error is None,(name,'accepted invalid input')
        assert out['status']=='UNRESOLVED' and not out['runtime_ready'] and not out['qualified_EN']
        if check: assert check(out),name
        result={'name':name,'expected':'accepted but unresolved','passed':True}
    except Invalid as exc:
        assert str(exc)==error,(name,str(exc),error)
        result={'name':name,'expected':error,'passed':True}
    results.append(result)
    (W/'fixtures').mkdir(exist_ok=True)
    (W/'fixtures'/f'{name}.json').write_text(json.dumps({'input':obj,'expected_error':error,'synthetic_only':True},indent=2)+'\n',encoding='utf-8')
manifest=json.loads((W/'manifest.json').read_text())
assert validate_pins(W.parents[1],manifest)
(W/'TEST_RESULTS.json').write_text(json.dumps({'status':'PASS_OFFLINE_ONLY','tests':results,'source_pins_verified':True,'runtime_observed':False},indent=2)+'\n',encoding='utf-8')
print('PASS',len(results),'offline fixtures and pinned source files; no runtime evidence.')
