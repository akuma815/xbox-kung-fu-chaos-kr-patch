"""Read-only source analysis; --write creates missing reports only. No game writes."""
from pathlib import Path
import argparse, collections, hashlib, importlib.util, json, re, struct, sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT/'work/analysis/short_ui_consumers_001'))
from inspect_xbe import b, blob, off, va, dw, string, dis

XBE_SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
SOURCE_SHA='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
INF_SHA='7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441'
OBJECT_SHA='8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406'
EXACT = '''IDS_POWER_UP_YES_SUB IDS_POWER_UP_NO_SUB IDS_ZOOM_CAMERA_YES_SUB IDS_ZOOM_CAMERA_NO_SUB
IDS_ANG_WU_DIRECT_TITLE IDS_ANG_WU_DIRECT_YES_SUB IDS_ANG_WU_DIRECT_NO_SUB
IDS_SOUND_SUBTITLE_MUSIC IDS_SOUND_SUBTITLE_EFFECTS IDS_SOUND_VOLUME_DIRECTOR
IDS_FINALCUT_SUBTITLE_MUSIC IDS_FINALCUT_SUBTITLE_EFFECTS IDS_FINALCUT_VOLUME_DIRECTOR
CONTROLLER_CONFIG_ONE CONTROLLER_CONFIG_TWO CONTROLLER_CONFIG_THREE CONTROLLER_CONFIG_FOUR
IDS_OPTIONS_SUBTITLE_SAVING IDS_CONTROLLER_1 IDS_CONTROLLER_2 IDS_CONTROLLER_3 IDS_CONTROLLER_4'''.split()
SCREENS=['gameoptions.fes','soundoptions.fes','controlleroptions.fes','gameglobaloptions.fes',
         'battledetailsinitial.fes','battledetails.fes','champdetails.fes','finalcutoptions.fes',
         'aitestdetails.fes','testresults.fes','unlockgeneric.fes','global_en/pausecontrolleroptions.fes']
PRIOR=['ui_font_consumers_001','ui_font_requirements_002','font_asset_loading_001',
       'storage_warning_consumers_001','finalcut_consumers_001','instruction_text_consumer_002',
       'manual_combat_terms_001','training_text_consumers_002','inf_escape_policy_001']
RANGES=[('toggle_subtitle_property_dispatch',0x154be0,0x154f6d),
        ('toggle_subtitle_getter',0x1560c0,0x156110),
        ('toggle_attributes',0x154610,0x15482d),
        ('subtitle_factory',0x140b50,0x140ba8),
        ('bool_reader',0x10f060,0x10f13a),('bool_serializer',0x10f1f0,0x10f219),
        ('bool_increment',0x10f220,0x10f231),
        ('bool_type_constructor',0x12b470,0x12b4cc),
        ('property_substring_search',0x208480,0x208506),
        ('saving_subtitle_helper',0x14c240,0x14c269),
        ('saving_subtitle_positive_1',0x1515e7,0x151617),
        ('saving_subtitle_positive_2',0x151690,0x1516c3),
        ('saving_subtitle_secondary',0x151864,0x1518b5),
        ('unlock_title_factory',0x145bc0,0x145bdc),
        ('film_unlock_grant_branch',0x160034,0x160045)]

