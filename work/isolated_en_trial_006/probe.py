"""FILE-ONLY EN acquisition protocol. No socket/process/launch/UI implementation.

An injected byte channel is not authorization. run() is a continuation of a
separately reviewed fresh-instance entry observation on the SAME stopped channel.
The owner must enforce startup+observation+cleanup <=90 seconds, reserve 10 seconds
for cleanup, close this channel and terminate only its retained owned process.
"""
import hashlib
import math
import re
import time
import xml.etree.ElementTree as ET

READER=0x1f5592
DICT=0x1947e9
TXD=0x1947bf     # group loader, type-4 (TXD) branch only: once per texture dictionary
EN_TXD_HASH=0x5ef60da1
EN_TXD_LENGTH=3607720
ENTRY=0x1d8cb0
ANNEX_SHA='79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a'
MAX_HITS=80          # reader hits, now confined to the selected EN TXD (73 textures)
MAX_TXD_HITS=32      # once-per-TXD stops before EN selection
MAX_ZERO_PROGRESS_PER_SITE=3   # tolerated consecutive zero-progress results per rearm
MAX_ZERO_PROGRESS_PER_RUN=48   # tolerated zero-progress results per run (trial 004: ~19% of steps)
# Phase C (trial 006): after dictionary success, trace front-end frame invocations.
FRAME_CALL=0x1a163e   # call 0x1A1CD0 (frame render) inside scene run loop 0x1A1620
FRAME_RET=0x1a1643    # test byte [esi+0xc],6 immediately after the render call
DRAIN_CALL=0x1833fd   # shared call 0x3A420 (queue drain) for scheduler indexes 0/1/2
TEARDOWN=0x1f28d5     # raster teardown: call 0x2BACD0 with [ESP]=primary native
RENDER=0x1a1cd0; DRAIN=0x3a420; RELEASE=0x2bacd0; QUEUE_GLOBAL=0x38da10
FRAMES_TARGET=3       # complete frames that each contain an index-1 drain
MAX_FRAME_CALLS=24; MAX_DRAIN_HITS=72; MAX_TEARDOWN_HITS=32
PHASE_C_EVENTS=2*(2*MAX_FRAME_CALLS+MAX_DRAIN_HITS+MAX_TEARDOWN_HITS)
MAX_EVENTS=2*MAX_HITS+2*MAX_TXD_HITS+MAX_ZERO_PROGRESS_PER_RUN+2+PHASE_C_EVENTS
MAX_MEMORY=32768
MAX_WIRE=524288

# Re-armable stop sites: exact instruction bytes, ESP delta, registers that must be
# preserved and the successor (None = next instruction; CALL sites enter their target).
KEEP=('eax','ebx','ebp','esi','edi')
STEP_SITES={READER:(b'\x83\xc4\x0c',12,KEEP,None),
            TXD:(b'\x8d\x4c\x24\x10',0,KEEP,None),
            FRAME_CALL:(b'\xe8\x8d\x06\x00\x00',-4,KEEP,RENDER),
            FRAME_RET:(b'\xf6\x46\x0c\x06',0,KEEP,None),
            DRAIN_CALL:(b'\xe8\x1e\x70\xeb\xff',-4,KEEP,DRAIN),
            TEARDOWN:(b'\xe8\xf6\x83\x0c\x00',-4,KEEP,RELEASE)}
PHASE_C_SITES=(FRAME_CALL,FRAME_RET,DRAIN_CALL,TEARDOWN)

class Stop(ValueError): pass
def need(ok, why):
    if not ok: raise Stop(why)
def addr(base, offset=0, size=1):
    need(type(base) is int and type(offset) is int and type(size) is int,
         'INTEGER_ADDRESS_REQUIRED')
    value=base+offset
    need(size>0 and 0<=value<=0xffffffff and value+size<=0x100000000,'ADDRESS_WRAP')
    return value
def frame(data): return b'$'+data+b'#'+('%02x'%(sum(data)&255)).encode()

