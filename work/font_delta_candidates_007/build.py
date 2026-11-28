"""Two-glyph isolated static supply. --plan freezes exact writes before --build."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from helpers import *
from decode_rgba import decode_bc3
from PIL import ImageFont, features
from fontTools.ttLib import TTFont
import PIL, fontTools
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
B=json.loads((HERE/'input_binding.json').read_bytes())
P=json.loads((HERE/'profiles.json').read_bytes())

def guard():
    for p,h in B['pins'].items(): checked(ROOT/p,h)
    checked(Path(B['font']),B['font_sha256'])
    for p,h in json.loads((HERE/'code_freeze.json').read_bytes())['files'].items():checked(HERE/p,h)

def exact_plan(src,dst,reason):
    # Sorted insertions shift old serialized positions. Exact changed byte runs,
    # with source and final bytes, cover all shifts and the appended tail.
    runs=[];start=None
    for i in range(max(len(src),len(dst))+1):
        changed=i<max(len(src),len(dst)) and (i>=len(src) or i>=len(dst) or src[i]!=dst[i])
        if changed and start is None:start=i
        if not changed and start is not None:
            runs.append(dict(offset=start,source_hex=src[start:i].hex(),final_hex=dst[start:i].hex(),reason=reason));start=None
    return dict(source_size=len(src),final_size=len(dst),source_sha256=sha(src),final_sha256=sha(dst),writes=runs)

def audit_plan(src,dst,plan):
    need(sha(src)==plan['source_sha256'] and len(src)==plan['source_size'],'Plan source')
    out=bytearray(src);end=0
    for w in plan['writes']:
        a=w['offset'];old=bytes.fromhex(w['source_hex']);new=bytes.fromhex(w['final_hex'])
        need(a>=end and a<=len(out) and src[a:a+len(old)]==old,'Plan overlap/source')
        out[a:a+len(old)]=new;end=a+len(new)
    need(bytes(out)==dst and len(dst)==plan['final_size'] and sha(dst)==plan['final_sha256'],'Unexplained final diff')

def produce():
    guard();outputs={};plans={};summary={};tiles=[]
    fb=checked(Path(B['font']),B['font_sha256'])
    with TTFont(io.BytesIO(fb)) as tt:
        cmap=tt.getBestCmap();license_text='\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (13,14) and n.platformID in (0,3))
    need('Open Font License' in license_text,'OFL license')
    for f,p0 in P.items():
        base=ROOT/f'work/font_delta_candidates_006/assets/{f}';oldabc=(base/f'fe_font_{f}.abc').read_bytes();old=records(oldabc)
        gm=json.loads((base/'glyph_map.json').read_bytes());codes=B['new_codepoints'][f]
        need(not set(codes)&{cp(r) for r in old},'Requested addition already exists')
        p=dict(p0,prior_slots=[g['slot'] for g in gm],delta=len(codes))
        slots,reserved,free=allocate(p,old);p['protected_slots']=[g['slot'] for g in reserved]
        src=(base/'atlas.bc3').read_bytes();before=Image.frombytes('RGBA',(512,2048),src,'bcn',3)
        need(before.tobytes()==decode_bc3(src,512,2048),'Source independent decode')
        font=ImageFont.truetype(io.BytesIO(fb),p['size']);new=[];newmap=[];ws=[];rasters=[]
        for c,s in zip(codes,slots):
            x,y=slot_xy(p,s);w,h=p['cw'],p['ch'];need(before.crop((x,y,x+w,y+h)).getchannel('A').getbbox() is None,'Nonempty allocation')
            tile,box=raster(font,c,cmap,p);rasters.append(tile)
            new.append(struct.pack('<4f3hH',x/511,y/2047,(x+w-1)/511,(y+p['sh']-1)/2047,0,w-2,w-2,c))
            newmap.append(dict(codepoint=c,character=chr(c),slot=s,allocation=[x,y,w,h],sample=[x,y,w,p['sh']],ink_bbox=box,cmap_glyph=cmap[c],provenance='font_delta_candidates_007_reviewed_stat_pair'))
            ws.extend(writers(src,p,s,encode_bc3(tile),c))
        pix=apply_writes(src,ws,p,slots);im=Image.frombytes('RGBA',(512,2048),pix,'bcn',3)
        need(im.tobytes()==decode_bc3(pix,512,2048),'Final independent decode')
        final=[old[0]]+sorted(old[1:]+new,key=cp);m={cp(r):r for r in final[1:]};pres=[]
        for i,r in enumerate(old):
            need((final[0] if i==0 else m[cp(r)])==r,'Old ABC mutation');box=support(r)
            need(before.crop(box).tobytes()==im.crop(box).tobytes(),'Old sampled RGBA mutation')
            pres.append(dict(codepoint=cp(r),abc_hex=r.hex(),support=box,rgba_sha256=sha(im.crop(box).tobytes())))
        checks=[]
        for g,t,r in zip(newmap,rasters,new):
            x,y,w,h=g['allocation'];decoded=im.crop((x,y,x+w,y+h));a=t.getchannel('A').tobytes();b=decoded.getchannel('A').tobytes()
            need(all(bool(v)==bool(z) for v,z in zip(a,b)),'Ink loss');err=max(abs(v-z) for v,z in zip(a,b));need(err<=64,'Alpha error')
            box=support(r)
            for yy in range(box[1],box[3]):
                for xx in range(box[0],box[2]):
                    if not(x<=xx<x+w and y<=yy<y+h):need(im.getpixel((xx,yy))[3]==0,'Foreign ink')
            checks.append(dict(codepoint=g['codepoint'],source_RGBA_sha256=sha(t.tobytes()),decoded_RGBA_sha256=sha(decoded.tobytes()),max_alpha_error=err,binary_mask_exact=True,support=box))
            tiles.append((f,g['codepoint'],t,decoded))
        for c in range(65536):
            try:got=lookup(final,c)
            except ValueError:got=None
            need(got==m.get(c),'Full uint16 exact lookup')
        for c in codes:lookup(final,c)
        hdr=bytearray(oldabc[:28]);struct.pack_into('<H',hdr,22,max(m));struct.pack_into('<I',hdr,24,len(final));abc=bytes(hdr)+b''.join(final)
        need(records(abc)==final and abc[:22]==oldabc[:22],'ABC serialization')
        ns=(base/f'fe_font_{f}.native_texture.bin').read_bytes();need(native(ns,f)==src,'Native source')
        nt=ns[:116]+pix+ns[-12:];need(native(nt,f)==pix,'Native final')
        fp={f'fe_font_{f}.abc':exact_plan(oldabc,abc,'Count/max header and sorted new records only'), 'atlas.bc3':exact_plan(src,pix,'Disjoint new cell BC3 rows'),f'fe_font_{f}.native_texture.bin':exact_plan(ns,nt,'Native BC3 payload only')}
        for name,source,target in [(f'fe_font_{f}.abc',oldabc,abc),('atlas.bc3',src,pix),(f'fe_font_{f}.native_texture.bin',ns,nt)]:audit_plan(source,target,fp[name])
        owned=bytearray(len(src))
        for z in ws:owned[z['offset']:z['offset']+z['length']]=b'\1'*z['length']
        need(all(a==b or owned[i] for i,(a,b) in enumerate(zip(src,pix))),'Noncell BC3 mutation')
        _,fr,ff=allocate(dict(p,prior_slots=[g['slot'] for g in gm+newmap],delta=0),final)
        meta=dict(new_slots=slots,reserved_guards=reserved,bc3_rows=[{k:v for k,v in z.items() if k!='data'}|{'final_hex':z['data'].hex()} for z in ws],exact_asset_plans=fp)
        plans[f]=meta
        out={f'fe_font_{f}.abc':abc,'atlas.bc3':pix,f'fe_font_{f}.native_texture.bin':nt,'glyph_map.json':js(gm+newmap),'new_source_rasters.rgba':b''.join(t.tobytes() for t in rasters),'inherited_sampling_preservation.json':js(pres),'raster_checks.json':js(checks)}
        summary[f]=dict(inherited_records=len(old),total_records=len(final),new_codepoints=codes,new_slots=slots,remaining_safe=ff,future_guards=[g['slot'] for g in fr],lookup_checks=65536,old_sampled_RGBA_exact=len(old),atlas=[512,2048],bc3_bytes=len(pix),abc_growth=len(abc)-len(oldabc),payload_hashes={n:sha(v) for n,v in out.items()})
        outputs.update({f'{f}/{n}':v for n,v in out.items()})
    chart=Image.new('RGB',(960,300),'#eeeeee');d=ImageDraw.Draw(chart)
    d.text((12,10),'007 | TWO NEW ORNATE GLYPHS ONLY | STATIC SOURCE / BC3 COMPARISON',fill='black')
    d.text((12,30),'Top: source raster. Bottom: decoded BC3. 3x nearest-neighbor. Not runtime/design approval.',fill='black')
    for i,(f,c,source,decoded) in enumerate(tiles):
        x=12+i*158;d.text((x,55),f'{f.upper()} U+{c:04X}',fill='black')
        for y,t in [(78,source),(190,decoded)]:
            mask=t.getchannel('A').resize((t.width*3,t.height*3),Image.Resampling.NEAREST);chart.paste((15,15,15),(x,y),mask)
    outputs['two_new_glyphs_STATIC_ONLY.png']=png(chart)
    report=dict(status='STATIC_UNAPPROVED_FONT_SUPPLY_ONLY',human_approval=False,runtime_verified=False,product_selected=False,release_ready=False,whole_game_coverage=False,summary=summary,font_sha256=B['font_sha256'],license='SIL OFL 1.1',dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__),limits=['Exact two requested ORNATE pairs only; working proposals remain unapproved and unselected.','No dictionary, TXD, JAM, ISO, runtime or UI work.','All old records/metrics/UV and full RGBA sample supports preserved. Original225 inherited transitively from independently accepted006.','Readability, screen fit, rendering acceptance and memory residency remain unverified.'])
    outputs['demand_metrics.json']=js(demand_metrics(outputs)); outputs['manifest.json']=js(report);guard();return outputs,plans,report

def demand_metrics(outputs):
    sys.path.insert(0,str(ROOT/'workspace/scripts'))
    import analyze_ui_font_requirements_015 as metric
    review=json.loads((ROOT/'work/remaining_source_wording_review_001/review.json').read_bytes())
    authored=json.loads((ROOT/'workspace/text/translation/remaining_source_wording_authored_001.json').read_bytes())
    styles={int(k):v for k,v in json.loads((ROOT/'work/analysis/ui_font_requirements_017.json').read_bytes())['style_evidence'].items()}
    fonts={}; before={}
    for family in ['SIMPLE','ORNATE']:
        raw=(ROOT/('work/font_delta_candidates_006/assets/'+family.lower()+'/fe_font_'+family.lower()+'.abc')).read_bytes()
        before['FONT_'+family]=metric.abc(raw)
        fonts['FONT_'+family]=metric.abc(outputs['ornate/fe_font_ornate.abc']) if family=='ORNATE' else before['FONT_'+family]
    rows=[]; missing=set()
    for a,r in zip(authored['entries'],review['entries']):
        need(a['id']==r['id'] and a['draft_text']==r['draft_text'],'Reviewed wording binding')
        profiles=None if r['styles'] is None else [metric.metrics(r['draft_text'],styles[k],fonts,{}) for k in r['styles']]
        for k in r['styles'] or []:
            if k==28:
                z=metric.metrics(r['draft_text'],styles[k],before,{})
                for row in z['rows']:missing.update(ord(c) for c in row['missing']['characters'])
        if profiles is not None:need(all(x['all_glyph_metrics_supplied'] for x in profiles),'Known route missing glyph')
        rows.append(dict(id=r['id'],draft_text=r['draft_text'],styles=r['styles'],profiles=profiles,unknown_route_actual_width=None,actual_layout_pass=False,runtime_verified=False,human_approval=False,selected_for_build=False))
    need(sorted(missing)==B['new_codepoints']['ornate'],'Demand differs from exact two-glyph scope')
    need(sum(x['styles'] is None for x in rows)==4,'Unknown route count')
    return dict(rows=rows,exact_ornate_missing_before=sorted(missing),simple_rebuilt=False,numeric_model='Inherited ABC left+advance and float32 scale, not actual screen fit.',runtime_verified=False,human_approval=False,whole_game_coverage=False)


def main():
    mode=sys.argv[1];out,plan,r=produce()
    if mode=='--plan':
        with (HERE/'write_plan.json').open('xb') as f:f.write(js(plan))
        print(json.dumps(r['summary']))
    else:
        need(json.loads((HERE/'write_plan.json').read_bytes())==plan,'Prior plan mismatch')
        if mode=='--build':
            dest=HERE/'assets';need(not dest.exists(),'Refuse existing assets');dest.mkdir()
            for n,data in out.items():
                p=dest/n;p.parent.mkdir(exist_ok=True)
                with p.open('xb') as f:f.write(data)
                need(p.read_bytes()==data,'Readback')
        elif mode=='--replay':
            need({p.relative_to(HERE/'assets').as_posix() for p in (HERE/'assets').rglob('*') if p.is_file()}==set(out),'Inventory')
            for n,data in out.items():need((HERE/'assets'/n).read_bytes()==data,'Replay mismatch '+n)
        else:raise ValueError('Unknown mode')
        print('PASS '+mode+' '+str(len(out))+' exact outputs')
if __name__=='__main__':main()
