"""Unadopted credits linespacing simulations; original FES and text untouched."""
from pathlib import Path
import json,hashlib,struct,sys,copy
import audit
ROOT=audit.ROOT;OUT=audit.OUT
pins=json.loads((OUT/'pins.json').read_bytes())
for rel,h in pins.items():audit.need(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==h,'input '+rel)
r=json.loads((OUT/'result.json').read_bytes());ctx=json.loads((ROOT/'work/credits_context_001/context.json').read_bytes());xbe=(ROOT/'extracted/disc/default.xbe').read_bytes()
for e in ctx['evidence']:
 b=bytes.fromhex(e['bytes_hex']);audit.need(xbe[e['file_offset']:e['file_offset']+len(b)]==b,'exact consumer '+e['id'])
base=struct.unpack_from('<I',xbe,0x104)[0];count,table=struct.unpack_from('<2I',xbe,0x11c)
def at(va,n):
 for i in range(count):
  flags,vaddr,vsize,raw,size=struct.unpack_from('<5I',xbe,table-base+i*56)
  if vaddr<=va and va+n<=vaddr+size:return xbe[raw+va-vaddr:raw+va-vaddr+n]
 raise ValueError('unmapped VA')
audit.need(at(0x2eb0b0,12)==b'linespacing\0','attribute name');audit.need(struct.unpack('<f',at(0x30aa9c,4))[0]==480,'viewport480')
f32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
rows=r['credits']['rows'];results=[]
for spacing in [0,1,2,4]:
 translated=[];y=0
 for old in rows:
  x=copy.deepcopy(old);delta=y-old['y'];x['y']=y
  for k in ['ink','main_ink','shadow_ink']:x[k]=audit.shift(x[k],0,delta)
  x['advance']=f32(20*x['scale']+spacing);y=f32(y+x['advance']);translated.append(x)
 pairs=[]
 for a,b in zip(translated,translated[1:]):
  hit=audit.overlap(a['ink'],b['ink'])
  if hit:pairs.append(dict(previous=a['id'],next=b['id'],intersection=hit,vertical_overlap=hit[3]-hit[1]))
 results.append(dict(linespacing=spacing,total_advance=y,height_increase=y-r['credits']['total_advance'],max_scroll=y-480,timeout_seconds=185,consumer_speed_field=(y-480)/(185*60),nominal_screen_units_per_second=(y-480)/185,physical_rows=373,emitted_slots=366,reviewed_rows=80,width_changed=False,max_width=max(x['width']for x in rows),bbox_overlap_pairs=pairs,max_bbox_vertical_overlap=max([x['vertical_overlap']for x in pairs],default=0),sampled_pixel_overlap_status='No possible overlap within conservative decoded support boxes'if not pairs else 'See baseline sampled-alpha report; not a runtime claim'))
report=dict(status='UNADOPTED_STATIC_OPTIONS_ONLY',attribute=dict(name='linespacing',unit='additive logical screen pixels after20*row_scale, not a multiplier',field='SCROLLY+0x2288c',dispatch='0x152a09..0x152a31',row_advance='0x152fb2..0x152fcb',required_order='Must appear BEFORE textfile because textfile handler0x1528d1 immediately loads/parses rows using current spacing. Adding it after textfile does not repair already stored row offsets.',currently_present_in_EN_FES=False),results=results,changes_applied=False,limits=['Same373 physical rows,366 emitted slots, all styles, scales, blank rows and controls. No new text or FES created.','Larger total extent increases automatic speed at unchanged185 seconds; visible end reachability/readability not proven.','Analytical model from fixed source bytes and accepted glyph bounds, not Xbox GPU output.'],input_hashes={n:hashlib.sha256((OUT/n).read_bytes()).hexdigest()for n in ['audit.py','result.json','pins.json','credits_alpha_comparison.json']},script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
raw=audit.enc(report)
if '--verify'in sys.argv:audit.need((OUT/'credits_spacing_options.json').read_bytes()==raw,'spacing reproduction')
else:
 with (OUT/'credits_spacing_options.json').open('xb')as f:f.write(raw)
print(json.dumps(results))
