"""Separate sequential-stream verifier. No imports from the dictionary builder."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
H=lambda x:hashlib.sha256(x).hexdigest()

def check(ok, message):
    if not ok: raise ValueError(message)

def read_exact(stream,n):
    data=stream.read(n)
    check(len(data)==n,'Short stream read')
    return data

def header(stream,kind=None):
    offset=stream.tell(); data=read_exact(stream,12);typ,size,version=struct.unpack('<III',data)
    check(kind is None or typ==kind,'Unexpected streamed chunk type')
    check(version==0x0c02ffff,'Streamed version')
    return offset,typ,size,version,data

def walk(raw):
    stream=io.BytesIO(raw);a,t,n,v,h=header(stream,22)
    check(n+12==len(raw),'Root size/exhaustion')
    a,t,n,v,h=header(stream,1);check(n==4,'Dictionary struct size')
    count=struct.unpack('<I',read_exact(stream,4))[0];check(count==73,'Full73 dictionary required')
    records=[]
    for index in range(count):
        start,_,native_size,_,native_header=header(stream,21)
        _,_,struct_size,_,struct_header=header(stream,1)
        fields=read_exact(stream,88)
        name=fields[8:40].split(b'\0')[0].decode('ascii')
        check(b'\0' in fields[8:40],'Streamed name terminator')
        check(struct.unpack_from('<I',fields)[0]==5,'Xbox platform')
        w,h=struct.unpack_from('<HH',fields,80)
        check(fields[84:88]==bytes([32,1,4,15]),'Native BC3 single-mip fields')
        mip_length=struct.unpack('<I',read_exact(stream,4))[0]
        check(mip_length==max(1,(w+3)//4)*max(1,(h+3)//4)*16,'Stream allocation/read size')
        payload=read_exact(stream,mip_length)
        check(struct_size==88+4+mip_length,'Native struct exact streaming')
        extension_start,_,extension_size,_,_=header(stream,3)
        check(extension_size==0,'Native extension data')
        stop=stream.tell();check(stop-start==12+native_size,'Native reader exhausts native extent')
        records.append(dict(index=index,name=name,start=start,end=stop,width=w,height=h,
                            payload_bytes=mip_length,payload_sha256=H(payload),native_sha256=H(raw[start:stop]),
                            native_bytes=stop-start,extension_start=extension_start))
    a,t,n,v,h=header(stream,3);check(n==0 and stream.tell()==len(raw) and stream.read()==b'','Final dictionary extension/tail')
    check(len({r['name'] for r in records})==73,'Duplicate texture name')
    return records


# Parser reused verbatim from004; not an independent acceptance claim.
