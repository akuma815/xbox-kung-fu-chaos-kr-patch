"""Independent read-only reread using the pre-existing QCOW2/FATX reader.
Never writes disk images. Prints JSON only. Run with python -B.
"""
import sys,pathlib,json,hashlib
sys.dont_write_bytecode=True
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R/'work/original_game_cache_readonly_001'))
import probe,inspect_cache
inspect_cache.NAMES={'global_en.group','loader_en.group','front_end_en.group','global_common.group','front_end_common.group','build.id','language.id'}
def read(path):
 probe.D=path;q=probe.QC();fs=inspect_cache.FATX(q,0x2ee80000);out=fs.selected();q.f.close();return out,fs.meta
before,bm=read(pathlib.Path(r'H:\xemu-win-release\xbox_hdd.qcow2'))
after,am=read(O/'xbox_hdd_cache_excluded.qcow2')
targets={'global_en.group','loader_en.group','front_end_en.group'}
assert set(before)-set(after)==targets
assert not targets.intersection(after)
retained={}
for name,(buf,record) in after.items():
 assert (buf,record)==before[name]
 retained[name]=dict(size=len(buf),sha256=hashlib.sha256(buf).hexdigest(),bytes_exact=True,metadata_exact=True)
assert bm['active_entry_count']==26 and am['active_entry_count']==23
print(json.dumps(dict(pass_=True,independent_prior_reader=True,active_before=26,active_after=23,absent_targets=sorted(targets),retained=retained),indent=2))
