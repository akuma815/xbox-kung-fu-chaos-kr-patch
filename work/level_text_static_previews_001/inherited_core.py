"""File-only static diagnostic. Not a runtime renderer or design approval.

The normalized texture coordinates are multiplied by the ACTUAL texture width
and height. CPU bilinear filtering, raster coverage, blend, and rounding are
declared approximations. The source Wonk offsets are explicitly frozen to zero.
"""
from __future__ import annotations
import hashlib, io, json, math, re, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CONSUMER = 'work/analysis/instruction_text_consumer_001.json'
AUDIT = 'work/analysis/ui_font_requirements_011.json'
FONT = 'work/simple_unified_candidate_002/assets'
PINS = {
    CONSUMER: 'f429ecbfd967ec3e2a0f23bbeebcc7dedbdcd856190bde4f1659dfd57503622b',
    AUDIT: '26592c5066e6a3dfc1860c24d1762bdec52852cee2e743e3b761a04a58eb34cf',
    FONT+'/manifest.json': '5ef4ea8a50081d346d6587c8a90768eb70442e8fab5fc1d1519fe3d6e60b8fcd',
    FONT+'/fe_font_simple.abc': '3f80b9bafdf44452df667bb342f89a6c54f62542aa83451c169f5aec3333e105',
    FONT+'/atlas.bc3': '66c2a9b9a19ade1fd63fbeabe1394a9fa1367e7a0b14e77887358dbca8dd1d8a',
    'work/simple_unified_candidate_002/independent_verification.json': '58da49545c1d16bbba74a9935421df6c87312dd8b1f56dca24d12b81a0bc7d47',
    'work/simple_unified_candidate_002_independent_verify/verification_report.json': '1c7dd3c8199225ea0700a1490cab98e2b254b9eed773459f7aaf56a186d6c99e',
    'work/simple_unified_candidate_002_independent_verify/manifest.json': 'b0fbab67969f77e7882e375ffc50d14b955affa2814e4b32fc81c0f2e5921a7c',
}
TXD = 'extracted/jam/global_en/global_en.txd'
XBE = 'extracted/disc/default.xbe'
ACTIONS = {'a':2, 'j':5, 'g':7, 's':4}
SIZE = (640,480)
CENTER = (320.0,220.8)
RECT = (0.0,-19.2,640.0,460.8)
METRIC_H = 23

def need(ok, why):
    if not ok: raise ValueError(why)

