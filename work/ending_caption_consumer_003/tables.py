import find_candidates as f
m=f.m
print('scheduler:')
for i in range(24):print(i, [hex(x) for x in m.struct.unpack_from('<4I',m.b,m.off(0x34fed0)+i*16)])
print('closing vtable:')
for i in range(12):print(hex(i*4),hex(m.struct.unpack_from('<I',m.b,m.off(0x3083a8)+i*4)[0]))
