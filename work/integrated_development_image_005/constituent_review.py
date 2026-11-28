import pathlib,json,struct,hashlib,re
R=pathlib.Path(__file__).resolve().parents[2]; O=pathlib.Path(__file__).resolve().parent
H=lambda x:hashlib.sha256(x).hexdigest()
def read(p):return (R/p).read_bytes()
def js(p):return json.loads(read(p))
def u(b,o):return struct.unpack_from('<I',b,o)[0]
pins={}
def pin(p,want=None):
 b=read(p);h=H(b);assert want is None or h==want,p;pins[p]=h;return b
src=pin('extracted/disc/global_en.group','eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8')
out=pin('work/expanded_text_resources_006/global_en.group','b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430')
pin('work/expanded_text_resources_independent_verify_006/acceptance.json','8cc184bcd661a62bf1bf70d6a8983a21924240c9d081aa58588c7c7d9ac6d247')
def members(b):
 assert b[:4]==b'JAM1' and u(b,4)==4096 and u(b,544)==58 and u(b,548)==24 and u(b,540)==0
 assert u(b,8)+4096==len(b) and len(b)%2048==0
 m={};cursor=4096
 for i in range(58):
  p=556+28*i; n=p+u(b,p+4);assert 556+58*28<=n<4096
  e=b.index(0,n,4096);name=b[n:e].decode('ascii');assert name not in m
  start=u(b,p+8)*2048;size=u(b,p+12);assert start==cursor and 0<size<2**31
  end=(start+size+2047)//2048*2048;assert end<=len(b) and not any(b[start+size:end])
  m[name]=(p,b[start:start+size]);cursor=end
 assert cursor==len(b)
 return m
a=members(src);b=members(out);assert list(a)==list(b)
raw=a['strings.inf'][1]
# Parse actual source independently, not metadata offsets or producer parse functions.
def lines(blob):
 assert blob[:2]==b'\xff\xfe' and len(blob)%2==0 and len(blob)<2**31
 text=blob[2:].decode('utf-16le');assert text.startswith('[strings]\r\n') and text.endswith('\r\n')
 records=[];seen=set()
 for line in text[len('[strings]\r\n'):].splitlines(keepends=True):
  match=re.fullmatch(r'([A-Za-z0-9_]+)( += ")(.*)("\r\n)',line)
  assert match and '\x00' not in line and '\r' not in match[3] and '\n' not in match[3]
  key=match[1];assert key not in seen;seen.add(key);records.append((key,key+match[2],match[3],match[4],line))
 assert len(records)==1115 and len(records)*8<2**32
 return records
rows=lines(raw);catalog=json.loads(pin('workspace/text/reports/draft_worklist_017.json','85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8'))
audit=json.loads(pin('work/analysis/ui_font_requirements_018.json','a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55'))
cat={v['id']:v for v in catalog['records']};route={v['id']:v for v in audit['entries']};assert len(cat)==len(route)==1032 and set(cat)==set(route)
selected={};unknown=[];sourceonly=[];new=['[strings]\r\n'];drafts={}
for key,prefix,value,suffix,line in rows:
 id='global_en:'+key
 if id not in cat:sourceonly.append(id);new.append(line);continue
 c=cat[id];q=route[id]
 assert c['source_key']==key and c['source_text']==value and c['source_line_sha256']==H(line.encode('utf-16le'))
 assert c['draft_text']==q['draft_text'] and c['wording_id']==q['wording_id']
 assert c['distribution_eligible'] is False and c['human_approval']=='not_received'
 path=c['draft_path']
 if path not in drafts:drafts[path]=json.loads(pin(path,c['draft_sha256']))
 matches=[v for v in drafts[path]['entries'] if v['id']==id];assert len(matches)==1 and matches[0]['draft_text']==c['draft_text']
 if not q['required_font_families']:unknown.append(id);new.append(line);continue
 assert not q['unknown_route'];selected[id]=c['draft_text'];new.append(prefix+c['draft_text']+suffix)
