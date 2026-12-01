"""Insert '\\n' (literal backslash + n, the game's newline token) into each Korean line so that
every row fits the 640 px HUD layout width with margin. Widths: final SIMPLE ABC advances x 0.9
(STYLE_HUD_SUBTITLE scale). Break only at spaces; prefer right after . ! ? , punctuation.
Output: out/lines.json"""
import json, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DRAFTS = [ROOT / 'workspace/text/translation' / n for n in ('director_intro_speech_draft_001.json', 'director_speech_draft_002.json', 'director_speech_draft_003.json', 'character_speech_draft_001.json')]


def all_lines():
    out = []
    for p in DRAFTS:
        out += [l for l in json.loads(p.read_bytes())['lines'] if l['ko'].strip()]
    ids = [l['id'] for l in out]
    assert len(ids) == len(set(ids)), 'duplicate ids across drafts'
    return out
ABC = HERE / 'out/glyphs/fe_font_simple.abc'
SCALE, LIMIT = 1.0, 600.0   # v2: STYLE_HUD_SUBTITLE FontScale 1.0 (pixel-exact Galmuri11); box = text + 20 px <= 640

b = ABC.read_bytes(); n = struct.unpack_from('<I', b, 24)[0]
ADV = {}
for i in range(1, n):
    o = 28 + 24 * i; l, w, adv, c = struct.unpack_from('<hhhH', b, o + 16); ADV[c] = l + adv


def width(s):
    return SCALE * sum(ADV[ord(c)] for c in s)


def split(text, rows):
    """Best split into `rows` rows at spaces: minimise widest row, small bonus after punctuation."""
    sp = [i for i, c in enumerate(text) if c == ' ']
    best = None
    def rec(start, k, acc, cuts):
        nonlocal best
        if k == 1:
            parts = acc + [text[start:]]
            ws = [width(p) for p in parts]
            # feasible (all rows <= LIMIT) first; then prefer breaks after punctuation; then balance
            score = (10000 if max(ws) > LIMIT else 0) + max(ws) - sum(150 for c in cuts if text[c - 1] in '.!?,')
            if best is None or score < best[0]:
                best = (score, parts, ws)
            return
        for i in sp:
            if i > start:
                rec(i + 1, k - 1, acc + [text[start:i]], cuts + [i])
    rec(0, rows, [], [])
    return best


# v7: speaker label in front of every line (stacked subtitles need to say who is talking)
LABEL = {'ang': '감독', 'mon': '스님', 'cap': '캡틴', 'chi': '손오공', 'cho': '촙', 'lam': '쇼-유', 'luc': '루시',
         'nin': '닌자', 'spa': '캔디', 'ste': '팅', 'xui': '쉬'}
# v13: island scene lines (*_sto_*, *_var_*) are shown with STYLE_PAYOFF_INTRO_OUTRO (FontScale 1.5) when the
# composite holds only such lines (user 2026-12-01: epilogue subtitles too small) -> lay them out at that scale.
BIG_KINDS, BIG_SCALE = ('sto', 'var'), 1.5
out = []
for l in all_lines():
    t = LABEL[l['id'][:3]] + ': ' + l['ko']
    SCALE = BIG_SCALE if l['id'].split('_')[1] in BIG_KINDS else 1.0
    if width(t) <= LIMIT:
        parts, ws = [t], [width(t)]
    else:
        for rows in (2, 3, 4, 5):
            _, parts, ws = split(t, rows)
            if max(ws) <= LIMIT:
                break
    assert max(ws) <= LIMIT, (l["id"], ws)
    out.append(dict(id=l['id'], scale=SCALE, rows=parts, widths=[round(w, 1) for w in ws], value='\\n'.join(parts)))
(HERE / 'out/lines.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('rows:', {k: sum(1 for o in out if len(o['rows']) == k) for k in (1, 2, 3, 4, 5)}, 'max width', max(max(o['widths']) for o in out),
      'big lines', sum(1 for o in out if o['scale'] != 1.0), 'big rows', {k: sum(1 for o in out if o['scale'] != 1.0 and len(o['rows']) == k) for k in (1, 2, 3, 4, 5)})
