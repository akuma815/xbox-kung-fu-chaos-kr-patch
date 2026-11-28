import pathlib,json,hashlib,struct,sys,re
from PIL import Image,ImageDraw
R=pathlib.Path('.');O=R/'work/character_name_image_scope_001';H=lambda b:hashlib.sha256(b).hexdigest();load=lambda p:json.loads((R/p).read_bytes())
sys.path.insert(0,str(R/'workspace/scripts'));from survey_text_populations import parse_metadata
inv=load('work/analysis/disc_inventory.json');survey=load('work/analysis/text_population_survey_001.json');g=load('work/remaining_translation_inventory_001/graphics_physical_inventory_1737.json');v=load('work/expanded_text_resources_006/verification.json');plan=load('build/poc_integrated_1010_011/expected_writes.json')
paths={'source':'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso','current011':'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'}
proof={}
for label,p in paths.items():
 h=hashlib.sha256()
 with (R/p).open('rb') as f:
  while buf:=f.read(16*1024*1024):h.update(buf)
 proof[label]={'path':p,'sha256':h.hexdigest(),'size':(R/p).stat().st_size}
assert proof['source']['sha256']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
assert proof['current011']['sha256']=='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56'
rows=[];(O/'native').mkdir(exist_ok=True);(O/'decoded').mkdir(exist_ok=True)
with (R/paths['source']).open('rb') as f,(R/paths['current011']).open('rb') as cur:
 for row in g:
  t=row['identity'];a=row['source_asset']
  if not(t['asset_index']==34 or (t['asset_index']==83 and t['name'].endswith('_sign'))):continue
  pos=a['iso_offset']+t['struct_offset'];f.seek(pos);b=f.read(t['struct_size']);cur.seek(pos);bb=cur.read(len(b));assert H(b)==t['struct_sha256'] and b==bb
  for label,raw in [('source',b),('current011',bb)]:
   (O/'native'/f"{t['name']}_{label}.bin").write_bytes(raw)
   im=Image.frombytes('RGBA',(t['width'],t['height']),raw[92:],'bcn',(3,'DXT5'));im.save(O/'decoded'/f"{t['name']}_{label}.png")
  assert H(im.tobytes())==t['rgba_sha256'];rows.append({'identity':t,'source_asset':a,'absolute_native_offset':pos,'source_equals_011':True,'source_sha256':H(b),'current011_sha256':H(bb),'alpha_bbox':im.getchannel('A').getbbox(),'native_header_bytes':92,'payload_bytes':len(b)-92})
 # Bind source/current XBE ranges and FES originals. Front-end group is appended in 011, so resolve current directory entries.
 xe=next(e for e in inv['entries'] if e['path']=='default.xbe');f.seek(xe['offset']);xb=f.read(xe['size']);cur.seek(xe['offset']);cb=cur.read(xe['size']);assert xb==(R/'extracted/disc/default.xbe').read_bytes()
 proof['xbe']={'iso_offset':xe['offset'],'size':len(xb),'source_sha256':H(xb),'current011_sha256':H(cb),'scope_code_regions':[]}
 for lo,hi in [(0x47000,0x4d180),(0x15b340,0x15b460),(0x287c0,0x28a90),(0x1395a0,0x1395f0),(0x62000,0x62800)]:
  assert xb[lo:hi]==cb[lo:hi];proof['xbe']['scope_code_regions'].append({'file_start':lo,'file_end':hi,'sha256':H(xb[lo:hi]),'current011_equal':True})
 hits=[];fes=[]
 for c in survey['containers']:
  f.seek(c['iso_offset']);head=f.read(c['header_bytes_read']);assert H(head)==c['header_sha256'];_,_,members=parse_metadata(head,c['size'])
  if c['container'].startswith(('front_end_en','front_end_common','multipayoff','dojo_deleted')):
   for m in members:
    f.seek(c['iso_offset']+m['offset']);b=f.read(m['size'])
    terms=[r['identity']['name'] for r in rows]+['bio_name','bioload.fes']
    matches={t:[z.start() for z in re.finditer(re.escape(t.encode()),b)] for t in terms if t.encode() in b}
    if matches:hits.append({'container':c['container'],'member':m['name'],'iso_offset':c['iso_offset']+m['offset'],'size':len(b),'sha256':H(b),'hits':matches})
    if m['name'].endswith('.fes') and ('specialcast' in m['name'] or m['name']=='specialfeatures.fes'):
     cp=c['iso_offset'];w=next((w for w in plan['writes'] if w['writer']==c['container']+' directory'),None)
     if w:cp=struct.unpack('<II',bytes.fromhex(w['after_hex']))[0]*2048
     cur.seek(cp); ch=cur.read(c['header_bytes_read']);_,_,cm=parse_metadata(ch,struct.unpack('<II',bytes.fromhex(w['after_hex']))[1] if w else c['size']); mm=next(z for z in cm if z['name']==m['name']); cur.seek(cp+mm['offset']);bb=cur.read(mm['size'])
     fes.append({'container':c['container'],'member':m['name'],'source_offset':c['iso_offset']+m['offset'],'current011_offset':cp+mm['offset'],'sha256':H(b),'current011_sha256':H(bb),'current011_equal':b==bb,'current011_text':bb.decode('latin1'),'text':b.decode('latin1')})
 # Selected string bytes bound to current appended global group.
 ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');cur.seek(ap['offset']);gg=cur.read(ap['size']);strings=(R/'work/expanded_text_resources_006/strings.inf').read_bytes();assert strings in gg
 proof['selected_strings']={'current_group_offset':ap['offset'],'group_sha256':H(gg),'strings_sha256':H(strings),'exact_current011_contains':True}
keys=['PLAYER_LAM','PLAYER_NINJA','PLAYER_CHOP','PLAYER_SPANKY','PLAYER_LUCY','PLAYER_CHIKI','PLAYER_CAPTAIN','PLAYER_XUITAN','PLAYER_ANG_WU'];names=[r for r in v['wording_bindings'] if r['source_key'] in keys or r['source_key'] in ['IDS_'+k+'_SHORT' for k in keys]]
for fn,data in [('baseline_proof.json',proof),('native_inventory.json',rows),('member_name_references.json',hits),('fes_source_current011.json',fes),('selected_name_authority.json',names)]:
 (O/fn).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for kind,subset in [('names',rows[:9]),('signatures',rows[9:])]:
 rowh=100 if kind=='names' else 288;sheet=Image.new('RGB',(560,len(subset)*rowh),(72,72,72));d=ImageDraw.Draw(sheet)
 for i,r in enumerate(subset):
  n=r['identity']['name'];d.text((4,i*rowh),n+' SOURCE / 011 (native size)',fill='white')
  for x,label in [(4,'source'),(284,'current011')]:
   im=Image.open(O/'decoded'/f'{n}_{label}.png');sheet.paste(im,(x,i*rowh+20),im)
 sheet.save(O/f'{kind}_native_size_comparison.png')
print('DONE',len(rows),[(x['container'],x['member'],list(x['hits'])) for x in hits if not x['member'].endswith('.txd')])
