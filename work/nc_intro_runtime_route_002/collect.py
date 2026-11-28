from pathlib import Path
import sys,hashlib,json,struct
sys.dont_write_bytecode=True
R=Path.cwd();D=R/'work/nc_intro_runtime_route_002'
sys.path.insert(0,str(R/'work/video_subtitle_path_001'))
from trace import b,off
import capstone
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
wp=R/'build/poc_integrated_1014_014/expected_writes.json';ww=json.loads(wp.read_text('utf-8'))['writes']
ranges=[('story_command_dispatch',0x14ad63,0x14ad95),('story_command_constructor',0x1494b0,0x1494f9),('story_command_base_constructor',0x149350,0x1493a3),('chain_screen_type',0x14fb3d,0x14fb5a),('storydemo_named_screen_ui_branch',0x147a50,0x147c02),('completion_transition',0x14c940,0x14ca44),('video_completion',0x139aa0,0x139aaf),('video_init',0x139de0,0x13a0bc),('video_draw',0x13a0d0,0x13a13a),('video_destructor',0x139d50,0x139dd1)]
rr=[];md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for n,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),n
 overlaps=[w['writer'] for w in ww if w['offset']<91541504+off(a)+len(raw) and w['offset']+len(bytes.fromhex(w['after_hex']))>91541504+off(a)]
 assert not overlaps,(n,overlaps)
 rr.append(dict(name=n,va=hex(a),end_va=hex(z),offset=off(a),sha256=sha(raw),raw_hex=raw.hex(),expected014_write_overlaps=overlaps,instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
files=['workspace/text/translation/nc_intro_user_approval_001.json','build/poc_integrated_1014_014/expected_writes.json','build/poc_integrated_1014_014/manifest.json','work/video_subtitle_path_001/evidence.json','work/video_subtitle_path_001/REPORT.md','work/nc_intro_insertion_preflight_001/loader/evidence.json','work/nc_intro_insertion_preflight_001/loader/REPORT.md','work/cache_excluded_hdd_001/REPORT.md','work/exit_cache_baseline_check_001/REPORT.md','work/nc_intro_complete_wmv_diagnostic_002/REPORT.md']
readers=R/'work/remaining_text_population_001/readers';fes=[]
for name in ['mainmenu','storydemo','storycharacter','storydetails','gameoptions']:
 p=readers/f'front_end_en.group__{name}.fes';src=R/f'extracted/jam/front_end_en/{name}.fes';raw=p.read_bytes();assert raw==src.read_bytes()
 fes.append(dict(name=name,reader_path=str(p.relative_to(R)),source_path=str(src.relative_to(R)),sha256=sha(raw),source_and_reader_equal=True,text=raw.decode('utf-8')))
p=readers/'global_en.group__strings.inf';files.append(str(p.relative_to(R)))
labels=[x for x in p.read_text('utf-8').splitlines() if any(k in x for k in ['IDS_MAIN_MENU_BUTTON_STORY =','IDS_CHAR_TITLE_SINGLE =','IDS_MAIN_MENU_BUTTON_OPTIONS =','IDS_BUTTON_CONTINUE =','IDS_BUTTON_BACK ='])]
a=json.loads((R/files[0]).read_text('utf-8'));assert sha((R/files[0]).read_bytes())=='38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0'
result=dict(scope='Bounded source-only route evidence; no runtime, HDD, save or UI access',source_xbe_sha256=sha(b),ranges=rr,fes=fes,source_labels=labels,inputs=[dict(path=p,sha256=sha((R/p).read_bytes())) for p in files],approved_cards=[dict(card_id=c['card_id'],korean_text=c['korean_text'],media_pts_interval=c['media_pts_interval'],actual_frame_range=c['actual_frame_range']) for c in a['approved_cards']],payload=a['frozen_inputs']['payload_wmv'],runtime='NOT_RUN',limits=['No full-program reference completeness claim','014 preservation is expected-write nonintersection only; builder/verifier must check exact015 identity','No save-state first-play/seen flag identified or ruled out globally','No complete input-to-skip or history back-stack trace','No existing cache report establishes absence or selection of this WMV'])
raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
if '--check' in sys.argv:assert (D/'evidence.json').read_bytes()==raw
else:
 with (D/'evidence.json').open('xb') as f:f.write(raw)
print('PASS',sha(raw),len(rr),'ranges')

