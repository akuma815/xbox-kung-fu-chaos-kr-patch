"""Verify frozen offline evidence. Never constructs or runs a game artifact."""
from pathlib import Path
import subprocess,sys,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[1]
for script in [R/'work/video_subtitle_poc_design_001/collect.py',D/'header_model.py',D/'header_operand_audit.py',D/'hook_lifecycle.py',D/'residency_contract.py']:
    subprocess.run([sys.executable,str(script),'--check'],cwd=R,check=True)
h=json.loads((D/'header_evidence.json').read_text(encoding='utf-8'))
r=json.loads((D/'residency_evidence.json').read_text(encoding='utf-8'))
k=json.loads((D/'hook_lifecycle_evidence.json').read_text(encoding='utf-8'))
assert h['status']=='STRUCTURAL_MODEL_PASS_ADOPTION_BLOCKED'
assert not r['gates']['native_text_creation_enabled'] and not r['gates']['native_text_draw_enabled']
assert not k['native_draw_enabled']
assert not any(x.suffix.lower() in ('.xbe','.iso','.bin','.dll','.exe') for x in D.iterdir())
print('OFFLINE_CHECKS_PASS; PLACEMENT_ADOPTION_BLOCKED; NATIVE_TEXT_CREATE_DISABLED; NATIVE_DRAW_DISABLED; NO_GAME_ARTIFACT')
