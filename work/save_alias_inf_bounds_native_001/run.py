from pathlib import Path
import subprocess,json,hashlib,time,sys
D=Path(__file__).resolve().parent;R=D.parents[1];H=lambda b:hashlib.sha256(b).hexdigest();compiler=Path(r'C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe')
# Set inherited native error policy before even starting CLR; child repeats it.
import ctypes
ctypes.windll.kernel32.SetErrorMode(0x8003)
def launch(name,args,timeout):
 t=time.time()
 try:
  p=subprocess.run(args,cwd=D,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=timeout,creationflags=subprocess.CREATE_NO_WINDOW)
  out={'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'timeout':False}
 except subprocess.TimeoutExpired as ex:out={'timeout':True,'stdout':str(ex.stdout),'stderr':str(ex.stderr)}
 out.update(seconds=round(time.time()-t,3),creationflags='CREATE_NO_WINDOW',error_mode='SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX')
 path=D/(name+'.json');assert not path.exists(),'retain previous launches, use new name';path.write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2));return out
for rel,h in json.loads((D/'prior_pins.json').read_text()).items():assert H((R/rel).read_bytes())==h
if sys.argv[1]=='build':
 out=launch('compile_result',[str(compiler),'/nologo','/platform:x86','/target:exe','/out:'+str(D/'Harness.exe'),str(D/'Harness.cs')],60);assert out.get('returncode')==0
 pins={str(p):H(p.read_bytes()) for p in [compiler,D/'Harness.cs',D/'Harness.exe',D/'template.bin',D/'relocations.tsv',D/'cases.tsv',D/'assembly.json',D/'fixtures.json',D/'prior_pins.json']};(D/'pins.json').write_text(json.dumps(pins,indent=2))
else:
 for path,h in json.loads((D/'pins.json').read_text()).items():assert H(Path(path).read_bytes())==h
 mode=sys.argv[1];name=sys.argv[2] if len(sys.argv)>2 else mode+'_result';out=launch(name,[str(D/'Harness.exe'),str(D),mode],90)
 for rel,h in json.loads((D/'prior_pins.json').read_text()).items():assert H((R/rel).read_bytes())==h
 if mode in ['full','smoke']:assert out.get('returncode')==0
