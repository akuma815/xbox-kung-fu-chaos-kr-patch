import sys,ast,struct,json,copy
from pathlib import Path
sys.dont_write_bytecode=True
import pipeline as p
from PIL import Image
R=p.R;O=p.O
rejected=[]
def reject(name,f):
 try:f()
 except (ValueError,KeyError,struct.error,UnicodeError):rejected.append(name)
 else:raise ValueError('Accepted invalid case: '+name)
t,j,m,ms,assets=p.baseline();plan,_=p.prepare()
for name,a in assets.items():
 reject(name+'_wrong_size',lambda:p.art_pixels(Image.new('RGBA',(a['w']+4,a['h'])),a))
 reject(name+'_wrong_mode',lambda:p.art_pixels(Image.new('RGB',(a['w'],a['h'])),a))
 im=Image.new('RGBA',(a['w'],a['h']));im.putpixel((0,0),(255,0,0,1));reject(name+'_alpha_spill',lambda:p.art_pixels(im,a))
a=assets[p.N[0]];n=a['edit'][0];o=a['s']+92+16*n;before=t[o:o+16];after=bytes([before[0]^1])+before[1:]
w={'writer':p.N[0],'purpose':'test only','block':n,'txd_offset':o,'jam_offset':m['offset']+o,'size':16,'before_hex':before.hex(),'after_hex':after.hex(),'before_sha256':p.H(before),'after_sha256':p.H(after)}
q=copy.deepcopy(plan);q['writes']=[w,w];reject('overlap',lambda:p.apply(q))
q=copy.deepcopy(plan);q['writes']=[dict(w,block=0)];reject('protected_block',lambda:p.apply(q))
q=copy.deepcopy(plan);q['writes']=[dict(w,before_hex=after.hex())];reject('stale_source',lambda:p.apply(q))
q=copy.deepcopy(plan);q['writes']=[dict(w,after_hex='00')];reject('short_write',lambda:p.apply(q))
reject('truncated_txd',lambda:p.natives(t[:-1]));reject('truncated_jam',lambda:p.parse_jam(j[:-1]));reject('foreign_sibling_change',lambda:p.verify(plan,bytes([t[0]^1])+t[1:],j));reject('jam_padding_change',lambda:p.verify(plan,t,j[:-1]+bytes([j[-1]^1])));reject('existing_output',lambda:p.build(O/'noop_001'))
p.js(O/'negative_tests.json',{'rejected':rejected,'count':len(rejected),'status':'PASS'})
# Reuse only read-only filesystem function definitions from the independent ISO007 verifier.
source=R/'work/integrated_image_independent_verify_007/verify.py';tree=ast.parse(source.read_text('utf8'));allowed={'ck','u','disjoint','filesystem'};module=ast.Module(body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in allowed],type_ignores=[]);ns={'struct':struct};exec(compile(module,str(source),'exec'),ns)
iso=next((R/'build/poc_integrated_1010_007').glob('*.iso'));entries,_=ns['filesystem'](iso)
def extent(name):
 e=entries[name]
 with iso.open('rb') as f:f.seek(e['sector']*2048);return f.read(e['size'])
require=p.require
require(extent('global_en.group')==j,'ISO007 group differs');xbe=extent('default.xbe');orig=(R/'extracted/disc/default.xbe').read_bytes();require(p.H(orig)==p.SPEC['consumer']['source_xbe_sha256'],'Original XBE hash');slices=list(p.SPEC['consumer']['verified_source_slices'].values())+json.loads((R/'work/film_banner_native_plan_001/additional_consumer_evidence.json').read_text('utf8'))+[row['evidence'] for row in p.SPEC['consumer']['banner_table']];evidence=[]
for ev in slices:
 o=ev['file_offset'];raw=bytes.fromhex(ev['raw_hex']);require(orig[o:o+len(raw)]==raw and xbe[o:o+len(raw)]==raw,'Consumer raw slice differs in ISO007');evidence.append({'file_offset':o,'size':len(raw),'sha256':p.H(raw),'iso_offset':entries['default.xbe']['sector']*2048+o})
p.js(O/'iso007_consumer_binding.json',{'iso_path':str(iso.relative_to(R)),'whole_iso_hash_inherited':'3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f','whole_iso_rehashed_here':False,'independent_verification_sha256':p.H((R/'work/integrated_image_independent_verify_007/verification.json').read_bytes()),'filesystem_parser_sha256':p.H(source.read_bytes()),'jam_extent':entries['global_en.group'],'jam_sha256':p.H(j),'xbe_extent':entries['default.xbe'],'embedded_xbe_sha256':p.H(xbe),'consumer_slices':evidence,'all_slices_original_and_embedded_patched_equal':True,'runtime':'NOT_RUN'})
print(json.dumps({'negative_tests':len(rejected),'consumer_slices':len(evidence),'group_extent':entries['global_en.group'],'xbe_sha256':p.H(xbe)}))
