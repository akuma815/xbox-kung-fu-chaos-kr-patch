"""In-memory negative controls against the actual final delta validator. No ISO mutation."""
import copy

def run(builder,assets,fs,plan):
 b=builder;rejected=[];archive_counts={}
 def reject(n,fn):
  try:fn()
  except (ValueError,KeyError):rejected.append(n);return
  raise ValueError('negative accepted '+n)
 tree=plan['expected_filesystem']
 for archive,info in plan['new_native_results'].items():
  e=tree[archive]
  with b.BASE.open('rb') as f:f.seek(e['offset']);base=f.read(e['size'])
  out=assets[archive];writes=info['delta_writes'];allowed={w['offset']:w['writer'] for w in writes}
  b.ck(b.v8.validate_writes(base,writes,allowed)==out,'actual allowed reconstruction')
  reject(archive+':overlapping_writer',lambda:b.v8.validate_writes(base,writes+[writes[0]],allowed))
  bad=copy.deepcopy(writes);bad[0]['before_hex']='ff'*16
  reject(archive+':stale_preimage',lambda:b.v8.validate_writes(base,bad,allowed))
  reject(archive+':omitted_selected_block',lambda:b.v8.delta(base,out,0,writes[1:]))
  reject(archive+':truncation',lambda:b.v8.delta(base,out[:-1],0,writes))
  reject(archive+':extra_EOF',lambda:b.v8.delta(base,out+b'\0',0,writes))
  member='global_en.txd' if archive=='global_en.group' else b.DN
  members=b.comp.jam.parse(base,info['profile']);m=members[member];ns=b.comp.natives(m['data'])
  tests=[('JAM_header',0),('JAM_directory',m['record']+8),('JAM_padding',m['offset']+m['size'])]
  for n,(s,e2) in ns.items():tests.append((n+':header',m['offset']+s))
  if archive==b.DOJO:
   for n,(s,e2) in ns.items():tests.extend([(n+':protected_top',m['offset']+s+92),(n+':protected_bottom',m['offset']+s+12380)])
  else:
   for n,m2 in members.items():
    if n!=member:tests.append(('sibling:'+n,m2['offset']))
  for n,o in tests:
   b.ck(o<len(out),'fault bound');bad=bytearray(out);bad[o]^=1
   reject(archive+':'+n,lambda bad=bad:b.v8.delta(base,bytes(bad),0,writes))
  if archive=='global_en.group':
   for family,path in [('lifeup','lifeup_shared_native_001/global_en.group'),('donkey','donkey_feedback_native_001/candidate_001/global_en.group')]:
    lost=(b.R/'work'/path).read_bytes();reject('whole_'+family+'_loses_other_HUD',lambda lost=lost:b.v8.delta(base,lost,0,writes))
  archive_counts[archive]=len(tests)
 # Non-selected final file regions must be rejected by the same full-image delta path.
 probes=[]
 for n,e in tree.items():
  if e['kind']!='directory' and (n.lower().endswith('.xbe') or n==plan['png_path'] or n.lower().endswith('.wmv')):probes.append((n,e['offset']))
 probes.extend([('XDVDFS_descriptor',0x10000),('EOF_last_byte',plan['output_size']-1)])
 for n,o in probes:
  with b.BASE.open('rb') as f:f.seek(o);x=f.read(1)
  b.ck(len(x)==1,'fault source read');reject(n,lambda x=x,o=o:b.v8.delta(x,bytes([x[0]^1]),o,plan['delta012_writes']))
 return dict(status='PASS',in_memory_only=True,controls=len(rejected),rejected=rejected,archive_mutations=archive_counts,actual_validator='v8.validate_writes and v8.delta used by final verification')
