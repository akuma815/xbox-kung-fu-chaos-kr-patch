"""Frozen catalog013 667-record development resource. File-only, no UI/runtime.

No prose revision, source writes, release output, or implicit latest-file input.
Every mechanically invalid selected record blocks the entire requested trial.
"""
import argparse, hashlib, json, math, re, struct
from pathlib import Path
from collections import Counter
from prepare_translation_context import validate_baseline
from preflight_draft_text_001 import scan, validate, recompose, verify_parse
from build_menu_resource_candidate_003 import assemble, parse_jam, verify_plan, parse_txd
from verify_jam_sequential_003 import simulate, directory_view

ROOT=Path(__file__).resolve().parents[2]
PINPATH='workspace/scripts/ui667_build_004_pins.json'
PINHASH='47d55283922306482cc09e50728e7e65619178118aa1e7fc2e1b7dbaea26b3ab'
AUDIT='work/analysis/ui_font_requirements_014.json'
CAT='workspace/text/reports/draft_worklist_013.json'
DICTIONARY='work/expanded_font_dictionary_004_three_font/assets/'
ISO='original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
ISO_SHA='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
ISO_SIZE=3478323200
GROUP_SHA='eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8'
BASE='workspace/text/source/global_en_strings.json'
LIMITS=[
 'Local non-distributable development input policy: exact 667 unapproved drafts only; not a release candidate.',
 'Unresolved IDS_BUTTON_PLAY and all other 448 primary source rows remain original. All 14 save aliases stay exact.',
 'Later epilogue64/training-menu21 and all nine biographies are excluded. Font spare repertoire does not select text.',
 'Only statically or conditionally joined routes from frozen audit014 are selected. Later writers, accepted state and visibility remain conditional.',
 'Actual ABC metrics and known individual consumer capacities are checked; composed-screen visibility, animation, shadows, clipping, overscan and neighboring elements are unverified.',
 'Synthetic level/combat combinations are not accepted-state proof. Existing finite composition evidence is retained without inventing universal layout approval.',
 'SIMPLE/ORNATE 512x2048, SYSTEM 512x512 GPU acceptance, transient allocations, peak memory and residency are unverified.',
 'Sequential JAM storage/read selection is verified; guest XDVDFS, real loader allocation and runtime consumption remain unverified.',
 'No emulator, window, input, focus, process control, settings, save, BIOS or network operation is performed.',
 'No human wording/font-design approval, title-video change, runtime pass, distributable patch or release is claimed.'
]

