"""Source-only exact four NC success message joins. Default and --check are read-only."""
from pathlib import Path
import argparse,hashlib,json,struct,re
import capstone
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent/'nc_success_font_reference.json'
KEYS=['LOCK_TRAINING_COMBO1_NC_S','LOCK_TRAINING_COMBO2_NC_S','LOCK_TRAINING_FAST_COUNTER_NC_S','LOCK_TRAINING_TAUNT_NC_S']
def sha(b):return hashlib.sha256(b).hexdigest()
def build():
 b=(ROOT/'extracted/disc/default.xbe').read_bytes();assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+n*56) for n in range(u(0x11c))]
 def off(v,n=1):
  s=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]];assert len(s)==1;return s[0][3]+v-s[0][1]
 def raw(v,n):return b[off(v,n):off(v,n)+n]
 def dw(v):return struct.unpack('<I',raw(v,4))[0]
 def cs(v):
  o=off(v);z=b.index(0,o);return b[o:z].decode('ascii')
 def data(v,n):return dict(va=hex(v),file_offset=off(v,n),raw_hex=raw(v,n).hex())
 rows=[]
 for key,ix,level,scene,producer in zip(KEYS,[92,93,94,95],[10,2,1,0],[None,2,2,2],[0x15fc00,0x15fdfa,0x15fd24,0x15fc4e]):
  rec=0x35e228+ix*20;assert cs(dw(rec+16))==key
  assert raw(producer,5)==b'\xbe'+struct.pack('<I',ix)
  ptr=dw(rec+16);target=cs(ptr)
  rows.append(dict(key=key,reward_index=ix,record=data(rec,20),subtitle_pointer=data(rec+16,4),key_string=dict(text=target,**data(ptr,len(target)+1)),category_index=dw(rec),texture=cs(dw(rec+4)),large_title_key=cs(dw(rec+8)),audio_key=cs(dw(rec+12)),producer=dict(instruction=data(producer,5),level_index=level,scene_index=scene,minimum_rating=3,condition='Caller0x165BDE requires rating>=3; dispatcher0x15FBE0 level switch reaches indicated branch. Scene2 required except level10, whose branch does not test scene. Grant also requires still-locked flag.',consumer_evidence=['result_rating_caller','story_producer_dispatch','grant_locked_check','enqueue_screen','enqueue_index']),route=dict(accepted_producer='reward screen initializer0x1452F0 pops queued numeric reward, stores+0x7C, clears status byte and calls serialization',getter='0x145FC0: [0x35E238+20*object(+0x7C)]',vtable='0x2EC428+0x24 ->0x145FC0',screen_dispatch='0x14F7BF..0x14F7C7',factory='0x140B50 pushes context4 and style3, calls0x137FD0',style_index=3,style='STYLE_SUBTITLE',font='FONT_SIMPLE',scale=0.8,line_spacing=1.0,source_screen='extracted/jam/front_end_en/unlockgeneric.fes',source_subtitle_position=[0.5,0.82],runtime_verified=False)))
 assert [dw(0x1602dc+4*l) for l in [10,2,1,0]]==[0x15fc00,0x15fdeb,0x15fd15,0x15fc3f]
 assert dw(0x2ec428+0x24)==0x145fc0
 ranges=[('result_rating_caller',0x165bda,0x165c0e),('story_producer_dispatch',0x15fbe0,0x1602d9),('grant_locked_check',0x15f260,0x15f288),('enqueue_screen',0x15f190,0x15f1e7),('enqueue_index',0x15f1f0,0x15f253),('unlock_constructor',0x145150,0x145190),('accept_queued_reward',0x1452f0,0x14534a),('success_key_getter',0x145fc0,0x145fce),('screen_subtitle_dispatch',0x14f6f0,0x14f834),('subtitle_factory_rectangle',0x140b50,0x140c20),('style_load',0x137b20,0x137d0f),('style_enum',0x1383b6,0x1383d3),('keyed_factory',0x137fd0,0x138055)]
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);ev=[]
 for name,a,z in ranges:
  ins=list(md.disasm(raw(a,z-a),a));assert sum(x.size for x in ins)==z-a,(name,hex(ins[-1].address+ins[-1].size))
  ev.append(dict(name=name,**data(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 sources={}
 for p in ['extracted/jam/global_en/fontstyle.txt','extracted/jam/front_end_en/unlockgeneric.fes','extracted/jam/global_en/strings.inf']:
  bb=(ROOT/p).read_bytes();sources[p]={'sha256':sha(bb)}
  if p.endswith('fontstyle.txt'):
   txt=bb.decode('cp1252');m=re.search(r'CFontStyleTemplate STYLE_SUBTITLE\s*\{[^}]*\}',txt);assert m; sources[p].update(byte_offset=m.start(),raw_hex=bb[m.start():m.end()].hex(),text=m[0]);assert 'FontScale ( 0.8 )' in m[0]
  elif p.endswith('.fes'):sources[p].update(raw_hex=bb.hex(),text=bb.decode('cp1252'))
  else:
   records=[]
   for k in KEYS:
    n=k.encode('utf-16le');o=bb.index(n);end=bb.index('\r\n'.encode('utf-16le'),o)+4;records.append(dict(key=k,byte_offset=o,raw_hex=bb[o:end].hex(),text=bb[o:end].decode('utf-16le')))
   sources[p]['records']=records
 return dict(schema_version=1,purpose='Exact four current668 NC success font-route supplement; not an epilogue target expansion.',source_xbe_sha256=sha(b),entries=rows,evidence=ev,vtable=data(0x2ec428,40),level_dispatch_table=data(0x1602dc,52),sources=sources,unresolved=['Conditional static route, not proof the user reached a reward screen. Valid source key lookup, live style/font and allocation success required.','All alternate producers, cheats, queue duplicates before consumption and active object substitutions are not exhaustively excluded.','Gameplay names for raw level coordinates and exact scoring thresholds are not inferred solely from the NC key suffix. Rating>=3 is proved for this caller; difficulty-specific threshold templates are not rederived here.','Full asset-load/code-to-glyph reachability and current668 glyph capacity are for the sibling font audit; this file proves exact key-to-font-family/style route only.','No runtime ink bounds, overlap, animation, missing-glyph handling or successful save/restore is claimed.'])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();bb=(json.dumps(build(),indent=2)+'\n').encode()
 if a.write:
  with OUT.open('xb') as f:f.write(bb)
 if a.check:assert OUT.read_bytes()==bb
 print('PASS '+sha(bb))
if __name__=='__main__':main()