def require(value, message):
    if not value: raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def jb(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def wanted(k):
    return (k.startswith('IDS_ACTION_') or k.startswith('COMBAT_RULE_') and k.endswith('_SUB')
        or k.startswith('GAME_SPEED_') and k.endswith('_SUB')
        or k.startswith(('FILM_EFFECT_','COOL_CAMERA_','IDS_MUSIC_','GAME_WINS_')) or k in EXACT)
def category(k):
    if k.startswith('IDS_ACTION_BUTT_'):return 'protected_action_icon_only'
    if k.startswith('GAME_WINS_') and not k.endswith('_SUB'):return 'numeric_display_label'
    if k in ['CONTROLLER_CONFIG_'+x for x in ['ONE','TWO','THREE','FOUR']]:return 'configuration_identifier_label'
    if k.startswith('IDS_MUSIC_'):return 'built_in_music_title_label'
    return 'authored_prose_or_ui_label'
def parse_inf(raw,lang):
    require(raw[:2]==b'\xff\xfe','INF BOM')
    rows={}; pos=2
    for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
        enc=line.encode('utf-16le');m=re.fullmatch(r'(?P<prefix>(?P<key>\w+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',line,re.S)
        if m:
            require(m['key'] not in rows,'Duplicate INF key')
            rows[m['key']]=dict(id=f'global_{lang}:'+m['key'],key=m['key'],line_offset=pos,line_size=len(enc),
                raw_line_hex=enc.hex(),raw_value=m['value'],prefix=m['prefix'],suffix=m['suffix'])
        pos+=len(enc)
    require(pos==len(raw) and len(rows)==1115,'INF population')
    return rows
def raw_slice(raw,a,z):
    part=raw[a:z];return dict(byte_offset=a,size_bytes=len(part),sha256=sha(part),bytes_hex=part.hex(),text=part.decode('ascii'))
def key_ref(k):
    out=[]
    for m in re.finditer(re.escape(k.encode()+b'\0'),b):
        addr=va(m.start());raw=m[0]
        out.append(dict(va=hex(addr),file_offset=m.start(),raw_hex=raw.hex(),sha256=sha(raw),
            pointer_occurrences=[dict(va=hex(va(q.start())),file_offset=q.start(),bytes_hex=q[0].hex())
              for q in re.finditer(re.escape(struct.pack('<I',addr)),b)]))
    return out
def subtitle_model(prop,n):
    """Finite regression model of the inspected dispatcher, not executed target code."""
    if prop=='COMBAT_RULE':return {0:'COMBAT_RULE_SCORE_SUB',1:'COMBAT_RULE_TAKES_SUB',2:'COMBAT_RULE_STINKY_SUB',3:'COMBAT_RULE_MOJO_SUB',4:'COMBAT_RULE_POINTS_SUB',7:'COMBAT_RULE_WOODEN_MAN_SUB'}.get(n,'')
    if prop=='NUMBER_OF_WINS':return ['GAME_WINS_'+x+'_SUB' for x in ['ONE','TWO','THREE','FOUR','FIVE']][n] if 0<=n<5 else ''
    if prop in ['AllowCameraZoom','AngWooDirection'] or 'AllowTauntMoves' in prop:
        stem={'AllowCameraZoom':'IDS_ZOOM_CAMERA','AngWooDirection':'IDS_ANG_WU_DIRECT'}.get(prop,'IDS_POWER_UP')
        return stem+('_YES_SUB' if n==1 else '_NO_SUB') if n in [0,1] else ''
    if 'GameSpeed' in prop:return 'GAME_SPEED_'+['VV_SLOW','V_SLOW','SLOW','NORMAL','FAST','V_FAST','VV_FAST'][n]+'_SUB' if 0<=n<7 else ''
    if prop=='KungFuFilmSimulator':return 'FILM_EFFECT_'+['50S','70S','80S'][n]+'_SUB' if 0<=n<3 else ''
    if prop=='CoolCamera':return 'COOL_CAMERA_'+['NONE','MIN','FULL'][n]+'_SUB' if 0<=n<3 else ''
    return ''

def build():
    require(__debug__,'Run without -O; inherited bounded decoders use assertions')
    inputs={}; external={}
    def read(p):
        raw=(ROOT/p).read_bytes();inputs[p]=sha(raw);return raw
    def load(p):return json.loads(read(p))
    source=load('workspace/text/source/global_en_strings.json');require(inputs['workspace/text/source/global_en_strings.json']==SOURCE_SHA,'Source baseline')
    require(sha(read('extracted/disc/default.xbe'))==XBE_SHA,'XBE baseline')
    read('workspace/text/translation/ko_strings.json')
    cat=load('workspace/text/reports/draft_worklist_013.json');current={x['source_key']:x for x in cat['records']}
    require(len(current)==668,'Frozen catalog013 count')
    prior={n:load('work/analysis/'+n+'.json') for n in PRIOR}
    short=load('work/analysis/short_ui_consumers_001/report.json')
    reward=load('work/epilogue_reward_context_001/consumer_trace/consumer_evidence.json')
    reward2=load('work/epilogue_reward_context_001/consumer_trace/consumer_evidence_v002.json')
    read('work/epilogue_reward_context_001/consumer_trace/nc_success_unlock_registration_adjunct.json')
    read('work/epilogue_reward_context_001/consumer_trace/nc_success_font_reference.json')
    trainbase=load('work/combat_training_context_001/combat_training_context_001.json')
    err=load('work/combat_training_context_erratum_001/erratum.json')
    spec=importlib.util.spec_from_file_location('settings_training_erratum',ROOT/'work/combat_training_context_erratum_001/build_erratum.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);training=mod.load_corrected_context()
    read('work/combat_training_context_erratum_001/build_erratum.py')
    # Reviewed current drafts and full lessons are context only, never rewritten.
    for p in ['workspace/text/translation/ui_settings_draft_001.json','workspace/text/translation/ui_finalcut_menu_draft_001.json',
              'work/analysis/ui_settings_review_001.json','work/analysis/ui_finalcut_menu_review_001.json',
              'workspace/text/translation/training_menu_authored_001.json',
              'workspace/text/translation/epilogue_rewards_authored_002.json']:
        load(p)
    pending={}
    for p in ['workspace/text/translation/training_menu_authored_001.json','workspace/text/translation/epilogue_rewards_authored_002.json']:
        d=load(p)
        for x in d['entries']:
            k=x.get('id',x.get('source_id','')).split(':')[-1];pending[k]=dict(path=p,record=x)
    inv=load('work/analysis/disc_inventory.json');iso=ROOT/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
    disc={};slices=[]
    for name in ['default.xbe','objects.txt','types.txt','front_end_en.group','global_en.group','global_fr.group','global_de.group']:
        e=next(x for x in inv['entries'] if x['path']==name)
        with iso.open('rb') as f:f.seek(e['offset']);raw=f.read(e['size'])
        require(len(raw)==e['size'],'Short ISO member read');disc[name]=raw
        slices.append(dict(member=name,offset=e['offset'],size_bytes=e['size'],sha256=sha(raw)))
        if name!='objects.txt':require(raw==read('extracted/disc/'+name),'Extracted disc member differs')
    require(sha(disc['objects.txt'])==OBJECT_SHA,'objects identity')
    groups={}; langs={}
    for l in ['en','fr','de']:
        p=f'extracted/jam/global_{l}/strings.inf';raw=read(p);grp=disc[f'global_{l}.group'];at=grp.find(raw)
        require(at>=0 and grp.find(raw,at+1)<0,'INF original group slice')
        groups[p]=dict(group=f'global_{l}.group',member_offset=at,size_bytes=len(raw),sha256=sha(raw))
        langs[l]=parse_inf(raw,l)
    require(inputs['extracted/jam/global_en/strings.inf']==INF_SHA,'INF pin')
    require(list(langs['en'].values())==source['records'],'Source re-extraction mismatch')
    require(all(list(langs[l])==list(langs['en']) for l in ['fr','de']),'Language source key order mismatch')
    requested=[k for k in langs['en'] if wanted(k)];primary=[k for k in requested if k not in current]
    require(len(requested)==84 and len(primary)==82,'Requested source denominator')
    require(not set(primary)&set(pending),'Overlaps pending packages')
    # Full screen tags and lexical source order. Positions are layout inputs, not measured capacity.
    screens=[];alltags=[]
    for name in SCREENS:
        area='global_en' if '/' in name else 'front_end_en';basename=name.split('/')[-1]
        p='extracted/jam/'+area+'/'+basename;raw=read(p);grp=disc[area+'.group'];at=grp.find(raw)
        require(at>=0 and grp.find(raw,at+1)<0,'FES original group slice')
        tags=[]
        for m in re.finditer(rb'<([A-Z][A-Z0-9_]*)\b([^<>]*)>',raw):
            attrs={a.decode():v.decode() for a,v in re.findall(rb'([a-z][a-z0-9]*)="([^"]*)"',m[2])}
            t=dict(tag=m[1].decode(),attributes=attrs,source=raw_slice(raw,m.start(),m.end()),
                source_tag_index=len(tags),line=raw[:m.start()].count(b'\n')+1,path=p)
            tags.append(t);alltags.append(t)
        screens.append(dict(path=p,sha256=sha(raw),original_group_offset=at,raw_ascii=raw.decode(),tags=tags,
            source_option_order=[t['attributes'].get('text',t['attributes'].get('gameproperty')) for t in tags if t['tag'] in ['OPTION','TOGGLE','SOUNDTRACK','SOUNDTRACKSONG']],
            lexical_order_not_complete_runtime_order=True,debug_named_source=name in ['aitestdetails.fes','testresults.fes']))
    # Bounded exact-key search is separate from consumers. No occurrence is not global non-use.
    text_scan=[];text_hits={k:[] for k in requested}
    for area in ['front_end_en','global_en','global_common']:
        for path in sorted((ROOT/'extracted/jam'/area).glob('*')):
            if path.suffix.lower() not in ['.fes','.txt']:continue
            rel=path.relative_to(ROOT).as_posix();raw=read(rel)
            text_scan.append(dict(path=rel,sha256=sha(raw),size_bytes=len(raw)))
            for k in requested:
                for m in re.finditer(rb'(?<![A-Za-z0-9_])'+k.encode()+rb'(?![A-Za-z0-9_])',raw):
                    a=raw.rfind(b'\n',0,m.start())+1;z=raw.find(b'\n',m.end());z=len(raw) if z<0 else z+1
                    text_hits[k].append(dict(path=rel,key_byte_offset=m.start(),line=raw[:m.start()].count(b'\n')+1,source=raw_slice(raw,a,z)))
    # Exact enum token order is justified by the source-bound CEnum parser in short-ui report.
    enums={}
    for name in ['COMBAT_RULE','GAME_SPEED','FILM_EFFECT','COOL_CAMERA','GAME_WINS','CONTROLLER_CONFIG']:
        matches=list(re.finditer(rb'CEnum\s+'+name.encode()+rb'\s*\{([^}]*)\}',disc['objects.txt']));require(len(matches)==1,'Enum uniqueness')
        m=matches[0];enums[name]=dict(source=raw_slice(disc['objects.txt'],m.start(),m.end()),tokens=m[1].decode().split())
    require(enums['COMBAT_RULE']['tokens'][2]=='COMBAT_RULE_STINKY','Stinky enum membership')
    require(enums['CONTROLLER_CONFIG']['tokens']==['CONTROLLER_CONFIG_ONE','CONTROLLER_CONFIG_TWO','CONTROLLER_CONFIG_THREE'],'Three-config declaration')
    # Map named property descriptors using complete constructors, not source declaration order.
    descriptors=[]
    for owner,rid in [('GameOptions','options_property_table_complete'),('GameConfig','game_property_table_complete')]:
        e=next(x for x in short['new_instruction_evidence'] if x['id']==rid);ds=dis(int(e['va_start'],16),int(e['va_end_exclusive'],16));slot=0
        for n,i in enumerate(ds):
            if i.mnemonic=='add' and i.op_str=='esi, 4':slot+=1
            if i.mnemonic!='push' or not i.op_str.startswith('0x'):continue
            v=int(i.op_str,16)
            if not 0x2e0000<v<0x310000:continue
            prop=string(v)
            if prop not in re.findall(r'(?m)^\s*(\w+)\s*\(',short['object_sources'][owner]['text']):continue
            back=ds[max(0,n-14):n]
            typ=[string(int(j.op_str,16)) for j in back if j.mnemonic=='push' and j.op_str.startswith('0x') and 0x2e0000<int(j.op_str,16)<0x310000]
            field=next((j.op_str for j in reversed(back) if j.mnemonic=='lea' and j.op_str.startswith('ecx, [ebp + ')),None)
            require(typ and field,'Descriptor construction evidence: '+str((owner,prop,typ,field)))
            start=back[0].address;end=ds[min(n+17,len(ds)-1)].address
            descriptors.append(dict(owner=owner,property=prop,type=typ[-1],descriptor_slot=slot,
                value_address_expression=field,property_string_va=hex(v),property_push_va=hex(i.address),
                constructor_evidence=rid,local_bytes=dict(va_start=hex(start),file_offset=off(start,end-start),bytes_hex=blob(start,end-start).hex())))
    # Explicit submenu units join title, values, subtitle and navigation context.
    mapping={'COMBAT_RULE':'COMBAT_RULE','NUMBER_OF_WINS':'GAME_WINS','KungFuFilmSimulator':'FILM_EFFECT','CoolCamera':'COOL_CAMERA'}
    units=[];context=set(requested)
    for t in alltags:
        a=t['attributes'];prop=a.get('globalproperty',a.get('gameproperty'))
        if t['tag'] not in ['TOGGLE','SOUNDTRACK','SOUNDTRACKSONG','OPTION']:continue
        u=dict(path=t['path'],source_tag_index=t['source_tag_index'],tag=t['tag'],title_key=a.get('text'),
            attributes=a,property=prop,static_subtitle_key=a.get('subtitle'),values=[],subtitle_routes=[],
            font_route='TOGGLE label 10/12 ORNATE; value11/13 ORNATE; subtitle3 SIMPLE' if t['tag']=='TOGGLE' else 'See source-bound inherited or dynamic route evidence')
        enum=mapping.get(prop)
        if prop and 'GameSpeed' in prop:enum='GAME_SPEED'
        if prop and prop.endswith('Configuration'):enum='CONTROLLER_CONFIG'
        if enum:
            u['enum']=enum
            for i,key in enumerate(enums[enum]['tokens']):
                sub=a.get('subtitle') or subtitle_model(prop,i)
                u['values'].append(dict(index=i,key=key,source_key_present=key in langs['en'],subtitle_key=sub or None))
                if key in langs['en']:context.add(key)
                if sub:context.add(sub)
        elif prop and (prop in ['AllowCameraZoom','AngWooDirection'] or 'AllowTauntMoves' in prop or prop.endswith(('VibrationOn','AutoBlockOn'))):
            for i,key in [(0,'IDS_BOOL_FALSE'),(1,'IDS_BOOL_TRUE')]:
                sub=a.get('subtitle') or subtitle_model(prop,i)
                u['values'].append(dict(index=i,key=key,subtitle_key=sub or None));context.add(key)
                if sub:context.add(sub)
        if prop:
            matches=[d for d in descriptors if d['property']==prop]
            require(len(matches)==1,'Property descriptor missing/ambiguous: '+prop);u['descriptor']=matches[0]
        for k in ['text','subtitle','lock','altlock']:
            if a.get(k) in langs['en']:context.add(a[k])
        u['state_limit']='Conditional on exact parsed FES, retained descriptor and accepted current value. Visibility, locks and derived-session acceptance are not fully proved.'
        units.append(u)
    for t in alltags:
        if t['tag']=='SCREEN':
            for key in t['attributes'].values():
                if key in langs['en']:context.add(key)
    # Complete corrected training source package, including all three counter distinctions.
    for rec in training['records']:
        k=rec.get('key',rec.get('id','').split(':')[-1])
        if k in langs['en']:context.add(k)
    context.update(['IDS_INSTRUCT_VAR_NINJA_3','IDS_INSTRUCT_VAR_LAM_3','LOCK_OPTION_FILM_FILTERS_S','PLAYER_ANG_WU'])
    records=[]
    for order,k in enumerate(langs['en']):
        if k not in context:continue
        row=dict(key=k,id='global_en:'+k,source_record_index=order,role='primary_unselected' if k in primary else 'context_only',
            factual_type=category(k),languages={l:dict(source=langs[l][k],raw_line_sha256=sha(bytes.fromhex(langs[l][k]['raw_line_hex']))) for l in ['en','fr','de']},
            exact_XBE_key_occurrences=key_ref(k),bounded_exact_text_references=text_hits.get(k),current_draft=current.get(k),pending_draft_context_only=pending.get(k))
        if k in current:read(current[k]['draft_path']);read(current[k]['independent_review_report'])
        records.append(row)
    # All bounded XBE material used from previous reports is compared with target bytes again.
    revalidated=[]
    def check_code(node,path):
        if isinstance(node,dict):
            rawhex=node.get('bytes_hex',node.get('raw_hex'))
            address=node.get('va_start',node.get('start_va'))
            if address is not None and rawhex:
                raw=bytes.fromhex(rawhex);v=int(address,16) if isinstance(address,str) else address
                require(blob(v,len(raw))==raw,'Inherited target bytes changed')
                revalidated.append(dict(report=path,id=node.get('id',node.get('name')),va_start=hex(v),size_bytes=len(raw),sha256=sha(raw)))
            for v in node.values():check_code(v,path)
        elif isinstance(node,list):
            for v in node:check_code(v,path)
    for n,d in prior.items():check_code(d,'work/analysis/'+n+'.json')
    for path,d in [('work/analysis/short_ui_consumers_001/report.json',short),('work/epilogue_reward_context_001/consumer_trace/consumer_evidence.json',reward),('work/epilogue_reward_context_001/consumer_trace/consumer_evidence_v002.json',reward2)]:check_code(d,path)
    ranges=[]
    for name,a,z in RANGES:
        ds=dis(a,z);ranges.append(dict(id=name,va_start=hex(a),va_end_exclusive=hex(z),file_offset=off(a,z-a),bytes_hex=blob(a,z-a).hex(),sha256=sha(blob(a,z-a)),
            instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ds]))
    require(dw(0x2e9a18+0x24)==0x1560c0,'Toggle subtitle vtable')
    require(dw(0x2f03f8+0x10)==0x10f1f0 and dw(0x2f03f8+0x18)==0x10f060,'Bool vtable')
    tables=[]
    for name,addr,n in [('combat_subtitle_switch',0x154f70,8),('wins_subtitle_switch',0x154f90,5),('speed_subtitle_switch',0x154fa4,7)]:
        tables.append(dict(name=name,va=hex(addr),file_offset=off(addr,n*4),bytes_hex=blob(addr,n*4).hex(),targets=[hex(dw(addr+4*i)) for i in range(n)]))
    film_index=(0x35e46c-0x35e228)//20;require(film_index==29 and string(dw(0x35e474))=='FILM_EFFECT_UNLOCK','Film reward29')
    film=dict(index=29,record_va='0x35e46c',record_hex=blob(0x35e46c,20).hex(),category=dw(0x35e46c),title_key=string(dw(0x35e474)),
        success_key=string(dw(0x35e47c)),title_style=39,title_family='FONT_ORNATE',source_prefix='<0.8>',
        scope='Distinct reward title field+8, not option subtitle. Exact grant branch compares rating register EBP>3 and enqueues29; full scene-coordinate predicate not newly reconstructed. Original locked/success text and manual establish the Enter The Dino four-star claim.')
    styleraw=read('extracted/jam/global_en/fontstyle.txt');at=disc['global_en.group'].find(styleraw);require(at>=0,'Style original group')
    styles=[]
    for name in ['STYLE_TITLE','STYLE_ACTION','STYLE_ACTION_NEGATIVE','STYLE_SUBTITLE','STYLE_TOGGLE_TITLE','STYLE_TOGGLE_TITLE_SELECT','STYLE_TOGGLE_VALUE','STYLE_TOGGLE_VALUE_SELECT','STYLE_CONTROL_ACTION','STYLE_UNLOCK_LARGE']:
        m=re.search(rb'CFontStyleTemplate\s+'+name.encode()+rb'\s*\{[^}]*\}',styleraw)
        if m:styles.append(dict(name=name,source=raw_slice(styleraw,m.start(),m.end())))
    manual=prior['manual_combat_terms_001']['manual']
    for p in [manual['local_pdf_path'],str(Path(manual['local_pdf_path']).parent/'menu-08.png')]:
        external[p]=sha(Path(p).read_bytes())
    require(external[manual['local_pdf_path']]==manual['expected_sha256'],'Manual hash')
    semantics=semantic_findings()
    for row in records:
        if row['role']!='primary_unselected':continue
        findings=[x for x in semantics if row['key'] in x['keys']]
        held=[x['id'] for x in findings if x['status'].startswith('held')]
        row['semantic_context_status']='held_for_identified_question' if held else 'context_collected_for_independent_drafting_or_protected_preservation'
        row['semantic_finding_ids']=[x['id'] for x in findings]
        row['held_reasons']=held
        row['translation_eligible']=False
        row['eligibility_limit']='This source package selects no wording; held records must not advance. Other records may proceed only under the project authoring/review policy, with existing terms/voice decisions resolved.'
    dynpath='work/settings_control_context_001/dynamic_routes/report.json'
    require((ROOT/dynpath).exists(),'Dynamic source report not yet complete')
    dynamic=load(dynpath);check_code(dynamic,dynpath)
    read('work/settings_control_context_001/dynamic_routes/report.md')
    read('work/settings_control_context_001/dynamic_routes/build_report.py')
    for x in dynamic['sources']:
        p=x['path'].replace('\\','/');require(sha(read(p))==x['sha256'],'Dynamic source identity')
    for x in dynamic['tables']:
        raw=bytes.fromhex(x['raw_hex']);require(blob(int(x['va'],16),len(raw))==raw,'Dynamic table bytes')
    for x in dynamic['records']:
        p=x['path'].replace('\\','/');raw=bytes.fromhex(x['raw_hex']);require(read(p)[x['offset']:x['offset']+len(raw)]==raw,'Dynamic source line')
    dynamic_units=dict(
        action_panel=dict(heading=dict(key='IDS_ACTION_TITLE',status='source_present_consumer_unresolved'),
            pairs=[dict(menu_row=i,label_key=string(dw(0x360274+4*i)),icon_key=string(dw(0x36029c+4*i)),
                source_action_token=langs['en'][string(dw(0x36029c+4*i))]['raw_value'],label_style=37,icon_style=37,font='FONT_ORNATE') for i in range(10)],
            producer='0x13f740',layout='0x13f850',meaning='Semantic actions, configuration-dependent icons. Table order is proven; actual row geometry and visibility are not.'),
        controller_headers=dict(keys=['IDS_CONTROLLER_'+str(i) for i in range(1,5)],selector_indices=[0,1,2,3],helper='0x15d2f0',inspected_caller='0x14f490',caller_style=0,font='FONT_ORNATE',
            distinction='Four controller slots are separate from the three declared configuration presets.'),
        music_values=dict(game_soundtrack_control='soundoptions.fes SOUNDTRACK/SOUND_AREA_GAME',
            finalcut_controls=['finalcutoptions.fes SOUNDTRACK/SOUND_AREA_REPLAY','finalcutoptions.fes SOUNDTRACKSONG/SOUND_AREA_REPLAY'],
            built_in_soundtrack_title_key='IDS_MUSIC_KUNG_FU_CHAOS',
            built_in_song_title_keys=['IDS_MUSIC_KUNG_FU_CHAOS','IDS_MUSIC_ENTER_THE_DRAGON','IDS_MUSIC_KUNG_FU_FIGHTING'],
            default_value_style=13,state_dependent_value_styles=[11,13],font='FONT_ORNATE',
            custom_names='External database-derived UTF-16 strings, not localization keys. Raw factory last argument1 disables escapes. No game input repertoire or complete persistence contract proved.',
            built_in_soundtrack_name='Looked-up title copied to record+0xC then rendered through raw escape-disabled factory; built-in song choices use keyed factory.',
            buffer_limit='Observed copies32 UTF-16 code units; this is not a proven safe32-character editor/layout limit.',
            persistence='Inspected commit writes selection type/ID/count to memory. No title edit or user-media write occurs here; full save/reload remains unresolved.'))
    type_source=[]
    for name in ['Bool','Enum','Volume']:
        m=re.search(rb'(?m)^\s*\w+\s+'+name.encode()+rb'\s*\([^\r\n]*\)',disc['types.txt']);require(m is not None,'Type source missing')
        type_source.append(dict(name=name,source=raw_slice(disc['types.txt'],m.start(),m.end())))
    report=dict(schema_version=1,package_id='settings-control-context-001',source_only=True,runtime_verified=False,translation_authored=False,
        purpose='Exact unselected settings/control source units. No approval, automatic translation or build selection.',
        summary=dict(requested_pattern_records=84,primary_unselected_records=82,context_records=len(records)-82,
            frozen_current_catalog_count=668,pending_epilogue_count=64,pending_training_menu_count=21,
            primary_overlap_with_pending=0,primary_factual_types=dict(collections.Counter(category(k) for k in primary))),
        scope=dict(primary_keys_in_source_order=primary,already_current_requested_keys=[k for k in requested if k in current],
            categories_do_not_authorize_exclusions=True,no_global_unused_claim=True),
        source_identity=dict(xbe_sha256=XBE_SHA,source_baseline_sha256=SOURCE_SHA,inf_sha256=INF_SHA,iso_full_hash_recomputed=False,original_member_slices=slices,group_member_joins=groups),
        records=records,complete_screen_units=screens,logical_option_units=units,dynamic_logical_units=dynamic_units,
        bounded_text_search=dict(domain='All FES/TXT files immediately under extracted/jam/front_end_en,global_en,global_common; exact ASCII word-bounded primary/requested keys',files=text_scan,
            negative_results_are_not_nonuse=True,excludes=['other languages','unextracted binary/packed populations','runtime generated keys']),
        source_order_limit='Storage order is preserved in source_record_index. FES tag order and actual enum order are separate logical views. No arbitrary reordered reinsertion or asserted temporal runtime sequence.',
        enum_declarations=enums,property_descriptors=descriptors,type_source=type_source,
        subtitle_producer=dict(entry='0x154be0',getter='0x1560c0',vtable='0x2e9a18+0x24',
            chain='Getter tests lock/altlock, then explicit subtitle buffer+0x9C; only empty buffer calls property dispatcher. Exact property tests select numeric branches. Returned key goes through SCREEN selected-object vtable+0x24 to 0x140B50, style3 SIMPLE.',
            dispatch_limit='COMBAT_RULE accepted-value filtering and any later descriptor/value mutations remain conditional. No key suffix inference.',
            mappings={p:[dict(value=i,key=subtitle_model(p,i)) for i in range(n)] for p,n in [('COMBAT_RULE',12),('NUMBER_OF_WINS',5),('BatGameSpeed',7),('ChaGameSpeed',7),('KungFuFilmSimulator',3),('CoolCamera',3),('AllowCameraZoom',2),('AngWooDirection',2),('BatAllowTauntMoves',2),('ChaAllowTauntMoves',2)]}),
        film_unlock=film,style_definitions=styles,bounded_instruction_evidence=ranges,pointer_tables=tables,
        inherited_instruction_rechecks=revalidated,
        corrected_full_training_context=dict(source_path='work/combat_training_context_001/combat_training_context_001.json',mandatory_erratum_path='work/combat_training_context_erratum_001/erratum.json',
            prominent_notice=err['prominent_notice'],semantic_questions=training['semantic_questions'],training_units=training['training_units'],nc_training_units=training['nc_training_units'],
            record_keys=[x.get('key',x.get('id','').split(':')[-1]) for x in training['records']],
            present_source_rows_in_records=True,absent_keys_preserved=[x for x in training['records'] if x['key'] not in langs['en']]),
        manual_context=dict(prior_report='work/analysis/manual_combat_terms_001.json',source=manual,
            new_visual_read=dict(image=str(Path(manual['local_pdf_path']).parent/'menu-08.png'),printed_pages=[12,13],
                exact_excerpts=['그동안 치른 대전을 샤오 팅의 해설과 함께 감상할 수 있습니다.',
                                '사운드, 컨트롤러 및 게임 옵션을 조정합니다.'],
                finding='Final Cuts commentary is named documentary context; no proof of equivalent binary revision. Page13 also states locked Game Options need at least four stars at ENTER THE DINO.'),
            term_status='Existing draft/manual terms are evidence or unapproved working choices, not new official Korean terminology approvals.'),
        semantic_findings=semantics,dynamic_routes=dict(path=dynpath,sha256=inputs[dynpath],report=dynamic),
        limits=['No UI, emulator, window, focus, input, running-process, settings, saves or media access occurred.',
            'No source, font, style, raster, game asset, canonical translation, live README/STATUS or ISO was changed.',
            'Conditional static font joins are not runtime residency, coverage, shaping, capacity, clipping or safe-layout proof.',
            'No source texture/rectangle, source character count or 31-byte key field is a translated-prose capacity.',
            'Unresolved semantic units remain held; independent clear units can proceed under the project authoring/review policy.',
            'No Korean prose was newly drafted. Existing Korean drafts and documentary excerpts are copied only as context.'],
        inputs=inputs,external_read_only_inputs=external)
    validate(report)
    # Immediate preservation, not a filesystem-wide claim about other workers.
    require(all(sha((ROOT/p).read_bytes())==h for p,h in inputs.items()),'Input changed during build')
    return report

def semantic_findings():
    return [
      dict(id='film_none_not_eighties',keys=['FILM_EFFECT_80S','FILM_EFFECT_80S_SUB'],status='context_ready',finding='The enum token ends80S but EN None/FR Aucun/DE Keine denotes no film effect. Bare/empty screen is figurative absence of filtering, not blanking the display. Never manufacture an Eighties option from the ID.'),
      dict(id='film_blob_reference',keys=['FILM_EFFECT_50S_SUB'],status='held_meaning_or_adaptation_decision',finding='All three source versions preserve The Blob/Blob beside the Fifties value. This establishes a film-style allusion, not a verified official Korean film title or measured filter appearance. Source does not say which visible artifact is simulated.',question='Choose literal reference retention or an evidence-backed Korean film-title/adaptation before wording selection. Do not invent grain, monochrome or damage effects.'),
      dict(id='film_golden_age',keys=['FILM_EFFECT_70S_SUB'],status='context_ready_with_voice_review',finding='Paired with Seventies, all languages say Golden Age. This is evaluative film-era nostalgia, not a locked extra game mode or year-specific factual date.'),
      dict(id='camera_intensity',keys=['COOL_CAMERA_NONE','COOL_CAMERA_MIN','COOL_CAMERA_FULL','COOL_CAMERA_NONE_SUB','COOL_CAMERA_MIN_SUB','COOL_CAMERA_FULL_SUB'],status='context_ready_for_neutral_intensity_labels',finding='Ordered enum NONE/MIN/FULL and English Off/Minimal/Gratuitous plus No/A Bit/Shed Loads describe absent, small and excessive amounts of Cool Camera. FR Gratuite and DE Kostenlos must not turn it into a paid/free switch. Exact events, duration, slow motion and cuts are not established.',question='Descriptive expansion of Cool Cam remains held until behavior is proven. Neutral intensity and deliberate excess need no invented feature claim.'),
      dict(id='power_insult_injury',keys=['IDS_POWER_UP_YES_SUB','IDS_POWER_UP_NO_SUB'],status='context_ready_with_voice_review',finding='English reverses the idiom insult to injury: injury to insult. Full taunt lesson requires knocking down and taunting, then earned Super Attack. Keep power-up mechanic and teasing reversal separate; YES and NO contain the same question, not opposing instructions. Training threshold3, NINJA_3 threshold5; LAM_3 is10 lives/superchargedKO.'),
      dict(id='zoom_two_directions',keys=['IDS_ZOOM_CAMERA_YES_SUB','IDS_ZOOM_CAMERA_NO_SUB'],status='context_ready',finding='Identical YES/NO question explicitly says in AND out. AllowCameraZoom is a boolean permission, not zoom-in-only command or magnification slider.'),
      dict(id='director_guidance_vs_commentary',keys=['IDS_ANG_WU_DIRECT_TITLE','IDS_ANG_WU_DIRECT_YES_SUB','IDS_ANG_WU_DIRECT_NO_SUB','IDS_SOUND_VOLUME_DIRECTOR','IDS_FINALCUT_VOLUME_DIRECTOR'],status='context_ready_with_current_name_context',finding='AngWooDirection boolean asks whether Shao Ting tells the player what to do; ordinary AngWuVolume and replay ReplayAngWuVolume are volume controls. Replay source specifically says Commentary and Korean manual p13 describes Shao Ting commentary over recorded fights. Internal AngWu is not spelling authority. Use the exact current PLAYER_ANG_WU name record as context, not a new adoption.'),
      dict(id='sound_good_or_bad',keys=['IDS_SOUND_SUBTITLE_MUSIC','IDS_SOUND_SUBTITLE_EFFECTS','IDS_FINALCUT_SUBTITLE_MUSIC','IDS_FINALCUT_SUBTITLE_EFFECTS'],status='held_voice_and_ambiguous_ellipsis',finding='These are volume subtitles, not good/bad-quality selectors. English Loudly Good Or Bad is deliberately elliptical; FR Bonne ou mauvaise, musique à fond supports regardless-of-quality at-full-volume, while DE remains elliptical. Consumer type alone does not settle the joke.',question='Human wording/voice decision needed for the pair and its exact Final Cut duplicate. Do not silently treat it as quality control or approve a prior proposed paraphrase.'),
      dict(id='action_heading_no_join',keys=['IDS_ACTION_TITLE'],status='held_consumer_context',finding='The source heading is Actions, but no exact key occurrence is found in target XBE or the scanned English/common FES/TXT domain. Ten action labels and ten icons are separately proven. Do not invent an on-screen heading route or claim global non-use.'),
      dict(id='fourth_configuration_no_membership',keys=['CONTROLLER_CONFIG_FOUR'],status='held_consumer_context',finding='String D exists, but CONTROLLER_CONFIG declaration has only three choices. Do not infer a fourth preset from four physical controllers, and do not globally exclude this row.'),
      dict(id='built_in_music_title_policy',keys=['IDS_MUSIC_KUNG_FU_CHAOS','IDS_MUSIC_ENTER_THE_DRAGON','IDS_MUSIC_KUNG_FU_FIGHTING'],status='held_title_wording_decision',finding='Three game-provided title keys have exact consumers, separate from custom titles. Whether to retain, transliterate or translate their work/song names is unresolved. The game-title graphic plan is not automatic approval for music-title wording.'),
      dict(id='stinky_membership_not_visibility',keys=['COMBAT_RULE_STINKY_SUB'],status='held_selected_rule_context',finding='COMBAT_RULE_STINKY is enum index2, and subtitle jump index2 returns COMBAT_RULE_STINKY_SUB. No corresponding standalone label is present among1115 INF keys; combat instruction table source has empty STINKY rows. Accepted state/derived-session filtering and actual visible Stink gameplay are unresolved. This is neither globally unused nor a ready complete visible menu option.'),
      dict(id='wins_first_to_target',keys=['GAME_WINS_'+n+'_SUB' for n in ['ONE','TWO','THREE','FOUR','FIVE']],status='context_ready',finding='Descriptions say FIRST to win1..5 rounds. NUMBER_OF_WINS enum values are numeric labels, not preset total match length or best-of1..5.'),
      dict(id='saving_progress_not_success',keys=['IDS_OPTIONS_SUBTITLE_SAVING'],status='context_ready',finding='Code sets screen state4 and invokes the subtitle factory with Saving Options. This is in-progress status, not completed persistence, a menu category, or permission to save. Lower serialization/disk completion not fully reconstructed.'),
      dict(id='protected_and_dynamic_types',keys=[],status='factual_boundary',finding='10 icon-only records,5 numerical labels,4 configuration identifiers and3 built-in music titles are accounted separately, not silently translated or excluded. Configuration FOUR has a source string but no membership in the inspected three-item enum. Built-in labels do not exhaust user custom soundtrack text. See dynamic report for exact producer and persistence boundaries.'),
      dict(id='three_counter_lessons',keys=['IDS_COMBAT_SUBTITLE_COUNTER','IDS_COMBAT_SUBTITLE_FAST','IDS_COMBAT_SUBTITLE_RECOVER'],status='context_only_constraint',finding='COUNT counters before red unblockable hit; FAST interrupts during a simple combo using fast attack; RECOVER attacks just after the enemy three-hit combo. Menu shorthand does not override complete lesson timing. No fixed physical buttons may replace action tokens.')]

def validate(d):
    require(d['summary']['primary_unselected_records']==82,'Primary count')
    primary=d['scope']['primary_keys_in_source_order'];require(len(set(primary))==82,'Primary uniqueness')
    rows={x['key']:x for x in d['records']};require(set(primary)<=set(rows),'Missing primary row')
    counts=collections.Counter(rows[k]['factual_type'] for k in primary)
    require(counts==dict(protected_action_icon_only=10,numeric_display_label=5,configuration_identifier_label=4,built_in_music_title_label=3,authored_prose_or_ui_label=60),'Factual type denominator')
    for k in primary:
        require(rows[k]['current_draft'] is None and rows[k]['pending_draft_context_only'] is None,'Current overlap')
        for l,x in rows[k]['languages'].items():
            s=x['source'];raw=(s['prefix']+s['raw_value']+s['suffix']).encode('utf-16le')
            require(raw.hex()==s['raw_line_hex'] and sha(raw)==x['raw_line_sha256'],'Protected source mismatch')
    require(primary==[x['key'] for x in d['records'] if x['role']=='primary_unselected'],'Primary source order')
    require(all(a['source_record_index']<z['source_record_index'] for a,z in zip(d['records'],d['records'][1:])),'Context source order')
    for k in primary:
        if k.startswith('IDS_ACTION_BUTT_'):require(re.fullmatch(r'\\[jahfsrgbtx]',rows[k]['languages']['en']['source']['raw_value']) is not None,'Icon changed to literal button')
        if category(k)=='numeric_display_label':require(rows[k]['languages']['en']['source']['raw_value'] in ['1','2','3','4','5'],'Numeric label changed')
    require(d['summary']['primary_overlap_with_pending']==0,'Pending overlap')
    for prop,mapping in d['subtitle_producer']['mappings'].items():
        for x in mapping:require(x['key']==subtitle_model(prop,x['value']),'Subtitle mapping changed')
    require(d['enum_declarations']['COMBAT_RULE']['tokens'][2]=='COMBAT_RULE_STINKY','Stinky lost')
    require('CONTROLLER_CONFIG_FOUR' not in d['enum_declarations']['CONTROLLER_CONFIG']['tokens'],'Config4 falsely declared')
    require(rows['FILM_EFFECT_80S']['languages']['en']['source']['raw_value']=='None','80S misinterpretation')
    require(rows['COOL_CAMERA_FULL']['languages']['en']['source']['raw_value']=='Gratuitous','Cool full misinterpretation')
    taunt=next(x for x in d['corrected_full_training_context']['semantic_questions'] if x['id']=='taunt_threshold')
    require('IDS_INSTRUCT_VAR_NINJA_3' in taunt['evidence_keys'] and 'IDS_INSTRUCT_VAR_LAM_3' not in taunt['evidence_keys'],'Missing mandatory taunt erratum')
    require(not d['runtime_verified'] and not d['translation_authored'],'Improper claim')
    require(all(not x['translation_eligible'] for x in d['records'] if x['role']=='primary_unselected'),'Package cannot approve translations')
    require(all(x['semantic_context_status']=='held_for_identified_question' for x in d['records'] if x['key'] in ['IDS_ACTION_TITLE','CONTROLLER_CONFIG_FOUR','COMBAT_RULE_STINKY_SUB','FILM_EFFECT_50S_SUB']),'Unresolved context promoted')

def markdown(d):
    lines=['# Settings and control source context001','','Source-only evidence. No Korean draft or product change. No UI or runtime operation.','',
       '## Exact scope','',f"82 unselected primary records against frozen catalog013/668; disjoint from epilogue64 and training-menu21. {d['summary']['context_records']} supporting records are context only.",
       '10 protected icon-only +5 numeric labels +4 configuration labels +3 built-in music titles +60 prose/UI labels =82. These categories do not authorize untranslated-release exclusions.','',
       '## Findings that change interpretation','',
       '- FILM_EFFECT_80S is None, not an Eighties mode. The Blob allusion is retained as unresolved naming/adaptation context.',
       '- COOL_CAMERA_FULL is English Gratuitous / Shed Loads, not a free-of-charge feature. No invented slow-motion or camera-cut behavior.',
       '- Stinky is actual COMBAT_RULE enum index2 and a direct subtitle branch, but complete visible-option acceptance is unresolved; its label is missing from this source table.',
       '- The controller source has A/B/C/D labels, but the inspected configuration enum contains only ONE/TWO/THREE. Do not conflate identifiers with physical buttons.',
       '- Numeric win goals mean first to win N rounds, not best-of N.',
       '- Boolean YES/NO subtitle pairs intentionally contain identical questions. Zoom is in-and-out allowance; guidance and commentary volume are distinct.',
       '- Custom soundtracks are a separate user-string input/display/persistence boundary. Three built-in localized titles are not their full character repertoire.',
       '- Saving Options is in-progress subtitle status, not proof of completed persistence.','',
       '## Mandatory training correction','',d['corrected_full_training_context']['prominent_notice'],
       'The complete corrected training view is bound in JSON. Three counter/menu lessons remain distinct. Action tokens stay remappable; default manual buttons are not replacement text.','',
       '## Consumer chain','',
       'FES property -> exact GameOptions/GameConfig descriptor -> Enum or Bool reader -> current value -> explicit 0x154BE0 property/value subtitle branch -> TOGGLE virtual getter0x1560C0 -> SCREEN subtitle factory0x140B50 -> style3/SIMPLE.',
       'Explicit subtitle and lock branches have priority over generated subtitle. Enum values use keyed labels through0x155DF0/styles11,13 ORNATE. Toggle titles use10,12 ORNATE. Source declaration order is not a style index.',
       'Film reward29 uses FILM_EFFECT_UNLOCK as title field+8, style39/ORNATE; *_S success prose is a separate field+16 and SIMPLE subtitle route.',
       'Exact dynamic ACTION/controller/music routes and custom soundtrack limits are in dynamic_routes/report.json. It is bound by hash and embedded in the main JSON.',
       'Conditional source joins require valid entered state, retained objects, accepted values, allocations and loaded resources. No text capacity follows from FES texture boxes, key byte limits or source lengths.','',
       '## Complete logical screens','']
    for s in d['complete_screen_units']:
        lines.append('- '+s['path']+': '+', '.join(str(x) for x in s['source_option_order']))
    lines+=['','## Per-unit semantic readiness','']
    for x in d['semantic_findings']:
        lines.extend(['- '+x['id']+' ['+x['status']+']: '+x['finding']])
        if x.get('question'):lines.append('  Open: '+x['question'])
    lines+=['','Readiness here is context readiness only, not wording approval, mechanical eligibility or release acceptance. Unknown units stay held while independent units can continue.','',
       '## Exact primary source order','']+['- '+k for k in d['scope']['primary_keys_in_source_order']]
    lines+=['','## Reproduce','',
       'python -B work/settings_control_context_001/build_context.py --check',
       'python -B work/settings_control_context_001/test_context.py','',
       '--write refuses existing reports. --check re-extracts source rows and original ISO member slices, verifies immutable input hashes and bounded XBE bytes, and compares exact output. Negative tests mutate only in-memory copies. Original ISO is checked at the named member extents, not rehashed in full.',
       'No live README/STATUS pins, canonical catalog, translation wording, fonts, game data or saves were modified.']
    return ('\n'.join(lines)+'\n').encode('utf8')

def outputs(d):
    return {HERE/'context.json':jb(d),HERE/'context.md':markdown(d),HERE/'source_guards.json':jb(dict(inputs=d['inputs'],external_read_only_inputs=d['external_read_only_inputs']))}
if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    d=build();out=outputs(d)
    if a.write:
        require(not any(p.exists() for p in out),'Refusing existing output')
        for p,raw in out.items():
            with p.open('xb') as f:f.write(raw)
    if a.check:
        for p,raw in out.items():require(p.read_bytes()==raw,'Reproduction differs: '+str(p))
    print(json.dumps(dict(summary=d['summary'],outputs={str(p.relative_to(ROOT)):sha(raw) for p,raw in out.items()},verified=a.check),indent=2))
