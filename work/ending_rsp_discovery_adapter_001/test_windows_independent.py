"""Independent ctypes-table tests. No real Win32 API, socket or process used."""
import ctypes as c
from ctypes import wintypes as w
import struct
import types
import unittest
import windows_owned_transport as mod
import test_windows_owned_transport as fixtures
import test_discovery_adapter as protocol_fixtures
import discovery_adapter as adapter
from discovery_adapter import DiscoveryError

class FakeIP:
    def __init__(self, data, *, allocated=None, returned=None, result=0):
        self.data=data; self.allocated=allocated or len(data)
        self.returned=returned if returned is not None else len(data)
        self.result=result; self.calls=[]
    def GetExtendedTcpTable(self, buffer, size, ordered, family, table, reserved):
        self.calls.append((ordered,family,table,reserved))
        p=c.cast(size,c.POINTER(w.DWORD))
        if buffer is None:
            p.contents.value=self.allocated; return 122
        c.memmove(buffer,self.data,len(self.data)); p.contents.value=self.returned
        return self.result

def api(ip):
    obj=object.__new__(mod._WindowsAPI)
    obj.c=c; obj.w=w; obj.ip=ip
    obj.socket=types.SimpleNamespace(inet_ntoa=lambda b:'.'.join(str(x) for x in b),
                                    ntohs=lambda n:((n&255)<<8)|(n>>8))
    return obj

def row(state=5,ip=b'\x7f\x00\x00\x01',port=12345,remote=b'\x7f\x00\x00\x01',rport=54321,pid=42):
    return (struct.pack('<I',state)+ip+struct.pack('>H',port)+b'\0\0'+remote+
            struct.pack('>H',rport)+b'\0\0'+struct.pack('<I',pid))

class TableTests(unittest.TestCase):
    def test_windows_abi_dword_is_four_bytes(self):
        self.assertEqual(c.sizeof(w.DWORD),4)
    def test_owner_table_network_byte_order(self):
        ip=FakeIP(struct.pack('<I',2)+row()+row(2,b'\0\0\0\0',65535,b'\0\0\0\0',0,0xffffffff))
        got=api(ip).tcp_rows()
        self.assertEqual(got,[mod.TcpRow(5,'127.0.0.1',12345,'127.0.0.1',54321,42),
                              mod.TcpRow(2,'0.0.0.0',65535,'0.0.0.0',0,0xffffffff)])
        self.assertEqual(ip.calls,[(False,2,5,0)]*2)
    def test_table_growth_failure(self):
        with self.assertRaises(DiscoveryError): api(FakeIP(struct.pack('<I',0),result=122)).tcp_rows()
    def test_bad_count_failure(self):
        with self.assertRaises(DiscoveryError): api(FakeIP(struct.pack('<I',2)+row())).tcp_rows()
    def test_oversize_allocation_failure(self):
        with self.assertRaises(DiscoveryError): api(FakeIP(b'\0'*4,allocated=16*1024*1024+1)).tcp_rows()
    def test_returned_size_must_cover_count(self):
        for returned in (0,3,4,27,1000):
            with self.subTest(returned=returned):
                with self.assertRaises(DiscoveryError):
                    api(FakeIP(struct.pack('<I',1)+row(),returned=returned)).tcp_rows()

class ProcessApiTests(unittest.TestCase):
    def kernel(self, wait=258):
        def times(handle,created,*unused):
            value=c.cast(created,c.POINTER(w.FILETIME)).contents
            value.dwHighDateTime=0x12345678; value.dwLowDateTime=0x9abcdef0
            return 1
        def exitcode(handle,ptr):
            c.cast(ptr,c.POINTER(w.DWORD)).contents.value=259; return 1
        def image(handle,flags,buffer,count):
            buffer.value=r'C:\dedicated\xemu.exe'; return 1
        return types.SimpleNamespace(GetProcessId=lambda handle:42,GetProcessTimes=times,
            GetExitCodeProcess=exitcode,WaitForSingleObject=lambda handle,timeout:wait,
            QueryFullProcessImageNameW=image)
    def test_retained_handle_creation_filetime_and_image(self):
        obj=api(None); obj.kernel=self.kernel()
        self.assertEqual(obj.process_identity(types.SimpleNamespace(_handle=123)),
                         (42,0x123456789abcdef0,r'C:\dedicated\xemu.exe'))
    def test_signaled_process_is_not_live_even_with_still_active_code(self):
        obj=api(None); obj.kernel=self.kernel(wait=0)
        with self.assertRaises(DiscoveryError): obj.process_identity(types.SimpleNamespace(_handle=123))

class IndependentBrokerTests(unittest.TestCase):
    def fresh(self):
        f=fixtures.Tests(); f.setUp(); return f
    def test_pending_connection_rejected_before_any_socket(self):
        for state in (3,4,5,6,7,8,9,10,11,12):
            f=self.fresh()
            f.api.rows.append(mod.TcpRow(state,'127.0.0.1',12345,'127.0.0.1',55555,42))
            with self.assertRaises(DiscoveryError): f.claim()
            self.assertEqual(f.api.created_sockets,0)
    def test_second_connection_at_connect_closes_before_send(self):
        f=self.fresh()
        old=f.api.sock.on_connect
        def connected():
            old(); f.api.rows.append(mod.TcpRow(5,'127.0.0.1',12345,'127.0.0.1',55555,42))
        f.api.sock.on_connect=connected
        with self.assertRaises(DiscoveryError): f.opened()
        self.assertTrue(f.api.sock.closed); self.assertEqual(f.api.sock.sent,[])
    def test_forbidden_suffix_cannot_replace_partial_packet(self):
        f=self.fresh(); channel=f.opened()
        sent=[]
        def partial(data): sent.append(data[:1]); return 1
        f.api.sock.send=partial
        packet=f.frame(b'qSupported:qXfer:features:read+')
        channel.send(packet,1)
        with self.assertRaises(DiscoveryError): channel.send(f.frame(b'D'),1)
        with self.assertRaises(DiscoveryError): channel.send(packet[1:],1)
        self.assertEqual(sent,[b'$']); channel.close(1)
    def test_complete_adapter_backend_fake_integration(self):
        f=self.fresh(); protocol=protocol_fixtures.Channel(read_size=1,write_size=3)
        f.api.sock.send=lambda data:protocol.send(data,1)
        f.api.sock.recv=lambda cap:protocol.recv(cap,1)
        attempt=adapter.DiscoveryAttempt(f.broker,f.evidence,wall_clock=lambda:fixtures.NOW)
        result=attempt.run()
        self.assertEqual(result['claim'],'offline_fixture_only')
        self.assertEqual(result['register_bytes'],344)
        self.assertTrue(f.api.sock.closed)
        self.assertEqual(len(f.api.sock.connections),1)

if __name__ == '__main__': unittest.main(verbosity=2)
