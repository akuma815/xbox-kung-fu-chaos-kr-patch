# Feedback sprite writer and alias review

## Result

The actual queued sprite renderer is now classified, not left as an unspecified virtual call. It does not overwrite the four V fields. No concrete intervening V writer or bypass draw was found on the inspected owner routes. The finite constructor/owner/selector/queue-renderer/destructor chain is closed for the inspected ordinary compiler-generated accesses and concrete sprite class. The common reset is supported within that bounded development scope. This is not a formal arbitrary-address or arbitrary-corruption proof.

## Fresh evidence

`evidence.py` reads source and the catalogued default.xbe extent of current011. Sixteen gap-free code slices and all 19 sprite-vtable entries match byte for byte. Source SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Current011 XBE extent SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Full ISO not rehashed. `evidence.json` contains exact bytes and independently decoded instructions; `disassembly.txt` is the readable version.

Exploratory `c08_context.txt` and qrefs output include unaligned decodes by construction. They are raw-search candidate context, NOT proof of instruction boundaries. Use the complete, aligned evidence slices for conclusions.

## Concrete owner and sprite chain

- B02AF allocates 4C bytes, B02CC calls131000, B02D7 publishes returned owner to actor+C08.
- 131016 allocates78-byte sprite;131027 calls387C0;131036 stores it only to owner+10 on this route.
- 387C6 assigns sprite vtable3098D0. For descriptor507 the geometry branch is388B1; its68-byte allocation is constructed by37BD0 and stored at sprite+50 at388DF. No constructor global sprite-list publication appears in this complete routine. Named binding38950 deals with resource pointers and factors, not a geometry escape.
- Generic selector and inline LIFE UP load this same owner+10. Texture/material setters14E30/14E40 only write sprite+40/+44. Draw alpha setter14E00 writes geometry color fields+0C,+20,+34,+48,+5C, not V.
- Age updateB1164..B1186 writes age/active only. Teardown1310F0 clears bindings and eventually destroys the sprite through vtable+00=38910. Destruction is the end of its supported lifetime, not an intervening V reset.

## Actual queue and compiler-indirect renderer

131330 obtains owner+10 and131336 places it in queue[+08][count+14], i.e. queue class1. 1833FD calls3A420 with the selected queue class. 3A42A/3A430 select array/count and3A440 loads each sprite. The real indirect call at3A44B is vtable+08, with three zero arguments; for this constructor's vtable it resolves to38A70.

38A70's relevant indirect calls resolve from the same pinned table:
- +38 ->390E0: shader selection; no geometry write.
- +3C ->39110: alternate shader selection; no geometry write.
- +40 ->391F0: texture/material and sampling-state binding; no geometry write.
- +44 ->39150: rotation updates geometry XYZ fields, not V. Its calling condition is flag200, clear in507.
- +48 ->391C0: vertex submission.

For507, renderer's100 branch is taken; transient bit20 logic is inactive, bit10 remains clear, bit200 rotation is inactive. Its flag writes cannot set800 or silently switch geometry representation on this route. Renderer sprite+54 resets do not overlap geometry storage. None of the complete38A70..390D6 or resolved helper code writes V+28,+3C,+50,+64.

391C0 with bit10 clear loads geometry+18 and calls2BC850 with stride14, vertex count4, primitive8. The API consumes the geometry as source, not destination. At2BC987 ESI comes from its vertex-data argument;2BC98A EDI comes from the GPU command buffer;2BC995 REP MOVSD copies outward. Its alternative2BC971 copy also receives vertex source and GPU destination in that order. GPU command/state storage is a distinct allocation in normal supported operation. This establishes that the queued renderer reads the proposed V fields; no extra flag40 mutation is needed merely to render them. Getter14F20 returning defaults when flag40 is clear is a separate API contract, not evidence that the renderer ignores stored V.

## Coverage denominator and remaining gap

The preexisting whole-file raw C08 occurrence scan has14 hits. Classified actor field accesses are allocation B02D7, release B0588, update B1164, draw B26DE and producer owner loads198828,19896A,198AFD. Other hits include unrelated arithmetic/immediates and data. There is no discovered extra actor+C08 access carrying the sprite into an unknown UV setter. Likewise, direct131200 and131170 references previously classified remain the only observed calls for those routines.

The raw scan alone is not the closure argument. Closure comes from the concrete allocation, publication, calls, returns and escapes classified in the follow-on section below. No actual unclassified V writer or sprite escape remains in that finite chain. A non-enum3 reset is equivalent there because constructor V is full and every classified intervening method leaves V unchanged. No empirical cropped or animated non-enum3 V path was found. Whole-program formal completeness is not claimed.

## Scope and stop

Only analysis files in this new writer_audit directory were written. Source, current011, prior reports, XBE/ISO/atlas outputs, UI/emulator/live state, HDD and EEPROM were untouched. No operation was denied, pending, or uncertain. There is no identified remaining writer/escape blocker within this bounded chain. A fitting code layout still does not provide runtime/rendered-art proof or close other independent product gates.

## Follow-on: finite supported-state escape classification

Raw adjusted-base/copy completeness is a limitation of the search technique, not an identified counterexample or an automatic failure of a bounded development proof. The actual escape chain was checked:

- Owner constructor returns its original owner argument at1310DA. The caller stores that return only at B02D7, actor+C08.
- Sprite constructor's return is consumed by131036, owner+10. The full constructor has no global sprite registration, callback publication or copied sprite output.
- Generic selector and inline producer pass sprite only to resolved setters14E30/14E40. Their live outputs are resource pointer and duration, not a returned sprite/owner alias. The owner register is borrowed by the local method, not published.
- 131200's exported alias is exactly the queue store131336. Its ESI is restored at return. This exported alias's actual consumer3A44B and all renderer virtual callees are resolved as described above. There is no unknown callback receiving the sprite on this chain.
- Release passes sprite to resolved clearing setters and destructor38910, then frees the owner. No retained owner/sprite alias is observed.
- The seemingly dangerous AA5DA indexed+C08 copy is positively classified as a different effects parser. AA150 parses ceffects.txt, with CameraEffects/RumbleEffects tokens. AAA3A sets ESI=EBX+20 and AAA3D passes that effects-record base into AA150. At AA54D..AA5FF it computes80-byte record indices from count+2008 and fills numeric fieldsC00/C04 plus32-byte stringC08; this is not a load of actor's feedback owner. Two new pinned slices document this classification.

Thus there is **no specific unclassified branch, V writer, or owner/sprite escape left in the enumerated constructor-to-destruction chain**. On the ordinary compiler-generated field-access and concrete-class routes inspected, constructor-full V is preserved until the proposed producer latch, and thereafter no source method in that chain changes it. The common non-enum3 reset is supported within that finite chain. This is useful supported-state development evidence, not formal proof about every machine address expression, runtime code modification, memory corruption, or arbitrary actor/object substitution. Those generic exclusions must not be described as observed game-path failures.

If a stronger whole-game claim requires all possible adjusted-base/serialization routes classified, the present raw scan is not that stronger proof. No particular such supported route has been found here; do not imply one exists merely because formal completeness is absent. Other product gates such as layout/site-entry, native growth, sampling, and runtime remain separate.

