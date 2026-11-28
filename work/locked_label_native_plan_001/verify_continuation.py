"""Read-only continuation evidence; writes only a new JSON when requested."""
import sys,json,re,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'workspace/scripts'))
from analyze_jam import txd
from survey_text_populations import parse_metadata
import analyze_font_asset_loading as x
H=lambda b:hashlib.sha256(b).hexdigest()
def req(v,m):
 if not v:raise ValueError(m)
def main():
 s=json.loads((R/'work/analysis/text_population_survey_001.json').read_text());source_iso=next((R/'original').glob('*.iso'));screens=[];scanned=[]
 with source_iso.open('rb') as f:
  for c in s['containers']:
   for m in c['members']:
    if not m['name'].endswith('.fes'):continue
    f.seek(c['iso_offset']+m['offset']);b=f.read(m['size']);req(len(b)==m['size'],'member truncated')
    record={'container':c['container'],'member':m['name'],'iso_offset':c['iso_offset']+m['offset'],'size':len(b),'sha256':H(b)};scanned.append(record)
    text=b.decode('utf8',errors='replace')
    if 'CURSOR_USAGE_SINGLE_CHAR' not in text and 'CURSOR_USAGE_MULTI_CHAR' not in text:continue
    tags=[]
    for z in re.finditer(r'<(SCREEN|CURSOR|OPTION)\b([^>]*)>',text):
     attrs=dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"',z[2]));tags.append({'tag':z[1],'line':text.count('\n',0,z.start())+1,'attributes':attrs})
    screens.append({**record,'tags':tags})
 dictionary_path='work/expanded_font_dictionary_007_three_font/assets/global_en.txd';resource_path='work/expanded_text_resources_006/global_en.group';db=(R/dictionary_path).read_bytes();gb=(R/resource_path).read_bytes()
 _,_,members=parse_metadata(gb[:4096],len(gb));m=next(m for m in members if m['name']=='global_en.txd');req(db==gb[m['offset']:m['offset']+m['size']],'resource dictionary mismatch')
 old=(R/'extracted/jam/global_en/global_en.txd').read_bytes();ot=next(t for t in txd(old)['textures'] if t['name']=='fe_locked');nt=next(t for t in txd(db)['textures'] if t['name']=='fe_locked');on=old[ot['struct_offset']:ot['struct_offset']+ot['struct_size']];nn=db[nt['struct_offset']:nt['struct_offset']+nt['struct_size']];req(on==nn,'expanded texture changed')
 build=R/'build/poc_integrated_1010_006';plan=json.loads((build/'expected_writes.json').read_text());ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');iso=next(build.glob('*.iso'))
 with iso.open('rb') as f:
  f.seek(ap['offset']);ig=f.read(ap['size']);req(ig==gb and H(ig)==ap['sha256'],'ISO006 group mismatch')
  de=plan['baseline_filesystem']['global_en.group']['directory_entry_offset'];f.seek(de);directory=f.read(14)
  sector,size=struct.unpack_from('<II',directory,4);req(sector*2048==ap['offset'] and size==len(gb),'live ISO006 directory placement')
 regions=[]
 for name,a,z in [('sprite_descriptor_defaults',0x38750,0x387bc),('sprite_constructor_white_input',0x38862,0x388a3),('quad_constructor_color_store',0x37bd0,0x37bf5)]:
  raw=x.b[x.off(a):x.off(z)];ii=list(x.md.disasm(raw,a));req(sum(i.size for i in ii)==len(raw),'decode extent')
  regions.append({'name':name,'va':hex(a),'file_offset':x.off(a),'raw_hex':raw.hex(),'sha256':H(raw),'instructions':[{'va':hex(i.address),'mnemonic':i.mnemonic,'operands':i.op_str,'bytes':i.bytes.hex()} for i in ii]})
 return {'schema':1,'source_xbe_sha256':H(x.b),'fes_scan':{'members':len(scanned),'member_identities':scanned,'matching_resources':screens,'multi_char_exact_literal_matches':sum('CURSOR_USAGE_MULTI_CHAR' in json.dumps(q) for q in screens),'scope':'All .fes members in existing 176-JAM source survey; UTF-8-compatible literal/tag inspection, not parser execution or runtime reachability'},'current_placement':{'dictionary':{'path':dictionary_path,'sha256':H(db),'size':len(db)},'resource':{'path':resource_path,'sha256':H(gb),'size':len(gb),'txd_member_offset':m['offset']},'iso006':{'path':str(iso.relative_to(R)),'size':iso.stat().st_size,'full_hash_status':'not freshly rehashed; exact live directory and full appended global group re-read','directory_entry_offset':de,'directory_entry_prefix_hex':directory.hex(),'group_offset':ap['offset'],'group_size':ap['size']},'original_native_struct_offset':ot['struct_offset'],'current_native_struct_offset':nt['struct_offset'],'struct_size':len(nn),'struct_sha256':H(nn),'pixel_payload_sha256':H(nn[92:]),'native_bytes_unchanged':True,'payload_offsets':{'dictionary':nt['struct_offset']+92,'resource':m['offset']+nt['struct_offset']+92,'iso006':ap['offset']+m['offset']+nt['struct_offset']+92},'all_other_texture_identity_check':'Not claimed here; only fe_locked native compared'},'additional_byte_regions':regions,'adopted_development_policy':{'envelope_half_open':[12,4,116,28],'protected_blocks':100,'authority':'Parent task instruction adopts isolated development envelope, not human art approval','text_free_reference':'Transparent RGBA canvas within envelope, comparison reference only, not recovered hidden background'},'limits':['Resource co-membership and attribute strings are concrete inputs; selected-object pointer assignment and normal-play screen reachability not fully joined.','No exact MULTI_CHAR literal in surveyed FES; does not prove absence from binary/programmatic or other resource paths.','Numeric descriptor blend defaults are established; final GPU state and all later tint writers not exhaustively proven.','Global dictionary load/lifetime remains unresolved after resident lookup; no runtime claims.']}
if __name__=='__main__':
 d=main();p=O/'continuation_evidence.json'
 if '--write-report' in sys.argv:
  with p.open('x',encoding='utf8') as f:json.dump(d,f,ensure_ascii=False,indent=2)
 else:req(json.loads(p.read_text('utf8'))==d,'report mismatch')
 print(json.dumps({'fes_scanned':d['fes_scan']['members'],'screens':len(d['fes_scan']['matching_resources']),'placement':d['current_placement']},indent=2))

