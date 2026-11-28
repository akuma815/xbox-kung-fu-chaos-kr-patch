"""Static-only evidence and conservative token contract; writes analysis only."""
import hashlib,json,re,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ACTIONS=dict(zip('hfarsjtgbx',[0,1,2,3,4,5,6,7,8,9]))
def sha(b):return hashlib.sha256(b).hexdigest()
def tokenize(text):
    """Logical UTF-16-compatible Python text, NOT serialized JSON or repr."""
    tokens=[];i=0
    if text.startswith(('<0.7>','<0.8>','<0.9>')):
        tokens.append((0,text[:5]));i=5
    while i<len(text):
        c=text[i]
        if ord(c)<32 or 0xd800<=ord(c)<=0xdfff:raise ValueError('Control/surrogate not supported')
        if c=='\\':
            if i+1>=len(text) or text[i+1] not in 'n'+''.join(ACTIONS):raise ValueError('Unknown escape or literal-backslash collision')
            tokens.append((i,text[i:i+2]));i+=2;continue
        if c in '<>{}':raise ValueError('Unknown tag syntax')
        i+=1
    return tokens

def validate_preservation(source,target,warning_only=True):
    a=tokenize(source);b=tokenize(target)
    if [x[1] for x in a]!=[x[1] for x in b]:raise ValueError('Token opcode/count/order changed')
    if warning_only and any(t!='\\n' for _,t in a):raise ValueError('Outside newline-only warning scope')
    # No inferred quote escaping, format substitutions, or empty prose-line deletion.
    for v in (source,target):
        if '"' in v or '%' in v:raise ValueError('Outside narrow quote/format scope')
    if [not s.strip() for s in source.split('\\n')]!=[not s.strip() for s in target.split('\\n')]:raise ValueError('Blank-line structure changed')
    return True

