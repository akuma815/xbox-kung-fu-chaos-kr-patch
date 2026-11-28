"""Independent synthetic semantic tests; no live transport or emulator."""
import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('reviewed_probe',ROOT/'work/en_resource_probe_001/probe.py')
p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
P=0x100000; WRAPPER=0x200000; RASTER=0x210000; GROUP=0x220000; DESC=0x230000; DICTIONARY=0x240000
R={'eip':p.READER,'esp':P,'eax':1,'ebp':0x3824c0,'ebx':DESC,'esi':DICTIONARY,'edi':0x250000}

class Semantic(p.Probe):
    def __init__(self):
        super().__init__(None,b'',999)
        self.data={}; self.calls=[]; self.events=[{}]; self.traps[p.READER]='installed'
        for off,val in [(0x2c,p.DICT),(0x68,0x17520a),(4,P+0x20),(0,R['edi']),(8,100),(0x20,WRAPPER)]: self.put(P+off,val)
        for off,val in [(0,RASTER),(4,0),(0x54,1)]:self.put(WRAPPER+off,val)
        self.put(WRAPPER+0x10,b'fe_font_simple\0')
        self.put(0x382478,1); self.put(R['ebp']-0x40,b'global_en.group\0'); self.put(R['ebp'],GROUP); self.put(R['ebp']+0xc,0,2)
        self.put(GROUP+0x220,1); self.put(GROUP+0x224,DESC)
        for off,n,val in [(0,4,0x5ef60da1),(8,4,2),(12,4,3607720),(20,2,4)]:self.put(DESC+off,val,n)
        self.put(0x393730,0x207220)
        for off,v in [(0xc,512),(0x10,2048),(0x14,32)]:self.put(RASTER+off,v)
        self.put(0x393670,0x40)
        self.put(RASTER+0x40+0x11,15,1)
        self.put(RASTER+0x40+0x14,1,1)
        self.put(RASTER+0x40,0x260000)
        for off,v in [(0,0x01040001),(8,0),(12,0xabcdef),(16,0x123456)]:self.put(0x260000+off,v)
        self.put(p.READER,b'\x83\xc4\x0c'); self.put(p.DICT,b'\x8d\x54\x24\x30')
    def put(self,a,value,n=4):
        b=value if isinstance(value,bytes) else value.to_bytes(n,'little')
        for i,x in enumerate(b):self.data[a+i]=x
    def mem(self,base,offset,size,purpose):
        a=p.addr(base,offset,size); self.calls.append((a,size,purpose))
        return bytes(self.data[a+i] for i in range(size))
    def trap(self,pc,insert):
        p.need(self.traps[pc]==('absent' if insert else 'installed'),'TRAP_OWNERSHIP')
        self.traps[pc]='installed' if insert else 'absent'
    def next_reader(self,name=b'other_texture!\0',eax=1):
        self.events.append({}); self.put(WRAPPER+0x10,name)
        self.reader({**R,'eax':eax})
    def finish(self,**kw):
        self.events.append({}); self.dictionary({**R,'eip':p.DICT,'esp':P+0x30,'eax':DICTIONARY,**kw})

