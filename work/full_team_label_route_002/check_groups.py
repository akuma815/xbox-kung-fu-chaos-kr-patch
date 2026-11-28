exec(open('work/full_team_label_route_002/probe_streams.py').read().split("print('header'")[0])
def h(s):
 v=0
 for c in s.encode():v=(v*129+c)&0xffffffff
 return v
prefixes=[f'front_end\\director\\status\\{x}' for x in ['red','green','blue','yellow']]+['front_end\\director\\bat_result\\team','front_end\\director\\champ_result\\team']
o=0x22c+28*struct.unpack_from('<I',sb,0x220)[0];count=struct.unpack_from('<I',sb,o)[0];o+=4
for _ in range(count):
 hv,unk,num=struct.unpack_from('<3I',sb,o);ids=struct.unpack_from('<'+str(num)+'I',sb,o+12)
 if hv in map(h,prefixes):
  print('group',hex(o),next(p for p in prefixes if h(p)==hv),unk,ids)
  for i in ids:
   v=struct.unpack_from('<7I',sb,0x22c+28*i);w=sb[v[2]*2048:v[2]*2048+v[3]];q=12;ch=[]
   while q<len(w):
    tag=w[q:q+4];l=struct.unpack_from('<I',w,q+4)[0];ch.append((q,tag,l));q+=8+l+(l&1)
   print(i,len(w),ch,'end',q,'riff',struct.unpack_from('<I',w,4)[0]+8)
 o+=12+num*4
print('vtable',[hex(u(off(0x2db78c)+i*4)) for i in range(14)])
print("spch50", sb[1061*2048+33176:1061*2048+33244].hex())
