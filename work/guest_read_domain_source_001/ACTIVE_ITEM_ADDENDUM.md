# Active-item provenance addendum

File-only follow-up. No live operations or prior report edits. active_item_evidence.json contains two fresh disassemblies from the exact selected actual017 XBE slice, rehashed against 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Individual instruction-range hashes are retained.

## Active job, group, descriptor

After the exact reader caller guards and preserved EBP/EBX are established, the unchanged game's active dispatcher provides practical ordinary-object provenance for THIS item, not arbitrary table enumeration:

- 0x175118 starts EBP=0x3824C0; 0x175245 advances by0x54. Check nonnegative, aligned EBP delta and checked arithmetic. A live count comparison can be a semantic consistency guard, but need not be elevated to an allocation oracle.
- 0x175188 loads group DWORD[EBP]. 0x1751B4 loads signed WORD[EBP+0xC]. Read exactly4 and2 bytes. Require group nonzero and index>=0.
- 0x1751B8 compares index to DWORD[group+0x220]. 0x1751D0 loads descriptor-base DWORD[group+0x224]. Read exactly4+4 bytes; require index<count, nonzero base, checked base+index*0x1C equals preserved EBX. Do not enumerate groups/descriptors. The live index remains current until increment0x175217 after the group-loader return.
- Dispatcher reads and clears descriptor+0x10 at0x1751E3/0x1751FE before CALL0x1947A0 at0x175205. Group loader itself accesses descriptor+0x14 at0x1947A6 and +0xC at0x1947BC. This supports reading the active descriptor's explicitly known fields within its0x1C stride, under the exact caller chain. Hash/type/sector/length guard offsets retain the independently source-bound schema; this report does not invent new layouts. +0x10 at dictionary return0x1947E9 is not yet published; use EAX until store0x1947EF occurs.

These source-executed accesses and still-active call chain justify tiny active-object reads in the known unchanged-game model. They are not a captured memory map, a general corruption-proof guarantee, guest-thread identity, or proof of arbitrary object lifetime. Unexpected values reject the candidate before following further pointers. Optional per-page mapping remains a separate fallback, not a mandatory new qRcmd prerequisite.

## Job filename: concrete base and small extent

New disassembly0x1944B0 initializes from0x382480 with0xFC0 DWORD zeros. Job creation0x1944F0 computes base=0x382480+count*0x54 at0x194557-0x194564; alternate branch does the same at0x1945B5-0x1945C4. Byte-copy loops0x194573-0x19457B and0x1945D3-0x1945DB copy the formatted name, including terminating NUL, into that base. Dispatcher EBP is that base+0x40. Hence the job's name begins EBP-0x40, within the same active record, not a pointer guessed from adjacency. Read exactly16 bytes for `global_en.group` plus NUL; reject any different byte or missing terminator. Do not dump the full64-byte prefix or claim the creator's unbounded string copy proves all filenames are valid. This16-byte observation is inside the known prefix before group pointer+0x40 and is justified without a global array capacity proof.

## Wrapper name field: concrete 32-byte extent

New disassembly0x1EFF80-0x1EFFE1: destination wrapper+0x10 (0x1EFF8F), size0x20 (0x1EFF8D), source pointer, then callback[0x39377C] at0x1EFF94. A length callback[0x39379C] follows; length is compared to0x20 and the long branch forces NUL at wrapper+0x2F (0x1EFFD6). This establishes the name-field32-byte extent in the just-created base wrapper; the success tail calls it at0x207471 before returning the output pointer. Read only15 bytes for `fe_font_simple` plus NUL. The call's occurrence does not itself prove those bytes: exact observed equality is required. Callback semantic naming is inferred from the code pattern, while the numeric destination and32-byte size are direct instructions. No extra callback invocation, write, or name scan is proposed.

Recommendation: retain same-stop stack guards, then exactly the active-item scalar/name reads and fresh-wrapper fields needed by the EN identity guard. No register-only preflight loop, generic allocation oracle, or new monitor interface is necessary for this practical bounded claim. Mapping-based safety proof remains available separately if actual evidence contradicts the ordinary-object argument.