class ReviewTests(unittest.TestCase):
    def test_good_pair(self):
        f=Semantic();f.reader(R);f.finish();self.assertEqual(set(f.traps.values()),{'absent'})
    def test_font_first_then_other_texture(self):
        f=Semantic();f.reader(R);f.next_reader();f.finish()
    def test_font_middle(self):
        f=Semantic();f.next_reader();f.next_reader(b'fe_font_simple\0');f.next_reader();f.finish()
    def test_font_last(self):
        f=Semantic();f.next_reader();f.next_reader();f.next_reader(b'fe_font_simple\0');f.finish()
    def test_failed_reader_does_not_read_output(self):
        f=Semantic();f.reader({**R,'eax':0});self.assertNotIn(P+0x20,[x[0] for x in f.calls]);self.assertIsNone(f.selected)
    def test_failure_after_selection_terminal(self):
        f=Semantic();f.reader(R)
        with self.assertRaises(p.Stop):f.next_reader(eax=0)
    def test_success_not_arbitrary_nonzero(self):
        f=Semantic()
        with self.assertRaises(p.Stop):f.reader({**R,'eax':2})
        self.assertNotIn(WRAPPER,[x[0] for x in f.calls])
    def test_dispatch_guard_precedes_output(self):
        f=Semantic();f.put(0x393730,0xdeadbeef)
        with self.assertRaises(p.Stop):f.reader(R)
        self.assertNotIn(WRAPPER,[x[0] for x in f.calls])
    def test_guards_reject_before_output(self):
        for off in (0x2c,0x68,4):
            with self.subTest(offset=off):
                f=Semantic();f.put(P+off,0);f.reader(R)
                self.assertNotIn(P+0x20,[x[0] for x in f.calls]);self.assertIsNone(f.selected)
    def test_dictionary_early_field_never_read(self):
        f=Semantic();f.reader(R);f.finish();self.assertNotIn(DESC+0x10,[x[0] for x in f.calls])
    def test_dictionary_failure_never_rereads_object(self):
        f=Semantic();f.reader(R);f.calls=[]
        with self.assertRaises(p.Stop):f.finish(eax=0)
        self.assertEqual([x[0] for x in f.calls],[P+0x68])
    def test_dictionary_mismatch(self):
        for k,v in [('esp',P+0x34),('ebx',DESC+28),('ebp',R['ebp']+0x54),('eax',DICTIONARY+4)]:
            with self.subTest(register=k):
                f=Semantic();f.reader(R)
                with self.assertRaises(p.Stop):f.finish(**{k:v})
    def test_name_nul_required(self):
        f=Semantic();f.put(WRAPPER+0x10,b'fe_font_simpleX');f.reader(R);self.assertIsNone(f.selected)
    def test_wrong_group_rejected(self):
        f=Semantic();f.put(R['ebp']-0x40,b'global_fr.group\0')
        f.reader(R);self.assertIsNone(f.selected)
        self.assertNotIn(P+0x20,[x[0] for x in f.calls])
        f.put(R['ebp']-0x40,b'global_en.group\0');f.next_reader(b'fe_font_simple\0');f.finish()
    def test_descriptor_fields_independent(self):
        for off,size in [(0,4),(8,4),(12,4),(20,2)]:
            with self.subTest(offset=off):
                f=Semantic();f.put(DESC+off,0,size)
                with self.assertRaises(p.Stop):f.reader(R)
    def test_new_wrapper_phase_fields(self):
        for off,v in [(0,0),(4,DICTIONARY),(0x54,2)]:
            with self.subTest(offset=off):
                f=Semantic();f.put(WRAPPER+off,v)
                with self.assertRaises(p.Stop):f.reader(R)
    def test_native_format_mips_source_offsets(self):
        f=Semantic();f.reader(R)
        self.assertIn((RASTER+0x51,1,'compressed_format'),f.calls)
        self.assertNotIn(0x260004,[x[0] for x in f.calls])
        self.assertEqual(f.selected['native_fields']['format_raw'],0xabcdef)
        self.assertFalse(f.selected['native_shape_decoded'])
    def test_native_header_type_and_refcount(self):
        for v in [0,0x00030001,0x00040000,0x0004ffff]:
            f=Semantic();f.put(0x260000,v)
            with self.assertRaises(p.Stop):f.reader(R)
    def test_native_pointer_and_extension_overflow(self):
        for a,v in [(0x393670,0xffffffff),(RASTER+0x40,0),(RASTER+0x40,0xfffffff0)]:
            f=Semantic();f.put(a,v)
            with self.assertRaises(p.Stop):f.reader(R)
    def test_raster_shape_mismatch(self):
        for off in [0xc,0x10,0x14]:
            f=Semantic();f.put(RASTER+off,0)
            with self.assertRaises(p.Stop):f.reader(R)
    def test_format_and_mips_are_distinct(self):
        for off,v in [(0x11,1),(0x14,15)]:
            f=Semantic();f.put(RASTER+0x40+off,v,1)
            with self.assertRaises(p.Stop):f.reader(R)
    def test_duplicate_font_terminal(self):
        f=Semantic();f.reader(R)
        with self.assertRaises(p.Stop):f.next_reader(b'fe_font_simple\0')
    def test_stack_wrap_before_reads(self):
        f=Semantic()
        with self.assertRaises(p.Stop):f.reader({**R,'esp':0xfffffff0})
        self.assertEqual(f.calls,[])
    def test_candidate_limit_before_reads(self):
        f=Semantic();f.hits=p.MAX_HITS
        with self.assertRaises(p.Stop):f.reader(R)
        self.assertEqual(f.calls,[])

if __name__=='__main__':unittest.main(verbosity=2)


