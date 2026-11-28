"""Synthetic only. No real guest, transport, process or private storage reads."""
from pathlib import Path
import sys,json,copy,struct,hashlib
sys.dont_write_bytecode=True
import validate_capture as v
W=Path(__file__).resolve().parent;R=W.parents[1]
m=v.load_manifest()
good={'schema_version':1,'manifest_sha256':v.MANIFEST_SHA256,'provenance':'synthetic','address_space':'guest_virtual_current_stopped_cpu','stopped_context_token':'synthetic-only-epoch-1','reads':[{'id':r['id'],'address':r['address'],'data_hex':r['expected_hex']} for r in m['identity_stage']['reads']]}
results=[]
def case(name,c,success):
    try:out=v.validate(c);actual=True;reason=out['status']
    except (ValueError,KeyError,TypeError) as e:actual=False;reason=str(e)
    if actual!=success:raise AssertionError(name)
    results.append({'name':name,'expected_accept':success,'actual_accept':actual,'reason':reason})
case('all_96_source_bytes_synthetic',good,True)
for i,r in enumerate(good['reads']):
    c=copy.deepcopy(good);h=c['reads'][i]['data_hex'];c['reads'][i]['data_hex']=f'{int(h[:2],16)^1:02x}'+h[2:];case('one_byte_mismatch_'+r['id'],c,False)
for name,change in [
 ('missing_read',lambda c:c['reads'].pop()),
 ('extra_read',lambda c:c['reads'].append(copy.deepcopy(c['reads'][0]))),
 ('duplicate_id',lambda c:c['reads'][1].update(id=c['reads'][0]['id'])),
 ('relocated_address',lambda c:c['reads'][0].update(address='0x001D9CB0')),
 ('short_read',lambda c:c['reads'][0].update(data_hex=c['reads'][0]['data_hex'][:-2])),
 ('long_read',lambda c:c['reads'][0].update(data_hex=c['reads'][0]['data_hex']+'00')),
 ('unknown_mapping',lambda c:c.update(address_space='unknown')),
 ('missing_epoch',lambda c:c.update(stopped_context_token='')),
 ('wrong_manifest',lambda c:c.update(manifest_sha256='0'*64)),
 ('extra_field',lambda c:c.update(eip='0x001D8CB0')),
 ('eip_only',lambda c:c.update(reads=[])),
 ('fabricated_mask',lambda c:c['reads'][0].update(mask_hex='00'*24)),
 ('not_loaded_zeroes',lambda c:[x.update(data_hex='00'*(len(x['data_hex'])//2)) for x in c['reads']])]:
    c=copy.deepcopy(good);change(c);case(name,c,False)
# Authorized known original XBE is not confused with actual017's patched executable.
a=(R/'extracted/disc/default.xbe').read_bytes()
if hashlib.sha256(a).hexdigest()!=m['baseline']['original_xbe_sha256']:raise ValueError('original pin')
c=copy.deepcopy(good)
for sample,r in zip(c['reads'],m['identity_stage']['reads']):
    o=int(r['xbe_file_offset'],16);sample['data_hex']=a[o:o+r['size']].hex()
case('original_unpatched_xbe_rejected',c,False)
# Whole-instruction exact coverage, using already-installed capstone, no execution.
import capstone
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
listings=[]
for r in m['identity_stage']['reads']:
    ins=list(d.disasm(bytes.fromhex(r['expected_hex']),int(r['address'],16)))
    if sum(x.size for x in ins)!=r['size']:raise ValueError('partial instruction '+r['id'])
    listings.append({'id':r['id'],'instructions':[f'{x.address:08X} {x.bytes.hex()} {x.mnemonic} {x.op_str}' for x in ins]})
out={'status':'PASS_FILE_ONLY_SYNTHETIC','cases':len(results),'runtime_executed':False,'manifest_sha256':v.MANIFEST_SHA256,'results':results,'complete_instruction_decoding':listings}
text=json.dumps(out,indent=2)+'\n'
if '--check' in sys.argv:
    if (W/'TEST_RESULTS.json').read_text(encoding='utf-8')!=text:raise ValueError('test report differs')
else:
    with (W/'TEST_RESULTS.json').open('x',encoding='utf-8') as f:f.write(text)
    with (W/'SYNTHETIC_CAPTURE.json').open('x',encoding='utf-8') as f:json.dump(good,f,indent=2);f.write('\n')
print('PASS',len(results),'synthetic cases; every whitelist range ends on an instruction boundary')
