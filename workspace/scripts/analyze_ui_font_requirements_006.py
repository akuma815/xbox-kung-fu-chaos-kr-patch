"""170-draft font membership audit against fixed expanded132 standalone assets."""
from pathlib import Path
import json,hashlib,struct,re,copy,capstone
R=Path(__file__).resolve().parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
def rep(s):
 s=''.join(sorted(set(s)));h=''.join(c for c in s if '\uac00'<=c<='\ud7a3');return dict(characters=s,codepoints=[f'U+{ord(c):04X}' for c in s],count=len(s),hangul_syllables=h,hangul_count=len(h))
def main():
 snapshots={}
 def read(p):
  p=str(p).replace('\\','/');b=(R/p).read_bytes();snapshots[p]=sha(b);return b
 def load(p):return json.loads(read(p))
 base=load('work/analysis/ui_font_requirements_005.json');read('docs/ui_font_requirements_005.md');assert base['unique_draft_count']==132
 for p,h in base['source_hashes'].items():assert sha(read(p))==h,p
 ctx=load('workspace/text/reports/ui_pause_confirm_001/context.json');draft=load(ctx['draft_path']);assert snapshots[ctx['draft_path']]==ctx['draft_sha256'];assert len(draft['entries'])==38
 review=load('work/analysis/ui_pause_confirm_review_001.json')
 for p,h in review['inputs'].items():assert sha(read(p))==h,p
 for p,h in ctx['files'].items():assert sha(read(p))==h,p
 assert len(ctx['files'])==21 and sum(len(e['references']) for e in ctx['entries'])==155
 read('docs/jam_loading_constraints_001.md');jam=load('work/analysis/jam_loading_constraints_001.json')
 xbe=read('extracted/disc/default.xbe');assert sha(xbe)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 u=lambda o:struct.unpack_from('<I',xbe,o)[0];sections=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v):
  s=next(s for s in sections if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);evidence=[]
 ranges=[('screen_type_attribute',0x14f8d5,0x14f8f7),('pause_type_assignment',0x14fb5a,0x14fb77),('screen_title_factory',0x14fa2f,0x14fa5e),('screen_subtitle_update',0x14f6f0,0x14f834),('subtitle_factory',0x140b50,0x140ba0),('option_constructor',0x149690,0x149769),('option_completed_style',0x149e00,0x149e26),('title_layout',0x14f4b0,0x14f583),('title_geometry_scale',0x136ec0,0x136f58),('dynamic_title',0x14f440,0x14f4a6),('dynamic_title_factory',0x15d2f0,0x15d353)]
 assert ranges,'Pause override audit not yet resolved'
 for name,a,z in ranges:
  raw=xbe[off(a):off(a)+z-a];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),name
  evidence.append(dict(id=name,start=hex(a),end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
 oldproof=load('work/analysis/ui_font_consumers_001.json');escape=load('work/analysis/inf_escape_policy_001.json');warning=load('work/analysis/storage_warning_consumers_001.json');verified=0
 for d in [oldproof,escape,warning]:
  for e in d.get('evidence',[]):
   if 'bytes_hex' in e and 'file_offset' in e:
    raw=bytes.fromhex(e['bytes_hex']);assert xbe[e['file_offset']:e['file_offset']+len(raw)]==raw;verified+=1
 source=load(draft['source_baseline']);inf=read(source['source_path']);assert sha(inf)==ctx['source_inf_sha256'];source={e['id']:e for e in source['records']};context={e['id']:e for e in ctx['entries']};entries=copy.deepcopy(base['entries'])
 route={('SCREEN','title'):([0],'FONT_ORNATE'),('OPTION','text'):([6,7],'FONT_ORNATE'),('OPTION','subtitle'):([3],'FONT_SIMPLE')}
 for e in draft['entries']:
  c=context[e['id']];s=c['source_record'];assert s==source[e['id']];raw=bytes.fromhex(s['raw_line_hex']);assert inf[s['line_offset']:s['line_offset']+s['line_size']]==raw and sha(raw)==c['source_line_sha256']
  refs=[]
  for x in c['references']:
   idx,font=route[(x['tag'],x['attribute'])];assert 'textstyle' not in x['attributes'];assert x['attributes'][x['attribute']]==s['key']
   refs.append(dict(kind='static_FES',source_path=x['path'],source_sha256=ctx['files'][x['path']],**{k:v for k,v in x.items() if k!='path'},style_indices=idx,font=font,conditional=x['attribute']=='subtitle',unresolved=['Selected OPTION/state-dependent subtitle; all later alias writers not exhaustively excluded.'] if x['attribute']=='subtitle' else []))
  text=e['draft_text'];prefix=re.match(r'^<0\.[78]>',text);originalprefix=re.match(r'^<0\.[78]>',s['raw_value']);assert (prefix[0] if prefix else None)==(originalprefix[0] if originalprefix else None)
  rendered=text[5:] if prefix else text;assert '\\' not in rendered and '<' not in rendered
  entries.append(dict(id=e['id'],wording_id=c['wording_id'],draft_path=ctx['draft_path'],draft_sha256=ctx['draft_sha256'],draft_text=text,text_sha256=sha(text.encode()),human_approved=False,independent_review='reviewed_unapproved_human_judgments_open',selected_for_expanded132_font=False,selected_for_iso_by_this_audit=False,references=refs,required_font_families=sorted({x['font'] for x in refs}),controls=[dict(token=prefix[0],offset=0,meaning='five-unit initial scale command; no literal glyph demand')] if prefix else [],control_evidence='OPTION base creation -> keyed factory -> initial escape-disable zero -> shared 0x136E50 prefix handler',raw_repertoire=rep(text),rendered_glyph_repertoire=rep(rendered),source_line_sha256=c['source_line_sha256']))
 assert len(entries)==len({e['id'] for e in entries})==170
 verification=load('work/font_expanded_candidates_001/verification.json');assert verification['draft_entries']==132 and verification['demand_sha256']==snapshots['work/analysis/ui_font_requirements_005.json']
 for family,v in verification['families'].items():
  for fn,identity in v['outputs'].items():assert sha(read(f'work/font_expanded_candidates_001/{family}/{fn}'))==identity['sha256']
 def codes(raw):
  n=struct.unpack_from('<I',raw,24)[0];assert len(raw)==28+n*24;cc=[struct.unpack_from('<H',raw,28+i*24+22)[0] for i in range(n)];assert cc[1:]==sorted(set(cc[1:]));return set(map(chr,cc[1:]))
 families={};capacity={}
 for font,old in base['per_font_requirements'].items():
  rr=[e for e in entries if font in e['required_font_families']];chars=set(''.join(e['rendered_glyph_repertoire']['characters'] for e in rr));f=dict(demand=rep(chars),wording_ids=[e['wording_id'] for e in rr],added_vs_132=rep(chars-set(old['demand']['characters'])))
  if font!='UNRESOLVED':
   name=font[5:].lower();p=f'work/font_expanded_candidates_001/{name}/fe_font_{name}.abc' if name in verification['families'] else old['original_asset']['abc_path'];supplied=codes(read(p));original=codes(read(old['original_asset']['abc_path']));f.update(current_asset=dict(path=p,sha256=sha(read(p)),explicit_codepoints=rep(supplied)),original_asset=old['original_asset'],missing_from_current=rep(chars-supplied),missing_from_original=rep(chars-original))
   original132=set(old['demand']['characters']);assert not original132-supplied
   if name in verification['families']:
    v=verification['families'][name];cw,ch=v['allocation'];w,h=v['atlas'];oldh=old['original_asset']['texture_height'];cap=(w//cw)*((h-oldh)//ch);assert cap==v['capacity'];additional=len(chars-supplied)
    capacity[font]=dict(atlas=[w,h],cell=[cw,ch],metric_height=v['metric_height'],append_capacity=cap,current_used_append_cells=v['new_glyphs'],current_free_append_cells=v['unused_slots'],missing_codepoints=additional,required_append_cells_if_added=v['new_glyphs']+additional,free_cells_after_hypothetical_addition=v['unused_slots']-additional,cell_shortfall=max(0,additional-v['unused_slots']),actual_font_changed=False,geometric_only=True)
  families[font]=f
 union=rep(''.join(e['rendered_glyph_repertoire']['characters'] for e in entries));missingunion=rep(''.join(f.get('missing_from_current',{}).get('characters','') for f in families.values()))
 out=dict(audit_id='ui_font_requirements_006',unique_draft_count=170,new_batch_count=38,new_batch_fes_count=21,new_batch_reference_count=155,human_approval_count=0,new_batch_independent_review='completed_with_open_human_judgments',font_comparison_scope='fixed standalone expanded132 candidate001, not live residency or existing ISO acceptance',current_font_draft_count=132,expanded132_font_changed=False,iso_changed=False,runtime_verified=False,game_operation_pass=False,entries=entries,per_font_requirements=families,rendered_union=union,raw_union=rep(''.join(e['draft_text'] for e in entries)),current_missing_union=missingunion,capacity_profiles=capacity,pause_instruction_evidence=evidence,verified_prior_instruction_ranges=verified,source_hashes=snapshots,lookup_behavior=base['lookup_behavior'],pause_override_findings='The screentype attribute dispatch 0x14F8D5..0x14F8F7 calls 0x14FA90. SCREEN_TYPE_PAUSE comparison at 0x14FB5A uses string 0x2EB2C4 and writes screen+4=5 at 0x14FB6E. Title factory 0x14FA2F..0x14FA5E unconditionally passes style0/ORNATE. OPTION constructor sets6 at 0x14975D; initialization 0x149E00..0x149E26 optionally selects7 based on option+0x19C, not pause type (both ORNATE). Subtitle update 0x14F6F0..0x14F834 special-cases only types6/7/8, so pause5 uses selected-item getter+0x24 and 0x140B50, whose style3 at 0x140B92 is SIMPLE. Title fitting 0x14F4B0..0x14F583 can call 0x136EC0, which multiplies base scale and resizes existing glyph quads rather than choosing another family; pause5 skips the type0-only branch. Dynamic title helper 0x15D2F0 forwards style0. No pause-specific family override occurs on these inspected construction/initialization/update paths. This is not an exhaustive exclusion of all later aliases or writers.',limits=['Only static paths inspected, not exhaustive alias/writer exclusion or runtime observation.','Selected subtitle, OPTION completed/locked states and training index15 remain conditional.','Scale prefixes0.7/0.8 are preserved raw commands, not removed from drafts; glyph demand excludes them only on verified enabled initial factory paths.','The fixed expanded132 fonts were not changed. Missing glyphs remain missing despite geometric room.','JAM append-only001/002 layout is incompatible with the identified type0 sequential loader. This font audit does not certify game operation, repaired003, memory feasibility or runtime acceptance.','Original fallback record0 is not matching-glyph support.','No source/prose/font/ISO/previous report/test/UI/emulator modifications.'])
 lines=['# UI font requirements 006','','170 authored drafts, compared with fixed expanded132 standalone font candidates. New pause/confirmation batch:38 drafts,21 English/shared FES files,155 exact references. Independent review exists but human judgments remain open; approvals0. No fonts, prose, ISO, prior reports, tests or UI were changed.','','## Pause-specific consumer audit','','The screentype attribute dispatch 0x14F8D5..0x14F8F7 calls 0x14FA90. SCREEN_TYPE_PAUSE comparison at 0x14FB5A uses string 0x2EB2C4 and writes screen+4=5 at 0x14FB6E. Title factory 0x14FA2F..0x14FA5E unconditionally passes style0/ORNATE. OPTION constructor sets6 at 0x14975D; initialization 0x149E00..0x149E26 optionally selects7 based on option+0x19C, not pause type (both ORNATE). Subtitle update 0x14F6F0..0x14F834 special-cases only types6/7/8, so pause5 uses selected-item getter+0x24 and 0x140B50, whose style3 at 0x140B92 is SIMPLE. Title fitting 0x14F4B0..0x14F583 can call 0x136EC0, which multiplies base scale and resizes existing glyph quads rather than choosing another family; pause5 skips the type0-only branch. Dynamic title helper 0x15D2F0 forwards style0. No pause-specific family override occurs on these inspected construction/initialization/update paths. This is not an exhaustive exclusion of all later aliases or writers.','','## Commands','','IDS_PAUSE_BUTTON_CONTROL begins <0.8>; IDS_PAUSE_BUTTON_QUIT begins <0.7>. These are the original five-unit leading scale commands. OPTION base setup reaches keyed factory whose constructor flag is zero; shared prefix handler consumes the command. The report retains raw text/control metadata but excludes those units from rendered glyph demand. Spaces and punctuation are still counted.','','## Coverage against fixed expanded132 assets','',f'Rendered union: {union["count"]} codepoints/{union["hangul_count"]} Hangul. Current missing-codepoint union: {missingunion["count"]}. Every original132 requested codepoint is present in its own expanded font; new batch gaps remain missing, not fallback coverage.','']
 for font,f in families.items():
  lines.append(f'- {font}: {len(f["wording_ids"])} wordings; {f["demand"]["count"]} codepoints/{f["demand"]["hangul_count"]} Hangul; missing from current {f.get("missing_from_current",{}).get("count",0)}.')
  if font in capacity:
   c=capacity[font];lines.append(f'  {c["append_capacity"]} appendix cells; {c["current_used_append_cells"]} currently occupied, {c["current_free_append_cells"]} currently free. Adding the missing codes would leave {c["free_cells_after_hypothetical_addition"]}; shortage {c["cell_shortfall"]}. No glyphs were actually added.')
 lines+=['','## Loader status is separate','','The known append-only001/002 JAM placement conflicts with the identified normal/type0 sequential loader (docs/jam_loading_constraints_001.md). A sequential003 repair is outside this audit. Do not infer game operation PASS, successful live loading, actual language, GPU residency, rendering, memory or layout from these codepoint/cell comparisons.','','## Reproduction','','Run `python -B workspace/scripts/analyze_ui_font_requirements_006.py`. The script verifies inherited source identities, new draft/context/review/source slices,155 references, prior and new machine-code evidence, and every fixed expanded font payload hash; writes only006 JSON/Markdown and rechecks unchanged inputs.','']+['- '+x for x in out['limits']]
 for p,h in snapshots.items():assert sha((R/p).read_bytes())==h,p
 jp=R/'work/analysis/ui_font_requirements_006.json';mp=R/'docs/ui_font_requirements_006.md';jp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf-8');mp.write_text('\n'.join(lines)+'\n','utf-8');assert json.loads(jp.read_bytes())==out
 for p,h in snapshots.items():assert sha((R/p).read_bytes())==h,p
 print(json.dumps(dict(wordings=170,union=union['count'],hangul=union['hangul_count'],missing_union=missingunion['count'],capacity=capacity,unchanged_inputs=len(snapshots))))
if __name__=='__main__':main()
