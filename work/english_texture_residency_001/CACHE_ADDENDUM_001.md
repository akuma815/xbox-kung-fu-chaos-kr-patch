# Cache/source diagnostic addendum 001

## Result first

A stale language-group cache is a concrete explanation supported by the original loading code, but NOT confirmed as the cause of the reported English menu. The preference test can accept an existing `Z:\global_en.group` without comparing it to the mounted disc's timestamp, size or bytes. The startup invalidation gates use a fixed executable build identifier and language identifier, not an ISO hash. Replacing disc bytes while retaining the same identifiers can therefore leave this cache eligible under these predicates.

The English menu observations and 9% progress were supplied by the parent; this worker did not view a screenshot or inspect runtime storage. Save progress proves neither the existence nor the identity of a cached group.

## Exact paths and branch conditions

-0x176B96 initializes source prefix [0x386498] to `d:\`.
-0x175C60 accepts the requested filename in ESI and a size-output pointer in EDI. It builds source prefix + filename with `%s%s`.
-It obtains/caches a d:\ volume-query value at [0x38D6B8] via0x1D8179. The wrapper opens the volume, queries filesystem-size information (class3) and returns the field at local size-structure+0x14, consistent with bytes per sector. The branch compares this value to0x800. Actual emulator return is unobserved.
-When that value is0x800, OR filename contains `_online.`, the preferred candidate is `z:\` + filename. Otherwise the preferred candidate is source-prefix + filename itself. Thus Z preference is conditional, not universal for every host mode.
-0x175CF6 calls file-attributes wrapper0x1D54B4 on the preferred candidate. If successful, it copies output size-low (attribute output+0x20), sets BL=1 and never compares source attributes. Only if that query fails does0x175D1B query the source path.
-There is NO comparison between the two files' timestamps, sizes, hashes or content anywhere in the complete0x175C60..0x175D8B routine. Size is copied for read/allocation accounting, not a freshness test. The wrapper does return time fields, but this selector does not compare them.
-0x382268 receives preferred target path.0x382370 receives the selected read path, preferred when BL=1 and source otherwise. BL is recorded at queue-record+0x50.
-Consequently for the optical-like branch and English request, exact candidates are `d:\global_en.group` and `z:\global_en.group`; not loose `z:\strings.inf` or `z:\global_en.txd`.

Existing prior evidence binds the worker operations:0x1759D0 opens selected0x382370; when source selection is needed it also opens `Z:\monsters.tmp` (pointer0x35C178 ->0x2E4848) as a staging cache destination.0x175A70 reads/chunks and optionally writes; after successful source transfer0x175854..175869 calls0x1D56B4 with temporary path, target0x382268 and flag1. The source code supplies the exact temporary and final paths; no host HDD filename, emulator partition location or current cache content is inferred from them.

## Startup invalidation conditions

The complete source function0x174AC0..174DB6 is retained in cache_addendum_evidence.json.

1. It selects locale as documented in the first report. Then it zero-initializes a build-ID buffer and looks for `Z:\build.id`.
2. Missing build.id, file length >=0x104, or mismatch leads to0x174D6F. For a shorter file it reads contents and compares14 bytes against `10.14.01.2801\0` at0x2F9FA0. This is a compiled identifier, not a current disc checksum. A normal rewritten marker uses13 non-NUL bytes; the buffer's zero initialization supplies the comparison terminator. The code does not require the entire file length to equal13.
3. That invalidation branch calls0x1D80EB, then creates/writes `Z:\build.id`, then proceeds to the language-change path.0x1D80EB resolves an object link through kernel calls and invokes0x1DBED2 on the target. It is a cache-volume reset/format-like helper; this addendum does NOT fully prove its lower formatting implementation or actual success. Do not claim confirmed cache clearing from a static call.
4. With matching build ID it reads `Z:\language.id` into a zeroed buffer and compares it byte-for-byte to selected locale [0x382240]. Exact equality skips the language-change path. A subtlety: the preliminary existence check at0x174C2B still uses build.id, not language.id; the subsequent open uses language.id. The report preserves that code, not an idealized implementation.
5. If language differs and the old locale text is nonempty, it formats `_<old locale>.` using0x2E4800 and passes that filter with `Z:` to0x174DD0. This recursive enumerator lowercases candidate paths and invokes deletion helper0x1D5536 only when the substring matches. For old `en`, target pattern is `_en.`. It is not an unconditional delete-all operation in this branch.
6. It then creates/writes `Z:\language.id` using the selected locale. Failure handling of all writes and lower reset/deletion calls is not established as a successful recovery contract.

These gates do not include disc mtime, global-group size, XBE hash or ISO hash. They explain why the same original compiled build identifier and `en` could fail to distinguish a patched disc from a previously cached original group. They do not prove that this happened in the reported session.

## Menu INF versus HUD TXD

Fresh original JAM-header parsing establishes:
- global_en.group member0 = global_en.txd, type4.
- global_en.group member34 = strings.inf, type7.

Both cross the SAME group-file source/cache selector. Type conversion differs only after group reading: type4 decodes a TXD into resident dictionaries; type7 copies retained resource bytes. The full group is the cached unit, not each member independently. The previous source-bound INF report independently connects type7 to0x1366A0: it asks0x194A60 for `strings.inf`, retrieves record+10 and parses the retained UTF-16 data. There is no independent loose strings.inf filesystem-open in that checked parser entry.

After loading, selection diverges:
- INF uses the registered container resource lookup, first eligible hash match (source namespace0 path).
- HUD textures use the separate resident texture-dictionary list, head-first name matching.

Thus a valid group cache can affect both text and graphics, but a wrong resident resource/dictionary may also cause divergence even when the requested cache path was correct. Do not infer active INF identity solely from a TXD lookup, or vice versa.

Existing menu_title_asset_context_001 establishes `mainmenu.fes` title IDS_MAIN_MENU_TITLE -> localization lookup -> font-rendered title. `KUNG FU CHAOS` on the main menu is not the separate loading-logo bitmap. FES screen definitions can reside in front_end locale groups, while the checked text content/font resources come from global_en.group. No blanket claim that every menu component resides in one group is made.

## Smallest useful discriminators

Without changing cache or restarting this session, an authorized runtime observer could establish:
- selected locale [0x382240]; volume-query value[0x38D6B8]; queue-record filename and+50 source/cache flag;
- actual selected path0x382370 when the global group is opened;
- loaded group strings.inf's IDS_MAIN_MENU_TITLE value and record owner, compared with known exact008 and original records;
- whether startup took matching build/language fast path or reset/filter branch.

Actual original-versus-patched INF bytes in the loaded buffer would distinguish stale or wrong resource from a text-rendering failure. A confirmed `z:\global_en.group` read alone establishes source choice, not stale content. Main-menu English alone establishes neither source choice nor failed patch installation.

No requests to clear cache, alter build identifiers, change locale, restart, patch code or read live HDD/EEPROM follow from this addendum. Such actions would change the diagnostic baseline and require separate authorization and isolation.

## Evidence and limits

Only original XBE, original extracted global_en.group and existing reports were read. No active or copied HDD/EEPROM, GUI, process or runtime was accessed. Earlier files remain unchanged. New files: CACHE_ADDENDUM_001.md, cache_addendum_evidence.json, verify_cache_addendum.py, CACHE_ADDENDUM_SHA256.json.

`python -B work/english_texture_residency_001/verify_cache_addendum.py` reproduces eight bounded source-code slices, exact path/marker strings and the two source member headers/hashes. Original XBE SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Evidence SHA256 d8365966444c57f0c707a1ffe050125281dd825cfabad433cecc6947ebcb6144. Source disassembly is gap-free over stated slices, not a whole-program reference proof. Prior evidence binds overlapping loader ranges to current008; newly expanded build-ID/reset code and literals are SOURCE-ONLY in this addendum, not independently re-read from current008 under this task's source-and-records-only restriction.
