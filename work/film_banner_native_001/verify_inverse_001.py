import sys,json
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image,ImageDraw
D=p.O/'candidate_001';plan=json.loads((D/'write_plan.json').read_text('utf8'));t,j,m,ms,assets=p.baseline();out=(D/'global_en.txd').read_bytes();jam=(D/'global_en.group').read_bytes();rt=bytearray(out);rj=bytearray(jam)
for w in plan['writes']:
 a=w['txd_offset'];b=w['jam_offset'];new=bytes.fromhex(w['after_hex']);old=bytes.fromhex(w['before_hex']);p.require(out[a:a+16]==new and jam[b:b+16]==new,'Inverse source mismatch');rt[a:a+16]=old;rj[b:b+16]=old
p.require(bytes(rt)==t and bytes(rj)==j,'Inverse not exact')
# Technical contact sheet; all underlying images remain 1:1 native pixels, no resampling.
sheet=Image.new('RGB',(1040,5*220),(48,48,48));draw=ImageDraw.Draw(sheet)
for row,name in enumerate(p.N):
 for col,bg in enumerate(['dark','light']):
  im=Image.open(D/(name+'_source_art_native_'+bg+'.png'));sheet.paste(im,(col*520,row*220+24));draw.text((col*520+4,row*220+4),name+' / '+bg+' / source, art, BC3',fill=(255,255,255))
p.png(D/'all_native_comparisons.png',sheet)
p.js(D/'inverse_verification.json',{'restored_txd_sha256':p.H(bytes(rt)),'restored_jam_sha256':p.H(bytes(rj)),'source_byte_exact':True,'all_registered_writes_inverted':len(plan['writes']),'contact_sheet_sha256':p.H((D/'all_native_comparisons.png').read_bytes())})
print('Inverse exact; contact sheet ready')
