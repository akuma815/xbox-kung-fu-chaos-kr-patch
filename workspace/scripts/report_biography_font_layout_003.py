"""Append-only report correction for plan002; data/layout/prose are unchanged."""
from pathlib import Path
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'docs/biography_font_layout_plan_002.md'
DATA = ROOT/'work/analysis/biography_font_layout_plan_002.json'
OUT = ROOT/'docs/biography_font_layout_plan_003.md'
PINS = {
    SOURCE: 'e5e395652f24d92238879179982db28c327e8c09cd1cf8e2b971359baf5b0a57',
    DATA: '23d61f6703b3d0ca3c9c6d39c7738887d79af5112a13a64a4cd38d682ad336b2',
}


def output():
    for path,digest in PINS.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    text = SOURCE.read_text('utf8')
    assert text.startswith('# Biography font/layout plan 002\n')
    assert text.count('- Shao001 SHA256:') == text.count('- Candi001 SHA256:') == 1
    text = text.replace('# Biography font/layout plan 002\n', '# Biography font/layout report 003\n')
    text = text.replace('- Shao001 SHA256:', '- Shao002 SHA256:')
    text = text.replace('- Candi001 SHA256:', '- Candi002 SHA256:')
    text,count = re.subn(r'(?m)^(- bio-[^\n]+: \d+ proposed row\(s\), \d+) prose units,', r'\1 UTF-16 code units,', text)
    assert count == 26
    note = ('\nThis append-only report corrects two draft-version hash labels and the UTF-16 count wording in report002. '
            'The canonical calculation remains `work/analysis/biography_font_layout_plan_002.json`; '
            'its metrics, layout proposal and draft002 text are unchanged. Reports001/002, their generators, '
            'drafts, and all game/font files remain untouched.\n')
    text = text.replace('\n\n**Conditional', note+'\n**Conditional', 1)
    text += '\nReproduce this corrected report: `python -B workspace/scripts/report_biography_font_layout_003.py --verify`.\n'
    return text.encode('utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args = parser.parse_args()
    data = output()
    if args.verify:
        assert OUT.read_bytes() == data
    else:
        with OUT.open('xb') as file:
            file.write(data)
        assert OUT.read_bytes() == data
    print(json.dumps(dict(verified=args.verify,report=str(OUT.relative_to(ROOT)),sha256=hashlib.sha256(data).hexdigest(),data_unchanged=True)))
