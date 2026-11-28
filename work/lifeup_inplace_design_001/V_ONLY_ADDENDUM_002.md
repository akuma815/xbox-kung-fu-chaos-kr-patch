# Addendum002: exactly one V-only variant

## Result

**Still does not fit:108 bytes for102 bytes, overflow6.** Stop without installing or extending the owned span. This is the requested one reduced-write test, not an open-ended optimization search.

Correction to the original report's V-only paragraph: leaving U alone does NOT require U to be constant. Not writing U preserves its exact original bit patterns and other writers' U behavior. Source and proposed atlas widths are both128. This is a stronger local equivalence argument than normalizing all four U fields. It does not prove preservation of unknown V behavior.

## Exact assembled change

Retain the61-byte producer and34-byte common-draw wrapper from evidence.json. Replace only the27-byte eight-field writer with this13-byte four-field writer:

    mov [ebx+28h],eax
    mov [ebx+64h],eax
    mov [ebx+3Ch],edx
    mov [ebx+50h],edx
    ret

Hex:89432889436489533c895350c3.

Keystone assembly and independent Capstone whole-span decode agree. Removed bytes: four3-byte U stores plus2-byte XOR EDI, saving14. 61+13+34=108. The producer/dispatcher addresses remain illustrative non-installable size models, not permission to occupy198B90 or198BB0. No code outside [198B03,198B69) is available in this experiment.

The writer changes no GPR or arithmetic flags and performs no x87/SSE operation. Existing caller PUSHAD/POPAD preserves GPRs; producer restores its saved AL, then TESTs it to reproduce the source branch. Common wrapper flags remain dead as previously traced. Stack usage is unchanged from the full-write candidate. U offsets+24,+38,+4C,+60 are outside the write set for every invocation, irrespective of their values. This variant even avoids the original writer's temporary EDI modification.

## Exact V contract and source provenance

Let geometry=[sprite+50]. V order is [+28,+3C,+50,+64].
- Top half:0,0.5,0.5,0; bits00000000,3F000000,3F000000,00000000.
- Bottom half:0.5,1,1,0.5; bits3F000000,3F800000,3F800000,3F000000.
- Other enums/full height:0,1,1,0; bits00000000,3F800000,3F800000,00000000.

These are exact integer stores of representable binary32 values, not an approximation. Source rule byte is read once at producer; zero selects top and nonzero bottom in this size model. Which label occupies each half remains an unadopted art decision. Common draw checks only owner enum and never rereads the rule setting.

Additional source proof in v_only_evidence.json:
- Descriptor defaults387AF/387B2 store0 at descriptor+50/+54;387B5/387B8 store1 at+58/+5C. These are the rectangle(0,0,1,1).
- Feedback constructor calls defaults at131007, changes flags to507 at13100E, and passes that descriptor to387C0 at131027.
- Sprite constructor388BF passes descriptor+50 in ECX to geometry constructor37BD0 at388CB.
- Geometry constructor37C0D copies descriptor+54 to geometry+28;37C28 and37C44 copy descriptor+5C to geometry+3C/+50;37C51 copies descriptor+54 to geometry+64. This proves the inspected initial feedback V is0,1,1,0, not merely conventional UV intuition.
- Established normalized UV API14E50 writes the same field pattern. Descriptor507 excludes scaling bit800 on this path. Selector and inlined producer do not write these V fields. Inspected draw only changes alpha/position before queueing.

The15 field-model cases cover all three modes with five distinct unrelated field patterns, including NaN/sign-bit-like U bit patterns, asserting all non-V slots unchanged. The universal untouched-U conclusion follows from the machine writer having no store to U, not from finite test enumeration. These tests are not CPU emulation or runtime evidence.

## Remaining semantic bounds

Full-height reset is source-equivalent for nonenum3 only while source would retain the initialized full V on this feedback sprite. An unknown V writer might animate, crop, flip or repurpose it. For example, a valid intervening V writer setting(0.25,0.75,0.75,0.25) would be overwritten by the proposed reset; that counterexample is not excluded by the local default/selector/draw proof. It is a hypothetical audit counterexample, not an observed game path.

Similarly, an unknown V writer during enum3 could erase the latched half, and a bypass renderer could draw before reset. The source virtual UV API and geometry initialization/copy paths make those lifetime questions real proof obligations. Preserving U does not close V ownership, aliasing, dynamic flags or render-route coverage. The prior bounded entry audit also remains conditional.

No safe complete in-place variant follows. Both size and writer/entry gates remain open; current011 stays untouched. No denial or uncertain external operation occurred.
