"""Separate checks; no import from dry_run.py or any font builder.
The pure BC3 decoder comes from the frozen independently authored SIMPLE002 review.
This checker is static evidence, not a new independent human review.
"""
import importlib.util, math, struct, sys
from fractions import Fraction
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
SPEC=importlib.util.spec_from_file_location('frozen_simple002_review',ROOT/'work/simple_unified_candidate_002_independent_verify/verify_candidate.py')
REVIEW=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)

def need(ok,msg):
    if not ok: raise ValueError(msg)

def code(r): return int.from_bytes(r[22:24],'little')

def parse_abc(b,w,h):
    kind,line,W,H,field,low,high,count=struct.unpack_from('<5I2HI',b)
    need((kind,line,W,H,field,low)==(0x80000004,23,w,h,16,32),'Independent ABC geometry/header')
    need(2<=count<=65536 and len(b)==28+24*count,'Independent ABC count/extent')
    records=[b[i:i+24] for i in range(28,len(b),24)]
    codes=list(map(code,records[1:]))
    need(codes==sorted(set(codes)) and min(codes)==low and max(codes)==high,'Independent ABC order/min/max')
    for r in records:
        a,b,c,d=struct.unpack_from('<4f',r)
        need(all(math.isfinite(x) and 0<=x<=1 for x in (a,b,c,d)) and a<=c and b<=d,'Independent UV range')
    return records

def parse_native(b,w,h):
    outer=REVIEW.chunks(b)
    need(len(outer)==1 and outer[0][:3]==(21,0,len(b)),'Independent native root')
    children=REVIEW.chunks(b,12)
    need([x[0] for x in children]==[1,3] and children[0][1]==12 and children[0][2]==116+w*h and children[1][1:3]==(116+w*h,len(b)),'Independent native chunks')
    need(len(b)==128+w*h and int.from_bytes(b[24:28],'little')==5,'Independent native length/platform')
    need(b[32:64].split(b'\0')[0]==b'fe_font_simple','Independent native name')
    need(struct.unpack_from('<IHHHHBBBBI',b,96)==(1280,1,0,w,h,32,1,4,15,w*h),'Independent native compression/dimensions/length')
    return b[116:-12]

def lookup_all(records):
    mapping={code(r):r for r in records[1:]}
    for c in range(65536):
        found=REVIEW.lookup(records,c)
        need(found==mapping.get(c),'Independent exhaustive uint16 lookup')
        need((found or records[0])==mapping.get(c,records[0]),'Independent fallback selection')
    return 65536

