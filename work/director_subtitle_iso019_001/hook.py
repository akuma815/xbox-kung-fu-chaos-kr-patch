"""Build out/default.xbe = ISO017 XBE + director-speech subtitle hook.

Static facts (x017 XBE, verified by disassembly in this folder's xbe_util):
  0xB4B60  director speech request, stdcall(manager, name, a3), RET 0Ch, prologue 83EC30 53 55 (5 bytes),
           name = bare ASCII speech name (stage start: .rdata table; stage end: stack buffer)
  0x16FFE0 HUD subtitle set: EDI=obj, ESI=key, push mode, RET 4 (copies key to obj+14h, mode to +54h)
  string table [[0x38D6E0]+0x68] = {entries*, count}, entries {u32 hash, u16* text} sorted by unsigned hash,
           hash = h*0x81 + (signed char)  (0x1369E0)
  0x16B5D4 call 0x170040 (HUD subtitle update, EAX=obj); obj+0Ch state (0 idle/create, 1 shown, 2 fading), +10h timer
  0xB4E50  EAX=manager -> AL=1 while manager+208h voice is still active (clobbers EAX/ECX/EDX)
  [0x38D9B4] director speech manager, [0x38DA3C] HUD (+230h subtitle obj)
Design:
  * v4: the 4 `call 1A6B50(mgr, req, type)` sites of B48B0/B4A40/B4B60/B4C70 -> stubC: call the original,
    and if it returned nonzero, show the subtitle for name=[req+4] only when it exists as a string-table key
    (own hash + binary search; no 'XXX' placeholder, no leak). stubR also forces the update in replay (state 4).
    Mode argument 2 marks the subtitle as ours (training uses 0; 1 would add sparkles).
  * 16B5D4 -> stubU: while our subtitle is set and the director voice is no longer active,
    clear key and fade out (state 2). Then jump to the original update.
Code lives in an unreferenced RenderWare ident-string span in .rdata (VA 0x2D5390..0x2D558B, flags 6 = executable).
"""
import sys, json, hashlib, struct
sys.dont_write_bytecode = True
from pathlib import Path
from keystone import Ks, KS_ARCH_X86, KS_MODE_32
from xbe_util import Xbe
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIG = ROOT / 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
PLAN = ROOT / 'work/integrated_development_image_017/candidate.expected_writes.json'
XBE_OFF, XBE_LEN = 91541504, 3653632
X17_SHA = '1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
CAVE, CAVE_END = 0x2D5390, 0x2D558C
# v6: second unreferenced RW ident span (basector.c .. bamatlst.c), no dword in the XBE points into it
CAVE2, CAVE2_END = 0x2D3AE8, 0x2D3C48


def ck(c, m):
    if not c: raise ValueError(m)


