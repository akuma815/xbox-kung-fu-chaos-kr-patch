"""python -B build_previews.py [--check-existing]. No overwrites by default."""
import argparse,html,platform
import PIL
from render_core import *

LIMITS=[
 'STATIC_NOT_RUNTIME. CPU diagnostic only; not design approved, selected for game build, or distribution eligible.',
 'Exactly catalog012 frozen573: 37 ordinary/NC instructions and 110 descriptions/locks. Excludes pending95/668, new12 short routes and Korean combat16.',
 'All authored spaces, explicit rows, blank rows and action tokens are retained. No reflow, rewriting, auto-wrap, shrink or glyph substitution.',
 'SIMPLE003 provides all723 codepoints demanded by its broader font scope; this preview is not a whole573 or whole-game rendering claim.',
 'Subtitle style3 uses SIMPLE scale0.8, one authored row, at selection-screen Y0.82. Its 640x200 rectangle extends below the screen; no safe-area claim follows.',
 'Instruction initial styles25/25/24/23, pause26. Mode1 is level-only; mode3 closing is header+level with no number/combat; ordinary full composition has source15-unit gaps.',
 'Generic rounds/combat are exact SOURCE EN in this frozen scenario. Displayed numeric counters are explicit conditional examples, not observed values.',
 'Conditional source dispatches do not establish accepted runtime states, active controller configurations, resource residency or whole-screen overlap safety.',
 'Hypothetical mode0 closing-level/combat cross-products are segregated as UNVALIDATED CROSS-PRODUCT. They are not reachable scene evidence and are never attributed to mode3 closing.',
 'CPU bilinear sampling uses actual512*U,2048*V and128*U,128*V, with texel center -0.5. Filtering, coverage, quantization and blending are approximations.',
 'Float32 style/geometry stores and floor row starts are modeled. Exact x87 excess precision and GPU rasterization are not simulated. +1.5/+1.5 shadows are retained.',
 'Wonk/time offsets are frozen to zero. Native background/artwork/widgets/subtitle backing are omitted. Neutral backgrounds only; no UI, emulator or game process activity.',
 'Icon construction baseline is white foreground/black shadow. Later lifecycle color writers are not exhausted. Every distinct mapping from two source tables and selectors0..2 is shown.',
 'Source-derived assets remain local. No source/canonical/prose/game asset or ISO was changed by this preview build.',
]

