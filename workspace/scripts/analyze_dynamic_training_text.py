"""Static training-key investigation. Reads immutable source; writes two reports only."""
from pathlib import Path
import hashlib,json,re,struct,datetime
import capstone
ROOT=Path(__file__).resolve().parents[2]
EXPECTED_XBE='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
def sha(b):return hashlib.sha256(b).hexdigest()
def brace_end(data,start):
 assert data[start]==123
 depth=1;j=start+1
 while depth:
  if j>=len(data):raise ValueError('Unclosed entity block')
  depth+=(data[j]==123)-(data[j]==125);j+=1
 return j

def main():
 src=ROOT/'workspace/text/source/global_en_strings.json';sb=src.read_bytes();source=json.loads(sb)
 raw=(ROOT/source['source_path']).read_bytes();assert sha(raw)==source['source_sha256']
 b=(ROOT/'extracted/disc/default.xbe').read_bytes();assert sha(b)==EXPECTED_XBE
 profile=json.loads((ROOT/'workspace/config/source_profile.json').read_text(encoding='utf-8'))
 inventory=json.loads((ROOT/'work/analysis/disc_inventory.json').read_text(encoding='utf-8'))
 assert inventory['source_sha256']==profile['source']['sha256']
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 sections=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def offset(v):
  for s in sections:
   if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
  raise ValueError('Unmapped VA')
 def va(o):
  for s in sections:
   if s[3]<=o<s[3]+s[4]:return s[1]+o-s[3]
  raise ValueError('Unmapped file offset')
 def string(v):
  o=offset(v);return b[o:b.index(0,o)].decode('ascii')
 ranges=[('mode_selects_active_named_entity',0x5d3f0,0x5d475),('entity_constructor_class_binding',0x122ba9,0x122be5),('PosX_field_registration',0x122eae,0x122ef5),('count_and_record_copy',0x1d2014,0x1d20bf),('index_zero_initialization',0x1d238a,0x1d23a5),('update_entry_and_mode_gate',0x1d2430,0x1d24c4),('training_guard_format_lookup_increment',0x1d2701,0x1d2883),('other_modes_increment',0x1d2ae8,0x1d2b0c),('formatter_wrapper',0x208428,0x208480),('key_lookup_receiver',0x16ffe0,0x17003a),('key_hash_lookup',0x136a20,0x136a62)]
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 evidence=[]
 for name,start,end in ranges:
  blob=b[offset(start):offset(start)+end-start]
  evidence.append(dict(id=name,va_start=hex(start),file_offset=offset(start),bytes_hex=blob.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in md.disasm(blob,start)]))
 templates=[]
 for mode,fo,call,consumer in [(1,0x2ca60c,0x1d27bd,0x1d27d6),(10,0x2ca5f4,0x1d27fc,0x1d2816)]:
  text=string(va(fo));assert text==f'IDS_TRAIN_WOOD{1 if mode==1 else 2}_SUB%d'
  ptr=struct.pack('<I',va(fo));refs=[];i=0
  while (i:=b.find(ptr,i))>=0:refs.append(dict(file_offset=i,va=hex(va(i))));i+=1
  assert len(refs)==1 and b[offset(call)]==0xe8 and call+5+struct.unpack_from('<i',b,offset(call)+1)[0]==0x208428
  prefix=text[:-2];matched=[]
  for r in source['records']:
   match=re.fullmatch(re.escape(prefix)+r'(\d+)',r['key'])
   if match:
    line=bytes.fromhex(r['raw_line_hex']);assert raw[r['line_offset']:r['line_offset']+r['line_size']]==line
    num=int(match[1]);matched.append(dict(id=r['id'],number=num,raw_value=r['raw_value'],raw_line_sha256=sha(line),status='conditional_index_candidate_not_runtime_reachable',mystic_count_15_branch_bound='within_0_to_14' if num<15 else 'outside_0_to_14',unconditional_reachability='UNRESOLVED'))
  templates.append(dict(template=text,file_offset=fo,va=hex(va(fo)),mode_field_value=mode,pointer_byte_hits=refs,verified_push_va=hex(int(refs[0]['va'],16)-1),format_call_va=hex(call),formatter_va='0x208428',receiver_call_va=hex(consumer),receiver_va='0x16ffe0',lookup_va='0x136a20',index_source='dword [training object +0x430]',guard='signed index < dword [same object +0x42C], game-mode vcall result 10, wooden-man state +4==0x98, timing gate',matching_source_records=sorted(matched,key=lambda x:x['number'])))
 path=ROOT/json.loads((ROOT/'workspace/config/paths.local.json').read_text(encoding='utf-8'))['source_image']
 entities=[];scanned=[]
 with path.open('rb') as f:
  iso_hash=hashlib.file_digest(f,'sha256').hexdigest();assert iso_hash==profile['source']['sha256']
  for entry in inventory['entries']:
   if entry['kind']!='file' or not entry['path'].endswith('.level'):continue
   f.seek(entry['offset']);head=f.read(12);assert head[:4]==b'JAM1'
   start,length=struct.unpack_from('<II',head,4);assert start+length==entry['size']
   f.seek(entry['offset']);directory=f.read(start);n=struct.unpack_from('<I',directory,0x220)[0]
   texts=[]
   for i in range(n):
    ro=0x22c+28*i;v=struct.unpack_from('<7I',directory,ro);ns=ro+v[1];name=directory[ns:directory.index(0,ns)].decode('ascii')
    if not name.endswith('.txt'):continue
    pos=v[2]*2048;assert start<=pos and pos+v[3]<=entry['size'];f.seek(entry['offset']+pos);data=f.read(v[3]);assert len(data)==v[3]
    texts.append(dict(name=name,container_offset=pos,size=len(data),sha256=sha(data)))
    for m in re.finditer(rb'CWoodenManSpawnEntity\s+(\w+)\s*\{',data):
     end=brace_end(data,m.end()-1);block=data[m.end():end-1];props=[]
     for a in re.finditer(rb'(PosX|PosY|PosZ|Probability|AttackIndex)\s*\{\s*(\d+)\s*(.*?)\}',block,re.S):
      pairs=re.findall(rb'\(([^()]*)\)',a[3]);count=int(a[2]);assert count==len(pairs)
      props.append(dict(name=a[1].decode(),declared_count=count,observed_pair_count=len(pairs),raw_pairs=[p.decode() for p in pairs]))
     entities.append(dict(container=entry['path'],member=name,member_sha256=sha(data),entity=m[1].decode(),class_name='CWoodenManSpawnEntity',member_byte_offset=m.start(),iso_byte_offset=entry['offset']+pos+m.start(),block_sha256=sha(data[m.start():end]),properties=props))
   scanned.append(dict(container=entry['path'],member_count=n,text_members=texts))
 mystic=[e for e in entities if e['container']=='mystic.level' and e['entity'] in ['ent_woodenspawn','ent_woodenspawn1']]
 assert len(mystic)==2 and all(next(p['declared_count'] for p in e['properties'] if p['name']=='PosX')==15 for e in mystic)
 result=dict(schema_version=1,audit_id='dynamic_training_text_001',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),runtime_verified=False,source_identity=dict(xbe_sha256=sha(b),source_json_sha256=sha(sb),strings_inf_sha256=sha(raw),iso_sha256=iso_hash,iso_rehashed=True),templates=templates,verified_static_findings=['Each template has one raw pointer occurrence decoded as a push immediate at its formatting callsite.','Formatter wrapper takes destination, format and varargs, calls 0x20B08B, and terminates destination; sprintf-compatible ABI, not a symbol-name claim.','Receiver 0x16FFE0 calls existing hash/key lookup 0x136A20 and stores the key for display state processing.','Index initialized to zero at 0x1D2392; update consumes current index then increments by one under stated training gates.','Count is copied from the array pointed to by source entity +0x30. Registration binds +0x30 to KeyedFloat PosX. Count is not a literal 15 or 27 in the callsites.','Mode 1 disables ent_woodenspawn1 and selects ent_woodenspawn; mode 10 disables ent_woodenspawn and selects ent_woodenspawn1 at 0x5D3F0..0x5D475.','In mystic.level/mys_entity.txt both named entities have 15 source rows in PosX/PosY/PosZ/Probability/AttackIndex.'],conditional_domain=dict(assumptions=['Object is initialized by the inspected constructor and receives the matching mystic entity data without subsequent replacement/corruption.','Training object follows the inspected increment-only mode path and passes its state/time gates.'],index_range=[0,14],wood1_matching_keys=15,wood2_matching_keys=15,wood2_source_keys_outside_conditional_bound=list(range(15,27)),claim='Static conditional domain and source join, not proof that all indices occur during normal play and not proof that keys 15..26 are globally unused.'),unresolved=['Mode 1/10 to actual selected level loading and any entity overrides are not completely traced.','Other possible writers/aliases for object fields and transitions between modes are not exhaustively proved absent.','Formatter inner dispatch and every decimal conversion path were not reimplemented or executed.','Timing/actor-state satisfiability for every index and runtime displayed text remain unverified.'],level_text_scan=dict(scope='All 26 inventoried .level JAM1 containers, .txt members only; no extraction files written',containers=scanned,wooden_spawn_entities=entities),evidence=evidence)
 jout=ROOT/'work/analysis/dynamic_training_text_001.json';mout=ROOT/'docs/dynamic_training_text_001.md'
 if jout.exists() or mout.exists():raise FileExistsError('Refusing overwrite: this audit owns new reports only')
 jout.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 lines=['# 훈련 동적 문자열 정적 조사 001','','## 결론','','두 템플릿은 단순 검색 흔적이 아니라 실제 push→formatter→키 lookup 콜사이트까지 연결된다. 그러나 WOOD1 15개와 WOOD2 27개의 모든 원문이 정상 플레이에서 실행된다고 확정할 수 없다. runtime은 미검증이다.','','- WOOD1: template VA 0x2D928C, format call 0x1D27BD, receiver call 0x1D27D6. 모드 필드 값 1.','- WOOD2: template VA 0x2D9274, format call 0x1D27FC, receiver call 0x1D2816. 모드 필드 값 10.','- 둘 다 인덱스는 객체 +0x430, 상한은 객체 +0x42C다. 인덱스 초기값 0과 증가 코드가 존재한다.','- formatter 0x208428은 destination/format/varargs를 받아 0x20B08B로 넘기고 종단하는 sprintf-compatible wrapper다. 심볼 이름이 복구됐다는 뜻은 아니다.','- receiver 0x16FFE0에서 hash/key lookup 0x136A20을 호출하고 후속 표시용 키를 저장한다.','','## 실제 상한의 입력','','상한은 코드에 박힌 15/27이 아니라 CWoodenManSpawnEntity의 KeyedFloat PosX 배열 첫 dword다. source entity +0x30 → count → runtime object +0x42C, 레코드 배열은 +0x434에 24바이트 간격으로 구성된다.','','원본 ISO를 SHA-256으로 확인한 뒤, 26개 .level의 .txt 멤버만 읽기 전용으로 스캔했다. mystic.level/mys_entity.txt의 ent_woodenspawn 및 ent_woodenspawn1은 모두 PosX/PosY/PosZ/Probability/AttackIndex 각각 15행이다. 다른 레벨의 같은 엔티티 이름에는 17/72 등 다른 count가 있어 이름만으로 레벨을 선택하면 안 된다.','','0x5D3F0 부근에서는 모드 1이 ent_woodenspawn1을 비활성화하고 ent_woodenspawn을 선택한다. 모드 10은 반대로 선택한다. 하지만 이 모드가 실제로 어떤 레벨 파일을 로드하는지와 데이터 교체 경로는 이번 조사에서 끝까지 확인하지 않았다.','','## 조건부 인덱스 도메인','','검사한 생성·증가 경로를 따르고 mystic의 해당 엔티티 데이터가 교체 없이 사용된다는 조건에서는 i=0..14가 상한 내 인덱스다. 따라서 WOOD1_SUB0..14 및 WOOD2_SUB0..14는 조건부 범위에 대응한다. WOOD2_SUB15..26은 이 조건부 범위 밖이다. 이것을 전체 게임에서 미사용이라는 판정으로 바꾸면 안 된다.','','또한 game-mode vcall 결과 10, actor state 0x98, timing 조건을 만족해야 formatter에 도달한다. 각각의 i가 정상 플레이에서 실제 발생하는지 증명하지 않았다.','','## 입력 식별',f'- XBE: `{sha(b)}`',f'- source JSON: `{sha(sb)}`',f'- strings.inf: `{sha(raw)}`',f'- ISO(이번 조사 재검증): `{iso_hash}`','','## 후속 검증','','1. 모드 1/10 → 실제 레벨 선택과 이름별 엔티티 선택을 완전히 연결한다.','2. 엔티티 배열 override 및 객체 필드의 다른 writer/alias를 확인한다.','3. 필요 시 허용된 비간섭 실행 검증에서 도달 인덱스와 표시 키를 기록한다.','4. WOOD2 15..26은 근거 없는 삭제·제외 대신 미확정으로 유지한다.','','JSON에 42개 원문 ID/실제 원문/행 해시, 각 후보의 조건부 범위, 26개 컨테이너 스캔 분모, 엔티티 배열, VA·기계어·디스어셈블을 기록했다. 원본·기존 입력·번역·빌드·기존 스크립트는 수정하지 않았고 화면·입력·에뮬레이터는 사용하지 않았다.']
 mout.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 assert src.read_bytes()==sb and (ROOT/'extracted/disc/default.xbe').read_bytes()==b
 print(json.dumps(dict(levels=len(scanned),entities=len(entities),mystic_counts=[15,15],source_matches=[len(t['matching_source_records']) for t in templates],runtime_verified=False)))
if __name__=='__main__':main()
