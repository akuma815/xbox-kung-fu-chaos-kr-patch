"""Frozen catalog012 source-bound file-only diagnostics, never runtime evidence.

The sampler and per-glyph blend are inherited from the validated miniseries
CPU diagnostic. Extended tokens are bound to all ten source action records.
Geometry uses declared float32 stores. Exact x87 excess precision/GPU pixel
coverage, Wonk, native subtitle background and other screen objects are absent.
"""
from inherited_core import *
import copy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FONT='work/simple_expanded_candidate_003/assets'
AUDIT='work/analysis/ui_font_requirements_013.json'
CATALOG='workspace/text/reports/draft_worklist_012.json'
CONSUMER='work/analysis/instruction_text_consumer_002.json'
PRIOR='work/analysis/instruction_text_consumer_001.json'
PINS={
 AUDIT:'e44f440cfa30487365a8a112009b6bab02482a09140242b23686778ad769b058',
 CATALOG:'b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab',
 CONSUMER:'2cd37f841f7199b9df85dcf823d7c109ffa49b460e24b43a8f770fb214328a4c',
 PRIOR:'f429ecbfd967ec3e2a0f23bbeebcc7dedbdcd856190bde4f1659dfd57503622b',
 FONT+'/manifest.json':'c84c3e4d90e46348b8ed6bcf606ff78da340a8139fccc7b85e75af855e0ba4f8',
 'work/simple_expanded_candidate_003_independent_verify/verification_report.json':'97491e198f44d4aad9a778b3c5d43ba6ecf03d973b71a75d3968e7e6b5be11f0',
 'work/instruction_static_previews_001/render_core.py':'83d557c028793039a5a2e5ee67b0e39fc85c75cd68bc97d864fc35b56dfeabed',
}

def parse_abc(b):
    h,w,v=struct.unpack_from('<3I',b,4);n=struct.unpack_from('<I',b,24)[0]
    need((h,w,v,n)==(23,512,2048,917) and len(b)==28+24*n,'SIMPLE003 ABC shape')
    rr=[struct.unpack_from('<4f3hH',b,i) for i in range(52,len(b),24)]
    need([r[7] for r in rr]==sorted({r[7] for r in rr}),'ABC code ordering')
    return {r[7]:r for r in rr}

