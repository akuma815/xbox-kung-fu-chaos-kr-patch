"""Offline fixed diagnostic data builder. No native execution or resource calls.

This deliberately authored placement is not a native text-layout emulation.
The only runtime relocations are owned geometry and the retained primary texture.
"""
from pathlib import Path
import json,struct,math,hashlib
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
TEXT='자막 확인'; SIZE=2304; LIMIT=1<<32
F32=lambda v:struct.unpack('<f',struct.pack('<f',v))[0]
U=lambda b,o:struct.unpack_from('<I',b,o)[0]
F=lambda b,o:struct.unpack_from('<f',b,o)[0]
class Reject(ValueError):pass
def need(v,message):
    if not v:raise Reject(message)
def extent(address,size,alignment=4):
    need(type(address) is int and type(size) is int and size>0 and 0<address<LIMIT and address%alignment==0 and address+size<=LIMIT,'invalid 32-bit extent')
def floats(values):
    try: out=tuple(F32(v) for v in values)
    except (ValueError,TypeError,OverflowError,struct.error):raise Reject('invalid float32 input')
    need(all(math.isfinite(v) for v in out),'nonfinite stored input');return out
def bindings():
    p=R/'work/ending_caption_builder_005/asset_bindings.json'
    need(hashlib.sha256(p.read_bytes()).hexdigest()=='dfb2c0066ba3a2b07f4a0bd73f74eeee005861870a7fcc21ef219257554f300f','frozen metadata pin')
    b=json.loads(p.read_text(encoding='utf-8'))
    need(b['abc_sha256']=='f0f78229cbc5262efae1459246716aeddc8a0aae69f929318bb597d4eb6a8941','font pin')
    return b
def build(base,texture,count,rect=(40.,390.,600.,450.),anchor=(280.,400.),text=TEXT):
    need(text==TEXT,'only exact fixed diagnostic accepted')
    need(type(count) is int and 1<=count<=65534,'integral nonzero nonoverflowing texture count required')
    extent(base,SIZE,16);extent(texture,0x20)
    need(base+SIZE<=texture or texture+0x20<=base,'texture overlaps owned data')
    rect=floats(rect);anchor=floats(anchor)
    need(len(rect)==4 and len(anchor)==2,'input dimensions')
    x0,y0,x1,y1=rect
    need(0<=x0<x1<=640 and 0<=y0<y1<=480,'stored rectangle bounds')
    b=bindings();rec={r['codepoint']:r for r in b['records']}
    need(set(rec)==set(map(ord,TEXT)),'exact repertoire')
    mem=bytearray(SIZE);relocs=[];sprites=[]
    def word(o,v):struct.pack_into('<I',mem,o,v)
    def flt(o,v):struct.pack_into('<f',mem,o,F32(v))
    word(0x18,texture);relocs.append(dict(offset=0x18,kind='primary_texture'))
    x,y=anchor;scale=F32(.9);height=F32(23*scale)
    for i,ch in enumerate(TEXT):
        r=rec[ord(ch)];v=r['values'];raw=struct.pack('<4f3hH',*v)
        need(raw.hex()==r['raw_hex'],'exact source record')
        width=F32(v[5]*scale);gx=F32(x+F32(v[4]*scale))
        for layer,shift,color in [('shadow',F32(1.5),0xaa222222),('foreground',0.,0xffc8c8c8)]:
            j=len(sprites);s=64+224*j;g=s+0x78
            fields={0:0x3098d0,4:0x147,0x18:0,0x1c:0x8006,0x20:0x302,0x24:0x303,0x28:0x7f,0x2c:0x204,0x30:3,0x34:2,0x38:2,0x3c:2,0x40:texture,0x44:0,0x50:base+g}
            for o,value in fields.items():word(s+o,value)
            flt(s+0x48,1);flt(s+0x4c,1)
            relocs.extend([dict(offset=s+0x40,kind='primary_texture'),dict(offset=s+0x50,kind='owned_geometry',target_offset=g)])
            px=F32(gx+shift);py=F32(y+shift)
            for o,value in [(0,px),(4,py),(8,0),(0x10,width),(0x14,height)]:flt(g+o,value)
            for o in [0x30,0x40,0x44,0x54]:flt(g+o,1)
            for o in [0xc,0x20,0x34,0x48,0x5c]:word(g+o,color)
            u,v0,u1,v1=v[:4]
            for o,value in zip([0x24,0x28,0x38,0x3c,0x4c,0x50,0x60,0x64],[u,v0,u,v1,u1,v1,u1,v0]):flt(g+o,value)
            right=F32(px+width);bottom=F32(py+height)
            need(x0<=px and y0<=py and right<x1 and bottom<y1,'stored geometry must fit stored rectangle strictly')
            sprites.append(dict(character=ch,layer=layer,sprite_offset=s,geometry_offset=g,x=px,y=py,width=width,height=height,right=right,bottom=bottom))
        x=F32(x+F32((v[4]+v[6])*scale))
    need(len(sprites)==10 and len(relocs)==21,'fixed graph denominator')
    return mem,dict(scope='Offline authored fixed sprites; not native layout equivalence or runtime proof',arena_bytes=SIZE,alignment=16,text=TEXT,rect=list(rect),anchor=list(anchor),sprites=sprites,relocations=relocs,source_abc_sha256=b['abc_sha256'],texture_native_sha256=b['texture']['native_sha256'],runtime_ABC_required=False,native_layout_called=False,texture_count_before=count,texture_count_after_proposed_acquire=count+1)

if __name__=='__main__':
    import sys
    mem,report=build(0x10000000,0x22000000,11)
    # Relocatable data template: runtime-owned pointer sites are zero, never
    # copied synthetic addresses. Source vtable remains revision-specific.
    for r in report['relocations']:struct.pack_into('<I',mem,r['offset'],0)
    report['template_hex']=mem.hex();report['template_sha256']=hashlib.sha256(mem).hexdigest()
    report['native_placement_approved']=False;report['runtime_verified']=False
    data=json.dumps(report,ensure_ascii=False,indent=2)+'\n';p=W/'fixed_sprite_template.json'
    if '--check' in sys.argv:need(p.read_text(encoding='utf-8')==data,'template mismatch')
    else:
        with p.open('x',encoding='utf-8') as f:f.write(data)
    print('PASS: 2304-byte fixed data template; 21 explicit pointer relocations; no native code emitted')
