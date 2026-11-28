"""Frozen review-only training-menu package. Does not output game assets."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import struct
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
REL = 'work/training_menu_package_001/'
HERE = ROOT / REL
AUTH = 'workspace/text/translation/training_menu_authored_001.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CTX = 'work/combat_training_context_001/combat_training_context_001.json'
ERR = 'work/combat_training_context_erratum_001/erratum.json'
CAT = 'workspace/text/reports/draft_worklist_013.json'
EPI = 'work/epilogue_rewards_package_001/draft.json'
LESSON = 'work/training_lessons_package_001/draft.json'
LESSON_CTX = 'work/training_lessons_package_001/context.json'
UI = 'work/analysis/ui_font_consumers_001.json'
XBE = 'extracted/disc/default.xbe'
STYLE = 'extracted/jam/global_en/fontstyle.txt'
HELPERS = ['workspace/scripts/preflight_draft_text_001.py',
           'workspace/scripts/prepare_translation_context.py',
           'work/combat_training_context_erratum_001/build_erratum.py']
CODE = [REL + name for name in ['serialize_package.py', 'test_package.py', 'README.md']] + HELPERS
FLAGS = dict.fromkeys(['human_approval', 'wording_approved', 'layout_approved',
    'presentation_approved', 'independent_review_completed', 'selected_for_build',
    'selected_for_product_build', 'selected_for_development_build',
    'selected_for_release_build', 'distribution_eligible', 'runtime_verified',
    'glyph_coverage_verified', 'layout_verified'], False)
PINS = {
 AUTH: '92079958af0b8b056a5d7cb1020d3ee2b135baa189ba1b9a85185a24c287252e',
 SOURCE: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
 CTX: 'ddd7b8515cd512d6b04d19e0c0c8f2c5a919cac0c3dd3b056633f6a6872686b6',
 ERR: 'c346e8fd514fd2849bcb81d319ea5bfd20935d3684f3009f394af0b59d725778',
 CAT: '8d28e99449d50e94b9c83289c97ca9174f222f688e007704cdfdc90797a71fb9',
 EPI: '642936f45549648dd8c1f7661014e0f45041ab3af06d8be28b65ee6c1eaa9c63',
 LESSON: '7994020bf415a2b2f0e9b94ae8403654ca53031a681f203fce4ee37c19fccb12',
 LESSON_CTX: '3900d570e455f3555ebbd154ef27d072d5caf8c8a9d1bc96a6333b0cc488cf09',
 UI: 'd801865c35f9cfa2dcd2bcbdca6deca60198d65235ca74a6ed19154a33db7d48',
 HELPERS[0]: '044b12b3ad47e45b778c93e57c390d5220130875d9561e5307879d29df8685a8',
 HELPERS[1]: '77d9196d0725bf2bf94d045f5b78f8dc0862c5dd443676592d64308f655b63d0',
 HELPERS[2]: 'bcd91fdb556e6f928e0c31763bbfa5753aa5227d9499f72675364b9ce2a72895',
}

def require(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, 'Duplicate JSON property: ' + k)
        result[k] = v
    return result

def strict(raw):
    return json.loads(raw, object_pairs_hook=unique)

def pinned(raw, expected, name):
    require(sha(raw) == expected, 'Frozen input changed: ' + name)
    return raw

def blocks(raw):
    text = raw.decode('ascii')
    return [dict(tag=m[1], raw=m[0], byte_offset=m.start(),
                 attributes=unique(re.findall(r'(\w+)="([^"]*)"', m[2])))
            for m in re.finditer(r'<(\w+)\b([^>]*)>', text)]

def validate_author(auth, scope):
    require(auth['human_approval'] is False and auth['selected_for_build'] is False, 'Approval flag changed')
    es = auth['entries']
    require(len(es) == 21 and all(set(e) == {'id', 'draft_text'} for e in es), 'Exact21 schema differs')
    ids = [e['id'] for e in es]
    require(len(set(ids)) == 21 and set(ids) == set(scope), 'Duplicate, partial or extra author scope')
    require(all(isinstance(e['draft_text'], str) and e['draft_text'] for e in es), 'Empty authored row')
    return {e['id']: e['draft_text'] for e in es}

def check_text(source, target, scan):
    require(scan(source) == scan(target), 'Protected controls differ')
    require(re.findall(r'\d+', source) == re.findall(r'\d+', target), 'Protected decimal sequence differs')
    require(source.count('"') == target.count('"'), 'Internal quote count differs')
    require(source.count('\xa0') == target.count('\xa0'), 'NBSP count differs')
    require(len(source)-len(source.rstrip(' ')) == len(target)-len(target.rstrip(' ')), 'Trailing blanks differ')
    return dict(controls=scan(source)[0], decimals=re.findall(r'\d+', source),
                no_physical_controls=True, source_line_boundaries_preserved=True)

def source_record(raw, r):
    chunk = raw[r['line_offset']:r['line_offset'] + r['line_size']]
    require(chunk.hex() == r['raw_line_hex'], 'Source span bytes differ')
    require((r['prefix'] + r['raw_value'] + r['suffix']).encode('utf-16le') == chunk, 'Source lexical framing differs')
    if 'raw_line_sha256' in r:
        require(sha(chunk) == r['raw_line_sha256'], 'Source line hash differs')

def disjoint(proposals, catalog, epilogue):
    current = {r['id'] for r in catalog['records']}
    pending = {r['id'] for r in epilogue['entries']}
    require(len(current) == len(catalog['records']) == 668, 'Catalog013 denominator differs')
    require(len(pending) == len(epilogue['entries']) == 64, 'Epilogue64 denominator differs')
    require(not current & set(proposals), 'Catalog overlap')
    require(not pending & set(proposals), 'Pending epilogue overlap')
    require(not pending & current, 'Pending/current overlap')

class Xbe:
    def __init__(self, raw):
        require(raw[:4] == b'XBEH', 'XBE signature')
        self.raw = raw
        self.base = struct.unpack_from('<I', raw, 0x104)[0]
        count, ptr = struct.unpack_from('<II', raw, 0x11c)
        self.sections = [struct.unpack_from('<5I', raw, ptr-self.base+i*56) for i in range(count)]
    def offset(self, va, size=1):
        hits = [off+va-start for _, start, _, off, length in self.sections
                if start <= va and va+size <= start+length]
        require(len(hits) == 1, 'Ambiguous/unbacked XBE VA')
        return hits[0]
    def at(self, va, size):
        off = self.offset(va, size)
        return self.raw[off:off+size]
    def cstring(self, va):
        off = self.offset(va)
        end = self.raw.index(0, off)
        raw = self.at(va, end-off+1)
        return dict(va=hex(va), file_offset=off, raw_hex=raw.hex(), text=raw[:-1].decode('ascii'), sha256=sha(raw))
    def bound(self, e):
        va = int(e['va_start'], 16)
        raw = bytes.fromhex(e['bytes_hex'])
        require(self.offset(va, len(raw)) == e['file_offset'] and self.at(va,len(raw)) == raw, 'XBE code range differs: ' + e['id'])
        return raw

def inspect_consumers(xbe, ui, style_raw, context):
    import capstone
    require(capstone.__version__ == '5.0.7', 'Decoder version differs')
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence, decoded = [], {}
    for e in ui['evidence']:
        raw = xbe.bound(e)
        ins = list(md.disasm(raw, int(e['va_start'],16)))
        require(sum(i.size for i in ins) == len(raw), 'Partial decode')
        now = [dict(va=hex(i.address), bytes_hex=i.bytes.hex(), mnemonic=i.mnemonic, operands=i.op_str) for i in ins]
        require(now == e['instructions'], 'Independent decode differs: ' + e['id'])
        evidence.append(dict(id=e['id'], va_start=e['va_start'], file_offset=e['file_offset'], bytes_hex=raw.hex(), sha256=sha(raw), instructions=now))
        decoded[e['id']] = ins
    def instruction(va, mnemonic, operands):
        matches = [i for ins in decoded.values() for i in ins if i.address == va]
        require(len(matches) == 1 and matches[0].mnemonic == mnemonic and matches[0].op_str == operands, 'Consumer semantic anchor differs: '+hex(va))
    # Authoritative target instructions, not textual key-suffix guesses.
    instruction(0x14975d, 'mov', 'dword ptr [esi + 0x48], 6')
    instruction(0x149e17, 'mov', 'dword ptr [edi + 0x48], 7')
    instruction(0x15ce09, 'mov', 'edx, dword ptr [ebp + 0x48]')
    instruction(0x15ce17, 'call', '0x137fd0')
    instruction(0x14fa3b, 'xor', 'edx, edx')
    instruction(0x14fa4d, 'push', 'edx')
    instruction(0x14fa4e, 'call', '0x137fd0')
    instruction(0x140b92, 'push', '3')
    instruction(0x140b9b, 'call', '0x137fd0')
    instruction(0x137fe8, 'mov', 'ebx, dword ptr [esi + eax*4 + 0x6c]')
    instruction(0x15cd40, 'mov', 'dword ptr [esi + 0x48], 0x12')
    instruction(0x149d0e, 'lea', 'esi, [ebp + 0x13c]')
    instruction(0x14b1a1, 'lea', 'eax, [ecx + 0x13c]')
    instruction(0x14f7c1, 'call', 'dword ptr [eax + 0x24]')
    instruction(0x14f7c7, 'call', '0x140b50')
    strings = [xbe.cstring(v) for v in [0x2eb37c, 0x2ebc2c, 0x2ef7b8, 0x2ef744, 0x2ef72c, 0x2ef780, 0x2ef634]]
    require([s['text'] for s in strings] == ['title','subtitle','STYLE_TITLE','STYLE_OPTION','STYLE_OPTION_COMPLETE','STYLE_SUBTITLE','STYLE_STATIC'], 'Style/attribute names differ')
    slots = {}
    ins = decoded['style_loader']
    for pos, i in enumerate(ins):
        if i.mnemonic == 'push' and i.op_str.startswith('0x'):
            addr = int(i.op_str,16)
            if addr in [0x2ef7b8,0x2ef744,0x2ef72c,0x2ef780,0x2ef634]:
                # Result is stored after the style lookup call, not before it.
                call = next(j for j in range(pos+1,len(ins)) if ins[j].mnemonic == 'call')
                store = next(x for x in ins[call+1:] if x.mnemonic == 'mov' and x.op_str.startswith('dword ptr [edi + ') and x.op_str.endswith(', eax'))
                offset = int(re.search(r'\+ (0x[0-9a-f]+)',store.op_str)[1],16)
                slots[xbe.cstring(addr)['text']] = dict(index=(offset-0x6c)//4, store_va=hex(store.address), field_offset=hex(offset))
    expected={'STYLE_TITLE':0,'STYLE_OPTION':6,'STYLE_OPTION_COMPLETE':7,'STYLE_SUBTITLE':3,'STYLE_STATIC':18}
    require({k:v['index'] for k,v in slots.items()} == expected, 'Style-loader slot derivation differs')
    styles = {}
    text = style_raw.decode('ascii')
    for name in expected:
        m = re.search(r'CFontStyleTemplate\s+'+name+r'\s*\{[^}]*\}',text)
        require(m is not None, 'Style block absent')
        block=m[0]; font=re.search(r'Font\s*\(\s*FONT\s+(\w+)',block)[1]
        scale=float(re.search(r'FontScale\s*\(\s*([\d.]+)',block)[1])
        styles[name]=dict(font=font, scale=scale, exact_block=block, **slots[name])
    require([styles[n]['font'] for n in expected] == ['FONT_ORNATE']*3+['FONT_SIMPLE']*2, 'Font family differs')
    require([styles[n]['scale'] for n in expected] == [1.0,1.0,1.0,0.8,1.0], 'Style scale differs')
    v=ui['vtable_evidence'];vb=bytes.fromhex(v['option_bytes_hex'])
    require(xbe.at(int(v['option_va'],16),len(vb))==vb and struct.unpack_from('<I',vb,0x24)[0]==0x14b140,'Option subtitle virtual slot differs')
    parser = next(e for e in context['bounded_disassembly'] if e['id']=='training_label_parser')
    raw=xbe.bound(parser)
    pdecoded=list(md.disasm(raw,int(parser['va_start'],16)))
    require(sum(i.size for i in pdecoded)==len(raw),'Partial training parser decode')
    parser_rows=[]
    for label in context['training_label_parser']:
        for ref in label['name_reference']:
            cs=xbe.cstring(int(ref['string']['va'],16))
            require(cs==ref['string'] and cs['text']==label['label'],'Training label string differs')
            for ptr in ref['pointer_bytes']:
                va=int(ptr['va'],16);b=bytes.fromhex(ptr['raw_hex'])
                require(xbe.at(va,len(b))==b and xbe.offset(va,len(b))==ptr['file_offset'],'Training parser string pointer differs')
        store=next(i for i in pdecoded if i.address==int(label['store_va'],16))
        require(store.mnemonic=='mov' and store.op_str.startswith('dword ptr [ebp], '),'Training parser store differs')
        operand=store.op_str.split(', ')[1]
        if operand=='eax':
            require(store.address==0x163713 and xbe.at(0x163705,2)==bytes.fromhex('33c0'),'Zero-valued parser dataflow differs')
            value=0
        else:value=int(operand,0)
        require(value==label['value'],'Training numeric mode differs')
        parser_rows.append(dict(**copy.deepcopy(label), derived_numeric_value=value, store_bytes_hex=store.bytes.hex(), store_operands=store.op_str))
    return dict(styles=styles, code_evidence=evidence, literal_strings=strings,
        option_vtable=copy.deepcopy(v), training_parser=copy.deepcopy(parser), training_label_values=parser_rows,
        title_route='SCREEN title attribute -> style0 STYLE_TITLE -> FONT_ORNATE. This screen has no STATIC title widget.',
        static_contrast='Unstyled STATIC defaults to style18 FONT_SIMPLE, unlike SCREEN title. No such target occurrence is present in this exact menu.',
        option_route='OPTION text -> object+0x28; style field+0x48 is6, or7 when complete flag+0x19c is true -> base creation -> text factory -> FONT_ORNATE.',
        subtitle_route='OPTION subtitle -> object+0x13c -> normal-state virtual getter slot0x24 -> selected screen item -> SUBTITLE creation style3 -> FONT_SIMPLE scale0.8. Lock/disabled branches can substitute another record.',
        route_status='conditional_static_source_bound_not_runtime', decoder=dict(name='capstone',version=capstone.__version__))

def join_units(context, menu, xbe):
    opts=[b for b in menu if b['tag']=='OPTION']
    heads=[b for b in menu if b['tag']=='SCREEN']
    subs=[b for b in menu if b['tag']=='SUBTITLE']
    require(len(opts)==10 and len(heads)==len(subs)==1,'Partial menu screen')
    require(heads[0]['attributes']['title']=='IDS_COMBAT_TITLE','Menu title differs')
    require(not any(b['tag']=='STATIC' for b in menu),'Unexpected STATIC route')
    require(not any('textstyle' in b['attributes'] for b in menu),'Unexpected textstyle override')
    values={p['label']:p['value'] for p in context['training_label_parser']}
    units={u['table_index']:u for u in context['training_units']}
    scope=['global_en:'+heads[0]['attributes']['title']]
    out=[]
    for order,opt in enumerate(opts):
        a=opt['attributes'];idx=values[a['gamevalue']];u=units[idx]
        require(u['source_label']==a['gamevalue'] and u['menu_option']['raw']==opt['raw'],'Menu/mode/unit join differs')
        require([s['role'] for s in u['sequence']]==['initial','fail','win'],'Incomplete lesson unit')
        require(a['command']=='INITIALISE_LEVEL' and a['nextscreen']=='trainingintrocombat.fes','Menu command/next screen differs')
        for seq in u['sequence']:
            p=context['pointer_tables'][seq['role']][idx]
            va=int(p['va'],16); b=bytes.fromhex(p['raw_hex'])
            require(xbe.at(va,4)==b and xbe.offset(va,4)==p['file_offset'],'Lesson table pointer differs')
            target=xbe.cstring(struct.unpack('<I',b)[0])
            require(target==p['target'] and target['text']==seq['key'],'Menu lesson pointer target differs')
        ids=['global_en:'+a['text'],'global_en:'+a['subtitle']]
        scope.extend(ids)
        out.append(dict(menu_source_order=order, menu_pair_ids=ids, complete_lesson=copy.deepcopy(u),
                        gamevalue=a['gamevalue'], numeric_training_index=idx, exact_option_block=copy.deepcopy(opt)))
    require(len(set(scope))==21 and {u['numeric_training_index'] for u in out}==set(range(1,11)), 'Partial/duplicate ten-unit coverage')
    return scope,out

def freeze(write=True):
    require(not any((HERE/p).exists() for p in ['frozen_code.json','draft.json','context.json']), 'Existing freeze or outputs')
    pins=copy.deepcopy(PINS)
    for doc in [CTX,ERR]:
        data=strict(pinned((ROOT/doc).read_bytes(),PINS[doc],doc))
        for p,h in data['input_sha256'].items():
            require(p not in pins or pins[p]==h,'Conflicting source pin')
            pins[p]=h
    for p in CODE:
        raw=(ROOT/p).read_bytes()
        if p in pins:pinned(raw,pins[p],p)
        pins[p]=sha(raw)
    # Current lesson references are frozen from catalog013, not live prose.
    cat=strict(pinned((ROOT/CAT).read_bytes(),PINS[CAT],CAT))
    context=strict((ROOT/CTX).read_bytes())
    support=set()
    for u in context['training_units']:
        if u['menu_option']:
            support.update(s['key'] for s in u['sequence'] if s['key'])
            support.update(u['related_subtitle_keys']);support.update(u['dynamic_subtitle_source_order'])
    for rec in cat['records']:
        if rec['id'].split(':',1)[1] in support:
            pins[rec['draft_path']]=rec['draft_sha256']
    for p,h in pins.items():pinned((ROOT/p).read_bytes(),h,p)
    require(not any(p in pins for p in ['README.md','docs/STATUS.md']), 'Mutable live document dependency')
    import capstone
    cp=Path(capstone.__file__).parent
    external={str(p.resolve()):sha(p.read_bytes()) for p in sorted(cp.glob('*.py'))}
    external[str((cp/'lib/capstone.dll').resolve())]=sha((cp/'lib/capstone.dll').read_bytes())
    value=dict(schema_version=1,purpose='Inputs and serializer frozen before review outputs',
               inputs=pins, code_files=CODE, decoder_version=capstone.__version__, external_decoder_code=external,**FLAGS)
    raw=encoded(value)
    if not write:return raw
    with (HERE/'frozen_code.json').open('xb') as f:f.write(raw)
    require((HERE/'frozen_code.json').read_bytes()==raw,'Freeze readback differs')
    return sha(raw)

def build(root=ROOT, frozen_raw=None):
    if frozen_raw is None:frozen_raw=(root/REL/'frozen_code.json').read_bytes()
    frozen=strict(frozen_raw)
    require(set(frozen['code_files'])==set(CODE),'Frozen code scope differs')
    for p,h in PINS.items():require(frozen['inputs'].get(p)==h,'Frozen mandatory pin differs')
    for p,h in frozen['external_decoder_code'].items():pinned(Path(p).read_bytes(),h,p)
    inputs={p:pinned((root/p).read_bytes(),h,p) for p,h in frozen['inputs'].items()}
    require(set(CODE)<=set(inputs),'Unfrozen executable dependency')
    def load(p):return strict(inputs[p])
    sys.path.insert(0,str(root/'workspace/scripts'))
    sys.path.insert(0,str(root/'work/combat_training_context_erratum_001'))
    from preflight_draft_text_001 import recompose, verify_parse, scan
    from build_erratum import apply_erratum, validate_corrected_context
    context=apply_erratum(load(CTX),load(ERR));validate_corrected_context(context)
    authored=load(AUTH)
    require(authored['context']==CTX and authored['context_sha256']==PINS[CTX],'Authored context differs')
    require(authored['mandatory_context_erratum']==ERR and authored['mandatory_context_erratum_sha256']==PINS[ERR],'Missing author erratum')
    baseline=load(SOURCE);raw=inputs[baseline['source_path']];rows=baseline['records']
    require(len(rows)==baseline['record_count']==1115 and len({r['id'] for r in rows})==1115,'Source denominator differs')
    for r in rows:source_record(raw,r)
    by_id={r['id']:r for r in rows}
    by_key={r['key']:r for r in context['records']}
    require(len(by_key)==len(context['records'])==200,'Corrected context incomplete')
    multilingual=0
    for triple in context['records']:
        require(set(triple['languages'])=={'en','fr','de'},'Partial language unit')
        for lang,r in triple['languages'].items():
            langraw=inputs['extracted/jam/global_'+lang+'/strings.inf']
            if r['presence']=='missing_named_key':
                require(not re.search(r'^'+re.escape(r['key'])+r'\s*=',langraw.decode('utf-16'),re.M),'Missing source marker invalid')
            else:
                source_record(langraw,r);multilingual+=1
                require(r['raw_value_utf16le_hex']==r['raw_value'].encode('utf-16le').hex(),'Raw multilingual value differs')
                if lang=='en':require(all(r[k]==v for k,v in by_id[r['id']].items()),'EN/context source mismatch')
    screens=[]
    for lang in ['en','fr','de']:
        p='extracted/jam/front_end_'+lang+'/traininggame.fes';sr=inputs[p]
        historical=next(s for s in context['screens'] if s['path']==p)
        require(sr.hex()==historical['raw_hex'] and sha(sr)==historical['sha256'],'Menu source bytes differ')
        screens.append(dict(path=p,sha256=sha(sr),raw_hex=sr.hex(),blocks=blocks(sr)))
    xbe=Xbe(inputs[XBE]);scope,units=join_units(context,screens[0]['blocks'],xbe)
    for screen in screens[1:]:require(join_units(context,screen['blocks'],xbe)==(scope,units),'Cross-language menu differs')
    proposals=validate_author(authored,scope);catalog=load(CAT);epilogue=load(EPI)
    disjoint(proposals,catalog,epilogue)
    consumer=inspect_consumers(xbe,load(UI),inputs[STYLE],context)
    lessons=load(LESSON);lesson_context=load(LESSON_CTX)
    require(len(lessons['entries'])==58 and lesson_context['draft_sha256']==PINS[LESSON],'Reviewed58 binding differs')
    require(lesson_context['corrected_source_context']==context,'Reviewed lesson context differs')
    current={r['id']:r for r in catalog['records']}
    support=set()
    for u in units:
        unit=u['complete_lesson'];support.update(s['key'] for s in unit['sequence'] if s['key'])
        support.update(unit['related_subtitle_keys']);support.update(unit['dynamic_subtitle_source_order'])
    references=[]
    for r in rows:
        if r['key'] not in support:continue
        cr=current.get(r['id'])
        if cr:
            d=load(cr['draft_path']);matching=[e for e in d['entries'] if e['id']==r['id']]
            require(len(matching)==1 and matching[0]['draft_text']==cr['draft_text'],'Current lesson wording differs')
            require(cr['source_text']==r['raw_value'] and cr['source_line_sha256']==sha(bytes.fromhex(r['raw_line_hex'])),'Current lesson source differs')
            require(cr['wording_id']==d['draft_id']+':'+r['id'],'Current wording identity differs')
        references.append(dict(id=r['id'],source_record=copy.deepcopy(r),same_disc_comparison=copy.deepcopy(by_key[r['key']]['languages']),
            current_catalog_record=copy.deepcopy(cr),purpose='unchanged_complete_lesson_context_only',**FLAGS))
    entries=[];routes={}
    title='global_en:IDS_COMBAT_TITLE';routes[title]=dict(tag='SCREEN',attribute='title',styles=['STYLE_TITLE'],font='FONT_ORNATE',unit='screen-heading')
    for u in units:
        a,b=u['menu_pair_ids'];routes[a]=dict(tag='OPTION',attribute='text',styles=['STYLE_OPTION','STYLE_OPTION_COMPLETE'],font='FONT_ORNATE',unit=u['complete_lesson']['id'])
        routes[b]=dict(tag='OPTION -> SUBTITLE',attribute='subtitle',styles=['STYLE_SUBTITLE'],font='FONT_SIMPLE',unit=u['complete_lesson']['id'])
    for index,r in enumerate(rows):
        if r['id'] not in proposals:continue
        t=proposals[r['id']];mc=check_text(r['raw_value'],t,scan)
        entries.append(dict(id=r['id'],wording_id='training-menu-draft-001:'+r['id'],source_record_index=index,
            source_record=copy.deepcopy(r),same_disc_comparison=copy.deepcopy(by_key[r['key']]['languages']),
            exact_authored_text=t,exact_authored_text_utf8_sha256=sha(t.encode('utf-8')),font_route=routes[r['id']],
            protected_checks=mc,state='needs_independent_review',**FLAGS))
    require(sum(bool(e['protected_checks']['controls']) for e in entries)==4,'Four prefixes absent')
    require([x for e in entries for x in e['protected_checks']['controls']].count('<0.8>')==3,'Three0.8 prefixes absent')
    require([x for e in entries for x in e['protected_checks']['controls']].count('<0.9>')==1,'One0.9 prefix absent')
    no_op,plan=recompose(raw,rows,{})
    require(no_op==raw and verify_parse(no_op,rows,{},plan)==1115,'Exact no-op roundtrip failed')
    simulated,plan=recompose(raw,rows,proposals);untouched=verify_parse(simulated,rows,proposals,plan)
    require(untouched==1094,'Unchanged source count differs')
    checks=dict(status='PASS',authored_records=21,complete_option_subtitle_pairs=10,source_records=1115,
        unchanged_records=untouched,no_op_byte_exact=True,memory_only_parser_roundtrip=True,
        catalog013_records=668,pending_epilogue_records=64,overlap_with_catalog=0,overlap_with_pending_epilogue=0,
        protected_scale_prefixes=4,protected_digit360=True,multilingual_source_rows_verified=multilingual,
        option_route_records=10,title_route_records=1,subtitle_route_records=10,
        in_memory_serialized_size=len(simulated),in_memory_serialized_sha256=sha(simulated),
        actual_INF_written=False,JAM_written=False,XBE_written=False,ISO_written=False,
        width_measurement=None,render_performed=False,prose_rewritten=False)
    draft=dict(schema_version=1,draft_id='training-menu-draft-001',purpose='Exact authored21, review-only, no prose changes',
        source_baseline=SOURCE,source_baseline_sha256=PINS[SOURCE],authored_path=AUTH,authored_sha256=PINS[AUTH],
        context_package=REL+'context.json',entries=copy.deepcopy(authored['entries']),state='needs_independent_review',**FLAGS)
    db=encoded(draft)
    package=dict(schema_version=1,package_id='training-menu-package-001',draft_path=REL+'draft.json',draft_sha256=sha(db),
        frozen_code_path=REL+'frozen_code.json',frozen_code_sha256=sha(frozen_raw),
        serializer=REL+'serialize_package.py',serializer_sha256=frozen['inputs'][REL+'serialize_package.py'],
        exact_authored_input=authored,required_context_erratum=dict(path=ERR,sha256=PINS[ERR],applied=True),
        source_context_binding=dict(path=CTX,sha256=PINS[CTX],read_only_historical=True),
        exact_erratum=load(ERR),corrected_source_context=context,source_identity=context['source_identity'],
        complete_menu_screens=screens,complete_ten_menu_lesson_units=units,complete_unchanged_lesson_references=references,
        reviewed58_binding=dict(path=LESSON,sha256=PINS[LESSON],context_path=LESSON_CTX,context_sha256=PINS[LESSON_CTX]),
        catalog_binding=dict(path=CAT,sha256=PINS[CAT],records=668),pending_epilogue_binding=dict(path=EPI,sha256=PINS[EPI],records=64),
        entries=entries,authored_order=[e['id'] for e in authored['entries']],physical_INF_order=[e['id'] for e in entries],
        menu_FES_order=scope,consumer_evidence=consumer,mechanical_checks=checks,input_sha256=frozen['inputs'],
        state='needs_independent_review',**FLAGS,
        limits=[
          'No authored prose is rewritten or shortened. Mechanical checks do not approve meaning, idiom adaptation or counter epithets.',
          'The exact authored notes retain source clause referents and unresolved human choices, including the cow/perch mixed idiom.',
          'FIVE taunts is NINJA_3, not LAM_3. Training THREE and miniseries FIVE remain separate. Erratum applied; original context preserved.',
          'The heading uses SCREEN title style0 ORNATE, not STATIC default18 SIMPLE. Ten options use6/7 ORNATE; ten menu subtitles use3 SIMPLE0.8, not INSTRUCTION.',
          'Source texture300x60, optionscalar0.16 and item coordinates are not a confirmed Hangul text-capacity budget.',
          'All ten initial/fail/win/HUD units retained as context. Table indices are conditional functional links, not observed temporal sequences or full state-transition closure.',
          'Empty or untranslated support rows remain unchanged. Existing WOOD1/2 terminology is preserved, including historical 목인 versus current 목각 인형 candidates.',
          'No glyph-coverage, width, whole-screen layout, render, runtime, GPU, save or normal-play reachability claim.',
          'No canonical source, old artifact, live README/STATUS, game asset or ISO is written. All outputs are create-only review files.',
          'Not selected for any build and not distribution-eligible. Independent review and human judgment remain separate gates.',
        ])
    for p,raw_input in inputs.items():require((root/p).read_bytes()==raw_input,'Input changed during serialization: '+p)
    return {'draft.json':db,'context.json':encoded(package)},checks

def write_new(outputs, destination=HERE):
    require(set(outputs)=={'draft.json','context.json'},'Only exact review JSON outputs allowed')
    destination=Path(destination)
    require(destination.is_dir(),'Output folder absent')
    paths=[destination/name for name in outputs]
    require(not any(p.exists() for p in paths),'Refusing existing package output')
    for name,raw in outputs.items():
        with (destination/name).open('xb') as f:f.write(raw)
        require((destination/name).read_bytes()==raw,'Output readback differs')

def check_existing(outputs,destination=HERE):
    for name,raw in outputs.items():require((Path(destination)/name).read_bytes()==raw,'Exact reproduction differs: '+name)

if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--freeze',action='store_true');g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true')
    a=p.parse_args()
    if a.freeze:print(json.dumps(dict(frozen_code_sha256=freeze())))
    else:
        out,checks=build()
        if a.write:write_new(out)
        if a.check:check_existing(out)
        print(json.dumps(dict(checks=checks,outputs={REL+k:sha(v) for k,v in out.items()},byte_exact_reproduction_verified=a.check),indent=2))
