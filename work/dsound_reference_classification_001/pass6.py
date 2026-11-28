from classify import *
dump(0x25470a,0x25476f)
idx=struct.unpack_from('<'+str(61*31)+'H',b,off(0x26a9c8))
print('LOOKUP',len(idx),min(idx),max(idx),hex(0x26a9c8+len(idx)*2),'coefficient end',hex(0x259408+(max(idx)+2)*32),'target pair',1578)
print('MATCH',[(k//31,k%31,v) for k,v in enumerate(idx) if v in (1578,1579)])
print('INDEXparities',set(x%2 for x in idx),'distinct',len(set(idx)))
for a in [0x265948,0x265968,0x265988,0x26a988,0x26a9a8]:print(hex(a),b[off(a):off(a)+32].hex())
