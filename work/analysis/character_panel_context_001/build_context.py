"""File-only character-panel context. Create-only outputs; --verify writes nothing."""
from pathlib import Path
import argparse, copy, hashlib, json, re, struct
import capstone

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
MANUAL = Path(r'C:\Users\akuma\AppData\Local\Temp\kungfu_name_research_wduq2c4a')
XBE_SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
PDF_SHA = '828a0cacca6eccb1fb07a803481f11ebd86516d102b70ddac52165821825307a'
ACTORS = [
 ('LAM','LAM','lam','lam','001'), ('NINJA','NINJA','nin','nin','001'),
 ('CHOP','CHOP','cho','cho','001'), ('SPANKY','SPANKY','spa','candi','002'),
 ('LUCY','LUCY','luc','luc','001'), ('CHIKI','MONKEY','chi','chi','002'),
 ('CAPTAIN','CAPTAIN','cap','cap','002'), ('XUITAN','XUI','xui','xui','001'),
 ('ANG_WU','SHAO','ang','shao','002')]
LABELS = ['IDS_SC_TITLE_NAME','IDS_SC_TITLE_STYLE','IDS_SC_TITLE_SPECIAL']
KEYS = LABELS + [f'IDS_SC_{"CAPTAIIN" if tok=="CAPTAIN" and role=="SPECIAL" else tok}_{role}'
                for _,tok,_,_,_ in ACTORS for role in ['STYLE','SPECIAL']]
