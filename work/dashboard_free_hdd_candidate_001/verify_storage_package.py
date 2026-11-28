"""Read-only final verification of the two new storage-preparation packages."""
from pathlib import Path
import hashlib
import json
import runpy
import stat
import subprocess
import sys


def need(condition, message):
    if not condition:
        raise ValueError(message)


def safe_file(path):
    for item in (path, *path.parents):
        info = item.lstat()
        need(not getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT, 'Reparse path')
    info = path.stat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'Not regular/single-link')
    data = path.read_bytes()
    after = path.stat()
    need((info.st_size, info.st_ino, info.st_mtime_ns) == (after.st_size, after.st_ino, after.st_mtime_ns), 'Unstable file')
    return data, (info.st_dev, info.st_ino)


def main():
    need(sys.flags.optimize == 0, 'Use normal Python without optimization')
    root = Path(__file__).absolute().parent
    attached = root.parent / 'attached_hdd_validation_001'
    total = 0
    for package in (attached, root):
        manifest_bytes, _ = safe_file(package / 'PACKAGE_FREEZE.json')
        manifest = json.loads(manifest_bytes)
        for relative, pin in manifest['files'].items():
            parsed = Path(relative)
            need(not parsed.is_absolute() and '..' not in parsed.parts and ':' not in relative, 'Unsafe manifest path')
            data, _ = safe_file(package / parsed)
            need(len(data) == pin['size'] and hashlib.sha256(data).hexdigest() == pin['sha256'], 'File pin mismatch: ' + relative)
            total += 1
    archive = attached / 'incoming' / 'xbox_hdd.qcow2.zip'
    for key, value in {'user.library-file-id': 'libfile_fde3_f-8e98ff7653588191a6448653100e27e1_e1904f4550408191bf522d7d372537a9',
                       'user.library-file-version': '0'}.items():
        need(Path(str(archive) + ':' + key).read_text(encoding='utf8') == value, 'Attachment metadata mismatch')
    source, sid = safe_file(attached / 'supplied_original' / 'xbox_hdd.qcow2')
    derivative, did = safe_file(root / 'xbox_hdd_no_dashboard.qcow2')
    need(sid != did and source != derivative, 'Derivative not independent')
    ee_source = root.parent / 'disposable_eeprom_offline_001' / 'test_eeprom_r1.bin'
    ee, eid = safe_file(ee_source)
    ee_copy, ecid = safe_file(root / 'test_eeprom_r1_disposable.bin')
    need(eid != ecid and ee == ee_copy and hashlib.sha256(ee).hexdigest() == '05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62', 'EEPROM independence/pin mismatch')
    ee_verifier = runpy.run_path(str(ee_source.parent / 'independent_verification' / 'verify_independent.py'))
    need(not ee_verifier['check'](ee_copy), 'EEPROM format failed')
    for checker in (attached / 'independent_review' / 'verify_review.py',
                    root / 'independent_review' / 'verify_dashboard_free.py'):
        result = subprocess.run([sys.executable, '-B', '-E', str(checker), '--check'], capture_output=True, text=True)
        need(result.returncode == 0, 'Independent check failed: ' + checker.name)
    print(json.dumps({'result': 'STATIC_STORAGE_PREPARATION_PASS', 'pinned_files': total,
                      'independent_checks': 2, 'eeprom_static_check': True, 'source_aliases': False,
                      'writes': False, 'runtime_executed': False, 'boot_locking_tested': False}))


if __name__ == '__main__':
    main()
