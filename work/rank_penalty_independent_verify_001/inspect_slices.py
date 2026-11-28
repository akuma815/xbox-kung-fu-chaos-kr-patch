from verify_candidate import *
add=js('work/hud_graphics_consumer_context_addendum_001/evidence.json');ctx=js('work/hud_graphics_consumer_context_001/context.json')
for q in add['evidence']+list(ctx['evidence'].values()):
 off=q['file_offset'];raw=bytes.fromhex(q['raw_hex']);print(q.get('name',str(off)),off,len(raw),xbe[off:off+len(raw)]==raw,orig[off:off+len(raw)]==raw)
