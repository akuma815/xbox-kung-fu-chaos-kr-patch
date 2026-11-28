# Font sampling review 001

## Decision and scope

The existing expanded-atlas old-glyph transform `V*(H-1)/(2H-1)` preserves a rounded image-crop convention, **not the old normalized texture sample positions**. The target's normal font-sprite shader path supports `V/2` instead. This is a specific static preservation defect in the expanded-atlas candidates, not a claim that a visible glitch was observed.

Do not promote the existing candidates on their old-pixel-crop checks. For a future, separately versioned build, replace only the old-record V transform with `float32(sourceV/2)`, retain U/metrics/old BC3 bytes, and add the exact normalized-sampler invariant described below. Review new-glyph placement separately. Do not silently modify any existing candidate or the existing UI63 ISO.

This review was entirely file-only. No emulator, window, focus, input, GPU capture, source modification, builder modification, candidate modification, or ISO modification occurred. `build/poc_menu_001/KungFuChaos_UI63_Dev_001.iso` remains explicitly **unrun**. Neither this review nor the proposed repair grants runtime approval or distribution eligibility.

Reproduce: `python workspace/scripts/review_font_sampling_001.py`. It writes only `work/analysis/font_sampling_review_001.json`, validates the source XBE hash, records candidate ABC hashes, decodes ten bounded x86 ranges and the selected shader, and computes every old endpoint. The report contains 1,350 endpoint rows with float32 bytes and exact rational rounding errors.

## Mathematics, independent of target interpretation

Let old height be H and new height N=2H. For normalized texture addressing, a texture coordinate V maps to texel-center space `t=H*V-0.5`. Thus preserving t requires `Vnew=H*V/N=V/2`. The same -0.5 appears before and after expansion and cancels. A screen-space half-pixel correction does not change this algebra.

The endpoint-ratio formula instead preserves `(H-1)*V`. Before storage rounding:

- Difference from half-scaling: `V*(H-1)/(2H-1) - V/2 = -V/[2*(2H-1)]`.
- Difference in new texel space: `2H*Vnew - H*V = -H*V/(2H-1)`.
- The error therefore grows with vertical atlas position. It is not a uniform geometry translation and is not explained by float32 roundoff.

All examined source V values are zero or ordinary normal binary32 values. Halving is exactly representable and preserves their significand. Multiplication by these power-of-two dimensions is also exact. For all 1,350 endpoints, `N*float32(V/2)==H*V` exactly. The existing Python builder evaluates its ratio in binary64 then stores binary32; the checker reproduces that evaluation and confirms the candidate bytes. It also compares each result with the exact rational endpoint formula to quantify storage error.

### Actual English old-record maxima

Each family has 225 original records, including the sentinel/default record, and 450 V endpoints.

| Family | H to N | Endpoints differing from half | Maximum normalized difference | Maximum texel shift magnitude | Maximum endpoint-formula rounding error |
|---|---:|---:|---:|---:|---:|
| System | 256 to 512 | 414/450 | 0.0008403360843658447 | 0.4302520751953125 | 1.3413961153e-8 |
| Simple | 256 to 512 | 417/450 | 0.0008710324764251709 | 0.4459686279296875 | 1.4347106277e-8 |
| Ornate | 512 to 1024 | 424/450 | 0.0003491044044494629 | 0.35748291015625 | 1.0225430262e-8 |

The shifts are negative, toward lower texture-row numbers. Largest examples are system record 202/U+00E9/v1, simple record 208/U+00EF/v1, and ornate record 212/U+00F3/v1. In all three families, **both formulas pass all 450 rounded endpoint crop comparisons**. That is precisely why the existing crop oracle cannot decide sampler preservation. This report does not infer visual equality from equal rounded crops, nor visual failure from an endpoint alone; actual covered fragments and filtering determine visible impact.

## Target renderer evidence

Source `extracted/disc/default.xbe`, SHA-256 `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`.

### ABC to actual submitted vertex data

The preceding `font_asset_loading_001.md` establishes ABC record floats reaching sprite setter 0x14E50 with flags 0x147. The optional 0x800 UV rescale is clear. Setter stores U/V at sprite-data offsets +0x24/+0x28, +0x38/+0x3C, +0x4C/+0x50, +0x60/+0x64.

The normal render vtable is 0x3098D0. Method +8 is 0x38A70. At 0x391D6..0x391E3, its draw method submits four vertices from sprite-data+0x18, stride 0x14 (20 bytes), primitive type 8. The declaration at 0x37AD48 has stream 0 and tokens `0x40220000, 0x40400001, 0x40220002`: float2 v0, packed color v1, float2 v2. Accordingly the submitted UV pair is v2, at vertex offset 12. It is not regenerated from ABC atlas metadata at this boundary.

### A later shader transform exists, but is identity for these flags

Flags 0x147 select the 0x100 render branch; flag 0x10 is clear. Render at 0x38C63 invokes vtable+0x38 = 0x390E0, which selects shader handle `[global 0x38D9CC]+0x0C`. Constructor 0x382EF..0x382FF creates that handle with declaration 0x37AD48 and microcode 0x36E938. The shader header is version 0x2078, count 17. The checker records all four dwords and decoded fields of every instruction; the final instruction has its final bit set.

The relevant decoded arithmetic, in physical constant-register numbering, is:

1. r2.x = c104.x
2. r5.xy = r2.x * -c103.xy
3. r3.x = c102.z - r2.x
4. r4.xy = r2.x * c102.xy + r3.x
5. r6.xy = r2.x * c105.xy + r3.x
6. r7.xy = r2.x * c106.xy
7. r8.xy = v2.xy * r4.xy + r5.xy
8. oT0.xy = r8.xy * r6.xy + r7.xy; oT1.xy receives the same expression.

