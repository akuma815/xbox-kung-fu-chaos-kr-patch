"""Current-baseline, create-only TXD/JAM candidate preparation. No ISO support.
CLI currently permits only source-identical no-op. Actual art awaits reviewed path/hash.
"""
import argparse,json,struct,sys
from pathlib import Path
import alpha_bc3 as codec
from resize_policy import prepare_artwork_canvas,STRICT,CONTAIN
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=codec.H;require=codec.require
TXD_PATH=R/'work/expanded_font_dictionary_007_three_font/assets/global_en.txd'
JAM_PATH=R/'work/expanded_text_resources_006/global_en.group'
TXD_SHA='14ed8c9c515d9e63c990d1ea88ec9266b444908838779143b3326aed46986602'
JAM_SHA='b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430'

def parse_jam(data):
 require(len(data)>=556 and data[:4]==b'JAM1','JAM signature/header')
 start,length=struct.unpack_from('<II',data,4);count=struct.unpack_from('<I',data,544)[0]
 require(start>=556 and start%2048==0 and start+length==len(data),'JAM length')
 table_end=556+28*count;require(table_end<=start,'JAM member table')
 members=[];names=set()
 for i in range(count):
  off=556+28*i;v=struct.unpack_from('<7I',data,off);ns=off+v[1]
  require(table_end<=ns<start,'JAM name bound');ne=data.find(b'\0',ns,start);require(ne>=ns,'JAM name end')
  name=data[ns:ne].decode('ascii');require(name and name not in names and not any(x in name for x in '/\\:'),'JAM member name');names.add(name)
  a=v[2]*2048;z=a+v[3];require(start<=a<=z<=len(data),'JAM member extent');members.append({'index':i,'name':name,'offset':a,'size':v[3]})
 cursor=start
 for m in sorted(members,key=lambda m:m['offset']):
  require(m['offset']>=cursor,'JAM overlapping member');cursor=m['offset']+m['size']
 selected=[m for m in members if m['name']=='global_en.txd'];require(len(selected)==1,'Unique current TXD member')
 return selected[0],members

def baseline():
 txd=TXD_PATH.read_bytes();jam=JAM_PATH.read_bytes()
 require(len(txd)==3607720 and H(txd)==TXD_SHA,'Current dictionary source drift')
 require(len(jam)==3934208 and H(jam)==JAM_SHA,'Current resource source drift')
 member,members=parse_jam(jam);a=member['offset'];z=a+member['size']
 require(jam[a:z]==txd,'Current resource/dictionary mismatch')
 ps,pe=codec.locate_native(txd)
 return txd,jam,member,members,ps,pe

def create_plan(image=None,art_identity=None,*,layout_policy=STRICT):
 txd,jam,member,members,ps,pe=baseline();source=txd[ps:pe]
 if image is None:payload=source;writes=[];art={'kind':'source-identical retained-native no-op'};layout={'layout_policy':'retain_native_noop'}
 else:
  require(isinstance(art_identity,dict) and set(art_identity)=={'reviewed_path','file_sha256','rgba_sha256'},'Reviewed art identity required')
  path=Path(art_identity['reviewed_path']);require(H(path.read_bytes())==art_identity['file_sha256'] and H(image.tobytes())==art_identity['rgba_sha256'],'Reviewed artwork drift')
  native,layout=prepare_artwork_canvas(image,source,policy=layout_policy)
  payload,writes=codec.prepare_payload(native,source);art=art_identity
 return {'schema':2,'purpose':'isolated native development; not game build or release','txd_sha256':TXD_SHA,'jam_sha256':JAM_SHA,'source_payload_sha256':H(source),'member_name':'global_en.txd','texture_name':'fe_locked','member_offset':member['offset'],'payload_txd_offset':ps,'editable_envelope':[12,4,116,28],'art':art,'layout':layout,'writes':writes,'planned_payload_sha256':H(payload),'code_sha256':{p:H((O/p).read_bytes()) for p in ['alpha_bc3.py','color_fit.py','bc3_reference.py','resize_policy.py','prepare_current_candidate.py']}},payload

