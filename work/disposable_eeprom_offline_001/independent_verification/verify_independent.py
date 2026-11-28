"""Independent offline validator. Written before reading local generator.
Specification: official xemu commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee,
rendered GitHub hw/xbox/eeprom_generation.c and .h. No external code execution.
"""
import hashlib, json, os, stat, struct
from pathlib import Path
MASK=0xffffffff
IV=(0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0)
INNER=(0x72127625,0x336472b9,0xbe609bea,0xf55e226b,0x99958dac)
OUTER=(0x76441d41,0x4de82659,0x2e8ef85e,0xb256faca,0xc4fe2de8)
def rol(v,n): return ((v<<n)|(v>>(32-n)))&MASK
def block(h,b):
    w=list(struct.unpack('>16I',b))
    for t in range(16,80): w.append(rol(w[t-3]^w[t-8]^w[t-14]^w[t-16],1))
    a,b,c,d,e=h
    for t in range(80):
        if t<20: f=(b&c)|((~b)&d); k=0x5a827999
        elif t<40: f=b^c^d; k=0x6ed9eba1
        elif t<60: f=(b&c)|(b&d)|(c&d); k=0x8f1bbcdc
        else: f=b^c^d; k=0xca62c1d6
        a,b,c,d,e=(rol(a,5)+f+e+k+w[t])&MASK,a,rol(b,30),c,d
    return tuple((x+y)&MASK for x,y in zip(h,(a,b,c,d,e)))
def sha(data,state=IV,prior=0):
    assert prior%64==0
    msg=data+b'\x80'+bytes((55-len(data))%64)+struct.pack('>Q',(prior+len(data))*8)
    for start in range(0,len(msg),64): state=block(state,msg[start:start+64])
    return struct.pack('>5I',*state)
def xbox(data): return sha(sha(data,INNER,64),OUTER,64)
def rc4(key,data):
    s=list(range(256)); j=0
    for i in range(256):
        j=(j+s[i]+key[i%len(key)])%256; s[i],s[j]=s[j],s[i]
    i=j=0; out=bytearray()
    for v in data:
        i=(i+1)%256; j=(j+s[i])%256; s[i],s[j]=s[j],s[i]
        out.append(v^s[(s[i]+s[j])%256])
    return bytes(out)
def crc(data):
    assert len(data)%4==0
    total=sum(x[0] for x in struct.iter_unpack('<I',data))
    return (~((total>>32)+(total&MASK)))&MASK
DEFAULT_USER=(bytes.fromhex('00000000474d54004253540000000000000000000a05000203050001000000000000000000000000c4ffffff')+struct.pack('<I',1)+bytes(108))
def check(data):
    issues=[]
    if len(data)!=256: return ['length']
    assert len(DEFAULT_USER)==156
    digest,encrypted=data[:20],data[20:48]
    clear=rc4(xbox(digest),encrypted)
    if xbox(clear)!=digest: issues.append('security_digest')
    if rc4(xbox(digest),clear)!=encrypted: issues.append('cipher_roundtrip')
    if struct.unpack_from('<I',clear,24)[0]!=1: issues.append('region')
    if not any(clear[:8]): issues.append('zero_confounder')
    if not any(clear[8:24]): issues.append('zero_hdd_key')
    if struct.unpack_from('<I',data,48)[0]!=crc(data[52:96]): issues.append('factory_crc')
    if not all(48<=c<=57 for c in data[52:64]): issues.append('serial_format')
    if data[64:67]!=bytes.fromhex('0050f2'): issues.append('mac_prefix')
    if data[70:72]!=bytes(2) or data[92:96]!=bytes(4): issues.append('padding')
    if not any(data[72:88]): issues.append('zero_online_key')
    if struct.unpack_from('<I',data,88)[0]!=0x00400100: issues.append('video_standard')
    if struct.unpack_from('<I',data,96)[0]!=crc(data[100:192]): issues.append('user_crc')
    if data[100:]!=DEFAULT_USER: issues.append('user_defaults_and_tail')
    return issues

