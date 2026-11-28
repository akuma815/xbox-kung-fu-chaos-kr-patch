"""Create-only isolated dictionary. No strings, hooks, JAM, ISO or runtime integration."""
import argparse, hashlib, json, math, struct
from pathlib import Path
from stream_parser import walk, check
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
TARGETS={'fe_font_system':47,'fe_font_ornate':61,'fe_font_simple':68}
def inputs():
 b=json.loads((HERE/'input_binding.json').read_bytes())
 freeze=json.loads((HERE/'code_freeze.json').read_bytes())
 for p,h in freeze.items():check(H((HERE/p).read_bytes())==h,'Frozen tooling: '+p)
 data={}
 for p,h in b['inputs'].items():
  data[p]=(ROOT/p).read_bytes();check(H(data[p])==h,'Frozen input: '+p)
 return b,data

def abc(raw,wh,count):
 check(len(raw)==28+24*count and struct.unpack_from('<I',raw,24)[0]==count,'ABC count/extent')
 check(struct.unpack_from('<II',raw,8)==wh,'ABC atlas geometry')
 codes=[]
 for i in range(count):
  row=raw[28+i*24:52+i*24];uv=struct.unpack_from('<4f',row)
  check(all(math.isfinite(v) and 0<=v<=1 for v in uv) and uv[0]<uv[2] and uv[1]<uv[3],'ABC UV')
  if i:codes.append(struct.unpack_from('<H',row,22)[0])
 check(codes==sorted(set(codes)) and struct.unpack_from('<HH',raw,20)==(min(codes),max(codes)),'ABC codes')
 return dict(records=count,mapped_codes=len(codes),dimensions=wh)

def expected(b,data):
 src=data['extracted/jam/global_en/global_en.txd']; old=walk(src)
 replacement={n:data[b['families'][n[8:]]+'/'+n+'.native_texture.bin'] for n in TARGETS}
 spans=[];parts=[];offset=0
 def add(a,z,out,mode,name=None):
  nonlocal offset
  spans.append(dict(source_offset=a,source_size=z-a,output_offset=offset,output_size=len(out),mode=mode,name=name,source_sha256=H(src[a:z]),output_sha256=H(out)))
  parts.append(out);offset+=len(out)
 length=len(src)+sum(len(replacement[n])-(old[i]['end']-old[i]['start']) for n,i in TARGETS.items())
 add(0,12,src[:4]+struct.pack('<I',length-12)+src[8:12],'root_length')
 add(12,28,src[12:28],'copy_source')
 for r in old:
  a,z,n=r['start'],r['end'],r['name']
  if n in TARGETS:check(r['index']==TARGETS[n],'Source target index')
  add(a,z,replacement.get(n,src[a:z]),'replace_native' if n in replacement else 'copy_source',n)
 add(old[-1]['end'],len(src),src[old[-1]['end']:],'copy_source')
 check(offset==length,'Assembly length')
 return b''.join(parts),spans

def verify(txd,abcs,b,data,plan):
 src=data['extracted/jam/global_en/global_en.txd'];old,new=walk(src),walk(txd)
 check([r['name'] for r in old]==[r['name'] for r in new],'Texture names/order')
 exp,ep=expected(b,data);check(plan==ep,'Plan overlaps/gaps/stale writes');check(txd==exp,'Full immutable-source reconstruction')
 check(txd[:4]+txd[8:28]+txd[-12:]==src[:4]+src[8:28]+src[-12:],'Envelope')
 changed=[];details=[]
 for a,z in zip(old,new):
  n=a['name'];before=src[a['start']:a['end']];after=txd[z['start']:z['end']]
  if n in TARGETS:
   f=n[8:];adir=b['families'][f];wh=(512,512 if f=='system' else 2048)
   check((z['width'],z['height'])==wh,'Target geometry')
   check(after==data[adir+'/'+n+'.native_texture.bin'] and after[116:-12]==data[adir+'/atlas.bc3'],'Native/encoded payload')
   for l,u in [(0,4),(8,16),(20,106),(108,112)]:check(before[l:u]==after[l:u],'Protected native metadata')
   check(before[-12:]==after[-12:] and before[116:-12]==after[116:116+len(before)-128],'Native extension/source pixels')
   raw=abcs[n+'.abc'];check(raw==data[adir+'/'+n+'.abc'],'Matching ABC bytes')
   abc(raw,wh,{'simple': 997, 'ornate': 611, 'system': 328}[f])
  else:check(before==after,'Unchanged native mutation')
  if before!=after:changed.append(n)
  details.append(dict(name=n,index=a['index'],unchanged=before==after,source_sha256=H(before),output_sha256=H(after),payload_bytes=z['payload_bytes']))
 check(set(changed)==set(TARGETS),'Exactly three changes')
 return details

