from probe import *
import sys
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
ranges=[('MULTIRESULT_factory',0x14d595,0x14d63d),('MULTIRESULT_allocator',0x1504d0,0x150535),('constructor',0x140c20,0x140cd2),('type_selector',0x140ea0,0x140edf),('initializer',0x140ee0,0x140fee),('rows_and_score_text',0x1411c0,0x1415ea),('text_layout',0x1415f0,0x14169c),('row_constructor_and_grouping',0x141c50,0x141e48),('draw',0x141e50,0x1420d4),('state_transition_resource_selector',0x1420e0,0x1423e3),('integer_to_wide_wrapper',0x208a37,0x208a62),('byte_to_wide_and_integer_digits',0x20c655,0x20c6fe)]
rr=[]
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),(name,hex(ins[-1].address),hex(ins[-1].address+ins[-1].size),hex(z))
 rr.append(dict(name=name,va=hex(a),end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),sha256=sha(raw),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
files=[]
for p in ['work/unknown_font_routes_017/report.md','work/unknown_font_routes_017/evidence.json','work/analysis/ui_font_requirements_018.json','workspace/text/reports/draft_worklist_017.json','extracted/jam/front_end_en/battleresults.fes','extracted/jam/front_end_en/champresultsmain.fes']:
 raw=(R/p).read_bytes();f=dict(path=p,sha256=sha(raw))
 if p.endswith('.fes'):f.update(bytes_hex=raw.hex(),text=raw.decode('cp1252'))
 files.append(f)
audit=json.loads((R/files[2]['path']).read_text(encoding='utf8'))
keys=['global_en:IDS_PLAYER_TEAM_'+x+'_FULL' for x in ['ONE','TWO','THREE','FOUR']]
assert all(k in [x['id'] for x in audit['unknown_route_entries']] for k in keys)
tables=[]
for a,n,name in [(0x36021c,4,'group_status_paths'),(0x36022c,9,'battle_character_paths'),(0x360250,9,'champ_character_paths')]:
 raw=b[off(a):off(a)+n*4];items=[]
 for i in range(n):
  v=u(off(a)+i*4);o=off(v);s=b[o:b.index(0,o)+1];items.append(dict(index=i,va=hex(v),file_offset=o,bytes_hex=s.hex(),text=s[:-1].decode()))
 tables.append(dict(name=name,va=hex(a),file_offset=off(a),bytes_hex=raw.hex(),items=items))
vt=b[off(0x2ec450):off(0x2ec450)+48]
assert struct.unpack('<12I',vt)[1:5]==(0x140ee0,0x141e50,0x140d90,0x1420e0)
# Positive opcode pins and a mutated-style negative fixture.
checks=[(0x141413,'6a0a'),(0x141435,'b813000000'),(0x14143a,'e8216cf fff'.replace(' ','')),(0x14143f,'894350')]
for a,h in checks:assert b[off(a):off(a)+len(bytes.fromhex(h))].hex()==h,(hex(a),b[off(a):off(a)+5].hex())
assert bytes.fromhex('b814000000')!=b[off(0x141435):off(0x141435)+5]
result=dict(schema_version=1,source_xbe_sha256=sha(b),files=files,ranges=rr,tables=tables,vtable=dict(va='0x2ec450',file_offset=off(0x2ec450),bytes_hex=vt.hex(),slots=[hex(x) for x in struct.unpack('<12I',vt)]),targets=[dict(id=k,status='unresolved',style=None,font=None,runtime_verified=False) for k in keys],promotions=0,scope='MULTIRESULT factory, row score producer, draw and state-transition resource selectors; not whole-program nonuse',negative_tests=['mutated raw-text style 20 rejected against actual style 19'],constraints=['The captured score conversion uses radix 10 and integer digit generation followed by byte-to-UTF16 widening. It cannot synthesize IDS_PLAYER_TEAM_*_FULL on this path.','The group status pointer table selects concrete front_end director resource paths and feeds 0xb4c70, not the INF text factory at this call site. Downstream resource internals are not claimed absent.'])
raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf8');p=D/'evidence.json'
if '--write' in sys.argv:
 with p.open('xb') as f:f.write(raw)
else:assert p.read_bytes()==raw
print('PASS: 12 ranges; 4 targets remain unresolved; no route promotions; numeric-slot mutation rejected')

