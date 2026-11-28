"""Reproducible, file-only instruction preview builder.

Run: python -B build_previews.py
Then: python -B build_previews.py --check-existing
All writes are confined to this NEW work directory. Source assets stay local.
"""
import argparse, html, platform, sys
import PIL
from render_core import *

def load_inputs():
    guards=dict(PINS)
    for p,h in guards.items(): checked(p,h)
    consumer=json.loads(checked(CONSUMER,PINS[CONSUMER]))
    audit=json.loads(checked(AUDIT,PINS[AUDIT]))
    font_manifest=json.loads(checked(FONT+'/manifest.json',PINS[FONT+'/manifest.json']))
    guards.update(consumer['source_hashes'])
    guards.update(font_manifest['source_hashes_before_and_after'])
    for p,h in font_manifest['payload_hashes'].items():guards[FONT+'/'+p]=h
    for p,h in guards.items():checked(p,h)
    entries=[e for e in consumer['entries'] if e['role']=='instruction']
    need(len(entries)==27 and len({e['id'] for e in entries})==27,'Instruction denominator')
    audit_by_id={e['id']:e for e in audit['entries']}
    need(len(audit_by_id)==426,'Audit011 denominator drift')
    for e in entries:
        a=audit_by_id[e['id']]
        need(a['draft_text']==e['draft_text'] and a['draft_path']==e['draft_path'] and a['draft_sha256']==e['draft_sha256'],'Audit011 exact current prose join')
        draft=json.loads(checked(e['draft_path'],e['draft_sha256']))
        hits=[r for r in draft['entries'] if r['id']==e['id']]
        need(len(hits)==1 and hits[0]['draft_text']==e['draft_text'],'Consumer/draft exact join')
        need(sha(e['draft_text'].encode('utf-16le'))==e['draft_utf16le_sha256'],'Exact UTF16 text guard')
        need(not e['human_approved'] and not e['selected_for_build'] and not e['runtime_verified'],'Scope approval drift')
    need(font_manifest['coverage']['total_records']==878 and font_manifest['coverage']['missing_after']==0,'Font candidate incomplete')
    glyphs=parse_abc(checked(FONT+'/fe_font_simple.abc',PINS[FONT+'/fe_font_simple.abc']))
    demanded=require_coverage([e['draft_text'] for e in entries],glyphs)
    atlas=Image.frombytes('RGBA',(512,1024),checked(FONT+'/atlas.bc3',PINS[FONT+'/atlas.bc3']),'bcn',3)
    need(atlas.tobytes()==Image.open(ROOT/FONT/'atlas_decoded.png').convert('RGBA').tobytes(),'Decoded atlas disagreement')
    xbe=checked(XBE,guards[XBE]);txd=checked(TXD,guards[TXD])
    # Rebind ALL bounded disassembly and source style blocks, not prose summaries.
    for e in consumer['bounded_disassembly']+consumer['constants']:
        b=xbe[e['file_offset']:e['file_offset']+e['size_bytes']]
        need(b.hex()==e['raw_hex'] and sha(b)==e['sha256'],'Consumer byte evidence drift '+e['id'])
    for idx in (23,26):
        st=consumer['style_evidence'][str(idx)];b=bytes.fromhex(st['raw_hex'])
        source=(ROOT/st['source_path']).read_bytes()
        need(source[st['byte_offset']:st['byte_offset']+len(b)]==b,'Style template byte guard')
    icons={}
    for e in consumer['action_icon_evidence']['icon_records']:
        b=xbe[e['file_offset']:e['file_offset']+24]
        need(b.hex()==e['raw_hex'] and sha(b)==e['sha256'],'Icon record source drift')
        icons[e['index']]=struct.unpack('<4f3hH',b)
    for e in consumer['action_icon_evidence']['tables']:
        b=xbe[e['file_offset']:e['file_offset']+e['size_bytes']]
        need(b.hex()==e['raw_hex'] and sha(b)==e['sha256'],'Controller map source drift')
        raw=struct.unpack('<30I',b)
        for action in consumer['action_icon_evidence']['actions']:
            for a in action['alternatives']:
                if a['table']==e['va']:
                    need(raw[action['action_index']*3+a['configuration_selector']]==a['icon_index'],'Map/action binding')
    native=txd[177180:177180+16512];bc3=txd[177296:177296+16384]
    need(sha(native)=='a2ac7b2ee4db419068a752364658d3491d3af7dfb848a38f68942ae120cc1f72','Icon native identity')
    need(sha(bc3)=='8c78eccaadbc7146ffe70046204cf7187a164b7bbd6fa759b4e63fbf54ab7a31','Icon BC3 identity')
    need(native[32:64].split(b'\0')[0]==b'fe_actionbuttons','Icon texture identity')
    need(struct.unpack_from('<HH',native,104)==(128,128),'Icon texture geometry')
    need(native[116:-12]==bc3,'Icon payload slice')
    u=lambda p:struct.unpack_from('<I',xbe,p)[0]
    sections=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
    def read_va(v,n):
        ss=[s for s in sections if s[1]<=v and v+n<=s[1]+s[4]]
        need(len(ss)==1,'XBE backed address range');s=ss[0];o=s[3]+v-s[1];return xbe[o:o+n],o
    name,off=read_va(0x2e4aa0,17)
    need(name==b'fe_actionbuttons\0','Constructor texture-name source')
    constructor,coff=read_va(0x136d31,8)
    need(constructor==bytes.fromhex('c7442450a04a2e00'),'Text constructor action texture assignment')
    icon_image=Image.frombytes('RGBA',(128,128),bc3,'bcn',3)
    styles=[source_style(consumer,i) for i in (23,26)]
    for st in styles:need(st['scale']==1 and st['spacing']==f32(1.2) and st['v_offset']==0,'Style layout drift')
    return consumer,entries,glyphs,icons,{'font':np.asarray(atlas,dtype=np.float64),'icons':np.asarray(icon_image,dtype=np.float64)},styles,guards,demanded

