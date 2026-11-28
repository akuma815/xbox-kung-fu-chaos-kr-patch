import json,hashlib,struct
from pathlib import Path
from collections import Counter
R=Path.cwd();O=R/'work/graphics_text_population_006';H=lambda b:hashlib.sha256(b).hexdigest();a=json.loads((O/'inventory.json').read_text());de={0:'2.',2:'GUTER SIEG',3:'RUNDUMANGRIFF',4:'VERDIENE MEHR STERNE',5:'LICHT',6:'FALSCHE TASTE',9:'ZUM BEENDEN MEISTER SCHLAGEN',10:'DOPPELT',11:'WERFEN',12:'BEINSTELLEN',13:'DU COOL!!',14:'STICHKAMPF',15:'DU MUSST DEN MEISTER SCHLAGEN',16:'DAS IST IM KASTEN',17:'ANGRIFF',18:'LAUFANGRIFF!!!',19:'1 EXTRALEBEN',21:'MEGAHIT',22:'LEBEN!',23:'KOSTEN EINGESPIELT',24:'FLOP',26:'LETZTE KOMBI',27:'ENDE',28:'2 EXTRALEBEN',29:'3 EXTRALEBEN',30:'4 EXTRALEBEN',31:'5 EXTRALEBEN',32:'TROTTEL!',33:'LETZTES LEBEN!!!',34:'3 STRAFSEK.',35:'DU MUSST DIE TÜR ZERTRÜMMERN',36:'SIEG',37:'SUPER SIEG!!!',38:'2 LEBEN VERLOREN',39:'KAMERA',40:'KEIN EXTRALEBEN',41:'KONTERN',42:'6 STRAFSEK.',43:'GESPERRT',44:'SCHWER',45:'LEBEN',46:'BEENDET',48:'1.',49:'4.',50:'KOMBI',51:'ZU LANGSAM',52:'1 LEBEN VERLOREN',53:'SPRUNGTRITT',54:'TRITT',55:'SO LANGWEILIG',56:'DREIFACH',57:'MEISTER GESCHLAGEN!!!',58:'SCHNITT',59:'KEIN LEBEN MEHR',60:'GLEICH AUF VIDEO',62:'TOLLER SIEG',63:'SCHNELL',64:'VERHÖHNEN',65:'WAR NIX',66:'MEISTER GEWINNT',67:'GEHEIMTIPP',69:'3.',70:'K.O.',71:'PKT.'}
fr={0:'2ÈME',2:'JOLI COUP !',3:'ATTAQUE TOURNANTE',4:"ÉCHEC - IL FAUT PLUS D’ÉTOILES",5:'LUMIÈRES',6:'MAUVAISE TOUCHE',8:'A B X Y / white and black button icons / G D / A+X A+B / B+Y G+D',9:'BATTEZ LE CAÏD POUR RÉUSSIR',11:'LANCER',12:'FAIRE CHUTER',13:'TROP COOL !!',14:'MORT SUBITE',15:'ÉCHEC - IL FAUT BATTRE LE CAÏD !!!',16:"C’EST EMBALLÉ",17:'ATTAQUE',18:'ATTAQUE EN COURANT !!!',19:'1 VIE SUPPL !',21:'IMMENSE SUCCÈS !',22:'PLUS DE VIES !',23:'NI PERTES, NI PROFITS',24:'NAVET',26:'DERNIER COMBINÉ',27:'FIN',28:'2 VIES SUPPL !',29:'3 VIES SUPPL !',30:'4 VIES SUPPL !',31:'5 VIES SUPPL !',32:'IDIOT !',33:'DERNIÈRE VIE',34:'3 SEC DE PÉNALITÉ',35:'ÉCHEC - IL FAUT DÉFONCER LA PORTE !!!',36:'TUER',37:'SUPER COUP !!!',38:'2 VIES DE PERDU !',39:'CAMÉRA',40:'PLUS DE VIE SUPPL !!',41:'CONTRE',42:'6 SEC DE PÉNALITÉ',43:'VERROUILLÉ',44:'VIOLENT',45:'VIES',46:'RÉUSSITE',48:'1ER',49:'4ÈME',50:'COMBINÉ',51:'TROP LENT',52:'1 VIE DE PERDU !',53:'COUP DE PIED AÉRIEN',54:'FRAPPER',55:'NUL !',57:'DÉFAITE DU CAÏD !!!',58:'COUPER',59:'ÉCHEC - À BOUT DE VIES',60:'DIRECTEMENT EN VIDÉO',62:'SUPER MORTEL !!!',63:'RAPIDE',64:'PERSIFLAGE',65:'ÉCHEC',66:'ÉCHEC - LE CAÏD GAGNE',67:'MODESTE SUCCÈS',69:'3ÈME'}
notes={(67,0):('pixel_text','THE END.'),(96,0):('pixel_text_diagnostic_candidate','Black / White'),(96,3):('pixel_text_diagnostic_candidate','BUMP'),(96,4):('pixel_text_diagnostic_candidate','BUMP / REFLECT'),(96,5):('pixel_text_numeric','1 / 2 / 3 / 4'),(96,6):('protected_symbol','Batman emblem; not ordinary prose')}
for k in [(9,0),(10,0),(13,0),(14,0),(15,0),(16,0),(19,0),(20,0),(86,1)]+[(88,i) for i in range(7)]:notes[k]=('microtext_or_glyph_candidate','Small costume/weapon markings require separate close reading; do not classify as absent')
rv=[]
for x in a:
 if x['status_006']!='selected_pending_view':continue
 k=x['asset_index'],x['texture_ordinal'];c,words=notes.get(k,('no_obvious_text_at_sheet_scale',None))
 if k[0] in [57,59]:c='pixel_text_locale_variant';words=({57:de,59:fr}[k[0]])[k[1]]
 r=dict(x,visual_class=c,transcription=words,inspection='Actual original-derived mip0 contact sheet viewed',consumer_status='unresolved',population_status='not_excluded');r['status_006']='visually_reviewed_mip0_006'
 if k in [(67,0),(16,0),(57,26),(59,26)]:r['inspection']+='; native-resolution PNG also viewed'
 rv.append(r);x['status_006']='visually_reviewed_mip0_006'
