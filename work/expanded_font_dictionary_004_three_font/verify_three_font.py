"""Separate sequential-stream verifier. No imports from the dictionary builder."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
H=lambda x:hashlib.sha256(x).hexdigest()

def check(ok, message):
    if not ok: raise ValueError(message)

def read_exact(stream,n):
    data=stream.read(n)
    check(len(data)==n,'Short stream read')
    return data

def header(stream,kind=None):
    offset=stream.tell(); data=read_exact(stream,12);typ,size,version=struct.unpack('<III',data)
    check(kind is None or typ==kind,'Unexpected streamed chunk type')
    check(version==0x0c02ffff,'Streamed version')
    return offset,typ,size,version,data

def walk(raw):
    stream=io.BytesIO(raw);a,t,n,v,h=header(stream,22)
    check(n+12==len(raw),'Root size/exhaustion')
    a,t,n,v,h=header(stream,1);check(n==4,'Dictionary struct size')
    count=struct.unpack('<I',read_exact(stream,4))[0];check(count==73,'Full73 dictionary required')
    records=[]
    for index in range(count):
        start,_,native_size,_,native_header=header(stream,21)
        _,_,struct_size,_,struct_header=header(stream,1)
        fields=read_exact(stream,88)
        name=fields[8:40].split(b'\0')[0].decode('ascii')
        check(b'\0' in fields[8:40],'Streamed name terminator')
        check(struct.unpack_from('<I',fields)[0]==5,'Xbox platform')
        w,h=struct.unpack_from('<HH',fields,80)
        check(fields[84:88]==bytes([32,1,4,15]),'Native BC3 single-mip fields')
        mip_length=struct.unpack('<I',read_exact(stream,4))[0]
        check(mip_length==max(1,(w+3)//4)*max(1,(h+3)//4)*16,'Stream allocation/read size')
        payload=read_exact(stream,mip_length)
        check(struct_size==88+4+mip_length,'Native struct exact streaming')
        extension_start,_,extension_size,_,_=header(stream,3)
        check(extension_size==0,'Native extension data')
        stop=stream.tell();check(stop-start==12+native_size,'Native reader exhausts native extent')
        records.append(dict(index=index,name=name,start=start,end=stop,width=w,height=h,
                            payload_bytes=mip_length,payload_sha256=H(payload),native_sha256=H(raw[start:stop]),
                            native_bytes=stop-start,extension_start=extension_start))
    a,t,n,v,h=header(stream,3);check(n==0 and stream.tell()==len(raw) and stream.read()==b'','Final dictionary extension/tail')
    check(len({r['name'] for r in records})==73,'Duplicate texture name')
    return records

def verify(candidate_dir,binding_path):
    source=(ROOT/'extracted/jam/global_en/global_en.txd').read_bytes();check(H(source)=='07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194','Immutable source')
    output=(candidate_dir/'global_en.txd').read_bytes();old,new=walk(source),walk(output)
    binding=json.loads(binding_path.read_text(encoding='utf-8'))
    report=json.loads((candidate_dir/'verification.json').read_text(encoding='utf-8'))
    plan=json.loads((candidate_dir/'write_plan.json').read_text(encoding='utf-8'))
    check(report['write_plan']==plan,'Stored plans differ')
    check([r['name'] for r in old]==[r['name'] for r in new],'Texture order')
    changed=[];checks=[]
    for a,z in zip(old,new):
        before=source[a['start']:a['end']];after=output[z['start']:z['end']]
        if a['name'] in ('fe_font_simple','fe_font_ornate','fe_font_system'):
            family=a['name'].removeprefix('fe_font_');path=ROOT/binding['families'][family]['asset_dir']
            check(after==(path/(a['name']+'.native_texture.bin')).read_bytes(),'Exact replacement native identity')
            check((candidate_dir/(a['name']+'.abc')).read_bytes()==(path/(a['name']+'.abc')).read_bytes(),'Exact separate ABC identity')
            check((z['width'],z['height'])==(512,512 if family=='system' else 2048),'Final dimensions')
            protected=list(range(0,4))+list(range(8,16))+list(range(20,106))+list(range(108,112))
            check(all(before[i]==after[i] for i in protected),'Target protected native fields')
            check(before[-12:]==after[-12:] and before[116:-12]==after[116:116+len(before)-128],'Target extension and original compressed rows')
        else:check(before==after,'Non-target native bytes changed')
        if before!=after:changed.append(a['name'])
        checks.append(dict(name=a['name'],index=a['index'],source_sha256=H(before),output_sha256=H(after),byte_identical=before==after))
    check(set(changed)=={'fe_font_simple','fe_font_ornate','fe_font_system'},'Exact changed native set')
    check(source[:4]+source[8:28]+source[-12:]==output[:4]+output[8:28]+output[-12:],'Protected dictionary envelope')
    sc=oc=0
    for p in plan:
        check((p['source_offset'],p['output_offset'])==(sc,oc),'Plan gap/overlap')
        before=source[sc:sc+p['source_size']];after=output[oc:oc+p['output_size']]
        check(len(before)==p['source_size'] and len(after)==p['output_size'],'Plan bounds')
        check(H(before)==p['source_sha256'] and H(after)==p['output_sha256'],'Plan full span identities')
        if p['mode']=='copy_source':check(before==after,'Copy writer differs')
        elif p['mode']=='replace_native':check(p['name'] in changed and after[32:64].split(b'\0')[0].decode()==p['name'],'Named replacement writer')
        elif p['mode']=='root_length':check(sc==0 and before.hex()==p['before_hex'] and after.hex()==p['after_hex'],'Root writer')
        else:raise ValueError('Unknown writer')
        sc+=len(before);oc+=len(after)
    check(sc==len(source) and oc==len(output),'Full final difference coverage')
    for path,h in binding['inputs'].items():check(H((ROOT/path).read_bytes())==h,'Frozen input changed: '+path)
    for name,h in report['payload_hashes'].items():check(H((candidate_dir/name).read_bytes())==h,'Stored output hash mismatch')
    check(report['runtime_verified'] is False and report['distribution_eligible'] is False,'Incorrect runtime/release claim')
    return dict(status='PASS_STATIC_ONLY',verifier_independence='Separate sequential parser, same integration author; not a separate-human/agent review',
                source_sha256=H(source),candidate_sha256=H(output),candidate_manifest_sha256=H((candidate_dir/'verification.json').read_bytes()),
                textures=73,unchanged_native_chunks=70,changed_native_names=changed,source_bytes=len(source),output_bytes=len(output),
                streaming_native_reads=73,streamed_bc3_bytes=sum(t['payload_bytes'] for t in new),
                final_stream_position=len(output),plan_spans_checked=len(plan),runtime_verified=False,distribution_eligible=False,
                texture_checks=checks)

def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate',required=True);p.add_argument('--binding',required=True);p.add_argument('--report',required=True);a=p.parse_args()
    out=ROOT/a.report;check(out.is_relative_to(ROOT/'work') and not out.exists(),'Refuse report collision/path')
    result=verify(ROOT/a.candidate,ROOT/a.binding);raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
    with out.open('xb') as f:f.write(raw)
    check(out.read_bytes()==raw,'Report readback');print(json.dumps({k:result[k] for k in ['status','candidate_sha256','textures','unchanged_native_chunks','streaming_native_reads']}))

if __name__=='__main__':main()
