import pathlib,json,hashlib
D=pathlib.Path(__file__).parent;R=D.parent.parent
h=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
g=j(R/'work/integrated_development_image_017/candidate.expected_writes.json');print(g['selected_inputs'].get('front_end_en.group'))
pin=g['selected_inputs']['front_end_en.group'];p=R/pin[0];b=p.read_bytes();assert h(b)==pin[1]
s=R/'extracted/jam/front_end_en/specialtrailer.fes';raw=s.read_bytes();assert h(raw)=='c5b8f1c852bc782d2ac31f027e45639fb50d4c89e893525c83abda289e29c40b';assert b.count(raw)==1
out={'selected_group':pin[0],'sha256':pin[1],'permitted_FES_source':str(s.relative_to(R)),'FES_sha256':h(raw),'unique_exact_byte_occurrence_in_selected_group':b.index(raw),'FES_size':len(raw),'exact_text':raw.decode('ascii'),'declared_fields':{'width':640,'height':360,'horizontalposition':0.5,'verticalposition':0.5,'filmeffect':'FILM_EFFECT_ATTRACT','filename':'video\\intro'},'source_raster':[640,368],'runtime_observed_bounds':None,'interpretation':'Declared centered-position fields and 640x360 rectangle only. No screen canvas, crop/scale/fit behavior, outer black bars, aspect handling or runtime clipping has been established. Exact FES bytes verified inside017 pinned input without parsing other members.'}
(D/'consumer_verification.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print('Selected FES exact match offset',b.index(raw),'size',len(raw))
