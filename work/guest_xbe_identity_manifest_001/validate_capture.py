"""Offline validator for exactly the frozen seven reads. No transport or debugger API.
Usage: python -B validate_capture.py <bounded-capture.json>
A match is a limited byte comparison, not attestation of runtime provenance.
"""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
W=Path(__file__).resolve().parent
MANIFEST_SHA256='71a64c1a80eab150cc63dc8b4961d330db04f59a39baca2eb8477cf27698693e'
def reject_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('duplicate key')
        out[k]=v
    return out
def bounded_json(path,max_bytes):
    with Path(path).open('rb') as f:data=f.read(max_bytes+1)
    if len(data)>max_bytes:raise ValueError('oversized input')
    return json.loads(data,object_pairs_hook=reject_duplicates)
def load_manifest():
    data=(W/'identity_manifest.json').read_bytes()
    if hashlib.sha256(data).hexdigest()!=MANIFEST_SHA256:raise ValueError('manifest pin mismatch')
    return json.loads(data)
def validate(capture):
    m=load_manifest();stage=m['identity_stage'];reads=stage['reads']
    if not isinstance(capture,dict) or set(capture)!={'schema_version','manifest_sha256','provenance','address_space','stopped_context_token','reads'}:raise ValueError('capture fields')
    if type(capture['schema_version']) is not int or capture['schema_version']!=1:raise ValueError('capture version')
    if capture['manifest_sha256']!=MANIFEST_SHA256:raise ValueError('capture manifest mismatch')
    if capture['provenance'] not in ('synthetic','observed_unattested'):raise ValueError('provenance missing/invalid')
    if capture['address_space']!='guest_virtual_current_stopped_cpu':raise ValueError('address-space contract missing')
    token=capture['stopped_context_token']
    if not isinstance(token,str) or not 1<=len(token)<=128:raise ValueError('stop token missing')
    samples=capture['reads']
    if not isinstance(samples,list) or len(samples)!=len(reads):raise ValueError('missing/extra reads')
    found={}
    for x in samples:
        if not isinstance(x,dict) or set(x)!={'id','address','data_hex'}:raise ValueError('read fields')
        if not isinstance(x['id'],str) or x['id'] in found:raise ValueError('duplicate/bad read id')
        found[x['id']]=x
    if set(found)!={r['id'] for r in reads}:raise ValueError('unknown/missing read id')
    total=0
    for r in reads:
        x=found[r['id']]
        if x['address']!=r['address']:raise ValueError('address mismatch: '+r['id'])
        h=x['data_hex']
        if not isinstance(h,str) or len(h)!=r['size']*2 or any(c not in '0123456789abcdef' for c in h):raise ValueError('malformed/short/long bytes: '+r['id'])
        total+=len(h)//2
        if h!=r['expected_hex']:raise ValueError('byte mismatch: '+r['id'])
    if total!=96 or total>stage['max_total_bytes']:raise ValueError('read budget')
    return {'status':'BYTE_FINGERPRINT_MATCH_ONLY','bytes_compared':total,'reads_compared':len(reads),'capture_provenance':capture['provenance'],'runtime_provenance_attested':False,'whole_xbe_or_iso_identity_proven':False,'guest_thread_identity':None}
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide one local bounded capture JSON file')
        result=validate(bounded_json(sys.argv[1],8192))
        print(json.dumps(result,indent=2))
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(json.dumps({'status':'FAIL_CLOSED','reason':str(e)}));sys.exit(1)