class Probe:
    """Finite controller; exceptions are terminal, never repaired/replayed.

    Preconditions cannot be supplied as a boolean 'authorized' flag. The future
    owner must establish fresh exclusive TCG ownership, exact source/input pins,
    003's seven code samples and cleared entry trap on this same channel. This
    module checks current entry PC and event instruction bytes again, but cannot
    itself attest lifecycle ownership. All results remain UNATTESTED.
    """
    def __init__(self, channel, annex, launch_deadline, *, clock=time.monotonic, frame_trace=False):
        self.channel=channel; self.clock=clock; self.launch_deadline=launch_deadline
        need(frame_trace in (True,False),'FRAME_TRACE_FLAG')
        self.frame_trace=frame_trace; self.frame=None; self.frames_done=0
        self.frame_calls=0; self.drain_hits=0; self.teardown_hits=0
        self.teardown_truncated=False; self.selected_native_releases=0; self.frame_log=[]
        self.used=False; self.state='stopped'; self.traps={READER:'absent',DICT:'absent',TXD:'absent'}
        self.ledger=[]; self.events=[]; self.commands=[]; self.reads=[]
        self.memory_bytes=0; self.wire_bytes=0; self.hits=0; self.selected=None
        self.txd_hits=0; self.en_txd=None
        self.offsets={}; self.annex=annex; self.vcpu=None
        self.last_control=None
        self.last_register_packet=None; self.zero_progress_total=0

    def now(self):
        v=self.clock()
        need(type(v) in (int,float) and math.isfinite(v),'CLOCK_INVALID')
        need(not hasattr(self,'last') or v>=self.last,'CLOCK_REVERSED')
        self.last=v; return v

    def remaining(self):
        left=self.deadline-self.now()
        need(left>0,'OBSERVATION_DEADLINE')
        return left

    def send(self, data):
        while data:
            timeout=min(2.,self.remaining()); start=self.now()
            n=self.channel.send(data,timeout)
            need(self.now()-start<timeout,'SEND_TIMEOUT_UNCERTAIN')
            need(type(n) is int and 0<n<=len(data),'SEND_RESULT_UNCERTAIN')
            data=data[n:]  # completed prefix only; never retransmit a command

    def byte(self, waiting=False):
        need(self.wire_bytes<MAX_WIRE,'INBOUND_WIRE_BUDGET')
        timeout=self.remaining() if waiting else min(2.,self.remaining())
        start=self.now(); data=self.channel.recv(1,timeout)
        need(self.now()-start<timeout,'RECEIVE_TIMEOUT_UNCERTAIN')
        need(type(data) is bytes and len(data)==1,'RECEIVE_EOF_OR_CONTRACT')
        self.wire_bytes+=1; need(self.wire_bytes<=MAX_WIRE,'WIRE_BUDGET')
        return data

    def response(self, waiting=False):
        need(self.byte(waiting)==b'$','FRAME_START')
        out=b''
        while True:
            b=self.byte(waiting)
            if b==b'#': break
            need(b not in (b'$',b'}',b'*') and len(out)<4096,'FRAME_ENCODING_OR_SIZE')
            out+=b
        check=self.byte(waiting)+self.byte(waiting)
        need(re.fullmatch(rb'[0-9a-fA-F]{2}',check) is not None,'CHECKSUM_SYNTAX')
        need(int(check,16)==sum(out)&255,'CHECKSUM')
        self.send(b'+'); return out

    def request(self, command, control=False):
        need(self.state=='stopped','NO_COMMAND_UNLESS_STOPPED')
        fixed={b'g',b'qqemu.PhyMemMode',b'qqemu.sstep',b'c',b's'}
        owned={('%s1,%x,1'%(z,pc)).encode() for z in ('Z','z') for pc in self.traps}
        need(command in fixed or command in owned or command==getattr(self,'read_permit',None),
             'COMMAND_OUTSIDE_FINITE_PROTOCOL')
        need(control==(command in (b'c',b's')),'CONTROL_MODE')
        if command.startswith(b'm'):self.read_permit=None
        self.remaining()
        self.commands.append(command.decode())
        if control:
            self.state='control_uncertain'
            self.last_control={'control':command.decode(), 'reply_received':False,
                               'stop_validated':False}
        self.send(frame(command))
        need(self.byte()==b'+','COMMAND_ACK_UNCERTAIN_NO_RETRY')
        answer=self.response(waiting=control)
        if control:
            # Save bounded framed reply before semantic validation; no extra request.
            self.last_control.update(reply_received=True, raw_reply_hex=answer.hex())
            need(re.fullmatch(rb'T05thread:(?:p[0-9a-fA-F]+\.)?[0-9a-fA-F]+;',answer)
                 is not None,'UNEXPECTED_STOP')
            token=answer.split(b':',1)[1][:-1].decode()
            need(self.vcpu is None or self.vcpu==token,'VCPU_CHANGED')
            self.vcpu=token; self.state='stopped'
            self.last_control['stop_validated']=True
            need(len(self.events)<MAX_EVENTS,'EVENT_BUDGET')
            self.events.append({'kind':'stop','raw_stop':answer.decode(),'control':command.decode(),
                                'elapsed_s':round(self.last-self.run_started,3)})
        return answer

    def regs(self):
        raw=self.request(b'g')
        need(re.fullmatch(rb'[0-9a-fA-F]{688}',raw) is not None,'REGISTER_PACKET')
        data=bytes.fromhex(raw.decode())
        self.last_register_packet=data  # in-memory comparison only; never logged
        selected={key:int.from_bytes(data[o:o+4],'little') for key,o in self.offsets.items()}
        # Only the same seven approved registers, before caller's semantic checks.
        if self.events:
            self.events[-1]['selected_registers']=dict(selected)
        return selected

    def mem(self, base, offset, size, purpose):
        need(self.state=='stopped','READ_WHILE_RUNNING')
        address=addr(base,offset,size)
        need(1<=size<=16,'READ_SIZE')
        need(self.memory_bytes+size<=MAX_MEMORY,'MEMORY_BUDGET')
        event_used=sum(r['size'] for r in self.reads if r['event']==len(self.events))
        need(event_used+size<=512,'EVENT_MEMORY_BUDGET')
        self.memory_bytes+=size
        self.reads.append({'event':len(self.events),'address':address,'size':size,'purpose':purpose})
        self.read_permit=('m%x,%x'%(address,size)).encode()
        raw=self.request(self.read_permit)
        need(re.fullmatch(rb'[0-9a-fA-F]{%d}'%(size*2),raw) is not None,'MEMORY_REPLY')
        return bytes.fromhex(raw.decode())

    def word(self, base, offset, purpose, size=4):
        return int.from_bytes(self.mem(base,offset,size,purpose),'little')

    def trap(self, pc, insert):
        need(pc in self.traps,'TRAP_SITE')
        prior=self.traps[pc]
        need(prior==('absent' if insert else 'installed'),'TRAP_OWNERSHIP')
        self.traps[pc]='insert_uncertain' if insert else 'remove_uncertain'
        self.ledger.append({'pc':pc,'action':'insert' if insert else 'remove','result':'uncertain'})
        answer=self.request(('%s1,%x,1'%('Z' if insert else 'z',pc)).encode())
        need(answer==b'OK','TRAP_NOT_ACKNOWLEDGED')
        self.traps[pc]='installed' if insert else 'absent'
        self.ledger[-1]['result']='OK'

    def rearm(self, r, stop_packet, reinsert=True):
        pc=r['eip']; need(pc in STEP_SITES,'STEP_SITE')
        expected,esp_delta,preserved,successor=STEP_SITES[pc]; size=len(expected)
        need(type(stop_packet) is bytes and len(stop_packet)==344,'STOP_REGISTER_PACKET')
        need(self.mem(pc,0,size,'step_instruction')==expected,'STEP_INSTRUCTION_CHANGED')
        self.trap(pc,False)
        consecutive=0
        while True:
            self.request(b's',True)
            after=self.regs()
            identical=self.last_register_packet==stop_packet
            self.events[-1]['full_register_packet_identical_to_stop']=identical
            if not (after['eip']==pc and identical):
                break
            # xemu fc24584 accel/tcg/cpu-exec.c 477-510: a single-step TB that exits
            # before its first instruction restores PC and still reports EXCP_DEBUG.
            # Only a byte-identical 344-byte register file at the same PC is treated
            # as "no instruction retired"; every other outcome stays terminal below.
            consecutive+=1; self.zero_progress_total+=1
            self.events[-1].update(kind='zero_progress_step',pc=pc,
                zero_progress_consecutive=consecutive,zero_progress_total=self.zero_progress_total)
            need(consecutive<=MAX_ZERO_PROGRESS_PER_SITE,'ZERO_PROGRESS_SITE_LIMIT')
            need(self.zero_progress_total<=MAX_ZERO_PROGRESS_PER_RUN,'ZERO_PROGRESS_RUN_LIMIT')
            # Trap stays removed; re-issue only the same 's'. Never 'c' from here.
        need(after['eip']==(pc+size if successor is None else successor),'STEP_WRONG_PC')
        need(after['esp']==addr(r['esp'],esp_delta),'STEP_WRONG_ESP')
        for key in preserved:
            need(after[key]==r[key],'STEP_CHANGED_PRESERVED_REGISTER')
        self.events[-1].update(kind='verified_single_instruction_step',pc=after['eip'])
        if successor is not None:
            # A CALL retired exactly once: its own return address is now on the stack.
            need(self.word(after['esp'],0,'pushed_return')==pc+size,'STEP_RETURN_ADDRESS')
        # IRQ/timer inhibition was queried, never set. No guest-thread claim.
        if reinsert: self.trap(pc,True)

    def txd(self, r):
        """Once-per-TXD stop at 0x1947BF. Returns True only for the exact EN TXD."""
        self.txd_hits+=1; need(self.txd_hits<=MAX_TXD_HITS,'TXD_HIT_BUDGET')
        need(self.en_txd is None,'TXD_AFTER_SELECTION')
        event=self.events[-1]; event.update(kind='txd',pc=TXD,txd_ordinal=self.txd_hits)
        cursor=r['ebp']
        count=self.word(0x382478,0,'active_job_count')
        need(cursor>=0x3824c0 and (cursor-0x3824c0)%0x54==0,'TXD_JOB_CURSOR')
        index=(cursor-0x3824c0)//0x54
        need(0<count<=192 and index<count,'TXD_JOB_INDEX')
        event['job_index']=index
        if self.mem(cursor,-0x40,16,'txd_job_name')!=b'global_en.group\0':
            event['rejection']='other_group_txd'; return False
        need(self.word(r['ebx'],0,'txd_descriptor_hash')==EN_TXD_HASH,'EN_GROUP_TXD_HASH')
        # EAX was loaded from descriptor+0xC at 0x1947BC; no extra read.
        need(r['eax']==EN_TXD_LENGTH,'EN_TXD_LENGTH')
        self.en_txd=dict(ebx=r['ebx'],ebp=r['ebp'],job_index=index)
        event['selected_txd']=True
        return True

    def reader(self, r):
        self.hits+=1; need(self.hits<=MAX_HITS,'READER_HIT_BUDGET')
        need(self.en_txd is not None and r['ebx']==self.en_txd['ebx'] and r['ebp']==self.en_txd['ebp'],
             'READER_OUTSIDE_SELECTED_TXD')
        p=r['esp']; addr(p,0,0x6c)
        event=self.events[-1]; event.update(kind='reader',pc=READER,ordinal=self.hits)
        for offset,value in ((0x2c,DICT),(0x68,0x17520a),(4,addr(p,0x20))):
            if self.word(p,offset,'active_caller_stack')!=value:
                need(self.selected is None,'CALLER_CHANGED_AFTER_SELECTION')
                event['rejection']='caller_guard'; return
        need(self.word(p,0,'stream_argument')==r['edi'],'STREAM_ARGUMENT')
        chunk=self.word(p,8,'chunk_length')
        if self.selected:
            need(all(r[k]==self.selected[k] for k in ('esp','ebx','ebp','esi','edi')),
                 'SELECTED_INVOCATION_CHANGED')
        if not r['eax']:
            need(self.selected is None,'SELECTED_DICTIONARY_READER_FAILED')
            event['rejection']='native_reader_failed'; return
        need(r['eax']==1,'UNEXPECTED_NATIVE_READER_RESULT')
        cursor=r['ebp']
        if self.selected is None:
            # Cheapest active-item prefilter: static count and16-byte exact job
            # name before dereferencing any returned wrapper from another group.
            count=self.word(0x382478,0,'active_job_count')
            need(cursor>=0x3824c0 and (cursor-0x3824c0)%0x54==0,'JOB_CURSOR')
            index=(cursor-0x3824c0)//0x54
            need(0<count<=192 and index<count,'JOB_INDEX')
            addr(0x382480,index*0x54,0x54)
            if self.mem(cursor,-0x40,16,'exact_EN_job_name')!=b'global_en.group\0':
                event['rejection']='other_group'; return
        need(self.word(0x393730,0,'native_reader_dispatch')==0x207220,'DISPATCH_CHANGED')
        wrapper=self.word(p,0x20,'successful_reader_output')
        need(wrapper!=0,'NULL_SUCCESS_OUTPUT')
        # Successful construction/source-known field provenance, not RAM-band guess.
        raster=self.word(wrapper,0,'new_wrapper_raster')
        need(raster!=0,'NULL_NEW_RASTER')
        need(self.word(wrapper,4,'new_wrapper_dictionary')==0,'WRAPPER_ALREADY_LINKED')
        need(self.word(wrapper,0x54,'new_wrapper_refcount')==1,'NEW_WRAPPER_REFCOUNT')
        name=self.mem(wrapper,0x10,15,'new_wrapper_exact_font_name')
        if name!=b'fe_font_simple\0':
            event['rejection']='other_texture'; return
        need(self.selected is None,'DUPLICATE_SELECTED_FONT')
        # Source-derived live completion-loop cursor and association, not whole-array dump.
        group=self.word(cursor,0,'active_job_group'); need(group!=0,'NULL_GROUP')
        item=self.word(cursor,0xc,'active_descriptor_index',2)
        need(item<0x8000,'NEGATIVE_DESCRIPTOR_INDEX')
        n=self.word(group,0x220,'active_group_descriptor_count')
        base=self.word(group,0x224,'active_group_descriptor_array')
        need(0<n<=0x7fffffff and item<n and base!=0 and r['ebx']==addr(base,item*0x1c,0x1c),'DESCRIPTOR_ASSOCIATION')
        for offset,size,value,label in ((0,4,0x5ef60da1,'hash'),(8,4,2,'source_sector'),
                (12,4,3607720,'preconstruction_length'),(20,2,4,'type')):
            need(self.word(r['ebx'],offset,'descriptor_'+label,size)==value,'DESCRIPTOR_'+label)
        # Native reader/compressed allocation source ties this newly created raster
        # to a primary 0x14-byte native header. Never read native+4 texel address.
        for offset,value,label in ((0xc,512,'width'),(0x10,2048,'height'),(0x14,32,'depth')):
            need(self.word(raster,offset,'raster_'+label)==value,'RASTER_'+label)
        extension_offset=self.word(0x393670,0,'registered_raster_extension_offset')
        need(extension_offset<0x80000000,'NEGATIVE_EXTENSION_OFFSET')
        extension=addr(raster,extension_offset,0x18)
        need(self.word(extension,0x11,'compressed_format',1)==15,'NOT_EXPECTED_COMPRESSED_FORMAT')
        need(self.word(extension,0x14,'mip_count',1)==1,'NOT_EXPECTED_MIP_COUNT')
        native=self.word(extension,0,'constructed_primary_native')
        need(native!=0,'NULL_PRIMARY_NATIVE');addr(native,0,0x14)
        native_fields={name:self.word(native,offset,'native_'+name)
            for name,offset in (('header',0),('word8_raw',8),('format_raw',12),('size_raw',16))}
        header=native_fields['header']
        need(header&0x70000==0x40000 and 1<=(header&0xffff)<=65534,'NATIVE_TYPE_OR_REFCOUNT')
        self.selected={**r,'wrapper':wrapper,'raster':raster,'chunk':chunk,'group':group,'descriptor_index':item,
            'extension_offset':extension_offset,'native':native,'native_fields':native_fields,
            'native_shape_decoded':False}
        event['selected']=True
        self.trap(DICT,True)

    def dictionary(self,r):
        need(self.selected is not None,'DICTIONARY_WITHOUT_SELECTION')
        s=self.selected
        need(r['esp']==addr(s['esp'],0x30),'DICTIONARY_STACK')
        need(r['ebx']==s['ebx'] and r['ebp']==s['ebp'],'DICTIONARY_INVOCATION')
        need(self.word(r['esp'],0x38,'surviving_outer_return')==0x17520a,'DICTIONARY_CALLER')
        need(r['eax']!=0,'DICTIONARY_FAILED_NO_OBJECT_REREAD')
        need(r['eax']==s['esi'],'DICTIONARY_RESULT')
        self.events[-1].update(kind='dictionary_success',pc=DICT)
        # No stale wrapper/native reads, early descriptor+0x10 read, or forced release.
        self.trap(READER,False); self.trap(DICT,False)
        need(self.mem(READER,0,3,'final_code')==b'\x83\xc4\x0c','FINAL_READER_CODE')
        need(self.mem(DICT,0,4,'final_code')==b'\x8d\x54\x24\x30','FINAL_DICTIONARY_CODE')
        need(self.mem(TXD-3,0,7,'final_code')==b'\x8b\x43\x0c\x8d\x4c\x24\x10','FINAL_TXD_CODE')

    # ---- Phase C: post-dictionary frame trace (metadata only, no writes) ----
    def frame_call(self, r):
        self.frame_calls+=1; need(self.frame_calls<=MAX_FRAME_CALLS,'FRAME_CALL_BUDGET')
        need(self.frame is None,'NESTED_FRAME_CALL')
        obj=r['esi']; need(obj!=0 and r['eax']==obj,'FRAME_OBJECT')
        event=self.events[-1]
        event.update(kind='frame_call',pc=FRAME_CALL,frame_ordinal=self.frame_calls,
            loop_cursor=self.word(obj,8,'scene_loop_cursor'),
            scene_flags=self.word(obj,0xc,'scene_flags'))
        header=self.word(self.selected['native'],0,'selected_native_header')
        event['selected_native_header']=header
        event['selected_native_regular_type']=header&0x70000==0x40000
        self.frame={'ordinal':self.frame_calls,'object':obj,'esp':r['esp'],'drains':[],
                    'index1':None,'teardowns':0}

    def frame_return(self, r):
        event=self.events[-1]; event.update(kind='frame_return',pc=FRAME_RET)
        if self.frame is None:
            # Trap installed while a render call was already in progress.
            event['without_observed_call']=True; return
        f=self.frame
        need(r['esi']==f['object'] and r['esp']==f['esp'],'FRAME_RETURN_MISMATCH')
        event.update(frame_ordinal=f['ordinal'],drain_indexes=list(f['drains']),
                     index1=f['index1'],teardowns_in_frame=f['teardowns'])
        self.frame_log.append({k:f[k] for k in ('ordinal','drains','index1','teardowns')})
        if f['index1'] is not None: self.frames_done+=1
        self.frame=None

    def drain(self, r):
        self.drain_hits+=1; need(self.drain_hits<=MAX_DRAIN_HITS,'DRAIN_HIT_BUDGET')
        p=r['esp']
        queue=self.word(p,0,'drain_queue_argument'); index=self.word(p,4,'drain_index_argument')
        need(queue!=0 and queue==self.word(QUEUE_GLOBAL,0,'queue_global'),'DRAIN_QUEUE')
        need(index in (0,1,2),'DRAIN_INDEX')
        event=self.events[-1]
        event.update(kind='drain',pc=DRAIN_CALL,index=index,in_frame=self.frame is not None)
        if index==1:
            buffer=self.word(queue,8,'index1_buffer'); count=self.word(queue,0x14,'index1_count')
            need(count<0x80000000,'INDEX1_COUNT_NEGATIVE')
            event.update(index1_buffer_nonzero=buffer!=0,index1_count=count)
            if self.frame is not None: self.frame['index1']=count
        if self.frame is not None: self.frame['drains'].append(index)

    def teardown(self, r):
        self.teardown_hits+=1
        native=self.word(r['esp'],0,'released_primary_native')
        hit=native==self.selected['native']
        if hit: self.selected_native_releases+=1
        event=self.events[-1]
        event.update(kind='raster_teardown',pc=TEARDOWN,ordinal=self.teardown_hits,
                     selected_native=hit,in_frame=self.frame is not None)
        if self.frame is not None: self.frame['teardowns']+=1
        # Observation budget only: after the last allowed stop the trap is not re-armed.
        return self.teardown_hits<MAX_TEARDOWN_HITS

    def trace_frames(self):
        for pc in PHASE_C_SITES: self.traps[pc]='absent'
        for pc in PHASE_C_SITES:
            need(self.mem(pc,0,len(STEP_SITES[pc][0]),'phase_c_initial_code')==STEP_SITES[pc][0],
                 'PHASE_C_CODE')
        need(self.word(self.selected['native'],0,'selected_native_header_after_dictionary')
             ==self.selected['native_fields']['header'],'SELECTED_NATIVE_CHANGED_BEFORE_FRAMES')
        for pc in PHASE_C_SITES: self.trap(pc,True)
        handlers={FRAME_CALL:self.frame_call,FRAME_RET:self.frame_return,DRAIN_CALL:self.drain}
        while self.frames_done<FRAMES_TARGET:
            self.request(b'c',True); r=self.regs(); stop_packet=self.last_register_packet
            need(r['eip'] in PHASE_C_SITES and self.traps[r['eip']]=='installed','UNOWNED_STOP')
            if r['eip']==TEARDOWN:
                keep=self.teardown(r)
                self.rearm(r,stop_packet,reinsert=keep)
                if not keep:
                    self.traps[TEARDOWN]='absent'; self.teardown_truncated=True
                continue
            handlers[r['eip']](r); self.rearm(r,stop_packet)
        for pc in PHASE_C_SITES:
            if self.traps[pc]=='installed': self.trap(pc,False)
        for pc in PHASE_C_SITES:
            need(self.mem(pc,0,len(STEP_SITES[pc][0]),'phase_c_final_code')==STEP_SITES[pc][0],
                 'PHASE_C_FINAL_CODE')

    def run(self):
        need(not self.used,'ATTEMPT_CONSUMED'); self.used=True
        result={'status':'UNRESOLVED','provenance':'UNATTESTED_INJECTED_CHANNEL',
            'runtime_authorized':False,'runtime_integrated':False,'guest_thread':None,
            'frame_observed':False,'release_observed':False,'texel_identity_proven':False}
        dictionary_done=False  # bound before any failure can reach the except clause
        try:
            started=self.now(); self.run_started=started
            need(type(self.launch_deadline) in (int,float) and math.isfinite(self.launch_deadline),'LAUNCH_DEADLINE_REQUIRED')
            need(self.launch_deadline<=started+90.,'OWNER_DEADLINE_TOO_LARGE')
            self.deadline=min(started+65.,self.launch_deadline-10.)
            need(hashlib.sha256(self.annex).hexdigest()==ANNEX_SHA,'REGISTER_XML_PIN')
            offset=0
            regs=ET.fromstring(self.annex).findall('reg'); need(len(regs)==50,'REGISTER_COUNT')
            for reg in regs:
                size=int(reg.attrib['bitsize'])//8; name=reg.attrib['name']
                if name in ('eip','esp','eax','ebx','ebp','esi','edi'):
                    need(size==4,'REGISTER_WIDTH'); self.offsets[name]=offset
                offset+=size
            need(offset==344 and len(self.offsets)==7,'REGISTER_LAYOUT')
            need(self.request(b'qqemu.PhyMemMode')==b'0','VIRTUAL_MEMORY_REQUIRED')
            need(self.request(b'qqemu.sstep')==b'0x7','STEP_FLAGS_UNVERIFIED')
            need(self.regs()['eip']==ENTRY,'NOT_SAME_ENTRY_CONTINUATION')
            need(self.mem(READER,0,3,'initial_code')==b'\x83\xc4\x0c','READER_CODE')
            need(self.mem(DICT,0,4,'initial_code')==b'\x8d\x54\x24\x30','DICTIONARY_CODE')
            need(self.mem(TXD-3,0,7,'initial_code')==b'\x8b\x43\x0c\x8d\x4c\x24\x10','TXD_CODE')
            self.trap(TXD,True)
            while True:
                self.request(b'c',True); r=self.regs(); stop_packet=self.last_register_packet
                need(r['eip'] in self.traps and self.traps[r['eip']]=='installed','UNOWNED_STOP')
                if r['eip']==DICT:
                    self.dictionary(r); break
                if r['eip']==TXD:
                    if self.txd(r):
                        # Phase B: this TXD is the EN dictionary. Stop TXD observation and
                        # observe only its texture reads; no TXD re-arm is needed.
                        self.trap(TXD,False); self.trap(READER,True)
                    else:
                        self.rearm(r,stop_packet)
                    continue
                self.reader(r); self.rearm(r,stop_packet)
            dictionary_done=True
            result['status']='EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED'
            result['selected']=self.selected
            if self.frame_trace:
                result['status']='EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED'
                self.trace_frames()
                result['status']='EN_FRAME_TRACE_SEQUENCE_UNATTESTED'
        except Exception as exc:
            if self.frame_trace and dictionary_done:
                result['status']='EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED'
                result['phase_c_error']=type(exc).__name__+': '+str(exc)
            else:
                result['status']='UNRESOLVED'
                result['error']=type(exc).__name__+': '+str(exc)
        finally:
            # No retry/removal/continue after uncertainty. Owner cleanup is external.
            self.state='terminal'
            try:
                try: before=self.clock()
                except Exception: before=None
                self.channel.close(2.)
                try: after=self.clock()
                except Exception: after=None
                need(type(before) in (int,float) and type(after) in (int,float)
                     and math.isfinite(before) and math.isfinite(after)
                     and 0<=after-before<2.,'CLOSE_TIMEOUT_OR_CLOCK')
                result['transport_close']='acknowledged_by_channel'
            except Exception as exc:
                result['transport_close']='uncertain'; result['close_error']=str(exc)
                result['status']='UNRESOLVED'
            result.update(traps=dict(self.traps),controls=self.ledger,events=self.events,
                reads=self.reads,commands=self.commands,memory_bytes=self.memory_bytes,
                wire_bytes=self.wire_bytes,owned_process_cleanup_required=True,
                last_control_observation=self.last_control)
            if self.frame_trace:
                result['frame_trace']={'frames_with_index1_drain':self.frames_done,
                    'frame_calls':self.frame_calls,'drain_stops':self.drain_hits,
                    'teardown_stops':self.teardown_hits,'teardown_truncated':self.teardown_truncated,
                    'selected_native_releases':self.selected_native_releases,
                    'frames':self.frame_log,'open_frame':self.frame is not None,
                    'guest_thread_identity':None,'pixels_or_gpu_completion_observed':False}
        return result

if __name__=='__main__':
    raise SystemExit('FILE-ONLY LIBRARY. No launch, activation, or live connector exists.')
