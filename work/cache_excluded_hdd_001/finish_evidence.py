import sys,pathlib,json,subprocess,hashlib,struct
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(O));import cache_exclusion as c
p=json.loads((O/'write_plan.json').read_text());tests=[]
# Inject controlled invalid metadata in memory only. No disk mutation.
for label,offset,payload in [('snapshot count',60,struct.pack('>I',1)),('incompatible feature',72,struct.pack('>Q',1)),('unsupported refcount order',96,struct.pack('>I',3))]:
 class Bad(c.Disk):
  def readp(self,o,n):
   b=bytearray(super().readp(o,n))
   if o==0 and n==104:b[offset:offset+len(payload)]=payload
   return bytes(b)
 try:d=Bad(c.S)
 except ValueError:tests.append(label)
 else:d.f.close();raise ValueError('bad profile accepted')
base=c.Disk(c.S);h=base.readp(0,104);l1off=struct.unpack_from('>Q',h,40)[0];v=p['writes'][0]['guest_offset']//base.C;i,j=divmod(v,base.C//8);l2=struct.unpack('>Q',base.readp(l1off+i*8,8))[0]&c.MASK
for label,transform in [('compressed mapping',lambda x:x|(1<<62)),('reserved mapping flag',lambda x:x|2)]:
 class Bad(c.Disk):
  def readp(self,o,n):
   b=bytearray(super().readp(o,n))
   if o==l2 and n==65536:
    x=struct.unpack_from('>Q',b,j*8)[0];struct.pack_into('>Q',b,j*8,transform(x))
   return bytes(b)
 try:d=Bad(c.S)
 except ValueError:tests.append(label)
 else:d.f.close();raise ValueError('bad mapping accepted')
base.f.close()
c.dump('additional_negative_controls.json',tests)
a=subprocess.run([sys.executable,'-B',str(O/'independent_readonly_verify.py')],capture_output=True,text=True,check=True)
c.dump('independent_verification.json',json.loads(a.stdout))
manifest={}
for path in O.iterdir():
 if path.is_file() and path.suffix in ('.py','.json'):manifest[path.name]=dict(size=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
c.dump('evidence_manifest.json',manifest)
report='''# Offline isolated HDD cache exclusion

Status: static checks passed; independent review required before runtime. Not launched. No claim of causal fix, game-language success, or release readiness.

## Output
- Standalone clone: xbox_hdd_cache_excluded.qcow2
- Physical size: 1542979584 bytes; virtual size: 8589934592 bytes.
- SHA256: 5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd
- Original source: H:\\xemu-win-release\\xbox_hdd.qcow2
- Source before/after SHA256: e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd
- Source before/after size 1542979584 and mtime_ns 1794058638102235300.
- Exact008 ISO before/after SHA256: 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56

## Scope
Only Partition4, guest offset 0x2EE80000, length 0x2EE00000. Its cached global_en.group, loader_en.group and front_end_en.group each match the complete immutable extracted original bytes and differ from independently resolved root files of the rehashed exact008 ISO. Thus all three qualify for exclusion. No common containers or ID markers changed.

Three directory name-length bytes become E5; only their 167 FAT16 chain entries become 0000. There are 170 expected writes, covering 337 bytes, of which 324 differ. Directory records otherwise retain original bytes, and deleted file payload remains untouched. Active root entries 26 to23; allocated clusters 3195 to3028. No broad cache reset, filesystem formatting, mounting, runtime launch, settings/EEPROM change or previous-clone access occurred.

## Format basis
FATX research by the fatx-tools author explicitly describes file deletion as freeing the complete FAT chain and marking the directory name-length E5, leaving remaining entry and payload intact. Its layout specifies a4096-byte header followed by one aligned FAT, without a persistent free-space counter. This implementation changes no additional metadata. References checked2026-11-08:
- https://aerosoul94.github.io/blog/2020/02/25/fatx-reading-and-recovery.html (FATX Structure; Deleting Files)
- https://sourceforge.net/p/xbox-linux/mailman/xbox-linux-devel/thread/00A02311-B82D-11D6-ADE7-003065E1FB16@c64.org/ (original FATX driver author's E5/FF and free-cluster semantics)
- https://www.qemu.org/docs/master/interop/qcow2.html (QCOW2v3 header, normal cluster mappings, refcount tables)

Bounded profile: FATX16,16384-byte clusters, root1, flat ordinary-file directory, FFFF chain terminator. QCOW2v3,65536-byte clusters, no backing file, encryption, snapshots, dirty/corrupt/extended/external features, compatible or autoclear flags. Refcount order4. Unsupported profiles reject rather than guess.

## Integrity proof
A fresh full physical copy was created exclusively and its initial size/SHA matched original before any final writes. Every final write was planned from immutable source with exact prior bytes, target name, guest and physical coordinates. Physical clusters22 and23 are normal allocated nonzero clusters with copied flag and refcount1. All active L1/L2 guest mappings were scanned for physical aliases, and data mappings were disjoint from header/L1/L2/refcount metadata. No QCOW2 metadata changes were allowed.

All root allocation metadata, including unnamed retained entries, was reconciled against every allocated FAT cluster before and after. No unrelated file content was opened. No cycles, crosslinks, orphan chains or allocation leaks remain. A complete chunkwise physical comparison accounts for every differing byte and proves every protected range, retained file byte, root marker, disk header and other partition unchanged. Restoring planned old bytes in memory reproduces original bytes and original SHA exactly. Replaying the deterministic plan in memory reproduces output bytes exactly, without extra full disk copies.

Independent reread used the pre-existing QCOW2/FATX reader, not the new writer's reader. It confirms the three active names absent, while build.id, language.id, global_common.group and front_end_common.group retain exact logical bytes, hashes and directory/chain metadata. This is static verification, not an independent engineering review or runtime evidence.

## Evidence and commands
- write_plan.json: exact source pins, targets/chains, comparisons and170 writes.
- initial_copy_identity.json: pre-mutation clone identity.
- verification.json: full complement/inverse/replay checks, allocation reconciliation and after pins.
- independent_verification.json: separate prior-parser result.
- negative_controls.json and additional_negative_controls.json: stale pin/bytes, wrong partition/target, overlapping/protected writes, unallocated/zero/nonexclusive/compressed/reserved mappings, shared refcount and unsupported header profiles rejected with in-memory mutations only.
- evidence_manifest.json: script/evidence hashes.
- Read-only full verifier: python -B cache_exclusion.py verify
- Independent read-only verifier: python -B independent_readonly_verify.py
- plan/build modes are exclusive-create and refuse existing outputs. Do not rerun build against this folder.

The source and ISO were rehashed stable. Prior runtime clones were not read or written. The clone must remain offline pending independent review. Any emulator run will make this exact output hash historical; preserve this artifact or use a separately authorized runtime copy.
'''
with (O/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
print('Evidence and report created; additional negative tests:',tests)
print('writes',len(p['writes']),'planned bytes',sum(len(bytes.fromhex(w['old'])) for w in p['writes']))