At 0x38C8F and 0x38C99, c102.z/w are set to 1. At 0x38CF5..0x38D5D, the c104 vector is initialized to zero and x is set to 1 only for sprite flag 0x10000. That flag is clear for 0x147. Upload 0x2BBE80 writes the requested register and four data words to the push buffer and state cache. Therefore c104.x=0, r3.x=1, r4.xy=r6.xy=1, r5.xy=r7.xy=0, and **oT0.xy=v2.xy** for the normal finite constants. The shader's other arithmetic is position/color/fog work, including screen positioning; it does not add an H-dependent UV correction. The draw path has later texture and vertex submission calls, not a discovered `(H-1)/H` correction.

This positively identifies the shader and neutralizes the principal hidden-transform hypothesis for the ordinary font flags. It is not a whole-program proof that no caller can change flags, skip shader binding, replace the global shader stack, or fail creation. Runtime shader binding and GPU state were not observed. No proprietary Xbox SDK or RenderWare source was assumed available.

### Filter and addressing settings are not merely unknown defaults

Descriptor initializer 0x38750 sets +0x24 to 3 and +0x28/+0x2C/+0x30 to 2. Font setup calls this initializer and retains these relevant values (the write at 0x136C0D also sets descriptor+0x24 to 3). Constructor copies them to sprite+0x30/+0x34/+0x38/+0x3C. Texture setup 0x391F0, invoked immediately before drawing, writes:

- sprite+0x30 to stage ADDRESSU/ADDRESSV at stage state base 0x2C8460/+4: value 3, clamp.
- sprite+0x34 to MINFILTER at +0x10: value 2, linear.
- sprite+0x38 to MAGFILTER at +0x0C: value 2, linear.
- sprite+0x3C to MIPFILTER at +0x14: value 2, linear.

The routine uses a 0x80-byte per-stage stride and dirty-state bits. Public Xbox definitions corroborate those state indices and values. This is stronger than assuming the general D3D default filter. It remains a static setup result: the full driver dirty-state flush, format upload, current residency and final hardware registers have not been independently traced. The source atlas has one mip level, so specifying linear MIPFILTER does not establish actual multi-level sampling.

## Sources and confidence

- [NVIDIA, Texture Addressing](https://developer.download.nvidia.com/assets/gamedev/docs/Texture_Addressing.pdf), texel-center discussion: contemporary primary vendor explanation of normalized Direct3D addressing. It supports the H*V mapping, not this game's shader selection.
- [Microsoft, Nearest-Point Sampling](https://learn.microsoft.com/en-us/windows/win32/direct3d9/nearest-point-sampling): normalized coordinates map into texel-center space from -0.5 to n-0.5. D3D9 documentation is corroborating math, not standalone proof of Xbox D3D8 behavior.
- [xemu NV2A shader decoder, pinned source](https://github.com/xemu-project/xemu/blob/0103939ba4fcd76d3bc5c052d4e27cddc69ac232/hw/xbox/nv2a/pgraph/glsl/vsh-prog.c): bit-field positions, opcodes, input muxes and output-register mapping used to decode the target's actual shader. Source SHA-256 `a244f0b6dca280afd29d924058b12ff13e7714dc0a394d4ab5db81fc07c406b7`.
- [Cxbx-Reloaded Xbox D3D8 definitions, pinned source](https://github.com/Cxbx-Reloaded/Cxbx-Reloaded/blob/d6d63da6eadbfeba382f41389595a975569da244/src/core/hle/D3D8/XbD3D8Types.h): Xbox texture-state indices, filter/address values, shader headers and formats. Source SHA-256 `9f28c68b49fb0fffd136bf4efd6372095200e7395d08168debff9a4e0b2745e7`.

The emulator sources are primary evidence for their own reverse-engineered definitions, not official Xbox specifications or a hardware conformance guarantee. Together with target disassembly they support half-scaling substantially better than endpoint scaling. No evidence found supports an H-1 texel sampler in this path.

## Safe repair and remaining gates

1. Preserve all current artifacts as an evidence baseline. The existing system candidate and ornate/simple candidates have the non-preserving ratio, confirmed byte-for-byte. The unchanged-height initial one-glyph PoC is outside this defect's scope.
2. In a future version, derive the first 225 records from immutable source ABCs and write `float32(V/2)` only at record offsets +4 and +12. Do not repeatedly scale an already expanded candidate. Retain atlas height metadata updates and original metric heights.
3. Add a build-failing invariant `newHeight * newV == oldHeight * oldV` for every old endpoint, plus unchanged U, metrics, codepoints, old compressed blocks, and unaffected file ranges. Keep crop equality as a secondary check only. Link regenerated ABCs through the group and final ISO member verification.
4. Independently specify new-glyph normalized sample bounds and guard pixels. The existing new-glyph `/ (N-1)` convention is not validated by this old-glyph preservation proof; do not blindly globally replace its denominator or alter its geometry.
5. Boundary modes and filtering matter: preserving coordinates alone does not guarantee equality if an old sample formerly depended on the atlas's bottom clamp boundary and the appended region replaces that boundary. Here the maximum old V is below 0.9, so the observed old endpoint maxima do not reach the old bottom edge; actual sampled support still belongs in regression checks. U dimensions and top boundary are unchanged.
6. When the user allows runtime work, compare immutable original and separately repaired candidates on the same language, route, geometry and scale. Check Latin accents, Korean glyphs, spacing/clipping, transitions and intended filter behavior. Until then report static evidence only.
