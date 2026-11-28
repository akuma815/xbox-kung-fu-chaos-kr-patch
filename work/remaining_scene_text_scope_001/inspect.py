import sys,json,hashlib,struct,re
from pathlib import Path
from PIL import Image,ImageDraw
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2]; W=Path(__file__).parent
sys.path.insert(0,str(R/'workspace/scripts'))
from survey_text_populations import parse_metadata
from analyze_jam import txd
H=lambda b:hashlib.sha256(b).hexdigest()
pins={}
def load(p):
 b=(R/p).read_bytes();pins[p]=H(b);return json.loads(b)
def out(n,v):(W/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
g=load('work/remaining_translation_inventory_001/graphics_physical_inventory_1737.json')
s=load('work/analysis/text_population_survey_001.json')
plan=load('build/poc_integrated_1010_011/expected_writes.json'); man=load('build/poc_integrated_1010_011/manifest.json')
names={'isl_theend','sci_exit','scics_exit','fe_level_locked_icon','fe_level_locked','hud_the_end'}
rows=[x for x in g if x['identity']['name'] in names]
assert len(rows)==8
src=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'; cur=R/'build/poc_integrated_1010_011'/man['artifact']
(W/'source').mkdir(exist_ok=True);(W/'current011').mkdir(exist_ok=True)
with src.open('rb') as f,cur.open('rb') as cf:
 for row in rows:
  t=row['identity'];a=row['source_asset'];f.seek(a['iso_offset']); b=f.read(a['size']); assert H(b)==a['sha256']
  n=b[t['struct_offset']:t['struct_offset']+t['struct_size']];assert H(n)==t['struct_sha256']
  offset=a['iso_offset']+t['struct_offset']
  if a['container']=='global_en.group':
   ap=next(x for x in plan['appends'] if x['writer']==a['container']);cf.seek(ap['offset']);gr=cf.read(ap['size']);assert H(gr)==ap['sha256']
   head=struct.unpack_from('<I',gr,4)[0];_,_,ms=parse_metadata(gr[:head],len(gr));m=next(x for x in ms if x['name']==a['member']);tb=gr[m['offset']:m['offset']+m['size']];tt=next(x for x in txd(tb)['textures'] if x['name']==t['name']);offset=ap['offset']+m['offset']+tt['struct_offset'];size=tt['struct_size']
  else:size=t['struct_size']
  cf.seek(offset);cn=cf.read(size)
  row['current011']={'iso_offset':offset,'size':size,'native_sha256':H(cn),'equal_original':cn==n};row['mips_fresh']=[]
  pos=88
  for level in range(t['mip_levels']):
   w=max(1,t['width']>>level);h=max(1,t['height']>>level);z=struct.unpack_from('<I',n,pos)[0];assert z==max(1,(w+3)//4)*max(1,(h+3)//4)*16
   raw=n[pos+4:pos+4+z]; im=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5'));fn=f"source/{t['asset_index']:03}_{t['texture_ordinal']:03}_{t['name']}_mip{level}.png";im.save(W/fn)
   row['mips_fresh'].append({'level':level,'width':w,'height':h,'relative_native_offset':pos+4,'size':z,'encoded_sha256':H(raw),'rgba_sha256':H(im.tobytes()),'png':fn});pos+=4+z
  assert pos==len(n)
  if t['asset_index']==58:
   im=Image.frombytes('RGBA',(t['width'],t['height']),cn[92:],'bcn',(3,'DXT5'));im.save(W/'current011/hud_the_end.png');row['current011']['rgba_sha256']=H(im.tobytes())
 # Finite exact-name reference scan: these five owning/related containers only, excluding TXD and media.
 targets={'front_end_common.group','front_end_en.group','front_end_de.group','front_end_fr.group','island_common.group','island.level','scifi.level','scifi_closing_scene.level'}
 refs=[];scanned=[]
 for c in s['containers']:
  if c['container'] not in targets:continue
  for m in c['members']:
   if Path(m['name']).suffix.lower() not in {'.dff','.fes','.inf','.bsp'}:continue
   f.seek(c['iso_offset']+m['offset']);b=f.read(m['size']);scanned.append({'container':c['container'],'member':m['name'],'size':len(b),'sha256':H(b)})
   for name in names:
    for hit in re.finditer(re.escape(name.encode()+b'\0'),b):refs.append({'container':c['container'],'member':m['name'],'sha256':H(b),'name':name,'offset':hit.start(),'context_hex':b[max(0,hit.start()-20):hit.end()+24].hex(),'kind':'exact NUL-terminated occurrence; not runtime proof'})
xb=(R/'extracted/disc/default.xbe').read_bytes();pins['extracted/disc/default.xbe']=H(xb)
for name in names:
 for hit in re.finditer(re.escape(name.encode()+b'\0'),xb):refs.append({'container':'default.xbe','member':'default.xbe','sha256':H(xb),'name':name,'offset':hit.start(),'kind':'exact NUL-terminated occurrence; not runtime proof'})
# Pin established route and wording evidence; retain only matching units, not new prose.
for p in ['work/graphics_text_consumer_routes_001/REPORT.md','work/graphics_text_consumer_routes_001/disassembly_evidence.json','work/graphics_text_population_003/dff_texture_refs.json','work/environment_graphics_review_001/review.json','work/outcome_hud_native_plan_001/plan.json','workspace/text/translation/environment_graphics_authored_001.json','workspace/text/translation/hud_outcome_wording_authored_001.json']:
 b=(R/p).read_bytes();pins[p]=H(b)
out('assets.json',rows);out('bounded_reference_scan.json',{'scanned':scanned,'references':refs});out('input_pins.json',pins)
out('baseline.json',{'original':{'path':str(src.relative_to(R)),'sha256_inherited':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'},'current011':{'path':str(cur.relative_to(R)),'sha256_inherited':man['sha256']},'whole_iso_rehashed':False,'runtime':'NOT_RUN','native_original_and_current011_bytes_read_directly':True,'scope_count':8})
sheet=Image.new('RGB',(1080,1100),(60,60,60));d=ImageDraw.Draw(sheet)
for i,row in enumerate(rows):
 t=row['identity'];x=(i%2)*540;y=(i//2)*270;im=Image.open(W/row['mips_fresh'][0]['png']);im.thumbnail((520,232));sheet.paste(im,(x,y+28),im);d.text((x+3,y+3),f"{t['asset_index']}/{t['texture_ordinal']} {t['name']} [{t['width']}x{t['height']}]",fill='white')
sheet.save(W/'source_contact.png')
print('assets',[(r['identity']['name'],r['identity']['asset_index'],r['current011']['equal_original']) for r in rows]);print('refs',refs)

