# Independent HDD creation assessment

Status: **UNRESOLVED; NO HDD CREATED**. Date: 2026-11-10 UTC.

This assessment does not obtain, retry, reconstruct, or claim equivalence to the previously denied release asset. Only the already accessible official repository's README build procedure was revisited:
https://github.com/xemu-project/xemu-hdd-image

That procedure makes an 8G QCOW2 container with qemu-img, then uses XboxHDM inside a QEMU virtual machine to partition, format and populate the disk. It also copies a dummy dashboard. It is an operational tool recipe, not a self-contained FATX/QCOW2 initialization specification. It therefore does not establish a source-free, no-dashboard disk-creation algorithm from the evidence available here.

The important distinction is that an empty QCOW2 container is not yet an Xbox-formatted disk. The README delegates the Xbox partition table, FATX headers, FAT allocation tables and root-directory initialization to XboxHDM. It does not specify sufficient field values, partition geometry, format invariants or independent verification vectors for writing those structures from scratch. The earlier local reader handles only an already established narrow cache-partition profile and must not be treated as a verified whole-disk formatter.

Bounded command discovery found no qemu-img, qemu-system-i386, xboxhdm, fatxfs, fatxformat, fatxplorer or docker executable on PATH. This says nothing about unsearched installation directories. No broad filesystem scan, tool installation, executable download, tool launch, virtual machine, UI interaction or actual format operation was performed.

A future independent creation route needs either an already installed, approved offline formatter with authoritative documented settings and static checks, or sufficiently complete authoritative FATX plus QCOW2 format evidence to implement and independently verify a fresh formatter. The recipe's virtual-machine/dashboard-copy route is outside the present task. No existing user drive, historical clone, EEPROM, save-state, BIOS or game data is a permissible seed. The denied archive remains denied and is not a fallback route.

This unresolved HDD gate is separate from the newly synthesized EEPROM candidate. Even successful structural checks on both files would not prove boot, locking, BIOS compatibility or runtime safety.
