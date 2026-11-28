from pathlib import Path
import json,struct,hashlib,runpy
P=Path.cwd();O=P/'work/global_ending_speech_inventory_001'
x=runpy.run_path(str(P/'work/closing_speech_path_001/inspect.py'));xb=x['b'];off=x['off'];sha=lambda b:hashlib.sha256(b).hexdigest()
def cs(v):
 o=off(v);return xb[o:xb.index(0,o)].decode('ascii')
def poly(s):
 h=0
 for c in s.encode('ascii'):h=(h*129+c)&0xffffffff
 return h
def save(n,v):(O/n).write_text(json.dumps(v,indent=2),encoding='utf8')
a=next(x for x in json.loads((P/'work/remaining_text_population_001/stream_metadata.json').read_text()) if x['path']=='global_en.streams')
inv=json.loads((P/'work/remaining_translation_inventory_001/media_and_other_populations.json').read_text(encoding='utf-8-sig'))['disc_entries'];entry=next(x for x in inv if x['path']==a['path'])
iso=P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
with iso.open('rb') as f:
 f.seek(entry['directory_entry_offset']);dr=f.read(14+len(a['path']));assert dr[14:].decode()==a['path'] and struct.unpack_from('<II',dr,4)==(entry['sector'],a['bytes'])
 f.seek(a['iso_offset']);b=f.read(a['bytes'])
start,length=struct.unpack_from('<II',b,4);count=struct.unpack_from('<I',b,0x220)[0];assert count==485 and start+length==len(b)
records=[]
for i in range(count):
 r=0x22c+i*28;w=struct.unpack_from('<7I',b,r);n=r+w[1];name=b[n:b.index(0,n)].decode('ascii');m=a['members'][i]
 assert m['name']==name and w[0]==poly(name) and w[2]*2048==m['offset'] and w[3]==m['size'] and r==m['record_offset']
 records.append(dict(**m,index=i,record_words=list(w)))
q=0x22c+count*28;fc=struct.unpack_from('<I',b,q)[0];q+=4;folders=[]
for i in range(fc):
 h,unk,n=struct.unpack_from('<3I',b,q);ids=list(struct.unpack_from('<'+'I'*n,b,q+12));assert all(j<count for j in ids)
 folders.append(dict(offset=q,hash=h,unknown=unk,count=n,member_indices=ids));q+=12+4*n
rows=[];selected=[]
for i in range(6):
 v=0x364c10+i*20;w=struct.unpack_from('<5I',xb,off(v));token,folder,prefix=map(cs,w[:3]);f=next(t for t in folders if t['hash']==poly(folder));members=[records[j] for j in f['member_indices']];assert all(m['name'].rsplit('\\',1)[0]==folder for m in members)
 expected=[prefix+f'{j:02d}' for j in range(1,f['count']+1)];assert sorted(m['name'].rsplit('\\',1)[-1][:-4] for m in members)==expected
 row=dict(table_va=hex(v),token=token,folder=folder,prefix=prefix,initial_count=w[3],initial_counter=w[4],folder_record=f,generated_names=expected);rows.append(row)
 for m in members:
  raw=b[m['offset']:m['offset']+m['size']];assert struct.unpack_from('<H',b,m['record_offset']+20)[0]==8 and raw[:4]==b'RIFF' and raw[8:12]==b'WAVE' and struct.unpack_from('<I',raw,4)[0]+8==len(raw)
  pos=12;chunks=[]
  while pos+8<=len(raw):
   tag=raw[pos:pos+4].decode('ascii');size=struct.unpack_from('<I',raw,pos+4)[0];chunks.append(dict(tag=tag,offset=pos+8,size=size));pos+=8+size+(size%2)
  assert pos==len(raw);fmt=next(c for c in chunks if c['tag']=='fmt ');form=struct.unpack_from('<HHIIHHHH',raw,fmt['offset']);assert form==(105,1,22050,12403,36,4,2,64)
  data=next(c for c in chunks if c['tag']=='data');assert data['size']%36==0;samples=data['size']//36*64
  selected.append(dict(**m,token=token,scope='additional_3_4_5_star' if i<3 else 'separate_lower_grade_or_lost_lives',sha256=sha(raw),resident_hash=hex(poly(m['name'].rsplit('\\',1)[-1][:-4])&0x3fffffff),riff_size=len(raw),chunks=chunks,format=dict(tag=105,codec='Xbox IMA ADPCM',channels=1,sample_rate=22050,average_bytes_per_second=12403,block_align=36,bits_per_sample=4,samples_per_block=64),encoded_samples=samples,encoded_seconds=samples/22050,duration_basis='data bytes / 36-byte block * 64 samples / 22050; no decode or playback; not audible or runtime timing'))
ranges=[(0xb4718,0xb4758),(0xb6070,0xb6480),(0x12d0c0,0x12d260),(0x194d20,0x194da3),(0x194a20,0x194a52),(0x1a4c50,0x1a4cb1)]
xe=next(t for t in inv if t['path']=='default.xbe');baseline=P/'build/poc_integrated_1014_014/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_Dev_014.iso'
code=[]
with iso.open('rb') as f,baseline.open('rb') as g:
 for l,h in ranges+[(0x364c10,0x364cb8),(0x12d260,0x12d278)]:
  data=xb[off(l):off(h)];f.seek(xe['offset']+off(l));g.seek(xe['offset']+off(l));assert f.read(len(data))==data and g.read(len(data))==data
  code.append(dict(va=hex(l),end=hex(h),xbe_offset=off(l),iso_offset=xe['offset']+off(l),sha256=sha(data),hex=data.hex(),baseline014_equal=True,disassembly=x['dis'](l,h) if (l,h) in ranges else None))
save('inventory.json',dict(archive=a['path'],iso_offset=a['iso_offset'],bytes=len(b),sha256=sha(b),disc_directory_record_hex=dr.hex(),archive_member_count=count,folder_count=fc,selector_rows=rows,additional_3_4_5_count=sum(m['scope']=='additional_3_4_5_star' for m in selected),members=selected,unclassified_special_folders=[dict(folder=k,count=sum(z['name'].rsplit('\\',1)[0]==k for z in records)) for k in sorted(set(z['name'].rsplit('\\',1)[0] for z in records if '\\outro_' in z['name'])) if k not in {r['folder'] for r in rows}]))
save('code_evidence.json',dict(xbe_sha256=sha(xb),source_iso_recorded_sha256='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',baseline014_recorded_sha256='0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307',whole_iso_hashes_recomputed=False,ranges=code,grade_jump_table=[hex(v) for v in struct.unpack_from('<6I',xb,off(0x12d260))]))
paths=[P/'work/remaining_text_population_001/stream_metadata.json']
for d in ['closing_speech_path_001','adventure_4star_speech_transcription_001','adventure_remaining_speech_transcription_002']:paths+=list((P/'work'/d).glob('*.md'))+list((P/'work'/d).glob('*identity.json'))
save('input_pins.json',{str(p.relative_to(P)):sha(p.read_bytes()) for p in paths})
print([(r['token'],r['folder_record']['count']) for r in rows]);print('additional duration',sum(m['encoded_seconds'] for m in selected if m['scope']=='additional_3_4_5_star'));print('inventory count',len(selected));print('grade jump', [hex(v) for v in struct.unpack_from('<6I',xb,off(0x12d260))])
