import sys,json,struct,hashlib,re
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path[:0]=[str(R/'work/integrated_image_independent_verify_007'),str(R/'work/locked_label_native_codec_001')]
import verify as v
from bc3_reference import decode_bc3
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
def save(p,x):
 s=json.dumps(x,ensure_ascii=False,indent=2)+'\n'
 if (O/p).exists(): assert (O/p).read_text('utf8')==s,p
 else:(O/p).write_text(s,'utf8')
paths=['workspace/text/translation/hud_outcome_wording_authored_001.json','work/hud_outcome_wording_review_001/review.json','work/hud_outcome_context_001/evidence.json','work/hud_outcome_context_001/REPORT.md','work/hud_graphics_consumer_context_001/context.json','work/film_banner_native_plan_001/additional_consumer_evidence.json','work/integrated_image_independent_verify_009/FINAL_REPORT.md','build/poc_integrated_1010_009/manifest.json']
pins={p:H((R/p).read_bytes()) for p in paths}
au=J(paths[0]);review=J(paths[1]);ctx=J(paths[4]);outcome=J(paths[2]);plan=J('work/outcome_hud_native_plan_001/source_and_noop.json')
assert pins[paths[0]]==review['authored_sha256']
for x in au['inputs']:assert H((R/x['path']).read_bytes())==x['sha256']
m=J(paths[-1]);iso=R/'build/poc_integrated_1010_009'/m['artifact'];assert iso.stat().st_size==m['bytes']==3482644480;assert m['sha256']=='d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd'
assert pins[paths[-2]]=='f5c8619325489af4cc6c4877fc322d30090b34eb99aa50240aafa1ea2a4bd99e'
files,_=v.filesystem(iso)
def extent(n):
 e=files[n]
 with iso.open('rb') as f:f.seek(e['sector']*2048);b=f.read(e['size'])
 assert len(b)==e['size'];return b
