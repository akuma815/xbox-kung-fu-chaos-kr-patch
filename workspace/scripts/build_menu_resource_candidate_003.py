"""Development-only menu resource candidate; no ISO or runtime operations."""
import argparse, hashlib, json, re, struct
from pathlib import Path
from build_ui_text_candidate import compile_candidate, verify_candidate, BASELINE_SHA, SOURCE_SHA
from analyze_jam import txd as independent_txd
ROOT=Path(__file__).resolve().parents[2]
GROUP_SHA='eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8'
ISO_SHA='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
ISO_SIZE=3478323200
DEMAND_SHA='83a62694f72e5395aa652baf129bd074e1782f88d868ea8c9b17be236f4f6b2c'
FONT_REPORT_SHA='73e10b38c84f55a92718f46fee1185b4c17b6aa9c7848a18b2b2bd597b50b27b'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def js(v): return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def checked(path,h):
    b=(ROOT/path).read_bytes(); require(sha(b)==h,'Pinned input mismatch: '+path); return b

def parse_jam(b):
    require(len(b)>=0x22c and b[:4]==b'JAM1','JAM header')
    start,length=struct.unpack_from('<II',b,4); count=u32(b,0x220)
    require(start%2048==0 and len(b)%2048==0 and start+length==len(b),'JAM extent equation')
    require(0x22c+count*28<=start,'Directory bounds')
    entries={}; ranges=[]
    for i in range(count):
        o=0x22c+i*28; fields=struct.unpack_from('<7I',b,o); ns=o+fields[1]
        require(0x22c+count*28<=ns<start,'Name bounds')
        end=b.find(b'\0',ns,start); require(end>=ns,'Name terminator')
        name=b[ns:end].decode('ascii'); require(name and Path(name).name==name and ':' not in name and name not in entries,'Member name')
        pos=fields[2]*2048; size=fields[3]
        require(start<=pos and 0<size and pos+size<=len(b),'Member bounds')
        entries[name]=dict(record=o,fields=list(fields),offset=pos,size=size,sha256=sha(b[pos:pos+size]))
        ranges.append((pos,pos+size))
    for left,right in zip(sorted(ranges),sorted(ranges)[1:]): require(left[1]<=right[0],'Member overlap')
    return entries

def chunks(b,start,end):
    result=[]; pos=start
    while pos<end:
        require(pos+12<=end,'Chunk header truncated'); kind,size,version=struct.unpack_from('<III',b,pos); stop=pos+12+size
        require(stop<=end,'Chunk payload truncated'); result.append((pos,stop,kind,version));pos=stop
    require(pos==end,'Chunk coverage');return result

def parse_txd(b):
    root=chunks(b,0,len(b));require(len(root)==1 and root[0][2]==22,'TXD root')
    child=chunks(b,12,len(b));require(child[0][2]==1 and child[0][1]-child[0][0]==16,'TXD dictionary struct')
    textures={}
    for a,z,t,v in child[1:]:
        if t==21:
            nested=chunks(b,a+12,z);require(nested[0][2]==1 and nested[0][1]-nested[0][0]>=104,'Native struct')
            s=nested[0][0]+12;name=b[s+8:s+40].split(b'\0')[0].decode('ascii')
            require(name not in textures,'Duplicate texture');textures[name]=(a,z)
        else: require(t==3,'Unmodeled TXD child')
    require(len(textures)==struct.unpack_from('<H',b,24)[0],'Texture count')
    return child,textures

def replace_txd(source,replacements):
    children,textures=parse_txd(source);require(set(replacements)<=set(textures),'Unknown texture')
    pieces=[]; plan=[]
    for a,z,t,v in children:
        names=[name for name,span in textures.items() if span==(a,z)]
        name=names[0] if names else None; after=replacements.get(name,source[a:z])
        if name in replacements:
            parsed=chunks(after,0,len(after));require(len(parsed)==1 and parsed[0][2]==21,'Replacement native framing')
            require(after[32:64].split(b'\0')[0].decode('ascii')==name,'Replacement texture identity')
        pieces.append(after);plan.append(dict(name=name,source_offset=a,source_size=z-a,output_size=len(after),before_sha256=sha(source[a:z]),after_sha256=sha(after),changed=name in replacements))
    payload=b''.join(pieces); out=source[:4]+struct.pack('<I',len(payload))+source[8:12]+payload
    cc,tt=parse_txd(out);require(len(cc)==len(children) and set(tt)==set(textures),'TXD full reparse')
    independent_txd(out)
    for old,new in zip(children,cc):
        a,z,_,_=old;na,nz,_,_=new
        name=next((k for k,span in textures.items() if span==(a,z)),None)
        require(out[na:nz]==replacements.get(name,source[a:z]),'TXD exact child preservation')
    return out,plan