def primitives():
    count=0
    for n in (0,1,3,20,28,55,56,63,64,65,119,120,127,128,257,1024):
        m=bytes(i%251 for i in range(n)); assert sha(m)==hashlib.sha1(m).digest(); count+=1
    prefix=bytes(range(64)); state=block(IV,prefix)
    for n in (0,20,28,55,56,64,129):
        m=bytes(i%251 for i in range(n)); assert sha(m,state,64)==hashlib.sha1(prefix+m).digest(); count+=1
    for key,plain,expected in ((b'Key',b'Plaintext','bbf316e8d940af0ad3'),(b'Wiki',b'pedia','1021bf0420'),(b'Secret',b'Attack at dawn','45a01f645fc35b383552544b9bf5')):
        assert rc4(key,plain)==bytes.fromhex(expected); count+=1
    for words,expected in (([0],MASK),([MASK],0),([MASK,1],0xfffffffe),([MASK,MASK],0),([MASK]*3,0),([1,2,3],0xfffffff9)):
        assert crc(struct.pack('<'+'I'*len(words),*words))==expected; count+=1
    return count

def main():
    root=Path(__file__).absolute().parent
    target=root.parent/'test_eeprom_r1.bin'
    primitive_count=primitives()
    # Inspect exact path ancestors only; never enumerate any storage tree.
    for part in (target,*target.parents):
        st=part.lstat()
        assert not (getattr(st,'st_file_attributes',0)&0x400), 'Reparse path rejected'
        assert not stat.S_ISLNK(st.st_mode), 'Symlink rejected'
    before=target.stat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size==256
    with target.open('rb') as stream:
        opened=os.fstat(stream.fileno())
        assert (opened.st_dev,opened.st_ino,opened.st_nlink)==(before.st_dev,before.st_ino,1)
        data=stream.read(257)
        after=os.fstat(stream.fileno())
    assert (before.st_size,before.st_mtime_ns,before.st_ino)==(after.st_size,after.st_mtime_ns,after.st_ino)
    findings=check(data)
    assert not findings, ','.join(findings)
    rejected=0
    for i in range(256):
        for bit in range(8):
            bad=bytearray(data); bad[i]^=1<<bit
            assert check(bytes(bad)), 'Undetected single-bit corruption'
            rejected+=1
    for bad in (data[:-1],data+b'\x00',bytes(256),bytes([255])*256):
        assert check(bad); rejected+=1
    # Check defaults independently of checksums by repairing a changed field's checksum.
    for offset in (52,64,70,88,92,100,144,191,192,255):
        bad=bytearray(data); bad[offset]^=0x80
        struct.pack_into('<I',bad,48,crc(bad[52:96]))
        struct.pack_into('<I',bad,96,crc(bad[100:192]))
        assert check(bad); rejected+=1
    report={'result':'PASS','candidate':str(target),'sha256':hashlib.sha256(data).hexdigest(),
      'bytes':len(data),'primitive_tests':primitive_count,'negative_tests':rejected,
      'identity_checks':'all exact-path ancestors non-reparse; regular file; one hardlink; stable inode, size, mtime across read',
      'coverage':['R1 seeded SHA-1 with 512-bit prehistory','RC4 decrypt and reencrypt','security plaintext rehash','factory CRC 52:96','user CRC 100:192','packed offsets, region, video, decimal serial, vendor MAC prefix, nonzero random fields, zero padding','exact 156-byte upstream user section including GMT/BST and English','all 2048 single-bit flips rejected','length, all-zero, all-ones and repaired-CRC semantic corruptions rejected'],
      'independence':'Written before reading local generator; no generator import or execution.',
      'limitations':['No emulator boot, firmware compatibility, disk locking or runtime game test.','Freshness/entropy cannot be proved from a single binary.','Checksum is not cryptographic protection of factory/user fields.','Snapshot identity checks do not prevent adversarial concurrent path replacement.'],
      'storage_scope':'Only exact newly generated candidate read; no existing HDD, EEPROM, BIOS, save, game, config or cache needed.',
      'sources':['https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/hw/xbox/eeprom_generation.c','https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/hw/xbox/eeprom_generation.h']}
    with (root/'verification_report.json').open('x',encoding='utf-8') as f: json.dump(report,f,indent=2)
    print(json.dumps({'result':'PASS','primitive_tests':primitive_count,'negative_tests':rejected,'report':str(root/'verification_report.json')}))
if __name__=='__main__': main()
