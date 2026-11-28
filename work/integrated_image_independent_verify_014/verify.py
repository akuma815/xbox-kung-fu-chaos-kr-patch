import sys,pathlib,json,hashlib,struct,re,copy,importlib.util
sys.dont_write_bytecode=True
import numpy as np
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
s=importlib.util.spec_from_file_location('previous_independent',R/'work/integrated_image_independent_verify_013/verify.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
S=v.S;B=R/'build/poc_integrated_1010_013/KungFuChaos_Integrated1010_HUD64_BioNames9_Exit2_Dev_013.iso'
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
def fh(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def J(p):return json.loads((R/p).read_bytes())
def put(n,x):(W/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def jam(b):
 ck(b[:4]==b'JAM1','JAM magic');n=struct.unpack_from('<I',b,544)[0];out={};ext=[]
 for i in range(n):
  p=556+28*i;row=struct.unpack_from('<7I',b,p);name=b[p+row[1]:b.index(0,p+row[1])].decode('ascii');a=row[2]*2048;z=a+row[3]
  ck(name not in out and 0<=a<=z<=len(b),'JAM identity bounds');out[name]=(a,z,p);ext.append((a,(z+2047)//2048*2048))
 for x,y in zip(sorted(ext),sorted(ext)[1:]):ck(x[1]<=y[0],'JAM rounded overlap')
 return out
PAT=re.compile(r'^([A-Za-z0-9_]+)(\s*=\s*")(.*)("\r?\n|"$)',re.M)
def records(b):
 ck(b[:2]==b'\xff\xfe' and len(b)%2==0,'INF encoding');t=b[2:].decode('utf-16le');out={}
 for m in PAT.finditer(t):
  k=m[1];ck(k not in out,'duplicate INF key');out[k]=dict(a=2+2*m.start(),z=2+2*m.end(),pre=m[1]+m[2],value=m[3],post=m[4])
 ck(len(out)==1115,'INF population');return out
def replace(b,values):
 rs=records(b);out=bytearray();pos=0
 for k,r in rs.items():
  out.extend(b[pos:r['a']]);out.extend((r['pre']+values.get(k,r['value'])+r['post']).encode('utf-16le'));pos=r['z']
 out.extend(b[pos:]);return bytes(out)
def pins():
 out={}
 gates={'work/integrated_image_independent_verify_013/PACKAGE_FREEZE.json':'07a9719c4355ede548f0e70eb133063401b5f37921c7a781c76363e50ce7b1a2','work/integrated_development_image_013/PACKAGE_FREEZE.json':'9d6ea9d3ef95e3610ab641a30749d8aed90a617763679fe2a388a35ae002c27c','work/combat_lock_route_review_001/PACKAGE_FREEZE.json':'c1d21f38d86d9e3ae8b0e3b459da6ce72ba9df2ce788ddd3c44fe3fb7cfa1e46'}
 for p,h in gates.items():
  ck(fh(R/p)==h,'freeze '+p);out[p]=h
  for n,d in J(p)['files'].items():
   f=pathlib.Path(n) if (R/n).is_file() else pathlib.Path(p).parent/n;hh=d['sha256'] if isinstance(d,dict) else d;ck(fh(R/f)==hh,'frozen member '+str(f));out[str(f)]=hh
 for p in ['workspace/text/translation/combat_lock_development_selection_001.json','workspace/text/source/global_en_strings.json','extracted/jam/global_en/strings.inf','work/remaining_translation_inventory_001/text_held_105.json','work/analysis/ui_font_requirements_018.json','build/poc_integrated_1010_012/expected_writes.json']:
  out[p]=fh(R/p)
 ck(out['workspace/text/translation/combat_lock_development_selection_001.json']=='daabe2d4c4d26ab7e9f983367a17c911d266481bb7f9f3b385f15464dc9bbead','selection identity')
 for p,h in J('work/combat_lock_route_review_001/review.json')['inputs'].items():
  ck(fh(R/p)==h,'review dependency '+p);out[p]=h
 return out
fsys=v.v.q.v.filesystem;asset=v.v.q.v.asset

def prepare():
 put('pins_before.json',pins());fb,_=fsys(B);old=asset(B,fb['global_en.group']);m=jam(old);a,z,p=m['strings.inf'];base=old[a:z];rs=records(base);selection=J('workspace/text/translation/combat_lock_development_selection_001.json');values={e['source_key']:e['draft_text'] for e in selection['entries']};ck(len(values)==4,'selection count');source=(R/'extracted/jam/global_en/strings.inf').read_bytes();sr=records(source)
 abc_a,abc_z,_=m['fe_font_simple.abc'];abc=old[abc_a:abc_z];n=struct.unpack_from('<I',abc,24)[0];glyphs={struct.unpack_from('<H',abc,28+i*24+22)[0] for i in range(1,n)}
 def validate_selection(sel):
  ck(set(sel)==set(values),'selection population')
  for k,t in sel.items():
   ck(re.findall(r'\d+',t)==['4'] and not any(c in t for c in '\\"\r\n\0'),'control/record boundary');ck(not (set(map(ord,t))-glyphs),'glyph coverage');ck(t==values[k],'exact individually authored prose')
 validate_selection(values)
 for e in selection['entries']:
  r=sr[e['source_key']];ck(r['value']==e['source_text']==rs[e['source_key']]['value'],'source value');ck(H(source[r['a']:r['z']])==e['source_line_sha256'],'source line identity');ck(H(e['draft_text'].encode())==e['draft_text_utf8_sha256'],'wording identity')
 inf=replace(base,values);nr=records(inf);ck(len(base)==120332 and len(inf)==120158,'current derived length');ck(replace(base,{})==base,'all-record no-op')
 ck(sum(nr[k]['value']==rs[k]['value'] for k in rs)==1111,'1111 untouched records')
 held=J('work/remaining_translation_inventory_001/text_held_105.json')['records'];held=[r['key'] for r in held if r['key'] not in values];ck(len(held)==101 and all(nr[k]['value']==sr[k]['value'] for k in held),'101 held source exact')
 # Full source reconstruction of all values with exact source framing, including inherited LifeUp revisions.
 source_first=replace(source,{k:r['value'] for k,r in nr.items()});ck(source_first==inf,'source-first complete INF')
 end=((z+2047)//2048)*2048;ck((a+len(inf)+2047)//2048==(z+2047)//2048,'same read rounding');ck(not any(old[z:end]),'baseline padding zero');out=bytearray(old);out[a:end]=inf+bytes(end-a-len(inf));struct.pack_into('<I',out,p+12,len(inf));out=bytes(out);nm=jam(out)
 for k in m:
  x,y,h=m[k];xx,yy,hh=nm[k];ck(x==xx and h==hh,'all member offsets')
  if k!='strings.inf':ck(y==yy and old[x:y]==out[xx:yy],'all other member bytes')
 (W/'global_en.group.expected').write_bytes(out);(W/'strings.inf.expected').write_bytes(inf);d=v.delta(old,out,fb['global_en.group']['sector']*2048,'independently-authored-four-INF');v.v.disjoint(d);put('delta.json',d)
 neg={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,UnicodeError,struct.error) as ex:neg[label]=str(ex);return
  raise ValueError('NEGATIVE ACCEPTED '+label)
 k=next(iter(values))
 for label,sel in [('selection omitted',{x:t for x,t in values.items() if x!=k}),('prose changed',dict(values,**{k:values[k]+' '})),('control inserted',dict(values,**{k:values[k]+'\\n'})),('missing glyph',dict(values,**{k:values[k]+'\U0010ffff'})),('record boundary',dict(values,**{k:values[k]+'"\r\nBOGUS = "'}))]:reject(label,lambda sel=sel:validate_selection(sel))
 def valid_group(c):
  cm=jam(c);aa,zz,pp=cm['strings.inf'];ck(zz-aa==len(inf),'logical newlength');ck(c[aa:zz]==source_first,'actual source-first INF');ck(not any(c[zz:end]),'zero read padding');ck(c[:p+12]==old[:p+12] and c[p+16:a]==old[p+16:a] and c[end:]==old[end:],'protected complement')
 valid_group(out)
 for label,pos in [('newlength',p+12),('padding',a+len(inf)),('metadata',p+8),('protected complement',len(out)-1),('glyph asset',abc_a+28),('source identity',0)]:
  q=bytearray(out);q[pos]^=1;reject(label,lambda q=q:valid_group(bytes(q)))
 put('preparation.json',dict(status='PREPARED_WAIT_FINAL_FREEZE',INF_before=len(base),INF_after=len(inf),sectors=59,selected=1014,held=101,unchanged_records=1111,negative_controls=neg,changed_bytes=sum(len(bytes.fromhex(x['after_hex'])) for x in d),source_first_INF=True));print('PREPARED',len(d),flush=True)
if __name__=='__main__':prepare()

