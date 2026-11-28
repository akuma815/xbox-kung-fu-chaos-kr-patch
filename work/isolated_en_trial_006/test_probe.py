"""Invented bytes only. No socket, emulator, operating-system handle or real RAM."""
import unittest
from pathlib import Path
from probe import Probe, READER, DICT, ENTRY, TXD, frame

ANNEX=(Path(__file__).resolve().parent.parent/'isolated_xemu_launch_003/i386-32bit.xml').read_bytes()
P=0x100000; W=0x200000; R=0x210000; GROUP=0x220000; DESC=0x230000
BASE=dict(eip=ENTRY,esp=P,eax=1,ebx=DESC,ebp=0x3824c0,esi=0x240000,edi=0x250000)
OFFSETS={'eax':0,'ebx':12,'esp':16,'ebp':20,'esi':24,'edi':28,'eip':32}

class Fake:
    def __init__(self,names=None,fault=None,override=None,regs_override=None,fragment=False,txds=None):
        self.names=names or ['fe_font_simple']; self.fault=fault; self.override=override or {}
        self.regs_override=regs_override or {}; self.fragment=fragment
        self.pending=b'';self.buffer=b'';self.commands=[];self.closed=0
        self.regs=dict(BASE);self.index=-1;self.traps=set();self.count={}
        self.memory={}
        self.put(READER,b'\x83\xc4\x0c');self.put(DICT,b'\x8d\x54\x24\x30')
        self.put(TXD-3,b'\x8b\x43\x0c\x8d\x4c\x24\x10')
        # TXD-phase stops before the EN dictionary: (job index, group name, eax length, hash).
        self.txds=list(txds) if txds is not None else []
        self.txds.append((0,'global_en.group',3607720,0x5ef60da1))
        for k,(idx,name,_,h) in enumerate(self.txds):
            cur=BASE['ebp']+idx*0x54
            if idx: self.put(cur-0x40,(name.encode()+b'\0').ljust(16,b'\0')[:16])
            if h!=0x5ef60da1: self.put(0x240000+0x100*k,h.to_bytes(4,'little'))
        self.txd_regs=[]
        for a,v in ((P+0x2c,DICT),(P+0x68,0x17520a),(P+4,P+0x20),(P,BASE['edi']),
                    (P+8,123),(0x382478,16),(BASE['ebp'],GROUP),(GROUP+0x220,1),
                    (GROUP+0x224,DESC),(DESC,0x5ef60da1),(DESC+8,2),(DESC+12,3607720),
                    (0x393730,0x207220)):
            self.put(a,v.to_bytes(4,'little'))
        self.put(BASE['ebp']+12,b'\0\0');self.put(DESC+20,b'\x04\0')
        self.put(BASE['ebp']-0x40,b'global_en.group\0')
        for a,v in ((R+12,512),(R+16,2048),(R+20,32),(0x393670,0x40),
                    (R+0x40,0x260000),(0x260000,0x1040001),(0x260008,0),
                    (0x26000c,0x1234),(0x260010,0x5678)):
            self.put(a,v.to_bytes(4,'little'))
        self.put(R+0x51,b'\x0f');self.put(R+0x54,b'\x01')
    def put(self,a,data):
        for i,b in enumerate(data):self.memory[a+i]=b
    def send(self,data,timeout):
        if data==b'+':return 1
        n=min(len(data),3) if self.fragment else len(data)
        self.pending+=data[:n]
        if b'#' not in self.pending or len(self.pending.split(b'#')[-1])<2:return n
        cmd=self.pending[1:-3];self.pending=b'';self.commands.append(cmd)
        self.count[cmd]=self.count.get(cmd,0)+1
        hit=(cmd,self.count[cmd]); fault=self.fault
        if fault and fault[0] in (cmd,hit) and fault[1]=='send': raise TimeoutError('uncertain send')
        if cmd==b'qqemu.PhyMemMode': answer=b'0'
        elif cmd==b'qqemu.sstep':answer=b'0x7'
        elif cmd[:2] in (b'Z1',b'z1'):
            pc=int(cmd.split(b',')[1],16)
            if cmd[:1]==b'Z':
                assert pc not in self.traps;self.traps.add(pc)
            else:
                assert pc in self.traps;self.traps.remove(pc)
            answer=b'OK'
        elif cmd==b'c' and self.txds and TXD in self.traps:
            k=len(self.txd_regs); idx,name,length,h=self.txds.pop(0)
            ebx=DESC if h==0x5ef60da1 else 0x240000+0x100*k
            self.regs=dict(BASE,eip=TXD,eax=length,ebx=ebx,ebp=BASE['ebp']+idx*0x54)
            self.regs.update(self.regs_override.get(('txd',k),{}))
            self.txd_regs.append(dict(self.regs));answer=b'T05thread:1;'
        elif cmd==b'c':
            self.index+=1
            if self.index<len(self.names):
                self.regs=dict(BASE,eip=READER)
                wrapper=W+self.index*0x100
                self.put(P+0x20,wrapper.to_bytes(4,'little'))
                self.put(wrapper,R.to_bytes(4,'little'));self.put(wrapper+4,b'\0'*4)
                self.put(wrapper+0x54,(1).to_bytes(4,'little'))
                self.put(wrapper+0x10,(self.names[self.index].encode()+b'\0').ljust(15,b'\0')[:15])
            else:
                self.regs=dict(BASE,eip=DICT,esp=P+0x30,eax=BASE['esi'])
            self.regs.update(self.regs_override.get(self.index,{}))
            answer=b'T05thread:1;'
        elif cmd==b's' and self.regs['eip']==TXD:
            assert TXD not in self.traps
            self.regs['eip']+=4
            self.regs.update(self.regs_override.get(('txdstep',len(self.txd_regs)-1),{}))
            answer=b'T05thread:1;'
        elif cmd==b's':
            assert self.regs['eip']==READER
            self.regs['eip']+=3;self.regs['esp']+=12
            self.regs.update(self.regs_override.get(('step',self.index),{}))
            answer=b'T05thread:1;'
        elif cmd==b'g':
            data=bytearray(344)
            for k,o in OFFSETS.items():data[o:o+4]=self.regs[k].to_bytes(4,'little')
            answer=data.hex().encode()
        elif cmd.startswith(b'm'):
            a,l=(int(v,16) for v in cmd[1:].split(b','))
            answer=bytes(self.memory[a+i] for i in range(l)).hex().encode()
        else:raise AssertionError('Forbidden command '+repr(cmd))
        answer=self.override.get(hit,self.override.get(cmd,answer))
        if fault and fault[0] in (cmd,hit):
            if fault[1]=='nack':self.buffer=b'-';return n
            if fault[1]=='noack':self.buffer=frame(answer);return n
            if fault[1]=='timeout':self.buffer=b'+';return n
            if fault[1]=='checksum':self.buffer=b'+'+frame(answer)[:-2]+b'zz';return n
        self.buffer=b'+'+frame(answer);return n
    def recv(self,cap,timeout):
        if not self.buffer:raise TimeoutError('bounded fake timeout')
        data=self.buffer[:cap];self.buffer=self.buffer[cap:];return data
    def close(self,timeout):
        self.closed+=1
        if self.fault==('close','uncertain'):raise TimeoutError('uncertain close')