def build():
 b,data=inputs();txd,plan=expected(b,data)
 out={n+'.abc':data[b['families'][n[8:]]+'/'+n+'.abc'] for n in TARGETS};details=verify(txd,out,b,data,plan);out['global_en.txd']=txd
 src=data['extracted/jam/global_en/global_en.txd'];prior=data['work/expanded_font_dictionary_004_three_font/assets/global_en.txd']
 abc_total=sum(len(v) for k,v in out.items() if k.endswith('.abc'))
 abc_source=sum(len(data['extracted/jam/global_en/'+n+'.abc']) for n in TARGETS)
 abc_prior=sum(len(data['work/expanded_font_dictionary_004_three_font/assets/'+n+'.abc']) for n in TARGETS)
 payload=lambda raw:sum(r['payload_bytes'] for r in walk(raw))
 report=dict(status='PASS_STATIC_ISOLATED_DICTIONARY_ONLY',runtime_verified=False,distribution_eligible=False,selected_for_game_build=False,
  texture_count=73,unchanged_native_chunks=70,changed_native_names=list(TARGETS),texture_checks=details,
  payload_hashes={n:H(v) for n,v in out.items()},payload_sizes={n:len(v) for n,v in out.items()},
  memory=dict(source_dictionary_bytes=len(src),prior004_dictionary_bytes=len(prior),candidate_dictionary_bytes=len(txd),dictionary_delta_source=len(txd)-len(src),dictionary_delta004=len(txd)-len(prior),
   source_all_bc3_bytes=payload(src),prior004_all_bc3_bytes=payload(prior),candidate_all_bc3_bytes=payload(txd),bc3_delta_source=payload(txd)-payload(src),bc3_delta004=payload(txd)-payload(prior),
   abc_source_bytes=abc_source,abc004_bytes=abc_prior,abc_candidate_bytes=abc_total,abc_delta_source=abc_total-abc_source,abc_delta004=abc_total-abc_prior,
   staging2048_source=(len(src)+2047)//2048*2048,staging2048_candidate=(len(txd)+2047)//2048*2048,
   conditional_staging_plus_compressed_delta_source=2*(len(txd)-len(src)),actual_peak_memory_verified=False),
  limits=['Only accepted native chunks and ABCs assembled; no strings, biographies, credits, hooks, JAM or ISO integrated.','No runtime rendering, layout, GPU dimension acceptance, allocation success, residency, transition or peak/free memory claim.','Prior asset acceptance is hash-bound; this integration verifier is not independent author acceptance.','Local source-derived development evidence, not a release or distribution artifact.'])
 out['write_plan.json']=J(plan);out['verification.json']=J(report)
 return out,report

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();dest=(HERE/a.output).resolve()
 check(dest.is_relative_to(HERE) and not dest.exists(),'Create-only output must be new under candidate directory')
 out,report=build();dest.mkdir()
 with (dest/'write_plan.json').open('xb') as f:f.write(out['write_plan.json'])
 out={k:v for k,v in out.items() if k!='write_plan.json'}
 for name,raw in out.items():
  with (dest/name).open('xb') as f:f.write(raw)
  check((dest/name).read_bytes()==raw,'Final readback')
 b,data=inputs();verify((dest/'global_en.txd').read_bytes(),{n:(dest/n).read_bytes() for n in out if n.endswith('.abc')},b,data,json.loads((dest/'write_plan.json').read_bytes()))
 print(json.dumps({k:report[k] for k in ['status','payload_hashes','payload_sizes','memory']}))
if __name__=='__main__':main()
