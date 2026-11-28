"""PNG-only create-only development preparation. Never writes an ISO."""
from pathlib import Path
import io,json,hashlib,struct,zlib,sys,platform
from PIL import Image,ImageDraw,ImageFont
import PIL
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'workspace/scripts'))
from build_ui_trial_iso import parse_independent
H=lambda b:hashlib.sha256(b).hexdigest()
def require(ok,msg):
 if not ok: raise ValueError(msg)
def write(name,b):
 with (O/name).open('xb') as f:f.write(b)
def js(name,x):write(name,(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
def chunks(b):
 require(b[:8]==b'\x89PNG\r\n\x1a\n','signature');p=8;out=[]
 while p<len(b):
  require(p+12<=len(b),'truncated header');n=struct.unpack_from('>I',b,p)[0];t=b[p+4:p+8];d=b[p+8:p+8+n]
  require(p+n+12<=len(b),'truncated chunk');require(zlib.crc32(t+d)&0xffffffff==struct.unpack_from('>I',b,p+8+n)[0],'CRC');out.append((t,d));p+=n+12
  if t==b'IEND':break
 require(p==len(b) and out[-1]==(b'IEND',b''),'IEND/file length')
 require([t for t,d in out]==[b'IHDR',b'gAMA',b'cHRM',b'IDAT',b'IEND'],'chunk sequence')
 return out
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
source_path=R/'work/disc_error_context_001/source_load_error_en.png';source=source_path.read_bytes()
require(H(source)=='b70b291fbdb51448501c9e3b440bb24e867df96b932b286089f6aec9c3cd2f45','source pin');sc=chunks(source)
require(sc[0][1]==struct.pack('>IIBBBBB',512,256,8,2,0,0,0),'source IHDR')
original=Image.open(io.BytesIO(source));original.load();require(original.mode=='RGB','source opaque RGB')
art_path=R/'work/disc_error_font_plan_001/Galmuri_proposal_512x256.png';artbytes=art_path.read_bytes();require(H(artbytes)=='16d77c985b7c295b90b7ec4a8abcf971498df9589454b7cb2db0369415986996','selected art pin')
art=Image.open(io.BytesIO(artbytes));art.load();require(art.size==(512,256) and art.getchannel('A').getextrema()==(255,255),'art alpha/dimensions');art=art.convert('RGB')
auth_path=R/'workspace/text/translation/disc_error_authored_001.json';auth=auth_path.read_bytes();require(H(auth)=='99e0a4d2140dcec85cce9a31aa3c011f1030a4c7456212ba15f94a5059648a01','auth pin');a=json.loads(auth);text=a['entries'][0]['draft_text'];require(a['entries'][1]['draft_text']==text and H(text.encode())=='f65716dac9f9d22a6de52713c221e8ec6b774d94cd23d38d5145bc48f0d3d2a7','wording')
fp=R.parent.parent/'Font/Galmuri11-Bold.ttf';require(H(fp.read_bytes())=='5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af','font pin');cmap=TTFont(fp).getBestCmap()
def glyphcheck(cm):require(all(ord(c) in cm for c in text if not c.isspace()),'missing glyph')
glyphcheck(cmap);font=ImageFont.truetype(str(fp),12,layout_engine=ImageFont.Layout.BASIC);render=Image.new('RGB',(512,256));boxes=[]
for line,cy in zip(text.splitlines(),[119,136]):
 bb=font.getbbox(line);tmp=Image.new('L',(600,50));ImageDraw.Draw(tmp).text((10-bb[0],10-bb[1]),line,font=font,fill=255);tmp=tmp.crop(tmp.getbbox());w,h=tmp.size;x=(512-w)//2;y=cy-h//2;render.paste((255,255,255),(x,y,x+w,y+h),tmp);boxes.append([x,y,x+w,y+h])
require(render.tobytes()==art.tobytes(),'exact glyph rerender')
def protected(im):
 for y in range(256):
  for x in range(512):
   if not (96<=x<416 and 108<=y<148):require(im.getpixel((x,y))==original.getpixel((x,y)),'protected background')
protected(art)
def encode(im):
 require(im.mode=='RGB' and im.size==(512,256),'encode dimensions/mode');pixels=im.tobytes();raw=b''.join(b'\0'+pixels[y*1536:(y+1)*1536] for y in range(256));data=zlib.compress(raw,9)
 return source[:8]+b''.join(chunk(t,data if t==b'IDAT' else d) for t,d in sc)
def validate(b):
 c=chunks(b);require([q for q in c if q[0]!=b'IDAT']==[q for q in sc if q[0]!=b'IDAT'],'metadata/dimensions');im=Image.open(io.BytesIO(b));im.load();require(im.mode=='RGB' and im.size==(512,256),'candidate mode/dimensions');protected(im);require(im.tobytes()==art.tobytes(),'selected art equivalence');return im
def build(im):
 if im.mode==original.mode and im.size==original.size and im.tobytes()==original.tobytes():return source
 return encode(im)
noop=build(original.copy());require(noop==source,'retained-byte noop');candidate=build(art);validate(candidate);require(build(art)==candidate and encode(validate(candidate))==candidate,'determinism/redecode')
neg={}
def reject(name,fn):
 try:fn()
 except (ValueError,AssertionError,OSError) as e:neg[name]={'rejected':True,'reason':str(e)}
 else:raise ValueError('negative control accepted: '+name)
bad=bytearray(candidate);bad[-5]^=1;reject('crc',lambda:validate(bytes(bad)));reject('truncation',lambda:validate(candidate[:-1]))
c=chunks(candidate);bad_dim=candidate[:8]+b''.join(chunk(t,struct.pack('>I',511)+d[4:] if t==b'IHDR' else d) for t,d in c);reject('dimension_valid_crc',lambda:validate(bad_dim))
badart=art.copy();badart.putpixel((154,114),(13,13,13));reject('art_valid_png',lambda:validate(encode(badart)))
badbg=art.copy();badbg.putpixel((0,0),(1,1,1));reject('protected_background_valid_png',lambda:validate(encode(badbg)))
missing=dict(cmap);del missing[ord(next(c for c in text if not c.isspace()))];reject('missing_glyph',lambda:glyphcheck(missing))
paths=[R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso',R/'build/poc_integrated_1010_010/KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso'];isos=[]
for path in paths:
 entries=parse_independent(path);e=entries['loadfail/load_error_en.png'];require(e['offset']==1569959936 and e['size']==6121,'named extent applicability')
 with path.open('rb') as f:
  f.seek(e['offset']);extent=f.read(6144);require(extent[:6121]==source,'actual bounded payload');f.seek(e['directory_entry_offset']);de=f.read(14+len('load_error_en.png'));require(de[14:]==b'load_error_en.png' and struct.unpack_from('<II',de,4)==(e['sector'],6121),'directory identity')
 isos.append({'path':str(path.relative_to(R)),'entry':e,'directory_entry_hex':de.hex(),'extent_sha256':H(extent),'residual_after_candidate_sha256':H(extent[len(candidate):]),'bounded_payload_sha256':H(extent[:6121])})
require(isos[0]['entry']==isos[1]['entry'] and isos[0]['directory_entry_hex']==isos[1]['directory_entry_hex'] and isos[0]['extent_sha256']==isos[1]['extent_sha256'],'current010 unchanged named file');require(len(candidate)<=6121,'in-place budget')
e=isos[0]['entry'];plan={'status':'PROPOSED_ONLY; no ISO written','baseline':'immutable original; combine other adopted changes through source-first cumulative builder, never patch current010','writes':[{'offset':e['offset'],'length':len(candidate),'expected_before_sha256':H(source[:len(candidate)]),'after_file':'load_error_en.png','after_sha256':H(candidate)},{'offset':e['directory_entry_offset']+8,'length':4,'expected_before_hex':struct.pack('<I',6121).hex(),'after_hex':struct.pack('<I',len(candidate)).hex()}],'sector_field_unchanged':e['sector'],'original_file_bytes':6121,'original_allocated_sectors':3,'sector_bytes':2048,'allocated_bytes':6144,'candidate_file_bytes':len(candidate),'original_file_budget_remaining':6121-len(candidate),'preserve_residual_range':[e['offset']+len(candidate),e['offset']+6144],'invariants':'PNG ends at IEND at the exact new directory file length; old residual payload bytes and original 23 sector-padding bytes stay untouched outside the logical file. Sector reads may include these unchanged bytes but decoder must consume only the directory-sized PNG; no stale tail included in new file. No relocation, sector pointer, other directory fields or ISO length change.'}
checks={'status':'DEVELOPMENT_ONLY','source_retained_byte_noop':H(noop)==H(source),'candidate_sha256':H(candidate),'candidate_size':len(candidate),'mode':'RGB','bit_depth':8,'color_type':2,'size':[512,256],'metadata_chunks':[{'type':t.decode(),'data_hex':d.hex()} for t,d in sc if t!=b'IDAT'],'exact_selected_art_pixel_identity':True,'deterministic_two_encodes_and_redecode':True,'exact_font_rerender':True,'line_bboxes':boxes,'protected_background':True,'negative_controls':neg,'isos_bounded_read_only':isos,'human_presentation':'NOT_RUN','runtime':'NOT_RUN','native_draw':'UNRESOLVED; not changed','python':platform.python_version(),'pillow':PIL.__version__,'zlib':zlib.ZLIB_VERSION}
write('load_error_en.png',candidate);write('source_noop.png',noop);js('checks.json',checks);js('proposed_iso_writes.json',plan)
screen=Image.new('RGB',(640,480));screen.paste(validate(candidate),(64,112));preview=Image.open(R/'work/disc_error_font_plan_001/Galmuri_fallback_static_640x480.png').convert('RGB');require(screen.tobytes()==preview.tobytes(),'640x480 preview equivalence');buf=io.BytesIO();screen.save(buf,format='PNG');write('candidate_static_640x480.png',buf.getvalue())
reject('create_only_output',lambda:write('load_error_en.png',candidate))
js('create_only_check.json',neg['create_only_output'])
report=f'''# Disc-error fallback PNG development candidate 001

Selected Galmuri11-Bold 12px art is preserved pixel-for-pixel, including independent font rerender and 640x480 fallback composition equivalence. One unchanged two-sentence translation, two source representations; this changes only the fallback PNG. Native load_error and loading-logo archives are untouched.

Source PNG is opaque RGB, 512x256, 8 bits/channel, no palette/transparency/interlace. Original IHDR, gAMA (22727/100000), cHRM and IEND payloads are retained exactly; only IDAT changes. Proposal RGBA alpha was verified fully opaque before lossless RGB extraction. No scaling or color conversion was applied. PNG decoder display may apply the original gamma/chromaticity as before; raw pixel equivalence is not a human perception approval.

Candidate: {len(candidate)} bytes, SHA-256 {H(candidate)}. Source: 6121 bytes in 3 sectors (6144 bytes). Retained-byte no-op is exact original identity, not a claim that recompression reproduces original IDAT. Deterministic filter-0 zlib-9 encode/redecode is checked. Valid-CRC dimension mutation, CRC damage, truncation, valid-PNG art corruption, missing cmap glyph, protected-background corruption and create-only collision are rejected.

Both original and current010 were independently reparsed read-only. Their named loadfail/load_error_en.png entry, actual bounded payload and full 6144-byte extent are identical; this file was not relocated in current010. No whole-image hash was recomputed. Current010 recorded hash is a contextual identity only, not reverified here.

Proposed source-first writes are payload at {e['offset']} for {len(candidate)} bytes and 4-byte directory length at {e['directory_entry_offset']+8}. Preserve original unused residual bytes to the extent boundary, including original 23 bytes of padding. The new logical file ends at IEND with exact directory length; no stale residual bytes belong to the PNG. Sector pointer and ISO size remain unchanged. Integration must enforce these checks and reject overlapping writes; this proposal is not an ISO build or runtime proof.

No UI, emulator, error induction, HDD, EEPROM or uploads. Human presentation NOT_RUN; runtime NOT_RUN; independent candidate review pending. Development only, non-distributable. Frozen input hashes and outputs are in manifest.json. Reproduction: run prepare.py in a fresh copy of this output directory containing only prepare.py; existing outputs deliberately cause failure.
'''
write('REPORT.md',report.encode())
inputs=[source_path,art_path,auth_path,fp,R/'work/disc_error_context_001/PRIOR_WORDING_LINK.json',R/'work/disc_error_wording_review_002/review.json',R/'work/disc_error_font_plan_001/render_proposals.py',R/'work/disc_error_font_plan_001/Galmuri_fallback_static_640x480.png',R/'workspace/scripts/build_ui_trial_iso.py']
js('manifest.json',{'inputs':[{'path':str(p),'sha256':H(p.read_bytes())} for p in inputs],'outputs':[{'path':p.name,'sha256':H(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(O.iterdir()) if p.is_file()],'scope':'PNG development candidate; no ISO writes; human/runtime NOT_RUN'})
print(json.dumps({'candidate_size':len(candidate),'sha256':H(candidate),'negative_controls':neg,'writes':plan['writes']},indent=2))
