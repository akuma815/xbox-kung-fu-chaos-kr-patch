from pathlib import Path
import hashlib,json,re,sys,runpy
P=Path(__file__).parent
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frozen='92a4f0af1c4a93a41262bb461a8e7d38fee4e4ed4d0df0ae28759cb913ca2805'
assert h(P/'value_context.json')==frozen
# Existing builder performs original source/test verification without writes.
oldargs=sys.argv[:];sys.argv=[str(P/'build_value_report.py')]
x=runpy.run_path(str(P/'build_value_report.py'));sys.argv=oldargs
capture=x['capture'];blob=x['blob'];ROOT=x['ROOT']
ranges={
 'multistat_labels':(0x144c20,0x144c64),'multistat_values':(0x144cd0,0x144d0f),
 'stat_style_loader':(0x137d4b,0x137d9b),'progress_style_loader':(0x137e63,0x137e91),
 'raw_factory_style_slot':(0x138060,0x13808c),
 'percentage_progress_bar':(0x1457c0,0x14589f),'percentage_progress':(0x1522a0,0x1523bc),
 'nasty_death_life_loss_handler':(0x196b20,0x196e3e)}
raw=(ROOT/'extracted/jam/global_en/fontstyle.txt').read_bytes()
styles=[]
for i,n,font,scale in [(27,'STYLE_STAT_RESULT','FONT_SIMPLE','1.0'),(29,'STYLE_MULTI_STAT_HEADER','FONT_SIMPLE','0.85'),(41,'STYLE_UNLOCK_PROGRESS','FONT_ORNATE','0.6'),(42,'STYLE_UNLOCK_PROGRESS_BAR','FONT_ORNATE','0.8')]:
 pat=rb'CFontStyleTemplate '+n.encode()+rb'\s*\{[^}]*\}'
 matches=list(re.finditer(pat,raw));assert len(matches)==1
 m=matches[0];s=m.group().decode('ascii');assert 'FONT '+font in s
 assert re.search(r'FontScale\s*\(\s*'+re.escape(scale)+r'\s*\)',s)
 styles.append({'index':i,'name':n,'font':font,'scale':scale,'manager_slot':hex(0x6c+4*i),'source_offset':m.start(),'source_size':len(m.group()),'raw':s})
assert x['dw'](0x2e6620)==0x196b20
assert x['dw'](0x346698+27*4)==0x2d99b8
assert 8+36*27==0x3d4 and 8+36*31==0x464
checks=[]
def reject(name,f):
 try:f()
 except AssertionError:checks.append({'name':name,'passed':True});return
 raise AssertionError('negative test accepted')
def assert_equal(a,b):assert a==b
reject('value style29 rejected',lambda:assert_equal(blob(0x144cfb,2),bytes.fromhex('6a1d')))
reject('MULTISTAT label FONT_NUMBER rejected',lambda:assert_equal(styles[1]['font'],'FONT_NUMBER'))
assert blob(0x144cfb,2)==bytes.fromhex('6a1b')
assert blob(0x144c5b,2)==bytes.fromhex('6a1d')
assert blob(0x2eb18c,4).decode('utf-16le')=='\\\0'
assert blob(0x2eb188,4).decode('utf-16le')=='n\0'
r={'schema':1,'baseline_frozen_sha256':frozen,'source_guards':x['r']['source_guards'],'evidence':{k:capture(*v) for k,v in ranges.items()},'styles':styles,'delimiter_utf16_bytes':{'0x2eb18c':blob(0x2eb18c,4).hex(),'0x2eb188':blob(0x2eb188,4).hex()},'nasty_death_callback_pointer':{'slot':'0x2e6620','value':'0x196b20'},'human_conclusions':(P/'adjunct_001.md').read_text(encoding='utf-8-sig'),'negative_tests':checks}
assert h(P/'value_context.json')==frozen
for p,digest in r['source_guards'].items():assert h(ROOT/p)==digest
if '--write' in oldargs:
 with (P/'adjunct_001.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2)
else:assert r==json.loads((P/'adjunct_001.json').read_text())
print(json.dumps({'ok':True,'ranges':len(ranges),'sha256':h(P/'adjunct_001.json')}))