def sha(data): return hashlib.sha256(data).hexdigest()
def js(data): return (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def f32(v): return struct.unpack('<f',struct.pack('<f',v))[0]
def png(image):
    b=io.BytesIO();image.save(b,format='PNG');return b.getvalue()

def checked(path, digest):
    b=(ROOT/path).read_bytes();need(sha(b)==digest,'Source identity mismatch: '+path);return b

def parse_abc(b):
    need(len(b)>=28, 'Truncated ABC')
    h,w,v=struct.unpack_from('<3I',b,4)
    n=struct.unpack_from('<I',b,24)[0]
    need((h,w,v)==(23,512,1024) and len(b)==28+24*n,'ABC geometry or count')
    records=[struct.unpack_from('<4f3hH',b,28+24*i) for i in range(n)]
    codes=[r[7] for r in records[1:]]
    need(codes==sorted(set(codes)),'ABC code order/duplicate')
    return {r[7]:r for r in records[1:]}

def tokens(text):
    result=[];i=0
    while i<len(text):
        c=text[i]
        if c=='\n': i+=1;continue # physical LF is skipped by the traced loops
        if c=='\\':
            need(i+1<len(text) and text[i+1] in 'nhfar sjtgbx'.replace(' ',''),'Unsupported control in pinned scope')
            result.append(text[i:i+2]);i+=2
        else:
            need(0x20<=ord(c)<=0xffff and not 0xd800<=ord(c)<=0xdfff,'Unsupported character')
            result.append(c);i+=1
    return result

def rows(text):
    result=[[]]
    for t in tokens(text):
        if t=='\\n': result.append([])
        else: result[-1].append(t)
    return result

def require_coverage(texts,glyphs):
    demanded={ord(t) for text in texts for t in tokens(text) if len(t)==1}
    missing=sorted(demanded-set(glyphs))
    need(not missing,'Missing glyphs (fallback forbidden): '+','.join('U+%04X'%c for c in missing))
    return demanded

def config_variants(text, consumer):
    action_tokens=sorted({t for t in tokens(text) if len(t)==2 and t!='\\n'})
    actions={x['token']:x for x in consumer['action_icon_evidence']['actions']}
    groups={}
    for table in consumer['action_icon_evidence']['tables']:
        for selector in (0,1,2):
            mapping={}
            for token in action_tokens:
                matches=[a for a in actions[token]['alternatives'] if a['table']==table['va'] and a['configuration_selector']==selector]
                need(len(matches)==1,'Controller alternative missing/ambiguous')
                mapping[token]=matches[0]['icon_index']
            key=tuple(mapping.items())
            groups.setdefault(key,{'icons':mapping,'conditions':[]})['conditions'].append({'table':table['va'],'selector':selector})
    return list(groups.values())

def item_record(token,glyphs,icons,config):
    if len(token)==1:
        need(ord(token) in glyphs,'No fallback glyph allowed')
        return glyphs[ord(token)],'font'
    need(token in config,'Unresolved icon token')
    r=icons[config[token]]
    # The constructor multiplies all three signed metric words by height.
    return (*r[:4],r[4]*METRIC_H,r[5]*METRIC_H,r[6]*METRIC_H,r[7]),'icons'

def layout(text,glyphs,icons,config):
    require_coverage([text],glyphs) # Must precede every metric calculation.
    rr=rows(text)
    widths=[f32(sum(item_record(t,glyphs,icons,config)[0][4]+item_record(t,glyphs,icons,config)[0][6] for t in row)) for row in rr]
    h=float(METRIC_H)
    spacing=f32(1.2)
    for _ in rr[1:]: h=f32(h+METRIC_H*spacing)
    overflow=max(widths,default=0)>640 or h>480
    y=f32(CENTER[1]-h*.5)
    placed=[];stats=[]
    for i,(row,width) in enumerate(zip(rr,widths)):
        # 0x2088C8 sets x87 CW 0x173F (round toward negative infinity),
        # invokes FRNDINT at 0x20C2CD, then restores the prior control word.
        pen=float(math.floor(0 if overflow else CENTER[0]-width*.5))
        begin=pen;row_items=[]
        for token in row:
            r,kind=item_record(token,glyphs,icons,config)
            pen=f32(pen+r[4])
            start=pen;end=f32(pen+r[6])
            opacity=1.0
            if overflow:
                if start>RECT[2]: opacity=0.0
                if end>RECT[2]: opacity=f32(opacity*f32(.4))
            q={'token':token,'kind':kind,'uv':list(r[:4]),'x':start,'y':y,
               'width':float(r[5]),'height':float(METRIC_H),'advance':r[6],
               'bearing':r[4],'opacity':opacity,'row_1based':i+1,
               'codepoint':ord(token) if len(token)==1 else None,
               'icon_index':config.get(token)}
            row_items.append(q);placed.append(q);pen=end
        need(abs(pen-begin-width)<1e-4,'Pen vs row metric mismatch')
        stats.append({'row_1based':i+1,'text':''.join(row),'blank':not row,
                      'width':width,'start_x':begin,'y':y,'pen_end':pen,
                      'metric_bbox':[begin,y,begin+width,y+METRIC_H],
                      'nominal_horizontal_margins':[begin,640-begin-width]})
        y=f32(y+METRIC_H*spacing)
    return {'rows':stats,'items':placed,'width':max(widths,default=0),'height':h,
            'authored_row_count':len(rr),'terminal_blank_row_preserved':not rr[-1],
            'overflow':overflow,'horizontal_alignment':'LEFT' if overflow else 'CENTRE',
            'metric_bbox':[min(s['start_x'] for s in stats),stats[0]['y'],
                           max(s['start_x']+s['width'] for s in stats),stats[0]['y']+h],
            'metric_center':[CENTER[0],CENTER[1]],'word_wrap':False,'auto_shrink':False}

def source_style(consumer,index):
    b=consumer['style_evidence'][str(index)]['source_block']
    def value(name):
        m=re.search(r'\b'+name+r'\s*\(\s*([0-9.]+)f?\s*\)',b)
        need(m is not None,'Missing source template field '+name)
        return float(m.group(1))
    return {'index':index,'name':consumer['style_evidence'][str(index)]['name'],
            'text_rgba':[int(value('Text'+x)) for x in ['Red','Green','Blue','Alpha']],
            'shadow_rgba':[int(value('Shadow'+x)) for x in ['Red','Green','Blue','Alpha']],
            'scale':value('FontScale'),'spacing':f32(value('LineSpacing')),
            'v_offset':value('VOffset'),'source_wonk':True,'preview_wonk_offsets':[0,0]}

def sample_quad(atlas,uv,x,y,w,h):
    """Return destination bbox and straight RGBA samples at pixel centres.

    Bilinear texel centres are at k+.5; clamp coordinates, not UV endpoints.
    No glyph cell crop or atlas endpoint-size normalization is used.
    """
    need(w>0 and h>0,'Nonpositive quad')
    need(all(math.isfinite(v) and 0<=v<=1 for v in uv),'Invalid UV')
    l=math.ceil(x-.5);t=math.ceil(y-.5);r=math.ceil(x+w-.5);b=math.ceil(y+h-.5)
    # A positive subpixel glyph quad (notably scaled space) can cover no
    # pixel centre. Preserve the glyph/metrics; return an empty sample area.
    need(r>=l and b>=t and r-l<10000 and b-t<10000,'Unsafe quad bounds')
    height,width=atlas.shape[:2]
    xx=width*(uv[0]+(uv[2]-uv[0])*((np.arange(l,r)+.5-x)/w))-.5
    yy=height*(uv[1]+(uv[3]-uv[1])*((np.arange(t,b)+.5-y)/h))-.5
    ix=np.floor(xx).astype(int);iy=np.floor(yy).astype(int)
    fx=xx-ix;fy=yy-iy
    out=np.zeros((b-t,r-l,4),np.float64)
    for dy,wy in [(0,1-fy),(1,fy)]:
        for dx,wx in [(0,1-fx),(1,fx)]:
            values=atlas[np.clip(iy+dy,0,height-1)[:,None],np.clip(ix+dx,0,width-1)[None,:]]
            out+=values*wy[:,None,None]*wx[None,:,None]
    return (l,t,r,b),out

def union_bbox(boxes):
    boxes=[b for b in boxes if b is not None]
    return [min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)] if boxes else None