# Structural references for the new separate scene/diagnostic text, not HUD event reverse engineering.
s=(R/'work/graphics_text_population_003/review_and_bind.py').read_text(encoding='utf8');exec(s[s.index('containers={'):s.index('with next(')]);sur=json.loads((R/'work/analysis/text_population_survey_001.json').read_text());targets={'isl_theend','sta_test','sta_bump','sta_bump_reflect','sta_flippy'};refs=[];hints=[];checked=0
with next((R/'original').glob('*.iso')).open('rb') as f:
 for c in sur['containers']:
  for m in c['members']:
   if not m['name'].endswith(('.dff','.fes','.txt')):continue
   f.seek(m['iso_offset']);b=f.read(m['size'])
   if m['name'].endswith('.dff'):
    out=[];walk(b,0,len(b),[],out);checked+=1
    for v in out:
     if v['name'] in targets:refs.append(dict(container=c['container'],member=m['name'],member_index=m['index'],member_iso_offset=m['iso_offset'],member_sha256=H(b),**v))
   else:
    for name in targets:
     p=b.find(name.encode())
     if p>=0:hints.append(dict(container=c['container'],member=m['name'],member_index=m['index'],member_iso_offset=m['iso_offset'],member_sha256=H(b),name=name,offset=p,kind='name byte occurrence only'))
b=(R/'extracted/disc/default.xbe').read_bytes()
for name in targets:
 p=0
 while True:
  p=b.find(name.encode(),p)
  if p<0:break
  hints.append(dict(file='default.xbe',sha256=H(b),name=name,offset=p,kind='name byte occurrence only'));p+=1
for n,v in [('reviewed_inventory.json',a),('visual_reviews.json',rv),('dff_texture_refs.json',refs),('consumer_hints.json',hints)]: (O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
print('reviews',len(rv),Counter(x['visual_class'] for x in rv));print('dff',checked,'refs',refs,'hints',hints)
