# Independent life10 static development verification

PASS for the frozen candidate_001 (009 + life10 only). This is not runtime approval, human art approval, or release eligibility.

## Independence and actual artifacts

verify.py is a new implementation. It does not run or import the producer pipeline or verifier. It independently parses XDVDFS directory nodes to resolve the actual named ISO009 global_en.group and default.xbe, parses all 58 JAM members and all 73 TXD natives, and compares final artifacts. Producer source was read only to understand adopted binary and art specifications. The Galmuri renderer is independently implemented from that adopted recipe, rather than imported. BC3 is a new vectorized decoder, cross-checked with Pillow and an explicit c0<c1 four-color regression vector.

The named ISO extent is checked against the pinned complete baseline group. The entire 3.48GB ISO is not rehashed; its path/size/mtime are checked before/after. No ISO is created or modified.

## Results

- Exactly 13,091 changed native blocks and 182,938 changed bytes.
- Every changed block is inside a source-alpha-derived, 4-pixel-snapped adopted envelope, matches the reversible write plan and has exact before/after bytes.
- Full inverse restores the complete baseline009 TXD and JAM, not just changed payloads. Retained-block no-op outputs also match baseline009 exactly.
- All 63 sibling native structures are byte-identical, including LIVES and LIFE UP. Complete protected-byte comparison covers every header, metadata field, name, chunk, mip/geometry field and all bytes outside permitted payload blocks. All other JAM members, table/header/name regions and padding remain exact.
- All ten selected Galmuri baseline images reconstruct to exact RGBA from pinned font and exact authored wording, including quantities, additions/reductions, spacing and punctuation. No experimental LIVES/LIFEUP prototype is selected. Green additions, red reductions/no-extra, gold BONUS and cream LAST are preserved as authored palettes; BC3 RGB is lossy.
- Exact selected alpha bytes, nonzero support and opaque endpoints are preserved. Protected decoded RGBA is exact, including hidden RGB at zero alpha. Independent BC3 and Pillow differ by at most 1 channel unit. Per-image error metrics are in evidence.json.
- 99 independent negative controls reject all 73 native header/sibling mutations, JAM padding, a source/no-op masquerade, wrong wording, protected RGBA mutations, alpha mutations, stale before bytes, duplicate overlapping writes and mask enlargement. These test this independent checker, not the producer's build rejection coverage.
- Frozen manifest, report, all manifest members and selection pins/font are verified before and after. No frozen source input changed.

## Consumer and visual assessment

The five known extra-life descriptors are freshly compared to named ISO009 XBE bytes and confirm 512x64 native to 256x32 descriptor base. 128x16 views are stress only, not a minimum.

Popup source slices are mapped through the actual XBE section table and independently disassembled to popup_actual_disassembly.txt. Caller 0x198592 pushes LAST style2; 0x1985BD/0x1985BF pushes numeric style0. The actual style2 jump-table entry reaches 0x17DCA4, whose quadratic instruction sequence and 32/16 constants match S=16+32*(1-t)^2. LAST typography samples are 384x48 at t0, 192x24 at t0.5 and rounded 131x16 at t0.9. They are distinct from unchanged numeric LIVES style0. This confirms static code identity and interpretation, not execution.

Individually inspected all ten actual independently decoded native images on dark/gray/light backgrounds in native_review.png and consumer_review.png, plus stress_review.png and last_style2_review.png. Exact wording, quantities, punctuation and addition/reduction color cues are legible without apparent clipping at native/known descriptor samples. Small stress text, especially BONUS and LAST, is noticeably small; this is not normal-play readability approval. LAST samples are full-alpha typography only. Actual fade/tint, sampling, projection, blend, background and timing are not simulated.

BONUS and +3/+4/+5 consumers remain UNKNOWN. Their reduced images explicitly say STRESS ONLY; no trigger, recipient, residency, global minimum or normal-play display claim is inferred.

## Frozen candidate hashes

TXD: c2742184f2c56c98b1287612c6e0ff023da3a831433a2dc81427d6a7542dbae8

JAM: 8a0aa945bfe4cb0de05f519c2a5e5d096d341fd2b015c68eec762609a46a0fe2

Producer final_hashes.json: a5519dccb771660d1953e34ca814d9f00cbd22328566047641646db3af618553

Producer FINAL_REPORT.md: 71d212ecd339b451e1df8a2e4c3ce7369d4940010694b15097e8eec5200690f1

Runtime NOT_RUN. Human approval PENDING. Release eligibility NOT_ESTABLISHED. No UI/input/emulator/game-process/live HDD/EEPROM access occurred. All writes are confined to this independent verification directory; commands were file-only analysis.
