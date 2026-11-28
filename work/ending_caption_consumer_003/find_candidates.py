from pathlib import Path
import sys,importlib.util,struct,re
P=Path(__file__).resolve().parents[2]/'work/closing_speech_path_001/inspect.py'
s=importlib.util.spec_from_file_location('prior_inspect',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
for target in [0x1a1cd0,0x44e50]:
 found=[]
 for x in re.finditer(b'[\xe8\xe9]',m.b):
  o=x.start()
  try:
   v=m.va(o)
   if v+5+struct.unpack_from('<i',m.b,o+1)[0]==target:found.append(hex(v))
  except (StopIteration,struct.error):pass
 print(hex(target),found)