assert (len(selected),len(unknown),len(sourceonly))==(1010,22,83)
expectedinf=b'\xff\xfe'+''.join(new).encode('utf-16le');assert expectedinf==b['strings.inf'][1]==pin('work/expanded_text_resources_006/strings.inf')
finalrows=lines(expectedinf);assert [r[0] for r in rows]==[r[0] for r in finalrows]
# Exact current count-loop producer contract, simulated as word-address counting only.
words=struct.unpack('<'+'H'*(len(expectedinf)//2),expectedinf);start=12;last=len(words)-1
assert words[:12]==(0xfeff,91,115,116,114,105,110,103,115,93,13,10)
count=sum(words[i]==13 and words[i+1]==10 for i in range(start,last));assert count==1115
repl={'strings.inf':expectedinf}
for name in ['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']:
 repl[name]=pin('work/expanded_font_dictionary_007_three_font/assets/'+name)
header=bytearray(src[:4096]);body=bytearray()
for name,(p,data) in a.items():
 v=repl.get(name,data);struct.pack_into('<II',header,p+8,(4096+len(body))//2048,len(v));body.extend(v);body.extend(bytes((-len(body))%2048))
struct.pack_into('<I',header,8,len(body));expected=bytes(header+body);assert expected==out
changed=[n for n in a if a[n][1]!=b[n][1]];assert set(changed)==set(repl)
# XBE exact final placement, final section digests, absence of all unrelated changes.
x=pin('extracted/disc/default.xbe','ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635');y=pin('work/inf_count_xbe_candidate_001/default.development.xbe','1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce')
assert len(x)==len(y)==3653632 and x[:4]==b'XBEH'
old=bytes.fromhex('33c93bc1894b047e1ceb038d490066833c4e0d750b66837c4e020a7503ff4304413bc87ce9')
new=bytes.fromhex('31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9')
assert x[0x126722:0x126747]==old and y[0x126722:0x126747]==new
changedbytes=[i for i in range(len(x)) if x[i]!=y[i]];assert len(changedbytes)==53
assert all(0x126722<=i<0x126747 or 0x390<=i<0x3a4 for i in changedbytes)
sections=[]
for blob in [x,y]:
 base=u(blob,0x104);table=u(blob,0x120)-base;n=u(blob,0x11c);assert n==15
 for i in range(n):
  sh=table+56*i;rawaddr=u(blob,sh+12);size=u(blob,sh+16)
  assert rawaddr+size<=len(blob)
  assert hashlib.sha1(struct.pack('<I',size)+blob[rawaddr:rawaddr+size]).digest()==blob[sh+36:sh+56]
  if blob is y:sections.append({'header':sh,'raw_offset':rawaddr,'raw_size':size})
assert x[4:260]==y[4:260]
# Frozen frontend inputs remain alternatives, not part of global reconstruction.
front={}
for i,h in [(1,'5df0e3e7f23d095054b99074a556519f2d9617d88cd7043f7a24a714678164b0'),(2,'9557e551705ca50b95bf32be4adc5614a6ec22cd550926cc5012da970941a356')]:
 p=f'work/expanded_text_resources_005/spacing{i}/front_end_en.group';pin(p,h);front[str(i)]=h
iso=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
with iso.open('rb') as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
 f.seek(230103040);assert f.read(len(src))==src
# Verify every producer pin, but never import producer or checker modules.
producerpins=js('work/expanded_text_resources_006/pins.json')
for p,h in producerpins.items():assert H(read(p))==h,p
report={'status':'PASS_BOUNDED_STATIC_RECONSTRUCTION_NOT_RUNTIME_ACCEPTANCE','author_independent':True,'producer_modules_imported':False,'primary':{'total':1115,'selected_current_catalog017':1010,'source_preserved':105,'unknown_route_retained':22,'source_only_retained':83},'archive':{'members':58,'changed':changed,'preserved':53,'all_final_bytes_reconstructed':True,'source_ISO_full_hash_and_slice_verified':True},'current_INF_matches_narrow_count_contract':True,'count_loop_simulated_result':count,'xbe':{'changed_bytes':53,'code_changed_bytes':33,'digest_changed_bytes':20,'all_15_source_and_final_digests_match':True,'no_other_changes_no_alias_hook':True,'signature_bytes_preserved_but_relationship_invalidated':True,'sections':sections},'frontend_alternatives_hashes':front,'producer_input_pins_checked':len(producerpins),'pins':pins,'limits':['Independent review verifies source-to-final integration bytes and selected wording, not accuracy of translations, route classification, glyph generation, image sampling or geometry calculations.','Current exact INF meets count-loop producer grammar; simulation is not target execution, allocator validation, full parser safety or loader acceptance.','Both frontend005 alternatives remain unselected by human; plan005 is development selection only.','Credits spacing0 retains five new actual-alpha collisions despite zero new bounding-box pairs; alternatives must not silently become approved.','2048 GPU support, shader behavior, residency, full-scene layout, loader acceptance, save-film lifecycle and title graphics remain open.','No cumulative artifact, ISO, install, runtime test or source modification performed.']}
for name,obj in [('review.json',report)]:
 with (O/name).open('x',encoding='utf-8')as f:json.dump(obj,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['pins','xbe']},ensure_ascii=True))
