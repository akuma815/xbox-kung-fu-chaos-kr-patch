# Provenance, license and modification notice

The local Python generator is an adaptation of xemu hw/xbox/eeprom_generation.c and eeprom_generation.h at commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee, the version recorded for the installed emulator by the earlier project capability report. The rendered official source pages were read, not executed. Their raw downloads were previously denied and were not retried or obtained by another route. No official source-file byte hash is claimed.

Source URLs:
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/hw/xbox/eeprom_generation.c
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/hw/xbox/eeprom_generation.h

Upstream copyright (c) 2020 Mike Davis; copyright (c) 2024 Ryan Wendland. The headers license this work under GNU Lesser General Public License version 2 or, at your option, any later version (SPDX LGPL-2.0-or-later). The source is provided without warranty, including merchantability or fitness for a particular purpose. License text: https://www.gnu.org/licenses/old-licenses/lgpl-2.0.html . These notices apply to the derived generator and source-derived data-layout/constants. This package is local development material, not a published distribution or a relicensing of upstream work.

Changes in this local adaptation (2026-11-10): Python standard-library implementation; only the R1 variant; explicit fixed local output; fresh synthetic data fields; exclusive-create instead of upstream wb overwrite; no emulator dependencies, BIOS/version detection, account/network use or runtime launch; additional primitive and filesystem guards. A separately written verifier does not import the generator.

The generated 256-byte file is inert synthetic emulator-test data. Its randomized field names (HDD key and online key) describe the emulated format; no live account, service, access grant, physical console, existing user secret, or real-system credential is created or changed. Do not use this fixture for an online account or production security. No raw randomized key, identifier or decrypted security bytes are included in reports. There is no firmware/game content or user-save data in this package.
