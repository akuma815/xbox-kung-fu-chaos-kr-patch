from pathlib import Path
import json,math,struct
from PIL import Image
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');P=R/'work/crate_label_proposal_001';O=R/'work/crate_label_proposal_002';params=json.loads((O/'parameters.json').read_text(encoding='utf8'));rows=[]
for level in range(8):
 s=1<<level;w=max(1,128//s);mask=Image.new('L',(w,w));boxes=[]
 for r in params['regions']:
  x0,y0,x1,y1=r['box'];b=[math.ceil(x0/s),math.ceil(y0/s),math.floor(x1/s),math.floor(y1/s)];boxes.append(dict(label=r['id'],projected_contained_box=b,nonempty=b[0]<b[2] and b[1]<b[3]))
  for y in range(b[1],b[3]):
   for x in range(b[0],b[2]):mask.putpixel((x,y),255)
 mask.save(O/f'planned_allowed_mip{level}.png');raw=(P/f'source_mip{level}.bc3').read_bytes();blocks=[]
 for by in range((w+3)//4):
  for bx in range((w+3)//4):
   coords=[(x,y) for y in range(by*4,min(w,by*4+4)) for x in range(bx*4,min(w,bx*4+4))];allowed=[(x,y) for x,y in coords if mask.getpixel((x,y))];j=(by*((w+3)//4)+bx)*16
   if not allowed:continue
   full=len(allowed)==16;c0,c1=struct.unpack_from('<HH',raw,j+8);rgb=lambda c:(((c>>11)&31)*255//31,((c>>5)&63)*255//63,(c&31)*255//31);p0=rgb(c0);p1=rgb(c1);pal=[p0,p1,tuple((2*a+b)//3 for a,b in zip(p0,p1)),tuple((a+2*b)//3 for a,b in zip(p0,p1))];lumas=[round(.2126*r+.7152*g+.0722*b,2) for r,g,b in pal]
   blocks.append(dict(block_xy=[bx,by],native_mip_byte_offset=j,editable_texels=len(allowed),full_block=full,planned_method='RGB endpoint/index replacement; source alpha bytes retained' if full else 'Original RGB endpoints retained; edit only editable texel 2-bit RGB indices; source alpha and protected indices retained',original_palette_luma_range=[min(lumas),max(lumas)]))
 rows.append(dict(level=level,size=[w,w],projected_boxes=boxes,editable_pixel_count=sum(v>0 for v in mask.getdata()),full_blocks=sum(b['full_block'] for b in blocks),partial_blocks=sum(not b['full_block'] for b in blocks),blocks=blocks,implemented=(level==0),status='isolated mip0 test only' if level==0 else 'no changes permitted under conservative footprint mask' if not blocks else 'unimplemented plan; palette-fit and visual review required',readability='not established in actual consumer'))
(O/'eight_mip_plan.json').write_text(json.dumps(dict(mask_rule='A lower-mip texel is editable only when its entire integer mip0 footprint lies within one unchanged001 candidate rectangle. This conservative projection protects mixed-footprint texels. No full-texture resizing or automatic mipchain regeneration.',target_rule='For candidate work only, average the already-synthesized mip0 color over each wholly-contained footprint for eligible texels, preserving every original lower-mip texel outside that eligibility mask. This is a proposed filter, not demonstrated match to game source mip filtering.',native_output=False,source_alpha='Keep exact8 alpha bytes of every original BC3 block, all mips.',levels=rows),indent=2),encoding='utf8')
print([(x['level'],x['editable_pixel_count'],x['full_blocks'],x['partial_blocks']) for x in rows])
