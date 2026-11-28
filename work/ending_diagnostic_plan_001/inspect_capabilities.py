"""Static diagnostic capability inventory; never launches or contacts xemu."""
from pathlib import Path
import re,hashlib,json,struct,sys,shutil,importlib.util
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
P=Path(r'H:\xemu-win-release\xemu.exe');b=P.read_bytes();H=lambda v:hashlib.sha256(v).hexdigest()
assert H(b)=='7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7'
pe=struct.unpack_from('<I',b,0x3c)[0];assert b[:2]==b'MZ' and b[pe:pe+4]==b'PE\0\0'
terms=['-config_path','xemu.toml','eeprom_path','hdd_path','Failed to generate EEPROM','Failed to open EEPROM','Invalid EEPROM','Failed to open hard disk image','XEMU_','XDG_CONFIG_HOME','-snapshot ','-gdb ','-s ','-qmp ','-monitor ','-mon [','-S ','-trace ','-d item','-D logfile','-dfilter ','gdbstub_hit_break','gdbstub_hit_watchpoint','gdbstub_op_stepping','qXfer:features','qemu.sstep','human-monitor-command','query-commands','query-qmp-schema','qmp_capabilities','memsave','dump-guest-memory','trace-event-get-state','trace-event-set-state','show the cpu registers','show available trace-events','virtual memory dump','physical memory dump','gva2gpa','gpa2hva','include FPU registers','fc24584ce88f0915ad7f04775bb7712c2e3f49ee']
strings=[(m.start(),m.group().decode('ascii')) for m in re.finditer(rb'[\x20-\x7e]{4,}',b)]
out={'scope':'Static bytes/documentation and executable discovery only. No xemu launch, process controls, debugger/network connection, UI, config read, HDD/EEPROM contents, or image modification. Binary strings show compiled support, not a verified live endpoint or successful operation.','executable':{'path':str(P),'size':len(b),'sha256':H(b),'file_version_from_powershell_metadata':'0.8.136','pe_machine':hex(struct.unpack_from('<H',b,pe+4)[0])},'string_evidence':{},'help_blocks':{},'clients_on_PATH':{},'python_modules':{}}
for term in terms:
 out['string_evidence'][term]=[{'file_offset':hex(o),'ascii':s} for o,s in strings if term in s][:12]
for name,a,z in [('debugger_cli',0xea9038,0xea9540),('memory_commands',0xec7280,0xec73c0),('dump_commands',0xec7876,0xec793c),('register_commands',0xec5159,0xec5228),('dump_guest_help',0xec7ec5,0xec8110),('logging_categories',0xeb09d0,0xeb0e10)]:
 out['help_blocks'][name]=[{'file_offset':hex(o),'ascii':s} for o,s in strings if a<=o<z]
for n in ['gdb.exe','gdb-multiarch.exe','lldb.exe','cdb.exe','windbg.exe','ncat.exe','nc.exe','socat.exe','python.exe']:
 out['clients_on_PATH'][n]=shutil.which(n)
for n in ['socket','json','struct']:
 spec=importlib.util.find_spec(n);out['python_modules'][n]=None if spec is None else spec.origin

client_paths=[r'C:\msys64\mingw64\bin\gdb.exe',r'C:\msys64\ucrt64\bin\gdb.exe',r'C:\msys64\usr\bin\gdb.exe',r'C:\MinGW\bin\gdb.exe',r'C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe',r'C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\windbg.exe',r'C:\Program Files\LLVM\bin\lldb.exe']
out['standard_client_paths']={p:Path(p).is_file() for p in client_paths}
out['existing_helper_search']={'roots':['work','workspace','tests'],'suffixes':['.py','.ps1'],'maximum_bytes':1000000,'terms':['qmp_capabilities','human-monitor-command','target remote','gdb remote','qmp_socket'],'matches':[],'excluded':'This new diagnostic plan directory'}
for root in out['existing_helper_search']['roots']:
 for p in (R/root).rglob('*'):
  if W in p.parents:continue
  if p.is_file() and p.suffix.lower() in ['.py','.ps1'] and p.stat().st_size<1000000:
   data=p.read_bytes();text=data.decode('utf-8-sig',errors='replace').lower()
   if any(t in text for t in out['existing_helper_search']['terms']):out['existing_helper_search']['matches'].append({'path':str(p.relative_to(R)),'sha256':H(data)})

out['document_pins']={q:H((R/q).read_bytes()) for q in ['docs/isolated_runtime_feasibility_001.md','work/local_runtime_iso008_004/launch.json','work/ending_caption_builder_009/PREPUBLICATION_REPORT.md']}
out['limitations']=['No live endpoint discovery or connection attempted. No proof any running instance enabled these interfaces.','GDB CPU/thread enumeration is not established Xbox guest-thread identity.','No debugger client found on PATH is not a machine-wide absence claim.','Existing socket/JSON modules could support a future bounded QMP client; no client or RSP implementation is tested.','Full memory dumps may include unrelated private guest state; prefer bounded code/data/register reads.','Breakpoints, stepping, stop/continue and endpoint activation change runtime state and require separate authorization.']
payload=json.dumps(out,indent=2)+'\n';p=W/'capability_evidence.json'
if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==payload
else:
 with p.open('x',encoding='utf-8') as f:f.write(payload)
print('PASS static inventory; evidence SHA256',H(p.read_bytes()))
