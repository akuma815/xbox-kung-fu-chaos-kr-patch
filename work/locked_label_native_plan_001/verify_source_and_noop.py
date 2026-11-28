"""Read-only source verification and in-memory unchanged native reinsertion. No asset writes."""
import sys,json,hashlib,struct,platform,importlib.metadata
from pathlib import Path
from collections import Counter
from PIL import Image
import PIL,texture2ddecoder
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'workspace/scripts'))
from analyze_jam import txd
from survey_text_populations import parse_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
def check(v,m):
 if not v: raise ValueError(m)
def main():
 survey=json.loads((R/'work/analysis/text_population_survey_001.json').read_text())
 textures=json.loads((R/'work/graphics_text_population_002/textures.json').read_text())
 assets=json.loads((R/'work/graphics_text_population_002/assets.json').read_text())
 iso=next((R/'original').glob('*.iso')); variants=[]
 for t in textures:
  if t['name']!='fe_locked':continue
  a=assets[t['asset_index']];c=next(c for c in survey['containers'] if c['container']==a['container'])
  with iso.open('rb') as f:f.seek(c['iso_offset']);archive=f.read(c['size'])
  check(H(archive[:c['header_bytes_read']])==c['header_sha256'],'header identity')
  check(archive==(R/'extracted/disc'/a['container']).read_bytes(),'archive vs ISO')
  _,_,members=parse_metadata(archive[:c['header_bytes_read']],len(archive))
  m=next(m for m in members if m['name']==a['member']);check(m['offset']==a['member_offset'] and m['size']==a['size'],'member location')
  b=archive[m['offset']:m['offset']+m['size']];check(H(b)==a['sha256'],'member hash')
  check(b==(R/'extracted/jam'/Path(a['container']).stem/a['member']).read_bytes(),'extracted member')
  parsed=txd(b);rec=parsed['textures'][t['texture_ordinal']];check(rec['name']=='fe_locked' and rec['struct_offset']==t['struct_offset'],'native parse')
  s=t['struct_offset'];native=b[s:s+t['struct_size']];raw=native[92:];check(H(native)==t['struct_sha256'] and H(raw)==t['pixel_sha256'],'native/payload')
  check(struct.unpack_from('<IHHHHBBBBI',native,72)==(1280,1,0,128,32,32,1,4,15,4096),'format')
  im=Image.frombytes('RGBA',(128,32),raw,'bcn',(3,'DXT5'));reference=Image.open(R/'work/graphics_text_population_002'/t['png']).convert('RGBA')
  check(im.tobytes()==reference.tobytes() and H(im.tobytes())==t['rgba_sha256'],'reference pixels')
  independent=Image.frombytes('RGBA',(128,32),texture2ddecoder.decode_bc3(raw,128,32),'raw','BGRA')
  delta=max(abs(x-y) for x,y in zip(im.tobytes(),independent.tobytes()));check(delta<=1,'decoder disagreement')
  # Native-preserving serializer. This is NOT a lossy decode/re-encode test.
  rebuild_native=native[:92]+b''.join(raw[i:i+16] for i in range(0,4096,16));check(rebuild_native==native,'native no-op')
  rebuild_txd=b[:s]+rebuild_native+b[s+len(native):];check(rebuild_txd==b and txd(rebuild_txd)==parsed,'TXD no-op')
  rebuild_archive=archive[:m['offset']]+rebuild_txd+archive[m['offset']+m['size']:];check(rebuild_archive==archive,'archive no-op')
  variants.append({'asset':a,'texture':t,'archive':{'iso_offset':c['iso_offset'],'size':len(archive),'sha256':H(archive),'member_count':len(members)},'payload_offsets':{'txd':s+92,'archive':m['offset']+s+92,'iso':c['iso_offset']+m['offset']+s+92},'alpha_bbox_half_open':im.getchannel('A').getbbox(),'alpha_histogram':dict(Counter(im.getchannel('A').tobytes())),'independent_decode_max_delta':delta,'roundtrip':{'native_bytes':len(native),'txd_bytes':len(b),'archive_bytes':len(archive),'byte_identity':True,'changed_bytes':0,'mode':'retain compressed blocks; parse/splice unchanged native and member in memory; no general BC3 encoder claim'}})
 en=next(v for v in variants if v['asset']['container']=='global_en.group')
 editable=[i for i in range(256) if 3<=i%32<29 and 1<=i//32<7]
 paths=['workspace/text/translation/hud_locked_bonus_authored_001.json','work/hud_locked_bonus_wording_review_001/review.json','work/locked_bonus_graphics_context_001/evidence.json','work/graphics_text_population_002/textures.json','work/graphics_text_population_002/assets.json','workspace/scripts/analyze_jam.py','workspace/scripts/survey_text_populations.py']
 out={'schema':1,'source':{'iso_path':str(iso.relative_to(R)),'size':iso.stat().st_size,'full_hash_status':'inherited; not rehashed here','prior_source':survey['source']},'inputs':{p:H((R/p).read_bytes()) for p in paths},'toolchain':{'python':platform.python_version(),'pillow':PIL.__version__,'texture2ddecoder':importlib.metadata.version('texture2ddecoder')},'variants':variants,'same_name_population_scope':'Exact fe_locked in existing full graphics texture inventory; no completeness claim for aliases or unenumerated/dynamic consumers','english_same_payload_inventory_matches':[{'asset':assets[t['asset_index']]['container'],'name':t['name'],'ordinal':t['texture_ordinal']} for t in textures if t.get('pixel_sha256')==en['texture']['pixel_sha256']], 'proposed_mask':{'status':'technical proposal, not adopted visual design or human approval','canvas':[128,32],'editable_envelope_half_open':[12,4,116,28],'editable_bc3_block_indices':editable,'protected_bc3_block_indices':[i for i in range(256) if i not in editable],'block_layout':'32 columns x 8 rows; row-major 4x4 texels; 16 bytes each','source_nonzero_alpha_bbox':[15,4,113,28],'clean_background':'Transparent label has no observed non-text ornament. Proposed text-free reference is RGBA (0,0,0,0) within envelope only; outside remains exact source. Not adopted until art design review. Do not use whole transparent canvas as permission to widen mask.'},'readiness':{'native_source_mapping':True,'retained_native_noop':True,'alpha_aware_modified_encoding_verified':False,'artwork_ready':False,'runtime_verified':False,'build_selected':False,'release_eligible':False},'artifacts_written':'JSON and documentation only; no PNG, native texture, TXD, archive or ISO output'}
 return out
if __name__=='__main__':
 out=main();p=O/'source_and_noop.json'
 if '--write-report' in sys.argv:
  with p.open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
 else:check(json.loads(p.read_text('utf8'))==json.loads(json.dumps(out)),'report reproducibility')
 print(json.dumps({'variants':len(out['variants']),'all_native_container_noops':True,'english_payload_offset':out['variants'][1]['payload_offsets'],'protected_blocks':len(out['proposed_mask']['protected_bc3_block_indices']),'modified_encoder_ready':False}))