def load_inputs():
    guards=dict(PINS)
    c=json.loads(checked(CONSUMER,PINS[CONSUMER]));p=json.loads(checked(PRIOR,PINS[PRIOR]))
    a=json.loads(checked(AUDIT,PINS[AUDIT]));cat=json.loads(checked(CATALOG,PINS[CATALOG]))
    fm=json.loads(checked(FONT+'/manifest.json',PINS[FONT+'/manifest.json']))
    need(fm['coverage']['union_codepoints']==723 and fm['coverage']['missing_after']==0,'Font demand')
    for src in (c,p,a): guards.update(src['source_hashes'])
    guards.update(fm['source_hashes_before_and_after'])
    guards.update({FONT+'/'+k:v for k,v in fm['payload_hashes'].items()})
    for path,digest in guards.items():checked(path,digest)
    ins=c['entries'];desc=a['description_consumer_evidence']['entries']
    need(len(ins)==37 and len(desc)==110,'Exact 37/110 scope')
    byid={e['id']:e for e in cat['records']};ab={e['id']:e for e in a['entries']}
    need(len(byid)==len(ab)==573,'Frozen573 denominator')
    for e in ins+desc:
        for other in (byid[e['id']],ab[e['id']]):
            for k in ('draft_text','draft_path','draft_sha256'):need(e[k]==other[k],'Exact current join '+e['id']+' '+k)
        draft=json.loads(checked(e['draft_path'],e['draft_sha256']))
        hits=[r for r in draft['entries'] if r['id']==e['id']]
        need(len(hits)==1 and hits[0]['draft_text']==e['draft_text'],'Exact draft join')
        sr=e['source_record'];raw=bytes.fromhex(sr['raw_line_hex'])
        src=(ROOT/sr.get('source_path','extracted/jam/global_en/strings.inf')).read_bytes()
        need(src[sr['line_offset']:sr['line_offset']+len(raw)]==raw,'Source prose bytes')
    g=parse_abc(checked(FONT+'/fe_font_simple.abc',guards[FONT+'/fe_font_simple.abc']))
    require_coverage([e['draft_text'] for e in ins+desc],g)
    xbe=(ROOT/XBE).read_bytes();txd=(ROOT/TXD).read_bytes()
    # Check every embedded XBE span, including pointer targets and exact joins.
    spans=0
    def walk(o):
        nonlocal spans
        if isinstance(o,dict):
            if all(k in o for k in ('file_offset','raw_hex')):
                raw=bytes.fromhex(o['raw_hex']);off=o['file_offset']
                need(xbe[off:off+len(raw)]==raw,'Embedded XBE span drift');spans+=1
            for v in o.values():walk(v)
        elif isinstance(o,list):
            for v in o:walk(v)
    for src in (c,p,a['description_consumer_evidence']):walk(src)
    dc=a['description_consumer_evidence'];se=dict(c['style_evidence']);se['3']=dc['style_evidence']
    for e in se.values():
        raw=bytes.fromhex(e['raw_hex']);off=e['byte_offset'];need((ROOT/e['source_path']).read_bytes()[off:off+len(raw)]==raw,'Style byte binding')
    styles={i:source_style({'style_evidence':se},i) for i in (3,23,24,25,26)}
    icons={e['index']:struct.unpack('<4f3hH',xbe[e['file_offset']:e['file_offset']+24]) for e in p['action_icon_evidence']['icon_records']}
    for table in p['action_icon_evidence']['tables']:
        raw=struct.unpack('<30I',bytes.fromhex(table['raw_hex']))
        for action in p['action_icon_evidence']['actions']:
            for alt in action['alternatives']:
                if alt['table']==table['va']:need(raw[3*action['action_index']+alt['configuration_selector']]==alt['icon_index'],'Action table binding')
    bc3=txd[177296:177296+16384]
    need(sha(bc3)=='8c78eccaadbc7146ffe70046204cf7187a164b7bbd6fa759b4e63fbf54ab7a31','Icon BC3')
    atlas=Image.frombytes('RGBA',(512,2048),(ROOT/FONT/'atlas.bc3').read_bytes(),'bcn',3)
    need(atlas.tobytes()==Image.open(ROOT/FONT/'atlas_decoded.png').convert('RGBA').tobytes(),'Atlas decode')
    textures={'font':np.asarray(atlas,dtype=float),'icons':np.asarray(Image.frombytes('RGBA',(128,128),bc3,'bcn',3),dtype=float)}
    return dict(consumer=c,prior=p,audit=a,catalog=cat,instructions=ins,descriptions=desc,glyphs=g,icons=icons,textures=textures,styles=styles,guards=guards,rebound_xbe_spans=spans)

def layout(text,glyphs,icons,config,scale=1.,spacing=1.2,center=(320.,220.8),rect=(0.,-19.2,640.,460.8)):
    require_coverage([text],glyphs)
    rr=rows(text);scale=f32(scale);spacing=f32(spacing)
    rec=lambda t:item_record(t,glyphs,icons,config)
    widths=[f32(sum(rec(t)[0][4]+rec(t)[0][6] for t in row)*scale) for row in rr]
    h=23.
    for _ in rr[1:]:h=f32(h+23*spacing)
    h=f32(h*scale);gh=f32(23*scale)
    overflow=max(widths)>rect[2]-rect[0] or h>rect[3]-rect[1]
    y=f32(center[1]-h/2);items=[];stats=[]
    for i,(row,w) in enumerate(zip(rr,widths)):
        start=float(math.floor(rect[0] if overflow else center[0]-w/2));pen=start
        for t in row:
            r,kind=rec(t);pen=f32(pen+r[4]*scale);x=pen;end=f32(pen+r[6]*scale);opacity=1.
            if overflow:
                if x>rect[2]:opacity=0.
                if end>rect[2]:opacity=f32(opacity*f32(.4))
            items.append(dict(token=t,kind=kind,uv=list(r[:4]),x=x,y=y,width=f32(r[5]*scale),height=gh,advance=f32(r[6]*scale),bearing=f32(r[4]*scale),opacity=opacity,row_1based=i+1,codepoint=ord(t) if len(t)==1 else None,icon_index=config.get(t)))
            pen=end
        stats.append(dict(row_1based=i+1,text=''.join(row),blank=not row,width=w,start_x=start,y=y,pen_end=pen,metric_bbox=[start,y,start+w,y+gh]))
        y=f32(y+23*scale*spacing)
    return dict(rows=stats,items=items,width=max(widths),height=h,authored_row_count=len(rr),terminal_blank_row_preserved=not rr[-1],overflow=overflow,horizontal_alignment='LEFT' if overflow else 'CENTRE',metric_bbox=union_bbox([r['metric_bbox'] for r in stats]),metric_center=list(center),rectangle=list(rect),scale=scale,spacing=spacing,word_wrap=False,auto_shrink=False)

