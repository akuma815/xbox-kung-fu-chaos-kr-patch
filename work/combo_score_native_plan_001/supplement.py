import sys,json,hashlib,struct,re
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path[:0]=[str(R/'work/integrated_image_independent_verify_007'),str(R/'workspace/scripts'),str(R/'work/locked_label_native_codec_001')]
import verify as v
from analyze_jam import txd
from bc3_reference import decode_bc3
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
def save(n,x):
 t=json.dumps(x,ensure_ascii=False,indent=2)+'\n';p=O/n
 if p.exists():assert p.read_text('utf8')==t
 else:p.write_text(t,'utf8')
plan=J('work/combo_score_native_plan_001/source_and_noop.json');ctx=J('work/hud_graphics_consumer_context_001/context.json');action=J('work/action_hud_native_plan_001/plan.json')
pins={};auth={}
for p in ['workspace/text/translation/hud_combo_life_authored_001.json','workspace/text/translation/hud_ko_kill_authored_001.json','work/hud_combo_life_review_001/review.json','work/hud_ko_kill_wording_review_001/review.json','work/ko_kill_semantics_context_001/evidence.json','work/action_hud_native_001/candidate_001/global_en.txd','work/action_hud_native_001/review.json','work/action_hud_native_plan_001/plan.json']:
 pins[p]=H((R/p).read_bytes())
 if 'authored' in p:
  a=J(p)
  for e in a['entries']:auth[e['texture_name']]=e
  for e in a['inputs']:assert H((R/e['path']).read_bytes())==e['sha256']
src=(R/'extracted/disc/default.xbe').read_bytes();assert H(src)==ctx['xbe_sha256'];isos={};bins={}
for version in ['008','009']:
 m=J('build/poc_integrated_1010_'+version+'/manifest.json');iso=R/('build/poc_integrated_1010_'+version)/m['artifact'];assert iso.stat().st_size==m['bytes'];files,_=v.filesystem(iso)
 def extent(n):
  e=files[n]
  with iso.open('rb') as f:f.seek(e['sector']*2048);b=f.read(e['size'])
  assert len(b)==e['size'];return b
 jam=extent('global_en.group');a,z=v.member(jam);t=jam[a:z];b=extent('default.xbe');bins[version]=b
 records=[]
 for e in plan['english']:
  rec=next(x for x in txd(t)['textures'] if x['name']==e['name']);s=rec['struct_offset'];n=t[s:s+rec['struct_size']];assert H(n)==e['native_sha256'];nt=t[:s]+n[:92]+b''.join(n[i:i+16] for i in range(92,len(n),16))+t[s+len(n):];assert nt==t and jam[:a]+nt+jam[z:]==jam
  records.append(dict(name=e['name'],native_sha256=H(n),native_offset_txd=s,payload_offset_iso=files['global_en.group']['sector']*2048+a+s+92,native_txd_jam_noop=True))
 isos[version]=dict(path=str(iso.relative_to(R)),size=iso.stat().st_size,whole_ISO_sha256_from_manifest=m['sha256'],whole_iso_rehashed=False,named_group=files['global_en.group'],named_xbe=files['default.xbe'],group_sha256=H(jam),txd_sha256=H(t),xbe_sha256=H(b),records=records)
checks=[]
def walk(x):
 if isinstance(x,dict):
  if 'file_offset' in x and 'raw_hex' in x:yield x
  else:
   for y in x.values():yield from walk(y)
 elif isinstance(x,list):
  for y in x:yield from walk(y)
for path in ['work/hud_graphics_consumer_context_001/context.json','work/hud_graphics_consumer_context_addendum_001/evidence.json','work/hud_graphics_consumer_context_addendum_002/evidence.json','work/ko_kill_semantics_context_001/evidence.json','work/action_hud_native_plan_001/plan.json']:
 pins[path]=H((R/path).read_bytes())
 for e in walk(J(path)):
  p=e['file_offset'];raw=bytes.fromhex(e['raw_hex'])
  if src[p:p+len(raw)]!=raw:continue
  assert bins['009'][p:p+len(raw)]==raw and bins['008'][p:p+len(raw)]==raw
  checks.append(dict(source=path,va=e.get('va'),file_offset=p,size=len(raw),sha256=H(raw),original_actual008_actual009_equal=True))
