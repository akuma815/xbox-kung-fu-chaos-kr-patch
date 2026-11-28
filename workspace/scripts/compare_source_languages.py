"""Read-only side-by-side evidence from the three language tables on this disc."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
KEYS = ['IDS_SOUND_SUBTITLE_MUSIC', 'IDS_SOUND_SUBTITLE_EFFECTS', 'IDS_SOUND_SUBTITLE_CHAR',
        'IDS_SOUND_SUBTITLE_DIRECTOR', 'IDS_ANG_WU_DIRECT_TITLE', 'IDS_NUMBER_WINS_TITLE',
        'IDS_MAIN_MENU_SUBTITLE_FREE', 'IDS_MAIN_MENU_SUBTITLE_CHAMP', 'IDS_SOUND_VOLUME_DIRECTOR',
        'IDS_PLAYER_ANG_WU_SHORT', 'PLAYER_ANG_WU', 'IDS_OPTIONS_SUBTITLE_GAMEPLAY',
        'COOL_CAMERA_TITLE', 'LOCK_OPTION_FILM_FILTERS']


def sha(b): return hashlib.sha256(b).hexdigest()


def main():
    out = ROOT / 'work/analysis/source_language_comparison_001.json'
    if out.exists(): raise FileExistsError('Preserve previous evidence')
    jam = json.loads((ROOT / 'work/analysis/jam_containers.json').read_text(encoding='utf-8'))
    manifest = {m['extracted_path'].replace('\\', '/'): m['sha256'] for c in jam['containers'] for m in c['members']}
    files, data = {}, {}
    for lang in ('en', 'fr', 'de'):
        rel = f'extracted/jam/global_{lang}/strings.inf'; raw = (ROOT / rel).read_bytes()
        if raw[:2] != b'\xff\xfe' or sha(raw) != manifest[rel]: raise ValueError('Language source identity mismatch')
        files[lang] = dict(path=rel, sha256=sha(raw), bytes=len(raw)); data[lang] = {}
        offset = 2
        for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
            blob = line.encode('utf-16le')
            if raw[offset:offset + len(blob)] != blob: raise ValueError('Decoded line not reversible')
            m = re.fullmatch(r'([A-Za-z0-9_]+)\s*=\s*"(.*)"\r\n', line)
            if m and m.group(1) in KEYS:
                key = m.group(1)
                if key in data[lang]: raise ValueError('Duplicate comparison key')
                data[lang][key] = dict(text=m.group(2), line_offset=offset, raw_line_hex=blob.hex(), raw_line_sha256=sha(blob))
            offset += len(blob)
        if offset != len(raw) or set(data[lang]) != set(KEYS): raise ValueError('Incomplete table or comparison scope')
        if (ROOT / rel).read_bytes() != raw: raise ValueError('Source changed')
    result = dict(schema_version=1, purpose='same_disc_source_language_evidence_not_authorized_Korean_terms',
                  source_files=files, keys_compared=len(KEYS), raw_records_verified=len(KEYS)*3,
                  records=[dict(key=k, languages={lang: data[lang][k] for lang in data}) for k in KEYS],
                  limits=['French/German may adapt source meaning differently and cannot override English automatically.',
                          'Language-table agreement does not prove runtime use or endorse Korean wording.',
                          'Foreign-language scale/line tokens are evidence, not an English reinsertion policy.'])
    with out.open('xb') as f: f.write((json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))
    if json.loads(out.read_text(encoding='utf-8')) != result: raise ValueError('Readback failed')
    print('PASS 14 keys, 42 raw records, 3 source manifest hashes')


if __name__ == '__main__': main()
