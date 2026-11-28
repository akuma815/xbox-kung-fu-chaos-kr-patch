"""File-only preservation/provenance audit for UI63 sequential repair 003."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads((R/p).read_text(encoding='utf-8'))
def main():
 pins={
 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',
 'extracted/disc/default.xbe':'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
 'extracted/disc/global_en.group':'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8',
 'build/poc_hangul_001/KungFuChaos_HangulGlyph_PoC_001.iso':'193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd',
 'build/poc_menu_001/KungFuChaos_UI63_Dev_001.iso':'26d8ab0d0c92551fc89bbc9628a0051e9108918a041ae48dadb7631252e69f7a',
 'build/poc_menu_002/KungFuChaos_UI63_Dev_002.iso':'a15ea526d00d4466c3ef39278321b8742517322d9adb4df0dc0faf42ab12cd0d',
 'work/menu_resource_candidate_001/global_en.group':'e31b4df94f76a67ce9a8171af00573086124dca92cbc613537316fb4bfc7d681',
 'work/menu_resource_candidate_002/global_en.group':'cce11ee0b7f71e8d1c7ff26a7cf6f4c82675f8cc3e886ab7db602b71e14acf00',
 'work/menu_resource_candidate_003/global_en.group':'5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb',
 'build/poc_menu_003/KungFuChaos_UI63_Dev_003.iso':'e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf',
 'docs/jam_loading_constraints_001.md':'188f52169e705e2807bb013871ce97ffec3cec9a000f2fae3907ae0145d71c23',
 'work/analysis/jam_loading_constraints_001.json':'0a74b3c3fef79a8324e335b0807e4104c265f5786dbdfd49ac8e69cbfa9756c6',
 'docs/iso_media_capacity_001.md':'002c0646fe188407dc7723f1b84ed5f1af4bf438d9f425ad9ac49cf48dd7f10f'}
 pins.update(J('work/menu_resource_candidate_003/verification.json')['inputs'])
 rows=[]
 for p,h in pins.items():
  actual=sha(R/p);assert actual==h,p;rows.append(dict(path=p,size=(R/p).stat().st_size,sha256=actual))
 for v in ('001','002','003'):
  report=J(f'build/poc_menu_{v}/verification.json');p=f'workspace/scripts/build_ui_trial_iso'+('' if v=='001' else '_'+v)+'.py'
  assert sha(R/p)==report['producer_script_sha256'],p
 resource=J('work/menu_resource_candidate_003/verification.json')
 assert sha(R/'workspace/scripts/build_menu_resource_candidate_003.py')==resource['producer_sha256']
 sources=[p for p in (R/'workspace/scripts').glob('*003.py') if 'ui_font_requirements' not in p.name]+list((R/'workspace/tests').glob('*003.py'))
 output=dict(status='PASS_STATIC_ONLY',pinned_original_xbe=pins['extracted/disc/default.xbe'],historical_001_002_untouched=True,source_poc_and_all_ui_images_hashed=True,pins=rows,tools={str(p.relative_to(R)):sha(p) for p in sources},test_count=32,non_distributable=True,runtime_verified=False)
 dest=R/'qa/logs/menu_003_preservation.json'
 with dest.open('x',encoding='utf-8') as f:json.dump(output,f,indent=2);f.write('\n')
 print('PASS original/source/XBE/PoC/001/002/003 full hashes and all recorded resource inputs')
if __name__=='__main__':main()
