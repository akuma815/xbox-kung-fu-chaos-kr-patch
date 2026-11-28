"""File-only preparation. Import/default CLI are inert. No live CLI is provided.
Future run_once requires trusted in-process scope/preparation verifier supplied
by the operator after final review; files alone cannot authorize execution.
"""
from pathlib import Path
import json
import time, math
ROOT = Path(__file__).resolve().parent

# Probe sequence statuses are renamed only after the owned same-channel run.
OBSERVED_STATUS={'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED':'EN_ACQUISITION_DICTIONARY_OBSERVED',
    'EN_FRAME_TRACE_SEQUENCE_UNATTESTED':'EN_FRAME_TRACE_OBSERVED',
    'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED':'EN_DICTIONARY_OBSERVED_FRAME_UNRESOLVED'}

def dry_run():
    return json.loads((ROOT / 'READINESS.json').read_text(encoding='utf-8-sig'))

def validate_files_before_launch():
    """File-only real input checks. Does not probe processes, endpoints or UI."""
    import hashlib, struct, tomllib
    ready=dry_run(); instance=Path(ready['paths']['root'])
    identities=set()
    assets=json.loads((ROOT/'PREPARED_ASSETS.json').read_text())
    iso=[x for x in assets if x['destination']==ready['paths']['iso']]
    if len(iso)!=1 or iso[0]['sha256']!='36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4':
        raise RuntimeError('Selected ISO017 launch binding missing')
    for item in json.loads((ROOT/'PREPARED_ASSETS.json').read_text()):
        p=Path(item['destination'])
        if instance not in p.parents:raise RuntimeError('Non-private input')
        for a in (p,*p.parents):
            if a.lstat().st_file_attributes & 0x400:raise RuntimeError('Reparse alias')
        st=p.stat()
        if st.st_nlink!=1 or (st.st_dev,st.st_ino) in identities:raise RuntimeError('File alias')
        identities.add((st.st_dev,st.st_ino))
        with p.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=item['sha256'] or st.st_size!=item['size']:raise RuntimeError('Prepared input changed: '+str(p))
    with (instance/'hdd.qcow2').open('rb') as f:h=f.read(104)
    if h[:4]!=b'QFI\xfb' or struct.unpack_from('>Q',h,8)[0] or struct.unpack_from('>I',h,16)[0] or struct.unpack_from('>I',h,60)[0]:
        raise RuntimeError('HDD backing/snapshot/format gate')
    cfg=tomllib.loads((instance/'xemu.toml').read_text())
    for key,name in [('bootrom_path','bootrom'),('flashrom_path','bios'),('hdd_path','hdd'),('eeprom_path','eeprom'),('dvd_path','iso')]:
        if cfg['sys']['files'][key]!=ready['paths'][name]:raise RuntimeError('Config path mismatch')
    for name in ['xemu.log','stdout.log','stderr.log','shader_cache_list']:
        if (instance/name).exists():raise RuntimeError('Instance already used/output path exists')
    return True

def observe_target_port(api, port):
    """Read one IPv4 native owner table; retain ONLY exact local target-port rows."""
    c,w=api.c,api.w
    class Row(c.Structure):
        _fields_=[(name,w.DWORD) for name in ('state','local_addr','local_port','remote_addr','remote_port','pid')]
    size=w.DWORD()
    result=api.ip.GetExtendedTcpTable(None,c.byref(size),False,2,5,0)
    if result!=122 or not 4<=size.value<=16*1024*1024:raise RuntimeError('Startup TCP table sizing unavailable')
    buffer=c.create_string_buffer(size.value)
    result=api.ip.GetExtendedTcpTable(buffer,c.byref(size),False,2,5,0)
    if result or not 4<=size.value<=len(buffer):raise RuntimeError('Startup TCP table changed/unavailable')
    count=w.DWORD.from_buffer(buffer).value
    if 4+count*c.sizeof(Row)>size.value:raise RuntimeError('Malformed startup TCP table')
    rows=[]
    for index in range(count):
        raw=Row.from_buffer(buffer,4+index*c.sizeof(Row))
        local_port=api.socket.ntohs(raw.local_port&0xffff)
        if local_port!=port:continue
        fields={name:getattr(raw,name) for name,_ in Row._fields_}
        rows.append({'raw_dwords':fields,'decoded':dict(state=raw.state,
            local_ip=api.socket.inet_ntoa(raw.local_addr.to_bytes(4,'little')),local_port=local_port,
            remote_ip=api.socket.inet_ntoa(raw.remote_addr.to_bytes(4,'little')),
            remote_port=api.socket.ntohs(raw.remote_port&0xffff),pid=raw.pid)})
    return rows

