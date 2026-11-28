from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[2]; W=Path(__file__).parent
H=lambda x:hashlib.sha256(x).hexdigest()
def load(f):return json.loads((R/f).read_text('utf-8'))
ctx=load('work/hud_graphics_consumer_context_001/context.json'); old=load('work/lives_prefix_composition_001/evidence.json')
rows=[r for r in load('work/remaining_translation_inventory_001/global_en_graphics_comparison_73.json') if any(s in r['identity']['name'] for s in ['life','lives','bonus']) and r['identity']['name']!='hud_fail_lives']; assert len(rows)==12
word={u['id'].split(':')[-1]:u['proposal_verbatim'] for u in load('work/hud_combo_life_review_001/review.json')['units']}
word.update({u['texture_name']:u['draft_text'] for u in load('work/hud_locked_bonus_wording_review_001/review.json')['entries']})
src=(R/'extracted/disc/default.xbe').read_bytes(); txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
base=load('work/remaining_translation_inventory_001/baseline_proof.json'); direct={}
xbe_entry=next(e for e in load('work/remaining_text_population_001/disc_scope.json') if e['path']=='default.xbe')
for ver in ['008','009']:
 with (R/base[ver]['iso']).open('rb') as f:
  f.seek(base[ver]['direct_read_group_offset']); group=f.read(base[ver]['direct_read_group_size']); assert H(group)==base[ver]['direct_read_group_sha256']
  f.seek(xbe_entry['offset']); xb=f.read(xbe_entry['size'])
 b=(R/f'work/integrated_development_image_{ver}/global_en.txd').read_bytes(); assert b in group
 direct[ver]={'xbe_sha256':H(xb),'xbe_iso_offset':xbe_entry['offset'],'group_sha256':H(group),'txd_sha256':H(b)}
 if ver=='009':current=xb
 for r in rows:
  n=r['native_'+ver]; assert H(b[n['struct_offset']:n['struct_offset']+n['struct_size']])==r['identity']['struct_sha256']
for r in rows:
 t=r['identity']; assert H(txd[t['struct_offset']:t['struct_offset']+t['struct_size']])==t['struct_sha256']
 r['fixed_authored_wording_verbatim']=word.get(t['name']); r['wording_selection']='unselected; preserve existing proposal; LIVES composition unresolved' if t['name']=='hud_lives' else 'authored/reviewed proposal, not human approval'
 r['consumer_descriptors']=[{'class':key,**x} for key in ['alphabet47','feedback7','banner27'] for x in ctx[key] if x['texture']==t['name']]
 r['source_png']='work/graphics_text_population_002/'+t['png']
 r['native_plan']={'format':'Xbox platform5, BC3/DXT5, xbox_format15, one mip, alpha; 4x4 blocks of16 bytes','pixel_payload_offset_in_struct':92,'editable_mask':None,'clean_reference':None,'protected_pixels':'all source pixels until per-asset mask and clean reference adopted','no_op':'original native struct identity freshly verified in source and both ISO groups; decode/re-encode equivalence NOT run, not claimed','required':'freeze text-removal clean reference and binary pixel/block mask; preserve outside mask, metadata/name/order/size; partial BC3 block edits require decoded protected-pixel equality or explicitly adopted block policy'}
pins=[]
def walk(x,label):
 if isinstance(x,dict):
  if ('file_offset' in x and 'raw_hex' in x) or ('file_start' in x and 'hex' in x):
   off=x.get('file_offset',x.get('file_start')); off=int(off,0) if isinstance(off,str) else off; raw=bytes.fromhex(x.get('raw_hex',x.get('hex')));assert src[off:off+len(raw)]==raw
   pins.append({'label':label,'va':x.get('va',x.get('start',x.get('va_start'))),'source_file_offset':off,'size':len(raw),'source_sha256':H(raw),'source_raw_hex':raw.hex(),'current009_sha256':H(current[off:off+len(raw)]),'current009_equal_source':current[off:off+len(raw)]==raw})
  else:
   for k,v in x.items():walk(v,label+'/'+str(k))
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,label+'/'+str(i))
for k in ['sprite_factory','sprite_binding','texture_lookup','alphabet_load','alphabet_factory','alphabet_select','alphabet_layout_draw','popup_two_lines','popup_pool','feedback_load','feedback_select','feedback_update','banner_dispatch','banner_load','banner_create','banner_animation']:walk(ctx['evidence'][k],k)
walk(old['evidence'],'lives_prefix')
walk(old['neighbors'],'format_neighbors')
walk(load('work/hud_graphics_consumer_context_addendum_001/evidence.json')['evidence'],'addendum001')
for r in rows:walk(r['consumer_descriptors'],r['identity']['name'])
assert all(p['current009_equal_source'] for p in pins)
result={'scope':'plan only; full12 life/bonus family; no wording changes, image creation, executable or ISO changes','user_semantics':'Observed LIVES/LIFE UP displays refer to 목숨, confirmed by user. Separate proven energy branch remains explicit.','source_xbe_sha256':H(src),'current_direct_read':direct,'rows':rows,'code_pins':pins,'code_pin_count':len(pins),'limits':'Source static records compared directly to current009 XBE. Does not establish current runtime selection/residency/display. Mask and clean-reference not prepared; no encoding round-trip claim.'}
(W/'plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf-8')
print('12 assets original in both ISO008/009; unchanged code records',len(pins)); print('current009 XBE',H(current))
for r in rows: print(r['identity']['name'],r['fixed_authored_wording_verbatim'],r['identity']['width'],r['identity']['height'])


