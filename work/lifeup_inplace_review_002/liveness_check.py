exec((__import__('pathlib').Path(__file__).parent/'review.py').read_text())
# Mechanically check assumptions used to reuse ECX rather than reload geometry.
ii=list(md.disasm(b[off(0x13128f):off(0x131325)],0x13128f))
assert ii[0].mnemonic=='mov' and ii[0].op_str=='ecx, dword ptr [eax + 0x50]'
assert all('ecx' not in [i.reg_name(r) for r in i.regs_access()[1]] for i in ii[1:])
assert all(i.mnemonic not in ['call','jmp','ret'] and not i.mnemonic.startswith('j') for i in ii)
post=list(md.disasm(b[off(0x13132a):off(0x131344)],0x13132a))
assert [i.mnemonic for i in post]==['mov','mov','mov','mov','mov','inc','pop','pop','add','ret']
assert all(i.mnemonic in ['mov','inc','pop','add','ret'] for i in post)
# Producer uses only flag-transparent instructions between TEST and first JE.
p=assembled['producer']['instructions']; t=next(k for k,i in enumerate(p) if i['text']=='test al, al');j=next(k for k,i in enumerate(p[t+1:],t+1) if i['text'].startswith('je '))
assert all(i['text'].split()[0] in ['pushal','mov','push','pop'] for i in p[t+1:j])
res={'draw_ECX_geometry_definition':'13128F','ECX_writes_before_hook':0,'control_transfers_between_definition_hook':0,'draw_flags_dead_until_epilogue':True,'producer_latch_flags_preserved_until_half_choice':True,'producer_continuation_live_values':{'ECX':'1.0 bit pattern, used energy clamp and life notification','EDI':'actor, both effect paths','EBX_EBP':'ABI preserved, unchanged source','ESP':'restored S','EAX_EDX':'defined before use on either effect path; candidate nevertheless preserves exact source values','ESI':'source epilogue restores caller ESI; candidate nevertheless preserves owner until epilogue'},'draw_live_values':{'ECX':'geometry, consumed13132A before overwrite13132D','EDX':'Z position consumed13132A','ESI':'owner used131330','EBX_EBP':'ABI preserved','EDI':'restored from existing stack pop13133C','EAX':'original load output required13132D/131333/131339'},'flags':'Producer final same TEST of saved AL reproduces defined flags; AF undefined on TEST in both. Other flags unaffected. Draw no flag consumer before INC then ADD; ADD defines arithmetic return flags. No x87/SSE in added code.'}
(W/'liveness_checks.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