u=lambda o:struct.unpack_from('<I',src,o)[0];ss=[struct.unpack_from('<9I',src,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(va):
 for s in ss:
  if s[1]<=va<s[1]+s[4]:return s[3]+va-s[1]
 raise ValueError(va)
constants=[]
for va in sorted({int(x,16) for k in ['combo_draw','feedback_update'] for i in ctx['evidence'][k]['instructions'] for x in re.findall(r'\[0x((?:30|2d)[0-9a-f]+)\]',i['operands'])}):
 p=off(va);raw=src[p:p+4];assert bins['009'][p:p+4]==raw;constants.append(dict(va=hex(va),file_offset=p,raw_hex=raw.hex(),float32=struct.unpack('<f',raw)[0]))
items=[]
styles={'hud_last_combo':'red angular two-line LAST / COMBO, dark edging','hud_too_slow':'gold/yellow angular two-line TOO / SLOW, dark edging','hud_wrong_button':'gold/yellow angular two-line WRONG / BUTTON, dark edging','hud_pts':'cream/white PTS. with dark shaded edging','hud_kill':'cream/white KILL with dark shaded edging','hud_super_kill':'gold/yellow SUPER KILL!!! with dark shaded edging','hud_ko':'cream/white KO, retained protected neighbor'}
for e in plan['english']:
 n=e['name'];w,h=e['format']['width'],e['format']['height'];rgba=__import__('PIL.Image',fromlist=['Image']).open(R/e['source_png']).convert('RGBA').tobytes();assert H(rgba)==e['rgba_sha256_reference_decoder'];rect=e['proposed_edit']['rectangle_half_open'];proposals=[]
 for label,box in [('source_snapped',rect),('wider_canvas',[min(4,rect[0]),0,max(w-4,rect[2]),h])]:
  edit=[i for i in range(w*h//16) if box[0]<=i%(w//4)*4<box[2] and box[1]<=i//(w//4)*4<box[3]];clean=bytearray(rgba)
  for y in range(box[1],box[3]):
   for x in range(box[0],box[2]):clean[4*(y*w+x):4*(y*w+x)+4]=bytes(4)
  proposals.append(dict(label=label,rect=box,editable_blocks=edit,protected_blocks=[i for i in range(w*h//16) if i not in edit],clean_rgba_sha256=H(clean),clean_rule='RGBA zero inside rectangle, exact decoded source outside',adopted=False))
 if n=='hud_ko':proposals=[]
 items.append(dict(name=n,phrase=auth[n]['draft_text'],changed_target=n!='hud_ko',source_visual_inspected=True,source_style=styles[n],native=e['format'],source_alpha_bbox=e['nonzero_alpha_bbox_half_open'],proposals=proposals,protected_entire_native=n=='hud_ko',no_ornament_observed=True,human_approval=False))
alphabet={}
for e in ctx['alphabet47']:alphabet.setdefault(e['token'],e)
recipes=['m','s','t','f','w','T','c','j','r','i','I','S','K','d k','D k','d K','D K','dw','Dw']+[str(n)+' '+k+' C' for n in [5,10,95,100] for k in ['k','K']]
compositions=[]
for recipe in recipes:
 for label,sx,sy in [('ordinary4',17.6,17.6),('ordinary5',20,20),('ordinary6',22.4,22.4),('style0',19.2,19.2),('style3base',25.6,25.6),('style3trough',19.2,19.2),('style3terminal95',32,19.2),('style3terminal99',62.9248,14.08)]:
  x=0;tokens=[]
  for c in recipe:
   e=alphabet[c];tokens.append(dict(token=c,texture=e['texture'],x=x,width=e['width_units']*sx,height=e['height_units']*sy));x+=e['width_units']*sx*.8
  compositions.append(dict(recipe=recipe,diagnostic_sample=label,tokens=tokens,source_advance=.8,caller_scope='style samples form a diagnostic cross-product, not proof each recipe uses each style'))
score_lines=[str(n)+'p' for n in [-2147483648,-100,-1,0,1,9,10,99,100,999,2147483647]]+[' 100p']
save('plan.json',dict(scope='six fixed replacements plus fully protected KO; technical plan only',pins=pins,actual_ISOs=isos,source_current_checks=checks,constants=constants,items=items,styles=action['styles'],feedback_super_kill=ctx['feedback7'][-1],composition_recipes=recipes,composition_geometry=compositions,score_line_fixtures=score_lines,score_line_rule='number FIRST, p suffix follows; counter retains leading space; second line stored scale, first line 0.8 times stored scale',rendering='NOT_RUN; no artwork or native writes',source_mask_warning='verify_plan.py inherited proposals for KO are descriptive source geometry only; this plan supersedes them with entire-native protection'))
text='Bound source/current009 existing disassembly. x86-32. No new complete CFG or runtime claim.\n'
for k in ['combo_constructor','combo_draw','combo_failure_evaluation','feedback_select','feedback_update','kill_points']:
 text+='\n'+k+'\n'+'\n'.join(i['va']+' '+i['bytes']+' '+i['mnemonic']+' '+i['operands'] for i in ctx['evidence'][k]['instructions'])+'\n'
p=O/'consumer_disassembly.txt'
if p.exists():assert p.read_text('utf8')==text
else:p.write_text(text,'utf8')
print(json.dumps({'items':len(items),'variants':len(plan['same_name_inventory_variants']),'bound_records':len(checks),'constants':constants,'compositions':len(compositions)},indent=2))
