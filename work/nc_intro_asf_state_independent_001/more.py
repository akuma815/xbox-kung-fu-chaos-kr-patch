exec((O/'audit_independent.py').read_text().split('ranges=')[0])
for name,a,z in [('delivery_full',0x28a000,0x28ad20),('read_callback',0x285b21,0x285d00),('stream_map',0x28634d,0x286400)]:
 ins=list(cs.disasm(data(a,z),a));(O/(name+'.txt')).write_text('\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ins))