def wait_for_owned_listener(api,process,identity,port,record,save,*,clock=None,sleep=None,observe=None,absolute_deadline=None):
    """One target port, no socket creation. Dependencies only support offline tests."""
    import time
    clock=time.monotonic if clock is None else clock
    sleep=time.sleep if sleep is None else sleep
    observe=observe_target_port if observe is None else observe
    start=clock();deadline=min(start+15.0,absolute_deadline) if absolute_deadline is not None else start+15.0
    record['startup_observations']=[]
    while True:
        now=clock()
        if now<start or now>=deadline:raise RuntimeError('Startup readiness 15-second deadline exceeded')
        if process.poll() is not None:raise RuntimeError('Owned instance exited during startup')
        if api.process_identity(process)!=identity:raise RuntimeError('Startup retained identity mismatch')
        rows=observe(api,port)
        after=clock()
        sample={'elapsed_seconds':after-start,'observed_unix_ns':time.time_ns(),'rows':rows}
        record['startup_observations'].append(sample);save()
        if after<now or after>=deadline:raise RuntimeError('Startup readiness deadline expired during observation')
        if process.poll() is not None:raise RuntimeError('Owned instance exited during startup observation')
        if api.process_identity(process)!=identity:raise RuntimeError('Startup retained identity changed during observation')
        if rows:
            if len(rows)!=1:raise RuntimeError('Ambiguous/conflicting rows at exact startup port')
            row=rows[0]['decoded']
            if row['state']!=2 or row['local_ip']!='127.0.0.1' or row['local_port']!=port or row['pid']!=identity[0]:
                raise RuntimeError('Wrong owner/address/state at exact startup port')
            record['startup_ready_elapsed_seconds']=after-start;save();return
        sleep(min(0.25,deadline-after))


