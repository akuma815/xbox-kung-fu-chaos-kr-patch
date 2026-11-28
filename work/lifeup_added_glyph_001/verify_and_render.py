import sys
sys.dont_write_bytecode=True
import build as b
from pathlib import Path
import importlib.util
R=b.ROOT;W=b.HERE

def member(raw,name):
    u=lambda o:b.struct.unpack_from('<I',raw,o)[0]
    b.need(raw[:4]==b'JAM1' and u(4)==4096 and u(544)==58,'JAM header')
    for i in range(u(544)):
        p=556+28*i;n=p+u(p+4);z=raw.index(0,n,4096)
        if raw[n:z].decode()==name:
            a=u(p+8)*2048;size=u(p+12);b.need(a+size<=len(raw),'Member bounds');return raw[a:a+size],dict(offset=a,size=size,index=i)
    raise ValueError(name)

def main():
    b.guard();report={}
    plan=b.json.loads((R/'build/poc_integrated_1010_012/expected_writes.json').read_bytes())
    e=plan['expected_filesystem']['global_en.group']
    iso=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
    with iso.open('rb') as f:f.seek(e['offset']);current=f.read(e['size'])
    b.need(b.sha(current)==plan['selected_inputs']['global_en.group'][1],'Actual012 group hash')
    original=(R/'extracted/disc/global_en.group').read_bytes()
    with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(230103040);b.need(f.read(len(original))==original,'Immutable source group equality')
    txd,txd_info=member(current,'global_en.txd')
    parser=R/'work/expanded_font_dictionary_007_three_font/stream_parser.py'
    spec=importlib.util.spec_from_file_location('sp',parser);sp=importlib.util.module_from_spec(spec);spec.loader.exec_module(sp)
    natives={x['name']:x for x in sp.walk(txd)}
    sheet=b.Image.new('RGB',(960,440),'#eeeeee');draw=b.ImageDraw.Draw(sheet)
    draw.text((12,10),'ACTUAL CANDIDATE BC3 GLYPHS / ABC ADVANCES - STATIC ONLY',fill='black')
    draw.text((12,30),'Nearest-neighbor enlarged samples, not game layout or human artwork approval.',fill='black')
    plans=b.json.loads((W/'write_plan.json').read_bytes())
    for row,(family,p) in enumerate(b.P.items()):
        base=R/b.B['bases'][family];out=W/'assets'/family;name='fe_font_'+family
        old,info=member(current,name+'.abc');b.need(old==(base/(name+'.abc')).read_bytes(),'Actual012 ABC binding')
        native=(base/(name+'.native_texture.bin')).read_bytes();n=natives[name];b.need(txd[n['start']:n['end']]==native,'Actual012 native binding')
        final=(out/(name+'.abc')).read_bytes();rs=b.records(final);oldrs=b.records(old)
        b.need(set(map(b.cp,rs[1:]))-set(map(b.cp,oldrs[1:]))=={0xc99d},'Exact added codepoint')
        checks={}
        for file in [name+'.abc','atlas.bc3',name+'.native_texture.bin']:
            src=(base/file).read_bytes();dst=(out/file).read_bytes();fp=plans[family]['exact_asset_plans'][file]
            b.audit_plan(src,dst,fp)
            inverse=bytearray(dst)
            for q in reversed(fp['writes']):
                a=q['offset'];oldbytes=bytes.fromhex(q['source_hex']);newbytes=bytes.fromhex(q['final_hex']);b.need(inverse[a:a+len(newbytes)]==newbytes,'Inverse expected');inverse[a:a+len(newbytes)]=oldbytes
            b.need(bytes(inverse)==src,'Inverse source exact')
            nop=b.exact_plan(src,src,'no-op');b.need(not nop['writes'],'No-op writes');b.audit_plan(src,src,nop)
            checks[file]=dict(source_sha256=b.sha(src),candidate_sha256=b.sha(dst),source_bytes=len(src),candidate_bytes=len(dst),no_op=True,inverse=True)
        im=b.Image.frombytes('RGBA',(512,2048),(out/'atlas.bc3').read_bytes(),'bcn',3)
        phrase=b.Image.new('RGBA',(180,40),(255,255,255,0));x=0
        for char in '생명 증가':
            rec=b.lookup(rs,ord(char));u,v,U,V,left,width,advance,c=b.struct.unpack('<4f3hH',rec)
            ax=round(u*511);ay=round(v*2047);bx=round(U*511)+1;by=round(V*2047)+1
            tile=im.crop((ax,ay,bx,by));phrase.alpha_composite(tile,(x+left,0));x+=left+advance
        draw.text((12,65+row*180),family.upper()+' | 생명 증가 | actual ABC advance '+str(x),font=b.ImageFont.truetype(b.B['font'],16),fill='black')
        mask=phrase.getchannel('A').resize((540,120),b.Image.Resampling.NEAREST);sheet.paste((15,15,15),(12,95+row*180),mask)
        gm=b.json.loads((out/'glyph_map.json').read_bytes())[-1]
        report[family]=dict(actual_current012_abc=info,actual_current012_native_offset=n['start'],exact_added='U+C99D',records_before=len(oldrs),records_after=len(rs),new_glyph=gm,components=checks,phrase_advance=x)
    (W/'phrase_actual_BC3_STATIC_ONLY.png').write_bytes(b.png(sheet))
    summary=dict(status='PASS_STATIC_COMPONENTS_ONLY',families=report,current012_group_sha256=b.sha(current),immutable_original_group_sha256=b.sha(original),native_dimensions_unchanged=[512,2048],native_bytes_unchanged=1048704,bc3_bytes_unchanged=1048576,abc_combined_growth=48,texel_storage_growth=0,container_emitted=False,abc_container_rebuild_required=True,padding_reclaimed=False,source_first=True,selected_string_ids=1010,runtime='NOT_RUN',human_artwork_approval=False,release_ready=False)
    (W/'verification.json').write_bytes(b.js(summary));print('PASS supplemental verification')
if __name__=='__main__':main()