ASM = r"""
stubC:
    push dword ptr [esp+0x0C]
    push dword ptr [esp+0x0C]
    push dword ptr [esp+0x0C]
    mov  eax, 0x1A6B50
    call eax
    test eax, eax
    jz   c_ret
    pushad
    mov  ebx, dword ptr [esp+0x28]
    test ebx, ebx
    jz   c_pop
    mov  ebx, dword ptr [ebx+4]
    call show
c_pop:
    popad
c_ret:
    ret  0x0C
show:
    test ebx, ebx
    jz   s_done
    mov  ecx, dword ptr [0x38DA3C]
    test ecx, ecx
    jz   s_done
    mov  edi, dword ptr [ecx+0x230]
    test edi, edi
    jz   s_done
    mov  ecx, dword ptr [0x38D6E0]
    test ecx, ecx
    jz   s_done
    mov  ebp, dword ptr [ecx+0x68]
    test ebp, ebp
    jz   s_done
    xor  eax, eax
    xor  ecx, ecx
h_loop:
    movsx edx, byte ptr [ebx+ecx]
    test edx, edx
    jz   h_done
    imul eax, eax, 0x81
    add  eax, edx
    inc  ecx
    cmp  ecx, 0x20
    jae  s_done
    jmp  h_loop
h_done:
    test ecx, ecx
    jz   s_done
    mov  edx, dword ptr [ebp]
    mov  ecx, dword ptr [ebp+4]
    dec  ecx
    js   s_done
    xor  esi, esi
b_loop:
    cmp  esi, ecx
    jg   s_done
    lea  ebp, [esi+ecx]
    shr  ebp, 1
    cmp  eax, dword ptr [edx+ebp*8]
    je   b_found
    jb   b_below
    lea  esi, [ebp+1]
    jmp  b_loop
b_below:
    lea  ecx, [ebp-1]
    jmp  b_loop
b_found:
    mov  ecx, dword ptr [edx+ebp*8+4]
    test ecx, ecx
    jz   s_done
    cmp  word ptr [ecx], 0
    je   s_done
    cmp  dword ptr [edi+0x54], 2
    je   v_skip
    mov  byte ptr [edi+0x36], 0
    cmp  dword ptr [edi+0x54], 0
    jne  v_skip
    xor  ecx, ecx
v_lp:
    mov  al, byte ptr [edi+ecx+0x14]
    mov  byte ptr [edi+ecx+0x36], al
    test al, al
    jz   v_skip
    inc  ecx
    cmp  ecx, 25
    jb   v_lp
    mov  byte ptr [edi+0x36], 0
v_skip:
    mov  esi, ebx
    push 2
    mov  eax, 0x16FFE0
    call eax
    mov  eax, dword ptr [esp+0x20]
    mov  eax, dword ptr [eax]
    mov  dword ptr [edi+0x50], eax
s_done:
    ret
stubU:
    test eax, eax
    jz   u_go
    cmp  dword ptr [eax+0x54], 2
    jne  u_go
    push eax
    push ebx
    mov  edx, dword ptr [eax+0x50]
    mov  ecx, dword ptr [0x38D99C]
    test ecx, ecx
    jz   u_clr
    add  ecx, 0x17BC
    mov  eax, dword ptr [ecx]
u_lp:
    cmp  eax, ecx
    je   u_clr
    mov  ebx, dword ptr [eax+8]
    test ebx, ebx
    jz   u_nx
    cmp  dword ptr [ebx], edx
    je   u_keep
u_nx:
    mov  eax, dword ptr [eax]
    jmp  u_lp
u_clr:
    mov  eax, dword ptr [esp+4]
    mov  dword ptr [eax+0x54], 0
    cmp  byte ptr [eax+0x36], 0
    je   u_empty
    xor  ecx, ecx
w_lp:
    mov  dl, byte ptr [eax+ecx+0x36]
    mov  byte ptr [eax+ecx+0x14], dl
    inc  ecx
    test dl, dl
    jnz  w_lp
    mov  byte ptr [eax+0x36], 0
    jmp  u_fade
u_empty:
    mov  byte ptr [eax+0x14], 0
u_fade:
    cmp  dword ptr [eax+0x0C], 1
    jne  u_keep
    mov  dword ptr [eax+0x0C], 2
    mov  dword ptr [eax+0x10], 0
u_keep:
    pop  ebx
    pop  eax
u_go:
    mov  ecx, 0x170040
    jmp  ecx
stubR:
    test esi, esi
    jz   r_room
    mov  eax, dword ptr [0x38DA58]
    test eax, eax
    jz   r_room
    cmp  dword ptr [eax+0x0C], 4
    jne  r_room
    pushad
    mov  eax, esi
    call stubU
    popad
r_room:
    mov  eax, dword ptr [0x38D8F8]
    test eax, eax
    jz   r_go
    cmp  dword ptr [eax+0xC8], 2
    je   r_go
    cmp  byte ptr [eax+0x105], 0
    je   r_go
    cmp  byte ptr [eax+0x106], 0
    jne  r_go
    ret
r_go:
    mov  ecx, 0x170230
    jmp  ecx
stubT:
    cmp  byte ptr [ebx+0x106], 0
    jne  t_done
    mov  eax, dword ptr [0x38DA3C]
    test eax, eax
    jz   t_done
    push esi
    mov  esi, dword ptr [eax+0x230]
    test esi, esi
    jz   t_skip
    mov  eax, 0x170230
    call eax
    push 1
    push dword ptr [0x38DA10]
    mov  eax, 0x3A420
    call eax
t_skip:
    pop  esi
t_done:
    mov  eax, dword ptr [esp+0x24]
    cmp  eax, dword ptr [0x2CA828]
    ret
"""

