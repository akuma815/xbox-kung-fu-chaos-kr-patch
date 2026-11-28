"""Read-only original-file trace; --verify compares frozen output; writes only this directory."""
from inspect_source import *
import sys
sha=lambda x:hashlib.sha256(x).hexdigest()
def region(v,n):
 p=off(v);raw=b[p:p+n];return dict(va=hex(v),file_offset=p,size=n,raw_hex=raw.hex(),sha256=sha(raw))
def dis(a,z):
 raw=b[off(a):off(z)];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),(hex(a),hex(z))
 return dict(**region(a,z-a),instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii])
inputs={}
def read(p):
 raw=(R/p).read_bytes();inputs[p]=dict(size=len(raw),sha256=sha(raw));return raw
def jr(p):return json.loads(read(p))
base='work/graphics_text_population_002/'
assets=jr(base+'assets.json');textures=jr(base+'textures.json');reviews=jr(base+'visual_reviews.json')
for n in ['priority_xbe_references.json','priority_disassembly.json','hud_table_neighbors.json']:read(base+n)
for p in ['docs/combo_length_unit_001.md','docs/dynamic_training_text_001.md','docs/manual_combat_terms_001.md','work/combat_training_context_001/combat_training_context_001.json','work/results_statistics_context_001/context.json','workspace/text/translation/ko_strings.json']:read(p)
raw=read('extracted/jam/global_en/global_en.txd');assert sha(raw)==assets[58]['sha256']
selected=[]
for r in reviews:
 if r['asset_index']!=58 or not r.get('transcription'):continue
 t=next(t for t in textures if t['asset_index']==58 and t['texture_ordinal']==r['texture_ordinal'])
 rr=raw[t['struct_offset']:t['struct_offset']+t['struct_size']];assert sha(rr)==t['struct_sha256']==r['source_struct_sha256']
 p=b.find(r['name'].encode()+b'\0');s=dict(review=r,texture=t,asset=assets[58],identity_verified=True)
 if p>=0:s['xbe_name']=dict(**region(va(p),len(r['name'])+1),name=r['name'],raw_pointer_matches_only=[hex(v) for v in refs(va(p))])
 else:s['xbe_name']=None
 selected.append(s)
assert len(selected)==67 and sum(x["review"]["visual_class"]=="pixel_text" for x in selected)==66
alphabet=[]
for i in range(47):
 v=0x35d2d8+i*40;p=dw(v+4)
 alphabet.append(dict(index=i,token=chr(dw(v)),texture=cs(p) if p else None,evidence=region(v,40),width_units=struct.unpack_from('<f',b,off(v+8))[0],height_units=struct.unpack_from('<f',b,off(v+12))[0]))
feedback=[dict(enum=i,texture=cs(dw(v)),evidence=region(v,12)) for i,v in enumerate(range(0x2d8320,0x2d8374,12))]
banners=[dict(enum=i,texture=cs(dw(v)),evidence=region(v,16)) for i,v in enumerate(range(0x2d8030,0x2d81e0,16))]
formats=[]
for v in [0x2dc468,0x2dc470,0x2dc478,0x2dc484,0x2dc48c,0x2dc494,0x2dc49c,0x2dc4a4,0x2dc4b0,0x2dc4b8,0x2dc4c0,0x2dc4c8,0x2dc4d0,0x2dca74,0x2dca78,0x2dca5c,0x304448]:
 s=cs(v);formats.append(dict(text=s,evidence=region(v,len(s)+1)))
ranges=[('sprite_factory',0x387c0,0x3890a),('sprite_binding',0x38950,0x38a63),('texture_lookup',0x19e7f0,0x19e87e),('alphabet_load',0x16fa00,0x16fa5e),('alphabet_release',0x16fa60,0x16fb01),('alphabet_factory',0x16fb10,0x16fb8d),('alphabet_select',0x16fbd0,0x16fc9d),('alphabet_layout_draw',0x16fca0,0x16fe65),('popup_two_lines',0x17d8b0,0x17da58),('popup_pool',0x17e3c0,0x17e4c2),('action_points',0x19c9d0,0x19ce9e),('kill_points',0x19ced0,0x19d234),('feedback_load',0x131000,0x1310ea),('feedback_select',0x131170,0x1311f7),('feedback_update',0x131200,0x131344),('combo_constructor',0x1d0b20,0x1d0f67),('combo_record',0x1d1000,0x1d1033),('combo_draw',0x1d1040,0x1d1512),('combo_failure_evaluation',0x1d2e40,0x1d313b),('combo_reset',0x16b669,0x16b699),('banner_dispatch',0x16b699,0x16bcc4),('banner_load',0x16c700,0x16c7ec),('star_grade',0x1957c0,0x195843),('banner_three_sprites',0x16c8b0,0x16c8d4),('banner_create',0x16cb70,0x16cbfe),('banner_animation',0x16d050,0x16d298)]
evidence={}
for n,a,z in ranges:
 try:evidence[n]=dis(a,z)
 except AssertionError:
  # Preserve exact bound and explicitly mark incomplete terminal instruction; never invent alignment.
  evidence[n]=dict(**region(a,z-a),instructions_text=dump(a,z),boundary_status='terminal boundary requires refinement; raw bytes authoritative')
data=dict(schema=1,scope='66 global_en pixel-transcribed assets; source-only functional context, no runtime or eligibility claim',xbe_sha256=sha(b),inputs=inputs,assets=selected,alphabet47=alphabet,feedback7=feedback,banner27=banners,format_strings=formats,evidence=evidence,jump_tables={'action1_9':region(0x19cea0,36),'film_stars1_5':region(0x16bd04,20),'bonus_stars0_5':region(0x16bd18,24)})
encoded=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf8')
target=O/'context.json'
if '--verify' in sys.argv:assert target.read_bytes()==encoded;print('PASS: fixed-source context exactly reproduced; 66 pixel-text + 1 controller texture identities, 47-token, 7-feedback, 27-banner tables')
else:
 target.write_bytes(encoded);print('Created context.json',sha(encoded));print('boundary flags',[n for n,r in evidence.items() if 'boundary_status' in r])


