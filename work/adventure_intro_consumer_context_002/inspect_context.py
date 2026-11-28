import pathlib,importlib.util,struct,json,hashlib,sys
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
spec=importlib.util.spec_from_file_location('oldinspect',P/'work/closing_speech_path_001/inspect.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def calls(target):
 out=[]
 for a,s,f,z in m.secs:
  for o in range(f,f+z-5):
   if m.b[o]==0xe8 and a+o-f+5+struct.unpack_from('<i',m.b,o+1)[0]==target:out.append(a+o-f)
 return out
if sys.argv[1]=='calls':
 for x in sys.argv[2:]:print(x,[hex(v) for v in calls(int(x,16))])
elif sys.argv[1]=='dis':print(m.dis(int(sys.argv[2],16),int(sys.argv[3],16)))
elif sys.argv[1]=='refs':
 for x in sys.argv[2:]:print(x,[hex(m.va(v)) for v in m.hits(struct.pack('<I',int(x,16)))])