# --unlock-all (test builds only): every main-loop frame, clear the lock bytes exactly like the game's own
# master cheat 0x160450 (offsets 0x28..0x8B, 0x8F, 0x90, 0x91, 0xA4 of [0x38D724]) but without its save call.
# Hooked at 0x1A1D2F `mov eax,[0x38DA78]` (main loop, unconditional, right before call 0x183850).
ASM_UNLOCK = r"""
stubL:
    mov  eax, dword ptr [0x38D724]
    test eax, eax
    jz   l_go
    push edi
    push ecx
    lea  edi, [eax+0x28]
    xor  eax, eax
    mov  ecx, 25
    rep stosd
    mov  byte ptr [edi+3], al
    mov  word ptr [edi+4], ax
    mov  byte ptr [edi+0x18], al
    pop  ecx
    pop  edi
l_go:
    mov  eax, dword ptr [0x38DA78]
    ret
"""
UNLOCK = '--unlock-all' in sys.argv
# v6: cave 2 holds stubU (+ stubL); cave 1 the rest. Cave 1 reaches stubU by absolute address.
_i, _j = ASM.index('stubU:'), ASM.index('stubR:')
ASM2 = ASM[_i:_j] + (ASM_UNLOCK if UNLOCK else '')
ASM1 = ASM[:_i] + ASM[_j:]


def assemble_at(src, base):
    ks = Ks(KS_ARCH_X86, KS_MODE_32)
    names = [l.strip()[:-1] for l in src.strip().splitlines() if l.strip().endswith(':') and not l.startswith(' ')]
    # append a label-address table, read it back, then drop it from the emitted code
    enc, _ = ks.asm(src + '\n'.join('.long ' + n for n in names), base)
    full = bytes(enc); code = full[:-4 * len(names)]
    labels = dict(zip(names, struct.unpack('<%dI' % len(names), full[-4 * len(names):])))
    ck(bytes(ks.asm(src, base)[0]) == code, 'label table did not change code')
    return code, labels


def assemble():
    code2, L2 = assemble_at(ASM2, CAVE2)
    ck('stubU' not in ASM1.replace('call stubU', ''), 'only call stubU crosses caves')
    code, L1 = assemble_at(ASM1.replace('call stubU', 'call 0x%X' % L2['stubU']), CAVE)
    return code, code2, {**L1, **L2}


