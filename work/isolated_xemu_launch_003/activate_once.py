"""One authorized activation. Default inert; --run-once requires final review pins."""
from pathlib import Path
import hashlib, json, sys, types, time
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'isolated_xemu_launch_001'
REVIEW=ROOT.parent/'isolated_xemu_launch_review_003'/'ACTIVATION_REVIEW.json'

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    if sys.argv[1:]!=['--run-once']:raise SystemExit('Inert unless explicitly --run-once')
    if (ROOT/'ATTEMPT_STARTED.json').exists():raise RuntimeError('Attempt already consumed')
    review=json.loads(REVIEW.read_text())
    if review['verdict']!='PASS_ACTIVATION_BINDING':raise RuntimeError('Final review pending')
    pins=review['activation_files']
    if set(pins)!={'owner_controller.py','READINESS.json','PREPARED_ASSETS.json','ACTIVATION.json','activate_once.py'}:raise RuntimeError('Incomplete review binding')
    for n,h in pins.items():
        if digest(ROOT/n)!=h:raise RuntimeError('Activation changed: '+n)
    activation=json.loads((ROOT/'ACTIVATION.json').read_text(encoding='utf-8'))
    if activation['message_id']!='Sentinel_770206abf7088191a95d2b773b0bf4fc' or hashlib.sha256(activation['transcript'].encode()).hexdigest()!=activation['transcript_sha256']:raise RuntimeError('Authorization binding mismatch')
    if digest(OLD/'PACKAGE_FREEZE.json')!=activation['package_freeze_sha256']:raise RuntimeError('Original freeze changed')
    oldfreeze=json.loads((OLD/'PACKAGE_FREEZE.json').read_text())
    originalreview=json.loads((ROOT.parent/'isolated_xemu_launch_review_001'/'REVIEW.json').read_text())
    if originalreview['reviewed_files']!=oldfreeze['files'] or originalreview['verdict']!='PASS_FILE_ONLY_PREPARATION_REVIEW':raise RuntimeError('Original review mismatch')
    # Used instance001 is preserved, never revalidated or read here.
    if digest(OLD/'prepare_config.py')!=oldfreeze['files']['prepare_config.py']:raise RuntimeError('Authored config source changed')
    if digest(ROOT/'PACKAGE_FREEZE.json')!=review['package_freeze_sha256']:raise RuntimeError('Fresh package changed')
    for n,h in json.loads((ROOT/'PACKAGE_FREEZE.json').read_text())['files'].items():
        if digest(ROOT/n)!=h:raise RuntimeError('Fresh preparation changed: '+n)
    adapter=ROOT.parent/'ending_rsp_discovery_adapter_002'
    if digest(adapter/'PACKAGE_FREEZE.json')!=activation['adapter_freeze_sha256'] or review['adapter_freeze_sha256']!=activation['adapter_freeze_sha256']:raise RuntimeError('Adapter review mismatch')
    for n,h in json.loads((adapter/'PACKAGE_FREEZE.json').read_text())['files'].items():
        if digest(adapter/n)!=h:raise RuntimeError('Adapter changed: '+n)
    source=(ROOT/'owner_controller.py').read_bytes()
    if hashlib.sha256(source).hexdigest()!=pins['owner_controller.py']:raise RuntimeError('Controller changed at load')
    controller=types.ModuleType('authorized_owner_controller');controller.__file__=str(ROOT/'owner_controller.py')
    exec(compile(source,controller.__file__,'exec'),controller.__dict__)
    readiness=controller.dry_run()
    originalready=json.loads((OLD/'READINESS.json').read_text())
    expectedpaths={k:v.replace('isolated_xemu_launch_001','isolated_xemu_launch_003') for k,v in originalready['paths'].items()}
    if readiness['paths']!=expectedpaths or readiness['port']!=43217 or readiness['blockers']:raise RuntimeError('Readiness scope mismatch')
    controller.validate_files_before_launch()
    assets=json.loads((ROOT/'PREPARED_ASSETS.json').read_text())
    identities={i['destination']:(Path(i['destination']).stat().st_dev,Path(i['destination']).stat().st_ino) for i in assets}
    smallrefs={ROOT/n:h for n,h in pins.items()}
    smallrefs[REVIEW]=digest(REVIEW)
    smallrefs[ROOT/'PACKAGE_FREEZE.json']=review['package_freeze_sha256']
    smallrefs[OLD/'PACKAGE_FREEZE.json']=activation['package_freeze_sha256']
    smallrefs[adapter/'PACKAGE_FREEZE.json']=activation['adapter_freeze_sha256']
    approval={k:activation[k] for k in ['message_id','transcript_sha256']}
    approval.update(approval_record=str(ROOT/'ACTIVATION.json'),storage_record=str(ROOT/'PREPARED_ASSETS.json'),preparation_record=str(REVIEW))
    retained=[]
    def verify(process,instance):
        for p,h in smallrefs.items():
            if digest(p)!=h:raise RuntimeError('Trusted reference changed: '+str(p))
        for path,identity in identities.items():
            p=Path(path);st=p.stat()
            if (st.st_dev,st.st_ino)!=identity or st.st_nlink!=1:raise RuntimeError('Private input identity changed')
            if any(q.lstat().st_file_attributes & 0x400 for q in (p,*p.parents)):raise RuntimeError('Private path alias')
        if process is None:
            if instance is not None or retained:raise RuntimeError('Invalid prelaunch callback')
        else:
            from dataclasses import asdict
            from windows_owned_transport import _WindowsAPI
            import subprocess
            if type(process) is not subprocess.Popen or asdict(instance.paths)!=readiness['paths']:raise RuntimeError('Unexpected retained launch')
            if instance.host!='127.0.0.1' or instance.port!=43217:raise RuntimeError('Endpoint scope changed')
            expected=[readiness['paths']['executable'],'-config_path',readiness['paths']['config'],'-gdb','tcp:127.0.0.1:43217']
            if process.args!=expected:raise RuntimeError('Retained arguments mismatch')
            identity=_WindowsAPI().process_identity(process)
            if identity!=(instance.pid,instance.started_filetime,instance.paths.executable):raise RuntimeError('Retained identity mismatch')
            record=json.loads((ROOT/('runtime_'+instance.launch_id+'.json')).read_text())
            if record['identity']!=list(identity) or record['argv']!=expected or record['launch_id']!=instance.launch_id:raise RuntimeError('Actual launch record mismatch')
            if not retained:retained.append((process,instance,identity))
            elif retained[0]!=(process,instance,identity):raise RuntimeError('Original retained launch replaced')
        return approval.copy()
    verify(None,None)
    with (ROOT/'ATTEMPT_STARTED.json').open('x',encoding='utf-8') as f:json.dump({'started_ns':time.time_ns(),'message_id':approval['message_id'],'no_retry':True,'initial_inputs_verified':True},f)
    result=controller.run_once(verify)
    print(json.dumps(result,default=lambda v:{'hex':v.hex()} if isinstance(v,bytes) else str(v)),flush=True)

if __name__=='__main__':main()