def icon_chart(consumer,icons,textures):
    indices=sorted({a['icon_index'] for action in consumer['action_icon_evidence']['actions'] if action['token'] in ['\\a','\\j','\\g','\\s'] for a in action['alternatives']})
    canvas=Image.new('RGB',(1000,310),(248,248,248));d=ImageDraw.Draw(canvas)
    d.text((16,10),'STATIC_NOT_RUNTIME | NOT DESIGN APPROVED | icon alternatives',fill=(150,30,30))
    d.text((16,28),'Exact source UVs; actual 128*U / 128*V. Active configuration unknown.',fill=(50,50,50))
    evidence=[]
    for i,index in enumerate(indices):
        r=icons[index];w=r[5]*23
        box,sample=sample_quad(textures['icons'],r[:4],0,0,w,23)
        raw=Image.fromarray(np.rint(sample).astype(np.uint8),'RGBA')
        x=22+i*136;y=62
        backdrop=Image.new('RGB',raw.size,(100,100,100));backdrop.paste(raw,(0,0),raw.getchannel('A'))
        canvas.paste(backdrop.resize((w*2,46),Image.Resampling.NEAREST),(x,y))
        d.text((x,y+54),f'index {index}',fill=(20,20,20));d.text((x,y+70),f'advance {r[4]*23+r[6]*23}',fill=(20,20,20))
        evidence.append({'icon_index':index,'uv':list(r[:4]),'scaled_metrics':[r[j]*23 for j in (4,5,6)],'cpu_sample_rgba_sha256':sha(raw.tobytes())})
    for i,line in enumerate(['a -> index 2; j -> index 0 (one image each)',
                             'g -> indices 1 or 7 (two different images, both advance 23)',
                             's -> indices 9, 10 or 5 (three images, advance 46, 46 or 23)',
                             'All 2 table branches x selectors 0..2 are enumerated per text.',
                             'Construction baseline: white foreground / black shadow; later color reset unproven.']):
        d.text((16,167+i*19),line,fill=(50,50,50))
    return canvas,evidence