def main():
    # subtitle object key buffer +0x14..+0x53: our key (<=31 chars) +0x14..+0x33, saved mode-0 key (<=25) +0x36..+0x4F, sound id +0x50
    ck(all(len(l['id']) <= 31 for l in json.loads((HERE / 'out/lines.json').read_bytes())), 'key length > 31')
    with open(ORIG, 'rb') as f:
        f.seek(XBE_OFF); x = bytearray(f.read(XBE_LEN))
    plan = json.loads(PLAN.read_bytes())
    for w in plan['writes']:
        if w['writer'] == 'count-loop XBE':
            o = w['offset'] - XBE_OFF; b = bytes.fromhex(w['before_hex']); ck(x[o:o + len(b)] == b, 'pre'); x[o:o + len(b)] = bytes.fromhex(w['after_hex'])
    ck(hashlib.sha256(x).hexdigest() == X17_SHA, '017 XBE')
    xb = Xbe(bytes(x))
    code, code2, L = assemble()
    ck(CAVE + len(code) <= CAVE_END, 'cave overflow %d' % len(code))
    ck(CAVE2 + len(code2) <= CAVE2_END, 'cave2 overflow %d' % len(code2))
    cave2 = xb.read(CAVE2, CAVE2_END - CAVE2)
    ck(cave2.startswith(b'@@(#)$Id: //RenderWare') and cave2.rstrip(b'\x00').endswith(b'bamatlst.c#1 $'), 'cave2 = unreferenced RW ident strings')
    ck(xb.read(CAVE2 - 4, 4) == b'\x00\x00\x00\x00' and xb.read(CAVE2_END, 2) == b'@@', 'cave2 boundaries')
    cave = xb.read(CAVE, CAVE_END - CAVE)
    ck(cave.startswith(b'@@(#)$Id: //RenderWare') and cave.rstrip(b'\0').endswith(b'nodeClipLine.c#1 $'), 'cave = unreferenced RW ident strings')
    ck(xb.read(CAVE_END, 4) != b'\0\0\0\0', 'cave end boundary (next referenced object)')
    # patch sites: verify exact original bytes
    rel = lambda src, dst: struct.pack('<i', dst - (src + 5))
    # v4: every director speech request (B48B0/B4A40/B4B60/B4C70) ends in call 1A6B50(mgr, req, type); req+4 = name
    # v5: + every other direct caller (PlayList STREAM entries 0x181765 = island sto/var payoffs, bat/cha statsc 0xB67E4, ...)
    CALLS = (0xB498A, 0xB4AB5, 0xB4BC0, 0xB4D1A, 0xB67E4, 0xB68C6, 0xB7C98, 0xBBBB3, 0xBC093,
             0x14A097, 0x1541E3, 0x15430A, 0x15515D, 0x1551FA, 0x181765)
    for a in CALLS:
        ck(xb.read(a, 5) == b'\xE8' + rel(a, 0x1A6B50), 'call 1A6B50 at %X' % a)
    ck(xb.read(0x16B5D4, 5) == bytes.fromhex('e8674a0000'), '16B5D4 call')
    xb.write(CAVE, code + b'\x00' * (CAVE_END - CAVE - len(code)))      # zero the rest of the ident span
    xb.write(CAVE2, code2 + b'\x00' * (CAVE2_END - CAVE2 - len(code2)))
    for a in CALLS:
        xb.write(a, b'\xE8' + rel(a, L['stubC']))
    xb.write(0x16B5D4, b'\xE8' + rel(0x16B5D4, L['stubU']))
    # screening room: suppress the HUD-time subtitle draw (viewport is the monitor rect) and redraw full-screen
    ck(xb.read(0x16C2CB, 5) == bytes.fromhex('e8603f0000'), '16C2CB call 170230')
    ck(xb.read(0x12CDD6, 10) == bytes.fromhex('8b4424203b0528a82c00') and xb.read(0x12CDE0, 2) == bytes.fromhex('740f'), '12CDD6 tail')
    xb.write(0x16C2CB, b'\xE8' + rel(0x16C2CB, L['stubR']))
    xb.write(0x12CDD6, b'\xE8' + rel(0x12CDD6, L['stubT']) + b'\x90' * 5)
    if UNLOCK:
        # master cheat body must still be exactly the cleared set we replicate
        ck(xb.read(0x1A1D2F, 10) == bytes.fromhex('a178da3800') + b'\xE8' + rel(0x1A1D34, 0x183850), '1A1D2F main loop')
        ck(xb.read(0x160450, 5) == bytes.fromhex('a124d73800'), '160450 master cheat')
        xb.write(0x1A1D2F, b'\xE8' + rel(0x1A1D2F, L['stubL']))
    # section digests: SHA-1(LE raw size || raw)
    d = xb.d
    for n in ('.text', '.rdata'):
        s = xb.sec(n); dg = hashlib.sha1(struct.pack('<I', s['rsz']) + bytes(d[s['raw']:s['raw'] + s['rsz']])).digest()
        d[s['digest_off']:s['digest_off'] + 20] = dg
    out = bytes(d); ck(len(out) == XBE_LEN, 'size')
    (HERE / 'out/default.xbe').write_bytes(out)
    listing = Xbe(out).dis(CAVE, len(code)) + ['; ---- cave 2'] + Xbe(out).dis(CAVE2, len(code2))
    (HERE / 'out/hook_listing.txt').write_text('\n'.join(listing) + '\n', encoding='utf-8')
    diff = sum(1 for a, b in zip(x, out) if a != b)
    rep = dict(xbe_sha256=hashlib.sha256(out).hexdigest(), base_017_sha256=X17_SHA, code_bytes=len(code), code2_bytes=len(code2),
               labels={k: hex(v) for k, v in L.items()}, patch_sites={**{hex(a): 'call stubC (was call 1A6B50)' for a in CALLS}, '0x16B5D4': 'call stubU', '0x16C2CB': 'call stubR', '0x12CDD6': 'call stubT + 5 nop'},
               changed_bytes_vs_017=diff, digests_recomputed=['.text', '.rdata'], unlock_all=UNLOCK)
    if UNLOCK:
        rep['patch_sites']['0x1A1D2F'] = 'call stubL (unlock-all, test only)'
    (HERE / 'out/hook_report.json').write_text(json.dumps(rep, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(rep, indent=1))
    for a in CALLS + (0x16B5D4, 0x16C2CB, 0x12CDD6) + ((0x1A1D2F,) if UNLOCK else ()):
        print('\n'.join(Xbe(out).dis(a, 5)))


if __name__ == '__main__':
    main()