jam=extent('global_en.group');assert jam==(R/'work/integrated_development_image_009/global_en.group').read_bytes();a,z=v.member(jam);txd=jam[a:z];assert txd==(R/'work/integrated_development_image_009/global_en.txd').read_bytes()
b=extent('default.xbe');src=(R/'extracted/disc/default.xbe').read_bytes();assert H(src)==ctx['xbe_sha256']
u=lambda o:struct.unpack_from('<I',src,o)[0];ss=[struct.unpack_from('<9I',src,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(va):
 for s in ss:
  if s[1]<=va<s[1]+s[4]:return s[3]+va-s[1]
 raise ValueError(hex(va))
checks=[]
def check(label,e):
 p=e['file_offset'];raw=bytes.fromhex(e['raw_hex']);assert src[p:p+len(raw)]==b[p:p+len(raw)]==raw,label
 if 'sha256'in e:assert H(raw)==e['sha256']
 checks.append(dict(label=label,file_offset=p,size=len(raw),sha256=H(raw),original_actual009_equal=True))
def walk(x):
 if isinstance(x,dict):
  if 'file_offset'in x and 'raw_hex'in x:yield x
  else:
   for y in x.values():yield from walk(y)
 elif isinstance(x,list):
  for y in x:yield from walk(y)
for path in [paths[2],paths[4],paths[5]]:
 for e in walk(J(path)):check(path+' '+str(e.get('va',e['file_offset'])),e)
constants=[]
for va in [0x30ac70,0x30aaa8,0x30a99c,0x30a9a4,0x30aa14,0x30aa0c,0x30a9a0,0x30afdc,0x30a988,0x30a9b8]:
 p=off(va);raw=src[p:p+4];e=dict(va=hex(va),file_offset=p,raw_hex=raw.hex(),sha256=H(raw),float32=struct.unpack('<f',raw)[0]);check('animation constant',e);constants.append(e)
items=[];programs={}
for auth in au['entries']:
 name=auth['texture_name'];e=next(e for e in plan['english'] if e['name']==name);rv=next(x for x in review['entries'] if x['texture_name']==name);assert rv['draft_text']==auth['draft_text']
 w,h=e['format']['width'],e['format']['height'];s=e['current']['native_txd_offset'];native=txd[s:s+92+w*h];assert H(native)==e['native_sha256'];rgba=decode_bc3(native[92:],w,h);assert H(rgba)==e['rgba_sha256_reference_decoder'];assert H((R/auth['source_png']).read_bytes())==auth['source_png_sha256']
 rows=[]
 for y in range(h):
  runs=[];start=None
  for x in range(w+1):
   yes=x<w and rgba[4*(y*w+x)+3]>0
   if yes and start is None:start=x
   if not yes and start is not None:runs.append([start,x]);start=None
  rows.append(runs)
 masks=[];rect=e['proposed_edit']['rectangle_half_open']
 for label,rect in [('source_snapped',rect),('wider_canvas',[min(4,rect[0]),0,max(w-4,rect[2]),h])]:
  indices=[k for k in range(w*h//16) if rect[0]<=k%(w//4)*4<rect[2] and rect[1]<=k//(w//4)*4<rect[3]];others=[k for k in range(w*h//16) if k not in indices];clean=bytearray(rgba)
  for y in range(rect[1],rect[3]):
   for x in range(rect[0],rect[2]):clean[4*(y*w+x):4*(y*w+x)+4]=bytes(4)
  masks.append(dict(name=label,rectangle_half_open=rect,editable_blocks=indices,protected_blocks=others,clean_RGBA_sha256=H(clean),clean_rule='zero RGBA inside, exact source RGBA outside',adopted=False))
 events=[]
 for record in auth['selection_records']:
  check(name+' event',record['evidence']);ptr,bw,bh,anim=struct.unpack('<IffI',bytes.fromhex(record['evidence']['raw_hex']));p=off(ptr);raw=src[p:src.index(0,p)+1];assert raw[:-1].decode()==name;check(name+' lookup',dict(file_offset=p,raw_hex=raw.hex()))
  if hex(anim) not in programs:
   recs=[]
   for i in range(128):
    q=off(anim)+28*i;raw=src[q:q+28];t,op,*fv=struct.unpack('<fI5f',raw);iv=list(struct.unpack('<7I',raw));evi=dict(file_offset=q,raw_hex=raw.hex(),sha256=H(raw));check(name+' program '+str(i),evi);recs.append(dict(index=i,time=t,opcode=op,float_fields_8_to_24=fv,uint_fields_8_to_24=iv[2:],evidence=evi))
    assert op in [0,1,2],(name,op)
    if op==0:break
   else:raise ValueError('No terminal')
   programs[hex(anim)]=dict(records=recs,terminal_time=t,interpretation='Interpreter advances one 28-byte record per call when record.time<=event.age; opcode0 returns true, opcode1 calls16CF60 with normalized placement/effect, opcode2 calls16CE60. Scheduled effects are not per-record banner scale keyframes. Terminal time is a source timestamp, not measured display duration.')
  events.append(dict(enum=record['enum'],consumer_base=[bw,bh],scale_from_native=[bw/w,bh/h],animation_pointer=hex(anim),source_record=record['evidence']))
 bb=e['nonzero_alpha_bbox_half_open'];items.append(dict(name=name,wording=auth['draft_text'],source_text=auth['source_text_transcription'],human_approval=False,source_png=auth['source_png'],source_png_sha256=auth['source_png_sha256'],individually_viewed=True,format=e['format'],filterAddressing=hex(struct.unpack_from('<I',native,4)[0]),header_hex=native[:92].hex(),native_sha256=e['native_sha256'],source_style=e['color'],visible_ink_bbox=bb,transparent_margins_ltrb=[bb[0],bb[1],w-bb[2],h-bb[3]],alpha_runs_by_row=rows,mask_proposals=masks,events=events,current_payload_ISO_offset=files['global_en.group']['sector']*2048+a+s+92,current_original_native_equal=True))
result=dict(schema=1,pins=pins,current_ISO=dict(path=str(iso.relative_to(R)),size=iso.stat().st_size,sha256_inherited_independent=m['sha256'],whole_iso_rehashed=False,named_group=files['global_en.group'],named_xbe=files['default.xbe'],group_sha256=H(jam),txd_sha256=H(txd),xbe_sha256=H(b),exact_embedded_group=True),items=items,animation_programs=programs,animation_constants=constants,source_current_checks=checks,source_composition_report=paths[3],limits=['Static-only; no runtime, graphics creation, editing, build, UI/process/HDD/EEPROM.','All wording fixed working proposals; no human approval, selection or distribution eligibility.','Masks and clean references proposed only.','Locale load, residency, final blend/tint/sampler, actual frame visibility and overlapping banners remain unverified.'])
save('plan.json',result)
print(json.dumps({'items':[dict(name=x['name'],wording=x['wording'],events=x['events'],masks=[dict(name=m['name'],rect=m['rectangle_half_open'],editable=len(m['editable_blocks']),protected=len(m['protected_blocks'])) for m in x['mask_proposals']]) for x in items],'constants':constants,'programs':{k:dict(records=len(v['records']),terminal_time=v['terminal_time']) for k,v in programs.items()},'checks':len(checks)},ensure_ascii=False,indent=2))
