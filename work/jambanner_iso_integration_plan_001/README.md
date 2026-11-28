# Jambanner development integration plan

This package is a prospective plan, not an authorized image build, game selection, release, or native-playback result. It contains no ISO/XBE emitter. It does not alter any existing build, source, or selection.

## Entry point

From the project root: `python -B work/jambanner_iso_integration_plan_001/plan.py`

The entry point accepts no flags. It creates PLAN.json and CHECKS.json only, using exclusive creation, and refuses to overwrite existing results. After successful completion, re-running against the occupied package fails closed. To independently reproduce, copy the package's plan.py into a separately authorized fresh work package at the same depth, preserving the existing reports; no permission to create that new package or emit an image is implied here.

The original is the sole construction source. Current017 is read only for comparison, never used to populate construction bytes. The frozen017 graph is hash-pinned and preserved, including its nc_intro payload, 863-byte padding and every existing Expected Write. The plan adds one directory field writer and a WMV/padding append. The old jambanner allocation stays untouched.

## Required gates before later work

1. Select the exact WMV hash and its wording/layout, or explicitly approve a bounded development-only unreviewed-presentation exception. Obtain jambanner-specific build authorization. The nc_intro-only017 approval cannot authorize this target.
2. Implement/review a dedicated source-first emitter in a new authorized package. Preserve every old image and record. Require all exact pins before and after emission, including complete source and current017 hashes; reject missing dependencies except the existing exact 15-retired and distinct unavailable015 policies. Reconstruct015 historically in memory only. Never reconstruct those absent images on disk.
3. Validate every source preimage, single-writer ownership, protected range, unchanged full complement, append continuity and exact EOF; every changed byte must belong to the final graph. Require old allocation/slack preservation and zero sector padding. Do not normalize ancillary ISO descriptors.
4. Independent verification of persisted new bytes is mandatory: distinct implementation, complete inverse/forward composition, reparsed 423-entry tree and disjoint extents, all400 file hashes, 399 unchanged versus017, exact nc_intro preservation, and actual extracted jambanner equal to the reviewed candidate. Bind all native-media evidence to that extracted payload, not a similarly named file.
5. Confirm the game resolves this asset via the updated filesystem entry and whether any other layer duplicates its sector/size. The current plan proves the XDVDFS reference and static composition, not complete game-loader reference coverage. Native target loading remains required evidence; lack of that evidence is not a runtime pass.
6. Selection/activation is a separate decision after persisted independent checks. Native playback must cover the exact proposed image, logo text/hold/fade, final audio drain, natural next transition, skip and re-entry, plus unchanged nc_intro regression. No automatic launch, emulator settings, HDD, EEPROM, UI, installation or upload is included.

## Claims and limitations

CHECKS records a prospective in-memory static pass only. It is not an independent review of a newly emitted image. All historical pins are checked before planning; end-of-run presence checks and a second payload/media-report hash check are recorded by the entry point. A future emitter must add complete post-write input rehash checks. The existing independent017 parser functions are extracted from pinned source without executing its main or importing its historical build code. Logical hashes are checked against its sealed report and a full prefix comparison checks actual017.

The candidate's independent offline pass does not approve Korean wording/layout or prove native decoder behavior. Native playback, image construction and activation are all not performed here. No current source, game asset, ISO, historical record, or selection was edited.