def build():
    consumer,entries,glyphs,icons,textures,styles,guards,demanded=load_inputs()
    output={};models=[];previews=[];base_images={23:[],26:[]}
    for entry in entries:
        key=entry['id'].split('IDS_INSTRUCT_VAR_')[1]
        variants=config_variants(entry['draft_text'],consumer)
        for number,variant in enumerate(variants,1):
            name='alt%02d'%number
            model=layout(entry['draft_text'],glyphs,icons,variant['icons'])
            model_id=key+'_'+name
            models.append({'model_id':model_id,'id':entry['id'],'wording_id':entry['wording_id'],
                           'draft_path':entry['draft_path'],'draft_sha256':entry['draft_sha256'],
                           'text_utf16le_sha256':entry['draft_utf16le_sha256'],
                           'configuration_alternative':variant,'geometry':model})
            for style in styles:
                scene,stats=render_scene(model,style,textures)
                labeled=label_scene(scene,key,style,name,model,stats)
                filename='previews/'+key+('_initial23_' if style['index']==23 else '_pause26_')+name+'_STATIC_NOT_RUNTIME.png'
                output[filename]=png(labeled)
                previews.append({'path':filename,'model_id':model_id,'id':entry['id'],'style':style['index'],
                                 'variant':name,'configuration_alternative':variant,
                                 'nominal_image_rectangle_in_labeled_png':[16,64,656,544],
                                 'nominal_scene_rgb_sha256':sha(scene.tobytes()),'metrics':{k:v for k,v in model.items() if k not in ['items','rows']},
                                 'pixels':stats})
                if number==1:base_images[style['index']].append((key,labeled))
    # Contact sheets are navigation only. Original PNGs remain full scale.
    for style in styles:
        images=base_images[style['index']]
        for page in range(3):
            sheet=Image.new('RGB',(1008,978),(248,248,248));d=ImageDraw.Draw(sheet)
            d.text((16,8),'STATIC_NOT_RUNTIME | NOT DESIGN APPROVED | '+style['name'],fill=(150,30,30))
            d.text((16,25),'Page %d/3 | 50%% navigation thumbnails | alt01 only; full-size alternatives in gallery'%(page+1),fill=(40,40,40))
            for j,(key,img) in enumerate(images[page*9:(page+1)*9]):
                sheet.paste(img.resize((336,310),Image.Resampling.LANCZOS),((j%3)*336,48+(j//3)*310))
            output[f'contact_sheets/style{style["index"]}_page{page+1}_STATIC_NOT_RUNTIME.png']=png(sheet)
    chart,icon_evidence=icon_chart(consumer,icons,textures)
    output['icon_alternatives_STATIC_NOT_RUNTIME.png']=png(chart)
    fixtures=[]
    for label,text in [('HORIZONTAL_OVERFLOW','가'*38),('VERTICAL_OVERFLOW','\\n'.join(['가']*20))]:
        model=layout(text,glyphs,icons,{})
        scene,stats=render_scene(model,styles[1],textures)
        path='fixtures/SYNTHETIC_'+label+'_STATIC_NOT_RUNTIME.png'
        output[path]=png(label_scene(scene,'SYNTHETIC_'+label,styles[1],'TEST_ONLY',model,stats))
        fixtures.append({'id':label,'text':text,'excluded_from_27_instruction_scope':True,
                         'path':path,'geometry':model,'pixels':stats})
    output['fixtures/overflow_fixtures.json']=js(fixtures)
    output['models.json']=js(models)
    output['measurements.json']=js(previews)
    output['icon_sampling.json']=js({'records':icon_evidence,'source_tables':consumer['action_icon_evidence']['tables'],
                                     'active_configuration':None,'upstream_selector_domain_proven':False})
    maximum_width=max(x['geometry']['width'] for x in models)
    maximum_height=max(x['geometry']['height'] for x in models)
    summary={'instructions':27,'styles':[23,26],'distinct_geometry_icon_alternatives':len(models),
             'labeled_previews':len(previews),'missing_glyphs':0,'ordinary_codepoints':len(demanded),
             'max_measured_width':maximum_width,'max_measured_height':maximum_height,
             'metric_overflow_count':sum(x['geometry']['overflow'] for x in models),
             'pixel_ink_outside_nominal_screen_count':sum(not p['pixels']['ink_within_nominal_screen'] for p in previews),
             'minimum_ink_margins_LTRB':[min(p['pixels']['ink_margins_to_nominal_screen'][i] for p in previews) for i in range(4)],
             'terminal_blank_rows_preserved':[e['id'] for e in entries if e['draft_text'].endswith('\\n')],
             'width_maxima':[x['model_id'] for x in models if x['geometry']['width']==maximum_width],
             'height_maxima':[x['model_id'] for x in models if x['geometry']['height']==maximum_height]}
    limits=[
        'STATIC_NOT_RUNTIME. Not design approved, not selected for game build, not distribution eligible.',
        'Exactly 27 current miniseries instructions, both initial23/pause26 styles. Excludes 27 locks, 37 ordinary NC instructions and new 4 reference/combo corrections.',
        'All authored rows and literal controls are preserved. No shortening, reflow, automatic wrapping or shrinking.',
        'Source colors, scale1, spacingfloat32(1.2), VOffset0, glyph metrics, exact UVs, and (+1.5,+1.5) shadow offset are used.',
        'Bilinear CPU sample positions use W*U and H*V with texel-centre -.5, never W-1/H-1 cropping. Filtering, pixel coverage, color/blend quantization, and rounding are CPU approximations.',
        'Source Wonk=true is explicitly frozen to zero offsets. Animated rest position, not an observed runtime frame.',
        'Icon construction baseline uses fixed white foreground / black shadow. Later global color-reset calls may recolor icons; lifecycle is not exhausted.',
        'Alternatives enumerate the two traced controller tables and selectors0..2. Identical geometry/pixels are grouped with every condition retained. No active controller configuration or upstream domain is asserted.',
        'Metric and sampled ink bounds are against a nominal640x480 viewport and declared rest rectangle only. No actual background, title, LOAD, subtitle, animation, safe area, overscan or whole-screen overlap result.',
        'Neutral gray backgrounds are diagnostic only. Local source-derived images must not be distributed without rights review.',
    ]
    output['summary.json']=js({'status':'STATIC_DIAGNOSTIC_NOT_APPROVED','summary':summary,'styles':styles,'limits':limits})
    report=['STATIC_NOT_RUNTIME / NOT DESIGN APPROVED','',json.dumps(summary,ensure_ascii=False,indent=2),'',*limits,'',
            'Reproduce: python -B build_previews.py --check-existing','Contract tests: python -B test_contracts.py',
            'Final independent review is supplied separately under review/. No runtime verification is claimed.']
    output['report.txt']=('\n'.join(report)+'\n').encode('utf-8')
    page=['<!doctype html><meta charset="utf-8"><title>Instruction static diagnostics</title>',
          '<style>body{font:16px system-ui;background:#eee;color:#222;max-width:1450px;margin:24px auto}h1{font-size:24px}.grid{display:flex;flex-wrap:wrap;gap:12px}.item{width:672px}img{max-width:100%}p{max-width:1000px}.warn{color:#922}small{display:block}</style>',
          '<h1 class="warn">STATIC_NOT_RUNTIME · NOT DESIGN APPROVED</h1>',
          '<p>27 current miniseries instructions. Initial23 and pause26 styles, source glyph metrics, authored rows, source-bound controller alternatives. Neutral diagnostic backgrounds only. Full-size images below.</p>',
          '<p>No runtime, loading, actual background, title, LOAD, overscan, safe-area or whole-screen overlap proof. CPU filtering/blending/rounding approximation; Wonk omitted.</p>',
          '<p><a href="report.txt">Report</a> · <a href="summary.json">Summary</a> · <a href="measurements.json">Measurements</a> · <a href="models.json">Exact geometry and conditions</a></p>',
          '<p><img src="icon_alternatives_STATIC_NOT_RUNTIME.png" alt="Static source icon alternatives"></p>']
    for e in entries:
        page.append('<h2>'+html.escape(e['id'])+'</h2><div class="grid">')
        for p in [p for p in previews if p['id']==e['id']]:
            conditions=', '.join(c['table']+'/'+str(c['selector']) for c in p['configuration_alternative']['conditions'])
            page.append('<div class="item"><a href="'+p['path']+'"><img src="'+p['path']+'" alt="'+html.escape(p['model_id'])+'"></a><small>Conditional alternatives: '+conditions+'. Active configuration unknown.</small></div>')
        page.append('</div>')
    output['gallery.html']=('\n'.join(page)+'\n').encode('utf-8')
    for p,h in guards.items():checked(p,h)
    code_hashes={f:sha((HERE/f).read_bytes()) for f in ['render_core.py','build_previews.py','test_contracts.py']}
    manifest={'schema_version':1,'preview_id':'instruction_static_previews_001','status':'STATIC_DIAGNOSTIC_NOT_APPROVED',
              'runtime_verified':False,'human_approved':False,'selected_for_game_build':False,'distribution_eligible':False,
              'summary':summary,'source_hashes_before_and_after':guards,'font_manifest':PINS[FONT+'/manifest.json'],
              'consumer_sha256':PINS[CONSUMER],'audit011_sha256':PINS[AUDIT],
              'source_code_hashes':code_hashes,'source_input_count':len(guards),
              'dependencies':{'python':platform.python_version(),'pillow':PIL.__version__,'numpy':np.__version__},
              'limits':limits,'payload_hashes':{p:sha(b) for p,b in output.items()},
              'expected_outputs':sorted(list(output)+['manifest.json'])}
    output['manifest.json']=js(manifest)
    return output

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check-existing',action='store_true');args=parser.parse_args()
    output=build()
    for name,b in output.items():
        path=HERE/name
        need(path.resolve().is_relative_to(HERE.resolve()),'Write escapes new directory')
        if args.check_existing:need(path.is_file() and path.read_bytes()==b,'Nonreproducible output '+name)
        else:
            need(not path.exists(),'Refuse to overwrite output '+name+'; use --check-existing')
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
    print(('Verified' if args.check_existing else 'Created'),len(output),'deterministic outputs')
    print(output['summary.json'].decode('utf-8'))

if __name__=='__main__':main()
