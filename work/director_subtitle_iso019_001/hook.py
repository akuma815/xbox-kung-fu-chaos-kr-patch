"""Build out/default.xbe = ISO017 XBE + voice-line subtitle hooks (v7: stacked multi-line subtitles).

Game facts (ISO017 XBE, by disassembly):
  0x1A6B50 sound request stdcall(mgr, req, type) RET 0Ch, name = [req+4]; returns the sound object, [obj] = sound id.
           15 direct callers (director requests B48B0/B4A40/B4B60/B4C70, PlayList STREAM 0x181765, taunts 0xBBBB3/0xBC093, ...)
  [[0x38D99C]+0x17BC] list of active sounds, node+8 -> sound object (same check as 0xB4E50)
  HUD subtitle object [[0x38DA3C]+0x230], 0xA0 bytes:
     +4 text object, +8 sparkle flag, +0Ch state (0 idle/create, 1 shown, 2 fading), +10h timer,
     +14h key buffer (0x40, CLEARED once the text object is created), +54h mode (we use 2), +58h.. sparkles
  0x16FFE0 set(EDI=obj, ESI=key, push mode) RET 4: copies key, mode; state 1 -> 2 (fade)
  0x170040 update(EAX=obj): state 0 + key -> 0x137FD0 text from key (string table lookup), state=1, key[0]=0,
           and plays an 'appear' sound via call 0x1A6940 at 0x1701DE (stdcall, RET 0Ch)
  0x170230 render(ESI=obj); string table [[0x38D6E0]+0x68] = {entries*, count}, entry {u32 hash, u16* text},
           hash = h*0x81 + (signed char), sorted unsigned

v15 (2026-12-01, v1.0 release prep): the HDD cache (utility drive Z:) keeps copies of global_en/loader_en/front_end_en
  .group and is only re-filled when Z:\\build.id differs from the build string (0x174B30: compare 14 bytes with
  0x2F9FA0 '10.14.01.2801', else 0x1D80EB formats Z: and writes the string). Players who ran the English game (or an
  older patch) would keep the cached English groups. The two cache-check references (imm32 at 0x174C00 and 0x174D99)
  now point at our own CACHE_ID string, so the cache is rebuilt once after patching (and after every version bump).
  The original string stays for replay.dat (saved Final Cut) stamps (0x184EB0 / 0x1850DE), so old Final Cuts still load.
v14 (2026-12-01, after 019o test: x1.5 island text OK, but with both slots full a new director line replaced Candy's
  longer, still-playing line while the director's already-finished line stayed): when both slots are full, a slot whose
  sound has already ended (only its minimum hold is left) is replaced first (both ended -> the older one); only when both
  are still playing do priority and age decide (lower-priority newcomer still dropped).
v13 (2026-12-01, after 019n OK; user: island epilogue subtitles too small to read): a composite made only of island
  scene lines (*_sto_*, *_var_*; layout.py lays them out at x1.5) is created with style 38 STYLE_PAYOFF_INTRO_OUTRO
  (SIMPLE x1.5, Wonk turned off in group.py) instead of 4 STYLE_HUD_SUBTITLE.
  * show keeps the line name at header +0x80 and marks each slot island/not at +0x7C/+0x7D.
  * stubX (0x1700F3 call 0x137FD0 in the subtitle update): for our mode-2 object with no instruction line and every
    active slot marked, replace the style argument with 38. Header size 0x84.
v12 (2026-12-01, after 019l test: box top 48 covered the bottom of the title bar; Final Cut playback still showed no line
  and the line only appeared on pause -> during playback the front-end render 0x147D00 does not run, so FO was never updated):
  * FO_TOP 48 -> 53 (019m), 58 (019n: 53 still touched the results title).
  * stubP (0x1A1D34 call 0x183850 = scene render, every frame): after it, with no HUD, update FO once (stubU + fotx).
    stubF / stubT now only flush + render (no update, +0x7C flag unused).
  * stubD (0x1833FD call 0x3A420 inside the scene bucket loop): after the layer-1 drain, with no HUD, render FO on top of
    the 3D scene (Final Cut / replay frames register that drain through 0x15EA80, menus never do).
v11 (2026-12-01, after 019k test: menu subtitle overlapped the results-screen description line; during Final Cut playback
  the line was hidden under the movie and only seen back on the results screen):
  * FO is drawn near the top (box top y = FO_TOP): layout rect is (0,284)-(640,484) at text+0x3C..0x48 (y at +0x40/+0x48),
    box geometry [[obj]+0x50] {x,y,..,w,h} centre (320,384) rewritten by every render. fotx moves a freshly created text
    (rect top still > 200) by dy = FO_TOP + h/2 - 384; fobx moves the box by the same dy after each render.
  * stubT (movie/replay draw 0x12CDD6): with no HUD, flush + render FO on top of the movie. It updates FO only when
    stubF did not run this frame (header +0x7C flag set by stubF, consumed by stubT). Header size 0x80.
v10 (2026-12-01, after 019j OK; user: character bio screen next): menu screens (no HUD) get their own subtitle object.
  * sobj: subtitle object = [[0x38DA3C]+0x230] when a HUD exists, else the front-end object FO (header +0x78),
    created on first use exactly like the HUD does (0x208315(0xA0) + 0x16FE70(obj) stdcall).
  * stubF (0x1A1D58, call 0x147D00 = front-end render inside the frame render 0x1A1CD0): after the menu has drawn,
    if there is no HUD and FO exists: flush 2D list [0x38DA10] layer 1 (FO's box queued last frame -> box under text),
    then stubU(FO) (prune + update 0x170040), then render 0x170230 (text drawn now via 0x137030, box queued).
    Level frames never reach this (HUD present); levels drain layer 1 themselves (0x15EA80 bucket 0x11 type 10).
  * stubS prunes first, so stale front-end slots do not leak into a training instruction composite.
  Header +0x78 = FO pointer, size 0x7C.
v9 (2026-12-01, after 019i test: a training instruction (mode-0 text, no voice) and a voice line overwrote each other):
  the instruction is a third, persistent line of the composite (instruction first, then the voice lines old->new).
  stubS records every mode-0/1 set (text pointer + key + mode); while voice slots exist it rebuilds the composite
  instead of letting 16FFE0 replace it (an empty-text key = the game's 'clear', removes the line).
  The game also clears hints directly (0x7AC00 / 0x7AF71: key[0]=0, state 1->2); 'clr' treats key[0]==0 && state!=1
  as 'nothing (going to be) on screen' and drops the instruction line (checked in show and every frame in stubU).
  When the voice slots empty, a still-valid instruction is restored natively with its own key and mode.
  Header: +8 instruction mode, slots +0x0C/+0x20, +0x34 instruction text*, +0x38 instruction key (0x40), size 0x78.
v8 (2026-12-01, after 019h test): each slot also has a minimum hold time (0.8 s + 0.08 s/char, decayed by the
  game dt [[0x38DA84]+0x38] every frame); a line leaves only when its sound has ended AND its hold has run out.
  Header: slots stride 0x14 {id, text*, prio, seq, hold} at +0x0C/+0x20, saved mode-0 key at +0x34, size 0x54.
v7 design (user request 2026-11-28: overlapping voice lines must stay readable)
  * Two reserved strings.inf keys: kfc_sub_mix (720 '.' = a writable 1440-byte buffer inside the loaded string table)
    and kfc_sub_sep (the newline token). The mix buffer holds the composite UTF-16 text at +0 and our state header
    at +0x500: magic, seq counter, restore-pending flag, 2 slots {sound id, text*, prio, seq}, saved mode-0 key.
  * stubC (all 15 call sites): after the real request, show(name): if name is a string-table key, put the line into a
    free slot (or replace the lower-priority / older one; director 3 > monk 2 > others 1; a lower-priority newcomer is
    dropped), rebuild 'line1 SEP line2' (older first) and swap the subtitle immediately (destroy text object, state 0,
    key = kfc_sub_mix, mode 2) - no fade between compositions.
  * stubU (per-frame, before the HUD update): drop slots whose sound id is no longer active; rebuild+swap if one is
    left; when none is left, restore the saved mode-0 key (training instruction) if it was on screen, else fade out.
  * stubS (0x16FFE0 entry): remember every mode-0 key (training instructions / hints) for that restore.
  * stubSnd (0x1701DE): no 'appear' sound for our subtitles (mode 2).
  * stubR/stubT: screening-room redraw and replay-mode update (unchanged from v4).
  * --unlock-all: stubL main-loop unlock (test builds only).
Code is linked into several unreferenced RenderWare ident-string spans in .rdata (see cave_scan.py).
"""
import sys, json, hashlib, struct, re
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
UNLOCK = '--unlock-all' in sys.argv