RANGES = [
 ('fes_cursor_dispatch',0x14e340,0x14e3e1),
 ('cursor_factory',0x150840,0x15085e),
 ('cursor_constructor_vtable',0x13b810,0x13b820),
 ('cursorusage_attribute',0x13bdc9,0x13bdef),
 ('cursorusage_enum',0x13c390,0x13c3ef),
 ('option_gamevalue_attribute',0x14999f,0x1499d3),
 ('gamevalue_actor_zero_destination',0x163302,0x163313),
 ('gamevalue_actor_one_destination',0x16359b,0x1635ac),
 ('gamevalue_actor_mapping',0x1635ac,0x1636e3),
 ('selected_option_store',0x13d114,0x13d122),
 ('selection_refresh',0x13d328,0x13d335),
 ('single_character_branch',0x13e790,0x13e7a8),
 ('panel_create',0x13f390,0x13f56e),
 ('panel_position',0x13f570,0x13f663),
 ('panel_reposition_call',0x13eb39,0x13eb3f),
 ('char_style_loader',0x137dd7,0x137e13),
 ('char_style_indices',0x1384f5,0x13854c),
 ('string_text_factory',0x137fd0,0x138055),
 ('text_constructor',0x136af0,0x136de7),
 ('scale_prefix',0x136e50,0x136eb8),
 ('text_layout',0x1376f0,0x137ace),
 ('text_metrics',0x137330,0x1374d9),
 ('text_pixel_translation',0x137160,0x1371a0),
]
NOTES = {
 'LAM': {
  'style': 'Agile Panda is an animal/metaphorical martial-art label. Agile denotes nimbleness; do not reverse it to lazy/clumsy or assert a real martial-arts school. No specific panda allusion is established.',
  'special': 'Flaming Orbs of Righteousness combines plural burning spheres with an elevated moral epithet. The manual poster and p.21 show luminous spheres near Sho-Yu, but neither prints this technique name. Imagery is not proof of projectile count, damage, homing or invulnerability.',
  'review_questions': ['Keep the pompous moral epithet and plural orbs; adaptation of the humorous grand name needs human review.']},
 'NINJA': {
  'style': 'Studied Silence means deliberately cultivated or practiced silence, not silence of a student or a requirement to study. DE Einstudierte Stille and FR Silence étudié support the deliberate/practiced sense.',
  'special': 'Invincible Star of Destruction is a grandiose named move. The poster shows a throwing star, but this is still imagery rather than a traced animation. Invincible modifies the star in the title; it does not prove that the player becomes invulnerable. FR omits invincible and DE changes it to final/ultimate destruction; neither authorizes omitting the EN modifier.',
  'review_questions': ['A weapon/star sense is visually supported; exact runtime effect and any additional joke are unverified.']},
 'CHOP': {
  'style': 'Iron Destiny is a figurative martial-art style name. Do not substitute a real school, metal weapon name or manual poster title.',
  'special': 'Winged Howl of Youth preserves a flying/winged qualifier, a howl, and youth. The whole actor is Chop & Styx; the bio establishes father and son. This supports considering the child referent but does not prove which participant howls, transforms or flies. FR and DE retain the winged/youth/howl components.',
  'review_questions': ['Youth can denote youthfulness or the young person in this paired actor. Do not decide a precise child attack mechanism from the label or poster alone.']},
 'SPANKY': {
  'style': "Kitten's Cradle of Fortitude is intentionally elaborate and mixes a diminutive cat, cradle and courage/fortitude. Cat's cradle (including a string/yo-yo association) is an allusion candidate, not a confirmed referent. The manual shows yo-yos and skates but supplies no equivalent technique name. DE retains kitten/cradle/fortitude; FR Courage du tigre substantially replaces it, so French must not control the EN wording.",
  'special': 'The Pink Tornado is a colorful metaphorical move name. Candi poster imagery includes circular trails, but this is not proof of a tornado entity, tornado damage, timing, or a spinning animation on this binary.',
  'review_questions': ['Preserving kitten/cradle imagery versus adapting a suspected cat\'s-cradle joke is a human semantic decision; no Korean draft is proposed here.']},
 'LUCY': {
  'style': 'Busta Chop is unchanged in FR/DE. Bust a chop and a hip-hop/name construction are candidates, not established etymologies. A specific Busta Rhymes reference is unconfirmed. Chop here must not silently become the other actor Chop & Styx.',
  'special': 'The Mowdown Sound joins mowing/cutting down enemies with sound and rhyme. A Motown Sound allusion is plausible from wording, but not verified. FR Glas du massacre and DE Der Klang des Niedermähens preserve violent/sound readings with different adaptations. Poster gun imagery supports a gun-associated persona, not exact shot count or a verified sound-based attack.',
  'review_questions': ['Both stylistic wordplay and possible music references can change Korean adaptation. Keep the hypotheses separate from confirmed label meaning.']},
 'CHIKI': {
  'style': 'Mad Monkey Kung Fu names a deliberately wild/mad Monkey style. The source actor is Monkey, with existing manual-based Korean name draft 손오공. That naming draft does not license importing real mythological martial arts or backstory.',
  'special': 'Thunderbolt of Immortality combines lightning/thunderbolt with immortality. The bio makes Monkey immortal as punishment. This is character context, not a claim that the move grants immortality. Poster lightning is static documentary imagery, not runtime verification.',
  'review_questions': ['Keep immortality attached to the named move without inventing a gameplay buff or mythology.']},
 'CAPTAIN': {
  'style': 'Los Carnes Muertos is the exact EN and DE string. It resembles Spanish dead meat/flesh but is grammatically nonstandard (carne is feminine and the article/adjective are masculine). FR substitutes Caramba. Preserve the source anomaly; do not silently correct Spanish or assert an established real wrestling style. Food, wrestling and dead-meat threat wordplay are candidates.',
  'special': 'Shadow of the Shaking Rump uses rump/buttocks, shaking and shadow in a pompous title. FR croupe and DE Hinterteil support the body-part sense. The poster shows a leaping wrestler, but not a proven landing, butt attack, shadow entity or camera effect.',
  'review_questions': ['Decide treatment of deliberately/non-deliberately broken Spanish and dead-meat joke through human review. The exact key typo CAPTAIIN is structural and must remain.']},
 'XUITAN': {
  'style': 'Vengeful Charity deliberately juxtaposes revenge with charity/mercy. FR Charité vengeresse and DE Rachsüchtige Barmherzigkeit preserve this contrast. Do not turn Charity into a named woman or replace the contradiction with pure revenge.',
  'special': 'Blades of Fanatical Vengeance fits the blade-edged hand fans pictured in the manual and the bio revenge motive. Fanatical may carry fan wordplay, but its exact intent is unconfirmed. Existing bio Her fans remains a separate admirers/weapon ambiguity. The poster is not a technique-name list or proof of throw count.',
  'review_questions': ['Preserve fanaticism/revenge and consider the fan pun without importing an unapproved invented Korean double meaning.']},
 'ANG_WU': {
  'style': 'Mouth Frothing, Arms Flailing is a comic physical description rather than a conventional formal martial-art school. The director is Shao Ting, not a separate Ang Wu. DE anger-foaming supports a furious reading; FR Bouche frivole changes the mouth image and is not controlling. No medical diagnosis is implied.',
  'special': 'Ego Blast refers to self-importance/ego in a bombastic move name. Do not equate it to a soul, psychic mechanism or a proven radial attack. The bio eccentric-director persona is context, not a gameplay trace.',
  'review_questions': ['The character comedy should remain without turning a label into a mechanics instruction.']},
}

