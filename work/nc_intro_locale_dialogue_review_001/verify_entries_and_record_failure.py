import pathlib,json,struct,hashlib
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_locale_dialogue_review_001'
j=json.loads((P/'work/analysis/disc_inventory.json').read_text()); rows=[]
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 for e in j['entries']:
  if e['path'] not in ['video/nc_intro_en.wmv','video/nc_intro_de.wmv','video/nc_intro_fr.wmv']:continue
  f.seek(e['directory_entry_offset']);head=f.read(14);left,right,sector,size,attr,n=struct.unpack('<HHIIBB',head);name=f.read(n);assert sector==e['sector'] and size==e['size'] and name.decode()==e['path'].split('/')[-1]
  rows.append({'entry':e,'directory_entry_raw_hex':(head+name).hex(),'manifest_fields_match':True})
(O/'disc_entry_verification.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
(O/'de_failure.json').write_text(json.dumps({'status':'aborted_no_retry','stage':'Fourth segment console print after inference generated segment; rows had not been persisted','reason':'UnicodeEncodeError cp949 cannot encode U+00E4','one_pass_used':True,'target_clause_recovered':False,'retained_stdout_segments':[{'start':0.0,'end':3.02,'text':' Vielleicht ihr Fragen, warum weltbeste Regisseur euch hat gelufen her?'},{'start':3.36,'end':4.42,'text':' Dumme Schauspieler!'},{'start':4.48,'end':7.54,'text':' Heute ich mache ein Comeback mit Kung Fu Chaos!'}],'fourth_segment_known_timing_only':[8.3,11.38],'note':'Verbatim stdout recovered from tool output. Full hypotheses/word tokens were lost; no reconstructed target text, retry, or listening claim.'},indent=2,ensure_ascii=False),encoding='utf-8')