# unreferenced RW ident spans (cave_scan.py): (start, end, last ident string)
CAVES = [(0x2D5390, 0x2D558C, b'nodeClipLine.c#1 $'), (0x2D3AE8, 0x2D3C48, b'bamatlst.c#1 $'),
         (0x2D56CA, 0x2D57E8, b'osintf.c#1 $'), (0x2D3E38, 0x2D3F4B, b'nodeWorldSectorInstance.c#1 $'),
         (0x2D4F62, 0x2D503C, b'palquant.c#1 $'), (0x2D50C4, 0x2D5198, b'bacolor.c#1 $'),
         (0x2D5932, 0x2D59D8, b'p2resort.c#1 $'), (0x2D4E78, 0x2D4F18, b'p2stdcls.c#1 $')]   # v13: +2 caves
MIX_KEY, SEP_KEY = 'kfc_sub_mix', 'kfc_sub_sep'
HOFF, MAGIC = 0x500, 0x5343464B
BIG_STYLE = 38   # v13: STYLE_PAYOFF_INTRO_OUTRO index in [[0x38D6E0]+0x6C+4i] (fontstyle loader 0x137B30), SIMPLE x1.5
CACHE_ID = b'10.14.01.K100'   # v15: 13 chars like the original build string; bump per release
FO_TOP = 58.0   # v11: menu subtitle box top (640x480 space); title bars end near y=44


def ck(c, m):
    if not c: raise ValueError(m)


def h129(s):
    h = 0
    for c in s.encode('ascii'):
        h = (h * 129 + (c - 256 if c > 127 else c)) & 0xffffffff
    return h


