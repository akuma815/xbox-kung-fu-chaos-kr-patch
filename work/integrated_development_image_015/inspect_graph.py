import sys,pathlib,importlib.util,json
sys.dont_write_bytecode=True
R=pathlib.Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('b14',R/'work/integrated_development_image_014/build.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
p,a,fs,plan=m.prepare()
print('PREPARED',len(p),len(a),list(a),flush=True)
print('SOURCE',m.core.SOURCE)
print('VIDEO',fs['video/nc_intro_en.wmv'])
print('APPS',plan['appends'])
print('TREE',plan['expected_filesystem']['video/nc_intro_en.wmv'])
(R/'work/integrated_development_image_015/inspection.json').write_text(json.dumps({'pins':p,'filesystem':fs,'plan':plan},indent=2))
