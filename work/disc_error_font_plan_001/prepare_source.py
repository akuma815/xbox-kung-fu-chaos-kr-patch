from pathlib import Path
from PIL import Image,ImageChops
import json,hashlib,io
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=lambda x:hashlib.sha256(x).hexdigest()
auth=R/'workspace/text/translation/disc_error_authored_001.json';assert H(auth.read_bytes())=='99e0a4d2140dcec85cce9a31aa3c011f1030a4c7456212ba15f94a5059648a01'
a=json.loads(auth.read_text('utf8'));report={'authored_sha256':H(auth.read_bytes()),'items':[]}
ims=[]
for e in a['entries']:
 p=R/e['source_png'];assert H(p.read_bytes())==e['source_png_sha256'];im=Image.open(p).convert('RGBA');assert H(im.tobytes())==e['rgba_sha256'];ims.append(im)
 rgb=im.convert('RGB');mask=rgb.convert('L').point(lambda v:255 if v else 0); bbox=mask.getbbox();rows=[y for y in range(256) if mask.crop((0,y,512,y+1)).getbbox()];runs=[]
 for y in rows:
  if not runs or y>runs[-1][-1]+1:runs.append([y])
  else:runs[-1].append(y)
 lineboxes=[mask.crop((0,r[0],512,r[-1]+1)).getbbox() for r in runs]
 tag='native' if 'group' in e['id'] else 'fallback';mask.save(O/(tag+'_exact_nonblack_mask.png'))
 # Source is only text on opaque zero black; all pixels outside exact text mask protected.
 clean=im.copy();clean.paste((0,0,0,255),(0,0,512,256),mask);assert clean.getextrema()==((0,0),(0,0),(0,0),(255,255));clean.save(O/(tag+'_clean_black.png'))
 report['items'].append({'id':e['id'],'source_sha256':H(p.read_bytes()),'rgba_sha256':H(im.tobytes()),'nonblack_bbox':bbox,'row_runs':[[r[0],r[-1]+1] for r in runs],'nonblack_pixels':sum(bool(v) for v in mask.getdata()),'clean_rgba_sha256':H(clean.tobytes()),'mask_semantics':'All and only source nonblack pixels; source-supported text removal only, not adopted replacement envelope'})
diff=ImageChops.difference(ims[0],ims[1]);d=list(diff.getdata());report['representation_comparison']={'identical_pixels':ims[0].tobytes()==ims[1].tobytes(),'rgb_difference_pixels':sum(any(p[:3]) for p in d),'max_rgb_channel_error':max(max(p[:3]) for p in d),'alpha_equal':all(p[3]==0 for p in d),'meaning_and_layout_equivalence':'Both images independently viewed; same sentence wording and placement. Native BC3 is lossy and pixel equality is not claimed.'}
inv=json.loads((R/'work/remaining_translation_inventory_001/graphics_physical_inventory_1737.json').read_text('utf8'));it=next(i for i in inv if i['identity']['asset_index']==80 and i['identity']['texture_ordinal']==1);t=it['identity'];s=it['source_asset'];plan=json.loads((R/'work/loading_logo_patch_001/source_and_roundtrip.json').read_text('utf8'));v=next(v for v in plan['variants'] if v['asset']['container']=='loader_en.group');iso=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
with iso.open('rb') as f:f.seek(v['archive']['iso_offset']);archive=f.read(v['archive']['size'])
assert H(archive)==v['archive']['sha256'];member=archive[s['member_offset']:s['member_offset']+s['size']];assert H(member)==s['sha256'];native=member[t['struct_offset']+92:t['struct_offset']+92+t['pixel_size']];assert H(native)==t['pixel_sha256'];decoded=Image.frombytes('RGBA',(512,256),native,'bcn',(3,'DXT5'));assert decoded.tobytes()==ims[0].tobytes()
# Native no-op is deliberately retain original blocks, not lossy recompression.
rebuilt=bytearray(archive);off=s['member_offset']+t['struct_offset']+92;rebuilt[off:off+len(native)]=native;assert bytes(rebuilt)==archive
report['noop']={'method':'Preserve original BC3 bytes when desired decoded pixels are unchanged; not decode-reencode losslessness','archive_sha256':H(archive),'member_sha256':H(member),'native_payload_sha256':H(native),'payload_bytes':len(native),'payload_archive_offset':off,'whole_archive_byte_identity':True,'decoded_pixel_identity':True,'sibling_and_metadata_identity':True,'written_native_files':False,'current009_not_read_or_modified':True}
report['status']='Source analysis and no-op proof only; no candidate native encoding, game edits, ISO writes or runtime. Existing wording review is for earlier authored hash and not reused as current approval.'
(O/'source_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(report,ensure_ascii=False,indent=2))