K = dict(CACHEID=', '.join('0x%02x' % c for c in CACHE_ID + b'\0'), BIG_STYLE=BIG_STYLE, MIXHASH=h129(MIX_KEY), SEPHASH=h129(SEP_KEY), HOFF=HOFF, MAGIC=MAGIC,
         HOLD_BASE=struct.unpack('<I', struct.pack('<f', 0.8))[0], HOLD_PER=struct.unpack('<I', struct.pack('<f', 0.08))[0],
         FO_HALF=struct.unpack('<I', struct.pack('<f', 0.5))[0], FO_DY=struct.unpack('<I', struct.pack('<f', FO_TOP - 384.0))[0],
         MIXKEY=', '.join('0x%02x' % c for c in MIX_KEY.encode() + b'\0'))

# chunks: name -> asm. Cross-chunk references are written @label@ and only used as call/push targets
# (fixed-size encodings), so sizes are identical in both link passes.
CHUNKS = {}
CHUNKS['stubC'] = r"""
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
    call @show@
c_pop:
    popad
c_ret:
    ret  0x0C
"""
CHUNKS['find'] = r"""
find:
    xor  ecx, ecx
    mov  edx, dword ptr [0x38D6E0]
    test edx, edx
    jz   f_ret
    mov  ebp, dword ptr [edx+0x68]
    test ebp, ebp
    jz   f_ret
    mov  edx, dword ptr [ebp]
    mov  ebp, dword ptr [ebp+4]
    dec  ebp
    xor  esi, esi
f_loop:
    cmp  esi, ebp
    jg   f_none
    lea  ecx, [esi+ebp]
    shr  ecx, 1
    cmp  eax, dword ptr [edx+ecx*8]
    je   f_hit
    jb   f_below
    lea  esi, [ecx+1]
    jmp  f_loop
f_below:
    lea  ebp, [ecx-1]
    jmp  f_loop
f_hit:
    mov  ecx, dword ptr [edx+ecx*8+4]
    ret
f_none:
    xor  ecx, ecx
f_ret:
    ret
"""
CHUNKS['hdr'] = r"""
hdr:
    mov  eax, {MIXHASH}
    call @find@
    test ecx, ecx
    jz   h_zero
    lea  eax, [ecx+{HOFF}]
    cmp  dword ptr [eax], {MAGIC}
    je   h_ok
    push edi
    mov  edi, eax
    push eax
    xor  eax, eax
    mov  ecx, 0x21
    rep stosd
    pop  eax
    pop  edi
    mov  dword ptr [eax], {MAGIC}
h_ok:
    ret
h_zero:
    xor  eax, eax
    ret
"""
CHUNKS['rebuild'] = r"""
rebuild:
    mov  ebx, eax
    lea  esi, [ebx+0x0C]
    lea  edx, [ebx+0x20]
    mov  eax, dword ptr [esi+0x0C]
    cmp  eax, dword ptr [edx+0x0C]
    jbe  rb_ord
    xchg esi, edx
rb_ord:
    push dword ptr [edx+4]
    push dword ptr [esi+4]
    push dword ptr [ebx+0x34]
    mov  eax, {SEPHASH}
    call @find@
    mov  esi, ecx
    lea  edi, [ebx-{HOFF}]
    xor  ebp, ebp
    pop  ecx
    call put
    pop  ecx
    call put
    pop  ecx
    call put
    mov  word ptr [edi], 0
    mov  eax, ebp
    ret
put:
    test ecx, ecx
    jz   pt_ret
    test ebp, ebp
    jz   pt_go
    test esi, esi
    jz   pt_go
    push ecx
    mov  ecx, esi
    call app
    pop  ecx
pt_go:
    call app
    inc  ebp
pt_ret:
    ret
app:
    lea  edx, [ebx-2]
a_lp:
    cmp  edi, edx
    jae  a_end
    mov  ax, word ptr [ecx]
    test ax, ax
    jz   a_end
    mov  word ptr [edi], ax
    add  ecx, 2
    add  edi, 2
    jmp  a_lp
a_end:
    ret
hkey:
    xor  eax, eax
    xor  ecx, ecx
hk_lp:
    movsx edx, byte ptr [ebx+ecx]
    test edx, edx
    jz   hk_end
    imul eax, eax, 0x81
    add  eax, edx
    inc  ecx
    cmp  ecx, 0x40
    jb   hk_lp
    xor  ecx, ecx
hk_end:
    ret
clr:
    xor  ecx, ecx
    cmp  byte ptr [edi+0x14], 0
    jne  cl_ret
    cmp  dword ptr [edi+0x0C], 1
    je   cl_ret
    mov  dword ptr [eax+0x34], 0
    inc  ecx
cl_ret:
    ret
"""
CHUNKS['prune'] = r"""
active:
    mov  ecx, dword ptr [0x38D99C]
    test ecx, ecx
    jz   ac_no
    add  ecx, 0x17BC
    mov  eax, dword ptr [ecx]
ac_lp:
    cmp  eax, ecx
    je   ac_no
    push eax
    mov  eax, dword ptr [eax+8]
    test eax, eax
    jz   ac_nx
    cmp  dword ptr [eax], edx
    je   ac_yes
ac_nx:
    pop  eax
    mov  eax, dword ptr [eax]
    jmp  ac_lp
ac_yes:
    pop  eax
    mov  eax, 1
    ret
ac_no:
    xor  eax, eax
    ret
prune:
    push edi
    xor  edi, edi
    push 0x0C
pr_lp:
    mov  eax, dword ptr [esp]
    lea  eax, [ebx+eax]
    cmp  dword ptr [eax+4], 0
    je   pr_nx
    cmp  dword ptr [eax+0x10], 0
    jg   pr_nx
    mov  edx, dword ptr [eax]
    push eax
    call active
    test eax, eax
    pop  eax
    jnz  pr_nx
    mov  dword ptr [eax+4], 0
    inc  edi
pr_nx:
    add  dword ptr [esp], 0x14
    cmp  dword ptr [esp], 0x34
    jb   pr_lp
    add  esp, 4
    mov  eax, edi
    pop  edi
    ret
"""
CHUNKS['swap'] = r"""
swap:
    mov  eax, dword ptr [edi+4]
    test eax, eax
    jz   sw_nt
    push eax
    mov  ecx, 0x136DF0
    call ecx
    mov  ecx, 0x208310
    call ecx
    add  esp, 4
    mov  dword ptr [edi+4], 0
sw_nt:
    xor  eax, eax
    mov  dword ptr [edi+0x0C], eax
    mov  dword ptr [edi+0x10], eax
    mov  byte ptr [edi+8], al
    xor  ecx, ecx
sw_cp:
    mov  al, byte ptr [esi+ecx]
    mov  byte ptr [edi+ecx+0x14], al
    inc  ecx
    test al, al
    jz   sw_done
    cmp  ecx, 0x3F
    jb   sw_cp
    mov  byte ptr [edi+0x53], 0
sw_done:
    mov  dword ptr [edi+0x54], ebp
    ret
mixshow:
    push esi
    push ebp
    lea  esi, [mixkey]
    mov  ebp, 2
    call swap
    pop  ebp
    pop  esi
    ret
mixkey:
    .byte {MIXKEY}
"""
CHUNKS['show'] = r"""
show:
    test ebx, ebx
    jz   s_done
    call @hkey@
    test ecx, ecx
    jz   s_done
    call @find@
    test ecx, ecx
    jz   s_done
    cmp  word ptr [ecx], 0
    je   s_done
    push ecx
    call @hdr@
    pop  ebp
    test eax, eax
    jz   s_done
    mov  esi, eax
    call @sobj@
    test edi, edi
    jz   s_done
    push ebx
    mov  ebx, esi
    call @prune@
    pop  ebx
    mov  edx, 1
    cmp  byte ptr [ebx], 0x61
    jne  p_mon
    cmp  byte ptr [ebx+1], 0x6E
    jne  p_mon
    cmp  byte ptr [ebx+2], 0x67
    jne  p_mon
    mov  edx, 3
    jmp  p_done
p_mon:
    cmp  byte ptr [ebx], 0x6D
    jne  p_done
    cmp  byte ptr [ebx+1], 0x6F
    jne  p_done
    mov  edx, 2
p_done:
    mov  dword ptr [esi+0x80], ebx
    lea  ecx, [esi+0x0C]
    cmp  dword ptr [ecx+4], 0
    je   c_have
    lea  ecx, [esi+0x20]
    cmp  dword ptr [ecx+4], 0
    je   c_have
    push edx
    mov  edx, dword ptr [esi+0x0C]
    call @active@
    mov  ebx, eax
    mov  edx, dword ptr [esi+0x20]
    call @active@
    pop  edx
    test ebx, ebx
    jnz  c_live0
    test eax, eax
    jz   c_ended
    lea  ecx, [esi+0x0C]
    jmp  c_have
c_live0:
    test eax, eax
    jnz  c_prio
    lea  ecx, [esi+0x20]
    jmp  c_have
c_ended:
    lea  ecx, [esi+0x0C]
    mov  ebx, dword ptr [esi+0x2C]
    cmp  ebx, dword ptr [esi+0x18]
    jae  c_have
    lea  ecx, [esi+0x20]
    jmp  c_have
c_prio:
    lea  ecx, [esi+0x0C]
    mov  ebx, dword ptr [esi+0x28]
    cmp  ebx, dword ptr [esi+0x14]
    jb   c_pick1
    ja   c_chk
    mov  ebx, dword ptr [esi+0x2C]
    cmp  ebx, dword ptr [esi+0x18]
    jae  c_chk
c_pick1:
    lea  ecx, [esi+0x20]
c_chk:
    cmp  edx, dword ptr [ecx+8]
    jb   s_done
c_have:
    mov  eax, dword ptr [esp+0x20]
    mov  eax, dword ptr [eax]
    mov  dword ptr [ecx], eax
    mov  dword ptr [ecx+4], ebp
    mov  dword ptr [ecx+8], edx
    inc  dword ptr [esi+4]
    mov  eax, dword ptr [esi+4]
    mov  dword ptr [ecx+0x0C], eax
    mov  ebx, dword ptr [esi+0x80]
    xor  eax, eax
    cmp  byte ptr [ebx+7], 0x5F
    jne  fl_set
    cmp  dword ptr [ebx+3], 0x6F74735F
    je   fl_one
    cmp  dword ptr [ebx+3], 0x7261765F
    jne  fl_set
fl_one:
    inc  eax
fl_set:
    lea  edx, [esi+0x20]
    cmp  ecx, edx
    jne  fl_s0
    mov  byte ptr [esi+0x7D], al
    jmp  fl_done
fl_s0:
    mov  byte ptr [esi+0x7C], al
fl_done:
    xor  eax, eax
hl_lp:
    cmp  word ptr [ebp+eax*2], 0
    je   hl_end
    inc  eax
    cmp  eax, 0x200
    jb   hl_lp
hl_end:
    push eax
    fild dword ptr [esp]
    fmul dword ptr [hold_per]
    fadd dword ptr [hold_base]
    fstp dword ptr [ecx+0x10]
    pop  eax
    mov  eax, esi
    call @clr@
    push edi
    mov  eax, esi
    call @rebuild@
    pop  edi
    call @mixshow@
s_done:
    ret
hold_per:
    .long {HOLD_PER}
hold_base:
    .long {HOLD_BASE}
"""
CHUNKS['stubU'] = r"""
stubU:
    test eax, eax
    jz   u_go
    pushad
    mov  edi, eax
    call @hdr@
    test eax, eax
    jz   u_out
    mov  ebx, eax
    mov  eax, dword ptr [0x38DA84]
    test eax, eax
    jz   u_mode
    fld  dword ptr [eax+0x38]
    cmp  dword ptr [ebx+0x10], 0
    je   u_d1
    fld  dword ptr [ebx+0x1C]
    fsub st(0), st(1)
    fstp dword ptr [ebx+0x1C]
u_d1:
    cmp  dword ptr [ebx+0x24], 0
    je   u_d2
    fld  dword ptr [ebx+0x30]
    fsub st(0), st(1)
    fstp dword ptr [ebx+0x30]
u_d2:
    fstp st(0)
u_mode:
    mov  eax, ebx
    call @clr@
    cmp  dword ptr [edi+0x54], 2
    jne  u_out
    push ecx
    call @prune@
    pop  ecx
    or   eax, ecx
    mov  ebp, eax
    mov  eax, dword ptr [ebx+0x10]
    or   eax, dword ptr [ebx+0x24]
    jz   u_empty
    test ebp, ebp
    jz   u_out
    mov  eax, ebx
    push edi
    call @rebuild@
    pop  edi
    call @mixshow@
    jmp  u_out
u_empty:
    cmp  dword ptr [ebx+0x34], 0
    je   u_fade
    lea  esi, [ebx+0x38]
    cmp  byte ptr [esi], 0
    je   u_fade
    mov  ebp, dword ptr [ebx+8]
    call @swap@
    jmp  u_out
u_fade:
    mov  byte ptr [edi+0x14], 0
    mov  dword ptr [edi+0x54], 0
    cmp  dword ptr [edi+0x0C], 1
    jne  u_out
    mov  dword ptr [edi+0x0C], 2
    mov  dword ptr [edi+0x10], 0
u_out:
    popad
u_go:
    push 0x170040
    ret
"""
CHUNKS['stubS'] = r"""
stubS:
    cmp  dword ptr [esp+4], 1
    ja   ss_orig
    test esi, esi
    jz   ss_orig
    pushad
    call @hdr@
    test eax, eax
    jz   ss_pop
    mov  ebx, eax
    mov  eax, dword ptr [esp+0x24]
    mov  dword ptr [ebx+8], eax
    mov  esi, dword ptr [esp+4]
    xor  ecx, ecx
ss_cp:
    mov  dl, byte ptr [esi+ecx]
    mov  byte ptr [ebx+ecx+0x38], dl
    test dl, dl
    jz   ss_hash
    inc  ecx
    cmp  ecx, 0x3F
    jb   ss_cp
    mov  byte ptr [ebx+0x38], 0
ss_hash:
    push ebx
    lea  ebx, [ebx+0x38]
    call @hkey@
    pop  ebx
    test ecx, ecx
    jz   ss_set
    call @find@
    test ecx, ecx
    jz   ss_set
    cmp  word ptr [ecx], 0
    jne  ss_set
    xor  ecx, ecx
ss_set:
    mov  dword ptr [ebx+0x34], ecx
    call @prune@
    mov  eax, dword ptr [ebx+0x10]
    or   eax, dword ptr [ebx+0x24]
    jz   ss_pop
    mov  eax, ebx
    call @rebuild@
    mov  edi, dword ptr [esp]
    call @mixshow@
    popad
    ret  4
ss_pop:
    popad
ss_orig:
    push ecx
    mov  ecx, dword ptr [0x38D6E0]
    push 0x16FFE7
    ret
stubSnd:
    cmp  dword ptr [edi+0x54], 2
    jne  sn_go
    xor  eax, eax
    ret  0x0C
sn_go:
    push 0x1A6940
    ret
"""
CHUNKS['sobj'] = r"""
sobj:
    mov  edi, dword ptr [0x38DA3C]
    test edi, edi
    jz   so_fe
    mov  edi, dword ptr [edi+0x230]
    ret
so_fe:
    mov  edi, dword ptr [esi+0x78]
    test edi, edi
    jnz  so_ret
    push 0xA0
    mov  eax, 0x208315
    call eax
    add  esp, 4
    test eax, eax
    jz   so_ret
    push eax
    mov  eax, 0x16FE70
    call eax
    mov  edi, eax
    mov  dword ptr [esi+0x78], eax
so_ret:
    ret
"""
CHUNKS['stubF'] = r"""
stubF:
    push dword ptr [esp+4]
    mov  eax, 0x147D00
    call eax
    pushad
    cmp  dword ptr [0x38DA3C], 0
    jne  fe_out
    cmp  dword ptr [0x38DA84], 0
    je   fe_out
    mov  eax, dword ptr [0x38DA10]
    test eax, eax
    jz   fe_out
    call @hdr@
    test eax, eax
    jz   fe_out
    mov  esi, dword ptr [eax+0x78]
    test esi, esi
    jz   fe_out
    push 1
    push dword ptr [0x38DA10]
    mov  eax, 0x3A420
    call eax
    mov  eax, 0x170230
    call eax
    call @fobx@
fe_out:
    popad
    ret  4
"""
CHUNKS['stubR'] = r"""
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
    call @stubU@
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
    push 0x170230
    ret
"""
CHUNKS['stubT'] = r"""
stubT:
    cmp  byte ptr [ebx+0x106], 0
    jne  t_done
    mov  eax, dword ptr [0x38DA3C]
    test eax, eax
    jz   t_fe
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
    jmp  t_done
t_fe:
    pushad
    cmp  dword ptr [0x38DA10], 0
    je   t_fpop
    cmp  dword ptr [0x38DA84], 0
    je   t_fpop
    call @hdr@
    test eax, eax
    jz   t_fpop
    mov  esi, dword ptr [eax+0x78]
    test esi, esi
    jz   t_fpop
    push 1
    push dword ptr [0x38DA10]
    mov  eax, 0x3A420
    call eax
    mov  eax, 0x170230
    call eax
    call @fobx@
t_fpop:
    popad
t_done:
    mov  eax, dword ptr [esp+0x24]
    cmp  eax, dword ptr [0x2CA828]
    ret
"""
CHUNKS['stubX'] = r"""
stubX:
    cmp  dword ptr [edi+0x54], 2
    jne  x_go
    pushad
    call @hdr@
    test eax, eax
    jz   x_pop
    cmp  dword ptr [eax+0x34], 0
    jne  x_pop
    mov  ecx, dword ptr [eax+0x10]
    or   ecx, dword ptr [eax+0x24]
    jz   x_pop
    cmp  dword ptr [eax+0x10], 0
    je   x_s1
    cmp  byte ptr [eax+0x7C], 0
    je   x_pop
x_s1:
    cmp  dword ptr [eax+0x24], 0
    je   x_big
    cmp  byte ptr [eax+0x7D], 0
    je   x_pop
x_big:
    mov  dword ptr [esp+0x24], {BIG_STYLE}
x_pop:
    popad
x_go:
    push 0x137FD0
    ret
"""
CHUNKS['bid'] = r"""
cacheid:
    .byte {CACHEID}
"""
CHUNKS['stubP'] = r"""
stubP:
    call 0x183850
    pushad
    cmp  dword ptr [0x38DA3C], 0
    jne  p_out
    cmp  dword ptr [0x38DA84], 0
    je   p_out
    call @hdr@
    test eax, eax
    jz   p_out
    mov  esi, dword ptr [eax+0x78]
    test esi, esi
    jz   p_out
    mov  eax, esi
    call @stubU@
    call @fotx@
p_out:
    popad
    ret
"""
CHUNKS['stubD'] = r"""
stubD:
    push dword ptr [esp+8]
    push dword ptr [esp+8]
    mov  eax, 0x3A420
    call eax
    cmp  dword ptr [esp+8], 1
    jne  d_ret
    pushad
    cmp  dword ptr [0x38DA3C], 0
    jne  d_pop
    call @hdr@
    test eax, eax
    jz   d_pop
    mov  esi, dword ptr [eax+0x78]
    test esi, esi
    jz   d_pop
    mov  eax, 0x170230
    call eax
    call @fobx@
d_pop:
    popad
d_ret:
    ret  8
"""
CHUNKS['fopos'] = r"""
fotx:
    mov  eax, dword ptr [esi+4]
    test eax, eax
    jz   ft_ret
    cmp  dword ptr [eax+0x40], 0x43480000
    jl   ft_ret
    call fody
    fld  dword ptr [eax+0x40]
    fadd st(0), st(1)
    fstp dword ptr [eax+0x40]
    fld  dword ptr [eax+0x48]
    fadd st(0), st(1)
    fstp dword ptr [eax+0x48]
    fstp st(0)
ft_ret:
    ret
fobx:
    cmp  dword ptr [esi+4], 0
    je   fb_ret
    call fody
    fadd dword ptr [ecx+4]
    fstp dword ptr [ecx+4]
fb_ret:
    ret
fody:
    mov  ecx, dword ptr [esi]
    mov  ecx, dword ptr [ecx+0x50]
    fld  dword ptr [ecx+0x14]
    fmul dword ptr [fo_half]
    fadd dword ptr [fo_top]
    ret
fo_half:
    .long {FO_HALF}
fo_top:
    .long {FO_DY}
"""
if UNLOCK:
    # every main-loop frame clear the lock bytes exactly like master cheat 0x160450 (no save call)
    CHUNKS['stubL'] = r"""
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


def labels_of(src):
    return [l.strip()[:-1] for l in src.strip().splitlines() if l.strip().endswith(':') and not l.startswith(' ')]


def asm_at(src, base):
    ks = Ks(KS_ARCH_X86, KS_MODE_32)
    names = labels_of(src)
    enc, _ = ks.asm(src + '\n'.join('.long ' + n for n in names), base)
    full = bytes(enc); code = full[:-4 * len(names)]
    lab = dict(zip(names, struct.unpack('<%dI' % len(names), full[-4 * len(names):])))
    ck(bytes(ks.asm(src, base)[0]) == code, 'label table changed code')
    return code, lab


def link():
    srcs = {n: s.format(**K) if '{' in s else s for n, s in CHUNKS.items()}
    allnames = [x for s in srcs.values() for x in labels_of(s)]
    ck(len(allnames) == len(set(allnames)), 'duplicate labels')
    ext = lambda s, L: re.sub(r'@(\w+)@', lambda m: '0x%X' % L[m.group(1)], s)
    # pass 1: sizes with dummy external addresses (call/push imm32 are fixed size)
    dummy = {n: CAVES[0][0] for n in allnames}
    size = {n: len(asm_at(ext(s, dummy), CAVES[0][0])[0]) for n, s in srcs.items()}
    # first-fit placement, biggest chunk first
    free = [[a, b] for a, b, _ in CAVES]; place = {}
    for n in sorted(srcs, key=lambda n: -size[n]):
        for c in free:
            if c[1] - c[0] >= size[n]:
                place[n] = c[0]; c[0] += size[n]; break
        else:
            raise ValueError('no cave for %s (%d bytes)' % (n, size[n]))
    # pass 2: labels at final addresses, then real externals
    L = {}
    for n, s in srcs.items():
        L.update(asm_at(ext(s, dummy), place[n])[1])
    out = {}
    for n, s in srcs.items():
        code, lab = asm_at(ext(s, L), place[n])
        ck(len(code) == size[n] and all(L[k] == v for k, v in lab.items()), 'link pass mismatch ' + n)
        out[n] = (place[n], code)
    return out, L


def main():
    ck(all(len(l['id']) <= 31 for l in json.loads((HERE / 'out/lines.json').read_bytes())), 'key length > 31')
    with open(ORIG, 'rb') as f:
        f.seek(XBE_OFF); x = bytearray(f.read(XBE_LEN))
    for w in json.loads(PLAN.read_bytes())['writes']:
        if w['writer'] == 'count-loop XBE':
            o = w['offset'] - XBE_OFF; b = bytes.fromhex(w['before_hex']); ck(x[o:o + len(b)] == b, 'pre'); x[o:o + len(b)] = bytes.fromhex(w['after_hex'])
    ck(hashlib.sha256(x).hexdigest() == X17_SHA, '017 XBE')
    xb = Xbe(bytes(x))
    for a, b, tail in CAVES:
        c = xb.read(a, b - a)
        ck(c.startswith(b'@@(#)$Id: //RenderWare') and c.rstrip(b'\0').endswith(tail), 'cave content %X' % a)
    chunks, L = link()
    rel = lambda src, dst: struct.pack('<i', dst - (src + 5))
    CALLS = (0xB498A, 0xB4AB5, 0xB4BC0, 0xB4D1A, 0xB67E4, 0xB68C6, 0xB7C98, 0xBBBB3, 0xBC093,
             0x14A097, 0x1541E3, 0x15430A, 0x15515D, 0x1551FA, 0x181765)
    for a in CALLS:
        ck(xb.read(a, 5) == b'\xE8' + rel(a, 0x1A6B50), 'call 1A6B50 at %X' % a)
    ck(xb.read(0x16B5D4, 5) == bytes.fromhex('e8674a0000'), '16B5D4 call')
    ck(xb.read(0x16C2CB, 5) == bytes.fromhex('e8603f0000'), '16C2CB call 170230')
    ck(xb.read(0x12CDD6, 10) == bytes.fromhex('8b4424203b0528a82c00') and xb.read(0x12CDE0, 2) == bytes.fromhex('740f'), '12CDD6 tail')
    ck(xb.read(0x16FFE0, 7) == bytes.fromhex('518b0de0d63800'), '16FFE0 prologue')
    ck(xb.read(0x1701DE, 5) == b'\xE8' + rel(0x1701DE, 0x1A6940), '1701DE appear sound')
    ck(xb.read(0x1A1D51, 12) == bytes.fromhex('8b15a4d7380052') + b'\xE8' + rel(0x1A1D58, 0x147D00), '1A1D58 front-end render call')
    ck(xb.read(0x147EE8, 4) == bytes.fromhex('5dc20400'), '147D00 ret 4')
    ck(xb.read(0x1A1D34, 5) == b'\xE8' + rel(0x1A1D34, 0x183850) and xb.read(0x183E2E, 1) == b'\xC3', '1A1D34 scene render call')
    ck(xb.read(0x1833FD, 5) == b'\xE8' + rel(0x1833FD, 0x3A420), '1833FD layer drain call')
    ck(xb.read(0x1700ED, 11) == bytes.fromhex('6a046a048bcd') + b'\xE8' + rel(0x1700F3, 0x137FD0), '1700F3 subtitle text create')
    ck(xb.read(0x174BFF, 5) == bytes.fromhex('bfa09f2f00') and xb.read(0x174D98, 5) == bytes.fromhex('68a09f2f00')
       and xb.read(0x174C0B, 5) == bytes.fromhex('b90e000000') and xb.read(0x174D96, 2) == bytes.fromhex('6a0d')
       and xb.read(0x2F9FA0, 14) == b'10.14.01.2801\0' and len(CACHE_ID) == 13, 'cache build.id check')
    for a, b, _ in CAVES:                       # zero the whole ident spans, then place code
        xb.write(a, b'\0' * (b - a))
    for n, (a, code) in chunks.items():
        xb.write(a, code)
    for a in CALLS:
        xb.write(a, b'\xE8' + rel(a, L['stubC']))
    xb.write(0x16B5D4, b'\xE8' + rel(0x16B5D4, L['stubU']))
    xb.write(0x16C2CB, b'\xE8' + rel(0x16C2CB, L['stubR']))
    xb.write(0x12CDD6, b'\xE8' + rel(0x12CDD6, L['stubT']) + b'\x90' * 5)
    xb.write(0x16FFE0, b'\xE9' + rel(0x16FFE0, L['stubS']) + b'\x90' * 2)
    xb.write(0x1701DE, b'\xE8' + rel(0x1701DE, L['stubSnd']))
    xb.write(0x1A1D58, b'\xE8' + rel(0x1A1D58, L['stubF']))
    xb.write(0x1833FD, b'\xE8' + rel(0x1833FD, L['stubD']))
    xb.write(0x1700F3, b'\xE8' + rel(0x1700F3, L['stubX']))
    xb.write(0x174C00, struct.pack('<I', L['cacheid']))     # mov edi, cacheid  (repe cmpsb 14 bytes vs Z:\build.id)
    xb.write(0x174D99, struct.pack('<I', L['cacheid']))     # push cacheid      (write 13 bytes to Z:\build.id)
    sites = {**{hex(a): 'call stubC (was call 1A6B50)' for a in CALLS}, '0x16b5d4': 'call stubU', '0x16c2cb': 'call stubR',
             '0x12cdd6': 'call stubT + 5 nop', '0x16ffe0': 'jmp stubS + 2 nop', '0x1701de': 'call stubSnd', '0x1a1d58': 'call stubF (front-end subtitle object)',
             '0x1a1d34': 'call stubP (front-end object update)', '0x1833fd': 'call stubD (front-end object over 3D)',
             '0x1700f3': 'call stubX (island style x1.5)', '0x174c00': 'imm32 -> cacheid', '0x174d99': 'imm32 -> cacheid'}
    if UNLOCK:
        ck(xb.read(0x1A1D2F, 10) == bytes.fromhex('a178da3800') + b'\xE8' + rel(0x1A1D34, 0x183850), '1A1D2F main loop')
        ck(xb.read(0x160450, 5) == bytes.fromhex('a124d73800'), '160450 master cheat')
        xb.write(0x1A1D2F, b'\xE8' + rel(0x1A1D2F, L['stubL']))
        sites['0x1a1d2f'] = 'call stubL (unlock-all, test only)'
    xb.write(0x1A1D34, b'\xE8' + rel(0x1A1D34, L['stubP']))   # after the unlock check (it reads 0x1A1D2F..0x1A1D38)
    d = xb.d
    for n in ('.text', '.rdata'):
        s = xb.sec(n); dg = hashlib.sha1(struct.pack('<I', s['rsz']) + bytes(d[s['raw']:s['raw'] + s['rsz']])).digest()
        d[s['digest_off']:s['digest_off'] + 20] = dg
    out = bytes(d); ck(len(out) == XBE_LEN, 'size')
    (HERE / 'out/default.xbe').write_bytes(out)
    xo = Xbe(out); listing = []
    for n, (a, code) in sorted(chunks.items(), key=lambda kv: kv[1][0]):
        listing += ['; ---- %s @ %X (%d bytes)' % (n, a, len(code))] + xo.dis(a, len(code))
    (HERE / 'out/hook_listing.txt').write_text('\n'.join(listing) + '\n', encoding='utf-8')
    rep = dict(version=15, cache_id=CACHE_ID.decode(), xbe_sha256=hashlib.sha256(out).hexdigest(), base_017_sha256=X17_SHA,
               chunks={n: dict(at=hex(a), bytes=len(c)) for n, (a, c) in chunks.items()},
               code_bytes=sum(len(c) for _, c in chunks.values()), mix_key=MIX_KEY, sep_key=SEP_KEY,
               mix_hash=hex(K['MIXHASH']), sep_hash=hex(K['SEPHASH']), header_offset=hex(HOFF),
               labels={k: hex(v) for k, v in L.items()}, patch_sites=sites,
               changed_bytes_vs_017=sum(1 for a, b in zip(x, out) if a != b), unlock_all=UNLOCK)
    (HERE / 'out/hook_report.json').write_text(json.dumps(rep, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({k: rep[k] for k in ('xbe_sha256', 'chunks', 'code_bytes', 'mix_hash', 'sep_hash')}, indent=1))


if __name__ == '__main__':
    main()