def run_once(verify_current_scope_and_preparation):
    # Future only. Callback checks current actual conversation scope and final
    # independent file/path/storage review. It must not merely accept booleans.
    import sys, time, uuid, subprocess, hashlib, traceback
    from dataclasses import asdict
    readiness = dry_run()
    if readiness['blockers']:
        raise RuntimeError('Preparation blockers remain; no launch: ' + repr(readiness['blockers']))
    validate_files_before_launch()
    approval = verify_current_scope_and_preparation(None, None)
    required = {'message_id','transcript_sha256','approval_record','storage_record','preparation_record'}
    if not required <= approval.keys() or not all(approval[k] for k in required):
        raise RuntimeError('Current scoped authorization and actual preparation references required')
    markers=[json.loads((d/'ATTEMPT_STARTED.json').read_text()) for d in (ROOT,Path(readiness['paths']['root']))]
    if (markers[0]!=markers[1] or markers[0].get('trial_id')!='isolated_en_trial_006'
            or markers[0].get('message_id')!=approval['message_id']
            or any((d/'CONSUMED.json').exists() for d in (ROOT,Path(readiness['paths']['root'])))):
        raise RuntimeError('Matching fresh activation lease required')
    # Exclusive controller entry prevents bypass/re-entry using existing attempt markers.
    with (Path(readiness['paths']['root'])/'CONTROLLER_ENTERED.json').open('x',encoding='utf-8') as marker:
        json.dump(markers[0],marker)
    adapter = ROOT
    # External reviewed activation must pin this package freeze before calling.
    for name, expected in json.loads((adapter/'PACKAGE_FREEZE.json').read_text())['files'].items():
        if hashlib.sha256((adapter/name).read_bytes()).hexdigest()!=expected:
            raise RuntimeError('Adapter component changed: '+name)
    # Never reuse a cached module, even one claiming this same file path.
    names=('discovery_adapter','windows_owned_transport','entry_probe','probe')
    if any(name in sys.modules for name in names):
        raise RuntimeError('Discovery module already loaded; use a fresh controller interpreter')
    import types
    frozen=json.loads((adapter/'PACKAGE_FREEZE.json').read_text())['files']
    for name in names:
        filename=name+'.py'; source=(adapter/filename).read_bytes()
        if hashlib.sha256(source).hexdigest()!=frozen[filename]:
            raise RuntimeError('Pinned module changed before load')
        module=types.ModuleType(name); module.__file__=str(adapter/filename)
        sys.modules[name]=module
        # Execute only the exact bytes just hashed, not an import search result.
        exec(compile(source,str(adapter/filename),'exec'),module.__dict__)
    from discovery_adapter import DedicatedPaths,OwnedInstance,ScopeEvidence,DISCOVERY_SCOPE,EXE_SHA256,_validate_scope,_validate_attestation
    from entry_probe import EntryProbe
    from probe import Probe
    from windows_owned_transport import WindowsOwnedBroker,PreparationProof,_WindowsAPI
    paths=DedicatedPaths(**readiness['paths']);port=readiness['port']
    launch_id=uuid.uuid4().hex
    argv=[paths.executable,'-config_path',paths.config,'-gdb',f'tcp:127.0.0.1:{port}','-accel','tcg','-S']
    record={'launch_id':launch_id,'argv':argv,'started_ns':time.time_ns(),'events':[],'cleanup':'not_started'}
    record_path=ROOT/('runtime_'+launch_id+'.json')
    def save():
        # Evidence persistence must never prevent owned-process cleanup. If the
        # disk is unavailable, the caller still receives these failures in memory.
        try:
            record_path.write_text(json.dumps(record,indent=2,default=lambda v: {'hex':v.hex()} if isinstance(v,bytes) else str(v)),encoding='utf-8')
            return True
        except BaseException as error:
            record.setdefault('record_write_failures',[]).append({
                'error':repr(error),'cleanup_at_failure':record.get('cleanup'),
                'time_ns':time.time_ns()})
            return False
    p=None;identity=None;attempt=None;en_attempt=None;api=None;channel=None;launch_started=None;launch_deadline=None
    last_clock=None
    def live_budget():
        nonlocal last_clock
        now=time.monotonic()
        if not math.isfinite(now) or (last_clock is not None and now<last_clock):
            raise RuntimeError('Launch monotonic clock invalid/reversed')
        last_clock=now
        if launch_deadline is None or now>=launch_deadline-10.0:
            raise TimeoutError('Launch execution budget exhausted; cleanup reserve required')
        return launch_deadline-10.0-now
    try:
        with open(Path(paths.root)/'stdout.log','xb') as out,open(Path(paths.root)/'stderr.log','xb') as err:
            # No shell, hidden-window claim, desktop reassignment or user process adoption.
            record['events'].append('launch_attempted')
            if not save(): raise RuntimeError('Initial evidence persistence failed; no launch')
            launch_started=time.monotonic()
            if not math.isfinite(launch_started):raise RuntimeError("Invalid launch monotonic clock")
            launch_deadline=launch_started+90.0
            last_clock=launch_started
            record['launch_monotonic']=launch_started;record['launch_deadline']=launch_deadline
            p=subprocess.Popen(argv,cwd=paths.root,stdin=subprocess.DEVNULL,stdout=out,stderr=err,close_fds=True)
            api=_WindowsAPI()
            identity=api.process_identity(p)
            live_budget()
            if identity[0]!=p.pid or identity[2].casefold()!=paths.executable.casefold() or api.executable_sha256(identity[2])!=EXE_SHA256:
                raise RuntimeError('Fresh retained launch identity mismatch')
            live_budget()
            record['identity']=list(identity);save();live_budget()
            instance=OwnedInstance(launch_id,p.pid,identity[1],EXE_SHA256,'127.0.0.1',port,paths)
            # Bounded exact-port startup observation, never a connect or scan.
            wait_for_owned_listener(api,p,identity,port,record,save,absolute_deadline=launch_started+15.0)
            live_budget()
            current=verify_current_scope_and_preparation(p,instance)
            live_budget()
            if current!=approval:raise RuntimeError('Scope or preparation changed')
            now=time.time_ns()
            ticket=ScopeEvidence(approval['message_id'],approval['transcript_sha256'],now,now+120_000_000_000,instance,DISCOVERY_SCOPE)
            record['ticket']=asdict(ticket);save();live_budget()
            def verify(process,evidence,digest):
                live_budget()
                if process is not p or evidence is not ticket or verify_current_scope_and_preparation(p,instance)!=approval:
                    raise RuntimeError('Scope/preparation/retained launch mismatch')
                live_budget()
                return PreparationProof(instance,digest,approval['approval_record'],str(record_path),approval['storage_record'],time.time_ns(),'runtime',True,False,True)
            broker=WindowsOwnedBroker(p,verify)
            digest=_validate_scope(ticket,time.time_ns())
            live_budget()
            attestation=broker.claim(ticket,digest)
            live_budget()
            _validate_attestation(attestation,ticket,digest,time.time_ns(), 'runtime')
            channel=broker.open_owned(attestation,min(2.0,live_budget()))
            live_budget()
            # Ownership/provenance come only from the real broker, never capture text.
            attempt=EntryProbe(channel,launch_deadline=launch_deadline,continue_owned=True)
            entry_result=attempt.run()
            import copy
            owned_entry=copy.deepcopy(entry_result)
            record['entry_result']=owned_entry
            owned_entry['provenance']='runtime'
            owned_entry['runtime_integrated']=True
            if owned_entry['status']=='SYNTHETIC_ENTRY_SEQUENCE_PASS':
                owned_entry['status']='ENTRY_IDENTITY_REMOVAL_OBSERVED'
            # The owner attests this lifecycle, not the pure byte validator.
            if 'identity' in owned_entry:
                owned_entry['identity']['capture_provenance']='observed_unattested'
                owned_entry['identity']['runtime_provenance_attested']=False
            if attempt.capture is not None:
                attempt.capture['provenance']='observed_unattested'
                attempt.capture['stopped_context_token']=launch_id+':entry:1'
                record['capture']=attempt.capture
            if entry_result['status']!='SYNTHETIC_ENTRY_SEQUENCE_PASS' or not attempt.continuation_ready:
                raise RuntimeError('Entry identity/removal unresolved; EN continuation forbidden')
            # Never reconnect or restore a consumed prior entry result. This exact
            # live channel has just completed seven identity reads and trap removal.
            live_budget()
            verify_current_scope_and_preparation.revalidate_preparation()
            if verify_current_scope_and_preparation(p,instance)!=approval:
                raise RuntimeError('Scope changed at EN stage handoff')
            live_budget()
            en_attempt=Probe(channel,attempt.retained_annex,launch_deadline,frame_trace=True)
            channel.arm_en(attempt,entry_result,en_attempt)
            record['result']=en_attempt.run()
            record['result']['provenance']='runtime_owned_same_channel'
            record['result']['runtime_integrated']=True
            record['result']['runtime_authorized']=True
            record['result']['status']=OBSERVED_STATUS.get(record['result']['status'],record['result']['status'])
            if attempt.capture is not None:
                attempt.capture['provenance']='observed_unattested'
                attempt.capture['stopped_context_token']=launch_id+':entry:1'
                record['capture']=attempt.capture
    except BaseException as error:
        if p is None and 'launch_attempted' in record['events']:record['cleanup']='launch_creation_outcome_uncertain_no_retained_handle'
        record['error']=repr(error);record['exception_chain']=traceback.format_exc()
    finally:
        if attempt is not None:record['probe_phase']=attempt.phase;record['owned_site_ledger']=attempt.ledger
        # Always close the retained channel, including exceptions between stages.
        # Owned channel close is idempotent and performs no reconnect or resume.
        if channel is not None:
            close_timeout=2.0
            try:
                close_timeout=max(0.001,min(2.0,launch_deadline-8.0-time.monotonic()))
            except BaseException as error:record['close_clock_error']=repr(error)
            try:channel.close(close_timeout)
            except BaseException as error:record['transport_close_error']=repr(error)
        if p is not None:cleanup_owned(p,api,identity,record,save,launch_deadline=launch_deadline,not_before=last_clock,retained_created=True)
        if record.get('result',{}).get('status') in OBSERVED_STATUS.values() and record['cleanup']!='owned_process_exit_observed':
            record['result']['status']='UNRESOLVED_CLEANUP'
        if 'result' in record:record['result']['owned_process_cleanup_required']=record['cleanup']!='owned_process_exit_observed'
        if 'entry_result' in record:
            record['entry_result']['owned_process_cleanup_required']=record['cleanup']!='owned_process_exit_observed'
        if launch_started is not None:
            try:final_clock=time.monotonic()
            except BaseException as error:
                final_clock=float('nan');record['final_clock_error']=repr(error)
            if type(final_clock) not in (int,float) or not math.isfinite(final_clock) or final_clock<launch_started or (last_clock is not None and final_clock<last_clock):
                record['launch_elapsed_seconds']=None;record['launch_budget_exceeded']=None
                record['launch_timing']='uncertain_invalid_or_reversed_clock'
                if 'result' in record:record['result']['status']='UNRESOLVED_LAUNCH_CLOCK'
            else:
                record['launch_elapsed_seconds']=final_clock-launch_started
                record['launch_budget_exceeded']=record['launch_elapsed_seconds']>90.0
                if record['launch_budget_exceeded'] and 'result' in record:record['result']['status']='UNRESOLVED_LAUNCH_BUDGET'
        record['completed_ns']=time.time_ns()
        # Persist the downgrade for any earlier write failure, even if this final
        # write succeeds. If the final write itself fails, retain it in memory too.
        if record.get('record_write_failures') and 'result' in record:
            record['result']['status']='UNRESOLVED_EVIDENCE_PERSISTENCE'
        save()
        if record.get('record_write_failures') and 'result' in record:
            record['result']['status']='UNRESOLVED_EVIDENCE_PERSISTENCE'
    return record

