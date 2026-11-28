import sys,json,struct,re
sys.dont_write_bytecode=True
import verify as q
R,W=q.R,q.W
ck,J,H,fh,put=q.ck,q.J,q.H,q.fh,q.put
freeze=J('work/integrated_development_image_014/PACKAGE_FREEZE.json');pins={}
for p,d in freeze['files'].items():
 if p.endswith('.iso'):continue
 ck((R/p).stat().st_size==d['bytes'] and fh(R/p)==d['sha256'],'producer frozen file '+p);pins[p]=d['sha256']
raw=(W/'global_en.group.actual').read_bytes();m=q.jam(raw);a,z,_=m['fe_font_simple.abc'];abc=raw[a:z];n=struct.unpack_from('<I',abc,24)[0];ck(n==998 and len(abc)==28+24*n,'ABC population');rr=[struct.unpack_from('<4f3hH',abc,28+24*i) for i in range(n)];glyphs={r[-1]:r for r in rr[1:]};a,z,_=m['strings.inf'];rs=q.records(raw[a:z]);sel=J('workspace/text/translation/combat_lock_development_selection_001.json');F=lambda v:struct.unpack('<f',struct.pack('<f',v))[0];metrics=[]
for e in sel['entries']:
 t=rs[e['source_key']]['value'];ck(t==e['draft_text'],'actual extracted wording');missing=set(map(ord,t))-set(glyphs);ck(not missing,'actual glyph coverage');advance=sum(glyphs[ord(c)][4]+glyphs[ord(c)][6] for c in t);width=F(advance*F(.8));ck(advance==e['metrics']['unscaled_advance'] and width==e['metrics']['width'],'float32 actual ABC metrics');metrics.append(dict(key=e['source_key'],missing=[],advance=advance,width=width))
a,z,_=m['fontstyle.txt'];style=raw[a:z].decode('cp1252');subtitle=re.search(r'CFontStyleTemplate STYLE_SUBTITLE\s*\{[^}]*\}',style)[0];ck('FONT_SIMPLE' in subtitle and 'FontScale ( 0.8 )' in subtitle,'actual inherited style')
audit=J('work/integrated_development_image_014/additive_route_authority_014.json');held={r['id'] for r in J('work/remaining_translation_inventory_001/text_held_105.json')['records']}-{e['id'] for e in sel['entries']};allids={r['id'] for r in J('workspace/text/source/global_en_strings.json')['records']};ck(audit['selection']==sel and set(audit['held_ids'])==held and set(audit['selected_ids'])==allids-held and len(audit['selected_ids'])==1014 and len(audit['held_ids'])==101,'additive exact selection partition');ck(fh(R/audit['base_audit'])==audit['base_sha256'],'audit018 remains unchanged');ck(audit['drafted_known']==1014 and audit['drafted_unknown']==18 and audit['runtime']=='NOT_RUN' and audit['release_eligible'] is False and audit['human_final_approval'] is False,'additive limits');put('supplemental.json',dict(producer_file_pins=pins,actual_inherited_font_metrics=metrics,actual_STYLE_SUBTITLE=subtitle,additive_authority_top_level=list(audit),runtime='NOT_RUN',human_final_approval=False,release_ready=False));print('SUPPLEMENTAL PASS',len(pins))
