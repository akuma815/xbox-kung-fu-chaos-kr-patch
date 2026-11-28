# DSOUND address-valued word classification 001

## Result

**The specific word at VA 0x265984 is classified as packed audio-table bytes, not an executable-pointer reference to 0x131325, in the supported DSOUND selector/upload path.** The numerical equality comes from independently consumed bytes 25 13 13 00. This closes this one previously unclassified reference obligation; it does not approve a product patch or replace any other installation/runtime gate. No earlier stop report was edited.

The proposed 64-byte stride was useful, but its apparent first four bytes were not a record header. Consumer-defined boundaries put the target at offset28 of the second 32-byte record of a64-byte pair. This is positive consumer evidence, not a section-name or visual-pattern waiver.

## Exact boundaries and selection

- Coefficient storage: [0x259408,0x26A9C8), 71,104 bytes, 2,222 records of32 bytes, or1,111 pairs of64 bytes.
- Lookup: [0x26A9C8,0x26B88E), 1,891 unsigned16-bit entries, 61 rows by31 columns. The two bytes before the next data start26B890 are outside this lookup; no padding claim is needed.
- Target pair: [0x265948,0x265988). First record [265948,265968); second [265968,265988). Target [265984,265988) is second-record offsets28..31. File offset256404.
- All lookup values are even. Distinct values are exactly0,2,...,2220, so every pair is represented and maximum selected pair ends exactly at26A9C8.
- Lookup row40,column19 (zero-based) contains1578. 259408+1578*32=265948, and the second pointer is265968. The target therefore belongs to an actually indexed pair, not just a guessed array extent.

Function251986 has ordinary entry/RET4 and is decoded gap-free. At251A59 the row index is bounded below61; at251A60 the column is bounded below31, with invalid values reset to0. At251A6A/73 it forms row*31+column. At251A75 MOVZX ECX,word [EDI*2+26A9C8] reads the index;251A7F shifts it left5. LEAs251A88/8E or251A96/9C form base259408 and base259428 plus that offset, swapping the two according to the sign test of object+10.251AB0/AB3 stores pointers at object+3C/+40. These are pointers TO the byte records, not values loaded FROM265984.

The connecting callsite is explicit:24E682 installs251986 into26BA4C. At254C3C the caller pushes its object+70;254C3F calls [26BA4C];254C45 sets ECX back to the owning voice and254C47 calls25462D. This uploader loads the same object+70 and takes its +3C/+40 pair at254654..25465E. A null/default branch selects26B8D4 instead; that fallback does not consume this target.

## Byte loads and final destination

Uploader [25462D,254732) is decoded gap-free. At2546A3/A6 it loads the two record pointers. The loop starts EDX=0 and iterates15 times:

-2546AA and2546B3 address each record+2*EDX.
-2546AD/B0 read the second record pointer's bytes +1 and+0 using byte MOV/MOVZX.
-2546B6/BE read the first pointer's bytes +1 and+0, also byte loads.
- Shifts and ORs interleave the bytes into one dword. At2546D5 that newly constructed dword is written to the advancing MMIO destination FE820400..FE820438.

For pointer order L,R, dword j equals L[2j] | R[2j]<<8 | L[2j+1]<<16 | R[2j+1]<<24. Target bytes25,13 at offsets28,29 participate in j=14. They are not fetched as the low16 bits of a code address.

After the loop,2546E3/E6 read byte30 from the two pointers into AH/AL. The sign branch2546FC and byte loads2546FE/254704 select byte31 from the original FIRST record (and negate for the swapped orientation), then25470A shifts that value25 bits.25470F writes the combined final word to FE82043C. Target byte30=13 therefore becomes part of this final data word. Target byte31=00, being in the original SECOND record, is not selected by this uploader's tail-field path. It is not an executable-address high byte.

The target pair produces the following exact writes in a host arithmetic reproduction of these instructions:
- Nonnegative orientation: FE820438=1308250C; FE82043C=2A001305.
- Negative/swapped orientation: FE820438=08130C25; FE82043C=D6000513.

No branch, call, or x86 code-byte read is derived from the combined source word00131325 on this path. The established destination is MMIO data, regardless of the descriptive audio/HRTF label. No SDK implementation or external copyrighted source was downloaded; all decisive evidence is the target binary's own selector, byte loads and stores. DSP-internal coefficient interpretation need not be reverse-engineered to distinguish these bytes from a host x86 entry pointer.

## Baseline and reproducibility

Run `python evidence_build.py` in this directory. It parses the XBE section map, reads the immutable source and only the catalogued default.xbe extent from current011, checks all listed code/table ranges for byte equality, hashes them, verifies lookup bounds/population and produces evidence.json and disassembly.txt. The helper classify.py is read-only on source inputs. pass2..pass6.py preserve focused exploratory queries; their mid-function disassembly starts are exploratory only, not the final boundary proof. Final claims rely on the complete function ranges in disassembly.txt.

Source XBE SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Current011 catalogued XBE extent SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce.
Selector SHA256:11c658f5f9e8bf00f3e3f6080c99aae53fc3acac7260eeb56f0fd4b98bc8282e.
Uploader SHA256:05f8daea6926f91e9a4183c0095fcb1f3d432a5ec3289547a5a85a28a14c7031.
Coefficient table SHA256:b2a4fb964cff75c901f796d3d0586308c022b0122508ca6022da30364d9180ec.
Lookup SHA256:83e26a155697a7593a7822be7fd2e9b1104b1900910150644885d3550ffd8150.
Target pair SHA256:828eafb6fe1f26e96993e3957e995b5acd3bae51fd21124fb9b3983b36e0790a.
Each code/data range above is identical in source and current011. Additional callsite/setup hashes and exact range coordinates are in evidence.json. The ISO as a whole was not rehashed.

## Scope and stop

This is a bounded static classification of ONE raw-reference candidate. It does not claim arbitrary-memory safety, classify every DSOUND path, run DSP/audio, validate rendering, adopt atlas placement, or emit/install the LIFE UP patch. It supplies the previously missing positive consumer link for the ordinary supported use of this word. Corrupted pointers/substituted state are outside this claim, rather than remaining invented blockers.

Only new files under work/dsound_reference_classification_001 were written. No game XBE, ISO, atlas, prior report, UI, playback, xemu, live HDD, EEPROM, upload or paused-title operation was changed or invoked. No action was denied, pending or left uncertain. No remaining blocker to this specific classification was found.