def cleanup_owned(p,api,identity,record,save,*,launch_deadline=None,clock=time.monotonic,not_before=None,retained_created=False):
        try:
            # terminate() uses this original Popen's retained handle, not PID lookup.
            if p.poll() is None:
                if not retained_created:
                    actual=api.process_identity(p) if api is not None else None
                    if identity is None or actual!=identity:raise RuntimeError('Cleanup identity uncertain; no termination issued')
                # run_once alone holds this exact Popen returned by its fresh creation.
                # A failed Win32 attestation must not strand that owned process.
                # Never obtain another handle or look up a process by PID.
                record.setdefault('events',[]).append('termination_attempted_on_verified_original_handle')
                record['cleanup']='termination_attempted_on_verified_original_handle'
                # No disk save or callback before terminating the owned process.
                p.terminate()
                now=clock()
                if (type(now) not in (int,float) or not math.isfinite(now) or (launch_deadline is not None and now<launch_deadline-90.0)
                        or (not_before is not None and now<not_before)):
                    raise RuntimeError('Invalid/reversed cleanup clock; termination already attempted')
                remaining=5.0 if launch_deadline is None else min(5.0,launch_deadline-now)
                if remaining>0:p.wait(timeout=remaining)
                elif p.poll() is None:raise TimeoutError('No remaining owned exit wait budget')
            record['exit_code']=p.returncode;record['cleanup']='owned_process_exit_observed'
            p._handle.Close()
            record['handle_closed']=True
        except BaseException as error:
            record['cleanup']='uncertain';record['cleanup_error']=repr(error)

if __name__=='__main__':
    import sys
    if len(sys.argv)!=1:raise SystemExit('No live CLI. All arguments rejected.')
    print(json.dumps(dry_run(),indent=2))
