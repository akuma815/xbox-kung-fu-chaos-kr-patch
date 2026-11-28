from pathlib import Path
import json,sys
W=Path(__file__).resolve().parent
alloc=[dict(role='text',size=0x6c,site='0x138068',nullable_inside_native=True),dict(role='UTF16 copy including NUL',size=12,site='0x136BC7',nullable_inside_native=True)]
for i,c in enumerate('자막 확인'):
 alloc.append(dict(role=f'glyph{i}:{c}',size=0x118,site='0x136CA0',nullable_inside_native=True))
 for layer in ['foreground','shadow']:alloc.append(dict(role=f'glyph{i}:{layer}:geometry',size=0x68,site='0x388B3',nullable_inside_native=True))
 alloc.append(dict(role=f'glyph{i}:list-node',size=0x10,site='0x136D01',conditional='only if global node pool empty',nullable_inside_native=True))
alloc.append(dict(role='text-manager-list-node',size=0x10,site='0x1380B0',conditional='only if global node pool empty',nullable_inside_native=True))
assert len(alloc)==23 and sum(a['size'] for a in alloc)==2656
# Concrete owned-arena proposal; this is a memory layout, not a native constructor.
slots=[];cursor=0
def slot(role,n):
 global cursor
 cursor=(cursor+15)&~15;slots.append(dict(role=role,offset=cursor,size=n));cursor+=n
slot('owner state and event identity',64);slot('text object',0x6c);slot('literal UTF16 with NUL',12);slot('texture-owner record (native sprite-layout fields; not drawn)',0x78)
for i in range(5):
 slot(f'glyph{i}',0x118);slot(f'glyph{i}:foreground geometry',0x68);slot(f'glyph{i}:shadow geometry',0x68);slot(f'glyph{i}:private list-node',0x10)
size=(cursor+15)&~15
for a,b in zip(slots,slots[1:]):assert a['offset']+a['size']<=b['offset']
assert size==2960
out={'scope':'exact allocation sites for five code units; counts exclude any unproven resource-library allocation on exceptional native paths','literal':'자막 확인','native_glyph_nodes':5,'visible_hangul_glyphs':4,'queue_entries':10,'sprite_flags':'0x147','sprite_geometry_branch':'bit0x10 clear -> 0x68 allocation; bit0x100 set and bit0x400 clear -> dereference allocation before returning','allocations':alloc,'max_heap_calls':23,'minimum_heap_calls_if_six_pool_hits':17,'max_requested_payload_bytes':2656,'native_ownership':{'ABC_resource_word_increments':1,'texture_sprite_records':10,'primary_ref_increments_if_found':10,'secondary_ref_increments_if_found':10,'caveat':'conditional parent-resource increments when found texture has zero refcount and dependent type; not assumed harmless'},'proposed_private_arena':{'bytes':size,'alignment':16,'slots':slots,'runtime_allocations_if_section_storage_adopted':0,'alternative_heap_owner_allocations':1,'adopted':False,'manager_registration':False,'native_factory_or_constructor_called':False,'native_destructor_called':False,'texture_ownership':'one separate owner acquires primary/secondary; all ten drawn sprites borrow those references; release only owner, never per-glyph native destructor','ABC_ownership':'specialized builder owns one explicit checked acquire/release, does not invoke native constructor increment or compensate unknown native accounting','publication':'only after complete preflight, initialization, layout and resource acquisition; failed preflight leaves native state unchanged','unproved':'complete field-equivalent allocation-free object builder, resource stability/rollback, CPU ABI, machine code and executable placement'}}
s=json.dumps(out,ensure_ascii=False,indent=2)+'\n';p=W/'allocation_plan.json'
if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==s
else:
 with p.open('x',encoding='utf-8') as f:f.write(s)
print('PASS allocation ledger: 23 worst-case calls / 2656 bytes; private arena layout 2960 bytes')