def assemble(source,replacements):
    members=parse_jam(source);require(set(replacements)<=set(members),'Unknown replacement')
    header=u32(source,4);require(header==4096 and u32(source,0x21c)==0,'Sequential type0 applicability')
    writes=[];appends=[];cursor=header
    for name,m in members.items():
        data=replacements.get(name,source[m['offset']:m['offset']+m['size']])
        require(0<len(data)<0x80000000 and cursor<0x80000000,'Signed size/offset range')
        off=m['record']+8
        writes.append(dict(offset=off,before_hex=source[off:off+8].hex(),after_hex=struct.pack('<II',cursor//2048,len(data)).hex(),reason=name+' absolute sector and exact size'))
        appends.append(dict(offset=cursor,size=len(data),sha256=sha(data),member=name,kind='member'))
        cursor+=len(data);pad=(-cursor)%2048
        if pad:appends.append(dict(offset=cursor,size=pad,sha256=sha(bytes(pad)),kind='zero_alignment'));cursor+=pad
    require(cursor-header<0x80000000,'Payload signed range')
    writes.append(dict(offset=8,before_hex=source[8:12].hex(),after_hex=struct.pack('<I',cursor-header).hex(),reason='payload length'))
    writes.sort(key=lambda w:w['offset']);out=bytearray(source[:header]);previous=0
    for w in writes:
        o=w['offset'];before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex'])
        require(previous<=o and o+len(before)<=header and len(before)==len(after),'Header writer overlap/bounds')
        require(source[o:o+len(before)]==before,'Before bytes');out[o:o+len(after)]=after;previous=o+len(after)
    for span in appends:
        require(len(out)==span['offset'],'Body gap/overlap')
        if span['kind']=='member':
            name=span['member'];m=members[name];data=replacements.get(name,source[m['offset']:m['offset']+m['size']])
        else:data=bytes(span['size'])
        require(sha(data)==span['sha256'],'Body hash');out.extend(data)
    out=bytes(out);verify_plan(source,out,writes,appends)
    return out,writes,appends

def verify_plan(source,out,writes,appends):
    header=u32(source,4);cursor=0;inverse=bytearray(out[:header])
    for w in writes:
        o=w['offset'];before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex'])
        require(cursor<=o and o+len(before)<=header,'Header writer overlap')
        require(source[cursor:o]==out[cursor:o] and source[o:o+len(before)]==before and out[o:o+len(after)]==after,'Header exact diff coverage')
        inverse[o:o+len(before)]=before;cursor=o+len(before)
    require(source[cursor:header]==out[cursor:header] and inverse==source[:header],'Protected header/inverse')
    cursor=header
    for span in appends:
        require(cursor==span['offset'] and sha(out[cursor:cursor+span['size']])==span['sha256'],'Body exact coverage')
        cursor+=span['size']
    require(cursor==len(out),'Unexplained output tail')

def verify_sampling(source, candidate):
    oldh=u32(source,12);newh=u32(candidate,12)
    require(newh==2*oldh and u32(source,24)==225, 'Sampling dimensions/population')
    for i in range(225):
        p=28+24*i;old=source[p:p+24];new=candidate[p:p+24]
        require(new[:4]+new[8:12]+new[16:]==old[:4]+old[8:12]+old[16:], 'Protected old record')
        for v in (4,12):
            a=struct.unpack_from('<f',old,v)[0];b=struct.unpack_from('<f',new,v)[0]
            require(new[v:v+4]==struct.pack('<f',a/2) and oldh*a==newh*b, 'Normalized old sampling')

def build_data():
    # Context package is evidence only, not human approval or wording input.
    checked('workspace/text/reports/translation_context_001/title_menu_review_package.json','8ef7fe126fce12ba0ded269ba8f270222ee266e79e3c69513587827788fc931f')
    inputs={}
    def pin(p,h): inputs[p]=h;return checked(p,h)
    source=pin('extracted/disc/global_en.group',GROUP_SHA);members=parse_jam(source);require(len(members)==58,'Member population')
    demand=json.loads(pin('work/analysis/ui_font_requirements_002.json',DEMAND_SHA))
    report=json.loads(pin('work/font_menu_candidates_002/verification.json',FONT_REPORT_SHA))
    require(report['candidate_version']=='002','Font version must be 002')
    pin('work/analysis/menu_font_candidates_002_provenance.json','00a3faa9b1ecfdb6d1a0fd9d7ae296281444908785d4cde8bd259e7f3851aed6')
    for p,h in report['inputs'].items(): pin(p,h)
    baseline=json.loads(pin('workspace/text/source/global_en_strings.json',BASELINE_SHA));records=baseline['records'];index={r['id']:r for r in records}
    require(len(records)==1115 and len(index)==1115,'Source population')
    entries=[];bindings=[]
    for p,meta in demand['drafts'].items():
        d=json.loads(pin(p,meta['sha256']));require(len(d['entries'])==meta['count'],'Draft population')
        for e in d['entries']:
            require(e.get('selected_for_build',d.get('selected_for_build')) is False and e.get('distribution_eligible',d.get('distribution_eligible')) is False and e.get('human_approval',d.get('human_approval'))=='not_received','Approval state changed')
            r=index[e['id']];entries.append(dict(id=e['id'],draft_text=e['draft_text'],source_key=r['key'],source_line_sha256=sha(bytes.fromhex(r['raw_line_hex']))));bindings.append((d['draft_id']+':'+e['id'],e['draft_text']))
    require(len(entries)==63 and len({e['id'] for e in entries})==63,'Exact selection population')
    require(sorted(bindings)==sorted((e['wording_id'],e['draft_text']) for e in demand['entries']),'Exact demand identity')
    inf=pin(baseline['source_path'],SOURCE_SHA);candidate,segments=compile_candidate(inf,records,entries)
    replacements={'strings.inf':candidate};native={};fonts={}
    for family in ('ornate','simple'):
        fr=report['families'][family];fontkey='FONT_'+family.upper();need=sorted({ord(c) for e in demand['entries'] if fontkey in e['required_font_families'] for c in e['draft_text']})
        require(need==fr['required_codepoints']==[int(c[2:],16) for c in demand['per_font_requirements'][fontkey]['codepoints']],'Exact font demand')
        assets={}
        for name,meta in fr['outputs'].items(): assets[name]=pin('work/font_menu_candidates_002/'+family+'/'+name,meta['sha256'])
        abc=assets['fe_font_'+family+'.abc'];oldm=members['fe_font_'+family+'.abc'];verify_sampling(source[oldm['offset']:oldm['offset']+oldm['size']],abc);n=u32(abc,24);require(len(abc)==28+24*n,'ABC record bounds')
        codes=[struct.unpack_from('<H',abc,28+24*i+22)[0] for i in range(1,n)]
        require(codes==sorted(set(codes)) and set(codes)==set(range(32,256))|set(need),'No missing or extraneous glyph')
        replacements['fe_font_'+family+'.abc']=abc;native['fe_font_'+family]=assets['fe_font_'+family+'.native_texture.bin'];fonts[family]=dict(records=n,required=len(need),added=len(set(need)-set(range(32,256))))
    txdm=members['global_en.txd'];txdsource=source[txdm['offset']:txdm['offset']+txdm['size']];replacements['global_en.txd'],txdplan=replace_txd(txdsource,native)
    local=json.loads((ROOT/'workspace/config/paths.local.json').read_text(encoding='utf-8'));iso=ROOT/local['source_image']
    require(iso.stat().st_size==ISO_SIZE,'ISO size')
    with iso.open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==ISO_SHA,'ISO hash')
        disc=json.loads((ROOT/'work/analysis/disc_inventory.json').read_text(encoding='utf-8'));item=next(e for e in disc['entries'] if e['path']=='global_en.group');require(item['size']==len(source),'ISO group size');f.seek(item['offset']);require(f.read(len(source))==source,'Direct ISO group bytes')
        for name,m in members.items():
            f.seek(item['offset']+m['offset']);require(f.read(m['size'])==source[m['offset']:m['offset']+m['size']]==(ROOT/'extracted/jam/global_en'/name).read_bytes(),'Direct ISO/extracted member mismatch '+name)
    out,writes,appends=assemble(source,replacements)
    # Separate extraction walk using raw byte offsets rather than placement data.
    extracted={};validation=[]
    for i in range(int.from_bytes(out[544:548],'little')):
        o=556+28*i;ns=o+int.from_bytes(out[o+4:o+8],'little');name=out[ns:out.index(0,ns)].decode('ascii');a=int.from_bytes(out[o+8:o+12],'little')*2048;n=int.from_bytes(out[o+12:o+16],'little');data=out[a:a+n];old=members[name];expected=replacements.get(name,source[old['offset']:old['offset']+old['size']]);require(data==expected,'Independent member extraction '+name);extracted[name]=data;validation.append(dict(name=name,source_sha256=old['sha256'],output_sha256=sha(data),modified=name in replacements))
    require(set(extracted)==set(members),'Independent member coverage');parse_jam(out)
    verify_candidate(inf,extracted['strings.inf'],segments,records,entries)
    # Independent semantic line parse checks all 1115 keys and protected lines.
    lines=extracted['strings.inf'].decode('utf-16').splitlines(keepends=True);parsed={}
    for line in lines[1:]:
        m=re.fullmatch(r'([A-Za-z0-9_]+)\s*=\s*"(.*)"\r\n',line);require(m is not None and m[1] not in parsed,'INF reparse');parsed[m[1]]=line
    selected={e['source_key']:e['draft_text'] for e in entries}
    require(len(parsed)==1115,'INF reparse count')
    for r in records:require(parsed[r['key']]==r['prefix']+selected.get(r['key'],r['raw_value'])+r['suffix'],'Re-extracted wording/protected line')
    for p,h in inputs.items():checked(p,h)
    info=dict(candidate_version='003',old_normalized_sampling_endpoints_verified=900,status='NON_DISTRIBUTABLE_STATIC_RESOURCE_CANDIDATE',human_approved=False,distribution_eligible=False,runtime_verified=False,policy='development_only_explicit_63_selection',source_iso_bytes=ISO_SIZE,source_iso_sha256=ISO_SHA,source_group_bytes=len(source),source_group_sha256=GROUP_SHA,candidate_bytes=len(out),candidate_sha256=sha(out),growth=len(out)-len(source),selected_strings=63,preserved_strings=1052,members=58,modified_members=4,preserved_members=54,fonts=fonts,textures=len(parse_txd(txdsource)[1]),replaced_textures=2,inputs=inputs,wording_bindings=[dict(wording_id=k,text=v) for k,v in bindings],writes=writes,appends=appends,txd_plan=txdplan,inf_segments=segments,member_checks=validation,checks=['Complete protected-header inverse and exact packed-body coverage','Exact whole-output difference coverage','Direct ISO group and all 58 member byte comparison','Independent extraction of every output member','All 1052 unselected INF records identical','Pinned 63 wording identities and exact per-font demand','All 54 unchanged logical members preserved; stale old extents not retained','Full TXD and nested native chunk reparse','Full final-file byte readback'],limits=['No runtime proof; no ISO created or modified.','Identified type0 sequential read byte selection verified; runtime acceptance, allocation, residency and GPU upload unproved.','Unknown JAM fields are preserved, not interpreted or normalized.','Human wording and font design approval absent.','Conditional SIMPLE lock-key route unresolved.','Layout, filtering, spacing, clipping and transitions untested.','System-font candidate, Final Cut 21 drafts, six warning drafts, dynamic text and full corpus excluded.','Original one-glyph PoC baseline unchanged.'])
    from verify_jam_sequential_003 import simulate, regression
    desired={name:sha(data) for name,data in extracted.items()}
    info['sequential_loader']=simulate(out,desired)
    require(info['sequential_loader']['pass'],'Sequential selection failed')
    info['loader_regression']=regression(out)
    info['layout']='compact_sequential_directory_order'
    info['producer_sha256']=sha(Path(__file__).read_bytes())
    for path in ('docs/jam_loading_constraints_001.md','work/analysis/jam_loading_constraints_001.json','docs/iso_media_capacity_001.md'):
        info['inputs'][path]=sha((ROOT/path).read_bytes())
    assets={'global_en.group':out,'verification.json':js(info),'NON_DISTRIBUTABLE.txt':b'LOCAL ENGINEERING RESOURCE CANDIDATE ONLY. UNAPPROVED. RUNTIME NOT RUN. NOT A PATCH OR RELEASE. DO NOT DISTRIBUTE.\r\n'}
    return assets,info

def write_outputs(out,assets):
    require(out.is_relative_to((ROOT/'work').resolve()) and out!=(ROOT/'work').resolve(),'Output outside work child')
    if out.exists():raise FileExistsError('Refuse output collision: '+str(out))
    out.mkdir(parents=True,exist_ok=False)
    for name,data in assets.items():
        with (out/name).open('xb') as f:f.write(data)
        require((out/name).read_bytes()==data,'Full readback '+name)

def main():
    p=argparse.ArgumentParser();p.add_argument('--output-dir',default='work/menu_resource_candidate_003');args=p.parse_args();out=(ROOT/args.output_dir).resolve()
    if out.exists():raise FileExistsError('Refuse output collision: '+str(out))
    assets,info=build_data();write_outputs(out,assets);print(json.dumps({k:info[k] for k in ('status','candidate_bytes','growth','fonts','textures','candidate_sha256')}))
if __name__=='__main__':main()