class Tests(unittest.TestCase):
    def attempt(self,**kwargs):
        f=Fake(**kwargs);p=Probe(f,ANNEX,90.,clock=lambda:0.)
        r=p.run();self.assertEqual(f.closed,1)
        with self.assertRaises(ValueError):p.run()
        self.assertEqual(f.closed,1)
        self.assertFalse(any(c in (b'?',b'D') or c.startswith((b'P',b'M',b'Z0',b'qRcmd',b'Q')) for c in f.commands))
        return r,f
    def test_font_first_middle_last_and_partial_send(self):
        for names in (['fe_font_simple'],['fe_font_simple','other'],['other','fe_font_simple','later'],['other','fe_font_simple']):
            for fragment in (False,True):
                r,f=self.attempt(names=names,fragment=fragment)
                self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',r)
                self.assertEqual(r['traps'],{READER:'absent',DICT:'absent',TXD:'absent'})
                self.assertEqual(f.commands.count(b's'),len(names))
                self.assertEqual(len([e for e in r['events'] if e['kind']=='reader']),len(names))
    def test_uncertain_controls_never_retried(self):
        for cmd in (b'Z1,1f5592,1',b'Z1,1947e9,1',b'z1,1f5592,1',b'z1,1947e9,1',b'c',b's'):
            for mode in ('send','nack','noack','timeout','checksum'):
                with self.subTest(cmd=cmd,mode=mode):
                    r,f=self.attempt(fault=(cmd,mode))
                    self.assertEqual(r['status'],'UNRESOLVED')
                    self.assertEqual(f.commands.count(cmd),1)
                    self.assertEqual(f.commands[-1],cmd)
    def test_wrong_step_pc_esp_and_preserved_regs(self):
        for values in ({'eip':READER},{'eip':READER+4},{'esp':P},{'eax':8},{'ebp':0}):
            r,f=self.attempt(regs_override={('step',0):values})
            self.assertEqual(r['status'],'UNRESOLVED')
            self.assertEqual(f.commands.count(b'Z1,1f5592,1'),1)
    def test_interrupted_step_no_rearm(self):
        r,f=self.attempt(override={b's':b'T02thread:1;'})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands[-1],b's')
    def test_failed_reader_never_reads_output(self):
        r,f=self.attempt(names=['bad','fe_font_simple'],regs_override={0:{'eax':0}})
        self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',r)
        self.assertEqual(f.commands.count(b'm100020,4'),1)
    def test_guard_rejection_no_further_batch_reads(self):
        for address in ('10002c','100068','100004'):
            r,f=self.attempt(names=['bad','fe_font_simple'],override={(('m'+address+',4').encode(),1):b'00000000'})
            self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',r)
            self.assertEqual(f.commands.count(b'm100020,4'),1)
    def test_dictionary_failed_no_stale_wrapper_reads(self):
        r,f=self.attempt(regs_override={1:{'eax':0}})
        self.assertEqual(r['status'],'UNRESOLVED')
        self.assertEqual(f.commands[-1],b'm100068,4')
    def test_dictionary_phase_and_result_mismatch(self):
        for values in ({'esp':P+0x34},{'eax':4},{'ebx':DESC+28},{'ebp':0}):
            r,f=self.attempt(regs_override={1:values})
            self.assertEqual(r['status'],'UNRESOLVED')
    def test_duplicate_font_not_silently_dropped(self):
        r,f=self.attempt(names=['fe_font_simple','fe_font_simple'])
        self.assertEqual(r['status'],'UNRESOLVED');self.assertIn('DUPLICATE_SELECTED_FONT',r['error'])
    def test_later_texture_still_must_match_invocation(self):
        r,f=self.attempt(names=['fe_font_simple','other'],regs_override={1:{'esi':44}})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertIn('INVOCATION_CHANGED',r['error'])
    def test_bad_register_and_flags(self):
        for cmd,reply in ((b'g',b'00'*343),(b'qqemu.sstep',b'0x1'),(b'qqemu.PhyMemMode',b'1')):
            r,f=self.attempt(override={cmd:reply});self.assertEqual(r['status'],'UNRESOLVED')
            self.assertFalse(any(x.startswith(b'Z') for x in f.commands))
    def test_address_wrap_before_stack_read(self):
        r,f=self.attempt(regs_override={0:{'esp':0xfffffff0}})
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(f.commands[-1],b'g')
    def test_bad_identity_fields(self):
        for cmd in (b'm200004,4',b'm200054,4',b'm382478,4',b'm382480,10',b'm220220,4',b'm220224,4',b'm230000,4',b'm230008,4',b'm23000c,4',b'm230014,2',b'm393730,4'):
            r,f=self.attempt(override={cmd:b'ff'*int(cmd.split(b',')[1],16)})
            self.assertEqual(r['status'],'UNRESOLVED',cmd)
    def test_hit_budget_no_extension(self):
        r,f=self.attempt(names=['other']*81)
        self.assertEqual(r['status'],'UNRESOLVED');self.assertIn('BUDGET',r['error'])
    def test_close_uncertainty_downgrades(self):
        r,f=self.attempt(fault=('close','uncertain'));self.assertEqual(r['status'],'UNRESOLVED')
    def test_expired_deadline_no_command(self):
        f=Fake();p=Probe(f,ANNEX,9.,clock=lambda:0.)
        r=p.run();self.assertEqual(r['status'],'UNRESOLVED');self.assertFalse(f.commands)
    def test_xml_pin_rejected(self):
        f=Fake();r=Probe(f,b'<bad/>',90.,clock=lambda:0.).run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertFalse(f.commands)

    def test_clock_failure_still_closes(self):
        def broken():raise RuntimeError('clock unavailable')
        f=Fake();r=Probe(f,ANNEX,90.,clock=broken).run()
        self.assertEqual(f.closed,1);self.assertEqual(r['status'],'UNRESOLVED')

    def test_bad_clock_and_deadline(self):
        for value in (float('nan'),float('inf')):
            f=Fake();r=Probe(f,ANNEX,90.,clock=lambda:value).run()
            self.assertEqual(f.closed,1);self.assertFalse(f.commands)
        f=Fake();r=Probe(f,ANNEX,91.,clock=lambda:0.).run()
        self.assertEqual(r['status'],'UNRESOLVED');self.assertFalse(f.commands)

    def test_command_and_memory_budgets(self):
        from probe import MAX_MEMORY
        f=Fake();p=Probe(f,ANNEX,90.,clock=lambda:0.)
        p.deadline=65.
        for cmd in (b'?',b'D',b'Qqemu.sstep=7',b'qRcmd,00',b'm0,1',b'c123'):
            with self.assertRaises(ValueError):p.request(cmd)
        self.assertFalse(f.commands)
        p.memory_bytes=MAX_MEMORY
        with self.assertRaises(ValueError):p.mem(P,0,4,'budget_test')
        self.assertFalse(f.commands)

    def test_native_fields_source_chain(self):
        r,f=self.attempt()
        self.assertEqual(r['selected']['native'],0x260000)
        self.assertFalse(r['selected']['native_shape_decoded'])
        self.assertNotIn(b'm260004,4',f.commands)
        for cmd,value in ((b'm21000c,4',0),(b'm210010,4',0),(b'm210014,4',0),
                          (b'm393670,4',0x80000000),(b'm210040,4',0),(b'm260000,4',0)):
            r,f=self.attempt(override={cmd:value.to_bytes(4,'little').hex().encode()})
            self.assertEqual(r['status'],'UNRESOLVED',cmd)
        for cmd in (b'm210051,1',b'm210054,1'):
            r,f=self.attempt(override={cmd:b'00'})
            self.assertEqual(r['status'],'UNRESOLVED')

    def test_other_group_skipped_before_wrapper(self):
        # Another group's TXD is rejected at the once-per-TXD stop; no reader trap or wrapper read.
        r,f=self.attempt(names=['fe_font_simple'],txds=[(1,'global_common.group',2623872,0xe5020657)])
        self.assertEqual(r['status'],'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED',r)
        self.assertEqual([e.get('rejection') for e in r['events'] if e['kind']=='txd'],['other_group_txd',None])
        first_reader_trap=f.commands.index(b'Z1,1f5592,1')
        self.assertGreater(first_reader_trap,f.commands.index(b'z1,1947bf,1'))
        self.assertEqual(f.commands.count(b'm100020,4'),1)

if __name__=='__main__':unittest.main(verbosity=2)
