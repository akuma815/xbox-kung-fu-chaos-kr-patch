# Disposable storage preparation 001

Date: 2026-11-10 UTC. Status: **BLOCKED; NO STORAGE PAIR CREATED; NOT RUNTIME-READY**.

## Useful result

A legitimate independent HDD candidate and the authoritative EEPROM generation procedure were identified. Neither prerequisite is cleared. The official HDD asset fetch was denied, and the documented EEPROM generation route requires starting xemu, which is excluded. No HDD, EEPROM, configuration, BIOS or game data was opened, hashed, copied, mounted, generated or changed in this task.

## HDD provenance and meaning

The official archived xemu-project/xemu-hdd-image repository provides release 1.0. Its release asset is xbox_hdd.qcow2.zip, listed as 66.9 KB, dated 2020-10-22. The repository describes creating an image with its own dummy dashboard and empty E/TDATA and E/UDATA directories. This is a useful clean-user-data template candidate, not an all-zero disk, and not a currently inspected artifact. The current xemu required-files page instead recommends a fuller open-source basic dashboard image. Those are distinct artifacts and must not be silently interchanged.

The exact legacy asset URL is recorded in SOURCES.json. Its fetch returned `Failed to fetch restricted URL`. No bytes were received as a usable local asset. No shell, mirror, alternate host, or other executor was used to bypass that restriction. No hash, QCOW2 header, FATX contents, backing chain, snapshot list, or archive layout can therefore be reported as verified. The repository's description of copyright-free content is not a substitute for reviewing the actual asset's license/provenance before acquisition and use.

Existing saved/cloned drives are not substitute sources. They were not inspected. Creating an empty raw disk or an empty QCOW2 container alone would not supply Xbox formatting or prove bootability.

## Independent EEPROM procedure

The xemu EEPROM documentation says that startup without a desired EEPROM image generates one. The source pinned to installed-version commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee identifies a 256-byte packed structure and the actual generation algorithm. It initializes defaults, supplies synthetic hardware fields, calculates checksums, encrypts the security section and writes the file. Different kernel EEPROM variants are explicitly represented. Source headers declare LGPL-2.0-or-later.

This is not a verified standalone CLI. No standalone installed generator was located in the bounded search. No xemu launch, source compilation, downloaded program execution or local port was performed. A faithful offline implementation would require a separate source-level implementation and independent verification, including layout, checksum, encryption and variant checks, plus fail-closed new-file creation. Source presence is not evidence that such an implementation already works. The upstream writer uses wb and could overwrite a target, so it cannot be called blindly even in an otherwise approved future workflow.

A test EEPROM must be newly synthetic and unrelated to the user's existing EEPROM, account, HDD key or saves. This phase created no keys or credentials. No claim is made that a future synthetic EEPROM is compatible with a selected BIOS, disk locking or a game, and no network-account use is authorized.

## Local scope and paths

Verified computer: DESKTOP-43R97KL. Python 3.12 is on PATH. No qemu-img, 7z, gcc or clang command was found on PATH; this is not an exhaustive installation inventory. An existing project's QCOW2/FATX reader source was read as text only. It is a specialized cache-exclusion tool, not a fresh-image generator, and was not imported or executed.

Only this new package was created. Its ancestors were checked for reparse points, and the package directory was created only when absent. No existing file was overwritten. PLANNED_PATHS.json lists reserved candidates; those files do not exist and are not approved runtime inputs. There is no private configuration yet.

Protected inputs include every original/current/historical HDD, EEPROM and save-state, all clones, H:\xemu-win-release storage/configuration, and work/current_cache_cleanup_001/xbox_hdd_cache_excluded.qcow2. No protected input was opened, hashed, copied, mounted or used as backing storage. The source reader text contains historical path constants; reading that text did not access those paths. No UI, input, audio, socket/debugger, process control, installation, upload or deletion occurred.

## Exact remaining gates

1. Obtain a legitimate blank-user-data HDD template through a permitted supported route, or receive a documented expendable clean pair. The attempted official asset acquisition was denied, not merely slow or pending.
2. Establish the actual asset's origin, license, complete hash, QCOW2/FATX structure and absence of user saves. Verify no backing file, external data file, unwanted snapshots, reparse points, hard links or other aliases. Read/validate only the newly created files, never protected inputs.
3. Establish and independently verify a source-based offline EEPROM procedure, or separately authorize and isolate xemu's supported generation route. Never use an existing user EEPROM as a seed or template.
4. Keep runtime ownership, isolated private configuration, writable paths, boot/locking compatibility, BIOS and game selection, and actual emulator use as separately unresolved gates. Static file checks do not clear them.

The denied asset is not retried. Frozen plan 001, client 001 and all earlier records remain unchanged. This package does not modify project STATUS.md or assert permission for runtime activity.
