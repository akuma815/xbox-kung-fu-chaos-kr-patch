import pathlib,json,hashlib,struct
from PIL import Image,ImageDraw
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/character_autograph_scope_001';H=lambda b:hashlib.sha256(b).hexdigest()
rows=json.loads((R/'work/character_name_image_scope_001/native_inventory.json').read_bytes())[9:]
source=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso';current=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
for d in ['native','decoded']: (O/d).mkdir(exist_ok=True)
metadata={
'ninja_sign':('PLAYER_NINJA','Ninja / Fu / Hiya','Three descending handwritten lines; no separate decoration.',[]),
'candi_sign':('PLAYER_SPANKY','Candi / Roll','Two cursive lines and separate outlined heart; preserve heart.',[[140,36,180,76]]),
'master_sign':('PLAYER_LAM','Master / Sho Yu','Two slanted narrow cursive lines; no separately readable hyphen; preserve intended name punctuation in Korean, not as an extra source mark.',[]),
'xui_sign':('PLAYER_XUITAN','Xui Tan / Sour','Two broad cursive lines with long letter-entry and exit strokes.',[]),
'chop_sign':('PLAYER_CHOP','CHOP; remaining lower mark is ambiguous/pictorial','Upper CHOP is legible. Lower large angular sign plus thin looping mark cannot be safely transcribed as literal Styx from pixels. Preserve entire lower area; do not insert full duo name over its art.',[[0,116,256,256]]),
'lucy_sign':('PLAYER_LUCY','Lucy / Cannon','Two light sloping cursive lines; no separate art or frame.',[]),
'monkey_sign':('PLAYER_CHIKI','MONKEY','Tall angular connected capitals with exaggerated O/Y and thin lower connecting flourish. Flourish and letter strokes are entangled; do not treat whole rectangle as disposable text.',[[88,212,236,252]]),
'captain_sign':('PLAYER_CAPTAIN','Captain / Won Ton','Two broad handwritten lines, lower line heavier; no separate decoration.',[]),
'shao_sign':('PLAYER_ANG_WU','Shao / Ting','Two loosely spaced handwritten lines with rounded dots/curves as letter forms; no independent icon identified.',[])
}
v=json.loads((R/'work/expanded_text_resources_006/verification.json').read_bytes());bind={r['source_key']:r for r in v['wording_bindings']}
result=[]
with source.open('rb') as f,current.open('rb') as c:
 f.seek(352628736); group=f.read(593920);c.seek(352628736); cg=c.read(593920);assert group==cg
 for r in rows:
  t=r['identity'];n=t['name'];p=r['absolute_native_offset'];f.seek(p);b=f.read(t['struct_size']);c.seek(p);bc=c.read(len(b));assert b==bc and H(b)==r['source_sha256']
  assert len(b)==65628 and b[8:40].split(b'\0')[0].decode()==n
  im=Image.frombytes('RGBA',(256,256),b[92:],'bcn',(3,'DXT5'));assert H(im.tobytes())==t['rgba_sha256'];im.save(O/'decoded'/f'{n}.png');(O/'native'/f'{n}.bin').write_bytes(b)
  k,reading,desc,protect=metadata[n];a=im.getchannel('A');bbox=a.getbbox();hist=a.histogram();rgb=im.convert('RGB');nonblack=sum(1 for z in im.getdata() if z[3]==0 and any(z[:3]));row={**r,'source_equals_current012':True,'fresh_native_header_hex':b[:92].hex(),'native_format':'Xbox platform5, rw_format1280, DXT5/BC3 format15, depth32 type4, one mip','name_authority':bind[k],'visible_source_reading':reading,'visual_description':desc,'frame':'none','background':'transparent; contact-sheet backgrounds are diagnostic only','alpha_histogram':{str(i):v for i,v in enumerate(hist) if v},'transparent_pixel_nonzero_rgb_count':nonblack,'protected_decoration_rectangles_xyxy':protect,'status':'inspected; localization candidate unresolved, not excluded','default_protection':'Entire asset until per-asset edit mask and clean reference are adopted. All ambiguous strokes protected.'}; result.append(row)
 for bg,name in [((24,24,24),'dark'),((128,128,128),'gray'),((240,240,240),'light')]:
  sheet=Image.new('RGB',(3*280,3*292),bg);d=ImageDraw.Draw(sheet)
  for i,r in enumerate(result):
   n=r['identity']['name'];x=(i%3)*280+12;y=(i//3)*292;d.text((x,y+4),n,fill=(230,80,80));im=Image.open(O/'decoded'/f'{n}.png');sheet.paste(im,(x,y+24),im)
  sheet.save(O/f'contact_{name}.png')
proof={'source_path':str(source),'source_sha256_identity_from_prior_verified_baseline':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','current012_path':str(current),'current012_expected_full_hash':'dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4','full_ISO_hashes_not_repeated':'Freshly compared complete relevant JAM group instead; no whole-image unchanged claim','group_offset':352628736,'group_size':593920,'source_and_current012_group_sha256':H(group),'source_equals_current012_group':True,'member_offset_in_group':2048,'member_size':591016,'member_sha256':H(group[2048:2048+591016]),'group_header_sha256':H(group[:2048]),'manual_images_viewed':['toc-02.png','cast-03.png'],'manual_url':'https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR'}
(O/'inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');(O/'baseline.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf8')
print('Freshly verified source/current012 whole group and nine native structs; wrote local-only contact sheets and inventory.')
