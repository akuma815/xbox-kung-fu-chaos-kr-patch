"""Read-only in-memory faults against the full production verifier, never file mutations."""
import pathlib, sys
sys.dont_write_bytecode=True
import build
class ReadFault:
    def __init__(self,f,offset,mode):self.f=f;self.offset=offset;self.mode=mode
    def __enter__(self):return self
    def __exit__(self,*a):self.f.close()
    def seek(self,*a):return self.f.seek(*a)
    def tell(self):return self.f.tell()
    def read(self,n=-1):
        p=self.f.tell();b=self.f.read(n)
        if self.mode=='extra' and p==self.offset and not b:return b'X'
        if p<=self.offset<p+len(b):
            i=self.offset-p
            if self.mode=='truncate':return b[:i]
            b=b[:i]+bytes([b[i]^1])+b[i+1:]
        return b
class Target:
    def __init__(self,path,offset,mode):self.path=path;self.offset=offset;self.mode=mode
    def open(self,*a):return ReadFault(self.path.open(*a),self.offset,self.mode)
    def stat(self):return self.path.stat()
pins,assets,fs,plan=build.prepare(build.W/'selection.json')
path=build.B/'KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso'
loading=next(w['offset'] for w in plan['writes'] if w['writer']=='loading_logo_en_bc3')
tests=[('protected-prefix',12345,'flip'),
       ('directory-field',fs['loader_en.group']['directory_entry_offset']+4,'flip'),
       ('loading-registered-block',loading,'flip'),
       ('loading-protected-bar',fs['loader_en.group']['offset']+137616+39*64*16,'flip'),
       ('loading-JAM-header',fs['loader_en.group']['offset'],'flip'),
       ('final-XBE-code',fs['default.xbe']['offset']+0x126722,'flip'),
       ('global-append',plan['appends'][0]['offset']+4096,'flip'),
       ('frontend-truncated',plan['output_size']-1,'truncate'),
       ('unexplained-tail',plan['output_size'],'extra')]
results=[]
for label,offset,mode in tests:
    try:build.verify(Target(path,offset,mode),assets,fs,plan)
    except ValueError as e:
        results.append({'test':label,'rejected':True,'reason':str(e)});print(label+': rejected',flush=True)
    else:raise ValueError('corruption accepted '+label)
build.put(build.W/'corruption_tests.json',build.enc({'scope':'Same-author full-verifier in-memory fault injection; source/output files unchanged. Not runtime or independent proof.','artifact_sha256':build.fh(path),'tests':results,'test_script_sha256':build.fh(pathlib.Path(__file__))}))
