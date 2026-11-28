from pathlib import Path
O=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\graphics_text_population_002')
exec((O/'trace_priority.py').read_text(encoding='utf-8-sig').split('for name in')[0])
rows=[]
for v in range(0x35d600,0x35d900,4):
 p=off(v);z=u(p);q=off(z)
 if q is not None and b[q:q+4]==b'hud_':rows.append(dict(pointer_va=hex(v),texture=b[q:b.index(0,q)].decode(),preceding_dword=u(p-4),next_float=struct.unpack_from('<f',b,p+4)[0]))
print(json.dumps(rows,indent=2));(O/'hud_table_neighbors.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
