"""Explicit selected-input driver. Creates only a new lights-revision candidate."""
import sys,json,argparse
sys.dont_write_bytecode=True
from PIL import Image
import pipeline as p

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--selection',required=True);ap.add_argument('--selection-sha256',required=True);ap.add_argument('--output',default='candidate_001');args=ap.parse_args();sp=p.R/args.selection;p.require(p.H(sp.read_bytes())==args.selection_sha256,'Parent selected manifest hash');s=json.loads(sp.read_text('utf8'));p.require(p.H((p.R/s['artwork_manifest_path']).read_bytes())==s['artwork_manifest_sha256']=='b602d7592b741a9d2325b935b0fbddd1bab6699eb2aa0504fe8c1048598d7a26','Selected artifact manifest drift');pins=json.loads((p.O/'preparation_pins.json').read_text('utf8'))
 for path,digest in pins['wording_pins'].items():p.require(p.H((p.R/path).read_bytes())==digest,'Current wording drift')
 for name,digest in pins['prior_candidate_pins'].items():p.require(p.H((p.R/'work/film_banner_native_001/candidate_001'/name).read_bytes())==digest,'Prior candidate changed')
 prior=json.loads((p.R/'work/film_banner_native_001/normalized_selection_001.json').read_text('utf8'));_,_,_,_,assets=p.baseline();normalized={'alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','assets':{},'parent_selection_path':str(sp.relative_to(p.R)),'parent_selection_sha256':args.selection_sha256,'parent_selection':s,'wording_pins':pins['wording_pins']}
 p.require(len(s['selected_artworks'])==5 and {a['name'] for a in s['selected_artworks']}==set(p.N),'Exactly five named assets')
 for a in s['selected_artworks']:
  name=a['name'];path=a['project_path'];digest=a['png_sha256'];im=Image.open(p.R/path);im.load();p.require(p.H((p.R/path).read_bytes())==digest and list(im.size)==a['size'] and p.H(im.tobytes())==a['rgba_sha256'],'Selected image identity/geometry');normalized['assets'][name]={'path':path,'sha256':digest}
  if name!='hud_lights':p.require(normalized['assets'][name]==prior['assets'][name],'Unchanged artwork path/hash must be exact')
  else:p.require(a['text']=='라이트!' and a['allowed_envelope']==assets[name]['rect'] and a['stroke_px']==1,'User-directed literal wording/envelope/stroke required')
 p.js(p.O/'normalized_selection_001.json',normalized);p.build(p.O/args.output,normalized)
 # Compare persisted revision candidate to prior candidate: only lights editable blocks may differ.
 dest=p.O/args.output;before=(p.R/'work/film_banner_native_001/candidate_001/global_en.txd').read_bytes();after=(dest/'global_en.txd').read_bytes();a=assets['hud_lights'];allowed={a['s']+92+n*16+i for n in a['edit'] for i in range(16)};diff={i for i,(x,y) in enumerate(zip(before,after)) if x!=y};p.require(len(before)==len(after) and diff and diff<=allowed,'Non-lights change versus prior candidate')
 for name,a in assets.items():
  if name!='hud_lights':p.require(before[a['s']:a['e']]==after[a['s']:a['e']],'Prior native changed')
 t,j,m,_,_=p.baseline();oldjam=(p.R/'work/film_banner_native_001/candidate_001/global_en.group').read_bytes();newjam=(dest/'global_en.group').read_bytes();jd={i for i,(x,y) in enumerate(zip(oldjam,newjam)) if x!=y};p.require(len(oldjam)==len(newjam) and jd=={m['offset']+i for i in diff},'Other JAM change versus prior candidate')
 plan=json.loads((dest/'write_plan.json').read_text('utf8'));inverse=bytearray(after);inverse_j=bytearray(newjam)
 for w in plan['writes']:
  o=w['txd_offset'];z=w['jam_offset'];new=bytes.fromhex(w['after_hex']);old=bytes.fromhex(w['before_hex']);p.require(after[o:o+16]==new and newjam[z:z+16]==new,'Inverse input');inverse[o:o+16]=old;inverse_j[z:z+16]=old
 p.require(bytes(inverse)==t and bytes(inverse_j)==j,'Baseline inverse mismatch')
 p.js(dest/'revision_and_inverse_verification.json',{'status':'PASS','prior_candidate_txd_sha256':p.H(before),'prior_candidate_jam_sha256':p.H(oldjam),'changed_bytes_vs_prior':len(diff),'only_lights_editable_blocks_differ':True,'other_four_native_and_selected_png_exact':True,'inverse_txd_sha256':p.H(bytes(inverse)),'inverse_jam_sha256':p.H(bytes(inverse_j)),'ISO':'007 untouched; no new ISO','runtime':'NOT_RUN'})
 print('Revision-versus-prior and inverse verification PASS')
if __name__=='__main__':main()
