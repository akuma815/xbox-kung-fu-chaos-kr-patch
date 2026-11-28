from inspect import *
W=Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
pins={n:sha((W/n).read_bytes()) for n in ['REPORT.md','evidence_pinned.json','evidence.py','inspect.py']}
cur=next((ROOT/'build/poc_integrated_1010_009').glob('*.iso'))
with cur.open('rb') as f:f.seek(91541504);current=f.read(len(b))
ranges=[('normalize_member',0x1a27c0,0x1a28a6),('resident_iterator',0x1a54b0,0x1a5583),('archive_family_hashes',0x194be0,0x194c85),('archive_iterator',0x194c90,0x194d16),('acquire_archive_reference',0x194ba0,0x194bdc),('find_archive_parent',0x194ae0,0x194b42),('resident_release',0x1a2730,0x1a27bd),('resident_list_teardown',0x1a96a0,0x1a973b),('level_audio_registration',0x1a4c50,0x1a4ccb),('level_load_caller',0x15e561,0x15e594),('stream_file_seek',0x1a2b40,0x1a2bb9),('stream_constructor',0x1a9420,0x1a9484),('voice_stop_and_done',0x1a2960,0x1a29cb),('audio_manager_teardown',0x1a42d0,0x1a441d),('stop_all_streams',0x1a7a80,0x1a7ac4),('voice_worker',0x1a2530,0x1a256f),('strrchr',0x208e70,0x208e9d),('strstr',0x208480,0x208505),('stream_voice_setup',0x1a2a30,0x1a2af8),('stream_file_close',0x1a2bc0,0x1a2c19)]
e={'scope':'bounded static addendum; no runtime or product changes','frozen_prior_sha256':pins,'source_xbe_sha256':sha(b),'current009_xbe_sha256':sha(current),'ranges':[],'tables':[],'member_checks':[]}
for name,a,z in ranges:
 raw=b[off(a):off(z)];e['ranges'].append(dict(name=name,va_start=hex(a),va_end_exclusive=hex(z),file_offset=off(a),sha256=sha(raw),iso009_equal=raw==current[off(a):off(z)],hex=raw.hex(),disassembly=dis(a,z)))
for name,a,n in [('stream_voice_vtable',0x2db78c,60),('archive_family_formats',0x34f93c,16),('wav_extension',0x2dbb70,5)]:
 raw=b[off(a):off(a)+n];e['tables'].append(dict(name=name,va=hex(a),file_offset=off(a),sha256=sha(raw),hex=raw.hex(),iso009_equal=raw==current[off(a):off(a)+n]))
def h(s):
 v=0
 for c in s.encode('ascii'):v=(v*129+c)&0xffffffff
 return v
old=json.loads((W/'evidence_pinned.json').read_text());archive=old['sample_archive']
with next((ROOT/'original').glob('*.iso')).open('rb') as f:f.seek(22917120);data=f.read(391168)
assert sha(data)==archive['sha256']
for m in archive['members']:
 if 'ang_outro_4star_' not in m['name']:continue
 full=m['name'];bare=full.rsplit('\\',1)[1].split('.wav',1)[0][:31]
 record=data[m['record_offset']:m['record_offset']+28];words=struct.unpack('<7I',record)
 assert words[0]==h(full)
 assert struct.unpack_from('<H',record,20)[0]==8
 assert data[m['record_offset']+words[1]:data.index(0,m['record_offset']+words[1])].decode()==full
 assert words[2]*2048==m['offset']
 assert sha(data[m['offset']:m['offset']+m['size']])==m['sha256']
 e['member_checks'].append(dict(full_name=full,bare_name=bare,bare_length=len(bare),resident_hash=hex(h(bare)&0x3fffffff),archive_full_hash=hex(h(full)),record_offset=m['record_offset'],record_words=words,record_type=8,member_iso_offset=m['iso_offset'],member_size=m['size'],member_sha256=m['sha256']))
assert all(x['iso009_equal'] for x in e['ranges']+e['tables'])
s=json.dumps(e,indent=2)+'\n';dest=W/'bridge_evidence_002.json'
if '--check' in sys.argv:assert dest.read_text()==s
else:
 with dest.open('x') as f:f.write(s)
print('PASS: bridge hashes, exact member directory type/name/sector, original/current009 code and table equality, frozen prior pins; '+str(len(ranges))+' code ranges')


