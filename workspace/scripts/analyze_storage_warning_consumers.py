from pathlib import Path
import struct,capstone,sys
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');b=(R/'extracted/disc/default.xbe').read_bytes();u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
def dis(a,z):
 for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(b[off(a):off(a)+z-a],a):print(hex(i.address),i.mnemonic,i.op_str)
if __name__=='__main__':
 if sys.argv[1]=='s':
  for term in sys.argv[2:]:
   pos=b.find(term.encode()+b'\0');v=va(pos);print(term,hex(v));needle=struct.pack('<I',v);p=0
   while (p:=b.find(needle,p))>=0:
    try:print('xref',hex(va(p)))
    except:pass
    p+=1
 elif sys.argv[1]!='report':dis(int(sys.argv[1],16),int(sys.argv[2],16))

def report():
 import json,hashlib,re
 sha=lambda x:hashlib.sha256(x).hexdigest()
 assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 context_path=R/'workspace/text/reports/storage_warning_context_001.json';ctx=json.loads(context_path.read_text(encoding='utf-8'))
 ranges=[('static_tag',0x14d385,0x14d42d),('static_constructor',0x1503d0,0x15042c),('base_constructor',0x15cce0,0x15cd4b),('base_key',0x15d460,0x15d49a),('style_override',0x15d53f,0x15d56b),('style_numeric',0x1384d8,0x1384f5),('style_slot',0x137da3,0x137dbe),('base_create',0x15cde1,0x15cf07),('text_factory',0x137fd0,0x138055),('constructor_flag',0x136af0,0x136bb3),('newline_gate',0x1373a0,0x1373cf),('option_tag',0x14d2dd,0x14d385),('option_list_init',0x14b810,0x14b83b),('option_list_append',0x1501f0,0x15024e),('option_nextscreen',0x14996d,0x14999f),('option_command',0x149a2f,0x149a57),('screen_type',0x14fb20,0x14fb3d),('positive_handler',0x1510c0,0x15119a),('secondary_handler',0x1519a0,0x151a22),('command_entry',0x14ac40,0x14acb2),('command_field',0x14acc0,0x14acd8),('commands',0x14b078,0x14b0f3),('input_callers',0x147831,0x147882),('input_start',0x146710,0x1467c5),('input_positive_mask',0x1467d0,0x1467ee),('input_secondary',0x146950,0x146a08)]
 evidence=[];m=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 for n,a,z in ranges:
  raw=b[off(a):off(a)+z-a];ins=list(m.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),n
  evidence.append(dict(id=n,va_start=hex(a),va_end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 entries=[]
 for e in ctx['entries']:
  screen=e['screen'];raw=(R/screen['path']).read_bytes();assert sha(raw)==screen['sha256']
  st=[t for t in screen['tags'] if t['tag']=='STATIC'];assert len(st)==1 and st[0]['attributes']['textstyle']=='STYLE_SYSTEM';assert len(e['source_key'].encode())<=31
  opts=[dict(source_option_index=i,line=t['line'],attributes=t['attributes']) for i,t in enumerate(t for t in screen['tags'] if t['tag']=='OPTION')]
  entries.append(dict(id=e['id'],source_key=e['source_key'],source_key_ascii_length=len(e['source_key']),screen=screen,static_style_index=31,manager_slot='0xe8',font_enum=3,font='FONT_SYSTEM',constructor_escape_disable_flag=0,newline_mode='enabled_two_UTF16_units_005c_006e',options=opts,runtime_verified=False))
 styles=(R/'extracted/jam/global_en/fontstyle.txt').read_bytes();block=re.search(r'CFontStyleTemplate STYLE_SYSTEM\s*\{[^}]+}',styles.decode('ascii'))[0];assert 'FONT_SYSTEM' in block
 unresolved=['Physical A/B identity is not proved: join raw Xbox controller input to internal state at [0x38da74]+0x88 (and +0x118 per controller). Helpers test 0x10, 0x100 and 0x220; names are not inferred from source prose or bit values.', 'The exact nextscreen transition from selected OPTION+0x7c through screen shutdown/load remains unjoined. Source destination is preserved, not claimed as observed navigation.', 'No exhaustive alias/writer audit establishes that text object +0x3a, style selection or option lists cannot be altered by other runtime code. The inspected STATIC construction and FES attributes contain no alternate mode.', 'No actual language residency, controller input, save, dashboard, text rendering, glyph coverage or clipping was tested.']
 result=dict(audit_id='storage_warning_consumers_001',scope='file-only static original revision',source_xbe_sha256=sha(b),context_sha256=sha(context_path.read_bytes()),fontstyle_sha256=sha(styles),style_system_source=block,entries=entries,evidence=evidence,vtable=dict(base_va='0x2e9740',base_bytes_hex=b[off(0x2e9740):off(0x2e9740)+20].hex(),attribute_slot=hex(u(off(0x2e9740)+12))),dispatch=dict(type_start_warn=17,source_list='append at tail, first at screen+0x24 and last at screen+0x28, count at +0x2c',positive='0x15116f when normal no-special-option branch: nonzero input selects first OPTION and calls 0x14ac40',secondary='0x1519cd: accepted-controller intersection and count == 2 selects last OPTION and calls 0x14ac40; one-option warnings do not execute command here',finalcutspace={'positive_option':0,'positive_source_nextscreen':'mainmenu.fes','positive_command':None,'secondary_option':1,'secondary_command':'GO_TO_DASHBOARD_CUTS','secondary_command_calls':['0x1a7a80','0x176cf0(argument 0x37)']},corrupt={'positive_option':0,'command':'SAVE_PROGRESS','command_call':'0x19ebe0([0x38d6dc])','secondary_command':None},physical_buttons='UNRESOLVED'),unresolved=unresolved,runtime_verified=False)
 out=R/'work/analysis/storage_warning_consumers_001.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');assert json.loads(out.read_text(encoding='utf-8'))==result
 assert (R/'extracted/disc/default.xbe').read_bytes()==b
 print(json.dumps({'warnings':len(entries),'instruction_ranges':len(evidence),'flag':0,'font_style_index':31,'physical_AB':'unresolved','source_unchanged':True}))

if __name__=='__main__' and sys.argv[1]=='report':report()


