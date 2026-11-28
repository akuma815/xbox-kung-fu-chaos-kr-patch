import pathlib,json,collections
W=pathlib.Path('work/remaining_translation_inventory_001');d=json.loads((W/'text_held_105.json').read_bytes())
for r in d['records']:
 if r['category']!='drafted_unknown_consumer_or_font_route':continue
 k=r['key']
 if k.startswith('LOCK_COMBAT_'):specific='Property descriptor lookup is not proof of an INF display route; separate *_S labels exist.'
 elif '_TEAM_' in k:specific='Short team keys have a joined enum route; this FULL key does not inherit it.'
 elif k=='IDS_TRAIN_WOOD_SUB':specific='WOOD1/WOOD2 formatted producers cannot generate this generic WOOD key.'
 elif k=='IDS_ACTION_TITLE':specific='Controller action labels/icons are joined, but not this Actions heading.'
 elif k=='IDS_INSTRUCT_TITLE':specific='Instruction composition is traced; Get Ready heading producer/font is not.'
 elif k=='IDS_C_RESULTS_LIFE_STAR':specific='Closing grade/life labels are joined, but Stars Mean Lives caption is not.'
 elif k in ['IDS_ATTRACT_CONTROLLER','IDS_CHAR_SUBTITLE_INSERT']:specific='Nearby ATTRACT_BUTTON and ADD_PLAYER/ADD_CPU consumers are different keys.'
 elif k=='LOCK_ONLINE':specific='Descriptor registration and generic getter exist; a concrete current widget producing this text is unjoined.'
 elif 'RETIRE' in k or 'ONLINE' in k:specific='Bounded scans have not established a live menu/producer; source SPECAIL spelling preserved.'
 else:specific='Actual key-to-text-object and font/style consumer is unjoined; button/lock naming alone is insufficient.'
 r['specific_hold_reason']=specific
(W/'text_held_105.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
g=json.loads((W/'graphics_physical_inventory_1737.json').read_bytes());remaining=[]
for x in g:
 t=x['identity'];rv=x['visual_review'];cl=rv.get('visual_class','');container=x['source_asset']['container']
 if x['status009'].startswith('original') and not cl.startswith('no_obvious'):
  remaining.append({'asset_index':t['asset_index'],'texture_ordinal':t['texture_ordinal'],'name':t['name'],'container':container,'member':x['source_asset']['member'],'original_native_sha256':t['struct_sha256'],'visual_class':cl,'transcription':rv.get('transcription'),'locale':'de_fr_variant' if '_de.' in container or '_fr.' in container else 'en_or_common','caution':'Unchanged physical candidate, not automatically a required prose translation. Symbols, fonts, autographs, microtext and unresolved reachability retain separate decisions.'})
(W/'remaining_graphics_candidates.json').write_text(json.dumps(remaining,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
