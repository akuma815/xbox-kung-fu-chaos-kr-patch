"""Additional source-only header/reference checks; no product writes."""
from pathlib import Path
import hashlib
import json
import struct
import sys
import capstone
import keystone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'


def main():
    check = '--check' in sys.argv
    out = HERE/'additional_checks.json'
    if out.exists() and not check:
        raise FileExistsError('Use --check to preserve existing evidence')
    p = ROOT/'extracted/disc/default.xbe'
    b = p.read_bytes()
    assert hashlib.sha256(b).hexdigest() == SHA
    base = struct.unpack_from('<I', b, 0x104)[0]
    n,t = struct.unpack_from('<II', b, 0x11c)
    digest_checks, raw_hints = [], []
    for i in range(n):
        h = t-base+i*56
        flags,va,vs,off,size = struct.unpack_from('<5I',b,h)
        raw = b[off:off+size]
        digest = hashlib.sha1(struct.pack('<I',size)+raw).digest()
        assert digest == b[h+36:h+56]
        digest_checks.append(dict(section_index=i,header_digest_file_offset=h+36,
                                  algorithm='SHA1(little_endian_uint32(raw_size) + raw_section_bytes)',
                                  expected_digest=digest.hex(),verified=True))
        if not flags & 4:
            continue
        for j in range(len(raw)-6):
            a = va+j
            if raw[j] in (0xe8,0xe9):
                target = a+5+struct.unpack_from('<i',raw,j+1)[0]
            elif raw[j] == 15 and 0x80 <= raw[j+1] <= 0x8f:
                target = a+6+struct.unpack_from('<i',raw,j+2)[0]
            elif raw[j] == 0xeb or 0x70 <= raw[j] <= 0x7f:
                target = a+2+struct.unpack_from('<b',raw,j+1)[0]
            else:
                continue
            if 0x15aeaf <= target < 0x15af72 and not 0x15aeaf <= a < 0x15af72:
                raw_hints.append(dict(candidate_va=hex(a),candidate_target=hex(target)))
    assert raw_hints == [dict(candidate_va='0x15aea2',candidate_target='0x15aeef'),
                         dict(candidate_va='0x15af74',candidate_target='0x15af03'),
                         dict(candidate_va='0x15afd2',candidate_target='0x15af5f')]
    m = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    evidence = []
    for name,a,z in [('raw_absolute_hint_is_rel32',0x6aa39,0x6aa50),
                     ('raw_branch_hint_is_immediate',0x15ae9c,0x15aea4),
                     ('raw_branch_hint_is_modrm',0x15af72,0x15af78),
                     ('raw_branch_hint_is_modrm_2',0x15afd0,0x15afd7),
                     ('text_constructor_ret16',0x136dd9,0x136de7)]:
        # All selected windows are in .text, whose VA-file delta is 0x10000.
        raw=b[a-0x10000:z-0x10000]
        ins=list(m.disasm(raw,a))
        assert sum(i.size for i in ins)==len(raw)
        evidence.append(dict(id=name,start=hex(a),end_exclusive=hex(z),bytes_hex=raw.hex(),
            instructions=[dict(va=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
    result=dict(scope='Additional source-only checks, not a global CFG proof or product validation',
        original_sha256=SHA,section_digest_checks=digest_checks,
        text_section_digest_offset=hex(digest_checks[0]['header_digest_file_offset']),
        raw_branch_probe=dict(scope='Every byte start with sufficient operand bytes in sections marked executable',
            external_hints=raw_hints,
            resolution='All three candidates start inside known non-branch instructions, not on decoded instruction boundaries.',
            limit='Uninterpreted code, indirect jumps, dynamically formed pointers and runtime writes remain outside this heuristic proof.'),
        absolute_hint_resolution='Raw 0x0015AEF0 at file 0x5AA4C is the rel32 operand of CALL at VA 0x6AA4B to 0x1C5940, not an absolute pointer into the recognizer.',
        evidence=evidence,versions=dict(capstone=capstone.__version__,keystone=keystone.__version__),
        analysis_sources={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in
                          (HERE/'analyze.py',HERE/'matcher_proposal.asm',Path(__file__))},
        product_warning='A code change also changes the .text section digest and invalidates the existing signed-header relationship. Acceptance by the intended loader must be established; no security/settings change is proposed or performed.',
        original_unchanged=True,product_candidate_created=False)
    assert p.read_bytes()==b
    blob=(json.dumps(result,indent=2)+'\n').encode('utf8')
    if check:
        assert out.read_bytes()==blob
    else:
        with out.open('xb') as f:
            f.write(blob)
    print(json.dumps(dict(result='verified' if check else 'created',section_digest_checks=n,
        external_raw_hints_resolved=len(raw_hints),source_unchanged=True)))


if __name__=='__main__':
    main()
