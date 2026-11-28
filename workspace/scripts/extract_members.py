"""Extract selected, inventoried source files without changing source media."""
import argparse, hashlib, json
from pathlib import Path, PurePosixPath
from survey_disc import ROOT, source_path

def main():
    ap=argparse.ArgumentParser();ap.add_argument('members',nargs='+');args=ap.parse_args()
    profile=json.loads((ROOT/'workspace/config/source_profile.json').read_text(encoding='utf-8'))
    inventory=json.loads((ROOT/'work/analysis/disc_inventory.json').read_text(encoding='utf-8'))
    if inventory['source_sha256']!=profile['source']['sha256']:raise ValueError('Inventory source mismatch')
    index={e['path']:e for e in inventory['entries'] if e['kind']=='file'}
    paths=[]
    for name in args.members:
        p=PurePosixPath(name)
        if p.is_absolute() or '..' in p.parts or name not in index:raise ValueError('Unknown/unsafe member '+name)
        paths.append((name,index[name],ROOT/'extracted/disc'/p))
    with source_path().open('rb') as src:
        if hashlib.file_digest(src,'sha256').hexdigest()!=profile['source']['sha256']:raise ValueError('Source SHA-256 mismatch')
        records=[]
        for name,entry,dest in paths:
            src.seek(entry['offset']);data=src.read(entry['size'])
            if len(data)!=entry['size']:raise ValueError('Short read '+name)
            digest=hashlib.sha256(data).hexdigest()
            if dest.exists():
                if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:raise FileExistsError('Refusing overwrite '+str(dest))
                state='existing_identical'
            else:
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open('xb') as out:out.write(data)
                if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:raise ValueError('Readback mismatch')
                state='extracted'
            records.append(dict(member=name,source_offset=entry['offset'],size=entry['size'],sha256=digest,result=state))
    report=ROOT/'work/analysis/extraction_manifest.json'
    previous=json.loads(report.read_text(encoding='utf-8')) if report.exists() else dict(source_sha256=profile['source']['sha256'],files=[])
    by_name={e['member']:e for e in previous['files']}
    for item in records:by_name[item['member']]=item
    previous['files']=sorted(by_name.values(),key=lambda e:e['member'])
    report.write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(records,ensure_ascii=False,indent=2))
if __name__=='__main__':main()