def compose(blocks):
    """Source 0x140700/670 offsets, then 0x140870 translation. No refit.

    Slot1 counter shares slot0 bottom and is separated horizontally by 15.
    Present slots0,2,3 stack by source heights with 15 between blocks.
    """
    need(3 in blocks and (1 not in blocks or 0 in blocks),'Invalid slot selection')
    h={s:b['geometry']['height'] for s,b in blocks.items()};w={s:b['geometry']['width'] for s,b in blocks.items()}
    stack=[s for s in (0,2,3) if s in blocks];total=f32(sum(h[s] for s in stack)+15*(len(stack)-1))
    offsets={};cursor=0.
    for s in stack:
        offsets[s]=[0.,f32(cursor+h[s]/2-total/2)];cursor=f32(cursor+h[s]+15)
    if 1 in blocks:
        offsets[0][0]=f32(-(w[1]+15)/2);offsets[1]=[f32((w[0]+15)/2),f32(h[0]-h[1]/2-total/2)]
    items=[];allrows=[];newblocks=[];row_offset=0
    for s in sorted(blocks):
        b=copy.deepcopy(blocks[s]);m=b['geometry'];dx,dy=offsets[s]
        for q in m['items']:
            q['x']=f32(q['x']+dx);q['y']=f32(q['y']+dy);q['style']=b['style'];q['row_1based']+=row_offset;q['slot']=s
            items.append(q)
        for row in m['rows']:
            row['start_x']=f32(row['start_x']+dx);row['y']=f32(row['y']+dy);row['pen_end']=f32(row['pen_end']+dx)
            row['metric_bbox']=[f32(v+(dx if i%2==0 else dy)) for i,v in enumerate(row['metric_bbox'])];row['row_1based']+=row_offset;row['slot']=s;allrows.append(row)
        m['metric_bbox']=[f32(v+(dx if i%2==0 else dy)) for i,v in enumerate(m['metric_bbox'])]
        b['slot']=s;b['offset']=offsets[s];newblocks.append(b);row_offset+=m['authored_row_count']
    bounds=union_bbox([b['geometry']['metric_bbox'] for b in newblocks])
    width=max(([w.get(0,0)+15+w[1]] if 1 in w else [w.get(0,0)])+[w[s] for s in (2,3) if s in w])
    return dict(rows=allrows,items=items,width=width,height=total,authored_row_count=row_offset,overflow=any(b['geometry']['overflow'] for b in newblocks),individual_overflow_count=sum(b['geometry']['overflow'] for b in newblocks),metric_bbox=bounds,blocks=newblocks,metric_center=[320.,220.8],word_wrap=False,auto_shrink=False,assembled_refit=False,nominal_metric_outside_screen=bounds[0]<0 or bounds[1]<0 or bounds[2]>640 or bounds[3]>480)

def label(scene,key,kind,variant,model,stats,condition):
    canvas=Image.new('RGB',(720,664),(248,248,248));d=ImageDraw.Draw(canvas)
    lines=['STATIC_NOT_RUNTIME | NOT DESIGN APPROVED',key,kind+' | '+variant,condition]
    for i,line in enumerate(lines):d.text((16,8+i*16),line,fill=(150,25,25) if i==0 else (25,25,25))
    canvas.paste(scene,(40,80));d.rectangle((39,79,680,560),outline=(150,150,150))
    lines=[f"Metric W/H {model['width']:.3f} / {model['height']:.3f}; authored rows {model['authored_row_count']}",
      'Sampled ink '+str(stats['ink_bbox_unclipped'])+' | no reflow, rewriting or shrink',
      'CPU filtering/blend/rounding approximation; Wonk and time offsets set to zero.',
      'Neutral background. Native artwork, subtitle backing, widgets and neighbors omitted.',
      '640x480 bounds are NOT whole-screen safe area or runtime proof.']
    for i,line in enumerate(lines):d.text((16,574+i*16),line,fill=(45,45,45))
    return canvas
