import copy,json,struct
import build_dictionary as b

def main():
 binding,data=b.inputs();files,report=b.build();txd=files['global_en.txd'];abcs={n:v for n,v in files.items() if n.endswith('.abc')};plan=json.loads(files['write_plan.json']);rows=b.walk(txd);results=[]
 def reject(name,raw=txd,aa=None,pp=None):
  try:b.verify(raw,abcs if aa is None else aa,binding,data,plan if pp is None else pp)
  except (ValueError,KeyError,struct.error) as e:results.append(dict(test=name,status='REJECTED',reason=str(e)));return
  raise AssertionError('Corruption accepted: '+name)
 def mutate(offset,value):
  x=bytearray(txd);x[offset:offset+len(value)]=value;return bytes(x)
 reject('wrong_count',mutate(24,struct.pack('<I',72)))
 reject('wrong_name',mutate(rows[47]['start']+32,b'X'))
 a,z=rows[0],rows[1];reject('wrong_order',txd[:a['start']]+txd[z['start']:z['end']]+txd[a['start']:a['end']]+txd[z['end']:])
 reject('wrong_version',mutate(8,b'\0\0\0\0'))
 off=rows[47]['start']+116;reject('wrong_payload',mutate(off,bytes([txd[off]^1])))
 off=rows[0]['start']+116;reject('unchanged_native_mutation',mutate(off,bytes([txd[off]^1])))
 reject('wrong_native_flags',mutate(rows[47]['start']+108,b'\x10'))
 reject('wrong_mip_count',mutate(rows[47]['start']+109,b'\x02'))
 reject('wrong_encoded_size',mutate(rows[47]['start']+112,struct.pack('<I',1)))
 reject('wrong_dimensions',mutate(rows[47]['start']+104,struct.pack('<H',256)))
 aa=dict(abcs);n='fe_font_simple.abc';x=bytearray(aa[n]);x[-1]^=1;aa[n]=bytes(x);reject('ABC_payload',aa=aa)
 aa=dict(abcs);x=bytearray(aa[n]);x[24:28]=struct.pack('<I',995);aa[n]=bytes(x);reject('ABC_count',aa=aa)
 aa=dict(abcs);aa[n]=abcs['fe_font_ornate.abc'];reject('ABC_wrong_family',aa=aa)
 pp=copy.deepcopy(plan);pp[2]['source_offset']-=1;reject('overlapping_writer',pp=pp)
 # Old004 native payloads are never permitted as a post-assembly override.
 prior=data['work/expanded_font_dictionary_004_three_font/assets/global_en.txd'];reject('stale004_override',prior)
 check,rep=b.build();assert files==check
 result=dict(status='PASS',negative_tests=len(results),tests=results,exact_in_memory_regeneration=True)
 out=b.HERE/'test_results.json'
 with out.open('xb') as f:f.write(b.J(result))
 print(json.dumps(result))
if __name__=='__main__':main()
