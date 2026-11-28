"""Read-only binary evidence and synthetic residency gates. Never calls game code."""
from pathlib import Path
import sys, struct, hashlib, json, copy
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
R = D.parents[1]
sys.path.insert(0, str(R / 'work/video_subtitle_path_001'))
from trace import b, off, capstone
H = lambda data: hashlib.sha256(data).hexdigest()

# Addresses are read from this exact game, not a Windows D3D COM table.
RANGES = [
    ('abc_lookup_hash', 0x194a20, 0x194a52),
    ('abc_nonacquiring_lookup', 0x194a60, 0x194add),
    ('texture_lookup', 0x19e820, 0x19e87e),
    ('texture_lookup_callback', 0x19e7f0, 0x19e818),
    ('texture_lookup_iterator', 0x1efeb0, 0x1efef2),
    ('texture_lookup_name', 0x1f00a0, 0x1f00de),
    ('texture_lookup_compare', 0x1efd20, 0x1efd69),
    ('sprite_acquire_release', 0x38950, 0x38a66),
    ('texture_addref', 0x2bac90, 0x2bacc7),
    ('texture_release', 0x2bacd0, 0x2bad1d),
    ('text_constructor', 0x136af0, 0x136de7),
    ('text_destructor', 0x136df0, 0x136e4b),
    ('glyph_constructor', 0x136150, 0x1361c8),
    ('glyph_destructor', 0x1361f0, 0x13623d),
    ('text_children_cleanup', 0x138920, 0x1389b0),
    ('literal_factory', 0x138060, 0x1380d3),
    ('sprite_draw', 0x38a70, 0x390d6),
    ('sprite_shader_1', 0x390e0, 0x39110),
    ('sprite_shader_2', 0x39110, 0x39150),
    ('sprite_submit', 0x391c0, 0x391e9),
    ('sprite_texture_stage', 0x391f0, 0x393c6),
]

def preflight(env):
    """Specification of lookup-only eligibility, NOT a native implementation.

    Callers must already establish valid resident manager/list topology and a
    synchronous lifetime boundary. A nonzero integer is not pointer validation.
    No acquisition or refcount arithmetic is performed by this model.
    """
    if not all(env.get(k) for k in ('manager', 'style3', 'resource_manager',
                                    'texture_roots_valid', 'pool',
                                    'stable_lifetime_boundary')):
        return False
    if env['style_font_index'] != 2:
        return False
    abc = env['abc'].get('fe_font_simple.abc')
    texture = env['textures'].get('fe_font_simple')
    if not abc or not abc['data'] or not texture or not texture['primary']:
        return False
    return all(abc['codes'].count(c) == 1 for c in (0xb77c, 0xc774, 0xd2b8, 0x21))

def gates(lookup_ok, abc_lifecycle_balanced=False,
          native_allocation_failures_safe=False, gpu_capture_apply_verified=False):
    create = lookup_ok and abc_lifecycle_balanced and native_allocation_failures_safe
    return {'native_text_creation_enabled': create,
            'native_text_draw_enabled': create and gpu_capture_apply_verified}

def synthetic_tests():
    valid = dict(manager=True, style3=True, resource_manager=True,
                 texture_roots_valid=True, pool=True, stable_lifetime_boundary=True,
                 style_font_index=2,
                 abc={'fe_font_simple.abc': {'data': True, 'refcount': 9,
                                            'codes': [0xb77c, 0xc774, 0xd2b8, 0x21]}},
                 textures={'fe_font_simple': {'primary': True, 'secondary': None,
                                             'refcount': 12}})
    cases = [('valid_lookup_only', valid, True)]
    for key in ('manager', 'style3', 'resource_manager', 'texture_roots_valid',
                'pool', 'stable_lifetime_boundary'):
        e = copy.deepcopy(valid); e[key] = False
        cases.append(('missing_' + key, e, False))
    for name, change in (
        ('wrong_font', lambda e: e.update(style_font_index=1)),
        ('missing_abc', lambda e: e['abc'].clear()),
        ('null_abc_data', lambda e: e['abc']['fe_font_simple.abc'].update(data=False)),
        ('missing_texture', lambda e: e['textures'].clear()),
        ('null_primary_texture', lambda e: e['textures']['fe_font_simple'].update(primary=False)),
        ('missing_glyph', lambda e: e['abc']['fe_font_simple.abc']['codes'].pop()),
        ('ambiguous_glyph', lambda e: e['abc']['fe_font_simple.abc']['codes'].append(0x21)),
    ):
        e = copy.deepcopy(valid); change(e); cases.append((name, e, False))
    for name, env, expected in cases:
        before = copy.deepcopy(env)
        assert preflight(env) is expected, name
        assert env == before, name + ': preflight mutated resource state'
    assert gates(True) == dict(native_text_creation_enabled=False,
                               native_text_draw_enabled=False)
    assert not gates(True, True, True)['native_text_draw_enabled']
    assert not gates(False, True, True, True)['native_text_creation_enabled']
    return [name for name, _, _ in cases] + ['default_gates_closed',
        'gpu_contract_required', 'lookup_required']

def collect():
    assert H(b) == 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
    iso = R / 'build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso'
    with iso.open('rb') as f:
        f.seek(91541504); current = f.read(len(b))
    assert H(current) == '1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence = []
    for name, start, end in RANGES:
        raw = b[off(start):off(start) + end - start]
        assert current[off(start):off(start) + len(raw)] == raw, name
        instructions = list(md.disasm(raw, start))
        assert sum(i.size for i in instructions) == len(raw), name
        evidence.append(dict(name=name, start=hex(start), end=hex(end),
            sha256=H(raw), unchanged_in_current009=True,
            listing=[f'{i.address:08x} {i.mnemonic} {i.op_str}'.rstrip() for i in instructions]))
    vt = [struct.unpack_from('<I', b, off(0x3098d0) + i * 4)[0] for i in range(19)]
    assert vt[2] == 0x38a70 and vt[14:] == [0x390e0, 0x39110, 0x391f0, 0x39150, 0x391c0]
    names = {}
    for label, ptr in [('abc', 0x3608d8), ('texture', 0x3608c8)]:
        addr = struct.unpack_from('<I', b, off(ptr))[0]
        a = off(addr); names[label] = b[a:b.index(b'\0', a)].decode('ascii')
    assert names == dict(abc='fe_font_simple.abc', texture='fe_font_simple')
    return dict(scope='Read-only static evidence and synthetic host model; no native calls or game artifact',
        names=names, ranges=evidence, sprite_vtable=[hex(v) for v in vt],
        synthetic_tests=synthetic_tests(), gates=gates(True),
        blocking_findings=['No matched ABC WORD+0x16 release in inspected text/glyph cleanup paths',
            'Unchecked native glyph and list-node allocation failure paths',
            'Exact GPU capture/apply wrapper not established; native sprite resets defaults rather than entry state'],
        source_unchanged=H((R / 'extracted/disc/default.xbe').read_bytes()) == H(b))

if __name__ == '__main__':
    result = collect()
    raw = (json.dumps(result, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    target = D / 'residency_evidence.json'
    if '--check' in sys.argv:
        assert target.read_bytes() == raw
    else:
        with target.open('xb') as f: f.write(raw)
    print(json.dumps({'range_checks': len(result['ranges']),
        'synthetic_tests': len(result['synthetic_tests']), 'gates': result['gates'],
        'source_unchanged': result['source_unchanged']}))
