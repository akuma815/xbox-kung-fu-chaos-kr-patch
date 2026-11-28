import pathlib,json,hashlib
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def fh(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=R/'work/integrated_development_image_012/PACKAGE_FREEZE.json';x=json.loads(p.read_bytes());result={}
assert fh(p)=='a0277eee03634aa534b9b420dd5e52925425efecc2bb0264e1276ff6419d617c'
for name,h in x['files'].items():
 if name.endswith('.iso'):continue
 actual=fh(R/name);assert actual==h,name;result[name]=actual
(W/'producer_pins_before.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print('PRODUCER_FILES_PASS',len(result))
