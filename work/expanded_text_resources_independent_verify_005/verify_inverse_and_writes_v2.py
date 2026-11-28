"""Read-only explicit INF inverse and final write-plan audit supplement."""
import pathlib,json,hashlib,sys,struct
R=pathlib.Path(__file__).resolve().parents[2];O=pathlib.Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(v,m):
 if not v:raise ValueError(m)
def read(p):return (R/p).read_bytes()
def js(p):return json.loads(read(p))
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
prod=js('work/expanded_text_resources_005/verification.json');base=js('workspace/text/source/global_en_strings.json');source=read(base['source_path']);out=read('work/expanded_text_resources_005/strings.inf')
# Inverse reads framing and unselected bytes from the actual final INF, substitutes
# only selected value spans, then compares the full result to immutable source.
old=source[2:].decode('utf-16le').splitlines(keepends=True);new=out[2:].decode('utf-16le').splitlines(keepends=True)
ck(len(old)==len(new)==1116,'record counts');selected={x['id'] for x in prod['wording_bindings']};inverse=bytearray(out[:2]+new[0].encode('utf-16le'));retained=0
for row,a,b in zip(base['records'],old[1:],new[1:]):
 prefix=row['prefix'];suffix=row['suffix'];ck(b.startswith(prefix) and b.endswith(suffix),'actual output framing')
 if row['id'] in selected:
  # Preserve actual output prefix/suffix, restore only original value.
  inverse.extend((b[:len(prefix)]+row['raw_value']+b[-len(suffix):]).encode('utf-16le'))
 else:ck(a==b,'unselected bytes');inverse.extend(b.encode('utf-16le'));retained+=1
ck(bytes(inverse)==source and retained==120,'actual output inverse')
# Independently verify producer's final-write declaration against actual source
# and outputs. This supplements, never substitutes for source-first reconstruction.
def validate_plan(src,out,head,writes,body):
 count=int.from_bytes(src[544:548],'little');allowed={8:4,**{556+28*i+8:8 for i in range(count)}}
 ck(len(writes)==len(allowed),'one writer per field');seen=set();cursor=0
 for w in sorted(writes,key=lambda x:x['offset']):
  p=w['offset'];a=bytes.fromhex(w['before']);b=bytes.fromhex(w['after'])
  ck(p not in seen and p in allowed and len(a)==len(b)==allowed[p],'unique exact writable fields');seen.add(p)
  ck(p>=cursor and src[cursor:p]==out[cursor:p],'no protected writes');ck(src[p:p+len(a)]==a and out[p:p+len(b)]==b,'expected source and final bytes');cursor=p+len(b)
 ck(src[cursor:head]==out[cursor:head],'last protected header')
 cursor=head
 for seg in body:
  ck(seg['offset']==cursor and seg['size']>0,'nonoverlapping exhaustive body');b=out[cursor:cursor+seg['size']];ck(len(b)==seg['size'] and H(b)==seg['sha256'],'body final bytes')
  if seg['kind']=='zero_padding':ck(b==bytes(len(b)),'zero padding')
  else:
   ck(seg['kind']=='member' and seg['source_offset']>=head,'member writer source');a=src[seg['source_offset']:seg['source_offset']+seg['source_size']];ck(H(a)==seg['source_sha256'],'member immutable source')
  cursor+=seg['size']
 ck(cursor==len(out),'complete tail accounting')
tests=[]
for name,ar in prod['archives'].items():
 src=read(ar['source']);target=read('work/expanded_text_resources_005/'+name);head=int.from_bytes(src[4:8],'little');validate_plan(src,target,head,ar['writes'],ar['body'])
 for label,writes,body in [('duplicate field',ar['writes']+[ar['writes'][0]],ar['body']),('missing field',ar['writes'][1:],ar['body']),('missing body range',ar['writes'],ar['body'][1:]),('duplicate body writer',ar['writes'],ar['body']+[ar['body'][-1]])]:
  try:validate_plan(src,target,head,writes,body)
  except ValueError:tests.append(name+' '+label)
  else:raise ValueError('invalid plan accepted '+label)
flags={x:False for x in ['human_approved','product_approved','release_candidate','distribution_eligible','runtime_verified','GPU_2048_verified','residency_verified','full_scene_verified']}
report=dict(status='PASS_ACTUAL_OUTPUT_INVERSE_AND_WRITE_DECLARATIONS',actual_output_to_source_INF_inverse=True,unchanged_actual_output_rows=120,write_declarations_agree_with_independent_whole_archive_reconstruction=True,mutation_rejections=tests,inputs={'source_INF':H(source),'final_INF':H(out),'producer_verification':H(read('work/expanded_text_resources_005/verification.json')),'independent_acceptance':H((O/'acceptance_v2.json').read_bytes())},**flags)
b=enc(report);q=O/'inverse_and_write_plan_v2.json'
if '--verify' in sys.argv:ck(q.read_bytes()==b,'supplement replay')
else:
 with q.open('xb') as f:f.write(b)
 ck(q.read_bytes()==b,'supplement final readback')
print(json.dumps({'status':report['status'],'mutation_rejections':len(tests),'sha256':H(b)}))