def verify_final(txd,jam,plan):
 src_txd,src_jam,member,members,ps,pe=baseline()
 require(plan['txd_sha256']==TXD_SHA and plan['jam_sha256']==JAM_SHA and plan['source_payload_sha256']==codec.SOURCE_SHA,'Plan baseline drift')
 require(plan['member_name']=='global_en.txd' and plan['texture_name']=='fe_locked' and plan['member_offset']==member['offset'] and plan['payload_txd_offset']==ps and plan['editable_envelope']==[12,4,116,28],'Plan target drift')
 require(len(txd)==len(src_txd) and len(jam)==len(src_jam),'Final length changed')
 require(set(plan['code_sha256'])=={'alpha_bc3.py','color_fit.py','bc3_reference.py','resize_policy.py','prepare_current_candidate.py'},'Incomplete code identity')
 require(plan['layout']['layout_policy'] in {STRICT,CONTAIN,'retain_native_noop'},'Unknown layout policy')
 if plan['writes']:require(plan['layout'].get('pre_restoration_alpha_spill_count')==0,'Missing pre-restoration spill gate')
 for p,digest in plan['code_sha256'].items():require(H((O/p).read_bytes())==digest,'Codec source drift')
 payload=txd[ps:pe];codec.verify_payload(src_txd[ps:pe],payload,plan['writes']);require(H(payload)==plan['planned_payload_sha256'],'Planned payload drift')
 require(txd[:ps]==src_txd[:ps] and txd[pe:]==src_txd[pe:],'Non-target TXD bytes changed')
 cm,allmembers=parse_jam(jam);require(cm==member and allmembers==members,'JAM metadata changed')
 a=member['offset'];z=a+member['size'];require(jam[a:z]==txd,'Final TXD/JAM mismatch')
 require(jam[:a]==src_jam[:a] and jam[z:]==src_jam[z:],'Non-target members/header/padding changed')
 actual={i for i,(x,y) in enumerate(zip(src_jam,jam)) if x!=y}
 expected={a+ps+w['offset']+j for w in plan['writes'] for j,(x,y) in enumerate(zip(bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))) if x!=y}
 require(actual==expected,'Final diff is not exact registered writes')
 return {'status':'PASS','txd_sha256':H(txd),'jam_sha256':H(jam),'payload_sha256':H(payload),'changed_blocks':len(plan['writes']),'changed_bytes':len(actual),'protected_blocks':100,'protected_rgba_exact':True,'all_other_texture_member_header_padding_bytes_exact':True,'member_count':len(members),'payload_jam_offset':a+ps,'no_iso_created':True}

def materialize_create_only(output,plan,payload):
 # Register complete source-bound Expected Writes on disk BEFORE constructing final buffers.
 output=Path(output).resolve();require(output.is_relative_to(O.resolve()) and output!=O.resolve(),'Output must be a new child of isolated codec directory')
 require(not output.exists(),'Create-only output already exists')
 output.mkdir(parents=False)
 with (output/'write_plan.json').open('x',encoding='utf8') as f:json.dump(plan,f,indent=2)
 txd,jam,member,members,ps,pe=baseline()
 txd=codec.splice_txd(txd,payload,plan['writes']);a=member['offset'];z=a+member['size'];jam=jam[:a]+txd+jam[z:]
 evidence=verify_final(txd,jam,plan)
 for name,data in [('global_en.txd',txd),('global_en.group',jam)]:
  with (output/name).open('xb') as f:f.write(data)
 # Verify persisted bytes, not merely buffers.
 evidence=verify_final((output/'global_en.txd').read_bytes(),(output/'global_en.group').read_bytes(),json.loads((output/'write_plan.json').read_text('utf8')))
 with (output/'verification.json').open('x',encoding='utf8') as f:json.dump(evidence,f,indent=2)
 return evidence

def selftest():
 txd,jam,member,members,ps,pe=baseline();plan,payload=create_plan();result=verify_final(txd,jam,plan);require(result['changed_bytes']==0,'No-op changed')
 failures=[]
 def reject(name,t,j,p):
  try:verify_final(t,j,p)
  except (ValueError,KeyError,struct.error,UnicodeError):failures.append(name)
  else:raise ValueError('Negative accepted: '+name)
 def flip(b,n):return b[:n]+bytes([b[n]^1])+b[n+1:]
 a=member['offset'];z=a+member['size']
 for name,index in [('native_header',ps-8),('sibling_texture',1000),('protected_block',ps)]:
  changed=flip(txd,index);reject(name,changed,jam[:a]+changed+jam[z:],plan)
 for name,index in [('jam_header',20),('other_member',z+3000),('last_padding',len(jam)-1)]:reject(name,txd,flip(jam,index),plan)
 reject('length',txd,jam[:-1],plan)
 stale=dict(plan);stale['jam_sha256']='0'*64;reject('source_plan_drift',txd,jam,stale)
 unknown=dict(plan);unknown['writes']=[{'block':0,'offset':0,'before_hex':payload[:16].hex(),'after_hex':bytes(16).hex()}];reject('protected_write',txd,jam,unknown)
 return {'noop':result,'rejected':failures}

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--create-noop',action='store_true');args=ap.parse_args();report=selftest()
 if args.create_noop:
  plan,payload=create_plan();report['persisted_noop']=materialize_create_only(O/'current_baseline_noop_002',plan,payload)
 print(json.dumps(report,indent=2))
