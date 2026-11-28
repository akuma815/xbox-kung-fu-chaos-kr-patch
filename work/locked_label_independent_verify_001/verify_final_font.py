import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
import verify as v
import numpy as np
from PIL import Image
import prepare_current_candidate as producer
from resize_policy import prepare_artwork_canvas,STRICT
P=v.R/'work/locked_label_native_codec_001';C=P/'font_candidate_001';A=v.R/'work/locked_label_font_001';O=Path(__file__).resolve().parent
pins={'global_en.txd':'d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9','global_en.group':'785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8','write_plan.json':'c2f18f17c41f4e5b8cdc167f3fa1d521548c316d37272393a043fcd17b2c9b90','verification.json':'f46b3c278730429d0707e509c8eaeb0c2dddfd9c4e6da7ed39f4a8e74094601e','manifest.json':'6f02d821f47701b2f05bc168708b0a2915ead95a4b3fa6b97728d54e3239a3e2'}
for name,h in pins.items():v.req(v.H((C/name).read_bytes())==h,'candidate pin '+name)
plan=json.loads((C/'write_plan.json').read_text());man=json.loads((C/'manifest.json').read_text())
for name,e in man['files'].items():
 b=(C/name).read_bytes();v.req(v.H(b)==e['sha256'] and len(b)==e['bytes'],'manifest output '+name)
v.req(v.H((A/'verification.json').read_bytes())==man['art_provenance_report_sha256'],'art provenance');v.req(v.H((P/'build_reviewed_font_candidate.py').read_bytes())==man['producer_script_sha256'],'producer identity')
db=(v.R/'work/expanded_font_dictionary_007_three_font/assets/global_en.txd').read_bytes();gb=(v.R/'work/expanded_text_resources_006/global_en.group').read_bytes();cd=(C/'global_en.txd').read_bytes();cg=(C/'global_en.group').read_bytes()
result={'status':'PASS_STATIC_DEVELOPMENT_CANDIDATE','candidate_pins':pins,'independent_containers':v.verify(db,gb,cd,cg,plan['writes']),'producer_reverify':producer.verify_final(cd,cg,plan)}
a,z=v.native(db);src=db[a:z];payload=cd[a:z];v.req(payload==(C/'fe_locked.bc3').read_bytes(),'raw payload linkage')
changed=sum(x!=y for x,y in zip(gb,cg));v.req(changed==2048 and {w['block'] for w in plan['writes']}==v.EDIT,'exact changed bytes/blocks')
native=Image.frombytes('RGBA',(128,32),v.decode_bc3(payload,128,32));saved=Image.open(C/'fe_locked_native.png');v.req(saved.mode=='RGBA' and saved.size==(128,32) and native.tobytes()==saved.tobytes(),'decoded PNG linkage')
art=Image.open(A/'fe_locked_ko.png');v.req(v.H((A/'fe_locked_ko.png').read_bytes())==plan['art']['file_sha256'] and v.H(art.tobytes())==plan['art']['rgba_sha256'],'art identity');v.req(plan['layout']['layout_policy']==STRICT,'selected layout')
prepared,layout=prepare_artwork_canvas(art,src,policy=STRICT);v.req(layout==plan['layout']==man['layout'],'layout record')
# Independent expected art composition, not producer-only return value.
a0=np.array(art);before=np.frombuffer(v.decode_bc3(src,128,32),np.uint8).reshape(32,128,4);outside=np.ones((32,128),bool);outside[4:28,12:116]=False
v.req(not np.any(a0[:,:,3][outside]),'original art spill');expected=a0.copy();expected[outside]=before[outside];v.req(prepared.tobytes()==expected.tobytes(),'composition mismatch')
nd=np.array(native);v.req(np.array_equal(nd[:,:,3],a0[:,:,3]),'art alpha fidelity');visible=a0[:,:,3]>0;v.req(np.array_equal(nd[:,:,:3][visible],a0[:,:,:3][visible]),'visible RGB fidelity')
v.req(np.array_equal(nd[outside],before[outside]),'protected pixels')
comps={}
for name,bg in [('black',0),('dark',24),('white',255)]:
 expected_preview=Image.alpha_composite(Image.new('RGBA',(128,32),(bg,bg,bg,255)),native).convert('RGB');actual=Image.open(C/f'fe_locked_native_{name}.png');v.req(actual.mode=='RGB' and actual.size==(128,32) and actual.tobytes()==expected_preview.tobytes(),'preview linkage '+name)
 def comp(x):
  x=x.astype(np.int64);return x[:,:,:3]*x[:,:,3,None]+bg*(255-x[:,:,3,None])
 error=int(abs(comp(nd)-comp(a0)).max());v.req(error==0,'composite error');comps[str(bg)]=0
comparison=Image.open(C/'comparison_source_art_native_dark.png');v.req(comparison.mode=='RGB' and comparison.size==(128,96),'comparison format')
for i,im in enumerate([Image.frombytes('RGBA',(128,32),v.decode_bc3(src,128,32)),Image.fromarray(expected),native]):
 preview=Image.alpha_composite(Image.new('RGBA',(128,32),(24,24,24,255)),im).convert('RGB');v.req(comparison.crop((0,i*32,128,(i+1)*32)).tobytes()==preview.tobytes(),'comparison row linkage')
pillow=Image.frombytes('RGBA',(128,32),payload,'bcn',(3,'DXT5'));v.req(pillow.tobytes()==native.tobytes(),'Pillow delta')
# Exact repeat of native encoding only in memory; no producer writer called.
rep,ww=v.c.prepare_payload(prepared,src);v.req(rep==payload and ww==plan['writes'],'reencode repeatability')
result.update(changed_bytes=changed,protected_blocks=100,all_other_txd_jam_bytes_exact=True,decoded_png_and_all_preview_rows_exact=True,art_alpha_max_error=0,visible_rgb_max_error=0,composite_max_errors=comps,pillow_decoder_delta=0,repeat_encode_exact=True,alpha_bounds=list(native.getchannel('A').getbbox()),payload_sha256=v.H(payload),reviewer_script_sha256=v.H(Path(__file__).read_bytes()),scope='Static native development candidate only. No ISO integration, runtime/blend/reachability or release approval.')
print(json.dumps(result,indent=2))
