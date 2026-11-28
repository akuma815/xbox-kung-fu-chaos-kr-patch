from pathlib import Path
import json,hashlib,sys
H=Path(__file__).resolve().parent;R=H.parent.parent
sources={}
def read(p):
 p=Path(p);b=p.read_bytes();sources[str(p)]={'size':len(b),'sha256':hashlib.sha256(b).hexdigest()};return b
m=json.loads(read(R/'work/analysis/manual_combat_terms_001.json'));pdf=Path(m['manual']['local_pdf_path']);assert hashlib.sha256(read(pdf)).hexdigest()==m['manual']['expected_sha256']
img=next(x for x in m['manual']['rendered_pages'] if x['id']=='rules-14');assert hashlib.sha256(read(img['path'])).hexdigest()==img['sha256']
cat=json.loads(read(R/'workspace/text/reports/draft_worklist_016.json'))
chosen=[r for r in cat['records'] if r['source_key'].startswith('COMBAT_RULE')]
context=json.loads(read(R/'work/remaining_frontend_context_001/context.json'))
save=[r for r in context['entries'] if r['key']=='IDS_FC_SAVE_NAME']
d={'scope':'Read-only manual terminology comparison, not new Korean wording','manual':m['manual'],'visual_inspection_this_pass':{'image_id':'rules-14','printed_pages':[24,25],'full_spread':True,'result':'Five modes named Lives, Kills, Mojo, Style, Wooden Man; no Stinky on this spread. Mojo description is longest possession and golden glow, not authority to rename the adverse Stinky state.'},'manual_identity_limit':'Archival Korean reproduction X09-42043, not proven target binary regional/revision equivalent. No claim all manual pages lack Stinky. Existing combat audit does not supply an attested Stinky noun.','working_mode_records':chosen,'final_cut_held_prior_entries':save,'no_new_translation':True,'sources':sources}
b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode()
if '--write' in sys.argv:
 with (H/'terminology_context.json').open('xb') as f:f.write(b)
else:assert (H/'terminology_context.json').read_bytes()==b
print(json.dumps({'ok':True,'mode_records':len(chosen),'save_entries':len(save),'manual_pdf_and_spread_hashes_verified':True}))
