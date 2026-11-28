# Disc-error consumer geometry: bounded static evidence

The two representations share wording and a 512 x 256 canvas, but an equivalent active draw route is NOT established.

## Fallback PNG: connected load-to-surface path

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

At 0x1a14c7 the normal loader wait loop compares the loader status to 2. That branch formats loadfail\load_error_%s.png with the active-language pointer at 0x382240 and calls 0x177e60. A separate wrapper at 0x177e20 does the same. The actual language and successful file read are not runtime observed.

0x177e60 bypasses the body when byte [0x3821b4] is nonzero. Otherwise it obtains a surface from device +0x15b4, requests its description through 0x2bed90, and constructs a destination rectangle. The file path is prefixed through "%s%s" with BSS address 0x386498. This prefix is runtime data, not a source-file-backed string and is not guessed here.

Destination width is 512. Destination height is truncate_float32(float32(surface_height * float32(1/480)) * 256), with conversion CVTTSS2SI at 0x17a630. Left is (surface_width - 512) >> 1; top is (surface_height - destination_height) >> 1. Right and bottom add the corresponding dimensions. At an assumed 640 x 480 surface this yields [64,112,576,368]. At an assumed 640 x 576 surface it yields [64,134,576,441]. These are conditional examples, not observed video modes. Vertical interpolation/filter behavior at non-480 heights requires verification.

At 0x177f4f, helper 0x232bd4 receives surface, null palette, destination rectangle, filename, null source rectangle, filter -1, color key 0, null info. It calls file-reader 0x2374af, which opens with read access (0x80000000), gets length, allocates, reads, closes, and returns a memory pair. The pair flows to 0x232b1e, which chooses the decoded full source rectangle when source rectangle is null, then forwards it and the destination rectangle to 0x23291d. There is no normalized sprite UV in this path. Detailed PNG decoder internals and final GPU display were not traced.

The initial 0x2bae30 call receives flags 0xf3, color 0, depth 1, stencil 0 and null rectangle list, consistent with clearing the surface to black before the image operation. This identification is not a substitute for a runtime screenshot. The image itself has opaque black background as independently reviewed by the parent, and all that background should remain black/opaque.

## Native load_error: constructed, actual draw unresolved

0x1a127a selects name load_error, and 0x1a1293 constructs a sprite stored at loader object +0x3c. Its flags are 0x507, dimensions 512 x 256, logical position (310,240,0). Sprite defaults supply UV (0,0)-(1,1). Constructor 0x37bd0 builds a centered quad with local coordinates -0.5 to +0.5; constructor condition at 0x388e4 retains those centered coordinates because flag 0x400 is set. These imply a logical rectangle [54,112,566,368] if consumed by the normal 2D shader transform with these values. This is not a verified physical-screen rectangle.

Crucially, full loader draw function 0x1a1550..0x1a1619 references and draws +0x34 load_back and +0x38 load_bar, but never +0x3c. The error branch above uses the fallback PNG instead. Destruction of +0x3c is confirmed in 0x1a14a0..0x1a154d. This bounded trace therefore confirms construction and lifetime, NOT that the native error sprite is ever shown. It is not a whole-program proof of non-use, since no exhaustive alias/interprocedural analysis was performed.

## Design implications and limits

Source-supported 512 x 256 image-local proposals can preserve both source representations and their opaque backgrounds. Do not label native and fallback render paths equivalent or use the native x=310 position as fallback geometry. Preserve the source canvas and centered body-text role. New body text must not rely on a HUD 24px constraint. Keep design previews explicitly static image-local candidates; a 640 x 480 fallback composition may be labeled a conditional reproduction at that assumed surface size.

No emulator, UI, audio/video playback, corrupt/error induction, live HDD, EEPROM, source/ISO changes, uploads, or game image replacements occurred. Only this subdirectory was written. Run trace.py to reproduce evidence.json from the immutable XBE. Human wording/font selection, actual active language, full decoder behavior, runtime appearance, and native draw reachability remain unverified.
