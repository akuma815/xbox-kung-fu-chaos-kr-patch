import sys,json,struct
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image,ImageDraw
O=p.O;D=O/'candidate_001';r=json.loads((O/'independent_review.json').read_text('utf8'));v=json.loads((D/'verification.json').read_text('utf8'))
# Canonical four-color regression vector with RGB endpoint0 <= endpoint1.
b=bytes([255,255])+bytes(6)+struct.pack('<HHI',0,65535,0xffffffff)
a=np.array(Image.frombytes('RGBA',(4,4),b,'bcn',(3,'DXT5')));q=np.frombuffer(p.decode_bc3(b,4,4),np.uint8).reshape(4,4,4);p.require(np.array_equal(a,q) and tuple(q[0,0])==(170,170,170,255),'BC3 four-color regression')
# Explicit late LAST style2 sample, no numeric LIVES modification.
n='hud_lastlife';im=Image.open(D/(n+'_native.png')).convert('RGBA');board=Image.new('RGB',(550,260),(40,43,48));dr=ImageDraw.Draw(board)
for i,(label,size) in enumerate([('LAST style2 t=0, full-alpha diagnostic',(384,48)),('LAST style2 t=.5, full-alpha diagnostic',(192,24)),('LAST style2 t=.9, full-alpha diagnostic',(131,16))]):
 dr.text((10,10+i*80),label,fill='white');tile=Image.new('RGBA',size,(112,112,112,255));tile.alpha_composite(im.resize(size,Image.Resampling.BILINEAR));board.paste(tile.convert('RGB'),(10,30+i*80))
p.png(O/'last_style2_samples.png',board)
report='''# Life10 native development candidate 001

Frozen technical development selection: ten Galmuri baseline images, exact authored wording, source-snapped masks and deterministic source-exact clean references. No experimental LIVES or LIFE UP asset was used. This is 009+life10 only, not action14/outcome11, and no ISO was created.

## Preservation
Fresh named ISO009 global_en.group resolution, exact current TXD/JAM hashes and source-native geometry passed. Retained-encoded-block noop_001 changes zero bytes. All 63 sibling natives, including LIVES, LIFE UP, locked labels, prior HUD16, movie grades and fonts remain byte-identical. Native headers, metadata, chunks, dimensions, mip count, names, JAM members and padding remain exact. Full inverse restores complete009 TXD/JAM. Exact block allowlist and whole-container diff checks pass. All pinned original art, plans, source, font and authored corpus inputs were unchanged before/after.

## Encoding and verification
BC3 always-four-color encoder and independent decoder verified, including endpoint0<=endpoint1 regression vector. Candidate_001 preserves ALL selected-art alpha bytes exactly (max alpha error0 for each of10), nonzero support and opaque endpoints, plus protected hidden RGBA. No fringe loss was found, so no rejected candidate exists. Color is lossy: visible premultiplied RGB mean error ranges1.8983..3.9487 channel units; visible RGB maxima22..57. See independent_review.json for each asset and candidate verification.json for dark/gray/light composited errors. Independent decoder and Pillow agree within1 unit. Ninety mutation controls reject headers, protected blocks, every sibling, stale source, overlaps, changed art/wording, JAM padding and source-no-op masquerading as candidate. Checked build gates run before artifact writes; repeated encoding is byte-identical.

## Consumer and visual limits
comparison_native.png, comparison_consumer.png and comparison_stress.png show source/art/independently decoded BC3 on three backgrounds. All ten consumer-board entries were visually inspected; wording, color meanings, punctuation and spacing remain legible with no new visible cropping. Known extras +1/+2/no-extra/-1/-2 use512x64 native to256x32 descriptor base;128x16 is stress only. LAST LIFE uses style2, separately from unchanged numeric LIVES style0:384x48 at t0,192x24 at t.5,131x16 rounded at t.9. last_style2_samples.png is full-alpha typography only; actual tint, fade, sampling and projection are not simulated. No code/layout/atlas movement or string reorder occurred.

BONUS and +3/+4/+5 consumers remain UNKNOWN. Their native and half-native stress images do not establish trigger, recipient, residency or normal-play presentation. Runtime NOT_RUN; human art approval PENDING; release eligibility NOT_ESTABLISHED. No UI/input/process/live HDD/EEPROM/cloud activity occurred. Writes were restricted to this directory.

## Artifacts and reproduction
candidate_001 contains full native structures, BC3 payloads, decoded previews, reversible write_plan.json and complete private TXD/JAM development outputs. Source-containing outputs are not distributable patches.
Run python -B build_checked.py <new_child_directory> for a checked create-only repeat; pipeline.py --output <new_child_directory> without selection creates a retained-block no-op. Run python -B verify_independent.py for read-only independent gates; --record is create-only evidence generation and must not be rerun on frozen outputs. selection.json pins the adopted inputs; final_hashes.json pins this entire packet.
'''
report+='\nTXD SHA256: '+v['txd_sha256']+'\n\nJAM SHA256: '+v['jam_sha256']+'\n\nChanged blocks: '+str(v['changed_blocks'])+'; changed bytes: '+str(v['changed_bytes'])+'\n'
p.save(O/'FINAL_REPORT.md',report.encode('utf8'))
p.js(O/'final_hashes.json',{str(x.relative_to(O)):p.H(x.read_bytes()) for x in sorted(O.rglob('*')) if x.is_file() and x.name!='final_hashes.json'})
print('Frozen',len(r['metrics']),len(r['negative_controls']))