def require(ok,message):
 if not ok: raise ValueError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def encode(j):return (json.dumps(j,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf8')
def load(p):return json.loads((ROOT/p).read_bytes())
def checked(raw,digest,label):
 require(sha(raw)==digest,'Stale input: '+label);return raw
def pins_check():
 pins=json.loads(checked((ROOT/PINPATH).read_bytes(),PINHASH,PINPATH))['pins']
 for p,h in pins.items():checked((ROOT/p).read_bytes(),h,p)
 return pins
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]

def abc(blob):
 require(len(blob)>=28,'Truncated ABC header')
 h=struct.unpack_from('<7I',blob);require(len(blob)==28+24*h[6] and h[6]>225,'ABC framing')
 g={};codes=[]
 for i in range(h[6]):
  u,v,u1,v1,a,w,c,cp=struct.unpack_from('<4f3hH',blob,28+24*i)
  require(all(math.isfinite(z)for z in [u,v,u1,v1]) and 0<=u<=u1<=1 and 0<=v<=v1<=1,'ABC finite normalized bounds')
  require(a+c>=0 and w>=0,'Negative ABC metrics')
  if cp in g:require(cp==127 and g[cp]['advance']==a+c,'Unmodeled duplicate codepoint')
  else:g[cp]=dict(advance=a+c,index=i,uv=[u,v,u1,v1],metrics=[a,w,c])
  if i:codes.append(cp)
 require(codes==sorted(set(codes)),'ABC lookup suffix not strictly sorted')
 # Simulate the observed binary-search population separately for every glyph.
 for cp in codes:
  lo,hi=1,h[6]-1;found=None
  while lo<=hi:
   mid=(lo+hi)//2;q=struct.unpack_from('<H',blob,28+24*mid+22)[0]
   if q==cp:found=mid;break
   if q<cp:lo=mid+1
   else:hi=mid-1
  require(found is not None and struct.unpack_from('<H',blob,28+24*found+22)[0]==cp,'ABC binary lookup failure')
 return h,g

def select(a,cat,rows):
 require(len(rows)==1115 and len({r['id']for r in rows})==1115,'Source denominator')
 require(a['catalog_bindings']==cat['records'] and len(cat['records'])==668,'Frozen catalog/audit disagreement')
 cb={r['id']:r for r in cat['records']};rb={r['id']:r for r in rows};selected={};bindings=[]
 require(len(a['entries'])==668 and len({e['id']for e in a['entries']})==668,'Audit identity duplicate')
 for e in a['entries']:
  b=cb[e['id']];r=rb[e['id']]
  require(e['wording_id']==b['wording_id'] and e['draft_text']==b['draft_text'],'Catalog wording drift: '+e['id'])
  require(e['draft_path']==b['draft_path'] and e['draft_sha256']==b['draft_sha256'],'Draft binding drift: '+e['id'])
  require(e['source_line_sha256']==b['source_line_sha256']==sha(bytes.fromhex(r['raw_line_hex'])),'Source identity drift: '+e['id'])
  require(b['source_text']==r['raw_value'] and b['source_key']==r['key'],'Source text/key drift: '+e['id'])
  require(b['distribution_eligible'] is False and b['human_approval']=='not_received','Approval state drift: '+e['id'])
  d=json.loads(checked((ROOT/b['draft_path']).read_bytes(),b['draft_sha256'],b['draft_path']))
  matches=[x for x in d['entries']if x['id']==e['id']]
  require(len(matches)==1 and matches[0]['draft_text']==e['draft_text'],'Exact draft join: '+e['id'])
  if not e['required_font_families']:continue
  try:validate(r['raw_value'],e['draft_text'])
  except ValueError as ex:raise ValueError(e['id']+': '+str(ex)) from ex
  require(r['raw_value'].count('"')==e['draft_text'].count('"'),'Literal quote changed: '+e['id'])
  require([len(x)-len(x.rstrip(' '))for x in r['raw_value'].split(r'\n')]==[len(x)-len(x.rstrip(' '))for x in e['draft_text'].split(r'\n')],'Per-segment terminal blanks changed: '+e['id'])
  require(not any(0xD800<=ord(c)<=0xDFFF for c in e['draft_text']),'Unpaired surrogate: '+e['id'])
  for button in ['START','BACK']:
   require(r['raw_value'].count(button)==e['draft_text'].count(button),'Protected button label: '+e['id'])
  selected[e['id']]=e['draft_text'];bindings.append(dict(id=e['id'],wording_id=e['wording_id'],source_key=r['key'],source_line_sha256=e['source_line_sha256'],draft_path=e['draft_path'],draft_sha256=e['draft_sha256'],draft_text=e['draft_text'],required_font_families=e['required_font_families'],protected_tokens=scan(e['draft_text'])[0],route_evidence=e['references']))
 require(len(selected)==667 and set(cb)-set(selected)=={'global_en:IDS_BUTTON_PLAY'},'Exact 667 selection gate')
 aliases=load('work/analysis/level_save_alias_compatibility_001.json')['source_alias_fallback_population']
 require(len(aliases)==14,'Alias denominator')
 for v in aliases:
  require(v['id']not in selected and bytes.fromhex(rb[v['id']]['raw_line_hex'])==bytes.fromhex(v['original_line_hex']),'Protected save alias: '+v['id'])
 return selected,bindings,aliases

def metrics(a,blobs,selected):
 glyph={f:abc(blobs['fe_font_'+f[5:].lower()+'.abc'])for f in ['FONT_SIMPLE','FONT_ORNATE','FONT_SYSTEM']}
 icon=load('work/analysis/instruction_text_consumer_001.json')['action_icon_evidence']['actions'];configs={}
 for action in icon:
  for alt in action['alternatives']:configs.setdefault((alt['table'],alt['configuration_selector']),{})[action['token']]=alt['measured_advance_at_SIMPLE_height23']
 results=[];byid={e['id']:e for e in a['entries']};counts=Counter()
 for model in a['actual_metric_models']:
  id=model['id'];require(id in selected and model['wording_id']==byid[id]['wording_id'],'Metric source identity')
  e=byid[id];profiles=[]
  for family in e['required_font_families']:
   required={int(x[2:],16)for x in e['rendered_glyph_repertoire']['codepoints']}
   missing=required-set(glyph[family][1]);require(not missing,id+': missing '+family+' '+str(sorted(missing)));counts[family]+=1
  for old in model['profiles']:
   family=old['family'];require(family in e['required_font_families'],'Metric family drift')
   style=a['style_evidence'][str(old['style_index'])];require(style['font']==family,'Style family drift')
   text=selected[id];prefix=re.match(r'^<0\.[789]>',text);mult=float(prefix[0][1:-1])if prefix else 1.;body=text[prefix.end():]if prefix else text
   require([x['text']for x in old['rows']]==body.split(r'\n'),'Metric row/control drift: '+id)
   scale=f32(f32(style['scale'])*f32(mult));spacing=f32(style['line_spacing']);h,g=glyph[family];rows=[]
   for ri,row in enumerate(body.split(r'\n')):
    ts=re.findall(r'\\.|[^\\]',row);actions=[t for t in ts if t.startswith('\\')];ordinary=[t for t in ts if not t.startswith('\\')]
    require(all(ord(t)in g for t in ordinary),'Missing metric glyph: '+id)
    advance=sum(g[ord(t)]['advance']for t in ordinary)
    if actions:
     require(family=='FONT_SIMPLE','Unproven action-icon consumer: '+id)
     alternatives=[dict(table=k[0],selector=k[1],width=f32((advance+sum(cm[t]for t in actions))*scale))for k,cm in sorted(configs.items())]
    else:alternatives=[dict(width=f32(advance*scale))]
    widths=[v['width']for v in alternatives]
    rows.append(dict(row_1based=ri+1,text=row,blank=not row,width_range=[min(widths),max(widths)],controller_alternatives=alternatives if actions else []))
   height=float(h[1])
   for _ in rows[1:]:height=f32(height+h[1]*spacing)
   height=f32(height*scale);width=max(v['width_range'][1]for v in rows)
   # Frozen source consumers: keyed instruction slots use640x480; source
   # subtitle and HUD factories use640x200. Remaining640 screen-width check
   # is only a conservative nominal diagnostic, not an invented narrower box.
   si=style['index'];maxh=200 if si in [3,4] else 480
   require(width<=640,f'{id}: style{si} width{width}>640 nominal units')
   require(height<=maxh,f'{id}: style{si} height{height}>{maxh} consumer units')
   profiles.append(dict(style_index=si,family=family,scale=scale,line_spacing=spacing,rows=rows,max_width=width,height=height,capacity=dict(width=640,height=maxh,source='frozen audit014/consumer002'if si in [3,4,23,24,25,26]else 'nominal screen only; narrower consumer not proven'),whole_screen_fit_verified=False))
  results.append(dict(id=id,wording_id=model['wording_id'],profiles=profiles))
 require(len(results)==667 and sum(len(x['profiles'])for x in results)==874,'Metric denominator')
 require(dict(counts)=={'FONT_SIMPLE':409,'FONT_ORNATE':252,'FONT_SYSTEM':6},'Per-font denominator')
 return dict(records=results,summary=dict(records=667,profiles=874,per_font_records=dict(counts),missing=0,max_width=max(p['max_width']for x in results for p in x['profiles']),max_height=max(p['height']for x in results for p in x['profiles']),runtime_verified=False),composed_screen_limits=a['composed_screen_limits'])

def verify_strings(source,output,rows,selected,plan):
 require(verify_parse(output,rows,selected,plan)==448,'Retained row denominator')
 pos=outpos=0;inverse=[];segments=[]
 for r,offset,size in plan:
  start=r['line_offset'];end=start+r['line_size']
  require(source[pos:start]==output[outpos:offset],'Protected non-record range changed')
  inverse.append(output[outpos:offset]);inverse.append(bytes.fromhex(r['raw_line_hex']))
  segments.append(dict(id=r['id'],selected=r['id']in selected,source_offset=start,source_size=end-start,output_offset=offset,output_size=size,source_sha256=sha(source[start:end]),output_sha256=sha(output[offset:offset+size])))
  pos=end;outpos=offset+size
 require(source[pos:]==output[outpos:],'Protected trailing bytes changed');inverse.append(output[outpos:])
 require(b''.join(inverse)==source,'Complete source inverse roundtrip')
 return segments

def independent_members(blob):
 """Separate sequential extraction, not placement output or record-sector seek."""
 require(blob[:4]==b'JAM1' and int.from_bytes(blob[540:544],'little')==0,'JAM type0')
 start=int.from_bytes(blob[4:8],'little');count=int.from_bytes(blob[544:548],'little');base=532+int.from_bytes(blob[548:552],'little')
 require(base==556 and count==58 and start==4096,'JAM source applicability')
 cursor=start;out={}
 for i in range(count):
  o=base+28*i;ns=o+int.from_bytes(blob[o+4:o+8],'little');require(base+count*28<=ns<start,'JAM name bounds')
  end=blob.find(b'\0',ns,start);require(end>=ns,'JAM name terminator');name=blob[ns:end].decode('ascii')
  require(name not in out and Path(name).name==name,'JAM duplicate/unsafe member')
  n=int.from_bytes(blob[o+12:o+16],'little');sector=int.from_bytes(blob[o+8:o+12],'little')
  require(n>0 and cursor+n<=len(blob)and sector*2048==cursor,'Noncontiguous/invalid sequential JAM')
  out[name]=blob[cursor:cursor+n];stop=(cursor+n+2047)//2048*2048
  require(blob[cursor+n:stop]==bytes(stop-cursor-n),'JAM alignment bytes');cursor=stop
 require(cursor==len(blob) and start+int.from_bytes(blob[8:12],'little')==len(blob),'JAM final bounds')
 return out

def verify_resource(source,output,replacements,writes,body):
 verify_plan(source,output,writes,body);members=parse_jam(source);actual=independent_members(output)
 require(set(actual)==set(members),'JAM member population')
 checks=[]
 for name,m in members.items():
  old=source[m['offset']:m['offset']+m['size']];wanted=replacements.get(name,old)
  require(actual[name]==wanted,'JAM payload mismatch: '+name)
  checks.append(dict(name=name,changed=old!=actual[name],selected_replacement=name in replacements,source_sha256=sha(old),output_sha256=sha(actual[name]),output_size=len(actual[name])))
 require(sum(x['changed']for x in checks)==5 and sum(not x['changed']for x in checks)==53,'Expected five changed/53 exact members')
 desired={name:sha(b)for name,b in actual.items()};seq=simulate(output,desired);require(seq['pass'],'JAM sequential consumer selection')
 require(directory_view(output)==desired,'JAM directory lookup disagreements')
 require(len(parse_txd(actual['global_en.txd'])[1])==73,'TXD population')
 return actual,checks,seq

def build_data(check_iso=True):
 inputs=pins_check();a=load(AUDIT);cat=load(CAT);base=load(BASE);raw=(ROOT/base['source_path']).read_bytes();rows=validate_baseline(base,raw)
 selected,bindings,aliases=select(a,cat,rows)
 no_op,p=recompose(raw,rows,{});require(no_op==raw and verify_parse(no_op,rows,{},p)==1115,'All1115 no-op roundtrip')
 text,plan=recompose(raw,rows,selected);segments=verify_strings(raw,text,rows,selected,plan)
 blobs={name:(ROOT/DICTIONARY/name).read_bytes()for name in ['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']}
 parent=load('work/expanded_font_dictionary_004_parent_verify/verification.json');require(parent['status']=='PASS_STATIC_DICTIONARY_BYTES_ONLY','Independent dictionary gate')
 for name,b in blobs.items():checked(b,parent['inputs'][DICTIONARY+name],name)
 fresh_metrics=metrics(a,blobs,selected)
 source=checked((ROOT/'extracted/disc/global_en.group').read_bytes(),GROUP_SHA,'original group');members=parse_jam(source);require(len(members)==58,'Original JAM denominator')
 if check_iso:
  src=ROOT/ISO;require(src.stat().st_size==ISO_SIZE and file_sha(src)==ISO_SHA,'Immutable ISO source identity')
  with src.open('rb')as f:
   f.seek(112355*2048);require(f.read(len(source))==source,'Original ISO group bytes')
 for name,m in members.items():require(source[m['offset']:m['offset']+m['size']]==(ROOT/'extracted/jam/global_en'/name).read_bytes(),'Original extracted member mismatch: '+name)
 replacements=dict(blobs,**{'strings.inf':text});output,writes,body=assemble(source,replacements)
 actual,checks,seq=verify_resource(source,output,replacements,writes,body)
 verify_strings(raw,actual['strings.inf'],rows,selected,plan)
 require(pins_check()==inputs,'Concurrent input drift')
 report=dict(candidate_version='004',status='PASS_STATIC_ONLY_NON_DISTRIBUTABLE_RESOURCE',policy='development_only_frozen_catalog013_exact667',human_approved=False,distribution_eligible=False,runtime_verified=False,source_iso_sha256=ISO_SHA,source_iso_bytes=ISO_SIZE,source_group_sha256=GROUP_SHA,source_group_bytes=len(source),candidate_sha256=sha(output),candidate_bytes=len(output),selected_strings=667,preserved_strings=448,source_rows=1115,no_op_roundtrip=True,source_inverse_roundtrip=True,save_aliases_preserved=aliases,unresolved_retained=['global_en:IDS_BUTTON_PLAY'],excluded_later_catalogs=True,biographies_excluded=9,inputs=inputs,pinfile_sha256=PINHASH,producer_sha256=file_sha(__file__),wording_bindings=bindings,inf_segments=segments,writes=writes,body=body,member_checks=checks,sequential_loader=seq,layout='compact_sequential_directory_order',modified_members=5,preserved_members=53,members=58,metric_summary=fresh_metrics['summary'],limits=LIMITS)
 assets={'global_en.group':output,'strings.inf':text,'verification.json':encode(report),'actual_metrics.json':encode(fresh_metrics),'NON_DISTRIBUTABLE.txt':('\n'.join(LIMITS)+'\n').encode()}
 return assets,report

def write_new(out,assets):
 out=out.resolve();require(out.parent==(ROOT/'work').resolve(),'Output must be a new direct work child')
 require(not out.exists(),'Refuse output collision: '+str(out));out.mkdir()
 for name,b in assets.items():
  with(out/name).open('xb')as f:f.write(b)
  require((out/name).read_bytes()==b,'Complete readback: '+name)

def main():
 p=argparse.ArgumentParser();p.add_argument('--output-dir',default='work/ui667_resource_candidate_004');p.add_argument('--check-only',action='store_true');args=p.parse_args();out=ROOT/args.output_dir
 if not args.check_only:require(not out.exists(),'Refuse output collision')
 assets,report=build_data()
 if args.check_only:
  for name,b in assets.items():require((out/name).read_bytes()==b,'Reproduction mismatch: '+name)
 else:write_new(out,assets)
 print(json.dumps({k:report[k]for k in ['status','candidate_sha256','candidate_bytes','selected_strings','preserved_strings','modified_members','preserved_members','metric_summary']},indent=2))
if __name__=='__main__':main()
