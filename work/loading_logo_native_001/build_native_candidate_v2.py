"""Isolated development asset conversion, never an ISO writer. Input must be inspected and hash-pinned."""
import argparse,json,hashlib,io,struct,sys,platform,importlib.util,importlib.metadata
from pathlib import Path
import PIL,PIL._imaging,PIL.DdsImagePlugin
from PIL import Image
import texture2ddecoder
import numpy as np
from opaque_bc3_v1 import encode_image
if sys.flags.optimize:raise RuntimeError('Optimized Python is forbidden: verification must not be disabled')
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent;P=R/'work/loading_logo_patch_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def req(v,m):
 if not v:raise ValueError(m)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);ap.add_argument('--input-sha256',required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 req(args.output.resolve().is_relative_to(O.resolve()),'Output must remain inside this isolated native work directory')
 req(not args.output.exists(),'Output must be a new directory')
 raw=args.input.read_bytes();req(H(raw)==args.input_sha256,'Creative input identity mismatch')
 pins=json.loads((O/'codec_probe.json').read_text('utf8'))['pins']
 req(platform.python_version()==pins['python'] and PIL.__version__==pins['pillow'],'Toolchain version mismatch')
 req(importlib.metadata.version('texture2ddecoder')==pins['texture2ddecoder'],'Independent decoder version mismatch')
 for path,item in pins['modules'].items():req(H(Path(path).read_bytes())==item['sha256'],'Codec binary/module mismatch: '+path)
 extra=json.loads((O/'codec_pins_v2.json').read_text('utf8'))
 req(np.__version__==extra['numpy_version'] and H((O/'opaque_bc3_v1.py').read_bytes())==extra['codec_source_sha256'],'Optimized codec identity mismatch')
 for path,sha in extra['numpy_files'].items():req(H(Path(path).read_bytes())==sha,'NumPy binary/module mismatch')
 plan=json.loads((P/'source_and_roundtrip.json').read_text('utf8'))
 req(plan.get('policy_id')=='loading_logo_en_envelope_v1','Missing adopted policy')
 expected=[n for n in range(4096) if n//64<36 and not(56<=n%64<61 and 20<=n//64<23)]
 req(plan['candidate_guard']['candidate_region_half_open']==[0,0,256,144] and plan['candidate_guard']['excluded_tm_guard_half_open']==[224,80,244,92],'Stale guard')
 req(plan['block_plan']['allowed_block_indices']==expected and plan['block_plan']['protected_block_indices']==[n for n in range(4096) if n not in set(expected)],'Stale block policy')
 srcpng=P/'original_loading_logo.png';req(H(srcpng.read_bytes())==plan['png']['sha256'],'Source reference changed')
 im=Image.open(io.BytesIO(raw));input_meta={'size':list(im.size),'mode':im.mode,'format':im.format,'sha256':H(raw),'bytes':len(raw)}
 req(im.width==im.height and im.width>=256,'Only square source >=256 accepted; no automatic crop')
 req(getattr(im,'n_frames',1)==1,'Animated input rejected')
 im=im.convert('RGBA');req(im.getchannel('A').getextrema()==(255,255),'Unexpected transparent creative input; no silent flatten')
 full=im if im.size==(256,256) else im.resize((256,256),Image.Resampling.LANCZOS)
 original=Image.open(srcpng).convert('RGBA');comp=full.copy()
 for n in plan['block_plan']['protected_block_indices']:
  x=(n%64)*4;y=(n//64)*4;comp.paste(original.crop((x,y,x+4,y+4)),(x,y))
 # Codec output deterministic check occurs before any artifact is written.
 def enc(image):
  f=io.BytesIO();image.save(f,format='DDS',pixel_format='DXT5');b=f.getvalue()
  req(len(b)==65664 and b[:4]==b'DDS ' and b[84:88]==b'DXT5' and struct.unpack_from('<II',b,12)==(256,256),'Unexpected DDS format')
  return encode_image(image,b[128:])
 v=next(v for v in plan['variants'] if v['asset']['container']=='loader_en.group')
 source_iso=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
 if source_iso.stat().st_size!=3478323200:raise ValueError('Source profile size mismatch')
 with source_iso.open('rb') as f:f.seek(v['archive']['iso_offset']);archive=f.read(v['archive']['size'])
 req(H(archive)==v['archive']['sha256'],'Immutable original archive mismatch')
 a=v['pixel_payload']['archive_start'];native0=archive[a:a+65536]
 if comp.tobytes()==original.tobytes():candidate=native0;noop=True
 else:
  encoded=enc(comp);req(encoded==enc(comp),'Nondeterministic codec output');candidate=bytearray(native0)
  for n in expected:candidate[n*16:(n+1)*16]=encoded[n*16:(n+1)*16]
  candidate=bytes(candidate);noop=False
 decoded=Image.frombytes('RGBA',(256,256),candidate,'bcn',(3,'DXT5'))
 independent=Image.frombytes('RGBA',(256,256),texture2ddecoder.decode_bc3(candidate,256,256),'raw','BGRA')
 delta=[abs(a-b) for a,b in zip(decoded.tobytes(),independent.tobytes())]
 req(max(delta)<=1,'Independent BC3 decode disagreement beyond rounding')
 # Import the authoritative read-only validator, whose CLI is main-guarded.
 spec=importlib.util.spec_from_file_location('loading_validator',P/'validate_native_candidate.py');validator=importlib.util.module_from_spec(spec);spec.loader.exec_module(validator)
 verification=validator.verify(candidate)
 rebuilt=bytearray(archive)
 for w in verification['expected_writes']:
  x=w['archive_offset'];z=x+w['size'];req(archive[x:z].hex()==w['expected_source_hex'],'Source write mismatch');rebuilt[x:z]=bytes.fromhex(w['final_hex'])
 sys.path.insert(0,str(R/'workspace/scripts'));from survey_text_populations import parse_metadata
 # parsed source directory independently binds the replacement member extent
 _,_,members=parse_metadata(archive[:2048],len(archive))
 member=next(m for m in members if m['name']=='loader_en.txd')
 member_start=member['offset'];member_end=member_start+member['size']
 req(member_start==v['asset']['member_offset'] and member['size']==v['asset']['size'],'Directory/plan extent mismatch')
 txd=bytes(rebuilt[member_start:member_end])
 req(H(rebuilt)==verification['derived_archive_sha256'],'Final archive hash mismatch')
 sys.path.insert(0,str(R/'workspace/scripts'));from analyze_jam import txd as parse_txd
 parsed_new=parse_txd(txd);parsed_old=parse_txd(archive[member_start:member_end])
 for parsed in [parsed_new,parsed_old]:
  for texture in parsed['textures']:texture['header_hex']=texture['header_hex'][:184]
 req(parsed_new==parsed_old,'Native metadata changed')
 # Full file outputs become available only after all in-memory native checks pass.
 args.output.mkdir(parents=True,exist_ok=False)
 files={'load_back.bc3':candidate,'loader_en.txd':txd,'loader_en.group':bytes(rebuilt)}
 for name,b in files.items():(args.output/name).write_bytes(b);req((args.output/name).read_bytes()==b,'Readback mismatch')
 full.save(args.output/'candidate_full_canvas_256.png')
 comp.save(args.output/'candidate_protected_composite_256.png')
 decoded.save(args.output/'native_decoded_256.png')
 rgb_comp=comp.convert('RGB').tobytes();rgb_decoded=decoded.convert('RGB').tobytes()
 errors=[abs(a-b) for a,b in zip(rgb_comp,rgb_decoded)]
 editable_errors=[abs(comp.getpixel((x,y))[c]-decoded.getpixel((x,y))[c]) for n in expected for y in range((n//64)*4,(n//64)*4+4) for x in range((n%64)*4,(n%64)*4+4) for c in range(3)]
 quality={'scope':'Protected composite after full-canvas downsample versus native decode; RGB channel absolute errors; descriptive only, no quality-pass threshold','all_rgb_mae':sum(errors)/len(errors),'all_rgb_max_error':max(errors),'editable_rgb_mae':sum(editable_errors)/len(editable_errors),'editable_rgb_rmse':(sum(e*e for e in editable_errors)/len(editable_errors))**0.5,'editable_rgb_max_error':max(editable_errors),'visual_review_required':True}
 verification.update(codec='opaque_bc3_v1 least-squares + nearest palette, seeded by pinned Pillow DDS',codec_pins_sha256=H((O/'codec_pins_v2.json').read_bytes()),quality_metrics=quality,source_profile={'path':str(source_iso.relative_to(R)),'size':3478323200,'full_sha256_inherited':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','archive_hash_rechecked':True},input=input_meta,input_path=str(args.input),policy_id=plan['policy_id'],plan_sha256=H((P/'source_and_roundtrip.json').read_bytes()),pipeline_sha256=H(Path(__file__).read_bytes()),codec_probe_sha256=H((O/'codec_probe.json').read_bytes()),no_op_bypass=noop,independent_decoder_max_delta=max(delta),protected_pixels_restored=True,protected_native_blocks_unchanged=1807,source_original_unchanged=True,iso_written=False,runtime_verified=False,visual_review='Pending; images are engineering previews of imagegen content, not creatively redrawn.',output_files={f.name:{'sha256':H(f.read_bytes()),'bytes':f.stat().st_size} for f in args.output.iterdir() if f.is_file()})
 (args.output/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf8')
 print(json.dumps({'output':str(args.output),'writes':len(verification['expected_writes']),'archive_sha256':H(rebuilt),'runtime_verified':False},indent=2))
if __name__=='__main__':main()