def build():
    d=load_inputs();g,icons,tex=d['glyphs'],d['icons'],d['textures'];styles=d['styles'];c=d['consumer'];p=d['prior']
    out={};models=[];previews=[];images={};ins=d['instructions'];desc=d['descriptions']
    def record(mid,e,text,model,kind,variant,condition,style,scope=True,extra=None):
        scene,stats=render_scene(model,style,tex)
        filename=kind+'/'+mid+'_STATIC_NOT_RUNTIME.png'
        out[filename]=png(label(scene,mid,kind,variant,model,stats,condition))
        image_label=Image.open(io.BytesIO(out[filename])).convert('RGB');images[mid]=image_label
        data={'model_id':mid,'id':e['id'],'text':text,'utf16le_sha256':sha(text.encode('utf-16le')),'kind':kind,'variant':variant,'condition':condition,'in_147_individual_scope':scope,'source_entry':e,'geometry':model}
        if extra:data.update(extra)
        models.append(data)
        previews.append({'model_id':mid,'id':e['id'],'kind':kind,'path':filename,'nominal_image_rectangle_in_labeled_png':[40,80,680,560],'nominal_scene_rgb_sha256':sha(scene.tobytes()),'pixels':stats,'width':model['width'],'height':model['height'],'authored_rows':model['authored_row_count'],'metric_overflow':model['overflow'],'metric_bbox':model['metric_bbox'],'condition':condition,'in_147_individual_scope':scope})
        return mid
    for e in ins:
        key=e['id'].split(':')[1];vv=config_variants(e['draft_text'],p)
        for vi,v in enumerate(vv,1):
            m=layout(e['draft_text'],g,icons,v['icons'])
            for si in (23,26):
                condition='Isolated level slot; conditional source joins. Not an assembled screen.'
                if all(j['table']=='ninja_instruction' for j in e['exact_pointer_consumers']):condition='Mode1 level-only dispatch, conditional accepted state; no header/combat.'
                record(key+f'_style{si}_alt{vi:02}',e,e['draft_text'],m,'instructions',f'alt{vi:02}',condition,styles[si],extra={'controller_conditions':v})
    cy=f32(480*f32(.82));rect=(0.,f32(cy-100),640.,f32(cy+100))
    for e in desc:
        m=layout(e['draft_text'],g,icons,{},scale=.8,spacing=1.,center=(320.,cy),rect=rect)
        need(m['authored_row_count']==1,'Description one-row contract')
        record(e['id'].split(':')[1]+'_style3',e,e['draft_text'],m,'subtitles','source-bound','Conditional SUBTITLE selection at y0.82; native backing is omitted.',styles[3])
    source={e['id']:e for e in c['round_source_records']+c['combat_source_records']}
    ib={e['id'].split(':')[1]:e for e in ins}
    specs=[]
    # All six closing records: source branch explicitly excludes number/combat.
    for e in ins:
        if e['id'].endswith('_CS'):
            specs.append(dict(name='mode3_closing_'+e['id'].split('_LEVEL_')[1],level=e,mode=3,header='IDS_ROUND_CHAMP_CLOSING',combat=None,number=None,kind='compositions',condition='Source mode3 closing branch; accepted state not observed; slots0+3 only.'))
    specs.extend([
      dict(name='mode0_TITANIC_MF_score',level=ib['IDS_INSTRUCT_LEVEL_TITANIC_MF'],mode=0,header='IDS_ROUND_BATTLE',combat='IDS_INSTRUCT_COMBAT_SCORE_FREE',number='3',kind='compositions',condition='CONDITIONAL example: mode0, level[9], combat[0], counter3. State unproven.'),
      dict(name='mode3_FOREST_DS_mojo',level=ib['IDS_INSTRUCT_LEVEL_FOREST_DS'],mode=3,header='IDS_ROUND_CHAMP',combat='IDS_INSTRUCT_COMBAT_MOJO_FREE',number='3',kind='compositions',condition='CONDITIONAL example: mode3 nonclosing, level[5], combat[6], counter3.'),
      dict(name='UNVALIDATED_mode0_FOREST_CS_core4',level=ib['IDS_INSTRUCT_LEVEL_FOREST_CS'],mode=0,header='IDS_ROUND_BATTLE',combat='IDS_INSTRUCT_COMBAT_MOJO_FREE',number='3',kind='unvalidated_crossproducts',condition='UNVALIDATED CROSS-PRODUCT; NOT MODE3 CLOSING; not a reachable scene claim.'),
      dict(name='UNVALIDATED_mode0_FOREST_CS_advanced9',level=ib['IDS_INSTRUCT_LEVEL_FOREST_CS'],mode=0,header='IDS_ROUND_BATTLE',combat='IDS_INSTRUCT_COMBAT_TAUNT_TRAIN',number='3',kind='unvalidated_crossproducts',condition='UNVALIDATED CROSS-PRODUCT; NOT MODE3 CLOSING; synthetic overflow fixture.'),
    ])
    for sp in specs:
        texts={3:sp['level']['draft_text'],0:source['global_en:'+sp['header']]['source_record']['raw_value']}
        origins={3:sp['level']['id'],0:'global_en:'+sp['header']}
        if sp['number'] is not None:texts[1]=sp['number'];origins[1]='CONDITIONAL_NUMERIC_EXAMPLE_NOT_OBSERVED'
        if sp['combat'] is not None:texts[2]=source['global_en:'+sp['combat']]['source_record']['raw_value'];origins[2]='global_en:'+sp['combat']
        combined='\\n'.join(texts[s] for s in sorted(texts))
        for vi,v in enumerate(config_variants(combined,p),1):
            for phase in ('initial','pause'):
                blocks={s:{'text':t,'source_id':origins[s],'style':styles[26 if phase=='pause' else [25,25,24,23][s]],'geometry':layout(t,g,icons,v['icons'])} for s,t in texts.items()}
                m=compose(blocks)
                record(sp['name']+'_'+phase+f'_alt{vi:02}',sp['level'],combined,m,sp['kind'],phase+f'/alt{vi:02}',sp['condition'],styles[26 if phase=='pause' else 23],scope=False,extra={'mode':sp['mode'],'slot_texts':texts,'slot_origins':origins,'counter_value_observed':False,'runtime_reachability_proven':False,'controller_conditions':v})
    out['models.json']=js(models);out['measurements.json']=js(previews)
    # Navigation thumbnails are not the readable review images. Full PNGs above.
    for kind in ('instructions','subtitles','compositions','unvalidated_crossproducts'):
        selected=[x for x in previews if x['kind']==kind and (kind=='subtitles' or ('alt01' in x['model_id'] and ('style23' in x['model_id'] or '_initial_' in x['model_id'])))]
        for page,start in enumerate(range(0,len(selected),9),1):
            sheet=Image.new('RGB',(1080,1040),(248,248,248));dr=ImageDraw.Draw(sheet)
            dr.text((14,8),'STATIC_NOT_RUNTIME | '+kind+' | navigation thumbnails only',fill=(150,25,25))
            for j,e in enumerate(selected[start:start+9]):sheet.paste(images[e['model_id']].resize((360,332),Image.Resampling.LANCZOS),((j%3)*360,40+(j//3)*332))
            out[f'contact_sheets/{kind}_page{page:02}_STATIC_NOT_RUNTIME.png']=png(sheet)
    individual=[x for x in previews if x['in_147_individual_scope']]
    sub=[x for x in individual if x['kind']=='subtitles'];inst=[x for x in individual if x['kind']=='instructions']
    choose={
      'widest_instruction':max(inst,key=lambda x:x['width']),
      'tallest_instruction':max(inst,key=lambda x:x['height']),
      'longest_subtitle':max(sub,key=lambda x:x['width']),
      'tallest_mode3_closing':max((x for x in previews if x['model_id'].startswith('mode3_closing')),key=lambda x:x['height']),
      'conditional_full_composition':next(x for x in previews if x['model_id']=='mode3_FOREST_DS_mojo_initial_alt01'),
      'unvalidated_core_cumulative':next(x for x in previews if x['model_id']=='UNVALIDATED_mode0_FOREST_CS_core4_initial_alt01'),
      'unvalidated_advanced_overflow':next(x for x in previews if x['model_id']=='UNVALIDATED_mode0_FOREST_CS_advanced9_initial_alt01'),
    }
    for label_name,prev in choose.items():out['representatives/'+label_name+'_STATIC_NOT_RUNTIME.png']=out[prev['path']]
    summary={'status':'STATIC_NOT_RUNTIME','instructions':37,'subtitles':110,'individual_unique_ids':len({x['id'] for x in individual}),'instruction_pngs':len(inst),'subtitle_pngs':len(sub),'composition_pngs':sum(x['kind']=='compositions' for x in previews),'unvalidated_crossproduct_pngs':sum(x['kind']=='unvalidated_crossproducts' for x in previews),'total_labeled_previews':len(previews),'individual_metric_overflows':sum(x['metric_overflow'] for x in individual),'individual_ink_outside_nominal640x480':sum(not x['pixels']['ink_within_nominal_screen'] for x in individual),'instruction_max_width':max(x['width'] for x in inst),'instruction_max_height':max(x['height'] for x in inst),'subtitle_max_width':max(x['width'] for x in sub),'subtitle_height':sub[0]['height'],'max_closing_height':choose['tallest_mode3_closing']['height'],'unvalidated_core_height':choose['unvalidated_core_cumulative']['height'],'unvalidated_advanced_height':choose['unvalidated_advanced_overflow']['height'],'missing_glyphs':0,'unresolved_action_icons':0,'source_hash_count':len(d['guards']),'rebound_embedded_XBE_spans':d['rebound_xbe_spans'],'representatives':choose,'limits':LIMITS}
    out['summary.json']=js(summary)
    report=['STATIC_NOT_RUNTIME / NOT DESIGN APPROVED','',f"37 instructions, 110 subtitles; {len(previews)} labeled diagnostic images.",f"Individual maximum instruction W/H: {summary['instruction_max_width']} / {summary['instruction_max_height']}",f"Longest subtitle: {summary['subtitle_max_width']} at scale0.8.",f"Mode3 closing maximum H: {summary['max_closing_height']}; NOT the unvalidated advanced cross-product {summary['unvalidated_advanced_height']}.",'',*LIMITS,'','Reproduce: python -B build_previews.py --check-existing','Tests: python -B test_contracts.py','Independent calculations: python -B verify_independent.py','Review full-scale PNGs under representatives/ and use gallery.html to inspect all alternatives.']
    out['report.txt']=('\n'.join(report)+'\n').encode('utf-8')
    page=['<!doctype html><meta charset="utf-8"><title>Level text static diagnostics</title><style>body{background:#eee;color:#222;font:16px system-ui;margin:24px}.grid{display:flex;flex-wrap:wrap;gap:16px}.item{width:720px}img{max-width:100%}.warn{color:#922}</style>','<h1 class="warn">STATIC_NOT_RUNTIME / NOT DESIGN APPROVED</h1>','<p>Frozen catalog012, SIMPLE003. 37 instructions and 110 subtitles. Exact authored text, no wrap or shrink. Conditional compositions and unvalidated cross-products are separate. No screen-safe-area or runtime claim.</p>','<p><a href="report.txt">Report</a> | <a href="summary.json">Summary</a> | <a href="measurements.json">Ink and metrics</a> | <a href="models.json">Exact text, geometry, source joins and conditions</a></p>']
    for kind in ('instructions','subtitles','compositions','unvalidated_crossproducts'):
        page.append('<h2>'+kind+'</h2><div class="grid">')
        for x in [x for x in previews if x['kind']==kind]:page.append('<div class="item"><a href="'+x['path']+'"><img loading="lazy" src="'+x['path']+'" alt="'+html.escape(x['model_id'])+'"></a><p>'+html.escape(x['condition'])+'</p></div>')
        page.append('</div>')
    out['gallery.html']=('\n'.join(page)+'\n').encode('utf-8')
    for path,digest in d['guards'].items():checked(path,digest)
    manifest={'preview_id':'level_text_static_previews_001','runtime_verified':False,'human_approved':False,'selected_for_game_build':False,'distribution_eligible':False,'input_pins':PINS,'source_hashes_before_and_after':d['guards'],'dependencies':{'python':platform.python_version(),'pillow':PIL.__version__,'numpy':np.__version__},'source_code_hashes':{x:sha((HERE/x).read_bytes()) for x in ('inherited_core.py','render_core.py','build_previews.py','test_contracts.py','verify_independent.py')},'payload_hashes':{x:sha(b) for x,b in out.items()},'expected_outputs':sorted([*out,'manifest.json']),'limits':LIMITS}
    out['manifest.json']=js(manifest)
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check-existing',action='store_true');args=ap.parse_args();out=build()
    for name,b in out.items():
        path=HERE/name;need(path.resolve().is_relative_to(HERE.resolve()),'Write escapes new directory')
        if args.check_existing:need(path.is_file() and path.read_bytes()==b,'Reproduction mismatch '+name)
        else:need(not path.exists(),'Refuse overwrite '+name);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
    print(('Verified ' if args.check_existing else 'Created ')+str(len(out))+' deterministic outputs')
    summary=json.loads(out['summary.json']);print(json.dumps({k:v for k,v in summary.items() if k not in ('representatives','limits')},indent=2))