def check_expansion(oldabc,oldpayload,newabc,newnative,txd,w,h):
    before=parse_abc(oldabc,512,1024);after=parse_abc(newabc,w,h)
    need(len(before)==len(after)==878,'Independent inherited population')
    payload=parse_native(newnative,w,h)
    need(REVIEW.parse_txd(txd)==[newnative],'Independent isolated one-texture TXD')
    rgba=REVIEW.decode_bc3(payload,w,h)
    oldrgba=REVIEW.decode_bc3(oldpayload,512,1024)
    need(rgba==Image.frombytes('RGBA',(w,h),payload,'bcn',3).tobytes(),'Independent expanded full RGBA versus Pillow')
    need(oldrgba==Image.frombytes('RGBA',(512,1024),oldpayload,'bcn',3).tobytes(),'Independent baseline full RGBA versus Pillow')
    im=Image.frombytes('RGBA',(w,h),rgba);old=Image.frombytes('RGBA',(512,1024),oldrgba)
    need(im.crop((0,0,512,1024)).tobytes()==oldrgba,'Independent full inherited rectangle RGBA')
    proof=[]
    for i,(a,b) in enumerate(zip(before,after)):
        need(a[16:]==b[16:],'Independent metric/code preservation')
        uv=struct.unpack_from('<4f',a);UV=struct.unpack_from('<4f',b)
        for j in range(4):
            od=(512,1024)[j%2];nd=(w,h)[j%2]
            need(Fraction(uv[j])*od==Fraction(UV[j])*nd,'Independent exact rational texel endpoint')
            need(struct.pack('<f',uv[j]*od)==struct.pack('<f',UV[j]*nd),'Independent binary32 texel endpoint')
        box=REVIEW.support(a,512,1024)
        need(box==REVIEW.support(b,w,h),'Independent support rectangle preservation')
        need(old.crop(box).tobytes()==im.crop(box).tobytes(),'Independent full RGBA support preservation')
        proof.append({'record':i,'codepoint':code(a),'support':box,'old_uv_hex':a[:16].hex(),'new_uv_hex':b[:16].hex()})
    for row in range(1024//4):
        need(oldpayload[row*2048:(row+1)*2048]==payload[row*(w//4)*16:row*(w//4)*16+2048],'Independent BC3 row preservation')
    return dict(records=878,exact_endpoints=3512,inherited_supports=878,lookup_cases=lookup_all(after),full_RGBA_matches_Pillow=True,full_inherited_RGBA_rectangle_equal=True,compressed_inherited_bytes_preserved=524288),proof

def verify_saturation(oldabc,oldpayload,abc,payload,w,h,cells,marker_box,marker_payload):
    records=parse_abc(abc,w,h);old=parse_abc(oldabc,512,1024)
    im=Image.frombytes('RGBA',(w,h),REVIEW.decode_bc3(payload,w,h))
    need(im.tobytes()==Image.frombytes('RGBA',(w,h),payload,'bcn',3).tobytes(),'Saturated independent full RGBA')
    oldim=Image.frombytes('RGBA',(512,1024),REVIEW.decode_bc3(oldpayload,512,1024))
    mapping={code(r):r for r in records[1:]}
    for i,r in enumerate(old):
        q=records[0] if i==0 else mapping[code(r)];box=REVIEW.support(r,512,1024)
        need(box==REVIEW.support(q,w,h) and oldim.crop(box).tobytes()==im.crop(box).tobytes(),'Saturation preserved inherited sample support')
    reports=[]
    for cell in cells:
        x,y,c=cell['x'],cell['y'],cell['codepoint'];r=mapping[c]
        box=REVIEW.support(r,w,h);ink=im.crop((x,y,x+20,y+28)).getchannel('A').getbbox()
        need(ink is not None,'Synthetic boundary empty')
        need(box[0]<=x+ink[0] and box[1]<=y+ink[1] and box[2]>=x+ink[2] and box[3]>=y+ink[3],'Synthetic support clips ink')
        foreign=0
        for yy in range(box[1],box[3]):
            for xx in range(box[0],box[2]):
                if not(x<=xx<x+20 and y<=yy<y+28):foreign+=bool(im.getpixel((xx,yy))[3])
        need(foreign==0,'Synthetic neighbor ink')
        if cell['slot'] in (653,674,675,699,700,1125,1575,1599):reports.append(dict(cell,ink_bbox=ink,linear_support=box,actual_endpoints=[n*d for n,d in zip(struct.unpack_from('<4f',r),(w,h,w,h))],foreign_ink=foreign))
    # The letter's bottom gutter does NOT prove the actual final row. Separate labeled
    # 4x4 opaque diagnostic block reaches the atlas's bottom-right corner, never a glyph.
    marked=REVIEW.decode_bc3(marker_payload,w,h)
    need(marked==Image.frombytes('RGBA',(w,h),marker_payload,'bcn',3).tobytes(),'Independent edge-marker RGBA')
    mark=Image.frombytes('RGBA',(w,h),marked).crop(marker_box)
    need(mark.size==(4,4) and set(mark.getchannel('A').getdata())=={255},'Exact final row/column marker')
    return dict(synthetic_records=len(records),synthetic_cells=len(cells),lookup_cases=lookup_all(records),all_cell_support_nonempty_no_foreign_ink=True,inherited_support_preserved=878,independent_full_RGBA=True,boundary_cells=reports,exact_last_texel_marker=dict(rectangle=marker_box,bottom_right_rgba=list(mark.getpixel((3,3))),static_only=True))
