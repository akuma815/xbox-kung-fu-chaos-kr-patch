f=P/'analyze.py'
s=f.read_text(encoding='utf-8-sig')
s=s.replace("('allocator_aliases',0x208310,0x208336)","('allocator_aliases',0x208310,0x208336),('allocator_rounding',0x208c74,0x208cc7)")
s=s.replace("# Preserve source alias byte evidence regardless of field naming.","""# Current development INF comparisons; these are read-only inputs, never adopted.
for rel in ['work/expanded_text_resources_005/strings.inf','work/text_ui_candidate_001/strings.inf','work/ui667_resource_candidate_004/strings.inf']:
 if not (R/rel).exists():continue
 raw=read(rel)
 for added in [False,True]:
  data=raw+(line if added else b'')
  for tail_name,tail in [('zero',[0]*12),('crlf',[13,10]*6)]:
   out=parse(data,tail);vals=out.pop('values');out.pop('writes')
   if added:assert vals[kh(words('KRSC1'))]==payload
   results.append({'input':rel,'added':added,'tail_fixture':tail_name,'file_bytes':len(data),'table_exact':vals.get(kh(words('KRSC1')))==payload if added else None,**out})
# Preserve source alias byte evidence regardless of field naming.""")
s=s.replace("print('row sample',rows[0])",'')
s=s.replace("print(json.dumps({'table':result['table'],'tests':results},indent=2))","print(json.dumps({'table':result['table'],'test_count':len(results),'current':[{k:v for k,v in r.items() if k!='out_of_extent_read_words'} for r in results if 'input' in r]},indent=2))")
f.write_text(s,encoding='utf8')
