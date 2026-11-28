from source_tools import *
import sys
D=Path(__file__).resolve().parent
RANGES={
'lifeup_producer':(0x198ad0,0x198be5),'life_loss_and_donkey':(0x198500,0x198846),'superkill_producer':(0x198850,0x198acf),
'feedback_selector':(0x131170,0x1311f8),'long_energy_config_binding':(0xfc762,0xfc782),'config_owner_publish':(0xfbde0,0xfbeb0),
'live_rank_measure':(0x16bf30,0x16bfa5),'live_rank_sort_and_bind':(0x16bfb0,0x16c268),
'live_hud_constructor':(0x170410,0x170758),'live_hud_update':(0x170820,0x170c90),'live_hud_draw':(0x170c90,0x170d5b),
'results_rank_measure':(0x162e50,0x162f0b),'results_rank_prepare':(0x144bd0,0x144d89),'results_rank_sprite_create':(0x144d90,0x144f81),
'penalty_state_registration':(0x22cfd0,0x22d045),'penalty_enter_adapter':(0x1bbf00,0x1bbf09),
'penalty_enter':(0x1b40e0,0x1b4222),'penalty_update':(0x1b4230,0x1b4953),
'penalty_state_exit_adapter':(0x1bbf10,0x1bbf21),'super_flag_set_path':(0x1b37c0,0x1b38a5),
'language_selector':(0x174ac0,0x174db7),'language_setting_read':(0x1d7c8d,0x1d7cc7),
'localized_group_builder_segment':(0x1944f0,0x1945a5),
}
def extract():
 evidence=[]
 for name,(a,z) in RANGES.items():
  raw=b[off(a):off(z)];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),(name,hex(ii[-1].address))
  evidence.append(dict(name=name,start=hex(a),end_exclusive=hex(z),file_offset=off(a),raw_hex=raw.hex(),sha256=hashlib.sha256(raw).hexdigest(),instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
 prior=R/'work/hud_graphics_consumer_context_001/context.json';pr=prior.read_bytes()
 assert hashlib.sha256(pr).hexdigest()=='60cab62dd25de77e8d2f27e7bda6cb1125560c6d2ae778f45a169a8681b8bbe4'
 inf=R/'extracted/jam/global_en/strings.inf';ib=inf.read_bytes()
 assert hashlib.sha256(ib).hexdigest()=='7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441'
 rows=[]
 for row in ib.decode('utf-16').splitlines():
  if row.startswith(('IDS_INSTRUCT_VAR_CHIKI_3 =','STAT_LIVES_GAINED =')):
   raw=row.encode('utf-16-le');rows.append(dict(text=row,file_offset=ib.index(raw),raw_hex=raw.hex()))
 tables=[]
 for a,n in [(0x35d2c8,16),(0x3601e8,16),(0x2d8320,84),(0x2da6b4,28),(0x174db8,16),(0x34f924,24)]:
  tables.append(dict(va=hex(a),raw_hex=b[off(a):off(a)+n].hex(),dwords=[hex(dw(p)) for p in range(a,a+n,4)]))
 strings=[]
 for a in [0x2f682c,0x2e4824,0x2e4828,0x2e482c,0x2e4844,0x2e4830,0x2e4dc8,0x2e4ddc,0x2e3fa0,0x2e2764]:
  st=cs(a);strings.append(dict(va=hex(a),text=st,raw_hex=(st.encode()+b'\0').hex()))
 return dict(scope='Original source file-only addendum. No Korean text, native textures, or prior reports changed.',source_xbe_sha256=hashlib.sha256(b).hexdigest(),prior_context_sha256=hashlib.sha256(pr).hexdigest(),source_inf_sha256=hashlib.sha256(ib).hexdigest(),source_rows=rows,tables=tables,strings=strings,evidence=evidence,feedback_selector_direct_calls=[hex(x) for x in calls(0x131170)],feedback_selector_absolute_dword_refs=refs(0x131170))
if __name__=='__main__':
 data=(json.dumps(extract(),ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 if '--verify' in sys.argv:
  assert (D/'evidence.json').read_bytes()==data
  print('PASS: exact evidence reproduction; original XBE, INF and prior context hashes; all instruction ranges gap-free.')
 else:
  assert not (D/'evidence.json').exists()
  (D/'evidence.json').write_bytes(data)
  print(hashlib.sha256(data).hexdigest())