def mask_bbox(mask,offset):
    yy,xx=np.nonzero(mask)
    return [int(xx.min()+offset[0]),int(yy.min()+offset[1]),int(xx.max()+1+offset[0]),int(yy.max()+1+offset[1])] if len(xx) else None

def render_scene(model,style,textures,shadow_offset=(1.5,1.5)):
    bg=232 if style['index']==23 else 56
    rgb=np.full((480,640,3),bg,dtype=np.float64)
    ink=np.zeros((480,640),dtype=np.float64)
    pixel_boxes=[];row_boxes={i+1:[] for i in range(model['authored_row_count'])}
    for item in model['items']:
        # Source draw order is shadow then text for each glyph, not two global
        # passes. Icons share that pair of quads; color policy is source-bound.
        for layer,dx,dy in [('shadow',*shadow_offset),('text',0,0)]:
            item_style=item.get('style',style)
            color=([0,0,0,255] if layer=='shadow' else [255,255,255,255]) if item['kind']=='icons' else item_style[layer+'_rgba']
            box,sample=sample_quad(textures[item['kind']],item['uv'],item['x']+dx,item['y']+dy,item['width'],item['height'])
            mod=sample*np.array(color,dtype=np.float64)[None,None,:]/255.0
            mod[:,:,3]*=item['opacity']
            # Quantize decoded/filter/modulation output once, then source-over.
            mod=np.clip(np.rint(mod),0,255)
            a=mod[:,:,3]/255.0
            pb=mask_bbox(a>0,box[:2]);pixel_boxes.append(pb);row_boxes[item['row_1based']].append(pb)
            l,t,r,b=box;cl,ct,cr,cb=max(0,l),max(0,t),min(640,r),min(480,b)
            if cl>=cr or ct>=cb: continue
            s=mod[ct-t:cb-t,cl-l:cr-l,:];aa=s[:,:,3:4]/255.0
            rgb[ct:cb,cl:cr]=s[:,:,:3]*aa+rgb[ct:cb,cl:cr]*(1-aa)
            ink[ct:cb,cl:cr]=aa[:,:,0]+ink[ct:cb,cl:cr]*(1-aa[:,:,0])
    bounds=union_bbox(pixel_boxes)
    stats={'ink_bbox_unclipped':bounds,'ink_bbox_visible':mask_bbox(ink>0,(0,0)),
           'ink_pixel_count_visible':int(np.count_nonzero(ink)),
           'ink_margins_to_nominal_screen':[bounds[0],bounds[1],640-bounds[2],480-bounds[3]],
           'ink_within_nominal_screen':bounds[0]>=0 and bounds[1]>=0 and bounds[2]<=640 and bounds[3]<=480,
           'row_ink_bboxes':{str(k):union_bbox(v) for k,v in row_boxes.items()},
           'neutral_background_rgb':[bg,bg,bg]}
    return Image.fromarray(np.clip(np.rint(rgb),0,255).astype(np.uint8)),stats

def label_scene(scene,key,style,variant,model,stats):
    canvas=Image.new('RGB',(672,620),(248,248,248));d=ImageDraw.Draw(canvas)
    lines=[('STATIC_NOT_RUNTIME | NOT DESIGN APPROVED',(150,30,30)),
           (key+' | '+('initial23' if style['index']==23 else 'pause26')+' | '+variant,(20,20,20)),
           ('640x480 nominal image below | neutral background | Wonk omitted',(70,70,70))]
    for i,(line,color) in enumerate(lines):d.text((16,8+i*17),line,fill=color)
    canvas.paste(scene,(16,64))
    d.rectangle((15,63,656,544),outline=(150,150,150))
    footer=[f"Metric {model['width']:.1f} x {model['height']:.2f}; authored rows {model['authored_row_count']}; no wrap/shrink",
            'Ink bbox '+str(stats['ink_bbox_unclipped'])+'; margins L/T/R/B '+str(stats['ink_margins_to_nominal_screen']),
            'CPU filter/blend/rounding approximation. Controller configuration not asserted.',
            'No actual background, title, LOAD, animation, overscan or overlap proof.']
    for i,line in enumerate(footer):d.text((16,552+i*15),line,fill=(50,50,50))
    return canvas
