"""Pure offline first-capture decoder. No process, socket, device, or memory API.
Sparse-stack mode is deliberately limited to synthetic fixtures until mapped-stack
provenance exists. No output from this module can qualify EN or runtime readiness.
"""
from collections import Counter
import hashlib, json
from pathlib import Path

class Invalid(ValueError): pass

def require(condition, reason):
    if not condition: raise Invalid(reason)

def u32(x):
    require(type(x) is int and 0 <= x <= 0xffffffff, 'U32_REQUIRED')
    return x

def add(a, b):
    u32(a); require(0 <= a+b <= 0xffffffff, 'ADDRESS_WRAP')
    return a+b

def exact_keys(obj, keys):
    require(type(obj) is dict and set(obj)==set(keys), 'UNLISTED_OR_MISSING_FIELDS')

def validate_pins(root, manifest):
    """Reads only individually pinned analysis files, never a disk/config/save."""
    for rel, expected in manifest['source_pins'].items():
        path=Path(root)/rel
        require(hashlib.sha256(path.read_bytes()).hexdigest()==expected, 'SOURCE_PIN_MISMATCH:'+rel)
    return True

REGS={'reader_return':{'EIP','ESP','EAX','EBX','EBP','ESI','EDI'},
      'dictionary_return':{'EIP','ESP','EAX','EBX','EBP'}}
PCS={'reader_return':0x1f5592,'dictionary_return':0x1947e9}

# Input read records are offline evidence, NOT memory read instructions.
def stack_decode(event, regs, reads):
    for read in reads:
        exact_keys(read, {'address','hex'})
        u32(read['address'])
        require(type(read['hex']) is str and len(read['hex'])==8, 'EXACT_DWORD_REQUIRED')
        try: require(len(bytes.fromhex(read['hex']))==4, 'EXACT_DWORD_REQUIRED')
        except ValueError: raise Invalid('INVALID_HEX')
    p=regs['ESP']; used=0; vals={}
    def take(offset, expected=None):
        nonlocal used
        require(used<len(reads), 'MISSING_STACK_FIELD')
        r=reads[used]; used+=1
        require(r['address']==add(p,offset), 'STACK_ADDRESS_OR_ORDER_MISMATCH')
        value=int.from_bytes(bytes.fromhex(r['hex']),'little')
        vals[offset]=value
        return expected is None or value==expected
    def finish(reason=None):
        require(used==len(reads),'READ_AFTER_REJECT_OR_UNLISTED_READ')
        return reason, vals
    if event=='reader_return':
        if not take(0x2c,0x1947e9): return finish('CALLER_GUARD_MISMATCH')
        if not take(0x68,0x17520a): return finish('CALLER_GUARD_MISMATCH')
        if not take(4,add(p,0x20)): return finish('OUTPUT_SLOT_ARGUMENT_MISMATCH')
        if not take(0,regs['EDI']): return finish('STREAM_ARGUMENT_MISMATCH')
        take(8)
        if regs['EAX']!=0:
            take(0x20)
            if vals[0x20]==0: return finish('NULL_OUTPUT_ON_SUCCESS')
    else:
        if not take(0x38,0x17520a): return finish('CALLER_GUARD_MISMATCH')
    return finish()

def decode(log):
    exact_keys(log, {'schema_version','origin','mode','events'})
    require(type(log['schema_version']) is int and log['schema_version']==1,'SCHEMA_VERSION')
    require(log['origin'] in ('synthetic','unattested_capture'),'ORIGIN_NOT_ATTESTED')
    require(log['mode'] in ('register_only','synthetic_sparse_stack'),'MODE')
    require(log['mode']!='synthetic_sparse_stack' or log['origin']=='synthetic','STACK_DOMAIN_UNVERIFIED')
    events=log['events']; require(type(events) is list and len(events)<=64,'EVENT_LIMIT')
    pending=None; completed=False; rejections=Counter(); observations=[]; total=0
    for i,e in enumerate(events):
        require(not completed,'EVENT_AFTER_BOUNDED_TRANSITION')
        exact_keys(e, {'sequence','event','registers','vcpu_id','guest_thread_id','reads'})
        require(type(e['sequence']) is int and e['sequence']==i,'SEQUENCE_GAP')
        event=e['event']; require(event in REGS,'EVENT_OUTSIDE_FIRST_CAPTURE')
        regs=e['registers']; exact_keys(regs,REGS[event])
        for value in regs.values(): u32(value)
        require(regs['EIP']==PCS[event],'SOURCE_PHASE_PC_MISMATCH')
        require(e['guest_thread_id'] is None,'GUEST_THREAD_MAPPING_UNVERIFIED')
        require(e['vcpu_id'] is None or (type(e['vcpu_id']) is str and len(e['vcpu_id'])<=32),'VCPU_TOKEN')
        reads=e['reads']; require(type(reads) is list,'READ_LIST')
        require(len(reads)*4<=512,'EVENT_BYTE_LIMIT'); total+=len(reads)*4
        require(total<=32768,'TOTAL_BYTE_LIMIT')
        if log['mode']=='register_only':
            require(not reads,'GUEST_MEMORY_READS_DISABLED'); reason=None; vals={}
        else:
            reason, vals=stack_decode(event,regs,reads)
        if reason:
            require(pending is None,'GUARD_FAILURE_AFTER_SELECTION')
            rejections[reason]+=1
            continue
        if event=='reader_return':
            require(pending is None,'AMBIGUOUS_ADDITIONAL_READER')
            require(regs['ESP']<=0xffffffff-0x68,'ADDRESS_WRAP')
            if regs['EAX']==0:
                rejections['READER_FAILURE']+=1
                continue
            pending=dict(regs)
            observations.append({'event':event,'reader_success':True,'P':regs['ESP'],
                'descriptor_candidate':regs['EBX'],'job_cursor_candidate':regs['EBP'],
                'dictionary_candidate':regs['ESI'],'stream_candidate':regs['EDI'],
                'wrapper_candidate':vals.get(0x20), 'guest_thread_id':None})
        else:
            require(pending is not None,'NO_OUTSTANDING_READER')
            require(regs['ESP']==add(pending['ESP'],0x30),'DICTIONARY_STACK_PHASE_MISMATCH')
            require(regs['EBX']==pending['EBX'] and regs['EBP']==pending['EBP'],'INVOCATION_REGISTER_MISMATCH')
            require(regs['EAX']==0 or regs['EAX']==pending['ESI'],'DICTIONARY_RESULT_MISMATCH')
            observations.append({'event':event,'dictionary_success':regs['EAX']!=0,
                'dictionary_result_candidate':regs['EAX'],
                'same_verified_guest_thread':None,
                'stack_register_match_only':True,
                'dynamic_pointer_dereference_allowed':False})
            completed=True
    return {'status':'UNRESOLVED', 'input_origin':log['origin'],
        'phase_candidate_pair_observed':completed, 'qualified_EN':False,
        'qualified_frame':False,'release_observed':False,'runtime_ready':False,
        'guest_thread_id':None,'guest_bytes_supplied':total,
        'rejected_candidates':dict(rejections),'observations':observations,
        'reason':'RESOURCE_DOMAINS_AND_EN_IDENTITY_UNVERIFIED',
        'limits':'Stack/register match is not guest-thread or lifetime proof. Synthetic fixtures are not runtime evidence.'}

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('capture',type=Path)
    args=parser.parse_args()
    print(json.dumps(decode(json.loads(args.capture.read_text(encoding='utf-8-sig'))),indent=2))