def main():
    dest=ROOT/'work/analysis/inf_escape_policy_001.json'
    if dest.exists():
        raise FileExistsError(f'Preserved analysis already exists: {dest}')
    import capstone
    inf=(ROOT/'extracted/jam/global_en/strings.inf').read_bytes()
    xbe=(ROOT/'extracted/disc/default.xbe').read_bytes()
    source_path=ROOT/'workspace/text/source/global_en_strings.json';jb=source_path.read_bytes();src=json.loads(jb)
    assert sha(inf)=='7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441'
    assert sha(xbe)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
    rows=[];warnings=[]
    for r in src['records']:
        raw=inf[r['line_offset']:r['line_offset']+r['line_size']]
        assert raw==bytes.fromhex(r['raw_line_hex'])==(r['prefix']+r['raw_value']+r['suffix']).encode('utf-16le')
        # Literal loader framing, independent of extractor regex.
        line=raw.decode('utf-16le');assert line.endswith('\r\n')
        before=line[:-2].rstrip(' \t');assert before[-1]=='"'
        logical=before[before.index('"')+1:-1];assert logical==r['raw_value']
        toks=tokenize(logical)
        row={'id':r['id'],'source_value_byte_offset':r['line_offset']+len(r['prefix'].encode('utf-16le')),'logical_utf16_units':len(logical.encode('utf-16le'))//2,'tokens':[{'unit_index':len(logical[:i].encode('utf-16le'))//2,'literal':t,'utf16le_hex':t.encode('utf-16le').hex(),'source_byte_offset':r['line_offset']+len((r['prefix']+logical[:i]).encode('utf-16le'))} for i,t in toks]}
        rows.append(row)
        if r['key'].startswith('IDS_WARNING_'):
            try:validate_preservation(logical,logical);eligible=True
            except ValueError:eligible=False
            warnings.append({'id':r['id'],'newline_count':logical.count('\\n'),'narrow_token_contract_admissible':eligible,'draft_or_build_approved':False})
    r=next(r for r in src['records'] if r['key']=='IDS_WARNING_OPTION_SPACE');v=r['raw_value'];i=v.index('\\')
    base=struct.unpack_from('<I',xbe,0x104)[0];n,a=struct.unpack_from('<II',xbe,0x11c)
    sections=[struct.unpack_from('<9I',xbe,a-base+i*56) for i in range(n)]
    def offset(va):return next(s[3]+va-s[1] for s in sections if s[1]<=va<s[1]+s[2])
    cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);ev=[]
    for name,start,end in [('loader',0x1366a0,0x136930),('lookup',0x136a20,0x136ae0),('constructor',0x136af0,0x136bf6),('length',0x20886c,0x208882),('copy',0x2088ac,0x2088c8),('prefix',0x136e50,0x136eb8),('layout',0x137330,0x1374a0),('action_predicate_and_map',0x1374e0,0x1375dc),('update',0x137660,0x1376db)]:
        raw=xbe[offset(start):offset(end)]
        ev.append({'id':name,'va_start':hex(start),'va_end_exclusive':hex(end),'file_offset':offset(start),'bytes_hex':raw.hex(),'instructions':[{'va':hex(x.address),'bytes_hex':x.bytes.hex(),'mnemonic':x.mnemonic,'operands':x.op_str} for x in cs.disasm(raw,start)]})
    test_results=[]
    for label,s,t,expected in [('identity','A\\nB','A\\nB',True),('translated_segments','A\\nB','가\\n나',True),('dropped','A\\nB','AB',False),('lf_substitution','A\\nB','A\nB',False),('double_backslash','A\\nB','A\\\\nB',False),('changed_case','A\\nB','A\\NB',False),('blank_line_removed','A\\n\\nB','A\\nB',False),('blank_line_filled','A\\n\\nB','A\\nX\\nB',False),('action_to_label','A\\aB','A A B',False),('unknown_escape','A\\qB','A\\qB',False),('malformed_prefix','<0.8>A','<0.80>A',False)]:
        try:validate_preservation(s,t);actual=True
        except ValueError:actual=False
        assert actual==expected,label
        test_results.append({'name':label,'expected_accept':expected,'passed':True})
    out={'schema_version':1,'audit_id':'inf_escape_policy_001','runtime_verified':False,'source_identity':{'strings_inf_sha256':sha(inf),'xbe_sha256':sha(xbe),'source_json_sha256':sha(jb)},'conclusion':'No INF backslash unescape. Raw UTF16 units equal JSON-loaded value units. Apparent doubled backslash is serialization/repr only.','roundtrip_records':len(rows),'example':{'id':r['id'],'first_token_ordinals':list(map(ord,v[i:i+2])),'first_token_utf16le_hex':v[i:i+2].encode('utf-16le').hex(),'serialized_json_fragment':json.dumps(v[i:i+2]),'runtime_units_before_renderer':[92,110]},'action_index_map':ACTIONS,'policy':{'newline':'preserve raw two units, count and sequence; translate corresponding line segments without relocation; preserve empty segments','action':'preserve exact token, index and sequence; never substitute physical button; not admitted by warning-only helper','prefix':'preserve exact source leading five units; never add/remove/move/normalize','unknown':'no policy; fail and block entry','malformed_framing':'reject, never emulate unsafe parser acceptance','release_eligible':False},'warning_records':warnings,'records':rows,'xbe_evidence':ev,'tests':test_results,'remaining_gates':['Per-ID consumer/flag applicability and layout runtime verification remain open.','Semantic alignment of translated line segments needs review; token sequence alone cannot detect moved meaning.','Existing token-free builder remains unchanged and must not accept warning batch until explicit integration.','No authored text or source baseline was modified.']}
    blob=(json.dumps(out,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    with dest.open('xb') as output:
        output.write(blob)
    if dest.read_bytes()!=blob:
        raise IOError(f'Analysis readback mismatch: {dest}')
    print(json.dumps({'records':len(rows),'warnings':len(warnings),'tests':len(test_results),'output':str(dest)}))
if __name__=='__main__':main()