def sha(b): return hashlib.sha256(b).hexdigest()
def js(b): return json.loads(b.decode('utf-8-sig'))
def dump(j): return (json.dumps(j,ensure_ascii=False,indent=2)+'\n').encode('utf-8')

def build():
    inputs={}
    def read(path):
        f=Path(path) if Path(path).is_absolute() else ROOT/path
        b=f.read_bytes(); key=str(f.relative_to(ROOT)).replace('\\','/') if f.is_relative_to(ROOT) else str(f)
        if key in inputs: assert inputs[key]['sha256']==sha(b)
        inputs[key]={'path':key,'sha256':sha(b),'size':len(b)}
        return b
    manifest=js(read('work/analysis/jam_containers.json'))['containers']; containers={}
    def member(path):
        path=Path(path); raw=read(path); group=path.parent.name+'.group'
        c=next(c for c in manifest if c['container']==group)
        if group not in containers:
            containers[group]=read('extracted/disc/'+group); assert sha(containers[group])==c['sha256']
        m=next(m for m in c['members'] if m['name']==path.name)
        assert raw==containers[group][m['offset']:m['offset']+m['size']]
        return raw,{'path':str(path).replace('\\','/'),'sha256':sha(raw),'size':len(raw),'container':group,'container_sha256':c['sha256'],'container_offset':m['offset']}
    def rawtable(lang):
        b,prov=member(f'extracted/jam/global_{lang}/strings.inf'); assert b[:2]==b'\xff\xfe'
        offset=2; records={}; rebuilt=b[:2]
        for line in b[2:].decode('utf-16le').splitlines(keepends=True):
            lb=line.encode('utf-16le'); rebuilt+=lb
            m=re.fullmatch(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',line,re.S)
            if m:
                key=m['key']; assert key not in records
                records[key]=dict(id=f'global_{lang}:'+key,key=key,line_offset=offset,line_size=len(lb),raw_line_hex=lb.hex(),raw_value=m['value'],prefix=m['prefix'],suffix=m['suffix'])
            offset+=len(lb)
        assert rebuilt==b
        return records,prov
    tables={}; source_files={}
    for lang in ['en','fr','de']: tables[lang],source_files[lang]=rawtable(lang)
    baseline=js(read('workspace/text/source/global_en_strings.json'))
    base={r['key']:r for r in baseline['records']}
    for key in KEYS+[f'PLAYER_{a[0]}' for a in ACTORS]: assert tables['en'][key]==base[key]
    xbe=read('extracted/disc/default.xbe');assert sha(xbe)==XBE_SHA
    u=lambda o:struct.unpack_from('<I',xbe,o)[0]
    sections=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
    def off(v):
        s=next(s for s in sections if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
    def data(v,n):return xbe[off(v):off(v)+n]
    def cstr(v):return xbe[off(v):].split(b'\0',1)[0].decode('ascii')
    def dt(v,n):return dict(va=hex(v),file_offset=off(v),raw_hex=data(v,n).hex(),sha256=sha(data(v,n)))
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32); evidence=[]
    for name,a,z in RANGES:
        blob=data(a,z-a); ins=list(cs.disasm(blob,a)); assert sum(i.size for i in ins)==len(blob),(name,hex(a),hex(z))
        evidence.append(dict(id=name,**dt(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
    vt=struct.unpack('<12I',data(0x2ee45c,48)); assert vt[3]==0x13bc80
    table=dt(0x3602c8,9*12); table['rows']=[]
    for i,(actor,token,bio,short,rev) in enumerate(ACTORS):
        keys=[cstr(v) for v in struct.unpack('<3I',data(0x3602c8+12*i,12))]
        expected=['PLAYER_'+actor,'IDS_SC_'+token+'_STYLE','IDS_SC_'+('CAPTAIIN' if actor=='CAPTAIN' else token)+'_SPECIAL']
        assert keys==expected;table['rows'].append(dict(actor_index=i,actor=actor,keys=keys,**dt(0x3602c8+12*i,12)))
    headers=dt(0x360334,12);headers['keys']=[cstr(v) for v in struct.unpack('<3I',data(0x360334,12))];assert headers['keys']==LABELS
    offsets=dt(0x360340,24);offsets['floats']=list(struct.unpack('<6f',data(0x360340,24)))
    styles={}; metrics={}
    for lang in ['en','fr','de']:
        raw,prov=member(f'extracted/jam/global_{lang}/fontstyle.txt');s={}
        for name,idx in [('STYLE_CHAR_DETAILS_TITLE',34),('STYLE_CHAR_DETAILS_NAME',35),('STYLE_CHAR_DETAILS',36)]:
            m=re.search(rb'CFontStyleTemplate '+name.encode()+rb'\s*\{[^}]+}',raw); assert m
            block=m[0].decode('ascii');s[name]=dict(style_index=idx,source=prov,byte_offset=m.start(),raw_hex=m[0].hex(),block=block,sha256=sha(m[0]),font=re.search(r'Font \( FONT (\w+) \)',block)[1],scale=float(re.search(r'FontScale \( ([0-9.]+) \)',block)[1]))
        styles[lang]=s
        ab,abcprov=member(f'extracted/jam/global_{lang}/fe_font_ornate.abc');count=struct.unpack_from('<I',ab,24)[0];assert len(ab)==28+count*24
        glyphs={}
        for i in range(1,count):
            bearing,quad,advance,code=struct.unpack_from('<hhhH',ab,28+24*i+16);glyphs[code]=(bearing,quad,advance)
        metrics[lang]={'source':abcprov,'metric_height':struct.unpack_from('<I',ab,4)[0],'glyphs':glyphs}
    font_report=js(read('work/analysis/font_asset_loading_001.json'));assert font_report['source_xbe_sha256']==XBE_SHA
    font_report_ref=copy.deepcopy(inputs['work/analysis/font_asset_loading_001.json'])
    names=js(read('workspace/text/translation/character_names_draft_002.json'));nameby={e['id']:e for e in names['entries']}
    name_review=js(read('work/analysis/character_names_review_002.json'))
    context1=js(read('work/analysis/character_bio_context_001.json'));context2=js(read('work/analysis/character_bio_context_002.json'))
    read('workspace/text/source/frontend_en_longtext_001.json')
    bios={}
    for actor,token,bio,short,rev in ACTORS:
        draftpath=f'workspace/text/translation/bio_{short}_draft_{rev}.json';reviewpath=f'work/analysis/bio_{short}_review_{rev}.json'
        draft=js(read(draftpath));review=js(read(reviewpath));langs={}
        for lang in ['en','fr','de']:
            raw,prov=member(f'extracted/jam/front_end_{lang}/specialcasttext{bio}.inf'); assert raw[:2]==b'\xff\xfe'
            langs[lang]=dict(source=prov,raw_hex=raw.hex(),text=raw[2:].decode('utf-16le'))
        bios[actor]=dict(biography_code=bio,source_by_language=langs,draft=dict(reference=copy.deepcopy(inputs[draftpath]),artifact=draft,prose_hashes=[dict(wording_id=e.get('wording_id'),context_unit_id=e.get('context_unit_id'),utf8_sha256=sha(e['draft_prose'].encode('utf-8'))) for e in draft['entries']]),review=dict(reference=copy.deepcopy(inputs[reviewpath]),artifact=review))
    fes=[]
    for lang in ['en','fr','de']:
        for f in sorted((ROOT/f'extracted/jam/front_end_{lang}').glob('*.fes')):
            raw=f.read_bytes()
            if b'CURSOR_USAGE_SINGLE_CHAR' not in raw:continue
            raw,prov=member(f.relative_to(ROOT));text=raw.decode('latin-1');objects=[]
            for m in re.finditer(r'<(SCREEN|OPTION|CURSOR)\b[^>]*>',text,re.S):
                attrs=dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"',m[0]));tag=m[1]
                if tag=='SCREEN' or (tag=='CURSOR' and attrs.get('cursorusage')=='CURSOR_USAGE_SINGLE_CHAR') or (tag=='OPTION' and attrs.get('gamevalue','').startswith('PLAYER_')):
                    objects.append(dict(tag=tag,attributes=attrs,byte_offset=m.start(),line=text.count('\n',0,m.start())+1,raw_tag=m[0],raw_hex=raw[m.start():m.end()].hex()))
            fes.append(dict(source=prov,objects=objects))
    assert len(fes)==15
    rows=[]
    for key in KEYS:
        langs={}
        for lang in ['en','fr','de']:
            r=copy.deepcopy(tables[lang][key]);value=r['raw_value'];body=value[5:] if value.startswith('<0.9>') else value
            prefix_tokens=re.findall(r'<[^>]*>',value);assert prefix_tokens==([] if key in LABELS else ['<0.9>'])
            assert '\\' not in value and '\n' not in value and '\r' not in value
            scale=styles[lang]['STYLE_CHAR_DETAILS_TITLE' if key in LABELS else 'STYLE_CHAR_DETAILS']['scale']*(1 if key in LABELS else 0.9)
            g=metrics[lang]['glyphs'];missing=[c for c in body if ord(c) not in g];assert not missing
            r.update(source_file=source_files[lang],raw_line_sha256=sha(bytes.fromhex(r['raw_line_hex'])),value_utf16le_hex=value.encode('utf-16le').hex(),value_utf16le_sha256=sha(value.encode('utf-16le')),prose_body=body,prose_utf8_sha256=sha(body.encode('utf-8')),controls=[dict(token=t,utf16le_hex=t.encode('utf-16le').hex(),policy='preserve_exact_prefix_in_this_package') for t in prefix_tokens],source_utf16_units=len(value.encode('utf-16le'))//2,source_metric=dict(effective_scale=scale,advance_width=sum(g[ord(c)][0]+g[ord(c)][2] for c in body)*scale,source_only_not_capacity=True))
            langs[lang]=r
        rows.append(dict(id='global_en:'+key,key=key,languages=langs,status='untranslated_context_only',draft_text=None))
    units=[]
    for i,(actor,token,bio,short,rev) in enumerate(ACTORS):
        keys=table['rows'][i]['keys'];namekey=keys[0]
        units.append(dict(unit_id='character_panel/'+actor,actor_index=i,name_style_special_keys=keys,labels=LABELS,consumption_order=[LABELS[0],namekey,LABELS[1],keys[1],LABELS[2],keys[2]],name_source_by_language={lang:copy.deepcopy(tables[lang][namekey]) for lang in ['en','fr','de']},existing_name_draft=copy.deepcopy(nameby['global_en:'+namekey]),existing_short_name_draft=copy.deepcopy(nameby[f'global_en:IDS_PLAYER_{actor}_SHORT']),biography_link=actor,semantic_context=NOTES[actor]))
    pdf=read(MANUAL/'Kung_Fu_Chaos_2003_Microsoft_KR.pdf');assert sha(pdf)==PDF_SHA
    image_evidence=[]
    for filename,pages in [('cast-03.png',[2,3]),('cast-04.png',[4,5]),('cast-05.png',[6,7]),('names-06.png',[8,9]),('names-07.png',[10,11]),('menu-08.png',[12,13]),('combat-12.png',[20,21])]:
        b=read(MANUAL/filename);image_evidence.append(dict(path=str(MANUAL/filename),sha256=sha(b),printed_pages=pages,inspection='full spread viewed as local image; not a game screenshot'))
    manual_terms=js(read('work/analysis/manual_combat_terms_001.json'))
    # Read-only source-layer check is supplementary because the PDF has an incomplete text layer.
    from pypdf import PdfReader
    pdfreader=PdfReader(MANUAL/'Kung_Fu_Chaos_2003_Microsoft_KR.pdf')
    textpages=[page.extract_text() or '' for page in pdfreader.pages]
    exact_hits={tables['en'][k]['raw_value'].removeprefix('<0.9>'):[i+1 for i,t in enumerate(textpages) if tables['en'][k]['raw_value'].removeprefix('<0.9>') in t] for k in KEYS if k not in LABELS}
    context=dict(schema_version=1,package_id='character-panel-context-001',kind='source_bound_context_not_translation_or_build_input',runtime_verified=False,created_date='2026-11-07',scope=dict(new_panel_entries=21,shared_labels=3,style_special_entries=18,whole_character_units=9,existing_name_context_entries=18,biographies=9,languages=['en','fr','de']),source_authority='Exact target English controls meaning; same-disc FR/DE supply comparison evidence only. Korean archival manual supplies attested names/generic terms but no adopted technique translations.',source_records=rows,whole_units=units,xbe=dict(source_sha256=XBE_SHA,actor_table=table,label_table=headers,panel_x_offset_table=offsets,cursor_vtable=dict(**dt(0x2ee45c,48),entries=[hex(v) for v in vt]),instruction_evidence=evidence),font_styles=styles,font_assets={lang:{k:v for k,v in metrics[lang].items() if k!='glyphs'} for lang in metrics},font_asset_consumer_reference=font_report_ref,fes_paths=fes,existing_context=dict(names_artifact=names,names_review=name_review,bio_context_001=context1,bio_context_002=context2,biographies=bios),manual=dict(source_url='https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR',pdf_path=str(MANUAL/'Kung_Fu_Chaos_2003_Microsoft_KR.pdf'),pdf_sha256=PDF_SHA,part_number='X09-42043',pdf_spreads=len(textpages),images=image_evidence,exact_english_technique_textlayer_hits=exact_hits,generic_attestation=dict(printed_pages=[20,21],heading='필살기',quote='각 캐릭터는 저마다 특유한 필살기가 있습니다.',scope='Generic special/super attack concept, not an attestation of the exact panel heading or any individual technique name.'),absence='No individual style/special label is printed in the inspected character posters (pp.4-11), main-menu spread (pp.12-13), or taunt/special explanation (pp.20-21). No exact EN technique label found in the incomplete PDF text layer. This does not prove absence from every Korean edition/source.',poster_caution='All eight cast pages are film-poster material. Their slogans and large poster titles must not be promoted to translations of IDS_SC_* style/special labels. Shao Ting is named in the script/director material, not given a technique glossary.',revision_limit='Third-party archival reproduction of Korean Microsoft manual; byte-exact correspondence to target executable/revision is unproven.',prior_combat_evidence_reference=copy.deepcopy(inputs['work/analysis/manual_combat_terms_001.json'])),consumer_findings=[
      'FES CURSOR dispatch calls 0x150840, which allocates 0x1c4 and calls 0x13b810. Constructor writes vtable 0x2ee45c; slot +0x0c resolves to attribute handler 0x13bc80.',
      'cursorusage is matched at 0x13bdc9; CURSOR_USAGE_SINGLE_CHAR sets cursor+0x88=1 at 0x13c3c3. Selection refresh 0x13d328 calls 0x13e790, which dispatches usage 1 to panel creator 0x13f390.',
      'OPTION gamevalue passes OPTION+0x184 as the destination to 0x1632c0. Its string mappings establish LAM=0, NINJA=1, CHOP=2, SPANKY=3, LUCY=4, CHIKI=5, CAPTAIN=6, XUITAN=7, ANG_WU=8. Selection stores OPTION at cursor+0x8c (0x13d116).',
      'Creator reads selected OPTION+0x184, multiplies by 3, then indexes the 9x3 table at 0x3602c8. It appends label then value for three iterations. The table therefore supplies complete name/style/special units.',
      'Three shared labels use style index 34; full character name index 35; style and special values index 36. Loader stores the templates at manager+0xf4,+0xf8,+0xfc. Text factory 0x137fd0 uses manager+0x6c+4*index, resolves the key and constructs the text.',
      'All three styles use ORNATE. English scales are 0.55 (label), 0.8 (full name), 0.6 (detail). The prefix parser consumes the first five UTF-16 units of <0.9> and multiplies the current scale by 0.9. Every 18 style/special value has it in EN/FR/DE, giving English effective scale approximately 0.54.',
      'Creation initializes each text rectangle to [0,0,640,480], calls shared layout, then positions six objects from cursor position with fixed offsets. The CURSOR texture width=512,height=256 is not by itself a confirmed text capacity. Shared layout is not an automatic word wrapper or shrink-to-fit routine.',
      'Position code uses six X offsets [7,-200,-32,-32,-32,-32], base X=cursor.x*640+270, base Y=cursor.y*480-70, inter-entry Y=18 and extra inter-pair Y=6. It translates using each text object rectangle midpoint. At stored cursor (0.5,0.61), unrounded anchors are X=[597,390,558,558,558,558], Y=[222.8,240.8,264.8,282.8,306.8,324.8]. These are code-derived placement anchors, not visual bounding boxes.',
      'Locked/unavailable object flags and a separate manager flag can suppress creation (0x13f3b4..0x13f3e0). Runtime routes, lock states, transitions, animation and rendered Hangul are not observed.'
    ],constraints=dict(protected_token='<0.9>',token_policy='Preserve exactly at value start for all 18 details; labels have no prefix. Do not introduce backslash, brace, newline or other markup under this narrow context policy.',observed_source_usage='Source metric widths are recorded per exact EN/FR/DE entry. These are observations, not maximum capacity or approved Korean limits.',confirmed_consumer_geometry='Full initial text rectangle 640x480 and fixed six-object positioning; no independent 512-pixel panel-text width is proven.',unresolved=['Exact Korean physical fit/readability and glyph coverage for this panel.', 'Visual safe area after translation and clipping/overlap with adjacent portrait/name/details on all transitions.', 'Any undiscovered overrides or additional runtime consumers.', 'Specific technique animation behavior, damage, target selection, sounds and effects.'],translation_gate='No Korean prose is authored. Literal label semantics and actor mapping are established; flagged puns/referents require explicit translation judgment. Do not claim distribution eligibility from this context.'),preservation=dict(existing_translations_edited=False,canonical_edited=False,readme_status_edited=False,assets_or_iso_edited=False,ui_emulator_process_window_input_operations=False))
    # Hash exact text in all linked existing authored entries without selecting/changing it.
    context['existing_context']['name_prose_hashes']=[dict(id=e['id'],wording_id=e.get('wording_id'),utf8_sha256=sha(e['draft_text'].encode('utf-8'))) for e in names['entries']]
    # Recheck every file used after analysis; no existing data is written.
    for info in inputs.values():
        f=Path(info['path']) if Path(info['path']).is_absolute() else ROOT/info['path']
        assert sha(f.read_bytes())==info['sha256'],info['path']
    context['inputs']=[inputs[k] for k in sorted(inputs)]
    return context

def validate(c):
    assert len(c['source_records'])==21 and {r['key'] for r in c['source_records']}==set(KEYS)
    assert len(c['whole_units'])==9 and len(c['existing_context']['biographies'])==9
    assert c['runtime_verified'] is False
    for r in c['source_records']:
        assert r['id']=='global_en:'+r['key'] and r['draft_text'] is None
        for lang,e in r['languages'].items():
            raw=bytes.fromhex(e['raw_line_hex']);assert sha(raw)==e['raw_line_sha256']
            assert (e['prefix']+e['raw_value']+e['suffix']).encode('utf-16le')==raw
            assert e['id']==f'global_{lang}:'+r['key'] and e['key']==r['key']
            assert e['raw_value'].encode('utf-16le').hex()==e['value_utf16le_hex']
            assert sha(e['prose_body'].encode('utf-8'))==e['prose_utf8_sha256']
            assert [x['token'] for x in e['controls']]==([] if r['key'] in LABELS else ['<0.9>'])
            assert e['raw_value']==('' if r['key'] in LABELS else '<0.9>')+e['prose_body']
    for unit in c['whole_units']:
        assert unit['name_style_special_keys']==c['xbe']['actor_table']['rows'][unit['actor_index']]['keys']
    return True

def markdown(c):
    lines=['# Character panel context 001','',
      '**21 undrafted source rows: 3 shared field labels and 18 style/special values, grouped with nine existing full names. No Korean prose drafted.**','',
      'File-only context evidence. All outputs are isolated in this directory. Existing translations, source assets, canonical data, README/STATUS and ISO are unchanged. No emulator, UI, windows, focus, input or running-process operations occurred.','',
      '## Source and actual consumer','',
      f"Original XBE SHA-256: `{XBE_SHA}`. The source JSON includes complete EN/FR/DE records/raw bytes, exact source and existing prose hashes, all nine biography sources and current drafts/reviews, FES object tags, style blocks and bounded disassembly.",'']
    lines += ['- '+s for s in c['consumer_findings']]
    lines += ['', '## Shared fields', '']
    for r in c['source_records'][:3]:
        lines.append(f"- `{r['key']}`: "+' | '.join(f"{lang.upper()}: {e['raw_value']}" for lang,e in r['languages'].items()))
    lines += ['', '## Nine whole character units', '']
    bykey={r['key']:r for r in c['source_records']}
    for unit in c['whole_units']:
        actor=unit['unit_id'].split('/')[-1];name=unit['name_source_by_language']['en']['raw_value'];lines += [f'### {unit["actor_index"]}: {actor} / {name}', '']
        lines.append('Full name, style and special are one logical panel unit. Existing Korean name/prose remains an unapproved context artifact, not a new wording decision.')
        for role,key in zip(['Style','Special'],unit['name_style_special_keys'][1:]):
            lines += ['',f'**{role}: `{key}`**']
            lines += [f'- {lang.upper()}: `{e["raw_value"]}`' for lang,e in bykey[key]['languages'].items()]
            lines += ['',unit['semantic_context'][role.lower()]]
        lines += ['', 'Review: '+' '.join(unit['semantic_context']['review_questions']), '']
    lines += ['## Actual FES paths','']
    for f in c['fes_paths']:
        if '/front_end_en/' in f['source']['path']:
            lines.append('- `'+f['source']['path']+'` / SCREEN → CURSOR(cursorusage=CURSOR_USAGE_SINGLE_CHAR), linked to OPTION(gamevalue=PLAYER_*). Both outfit rows retain the same actor index.')
    lines += ['', 'These five English screens and their FR/DE counterparts are statically joined. Multi-character CURSOR_USAGE paths are different and are not silently included.', '', '## Manual evidence and its limits','',
      '[Korean manual reproduction](https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR), part X09-42043; PDF SHA-256 `'+PDF_SHA+'`.', '',
      'Printed pp.20-21 attest the generic heading **필살기** and the statement “각 캐릭터는 저마다 특유한 필살기가 있습니다.” This is relevant generic terminology, not proof that the exact UI heading Special Move was officially rendered that way, and not any named-technique translation.', '',
      c['manual']['absence'], '',c['manual']['poster_caution'], '',c['manual']['revision_limit'], '',
      'The poster imagery can corroborate props or a character motif. It does not prove the move’s exact animation, mechanical effect, or how a wordplay title must be translated. No new web search was used.', '',
      '## Constraints and remaining decisions','',
      '- Preserve every `<0.9>` prefix exactly. The key `IDS_SC_CAPTAIIN_SPECIAL` must retain the original double I.',
      '- Do not treat measured source width or the 512×256 cursor texture as a Korean capacity limit. Initial text rectangles and positioning are proven; visible safe width/overlap still needs later layout/runtime verification.',
      '- The large technique names are comic labels, not promises of gameplay mechanics. Literal text, imagery and actual animation evidence remain distinct.',
      '- Busta Chop / The Mowdown Sound, Kitten’s Cradle, malformed Spanish Los Carnes Muertos, Winged Howl’s youth referent, and possible fan wordplay are flagged for human adaptation judgment.',
      '- Source mappings are resolved. Korean wording selection, human review, layout approval, glyph coverage, runtime appearance and distribution eligibility remain open.', '',
      '## Reproduction','',
      'Run `python -B work/analysis/character_panel_context_001/build_context.py --verify` from the project root. It re-reads source files and original container slices, regenerates the JSON/Markdown in memory, checks exact existing artifact equality and rejects mutations to denominator, source identity/bytes, prefix controls and actor grouping. Verify mode writes no files.', '',
      'Created artifacts: `context.json`, `context.md`, `verification.json`, and this `build_context.py`. No translation asset or build input is produced.', '']
    return '\n'.join(lines).encode('utf-8')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify',action='store_true');args=ap.parse_args()
    c=build();validate(c)
    tests=[]
    for label,mut in [
      ('changed_denominator',lambda x:x['source_records'].pop()),
      ('changed_identity',lambda x:x['source_records'][3].update(key='IDS_SC_WRONG_STYLE')),
      ('changed_raw_bytes',lambda x:x['source_records'][3]['languages']['en'].update(raw_line_hex='00')),
      ('lost_scale_control',lambda x:x['source_records'][3]['languages']['en'].update(controls=[])),
      ('changed_prose_hash',lambda x:x['source_records'][3]['languages']['en'].update(prose_body='different')),
      ('wrong_actor_unit',lambda x:x['whole_units'][0].update(name_style_special_keys=x['whole_units'][1]['name_style_special_keys']))]:
        m=copy.deepcopy(c);mut(m)
        try:validate(m)
        except (AssertionError,ValueError):tests.append(dict(test=label,rejected=True))
        else:raise AssertionError('Mutation not rejected: '+label)
    blobs={'context.json':dump(c),'context.md':markdown(c)}
    verification=dict(status='PASS',mode='file_only_static_context',new_entries=21,whole_units=9,languages=3,bounded_code_ranges=len(RANGES),input_files_rechecked=len(c['inputs']),fes_files=15,biographies=9,all_container_slices_equal=True,existing_source_baseline_equal=True,negative_tests=tests,artifacts={k:dict(size=len(v),sha256=sha(v)) for k,v in blobs.items()},script_sha256=sha(Path(__file__).read_bytes()),runtime_verified=False,translation_authored=False)
    blobs['verification.json']=dump(verification)
    for name,blob in blobs.items():
        path=OUT/name
        if args.verify:assert path.read_bytes()==blob,name
        else:
            with path.open('xb') as f:f.write(blob)
            assert path.read_bytes()==blob
    print(json.dumps(verification,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
