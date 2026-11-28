from pathlib import Path
import importlib.util,json,copy
D=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('bounded_builder',D/'build.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
src=(D.parents[1]/'extracted/disc/default.xbe').read_bytes();p=json.loads((D/'expected_writes.json').read_text())['writes'];results=[]
def rejection(name,plan,expected):
 try:m.validate_plan(src,plan)
 except ValueError as e:
  if str(e)!=expected:raise AssertionError((name,str(e),expected))
  results.append(dict(name=name,rejected_by=str(e)));return
 raise AssertionError(name)
q=copy.deepcopy(p);q[0]['offset']+=100;q[0]['expected_hex']=src[q[0]['offset']:q[0]['offset']+37].hex();rejection('Valid source bytes at unauthorized range',q,'protected range')
q=copy.deepcopy(p);q[0]['final_hex']='90'*37;rejection('Altered candidate code at approved range',q,'fixed byte specification')
q=copy.deepcopy(p);q[1]['offset']=m.O;rejection('Overlapping checksum writer',q,'overlapping writers')
(D/'targeted_negative_controls.json').write_text(json.dumps(results,indent=2)+'\n')
print(results)
